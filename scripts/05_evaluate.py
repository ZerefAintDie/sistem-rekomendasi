"""Evaluate every trained model on the test targets and write docs/RESULTS.md."""
import argparse
import sys
import time
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np  # noqa: E402
import torch  # noqa: E402

from reacta.config import Config, load_config, resolve  # noqa: E402
from reacta.data.processed import load_bundle  # noqa: E402
from reacta.data.torch_dataset import WindowBatcher  # noqa: E402
from reacta.evaluation.evaluate import (TargetActr, history_sets, popularity_dict,  # noqa: E402
                                        run_evaluation, train_track_mask)
from reacta.evaluation.metrics import METRIC_KEYS  # noqa: E402
from reacta.evaluation.report import write_results_md  # noqa: E402
from reacta.models.baselines.actr_bpr import BPRMF  # noqa: E402
from reacta.models.baselines.actr_repeat import actr_repeat_scores  # noqa: E402
from reacta.training.trainer import build_model, padded_tensor, pick_device  # noqa: E402
from reacta.utils.io import ensure_dir, read_json, write_json  # noqa: E402
from reacta.utils.logging import get_logger  # noqa: E402


def load_seq_model(path, bundle, mcfg, device):
    ck = torch.load(path, map_location=device, weights_only=False)
    mp = Config(ck.get("model_params", dict(mcfg)))
    model = build_model(ck["kind"], bundle, mp, device)
    model.load_state_dict(ck["state"], strict=False)
    model.eval()
    return model, ck


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/train.yaml")
    ap.add_argument("--model-config", default="configs/model.yaml")
    ap.add_argument("--data-config", default="configs/data.yaml")
    ap.add_argument("--split", default="test")
    ap.add_argument("--only", default=None, help="evaluate only checkpoints whose name contains this")
    args = ap.parse_args()
    tcfg = load_config(resolve(args.config), kind="train")
    mcfg = load_config(resolve(args.model_config), kind="model")
    dcfg = load_config(resolve(args.data_config), kind="data")
    torch.backends.cuda.matmul.allow_tf32 = True
    device = pick_device(tcfg.device)
    log = get_logger()
    bundle = load_bundle(resolve(dcfg.paths.processed))
    actr = TargetActr(bundle, mcfg.alpha, mcfg.bl_log, device)
    hs, pop = history_sets(bundle), popularity_dict(bundle)
    res_dir = ensure_dir(resolve(tcfg.paths.results))
    ckpt_dir = resolve(tcfg.paths.checkpoints)
    batcher = WindowBatcher(bundle, mcfg.seq_len, device)
    k = tcfg.top_k

    def evaluate(name, fn, needs_ctx=True):
        t0 = time.time()
        out_path = res_dir / f"{args.split}_{name}.json"
        m, _ = run_evaluation(fn, bundle, args.split, k, actr=actr if needs_ctx else None,
                              hist_sets=hs, pop=pop)
        ms = m if isinstance(next(iter(m.values())), dict) else {"": m}
        for suffix, met in ms.items():
            full = f"{name}{'_' + suffix if suffix else ''}"
            write_json(met, res_dir / f"{args.split}_{full}.json")
            log.info(f"{full}: " + ", ".join(f"{key} {met[key]:.2f}" for key in METRIC_KEYS)
                     + f" ({time.time() - t0:.0f}s)")
        return out_path

    if args.only in (None, "actr_repeat"):
        evaluate("actr_repeat", lambda e, u, ctx: actr_repeat_scores(ctx, train_track_mask(bundle, u, device)))

    for path in sorted(ckpt_dir.glob("*.pt")):
        if args.only and args.only not in path.stem:
            continue
        ck = torch.load(path, map_location=device, weights_only=False)
        if ck["kind"] == "actr_bpr":
            model = BPRMF(len(bundle.sessions["user_ids"]), padded_tensor(bundle.embeddings["svd"], device))
            model.load_state_dict(ck["state"])
            model.to(device).eval()
            tracks = bundle.sessions["sess_tracks"]

            def fn(e, u, ctx, model=model):
                last = torch.as_tensor(tracks[e - 1], device=device, dtype=torch.long)
                return model.actr_bpr_scores(last, ctx)
            evaluate(path.stem, fn)
            continue
        model, ck = load_seq_model(path, bundle, mcfg, device)
        tp = Config(ck["train_params"])

        if ck["kind"] == "reacta":
            def fn(e, u, ctx, model=model, tp=tp):
                out = model.encode(batcher.build(e, u, with_targets=False))
                return model.score_all_modes(out, ctx, tp.get("lbda_ls", 0.0), tp.gamma_actr)
            evaluate(path.stem, fn)
        else:
            def fn(e, u, ctx, model=model, tp=tp):
                out = model.encode(batcher.build(e, u, with_targets=False))
                return model.score(out, None, lbda_ls=tp.get("lbda_ls", 0.0))
            evaluate(path.stem, fn, needs_ctx=False)
        del model
        torch.cuda.empty_cache()

    write_results_md(res_dir, args.split, bundle.stats, resolve("docs/RESULTS.md"), tcfg)
    log.info("wrote docs/RESULTS.md")


if __name__ == "__main__":
    main()
