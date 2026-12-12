"""PISA session embedding (paper Eq. 4-5).

m_s = sum_{v in s} w_v m_v
w_v ∝ w_BL BL_v + w_SPR SPR_v + w_P P_v,  w_v >= 0, sum_v w_v = 1

Positivity and normalisation follow the official PISA code:
  a_v = sum_c (relu(w_c) + eps) * (relu(x_{v,c}) + eps)
  w_v = a_v^flatten / sum_v a_v^flatten
flatten = 1 gives plain division by the sum (used in the hand-computed example).
"""
import torch
from torch import nn

EPS = 1e-8


def partial_matching_in_session(seq_emb: torch.Tensor, prev_emb: torch.Tensor) -> torch.Tensor:
    """Eq. 3: P_v = sum_{v' in previous session} m_v . m_v'.

    seq_emb, prev_emb: [..., K, d] (padding rows are zero vectors).
    Returns [..., K].
    """
    return torch.einsum("...kd,...jd->...k", seq_emb, prev_emb)


def actr_attention_weights(components: torch.Tensor, comp_weights: torch.Tensor,
                           mask: torch.Tensor, flatten: float = 1.0) -> torch.Tensor:
    """Eq. 5. components: [..., K, 3] = (BL, SPR, P); mask: [..., K] (1 = real track).

    Returns w: [..., K] with w >= 0 and sum over real tracks = 1.
    """
    a = torch.relu(components) + EPS
    cw = torch.relu(comp_weights) + EPS
    s = (a * cw).sum(-1)
    s = torch.relu(s) + EPS
    s = torch.pow(s, flatten) * mask
    denom = s.sum(-1, keepdim=True).clamp_min(EPS)
    return s / denom


class SessionEmbedding(nn.Module):
    """Learns (w_BL, w_SPR, w_P) and builds m_s for every session of a sequence."""

    def __init__(self, init: float = 0.1, flatten: float = 0.5):
        super().__init__()
        self.comp_weights = nn.Parameter(torch.full((3,), float(init)))
        self.flatten = flatten

    def forward(self, item_emb: torch.Tensor, ids: torch.Tensor, prev_ids: torch.Tensor,
                bl: torch.Tensor, spr: torch.Tensor):
        """ids, prev_ids: [B, T, K] (0 = padding); bl, spr: [B, T, K].

        Returns dict with m_s [B, T, d], weights w [B, T, K], P [B, T, K] and
        the item embeddings of the session [B, T, K, d].
        """
        seq_emb = item_emb[ids]
        prev_emb = item_emb[prev_ids]
        pm = partial_matching_in_session(seq_emb, prev_emb)
        mask = (ids != 0).float()
        comps = torch.stack([bl, spr, pm], dim=-1)
        w = actr_attention_weights(comps, self.comp_weights, mask, self.flatten)
        m_s = (w.unsqueeze(-1) * seq_emb).sum(-2)
        return {"m_s": m_s, "w": w, "pm": pm, "item_emb": seq_emb, "mask": mask}
