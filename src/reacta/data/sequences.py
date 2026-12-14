"""User filter, train/valid/test targets and 30-session windows.

- The last n_valid + n_test sessions of each user are targets. Which offsets are
  validation is drawn once with np.random.seed(split_seed) and shared by all users
  (official dataset.py); the rest are test.
- Training windows end at local session n-22, n-42, ... while > seq_len
  (official samples_step), so they never touch the target sessions.
- A sample is (user, end): `end` is the global index of the predicted session;
  its input is the seq_len sessions right before it.
"""
import numpy as np

from reacta.data.extract_sample import user_hash


def filter_users(ses: dict, min_sessions: int, max_users: int | None, seed: int) -> dict:
    ptr = ses["user_ptr"]
    n = np.diff(ptr)
    keep = np.flatnonzero(n >= min_sessions)
    if max_users and len(keep) > max_users:
        h = np.array([user_hash(int(u), seed) for u in ses["user_ids"][keep]], dtype=np.uint64)
        keep = np.sort(keep[np.argsort(h, kind="stable")[:max_users]])
    rows = np.concatenate([np.arange(ptr[u], ptr[u + 1]) for u in keep]) if len(keep) else np.zeros(0, int)
    out = {"user_ids": ses["user_ids"][keep],
           "user_ptr": np.concatenate([[0], np.cumsum(n[keep])]).astype(np.int64)}
    for k in ("sess_ids", "sess_ts", "sess_tracks"):
        out[k] = ses[k][rows]
    return out


def split_offsets(n_valid: int, n_test: int, split_seed: int):
    span = n_valid + n_test
    np.random.seed(split_seed)
    vidx = np.sort(np.random.choice(span, n_valid, replace=False))
    tidx = np.setdiff1d(np.arange(span), vidx)
    return (vidx - span).astype(np.int64), (tidx - span).astype(np.int64)


def build_samples(user_ptr: np.ndarray, seq_len: int, step: int, n_valid: int, n_test: int,
                  split_seed: int) -> dict:
    v_off, t_off = split_offsets(n_valid, n_test, split_seed)
    span = n_valid + n_test
    tr_u, tr_e, va_u, va_e, te_u, te_e = [], [], [], [], [], []
    n_sess = np.diff(user_ptr)
    for u, (a, n) in enumerate(zip(user_ptr[:-1], n_sess)):
        e = n - span - 2
        while e > seq_len:
            tr_u.append(u)
            tr_e.append(a + e)
            e -= step
        for off in v_off:
            va_u.append(u)
            va_e.append(a + n + off)
        for off in t_off:
            te_u.append(u)
            te_e.append(a + n + off)
    i64 = lambda x: np.asarray(x, dtype=np.int64)  # noqa: E731
    return {"train_user": i64(tr_u), "train_end": i64(tr_e),
            "valid_user": i64(va_u), "valid_end": i64(va_e),
            "test_user": i64(te_u), "test_end": i64(te_e),
            "n_train": i64(n_sess - span), "valid_offsets": v_off, "test_offsets": t_off}


def window(ends: np.ndarray, seq_len: int):
    """Global session indices: inputs [n, L] = end-L .. end-1, next sessions [n, L] = end-L+1 .. end."""
    ends = np.asarray(ends, dtype=np.int64)
    inp = ends[:, None] - seq_len + np.arange(seq_len)[None, :]
    return inp, inp + 1
