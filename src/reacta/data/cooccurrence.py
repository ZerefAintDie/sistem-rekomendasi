"""F (co-occurrence between consecutive sessions) and C = D^-1/2 F D^-1/2.

Training sessions only (the first n_train sessions of each user). Follows
official adjmat.py: tracks of the previous session are counted once, tracks of
the current session are not deduplicated, and a track paired with itself is
skipped. F is 0-based: F[i-1, j-1] for internal ids i (current) and j (previous).
"""
import numpy as np
import scipy.sparse as sp

from reacta.actr.spreading import correlation_matrix


def build_cooccurrence(sess_tracks: np.ndarray, user_ptr: np.ndarray, n_train: np.ndarray,
                       n_items: int) -> sp.csr_matrix:
    rows, cols = [], []
    for u in range(len(user_ptr) - 1):
        a = int(user_ptr[u])
        for s in range(a + 1, a + int(n_train[u])):
            prev = np.unique(sess_tracks[s - 1])
            prev = prev[prev > 0]
            cur = sess_tracks[s]
            cur = cur[cur > 0]
            if not len(prev) or not len(cur):
                continue
            r = np.repeat(cur, len(prev))
            c = np.tile(prev, len(cur))
            keep = r != c
            rows.append(r[keep])
            cols.append(c[keep])
    if rows:
        r = np.concatenate(rows).astype(np.int64) - 1
        c = np.concatenate(cols).astype(np.int64) - 1
    else:
        r = c = np.zeros(0, dtype=np.int64)
    F = sp.coo_matrix((np.ones(len(r)), (r, c)), shape=(n_items, n_items)).tocsr()
    F.sum_duplicates()
    return F


def build_correlation(F: sp.spmatrix) -> sp.csr_matrix:
    C = correlation_matrix(F)
    C.eliminate_zeros()
    return C
