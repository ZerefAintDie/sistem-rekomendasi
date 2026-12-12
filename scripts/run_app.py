"""Run the web UI: python scripts/run_app.py [--config configs/app.yaml] [--port 8000]."""
import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

import uvicorn  # noqa: E402

from reacta.config import load_config, resolve  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/app.yaml")
    ap.add_argument("--host")
    ap.add_argument("--port", type=int)
    args = ap.parse_args()
    cfg = load_config(resolve(args.config), kind="app")
    os.environ["REACTA_APP_CONFIG"] = args.config
    os.chdir(ROOT)
    uvicorn.run("app.main:app", host=args.host or cfg.host, port=args.port or cfg.port)


if __name__ == "__main__":
    main()
