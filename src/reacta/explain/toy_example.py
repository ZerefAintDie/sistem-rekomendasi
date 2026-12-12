"""Hand-computed example from the group presentation (CLAUDE.md Sec. 10).

Four tracks A, B, C, D. Given (not learned) weights w_BL=0.5, w_SPR=0.3, w_P=0.2,
normalisation by plain sum (flatten=1), BL without log (as on the slides).
Every number is produced by the project functions, so the test checks the code.
"""
import numpy as np
import scipy.sparse as sp
import torch

from reacta.actr.base_level import base_level, base_level_trace
from reacta.actr.partial_matching import partial_matching, user_partial_matching
from reacta.actr.spreading import correlation_matrix, spreading
from reacta.evaluation.metrics import ndcg_at_k, recall_at_k, rep_bias_at_k
from reacta.models.session_embedding import actr_attention_weights

TRACKS = ["A", "B", "C", "D"]
IDX = {t: i for i, t in enumerate(TRACKS)}
SESSIONS = [(1.0, ["A", "C"]), (4.0, ["A", "B"]), (9.0, ["A", "B"])]
EMB = np.array([[0.8, 0.1, 0.1], [0.5, 0.5, 0.0], [0.1, 0.2, 0.9], [0.7, 0.4, 0.2]])
# Illustrative co-occurrence counts over A, B, C (stand-in for all users' data)
F = np.array([[2, 1, 1], [1, 2, 0], [1, 0, 1]], dtype=float)
W_GIVEN = np.array([0.5, 0.3, 0.2])
M_U = np.array([0.6, 0.3, 0.1])
PRED_D = {"bl": 0.20, "spr": 0.30}   # g() output for the unseen track D
GROUND_TRUTH = ["A", "D"]
ALPHA = 0.5


def _history_before(t_ref):
    ids, times = [], []
    for t, tracks in SESSIONS:
        if t < t_ref:
            ids += [IDX[x] for x in tracks]
            times += [t] * len(tracks)
    return np.array(ids), np.array(times)


def compute() -> dict:
    C = correlation_matrix(sp.csr_matrix(F))
    Cd = C.toarray()
    out = {"F": F, "D": np.asarray(F.sum(axis=1)).ravel(), "C": Cd}

    # --- session s3 (t=9): BL softmax over the tracks of the session (Eq. 1)
    t3, s3 = SESSIONS[2]
    _, s2 = SESSIONS[1]
    ids, times = _history_before(t3)
    s3_idx = [IDX[x] for x in s3]
    bl_trace = {TRACKS[b.track]: b for b in base_level_trace(ids, times, t3, ALPHA)}
    raw_s3 = np.array([bl_trace[x].raw for x in s3])
    bl_s3 = np.exp(raw_s3) / np.exp(raw_s3).sum()
    prev_idx = [IDX[x] for x in s2]
    spr_s3 = np.array([spreading(i, prev_idx, C) for i in s3_idx])
    pm_s3 = np.array([partial_matching(EMB[i], EMB[prev_idx]) for i in s3_idx])
    comps = torch.tensor(np.stack([bl_s3, spr_s3, pm_s3], -1), dtype=torch.float64)
    w = actr_attention_weights(comps, torch.tensor(W_GIVEN), torch.ones(len(s3)), flatten=1.0)
    w = w.numpy()
    m_s3 = (w[:, None] * EMB[s3_idx]).sum(0)
    out["t9"] = {"bl_raw": dict(zip(s3, raw_s3)), "bl": dict(zip(s3, bl_s3)),
                 "spr": dict(zip(s3, spr_s3)), "p": dict(zip(s3, pm_s3)),
                 "w": dict(zip(s3, w)), "m_s3": m_s3}

    # --- target time t=10: BL softmax over the whole history (A, B, C)
    ids, times = _history_before(10.0)
    uniq, raw, bl = base_level(ids, times, 10.0, ALPHA, use_log=False)
    bl10 = {TRACKS[i]: v for i, v in zip(uniq, bl)}
    last = [IDX[x] for x in s3]
    spr10 = {TRACKS[i]: spreading(i, last, C) for i in range(3)}
    p10 = dict(zip(TRACKS, user_partial_matching(M_U, EMB)))
    scores = {}
    for t in TRACKS:
        if t in bl10:          # track in history: real ACT-R values
            scores[t] = bl10[t] + spr10[t] + p10[t]
        else:                  # unseen track: values predicted by g()
            scores[t] = PRED_D["bl"] + PRED_D["spr"] + p10[t]
    ranking = sorted(TRACKS, key=lambda x: -scores[x])
    history = set(bl10)
    out["t10"] = {"bl": bl10, "spr": spr10, "p": p10, "scores": scores, "ranking": ranking}
    out["eval"] = {
        "recall@2": recall_at_k(ranking, GROUND_TRUTH, 2),
        "ndcg@2": ndcg_at_k(ranking, GROUND_TRUTH, 2),
        "ndcg@3": ndcg_at_k(ranking, GROUND_TRUTH, 3),
        "ndcg_exp@3": ndcg_at_k(ranking, set(GROUND_TRUTH) - history, 3),
        "rep_bias@2": rep_bias_at_k(ranking, GROUND_TRUTH, history, 2),
        "rep_bias@3": rep_bias_at_k(ranking, GROUND_TRUTH, history, 3),
    }
    return out


