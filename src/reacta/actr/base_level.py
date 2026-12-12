"""ACT-R base-level component (paper Eq. 1).

BL_v = softmax_v( sum_k (t_s - t_k)^(-alpha) )

The softmax runs over every track of the user's history at reference time t_s
(official code: one softmax over all history tracks at the target session).
`use_log=True` reproduces the official code, which applies log() before the
softmax (equivalent to dividing raw values by their sum).
"""
from dataclasses import dataclass

import numpy as np


def softmax(x: np.ndarray) -> np.ndarray:
    x = np.asarray(x, dtype=np.float64)
    if x.size == 0:
        return x
    e = np.exp(x - x.max())
    return e / e.sum()


def raw_activation(times, t_ref: float, alpha: float) -> float:
    """sum_k (t_ref - t_k)^(-alpha) over listens strictly before t_ref."""
    times = np.asarray(times, dtype=np.float64)
    dt = t_ref - times[times < t_ref]
    if dt.size == 0:
        return 0.0
    return float(np.sum(np.power(dt, -alpha)))


def normalize(raw: np.ndarray, use_log: bool = False) -> np.ndarray:
    raw = np.asarray(raw, dtype=np.float64)
    if use_log:
        return softmax(np.log(raw))
    return softmax(raw)


def base_level(track_ids, times, t_ref: float, alpha: float = 0.5,
               use_log: bool = False):
    """Vectorised BL for a user's history.

    track_ids, times: one entry per listen (same length), all before t_ref.
    Returns (unique_tracks, raw_sum, bl) sorted by track id.
    """
    track_ids = np.asarray(track_ids)
    times = np.asarray(times, dtype=np.float64)
    keep = times < t_ref
    track_ids, times = track_ids[keep], times[keep]
    if track_ids.size == 0:
        return track_ids, np.zeros(0), np.zeros(0)
    contrib = np.power(t_ref - times, -alpha)
    uniq, inv = np.unique(track_ids, return_inverse=True)
    raw = np.bincount(inv, weights=contrib, minlength=uniq.size)
    return uniq, raw, normalize(raw, use_log)


@dataclass
class BaseLevelTrace:
    track: object
    listen_times: list
    raw: float
    bl: float


def base_level_trace(track_ids, times, t_ref: float, alpha: float = 0.5,
                     use_log: bool = False) -> list[BaseLevelTrace]:
    """Per-track BL with the listen times that produced it (for the UI trace)."""
    track_ids = np.asarray(track_ids)
    times = np.asarray(times, dtype=np.float64)
    uniq, raw, bl = base_level(track_ids, times, t_ref, alpha, use_log)
    out = []
    for tid, r, b in zip(uniq, raw, bl):
        lt = times[(track_ids == tid) & (times < t_ref)]
        out.append(BaseLevelTrace(track=tid.item() if hasattr(tid, "item") else tid,
                                  listen_times=sorted(lt.tolist()), raw=float(r), bl=float(b)))
    return out
