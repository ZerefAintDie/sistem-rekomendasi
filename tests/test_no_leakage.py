"""F/C, popularity, training windows and ACT-R features must not see target sessions."""
from pathlib import Path

import numpy as np
import pytest

from reacta.data.actr_features import user_session_features
from reacta.data.cooccurrence import build_cooccurrence
from reacta.data.popularity import global_popularity, user_track_sets
from reacta.data.sequences import build_samples, window

N_ITEMS, K, SPAN = 30, 4, 20


def _synthetic(seed=0, n_users=3):
    rng = np.random.default_rng(seed)
    lens = rng.integers(60, 90, size=n_users)
    ptr = np.concatenate([[0], np.cumsum(lens)])
    tracks = rng.integers(1, N_ITEMS + 1, size=(ptr[-1], K)).astype(np.int32)
    return ptr, tracks


def _scramble_targets(ptr, tracks, seed=1):
    rng = np.random.default_rng(seed)
    t2 = tracks.copy()
    for u in range(len(ptr) - 1):
        a, b = ptr[u + 1] - SPAN, ptr[u + 1]
        t2[a:b] = rng.integers(1, N_ITEMS + 1, size=(SPAN, K))
    return t2


def test_cooccurrence_ignores_valid_and_test_sessions():
    ptr, tracks = _synthetic()
    n_train = np.diff(ptr) - SPAN
    F1 = build_cooccurrence(tracks, ptr, n_train, N_ITEMS).toarray()
    F2 = build_cooccurrence(_scramble_targets(ptr, tracks), ptr, n_train, N_ITEMS).toarray()
    assert np.array_equal(F1, F2)


def test_popularity_ignores_valid_and_test_sessions():
    ptr, tracks = _synthetic()
    n_train = np.diff(ptr) - SPAN
    p1 = global_popularity(*user_track_sets(tracks, ptr, n_train), N_ITEMS)
    p2 = global_popularity(*user_track_sets(_scramble_targets(ptr, tracks), ptr, n_train), N_ITEMS)
    assert np.array_equal(p1, p2)


def test_training_windows_stay_before_targets():
    ptr, _ = _synthetic()
    smp = build_samples(ptr, seq_len=30, step=20, n_valid=10, n_test=10, split_seed=0)
    inp, pos = window(smp["train_end"], 30)
    for u, row_in, row_pos in zip(smp["train_user"], inp, pos):
        first_target = ptr[u + 1] - SPAN
        assert row_pos.max() < first_target and row_in.min() >= ptr[u]
    # valid and test targets are disjoint and cover the last 20 sessions
    for u in range(len(ptr) - 1):
        v = set(smp["valid_end"][smp["valid_user"] == u])
        t = set(smp["test_end"][smp["test_user"] == u])
        assert not v & t and len(v | t) == SPAN


def test_features_of_a_session_do_not_use_its_own_tracks():
    ptr, tracks = _synthetic(n_users=1)
    ts = np.cumsum(np.full(len(tracks), 3600.0))
    f1 = user_session_features(ts, tracks, 0.5, True, 5, "cpu")
    t2 = tracks.copy()
    t2[-1] = [1, 2, 3, 4]   # change the last (target) session only
    f2 = user_session_features(ts, t2, 0.5, True, 5, "cpu")
    # favourites / m_long inputs at the target come from earlier sessions only
    assert np.array_equal(f1["fav_ids"][-1], f2["fav_ids"][-1])
    assert np.allclose(f1["fav_bl"][-1], f2["fav_bl"][-1])
    # and nothing about earlier sessions changes
    assert np.allclose(f1["hist_bl"][:-1], f2["hist_bl"][:-1])


PROCESSED = Path(__file__).resolve().parents[1] / "data" / "processed"


@pytest.mark.skipif(not (PROCESSED / "samples.npz").exists(), reason="no processed data")
def test_processed_bundle_has_no_leakage():
    from reacta.data.processed import load_bundle
    b = load_bundle(PROCESSED)
    ptr, smp = b.sessions["user_ptr"], b.samples
    first_target = ptr[1:] - SPAN
    _, pos = window(smp["train_end"], 30)
    assert (pos.max(1) < first_target[smp["train_user"]]).all()
    # popularity equals a recount from training sessions only
    p = global_popularity(*user_track_sets(b.sessions["sess_tracks"], ptr, smp["n_train"]),
                          b.n_items)
    assert np.allclose(p, b.popularity["popularity"])
