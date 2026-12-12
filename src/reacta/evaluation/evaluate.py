"""Evaluation loop: score the full catalogue for each target session, take the
top-k, compute the 8 metrics.

TargetActr builds, for a batch of targets, the real ACT-R values of every track
at the target time:
  bl[b, v]   BL normalised over the user's history before the target (0 if unheard)
  spr[b, v]  sum_{v' in last observed session} C[v, v']
  seen[b, v] v was heard before the target (BL defined)
"""
import warnings
from collections import defaultdict

import numpy as np
import torch

from reacta.data.actr_features import target_history
from reacta.evaluation.metrics import aggregate


class TargetActr:
    def __init__(self, bundle, alpha: float, use_log: bool, device):
        self.b, self.alpha, self.use_log, self.device = bundle, alpha, use_log, device
        self.N = bundle.n_items
        C = bundle.C.tocsr()
        with warnings.catch_warnings():   # torch flags sparse CSR as beta
            warnings.simplefilter("ignore")
            self.C = torch.sparse_csr_tensor(
                torch.as_tensor(C.indptr, dtype=torch.int64),
                torch.as_tensor(C.indices, dtype=torch.int64),
                torch.as_tensor(C.data, dtype=torch.float32), size=C.shape).to(device)
        s = bundle.sessions
        self.ptr, self.ts, self.tracks = s["user_ptr"], s["sess_ts"].astype(np.float64), s["sess_tracks"]

    def history(self, users: np.ndarray, ends: np.ndarray):
        B = len(ends)
        bl = torch.zeros((B, self.N + 1), device=self.device)
        raw = torch.zeros((B, self.N + 1), device=self.device)
        order = defaultdict(list)
        for i, u in enumerate(users):
            order[int(u)].append(i)
        for u, idx in order.items():
            a = self.ptr[u]
            rows = ends[idx] - a
            hi = int(rows.max()) + 1
            uniq, ubl, uraw = target_history(self.ts[a:a + hi], self.tracks[a:a + hi], rows,
                                             self.alpha, self.use_log, self.device)
            cols = torch.as_tensor(uniq, device=self.device, dtype=torch.long)
            ii = torch.as_tensor(idx, device=self.device)
            bl[ii[:, None], cols[None, :]] = ubl
            raw[ii[:, None], cols[None, :]] = uraw
        bl[:, 0] = 0
        raw[:, 0] = 0
        return bl, raw

    def spreading(self, ends: np.ndarray) -> torch.Tensor:
        last = self.tracks[ends - 1]                          # [B, K] internal ids
        B = len(ends)
        X = torch.zeros((self.N, B), device=self.device)
        rows = torch.as_tensor(last, device=self.device, dtype=torch.long)
        valid = rows > 0
        cols = torch.arange(B, device=self.device)[:, None].expand_as(rows)
        X.index_put_((rows[valid] - 1, cols[valid]), torch.ones(int(valid.sum()), device=self.device),
                     accumulate=True)
        spr = (self.C @ X).T                                  # [B, N]
        return torch.cat([torch.zeros((B, 1), device=self.device), spr], 1)

    def __call__(self, users, ends) -> dict:
        bl, raw = self.history(users, ends)
        return {"bl": bl, "raw": raw, "spr": self.spreading(ends), "seen": raw > 0}


def train_track_mask(bundle, users: np.ndarray, device) -> torch.Tensor:
    p, t = bundle.popularity["train_ptr"], bundle.popularity["train_tracks"]
    m = torch.zeros((len(users), bundle.n_items + 1), dtype=torch.bool, device=device)
    for i, u in enumerate(users):
        ids = torch.as_tensor(t[p[u]:p[u + 1]], device=device, dtype=torch.long)
        m[i, ids] = True
    return m


def topk_ids(scores: torch.Tensor, k: int) -> np.ndarray:
    scores = scores.clone()
    scores[:, 0] = -float("inf")                              # never recommend padding
    return torch.topk(scores, k, dim=1).indices.cpu().numpy()


def history_sets(bundle) -> list:
    p, t = bundle.popularity["train_ptr"], bundle.popularity["train_tracks"]
    return [set(t[p[u]:p[u + 1]].tolist()) for u in range(len(p) - 1)]


def popularity_dict(bundle) -> dict:
    pop = bundle.popularity["popularity"]
    nz = np.flatnonzero(pop > 0)
    return dict(zip(nz.tolist(), pop[nz].tolist()))


def run_evaluation(score_fn, bundle, split: str, k: int = 10, batch_size: int = 256,
                   user_subset: np.ndarray | None = None, actr: TargetActr | None = None,
                   hist_sets=None, pop=None, progress=None):
    """score_fn(ends, users, ctx) -> scores [B, N+1], or a dict {name: scores}.

    Returns (metrics, per-sample list), or dicts of those keyed by name when
    score_fn returns a dict (several scorings evaluated in one pass).
    """
    ends, users = bundle.samples[f"{split}_end"], bundle.samples[f"{split}_user"]
    if user_subset is not None:
        keep = np.isin(users, user_subset)
        ends, users = ends[keep], users[keep]
    order = np.argsort(users, kind="stable")
    ends, users = ends[order], users[order]
    hist_sets = hist_sets or history_sets(bundle)
    pop = pop or popularity_dict(bundle)
    tracks = bundle.sessions["sess_tracks"]
    samples = defaultdict(list)
    single = False
    for s in range(0, len(ends), batch_size):
        e, u = ends[s:s + batch_size], users[s:s + batch_size]
        ctx = actr(u, e) if actr is not None else None
        with torch.no_grad():
            scores = score_fn(e, u, ctx)
        if not isinstance(scores, dict):
            single, scores = True, {"_": scores}
        for name, sc in scores.items():
            top = topk_ids(sc, k)
            for i in range(len(e)):
                gt = tracks[e[i]]
                samples[name].append({"user": int(u[i]), "end": int(e[i]), "ranked": top[i].tolist(),
                                      "gt": set(gt[gt > 0].tolist()), "history": hist_sets[u[i]],
                                      "popularity": pop})
        if progress:
            progress(s + len(e), len(ends))
    if single:
        return aggregate(samples["_"], k), samples["_"]
    return ({n: aggregate(v, k) for n, v in samples.items()}, dict(samples))
