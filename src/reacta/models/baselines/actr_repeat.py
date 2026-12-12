"""ACT-R-Repeat (Reiter-Haas et al. 2021; official models/baselines/actr.py).

Only tracks of the user's training history are candidates, ranked by
BL + SPR at the target time.
"""
import torch


def actr_repeat_scores(ctx: dict, train_mask: torch.Tensor) -> torch.Tensor:
    s = ctx["bl"] + ctx["spr"]
    return torch.where(train_mask, s, torch.full_like(s, -float("inf")))
