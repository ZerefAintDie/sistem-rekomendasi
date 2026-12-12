"""Numbers from the hand-computed example (CLAUDE.md Sec. 10), tolerance 1e-3."""
import numpy as np
import pytest

from reacta.explain.toy_example import compute

TOL = 1e-3


@pytest.fixture(scope="module")
def toy():
    return compute()


def test_degree_and_correlation(toy):
    assert np.allclose(toy["D"], [4, 3, 2])
    C = toy["C"]
    expected = {(0, 0): 0.500, (0, 1): 0.289, (0, 2): 0.354,
                (1, 0): 0.289, (1, 1): 0.667, (1, 2): 0.0}
    for (i, j), v in expected.items():
        assert C[i, j] == pytest.approx(v, abs=TOL)


def test_session_s3_at_t9(toy):
    t9 = toy["t9"]
    assert t9["bl_raw"]["A"] == pytest.approx(0.801, abs=TOL)
    assert t9["bl_raw"]["B"] == pytest.approx(0.447, abs=TOL)
    assert t9["bl"]["A"] == pytest.approx(0.587, abs=TOL)
    assert t9["bl"]["B"] == pytest.approx(0.413, abs=TOL)
    assert t9["spr"]["A"] == pytest.approx(0.789, abs=TOL)
    assert t9["spr"]["B"] == pytest.approx(0.956, abs=TOL)
    assert t9["p"]["A"] == pytest.approx(1.11, abs=TOL)
    assert t9["p"]["B"] == pytest.approx(0.95, abs=TOL)
    assert t9["w"]["A"] == pytest.approx(0.524, abs=TOL)
    assert t9["w"]["B"] == pytest.approx(0.476, abs=TOL)
    assert np.allclose(t9["m_s3"], [0.657, 0.290, 0.052], atol=TOL)


def test_target_t10(toy):
    t10 = toy["t10"]
    assert t10["bl"]["A"] == pytest.approx(0.510, abs=TOL)
    assert t10["bl"]["B"] == pytest.approx(0.365, abs=TOL)
    assert t10["bl"]["C"] == pytest.approx(0.125, abs=TOL)
    assert t10["spr"]["C"] == pytest.approx(0.354, abs=TOL)
    for k, v in {"A": 0.52, "B": 0.45, "C": 0.21, "D": 0.56}.items():
        assert t10["p"][k] == pytest.approx(v, abs=TOL)
    for k, v in {"A": 1.819, "B": 1.771, "D": 1.060, "C": 0.689}.items():
        assert t10["scores"][k] == pytest.approx(v, abs=TOL)
    assert t10["ranking"] == ["A", "B", "D", "C"]


def test_evaluation(toy):
    e = toy["eval"]
    assert e["recall@2"] == pytest.approx(0.50, abs=TOL)
    assert e["ndcg@2"] == pytest.approx(0.613, abs=TOL)
    assert e["ndcg@3"] == pytest.approx(0.920, abs=TOL)
    assert e["ndcg_exp@3"] == pytest.approx(0.50, abs=TOL)
    assert e["rep_bias@2"] == pytest.approx(50.0, abs=0.1)
    assert e["rep_bias@3"] == pytest.approx(16.7, abs=0.1)
