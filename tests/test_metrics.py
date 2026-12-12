import math

import pytest

from reacta.evaluation.metrics import (aggregate, ndcg_at_k, pop_at_k, recall_at_k,
                                       rep_bias_at_k, split_gt)


def test_recall_and_ndcg_perfect():
    assert recall_at_k([1, 2, 3], {1, 2}, 3) == 1.0
    assert ndcg_at_k([1, 2, 3], {1, 2}, 3) == pytest.approx(1.0)


def test_ndcg_single_hit_at_rank_2():
    assert ndcg_at_k([9, 1, 8], {1}, 3) == pytest.approx(1 / math.log2(3))


def test_ideal_dcg_capped_at_k():
    # 3 relevant items but k=2: ideal DCG uses only 2 slots
    assert ndcg_at_k([1, 2], {1, 2, 3}, 2) == pytest.approx(1.0)
    assert recall_at_k([1, 2], {1, 2, 3}, 2) == pytest.approx(2 / 3)


def test_empty_ground_truth_is_nan():
    assert math.isnan(recall_at_k([1], set(), 1))
    assert math.isnan(ndcg_at_k([1], set(), 1))


def test_split_and_rep_bias():
    rep, exp = split_gt({1, 2, 3, 4}, history={1, 2, 3})
    assert rep == {1, 2, 3} and exp == {4}
    # top-2 both repeats (100%) vs GT 75% repeats -> +25
    assert rep_bias_at_k([1, 2, 9], {1, 2, 3, 4}, {1, 2, 3}, 2) == pytest.approx(25.0)


def test_pop():
    assert pop_at_k([1, 2, 3], {1: 0.5, 2: 0.1}, 3) == pytest.approx(0.3)


def test_aggregate_user_mean_then_global():
    pop = {i: 0.1 for i in range(10)}
    samples = [
        {"user": "u1", "ranked": [1, 2], "gt": {1}, "history": {1}, "popularity": pop},
        {"user": "u1", "ranked": [3, 4], "gt": {1}, "history": {1}, "popularity": pop},
        {"user": "u2", "ranked": [5, 6], "gt": {5}, "history": set(), "popularity": pop},
    ]
    res = aggregate(samples, k=2)
    # u1 recall mean = 0.5, u2 = 1.0 -> 75 %
    assert res["recall"] == pytest.approx(75.0)
    # exploration: only u2 has a non-empty exp GT
    assert res["recall_exp"] == pytest.approx(100.0)
    # rep: only u1 -> 50%
    assert res["recall_rep"] == pytest.approx(50.0)
    assert res["pop_bias"] == pytest.approx(10.0)
    assert res["n_users"] == 2
