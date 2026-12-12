"""Export example traces (JSON) for the UI: n test users + the hand-computed example."""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np  # noqa: E402
import torch  # noqa: E402

from reacta.config import Config, load_config, resolve  # noqa: E402
from reacta.data.processed import load_bundle  # noqa: E402
from reacta.data.torch_dataset import WindowBatcher  # noqa: E402
from reacta.evaluation.evaluate import TargetActr  # noqa: E402
from reacta.explain.toy_example import toy_trace  # noqa: E402
from reacta.explain.tracer import Tracer  # noqa: E402
from reacta.training.trainer import build_model, pick_device  # noqa: E402
from reacta.utils.io import ensure_dir, write_json  # noqa: E402
from reacta.utils.logging import get_logger  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-users", type=int, default=20)
    ap.add_argument("--checkpoint", default="reacta_P_seed2025.pt")
    ap.add_argument("--config", default="configs/train.yaml")
    ap.add_argument("--model-config", default="configs/model.yaml")
    ap.add_argument("--data-config", default="configs/data.yaml")
    args = ap.parse_args()
    tcfg = load_config(resolve(args.config), kind="train")
    mcfg = load_config(resolve(args.model_config), kind="model")
    dcfg = load_config(resolve(args.data_config), kind="data")
    log = get_logger()
    out = ensure_dir(resolve(tcfg.paths.traces))
    write_json(toy_trace().to_dict(), out / "toy.json")

    device = pick_device(tcfg.device)
    bundle = load_bundle(resolve(dcfg.paths.processed))
    ck_path = resolve(tcfg.paths.checkpoints) / args.checkpoint
    if not ck_path.exists():
        log.error(f"checkpoint {ck_path} not found: train REACTA first (scripts/04_train.py)")
        sys.exit(1)
    ck = torch.load(ck_path, map_location=device, weights_only=False)
    mp = Config(ck["model_params"])
    model = build_model("reacta", bundle, mp, device)
    model.load_state_dict(ck["state"], strict=False)
    model.eval()
    tracer = Tracer(bundle, model, TargetActr(bundle, mp.alpha, mp.bl_log, device),
                    WindowBatcher(bundle, mp.seq_len, device), mp, tcfg,
                    checkpoint=args.checkpoint, model_name=f"REACTA-{ck['variant']}")
    users = np.unique(bundle.samples["test_user"])
    pick = np.sort(np.random.RandomState(tcfg.seed).choice(users, args.n_users, replace=False))
    index = []
    for u in pick:
        e = int(tracer.targets(int(u))[-1])       # latest test target of the user
        tr = tracer.trace(int(u), e).to_dict()
        name = f"user_{tr['input']['user_id']}_session_{tr['input']['target_session_id']}.json"
        write_json(tr, out / name)
        index.append({"file": name, "user_id": tr["input"]["user_id"],
                      "target_session_id": tr["input"]["target_session_id"],
                      "ndcg": tr["evaluation"]["metrics"]["ndcg"]})
        log.info(f"trace {name}")
    write_json({"checkpoint": args.checkpoint, "traces": index}, out / "index.json")
    log.info(f"wrote {len(index)} traces + toy.json to {out}")


if __name__ == "__main__":
    main()
