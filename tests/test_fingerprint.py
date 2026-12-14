import numpy as np

from reacta.explain.fingerprint import build_index, fingerprint, fingerprints_for


def _index(seed=0, n=200, d=128):
    rng = np.random.default_rng(seed)
    E = rng.normal(size=(n, d)).astype(np.float32)
    return build_index(np.arange(1000, 1000 + n), E), E


def test_shape_and_range():
    idx, _ = _index()
    fp = fingerprint(idx, 1005)
    assert 0 <= fp["hue"] < 360
    assert len(fp["cells"]) == 16
    assert all(-2 <= c <= 2 for c in fp["cells"])


def test_unknown_track_has_no_fingerprint():
    idx, _ = _index()
    assert fingerprint(idx, 5) is None


def test_identical_embeddings_give_identical_fingerprints():
    idx, E = _index()
    idx.E[7] = idx.E[3]
    assert fingerprint(idx, 1003) == fingerprint(idx, 1007)


def test_trace_ids_are_collected_as_strings():
    idx, _ = _index()
    tr = {"input": {"sessions": [{"tracks": [1001, 1002]}], "ground_truth": [1003]},
          "scores": {"rows": [{"track": 1004}]}, "actr": {"tracks": [{"track": "A"}]}}
    assert set(fingerprints_for(idx, tr)) == {"1001", "1002", "1003", "1004"}
