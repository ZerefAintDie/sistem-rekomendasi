"""REACTA = PISA + audio encoder f + ACT-R predictor g, scoring with Eq. 7.

score_mode "paper" (Eq. 7):
    r(v) = BL_v + SPR_v + m_u.m_v, with BL/SPR from the ACT-R formulas for tracks
    in the user's history and (BL_hat, SPR_hat) = g([f(a_v); m_u]) for the others.
score_mode "official" (official AU2ACTR.predict):
    r(v) = m_u.m_v + lbda_ls * m_long.m_v + gamma * (BL_hat + SPR_hat) for every track.
"""
import torch

from reacta.models.actr_predictor import ActrPredictor
from reacta.models.audio_encoder import AudioEncoder
from reacta.models.pisa import PISA


class REACTA(PISA):
    def __init__(self, svd: torch.Tensor, audio: torch.Tensor, cfg):
        """audio: [N+1, d'] padded, L2-normalised audio embeddings (fixed)."""
        super().__init__(svd, cfg)
        d = svd.shape[1]
        self.register_buffer("audio", audio, persistent=False)
        self.f = AudioEncoder(audio.shape[1], cfg.audio_hidden, d)
        self.g = ActrPredictor(d, cfg.actr_hidden)
        self.score_mode = cfg.score_mode

    def encode_audio(self, ids: torch.Tensor) -> torch.Tensor:
        return self.f(self.audio[ids])

    def predict_actr(self, ids: torch.Tensor, m_u: torch.Tensor) -> torch.Tensor:
        """g([f(a_v); m_{u,l}]) for the tracks `ids` [B, T, K] given m_u [B, T, d]."""
        return self.g(self.encode_audio(ids), m_u[..., None, :])

    def catalogue_actr(self, m_u: torch.Tensor) -> torch.Tensor:
        """(BL_hat, SPR_hat) for all tracks: [B, N+1, 2] (index 0 = padding)."""
        f_all = self.f(self.audio)
        return self.g.catalogue(f_all, m_u)

    def score(self, out: dict, ctx: dict | None = None, lbda_ls: float = 0.0,
              gamma: float = 1.0, mode: str | None = None, return_parts: bool = False):
        mode = mode or self.score_mode
        m_u = out["user"]["m_u"][:, -1]
        p = self.dot_scores(m_u)
        pred = self.catalogue_actr(m_u)
        if mode == "official":
            s = p + gamma * pred.sum(-1)
            if lbda_ls > 0:
                s = s + lbda_ls * (out["user"]["m_long"][:, -1] @ self.E.T)
            parts = {"p": p, "bl": pred[..., 0], "spr": pred[..., 1],
                     "seen": torch.zeros_like(p, dtype=torch.bool)}
        else:
            seen = ctx["seen"]
            bl = torch.where(seen, ctx["bl"], pred[..., 0])
            spr = torch.where(seen, ctx["spr"], pred[..., 1])
            s = bl + spr + p
            parts = {"p": p, "bl": bl, "spr": spr, "seen": seen,
                     "bl_hat": pred[..., 0], "spr_hat": pred[..., 1]}
        return (s, parts) if return_parts else s

    def score_all_modes(self, out: dict, ctx: dict, lbda_ls: float = 0.0, gamma: float = 1.0) -> dict:
        """Paper and official scores from one pass of g over the catalogue."""
        m_u = out["user"]["m_u"][:, -1]
        p = self.dot_scores(m_u)
        pred = self.catalogue_actr(m_u)
        seen = ctx["seen"]
        paper = torch.where(seen, ctx["bl"], pred[..., 0]) + torch.where(seen, ctx["spr"], pred[..., 1]) + p
        official = p + gamma * pred.sum(-1)
        if lbda_ls > 0:
            official = official + lbda_ls * (out["user"]["m_long"][:, -1] @ self.E.T)
        return {"paper": paper, "official": official}
