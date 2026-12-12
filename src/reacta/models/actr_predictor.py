"""ACT-R predictor g: [f(a_v) ; m_{u,l}] -> [BL_hat, SPR_hat] (paper Sec. 3.2).

Official AU2ACTR._actr_predict_net: dense 512 -> dense 128 -> dense 2, all ReLU.
The first layer is split into an audio part and a user part so that the audio
part can be computed once for the whole catalogue at inference.
"""
import torch
from torch import nn


class ActrPredictor(nn.Module):
    def __init__(self, d: int, hidden: list[int]):
        super().__init__()
        h1, h2 = hidden
        self.w_audio = nn.Linear(d, h1, bias=True)
        self.w_user = nn.Linear(d, h1, bias=False)
        self.l2 = nn.Linear(h1, h2)
        self.out = nn.Linear(h2, 2)
        for lin in (self.w_audio, self.w_user, self.l2, self.out):
            nn.init.xavier_uniform_(lin.weight)
        for lin in (self.w_audio, self.l2, self.out):
            nn.init.zeros_(lin.bias)

    def forward(self, f_a: torch.Tensor, m_u: torch.Tensor) -> torch.Tensor:
        """f_a, m_u broadcastable to [..., d]. Returns [..., 2] = (BL_hat, SPR_hat)."""
        h = torch.relu(self.w_audio(f_a) + self.w_user(m_u))
        return torch.relu(self.out(torch.relu(self.l2(h))))

    def catalogue(self, f_all: torch.Tensor, m_u: torch.Tensor, chunk: int = 4) -> torch.Tensor:
        """g for every track: f_all [N, d], m_u [B, d] -> [B, N, 2] (chunked over users)."""
        a = self.w_audio(f_all)                      # [N, h1], once
        outs = []
        for s in range(0, m_u.shape[0], chunk):
            u = self.w_user(m_u[s:s + chunk])        # [b, h1]
            h = torch.relu(a[None] + u[:, None])     # [b, N, h1]
            outs.append(torch.relu(self.out(torch.relu(self.l2(h)))))
        return torch.cat(outs, 0)
