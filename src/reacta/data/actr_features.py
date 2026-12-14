"""Per-session ACT-R features, vectorised per user (torch, CPU or GPU).

For session r of a user, with the sessions j < r as history:
  raw[r, v]  = sum_{j<r} count_j(v) * (ts[r] - ts[j])^-alpha        (Eq. 1 before softmax)
  hist_bl    = raw normalised over all history tracks at ts[r]       (score / L_ACTR target)
  sess_bl    = raw normalised over the slots of session r            (Eq. 1 inside the session)
  fav_ids/bl = top-num_favs history tracks by hist_bl at ts[r]       (m_long, PISA)
  spr[r, k]  = sum_{slots v' of session r-1} C[v_rk, v']             (Eq. 2; 0 for the first session)
Normalisation: use_log -> softmax(ln raw) = raw / sum(raw); otherwise softmax(raw)
over the tracks with history. Tracks without history get 0.
"""
import numpy as np
import scipy.sparse as sp
import torch


def _recency_weights(ts: torch.Tensor, ref: torch.Tensor, alpha: float) -> torch.Tensor:
    """W[r, j] = (ref[r] - ts[j])^-alpha for ts[j] < ref[r], else 0."""
    dt = ref[:, None] - ts[None, :]
    pos = dt > 0
    return torch.where(pos, dt.clamp_min(1e-12).pow(-alpha), torch.zeros_like(dt))


def _normalize_rows(raw: torch.Tensor, use_log: bool) -> torch.Tensor:
    """Normalise each row over its entries with raw > 0 (others stay 0)."""
    has = raw > 0
    if use_log:
        tot = raw.sum(-1, keepdim=True)
        return torch.where(tot > 0, raw / tot.clamp_min(1e-300), torch.zeros_like(raw))
    x = torch.where(has, raw, torch.full_like(raw, -float("inf")))
    mx = x.max(-1, keepdim=True).values
    mx = torch.where(torch.isfinite(mx), mx, torch.zeros_like(mx))
    e = torch.where(has, torch.exp(x - mx), torch.zeros_like(raw))
    tot = e.sum(-1, keepdim=True)
    return torch.where(tot > 0, e / tot.clamp_min(1e-300), torch.zeros_like(raw))


def _counts(tracks: np.ndarray):
    """uniq internal ids [M] and per-session listen counts [n, M] (+ slot -> column index)."""
    flat = tracks.reshape(-1)
    real = flat > 0
    uniq, inv = np.unique(flat[real], return_inverse=True)
    n, K = tracks.shape
    col = np.full(flat.shape, -1, dtype=np.int64)
    col[real] = inv
    cnt = np.zeros((n, len(uniq)), dtype=np.float64)
    np.add.at(cnt, (np.repeat(np.arange(n), K)[real], inv), 1.0)
    return uniq, cnt, col.reshape(n, K)


def user_session_features(ts: np.ndarray, tracks: np.ndarray, alpha: float, use_log: bool,
                          num_favs: int, device="cpu") -> dict:
    """ts [n] (seconds), tracks [n, K] internal ids -> dict of float32/int32 arrays."""
    n, K = tracks.shape
    uniq, cnt, col = _counts(tracks)
    M = len(uniq)
    t = torch.as_tensor(np.asarray(ts, dtype=np.float64), device=device)
    W = _recency_weights(t, t, alpha)                                     # [n, n]
    raw = W @ torch.as_tensor(cnt, device=device)                         # [n, M]
    hist = _normalize_rows(raw, use_log)

    colt = torch.as_tensor(col, device=device)
    safe = colt.clamp_min(0)
    real = colt >= 0
    raw_slot = torch.where(real, torch.gather(raw, 1, safe), torch.zeros((n, K), dtype=raw.dtype, device=device))
    hist_slot = torch.where(real, torch.gather(hist, 1, safe), torch.zeros_like(raw_slot))
    sess_bl = _normalize_rows(raw_slot, use_log)

    nf = min(num_favs, M)
    fav_ids = np.zeros((n, num_favs), dtype=np.int32)
    fav_bl = np.zeros((n, num_favs), dtype=np.float32)
    if nf:
        hn = hist.cpu().numpy()
        order = np.argsort(-hn, axis=1, kind="stable")[:, :nf]
        vals = np.take_along_axis(hn, order, 1)
        ids = uniq[order]
        ids[vals <= 0] = 0
        vals[vals <= 0] = 0
        fav_ids[:, :nf] = ids
        fav_bl[:, :nf] = vals
    return {"raw": raw_slot.cpu().numpy().astype(np.float32),
            "sess_bl": sess_bl.cpu().numpy().astype(np.float32),
            "hist_bl": hist_slot.cpu().numpy().astype(np.float32),
            "fav_ids": fav_ids, "fav_bl": fav_bl}


def target_history(ts: np.ndarray, tracks: np.ndarray, rows, alpha: float, use_log: bool,
                   device="cpu"):
    """BL over the user's whole history at the start of the sessions `rows` (local indices).

    Returns (uniq [M] internal ids, bl [R, M] tensor, raw [R, M] tensor); history of
    row r = sessions before r.
    """
    rows = np.asarray(rows, dtype=np.int64)
    hi = int(rows.max()) if len(rows) else 0
    uniq, cnt, _ = _counts(np.asarray(tracks)[:hi]) if hi > 0 else (np.zeros(0, np.int64), np.zeros((0, 0)), None)
    t = torch.as_tensor(np.asarray(ts, dtype=np.float64)[:hi], device=device)
    ref = torch.as_tensor(np.asarray(ts, dtype=np.float64)[rows], device=device)
    if len(uniq) == 0:
        z = torch.zeros((len(rows), 0), device=device)
        return uniq, z, z
    raw = _recency_weights(t, ref, alpha) @ torch.as_tensor(cnt, device=device)
    bl = _normalize_rows(raw, use_log)
    return uniq, bl.float(), raw.float()


def session_spread(sess_tracks: np.ndarray, user_ptr: np.ndarray, C: sp.spmatrix, device="cpu",
                   chunk: int = 100_000) -> np.ndarray:
    """SPR for every slot of every session, from the previous session of the same user."""
    C = sp.csr_matrix(C)
    S, K = sess_tracks.shape
    out = np.zeros((S, K), dtype=np.float32)
    first = np.zeros(S, dtype=bool)
    first[np.asarray(user_ptr[:-1], dtype=np.int64)] = True
    for a in range(0, S, chunk):
        b = min(S, a + chunk)
        idx = np.arange(a, b)
        idx = idx[~first[idx]]
        if not len(idx):
            continue
        cur = sess_tracks[idx].astype(np.int64)                  # [n, K]
        prev = sess_tracks[idx - 1].astype(np.int64)             # [n, K]
        r = np.repeat(cur, K, axis=1)                            # [n, K*K]: (k, j) pairs
        c = np.tile(prev, (1, K))
        ok = (r > 0) & (c > 0)
        vals = np.zeros(r.shape, dtype=np.float64)
        vals[ok] = np.asarray(C[r[ok] - 1, c[ok] - 1]).ravel()
        out[idx] = vals.reshape(len(idx), K, K).sum(-1).astype(np.float32)
    return out
