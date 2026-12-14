"""Batches of 30-session windows for PISA / REACTA.

For a sample (user, end) the window has positions l = 1..L with input session
inp[l] = end-L+l-1 and next session pos[l] = inp[l]+1 (pos[L] = end, the target).

Batch keys:
  seq_in, prev_in [B, L, K]  tracks of the input sessions and of their previous
                             session inside the window (position 1 uses itself, official)
  in_bl, in_spr   [B, L, K]  session-level BL and SPR of the input sessions
  fav_ids, fav_bl [B, L, F]  top-BL history tracks for m_{u,l}: history = sessions
                             up to and including inp[l] (features of pos[l])
  users           [B]
with_targets also adds, for the next sessions:
  pos, pos_bl, pos_spr       tracks, session-level BL, SPR (regression target m_{s_{l+1}})
  tgt_bl, tgt_spr            BL over the whole history at pos[l] and SPR (L_ACTR targets)
"""
import numpy as np
import torch

from reacta.data.sequences import window


def iterate(ends: np.ndarray, users: np.ndarray, batch_size: int, rng=None):
    idx = rng.permutation(len(ends)) if rng is not None else np.arange(len(ends))
    for s in range(0, len(idx), batch_size):
        j = idx[s:s + batch_size]
        yield ends[j], users[j]


class WindowBatcher:
    def __init__(self, bundle, seq_len: int, device):
        self.L, self.device = seq_len, device
        f = bundle.features
        dev = lambda x, dt: torch.as_tensor(np.ascontiguousarray(x), dtype=dt, device=device)  # noqa: E731
        self.tracks = dev(bundle.sessions["sess_tracks"], torch.long)
        self.sess_bl = dev(f["sess_bl"], torch.float32)
        self.hist_bl = dev(f["hist_bl"], torch.float32)
        self.spr = dev(f["spr"], torch.float32)
        self.fav_ids = dev(f["fav_ids"], torch.long)
        self.fav_bl = dev(f["fav_bl"], torch.float32)

    def build(self, ends, users, with_targets: bool = True) -> dict:
        inp, pos = window(np.asarray(ends), self.L)
        inp = torch.as_tensor(inp, device=self.device)
        pos = torch.as_tensor(pos, device=self.device)
        seq_in = self.tracks[inp]
        prev_in = torch.cat([seq_in[:, :1], seq_in[:, :-1]], 1)
        batch = {"users": torch.as_tensor(np.asarray(users), dtype=torch.long, device=self.device),
                 "seq_in": seq_in, "prev_in": prev_in,
                 "in_bl": self.sess_bl[inp], "in_spr": self.spr[inp],
                 "fav_ids": self.fav_ids[pos], "fav_bl": self.fav_bl[pos]}
        if with_targets:
            batch.update({"pos": self.tracks[pos], "pos_bl": self.sess_bl[pos],
                          "pos_spr": self.spr[pos], "tgt_bl": self.hist_bl[pos],
                          "tgt_spr": self.spr[pos]})
        return batch
