"""ACT-R spreading component (paper Eq. 2).

SPR_v = sum_{v' in previous session} C[v, v']

Indexing follows the official code (au2actr/utils/adjmat.py): C[v, v'] links a
track v of the current session to a track v' of the previous session.
F[i, j] counts how often track j appears in the session right before a session
containing track i. C = D^-1/2 F D^-1/2.
"""
import numpy as np
import scipy.sparse as sp


def correlation_matrix(F: sp.spmatrix) -> sp.csr_matrix:
    """C = D^-1/2 F D^-1/2.

    D follows the official normalize_adj(): it is built from the sums over the
    "previous-session" axis, i.e. D_jj = sum_i F_ij. For a symmetric F this is
    identical to the paper's D_ii = sum_j F_ij.
    """
    F = sp.csr_matrix(F, dtype=np.float64)
    d = np.asarray(F.sum(axis=0)).ravel()
    with np.errstate(divide="ignore"):
        d_inv_sqrt = np.power(d, -0.5)
    d_inv_sqrt[~np.isfinite(d_inv_sqrt)] = 0.0
    Dm = sp.diags(d_inv_sqrt)
    return (Dm @ F @ Dm).tocsr()


def spreading(track, prev_tracks, C: sp.spmatrix) -> float:
    """SPR for one track given the tracks of the previous session."""
    C = sp.csr_matrix(C)
    return float(sum(C[track, p] for p in prev_tracks))


def spreading_terms(track, prev_tracks, C: sp.spmatrix) -> list[tuple]:
    """(v', C[v, v']) pairs that are summed into SPR_v (for the UI trace)."""
    C = sp.csr_matrix(C)
    return [(p, float(C[track, p])) for p in prev_tracks]


def spreading_session(tracks: np.ndarray, prev_tracks: np.ndarray,
                      C: sp.csr_matrix, pad: int = -1) -> np.ndarray:
    """SPR for every slot of a padded session (pad slots get 0).

    tracks, prev_tracks: 1-D arrays of 0-based track indices, `pad` = empty.
    """
    out = np.zeros(len(tracks), dtype=np.float64)
    prev = prev_tracks[prev_tracks != pad]
    if prev.size == 0:
        return out
    for i, t in enumerate(tracks):
        if t == pad:
            continue
        out[i] = C[t, prev].sum()
    return out


def spreading_all_items(prev_tracks, C_T: sp.csr_matrix) -> np.ndarray:
    """SPR_v for every catalogue track v, given the previous session.

    C_T is C transposed in CSR so that row v' holds C[:, v'].
    """
    prev = np.asarray(prev_tracks)
    if prev.size == 0:
        return np.zeros(C_T.shape[0])
    return np.asarray(C_T[prev].sum(axis=0)).ravel()