def toy_trace():
    """The hand-computed example as a Trace (source = "contoh hitung tangan")."""
    from reacta.explain.trace_schema import (ActrSection, ActrTrack, EvalSection, InputSection,
                                             NewTrack, NewTrackSection, ScoreRow, ScoreSection,
                                             SessionEmbeddingRow, SessionInfo, SessionSection, Trace)
    r = compute()
    C = r["C"]
    s3 = SESSIONS[2][1]
    inp = InputSection(
        user_id=0, target_session_id=4, target_ts=10, target_iso="t = 10",
        sessions=[SessionInfo(i + 1, i + 1, int(t), f"t = {int(t)}", list(tr))
                  for i, (t, tr) in enumerate(SESSIONS)],
        ground_truth=list(GROUND_TRUTH), user_sessions_total=3, user_events_total=6,
        dataset_events_before_filter=6, dataset_events_after_filter=6,
        dataset_users_before_filter=1, dataset_users_after_filter=1)
    tracks = []
    for t in ["A", "B", "C"]:
        times = [s for s, tr in SESSIONS for x in tr if x == t]
        tracks.append(ActrTrack(
            track=t, in_last_session=t in s3, in_ground_truth=t in GROUND_TRUTH,
            listen_times=times, listen_days_ago=[10 - x for x in times],
            raw=float(sum((10 - x) ** -ALPHA for x in times)), bl=float(r["t10"]["bl"][t]),
            spr=float(r["t10"]["spr"][t]),
            spr_terms=[{"track": v, "c": float(C[IDX[t], IDX[v]])} for v in s3],
            p=float(sum(EMB[IDX[t]] @ EMB[IDX[v]] for v in s3)),
            p_terms=[{"track": v, "dot": float(EMB[IDX[t]] @ EMB[IDX[v]])} for v in s3]))
    actr = ActrSection(t_ref=10, alpha=ALPHA, bl_log=False, n_history_tracks=3,
                       last_session_tracks=list(s3), tracks=tracks,
                       note="Semua lagu riwayat (A, B, C). F diberikan sebagai ilustrasi.")
    t9 = r["t9"]
    sess = SessionSection(
        comp_weights_raw=W_GIVEN.tolist(), comp_weights=W_GIVEN.tolist(), flatten=1.0,
        sessions=[SessionEmbeddingRow(
            position=3, session_id=3, tracks=list(s3),
            bl=[t9["bl"][x] for x in s3], spr=[t9["spr"][x] for x in s3], p=[t9["p"][x] for x in s3],
            w=[t9["w"][x] for x in s3], m_s=t9["m_s3"].tolist(),
            m_s_norm=float(np.linalg.norm(t9["m_s3"])))])
    new = NewTrackSection(tracks=[NewTrack(
        track="D", rank=r["t10"]["ranking"].index("D") + 1, a_v_norm=0.0, a_v_head=[], a_v_dim=0,
        a_v=[], f_a=[], cos_f_m=0.0, g_input_norm=0.0, bl_hat=PRED_D["bl"], spr_hat=PRED_D["spr"])],
        note="Di contoh ini BL̂ dan SPR̂ untuk D diberikan langsung (tanpa audio dan tanpa g).")
    sc = r["t10"]["scores"]
    hist = set(r["t10"]["bl"])
    rows = []
    for rank, t in enumerate(r["t10"]["ranking"], 1):
        seen = t in hist
        rows.append(ScoreRow(rank=rank, track=t,
                             bl=float(r["t10"]["bl"][t]) if seen else PRED_D["bl"],
                             spr=float(r["t10"]["spr"][t]) if seen else PRED_D["spr"],
                             p=float(r["t10"]["p"][t]), source="riwayat" if seen else "tebakan g",
                             score=float(sc[t]), repeat=seen, hit=t in GROUND_TRUTH))
    e = r["eval"]
    metrics = {"recall@2": 100 * e["recall@2"], "ndcg@2": 100 * e["ndcg@2"],
               "ndcg@3": 100 * e["ndcg@3"], "ndcg_exp@3": 100 * e["ndcg_exp@3"],
               "rep_bias@2": e["rep_bias@2"], "rep_bias@3": e["rep_bias@3"]}
    ev = EvalSection(k=3, top=rows[:3], metrics=metrics, ground_truth=list(GROUND_TRUTH),
                     ground_truth_repeat=[t for t in GROUND_TRUTH if t in hist])
    return Trace(source="contoh hitung tangan", model_name="contoh 4 lagu", checkpoint="",
                 input=inp, actr=actr, session=sess, user=None, new_tracks=new,
                 scores=ScoreSection(mode="paper", rows=rows, n_candidates=4, n_seen=3),
                 evaluation=ev,
                 notes=["Bobot w_BL=0,5, w_SPR=0,3, w_P=0,2 diberikan, bukan dilatih; normalisasi = bagi jumlah.",
                        "BL tanpa ln (sesuai slide). m_u ≈ [0,6; 0,3; 0,1] diberikan, tanpa Transformer.",
                        "Waktu dalam satuan contoh (t = 1, 4, 9, 10), bukan detik."])
