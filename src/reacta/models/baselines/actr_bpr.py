"""ACT-R-BPR (Moscati et al. 2023; official models/baselines/cf/actr_bpr.py).

A BPR matrix factorisation is trained on user-track training interactions
(item factors initialised with the SVD embeddings). At inference the official
code ignores the user factor and builds a context vector from the last session:
    ctx = mean_{v' in last session} q_v'
    score(v) = softmax_v(BL_v + SPR_v) - softmax_v(-ctx . q_v)
"""
import torch
from torch import nn


class BPRMF(nn.Module):
    def __init__(self, n_users: int, svd: torch.Tensor):
        super().__init__()
        d = svd.shape[1]
        self.user = nn.Embedding(n_users, d)
        nn.init.normal_(self.user.weight, 0.0, 1.0 / d ** 0.5)
        self.item = nn.Embedding(svd.shape[0], d, padding_idx=0)
        self.item.weight.data.copy_(svd)

    def loss(self, users, pos, neg):
        u = self.user(users)
        diff = (u * self.item(pos)).sum(-1) - (u * self.item(neg)).sum(-1)
        return nn.functional.softplus(-diff).mean()

    def user_scores(self, users):
        return self.user(users) @ self.item.weight.T

    def actr_bpr_scores(self, last_ids: torch.Tensor, ctx: dict) -> torch.Tensor:
        """last_ids: [B, K] tracks of the last observed session."""
        q = self.item(last_ids)
        m = (last_ids != 0).float()[..., None]
        c = (q * m).sum(1) / m.sum(1).clamp_min(1)
        dot = c @ self.item.weight.T
        actr = ctx["bl"] + ctx["spr"]
        actr = actr.clone()
        dot = dot.clone()
        actr[:, 0] = -float("inf")
        dot[:, 0] = float("inf")
        return torch.softmax(actr, -1) - torch.softmax(-dot, -1)
