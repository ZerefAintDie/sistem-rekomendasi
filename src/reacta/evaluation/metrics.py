"""The 8 evaluation metrics (paper Sec. 4.2.2), following the official code
(au2actr/eval/metrics/*.py):

- Recall, NDCG on the full ground-truth session.
- *_Rep / *_Exp: ground truth restricted to tracks that are / are not in the
  user's training history; target sessions with an empty restricted set are
  skipped.
- Scores are averaged per user first, then over users.
- RepBias = (share of recommended tracks that are repeats) - RepRatio-GT, in %.
- PopBias = mean global popularity (share of users who listened to the track in
  training data) of the recommended tracks, in %. The paper text says "median
  rank", the official code computes this mean; we follow the code.
"""
from collections import defaultdict

import numpy as np


def dcg(hits: np.ndarray) -> float:
    hits = np.asarray(hits, dtype=np.float64)
    if hits.size == 0:
        return 0.0
    return float(np.sum(hits / np.log2(np.arange(2, hits.size + 2))))


def recall_at_k(ranked, gt, k: int) -> float:
    gt = set(gt)
    if not gt:
        return float("nan")
    hits = sum(1 for v in list(ranked)[:k] if v in gt)
    return hits / len(gt)


def ndcg_at_k(ranked, gt, k: int) -> float:
    gt = set(gt)
    if not gt:
        return float("nan")
    hits = np.array([1.0 if v in gt else 0.0 for v in list(ranked)[:k]])
    ideal = dcg(np.ones(min(len(gt), k)))
    return dcg(hits) / ideal


def split_gt(gt, history) -> tuple[set, set]:
    """(repeat part, exploration part) of a ground-truth session."""
    gt = set(gt)
    rep = {v for v in gt if v in history}
    return rep, gt - rep


def repeat_ratio(items, history) -> float:
    items = list(items)
    if not items:
        return float("nan")
    return sum(1 for v in items if v in history) / len(items)


def rep_bias_at_k(ranked, gt, history, k: int) -> float:
    """(repeat share in top-k) - (repeat share in ground truth), in %."""
    rec = repeat_ratio(list(ranked)[:k], history)
    ref = repeat_ratio(set(gt), history)
    return 100.0 * (rec - ref)


def pop_at_k(ranked, popularity: dict, k: int) -> float:
    vals = [popularity[v] for v in list(ranked)[:k] if v in popularity]
    return float(np.mean(vals)) if vals else float("nan")


def session_metrics(ranked, gt, history, popularity: dict, k: int) -> dict:
    """All per-session values for one recommendation (used by the UI trace)."""
    rep, exp = split_gt(gt, history)
    return {
        "recall": recall_at_k(ranked, gt, k),
        "ndcg": ndcg_at_k(ranked, gt, k),
        "recall_rep": recall_at_k(ranked, rep, k),
        "ndcg_rep": ndcg_at_k(ranked, rep, k),
        "recall_exp": recall_at_k(ranked, exp, k),
        "ndcg_exp": ndcg_at_k(ranked, exp, k),
        "rep_ratio_rec": repeat_ratio(list(ranked)[:k], history),
        "rep_ratio_gt": repeat_ratio(set(gt), history),
        "pop": pop_at_k(ranked, popularity, k),
    }


METRIC_KEYS = ["ndcg", "recall", "ndcg_rep", "recall_rep", "ndcg_exp",
               "recall_exp", "rep_bias", "pop_bias"]


def aggregate(samples: list[dict], k: int = 10) -> dict:
    """Aggregate session-level results.

    samples: dicts with keys user, ranked, gt, history (set), popularity (dict).
    Returns the 8 metrics in % plus rep_ratio_gt / rep_ratio_rec.
    """
    per_user = defaultdict(lambda: defaultdict(list))
    for s in samples:
        m = session_metrics(s["ranked"], s["gt"], s["history"], s["popularity"], k)
        for key, val in m.items():
            if not np.isnan(val):
                per_user[s["user"]][key].append(val)
    out = {}
    keys = ["recall", "ndcg", "recall_rep", "ndcg_rep", "recall_exp", "ndcg_exp",
            "rep_ratio_rec", "rep_ratio_gt", "pop"]
    for key in keys:
        user_means = [np.mean(d[key]) for d in per_user.values() if d[key]]
        out[key] = 100.0 * float(np.mean(user_means)) if user_means else 0.0
    out["rep_bias"] = out["rep_ratio_rec"] - out["rep_ratio_gt"]
    out["pop_bias"] = out.pop("pop")
    out["n_users"] = len(per_user)
    out["n_sessions"] = len(samples)
    return out
