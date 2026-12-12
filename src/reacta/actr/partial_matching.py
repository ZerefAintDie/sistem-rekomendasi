"""ACT-R partial matching component.

Eq. 3 (session embedding): P_v = sum_{v' in previous session} m_v . m_v'
Eq. 7 (scoring):           P_v = m_u . m_v
"""
import numpy as np


def partial_matching(m_v: np.ndarray, prev_embs: np.ndarray) -> float:
    prev_embs = np.atleast_2d(prev_embs)
    if prev_embs.size == 0:
        return 0.0
    return float(np.sum(prev_embs @ m_v))


def partial_matching_terms(m_v: np.ndarray, prev_embs: np.ndarray) -> list[float]:
    """Each dot product m_v . m_v' that is summed in Eq. 3 (for the UI trace)."""
    prev_embs = np.atleast_2d(prev_embs)
    return [float(x) for x in prev_embs @ m_v]


def user_partial_matching(m_u: np.ndarray, M: np.ndarray) -> np.ndarray:
    """P_v = m_u . m_v for every row of M."""
    return M @ m_u
