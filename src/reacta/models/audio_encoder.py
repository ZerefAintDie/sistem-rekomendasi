"""Audio encoder f: a_v in R^d' -> f(a_v) in R^d (paper Sec. 3.1).

Official AU2ACTR._audio_encoder: dense 512 -> dense 256 -> dense d, all ReLU,
then L2 normalisation.
"""
from torch import nn

from reacta.models.user_embedding import l2norm


class AudioEncoder(nn.Module):
    def __init__(self, in_dim: int, hidden: list[int], out_dim: int):
        super().__init__()
        layers, prev = [], in_dim
        for h in list(hidden) + [out_dim]:
            lin = nn.Linear(prev, h)
            nn.init.xavier_uniform_(lin.weight)
            nn.init.zeros_(lin.bias)
            layers += [lin, nn.ReLU()]
            prev = h
        self.net = nn.Sequential(*layers)

    def forward(self, a):
        return l2norm(self.net(a))
