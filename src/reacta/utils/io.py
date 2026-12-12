import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


def ensure_dir(path) -> Path:
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)
    return path


def read_parquet(path, columns=None) -> pd.DataFrame:
    return pd.read_parquet(path, columns=columns)


def write_parquet(df: pd.DataFrame, path) -> None:
    ensure_dir(Path(path).parent)
    df.to_parquet(path, index=False)


def save_npz(path, **arrays) -> None:
    ensure_dir(Path(path).parent)
    np.savez(path, **arrays)


def load_npz(path) -> dict:
    with np.load(path, allow_pickle=False) as f:
        return {k: f[k] for k in f.files}


def _json_default(obj):
    if isinstance(obj, np.integer):
        return int(obj)
    if isinstance(obj, np.floating):
        return float(obj)
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    raise TypeError(f"not JSON serializable: {type(obj)}")


def write_json(obj: Any, path, indent: int = 2) -> None:
    ensure_dir(Path(path).parent)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=indent, default=_json_default, ensure_ascii=False)


def read_json(path) -> Any:
    with open(path, encoding="utf-8") as f:
        return json.load(f)
