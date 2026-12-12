"""Train PISA / REACTA / ACT-R-BPR (or run the grid search) and save checkpoints.

Examples:
  python scripts/04_train.py --model reacta --variant P
  python scripts/04_train.py --model pisa --variant U --seed 2026
  python scripts/04_train.py --model reacta --variant P --grid
  python scripts/04_train.py --model actr_bpr
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import torch  # noqa: E402

from reacta.config import load_config, resolve  # noqa: E402
from reacta.data.processed import load_bundle  # noqa: E402
from reacta.evaluation.evaluate import TargetActr  # noqa: E402
from reacta.training.grid_search import run_grid, with_overrides  # noqa: E402
from reacta.training.trainer import pick_device, train_bpr, train_sequence_model  # noqa: E402
from reacta.utils.io import ensure_dir, read_json, write_json  # noqa: E402
from reacta.utils.logging import get_logger  # noqa: E402
from reacta.utils.seed import set_seed  # noqa: E402


def checkpoint_name(model: str, variant: str, seed: int) -> str:
    return f"{model}_{variant}_seed{seed}.pt" if model != "actr_bpr" else f"actr_bpr_seed{seed}.pt"


def best_params(results_dir: Path, model: str, variant: str) -> dict:
    path = results_dir / f"grid_{model}_{variant}.json"
    return read_json(path)[0]["params"] if path.exists() else {}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", choices=["pisa", "reacta", "actr_bpr"], required=True)
    ap.add_argument("--variant", choices=["U", "P"], default="P")
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--config", default="configs/train.yaml")
    ap.add_argument("--model-config", default="configs/model.yaml")
    ap.add_argument("--data-config", default="configs/data.yaml")
    ap.add_argument("--grid", action="store_true", help="run the grid search instead")
    ap.add_argument("--no-grid-params", action="store_true",
                    help="ignore grid results and use train.yaml values")
    args = ap.parse_args()

    tcfg = load_config(resolve(args.config), kind="train")
    mcfg = load_config(resolve(args.model_config), kind="model")
    dcfg = load_config(resolve(args.data_config), kind="data")
    seed = args.seed if args.seed is not None else tcfg.seed
    set_seed(seed)
    torch.backends.cuda.matmul.allow_tf32 = True
    torch.backends.cudnn.allow_tf32 = True
    device = pick_device(tcfg.device)
    log = get_logger()
    bundle = load_bundle(resolve(dcfg.paths.processed))
    ckpt_dir = ensure_dir(resolve(tcfg.paths.checkpoints))
    res_dir = ensure_dir(resolve(tcfg.paths.results))
    actr = TargetActr(bundle, mcfg.alpha, mcfg.bl_log, device)

    if args.model == "actr_bpr":
        model, info = train_bpr(bundle, tcfg, seed, device, log)
        torch.save({"kind": "actr_bpr", "state": model.state_dict(), "info": info, "seed": seed},
                   ckpt_dir / checkpoint_name("actr_bpr", "", seed))
        return

    if args.grid:
        fixed = {}
        if args.model == "reacta":   # reuse PISA's best lr / lambda, search beta / gamma
            pisa_best = best_params(res_dir, "pisa", args.variant)
            if pisa_best:
                tcfg.grid.lr = [pisa_best["lr"]]
                tcfg.grid.lambda_task = [pisa_best["lambda_task"]]
        results = run_grid(args.model, args.variant, bundle, mcfg, tcfg, device, log, actr, fixed)
        write_json(results, res_dir / f"grid_{args.model}_{args.variant}.json")
        log.info(f"best: {results[0]['params']} val NDCG {results[0]['valid']['ndcg']:.3f}")
        return

    params = {} if args.no_grid_params else best_params(res_dir, args.model, args.variant)
    cfg = with_overrides(tcfg, params)
    log.info(f"training {args.model}-{args.variant} seed {seed} with {params or 'train.yaml values'}")
    model, info = train_sequence_model(args.model, args.variant, bundle, mcfg, cfg, seed, device, log,
                                       actr=actr)
    torch.save({"kind": args.model, "variant": args.variant, "seed": seed,
                "state": model.state_dict(), "train_params": dict(cfg), "model_params": dict(mcfg),
                "info": info}, ckpt_dir / checkpoint_name(args.model, args.variant, seed))
    log.info(f"saved {checkpoint_name(args.model, args.variant, seed)} (best epoch {info['best_epoch']})")


if __name__ == "__main__":
    main()
