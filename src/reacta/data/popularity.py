"""Per-user training track sets, global popularity and the variant-P negative distribution."""
import numpy as np


def user_track_sets(sess_tracks: np.ndarray, user_ptr: np.ndarray, n_train: np.ndarray):
    """Unique tracks heard in each user's training sessions (CSR-like ptr + sorted ids)."""
    parts, lens = [], []
    for u in range(len(user_ptr) - 1):
        a = int(user_ptr[u])
        t = np.unique(sess_tracks[a:a + int(n_train[u])])
        t = t[t > 0]
        parts.append(t)
        lens.append(len(t))
    ptr = np.concatenate([[0], np.cumsum(lens)]).astype(np.int64)
    tracks = np.concatenate(parts).astype(np.int32) if parts else np.zeros(0, np.int32)
    return ptr, tracks


def global_popularity(train_ptr: np.ndarray, train_tracks: np.ndarray, n_items: int) -> np.ndarray:
    """[N+1] share of users that heard each track in training (index 0 = pad = 0)."""
    n_users = len(train_ptr) - 1
    counts = np.bincount(train_tracks, minlength=n_items + 1).astype(np.float64)
    counts[0] = 0.0
    return counts / max(n_users, 1)


def negative_probs(popularity: np.ndarray, alpha: float) -> np.ndarray:
    """p(v) ∝ popularity^alpha; tracks never heard in training (and pad) get 0."""
    p = np.where(popularity > 0, np.power(np.maximum(popularity, 1e-300), alpha), 0.0)
    p[0] = 0.0
    return p / p.sum()
