"""Small grid search on the validation users (paper grid is larger, see DECISIONS)."""
import itertools

from reacta.config import Config
from reacta.evaluation.evaluate import run_evaluation
from reacta.data.torch_dataset import WindowBatcher
from reacta.training.trainer import (needs_actr_context, seq_score_fn, train_sequence_model,
                                     validation_users)


def grid_points(grid: dict, kind: str) -> list[dict]:
    keys = ["lr", "lambda_task"] + (["beta_enc", "gamma_actr"] if kind == "reacta" else [])
    values = [grid[k] for k in keys]
    return [dict(zip(keys, combo)) for combo in itertools.product(*values)]


def with_overrides(tcfg: Config, overrides: dict) -> Config:
    cfg = Config(dict(tcfg))
    for k, v in overrides.items():
        cfg[k] = v
    return cfg


def run_grid(kind, variant, bundle, mcfg, tcfg, device, log, actr=None, fixed: dict | None = None):
    """Train each grid point for grid.max_epochs and rank by validation NDCG."""
    results = []
    vusers = validation_users(bundle, tcfg.n_valid_users)
    for point in grid_points(tcfg.grid, kind):
        point = {**point, **(fixed or {})}
        cfg = with_overrides(tcfg, point)
        log.info(f"grid {kind}-{variant}: {point}")
        model, info = train_sequence_model(kind, variant, bundle, mcfg, cfg, tcfg.seed, device, log,
                                           max_epochs=tcfg.grid.max_epochs, actr=actr, eval_every=0)
        batcher = WindowBatcher(bundle, mcfg.seq_len, device)
        m, _ = run_evaluation(seq_score_fn(model, batcher, cfg.lbda_ls, cfg.gamma_actr), bundle,
                              "valid", tcfg.top_k, user_subset=vusers,
                              actr=actr if needs_actr_context(model) else None)
        results.append({"params": point, "best_epoch": info["best_epoch"],
                        "valid_loss": info["best_valid_loss"], "valid": m})
        log.info(f"  -> val NDCG {m['ndcg']:.3f} NDCG_Exp {m['ndcg_exp']:.3f} "
                 f"RepBias {m['rep_bias']:.2f} (best epoch {info['best_epoch']})")
    results.sort(key=lambda r: -r["valid"]["ndcg"])
    return results
