"""PISA user embedding (paper Eq. 6).

m_u = beta * m_short + (1 - beta) * m_long
- m_short: causal Transformer (B blocks, H heads, learned positions) over the
  session embeddings; position l gives m_{u,l} (uses sessions 1..l only).
- m_long: BL-weighted sum of the user's top-`num_favs` history tracks (PISA).
- beta: one dense layer on [m_long ; m_short] followed by a 2-way softmax
  (official code; identical to a sigmoid on the difference of the two logits).
Official details kept: SASRec-style blocks (layer norm on the queries, residual
on the normalised queries), input scaling by sqrt(d), L2-normalised m_short and
m_long, and a skip connection m_u = normalize(fused + m_s_l).
"""
import math

import torch
import torch.nn.functional as Fn
from torch import nn


def l2norm(x: torch.Tensor, eps: float = 1e-7) -> torch.Tensor:
    return x / (x.norm(dim=-1, keepdim=True) + eps)


class AttentionBlock(nn.Module):
    def __init__(self, d: int, heads: int, dropout: float = 0.0):
        super().__init__()
        self.h, self.dh = heads, d // heads
        self.ln_q = nn.LayerNorm(d, eps=1e-6)
        self.q, self.k, self.v = nn.Linear(d, d), nn.Linear(d, d), nn.Linear(d, d)
        self.ln_ff = nn.LayerNorm(d, eps=1e-6)
        self.ff1, self.ff2 = nn.Linear(d, d), nn.Linear(d, d)
        self.drop = nn.Dropout(dropout)

    def forward(self, seq: torch.Tensor, mask: torch.Tensor):
        B, T, d = seq.shape
        q_in = self.ln_q(seq)
        Q = self.q(q_in).view(B, T, self.h, self.dh).transpose(1, 2)
        K = self.k(seq).view(B, T, self.h, self.dh).transpose(1, 2)
        V = self.v(seq).view(B, T, self.h, self.dh).transpose(1, 2)
        att = Q @ K.transpose(-1, -2) / math.sqrt(self.dh)          # [B, H, T, T]
        causal = torch.ones(T, T, dtype=torch.bool, device=seq.device).tril()
        allowed = causal[None, None] & (mask[:, None, None, :] > 0)
        att = att.masked_fill(~allowed, -1e9)
        att = torch.softmax(att, dim=-1) * mask[:, None, :, None]
        out = (self.drop(att) @ V).transpose(1, 2).reshape(B, T, d) + q_in
        x = self.ln_ff(out)
        out = self.drop(self.ff2(self.drop(torch.relu(self.ff1(x))))) + x
        return out * mask[..., None], att


class UserEmbedding(nn.Module):
    def __init__(self, d: int, seq_len: int, num_blocks: int, num_heads: int,
                 dropout: float = 0.0, input_scale: bool = True, skip_connection: bool = True):
        super().__init__()
        self.d, self.input_scale, self.skip = d, input_scale, skip_connection
        self.pos = nn.Parameter(torch.empty(seq_len, d))
        nn.init.xavier_uniform_(self.pos)
        self.blocks = nn.ModuleList([AttentionBlock(d, num_heads, dropout) for _ in range(num_blocks)])
        self.fusion = nn.Linear(2 * d, 2)

    def forward(self, m_s: torch.Tensor, seq_mask: torch.Tensor, fav_emb: torch.Tensor,
                fav_bl: torch.Tensor):
        """m_s: [B, T, d]; seq_mask: [B, T]; fav_emb: [B, T, F, d]; fav_bl: [B, T, F]."""
        x = m_s * (self.d ** 0.5) if self.input_scale else m_s
        x = (x + self.pos[None]) * seq_mask[..., None]
        attn = []
        for blk in self.blocks:
            x, a = blk(x, seq_mask)
            attn.append(a)
        m_short = l2norm(x)
        m_long = l2norm((fav_bl[..., None] * fav_emb).sum(-2))
        alpha = torch.softmax(self.fusion(torch.cat([m_long, m_short], -1)), dim=-1)
        beta = alpha[..., 1:2]                       # weight of m_short
        fused = beta * m_short + (1 - beta) * m_long
        m_u = l2norm(fused + m_s) if self.skip else l2norm(fused)
        return {"m_u": m_u, "m_short": m_short, "m_long": m_long, "beta": beta.squeeze(-1),
                "attention": attn, "fused": fused}


def bpr_loss(m: torch.Tensor, pos: torch.Tensor, neg: torch.Tensor, mask: torch.Tensor):
    """mean over real slots of ln(1 + exp(-(m.pos - m.neg))); pairs share a slot index."""
    diff = (m[..., None, :] * pos).sum(-1) - (m[..., None, :] * neg).sum(-1)
    loss = Fn.softplus(-diff)
    return (loss * mask).sum() / mask.sum().clamp_min(1)
