"""PISA: ACT-R session embeddings + Transformer user embedding (Tran et al. 2024)."""
import torch
from torch import nn

from reacta.models.session_embedding import SessionEmbedding
from reacta.models.user_embedding import UserEmbedding, l2norm


class PISA(nn.Module):
    def __init__(self, svd: torch.Tensor, cfg):
        """svd: [N+1, d] padded, L2-normalised SVD embeddings (row 0 = padding)."""
        super().__init__()
        d = svd.shape[1]
        self.item_emb = nn.Embedding(svd.shape[0], d, padding_idx=0)
        self.item_emb.weight.data.copy_(svd)
        self.session = SessionEmbedding(cfg.actr_init, cfg.flatten_actr)
        self.user = UserEmbedding(d, cfg.seq_len, cfg.num_blocks, cfg.num_heads, cfg.dropout,
                                  cfg.input_scale, cfg.skip_connection)

    @property
    def E(self) -> torch.Tensor:
        return self.item_emb.weight

    def encode(self, batch: dict) -> dict:
        """Run sessions -> user embeddings for every position of the sequence."""
        E = self.E
        sess = self.session(E, batch["seq_in"], batch["prev_in"], batch["in_bl"], batch["in_spr"])
        seq_mask = (batch["seq_in"] != 0).any(-1).float()
        user = self.user(sess["m_s"], seq_mask, E[batch["fav_ids"]], batch["fav_bl"])
        return {"session": sess, "user": user, "seq_mask": seq_mask}

    def positive_sessions(self, batch: dict) -> dict:
        """m_{s_{l+1}}: ACT-R weighted embeddings of the next sessions (regression target)."""
        return self.session(self.E, batch["pos"], batch["seq_in"], batch["pos_bl"], batch["pos_spr"])

    def dot_scores(self, m_u: torch.Tensor) -> torch.Tensor:
        """P_v = m_u . m_v for the whole catalogue: [B, N+1]."""
        return m_u @ self.E.T

    def score(self, out: dict, ctx: dict | None = None, lbda_ls: float = 0.0) -> torch.Tensor:
        """PISA ranking score at the last position (official predict())."""
        m_u = out["user"]["m_u"][:, -1]
        s = self.dot_scores(m_u)
        if lbda_ls > 0:
            s = s + lbda_ls * (out["user"]["m_long"][:, -1] @ self.E.T)
        return s

    @staticmethod
    def normalized(x):
        return l2norm(x)
