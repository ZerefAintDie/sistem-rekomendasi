"""Load YAML configs into attribute-accessible, validated objects."""
from pathlib import Path

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Keys that must be present (dotted paths) for each config file kind.
REQUIRED_KEYS = {
    "data": [
        "seed", "paths.archive", "paths.interim", "paths.sample", "paths.processed",
        "sampling.sample_permille", "sampling.max_users", "sampling.min_sessions",
        "session.max_len", "split.n_valid", "split.n_test", "split.seed",
        "sequence.seq_len", "sequence.train_step",
    ],
    "model": ["d", "seq_len", "session_len", "num_blocks", "num_heads", "alpha", "num_favs"],
    "train": ["seed", "lr", "batch_size", "max_epochs", "patience", "lambda_task",
              "beta_enc", "gamma_actr", "n_negatives", "neg_alpha"],
    "app": ["host", "port", "device", "checkpoint", "split", "top_n", "configs.data",
            "configs.model", "configs.train"],
}


class Config(dict):
    """dict with attribute access; nested dicts become Config too."""

    def __init__(self, data=None):
        super().__init__()
        for k, v in (data or {}).items():
            self[k] = Config(v) if isinstance(v, dict) else v

    def __getattr__(self, item):
        try:
            return self[item]
        except KeyError as err:
            raise AttributeError(item) from err

    def __setattr__(self, key, value):
        self[key] = value

    def get_path(self, dotted: str):
        node = self
        for part in dotted.split("."):
            node = node[part]
        return node


def _validate(cfg: Config, kind: str) -> None:
    missing = []
    for key in REQUIRED_KEYS.get(kind, []):
        try:
            cfg.get_path(key)
        except (KeyError, TypeError):
            missing.append(key)
    if missing:
        raise ValueError(f"config '{kind}' is missing keys: {missing}")


def load_config(path, kind: str | None = None) -> Config:
    path = Path(path)
    with open(path, encoding="utf-8") as f:
        cfg = Config(yaml.safe_load(f) or {})
    kind = kind or path.stem
    _validate(cfg, kind)
    return cfg


def resolve(path) -> Path:
    """Resolve a config path relative to the project root."""
    path = Path(path)
    return path if path.is_absolute() else PROJECT_ROOT / path
