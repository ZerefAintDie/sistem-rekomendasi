"""Visual fingerprint of a track, drawn from its SVD embedding m_v (display only, no model math).

A fingerprint is a 4 x 4 grid:
- hue: angle of the track in the 2D PCA plane of the whole catalog, so tracks that sit close
  in embedding space get similar hues;
- cell lightness: the 128 dims split into 16 groups of consecutive dims, each group's mean
  z-scored against the catalog, so the pattern shows where this track differs from the average.
"""
from dataclasses import dataclass

import numpy as np

N_CELLS = 16


@dataclass
class FingerprintIndex:
    raw_to_row: dict        # raw track id -> row in E
    E: np.ndarray           # [N, d] SVD embeddings (row i = internal id i + 1)
    pcs: np.ndarray         # [d, 2] first two principal axes of E
    mean: np.ndarray        # [d] catalog mean of E
    cell_mean: np.ndarray   # [16] catalog mean of each group mean
    cell_std: np.ndarray    # [16] catalog std of each group mean


def _groups(E: np.ndarray) -> np.ndarray:
    n, d = E.shape
    usable = d - d % N_CELLS
    return E[:, :usable].reshape(n, N_CELLS, usable // N_CELLS).mean(-1)


def build_index(track_ids: np.ndarray, svd: np.ndarray) -> FingerprintIndex:
    E = np.asarray(svd, dtype=np.float32)
    mean = E.mean(0)
    # Top-2 principal axes from the covariance (d x d), cheap for d = 128.
    cov = np.cov((E - mean).T)
    vals, vecs = np.linalg.eigh(cov)
    pcs = vecs[:, np.argsort(vals)[::-1][:2]]
    g = _groups(E)
    return FingerprintIndex(
        raw_to_row={int(t): i for i, t in enumerate(track_ids)}, E=E, pcs=pcs, mean=mean,
        cell_mean=g.mean(0), cell_std=g.std(0) + 1e-9)


def fingerprint(idx: FingerprintIndex, raw_id: int) -> dict | None:
    """{"hue": 0..359, "cells": 16 ints in -2..2} or None if the track has no embedding."""
    row = idx.raw_to_row.get(int(raw_id))
    if row is None:
        return None
    v = idx.E[row]
    x, y = (v - idx.mean) @ idx.pcs
    hue = int(round(np.degrees(np.arctan2(y, x)))) % 360
    z = (_groups(v[None, :])[0] - idx.cell_mean) / idx.cell_std
    cells = np.clip(np.round(z), -2, 2).astype(int).tolist()
    return {"hue": hue, "cells": cells}


def trace_track_ids(tr: dict) -> set:
    """Every raw track id that a trace dict mentions."""
    ids = set()
    inp = tr.get("input") or {}
    for s in inp.get("sessions", []):
        ids.update(s.get("tracks", []))
    ids.update(inp.get("ground_truth", []))
    a = tr.get("actr") or {}
    ids.update(a.get("last_session_tracks", []))
    ids.update(r["track"] for r in a.get("tracks", []))
    u = tr.get("user") or {}
    ids.update(x["track"] for x in u.get("long_tracks", []))
    ids.update(r["track"] for r in (tr.get("new_tracks") or {}).get("tracks", []))
    ids.update(r["track"] for r in (tr.get("scores") or {}).get("rows", []))
    ids.update(r["track"] for r in (tr.get("evaluation") or {}).get("top", []))
    return {i for i in ids if isinstance(i, (int, np.integer))}


def fingerprints_for(idx: FingerprintIndex, tr: dict) -> dict:
    """{str(raw id): fingerprint} for every track in the trace (JSON keys are strings)."""
    out = {}
    for t in trace_track_ids(tr):
        fp = fingerprint(idx, t)
        if fp is not None:
            out[str(int(t))] = fp
    return out
