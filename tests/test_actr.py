"""Edge cases of the ACT-R components."""
import numpy as np
import pytest
import scipy.sparse as sp

from reacta.actr.base_level import base_level, normalize, raw_activation
from reacta.actr.partial_matching import partial_matching
from reacta.actr.spreading import correlation_matrix, spreading_all_items, spreading_session


def test_raw_activation_ignores_future_and_present():
    assert raw_activation([1.0, 5.0, 10.0], t_ref=5.0, alpha=0.5) == pytest.approx(4 ** -0.5)


def test_track_without_history_has_zero_raw():
    assert raw_activation([], t_ref=3.0, alpha=0.5) == 0.0


def test_empty_history_returns_empty():
    uniq, raw, bl = base_level([], [], t_ref=10.0)
    assert uniq.size == 0 and raw.size == 0 and bl.size == 0


def test_bl_sums_to_one_with_and_without_log():
    ids = np.array([1, 1, 2, 3])
    times = np.array([1.0, 5.0, 5.0, 7.0])
    for use_log in (False, True):
        _, _, bl = base_level(ids, times, 9.0, 0.5, use_log)
        assert bl.sum() == pytest.approx(1.0)


def test_log_normalisation_is_proportional():
    raw = np.array([1.0, 3.0])
    assert np.allclose(normalize(raw, use_log=True), [0.25, 0.75])


def test_recency_and_frequency_increase_bl():
    ids = np.array([1, 2, 2])
    times = np.array([8.0, 1.0, 2.0])
    uniq, raw, _ = base_level(ids, times, 9.0)
    raw = dict(zip(uniq.tolist(), raw))
    assert raw[1] > raw[2]  # recent single listen beats two old listens here


def test_correlation_isolated_track_has_zero_row():
    F = sp.csr_matrix(np.array([[0, 1, 0], [1, 0, 0], [0, 0, 0]], dtype=float))
    C = correlation_matrix(F).toarray()
    assert np.all(C[2] == 0) and np.all(C[:, 2] == 0)
    assert np.isfinite(C).all()


def test_spreading_first_session_has_no_previous():
    C = correlation_matrix(sp.eye(3, format="csr"))
    out = spreading_session(np.array([0, 1, -1]), np.array([-1, -1, -1]), C)
    assert np.all(out == 0)


def test_spreading_all_items_matches_pairwise():
    rng = np.random.default_rng(0)
    F = sp.csr_matrix(rng.integers(0, 3, size=(5, 5)).astype(float))
    C = correlation_matrix(F)
    prev = np.array([1, 3])
    allv = spreading_all_items(prev, C.T.tocsr())
    Cd = C.toarray()
    assert np.allclose(allv, Cd[:, prev].sum(1))


def test_partial_matching_empty_previous_session():
    assert partial_matching(np.ones(3), np.zeros((0, 3))) == 0.0


def test_gpu_session_features_match_reference():
    import torch
    from reacta.data.actr_features import user_session_features, target_history
    rng = np.random.default_rng(1)
    n, K = 12, 4
    ts = np.cumsum(rng.integers(100, 5000, size=n)).astype(float)
    tracks = rng.integers(1, 9, size=(n, K))
    tracks[3, 2:] = 0  # padded slots
    for use_log in (False, True):
        feats = user_session_features(ts, tracks, 0.5, use_log, num_favs=3, device="cpu")
        for j in [1, 5, 11]:
            ids = tracks[:j][tracks[:j] > 0]
            times = np.repeat(ts[:j], K)[tracks[:j].reshape(-1) > 0]
            uniq, raw, bl = base_level(ids, times, ts[j], 0.5, use_log)
            ref = dict(zip(uniq.tolist(), bl))
            for k in range(K):
                t = tracks[j, k]
                if t == 0:
                    continue
                assert feats["hist_bl"][j, k] == pytest.approx(ref.get(t, 0.0), rel=1e-4, abs=1e-6)
            # favourites are the top history tracks by BL
            top = sorted(ref.items(), key=lambda x: -x[1])[:3]
            assert feats["fav_bl"][j, 0] == pytest.approx(top[0][1], rel=1e-4)
        _, bl_t, _ = target_history(ts, tracks, [11], 0.5, use_log, "cpu")
        assert float(bl_t.sum()) == pytest.approx(1.0, rel=1e-4)
    # session-level BL sums to one over the session's tracks that have history
    feats = user_session_features(ts, tracks, 0.5, True, 3, "cpu")
    s = feats["sess_bl"][5]
    assert s.sum() == pytest.approx(1.0, rel=1e-4)


def test_cooccurrence_counts_previous_session_once():
    from reacta.data.cooccurrence import build_cooccurrence
    # one user, sessions: [1,2], [3,3], [1,1]  (internal ids, 0 = pad)
    sess = np.array([[1, 2], [3, 3], [1, 1]])
    F = build_cooccurrence(sess, np.array([0, 3]), np.array([3]), n_items=3).toarray()
    # session 2 (tracks 3,3) after [1,2]: F[3,1] += 2, F[3,2] += 2 (current not deduped)
    assert F[2, 0] == 2 and F[2, 1] == 2
    # session 3 (tracks 1,1) after [3,3]: previous deduped -> F[1,3] += 2
    assert F[0, 2] == 2
    assert F.sum() == 6
