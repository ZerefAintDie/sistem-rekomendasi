"""Run REACTA for one user and one target session and record every intermediate value."""
from datetime import datetime, timezone

import numpy as np
import torch

from reacta.evaluation.metrics import session_metrics
from reacta.explain.trace_schema import (ActrSection, ActrTrack, EvalSection, InputSection,
                                         NewTrack, NewTrackSection, ScoreRow, ScoreSection,
                                         SessionEmbeddingRow, SessionInfo, SessionSection,
                                         Trace, UserSection)
from reacta.models.session_embedding import EPS

DAY = 86400.0


def _iso(ts: int) -> str:
    return datetime.fromtimestamp(int(ts), tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def _vec(x) -> list:
    return [round(float(v), 6) for v in np.asarray(x).ravel()]


def _cos(a, b) -> float:
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = np.linalg.norm(a) * np.linalg.norm(b)
    return float(a @ b / d) if d > 0 else 0.0


class Tracer:
    def __init__(self, bundle, model, actr, batcher, mcfg, tcfg, checkpoint: str = "",
                 model_name: str = "REACTA"):
        self.b, self.model, self.actr, self.batcher = bundle, model, actr, batcher
        self.mcfg, self.tcfg = mcfg, tcfg
        self.checkpoint, self.model_name = checkpoint, model_name
        self.raw_ids = bundle.embeddings["track_ids"]        # internal id i -> raw id raw_ids[i-1]
        self.C = bundle.C.tocsr()
        self.pop = bundle.popularity["popularity"]
        p, t = bundle.popularity["train_ptr"], bundle.popularity["train_tracks"]
        self.train_ptr, self.train_tracks = p, t

    def raw(self, i: int) -> int:
        return int(self.raw_ids[int(i) - 1])

    def targets(self, u: int, split: str = "test") -> np.ndarray:
        s = self.b.samples
        return np.sort(s[f"{split}_end"][s[f"{split}_user"] == u])

    @torch.no_grad()
    def trace(self, u: int, e: int, top_n: int = 50, n_actr: int = 30, n_new: int = 10) -> Trace:
        b, m, k = self.b, self.model, self.tcfg.top_k
        ses = b.sessions
        tracks, ts, sids = ses["sess_tracks"], ses["sess_ts"], ses["sess_ids"]
        start, stop = ses["user_ptr"][u], ses["user_ptr"][u + 1]
        L = self.mcfg.seq_len
        win = np.arange(e - L, e)
        gt = [int(t) for t in tracks[e] if t > 0]
        train_set = set(self.train_tracks[self.train_ptr[u]:self.train_ptr[u + 1]].tolist())

        # ---------- 1. input
        inp = InputSection(
            user_id=int(ses["user_ids"][u]), target_session_id=int(sids[e]),
            target_ts=int(ts[e]), target_iso=_iso(ts[e]),
            sessions=[SessionInfo(j + 1, int(sids[g]), int(ts[g]), _iso(ts[g]),
                                  [self.raw(t) for t in tracks[g] if t > 0]) for j, g in enumerate(win)],
            ground_truth=[self.raw(t) for t in gt],
            user_sessions_total=int(stop - start), user_events_total=int((tracks[start:stop] > 0).sum()),
            dataset_events_before_filter=int(b.stats["events_in_sample"]),
            dataset_events_after_filter=int(b.stats["events_after_filter"]),
            dataset_users_before_filter=int(b.stats["users_in_sample"]),
            dataset_users_after_filter=int(b.stats["users"]))

        # ---------- model forward
        batch = self.batcher.build(np.array([e]), np.array([u]), with_targets=False)
        out = m.encode(batch)
        ctx = self.actr(np.array([u]), np.array([e]))
        score, parts = m.score(out, ctx, mode="paper", return_parts=True)
        E = m.E.detach().cpu().numpy()

        # ---------- 2. ACT-R at the target time
        bl = ctx["bl"][0].cpu().numpy()
        rawv = ctx["raw"][0].cpu().numpy()
        spr = ctx["spr"][0].cpu().numpy()
        hist = np.flatnonzero(rawv > 0)
        last = [int(t) for t in tracks[e - 1] if t > 0]
        chosen = list(hist[np.argsort(-bl[hist])][:n_actr])
        for t in last + [g for g in gt if rawv[g] > 0]:
            if t not in chosen:
                chosen.append(t)
        prev_rows = np.arange(start, e)
        actr_rows = []
        for t in chosen:
            mask = (tracks[prev_rows] == t)
            times = np.repeat(ts[prev_rows], mask.sum(1)).astype(np.int64)
            actr_rows.append(ActrTrack(
                track=self.raw(t), in_last_session=t in last, in_ground_truth=t in gt,
                listen_times=times.tolist(),
                listen_days_ago=[round((ts[e] - x) / DAY, 2) for x in times],
                raw=float(rawv[t]), bl=float(bl[t]), spr=float(spr[t]),
                spr_terms=[{"track": self.raw(v), "c": float(self.C[t - 1, v - 1])} for v in last],
                p=float(sum(E[t] @ E[v] for v in last)),
                p_terms=[{"track": self.raw(v), "dot": float(E[t] @ E[v])} for v in last]))
        actr_sec = ActrSection(
            t_ref=int(ts[e]), alpha=float(self.mcfg.alpha), bl_log=bool(self.mcfg.bl_log),
            n_history_tracks=int(len(hist)), last_session_tracks=[self.raw(t) for t in last],
            tracks=actr_rows,
            note=(f"{n_actr} lagu riwayat dengan BL tertinggi, ditambah lagu sesi terakhir dan lagu "
                  "ground truth yang punya riwayat."))

        # ---------- 3. session embeddings
        sess = out["session"]
        cw_raw = m.session.comp_weights.detach().cpu().numpy()
        rows = []
        for j, g in enumerate(win):
            real = tracks[g] > 0
            rows.append(SessionEmbeddingRow(
                position=j + 1, session_id=int(sids[g]),
                tracks=[self.raw(t) for t in tracks[g][real]],
                bl=_vec(batch["in_bl"][0, j].cpu().numpy()[real]),
                spr=_vec(batch["in_spr"][0, j].cpu().numpy()[real]),
                p=_vec(sess["pm"][0, j].cpu().numpy()[real]),
                w=_vec(sess["w"][0, j].cpu().numpy()[real]),
                m_s=_vec(sess["m_s"][0, j].cpu().numpy()),
                m_s_norm=float(sess["m_s"][0, j].norm())))
        sess_sec = SessionSection(comp_weights_raw=_vec(cw_raw),
                                  comp_weights=_vec(np.maximum(cw_raw, 0) + EPS),
                                  flatten=float(self.mcfg.flatten_actr), sessions=rows)

        # ---------- 4. user embedding
        us = out["user"]
        att = [a[0].cpu().numpy() for a in us["attention"]]           # [H, T, T] per block
        fav_ids = batch["fav_ids"][0, -1].cpu().numpy()
        fav_bl = batch["fav_bl"][0, -1].cpu().numpy()
        tot = fav_bl.sum()
        m_short = us["m_short"][0, -1].cpu().numpy()
        m_long = us["m_long"][0, -1].cpu().numpy()
        m_u = us["m_u"][0, -1].cpu().numpy()
        m_s_last = sess["m_s"][0, -1].cpu().numpy()
        user_sec = UserSection(
            attention=[[_vec_mat(h) for h in blk] for blk in att],
            attention_last=[[_vec(h[-1]) for h in blk] for blk in att],
            m_short=_vec(m_short), m_long=_vec(m_long),
            long_tracks=[{"track": self.raw(t), "bl": float(w), "weight": float(w / tot) if tot else 0.0}
                         for t, w in zip(fav_ids, fav_bl) if t > 0],
            beta=float(us["beta"][0, -1]), m_u=_vec(m_u), m_s_last=_vec(m_s_last),
            skip_connection=bool(self.mcfg.skip_connection),
            cos={"m_short_m_long": _cos(m_short, m_long), "m_u_m_short": _cos(m_u, m_short),
                 "m_u_m_long": _cos(m_u, m_long), "m_u_m_s_last": _cos(m_u, m_s_last)})

        # ---------- 6. scores (needed to pick the new tracks of section 5)
        s = score[0].cpu().numpy().copy()
        s[0] = -np.inf
        order = np.argsort(-s)
        seen = parts["seen"][0].cpu().numpy()
        P = parts["p"][0].cpu().numpy()
        BL = parts["bl"][0].cpu().numpy()
        SPR = parts["spr"][0].cpu().numpy()
        gt_set = set(gt)

        def row(rank, t):
            return ScoreRow(rank=rank, track=self.raw(t), bl=float(BL[t]), spr=float(SPR[t]),
                            p=float(P[t]), source="riwayat" if seen[t] else "tebakan g",
                            score=float(s[t]), repeat=t in train_set, hit=t in gt_set)
        score_rows = [row(r + 1, t) for r, t in enumerate(order[:top_n])]
        score_sec = ScoreSection(mode="paper", rows=score_rows, n_candidates=int(b.n_items),
                                 n_seen=int(seen[1:].sum()))

        # ---------- 5. new-track path (audio -> f -> g)
        rank_of = np.empty_like(order)
        rank_of[order] = np.arange(1, len(order) + 1)
        new_ids = [t for t in order if not seen[t] and t > 0][:n_new]
        for g in gt:      # also show unseen ground-truth tracks
            if not seen[g] and g not in new_ids:
                new_ids.append(g)
        ids_t = torch.as_tensor(new_ids, device=m.audio.device)
        a = m.audio[ids_t]
        fa = m.f(a)
        m_u_t = us["m_u"][:, -1]
        pred = m.g(fa, m_u_t)
        g_in = torch.cat([fa, m_u_t.expand(len(new_ids), -1)], -1)
        new_rows = []
        for i, t in enumerate(new_ids):
            av = a[i].cpu().numpy()
            new_rows.append(NewTrack(
                track=self.raw(t), rank=int(rank_of[t]), a_v_norm=float(np.linalg.norm(av)),
                a_v_head=_vec(av[:16]), a_v_dim=int(av.size), a_v=_vec(av),
                f_a=_vec(fa[i].cpu().numpy()), cos_f_m=_cos(fa[i].cpu().numpy(), E[t]),
                g_input_norm=float(g_in[i].norm()),
                bl_hat=float(pred[i, 0]), spr_hat=float(pred[i, 1])))
        new_sec = NewTrackSection(tracks=new_rows,
                                  note=f"{n_new} lagu baru dengan skor tertinggi, ditambah lagu baru di ground truth.")

        # ---------- 7. evaluation of this target
        top = [row(r + 1, t) for r, t in enumerate(order[:k])]
        pop = {i: float(self.pop[i]) for i in order[:k] if self.pop[i] > 0}
        met = session_metrics([int(t) for t in order[:k]], gt_set, train_set, pop, k)
        metrics = {key: (None if np.isnan(v) else 100.0 * v) for key, v in met.items()}
        if metrics["rep_ratio_rec"] is not None and metrics["rep_ratio_gt"] is not None:
            metrics["rep_bias"] = metrics["rep_ratio_rec"] - metrics["rep_ratio_gt"]
        metrics["pop_bias"] = metrics.pop("pop")
        ev = EvalSection(k=k, top=top, metrics=metrics, ground_truth=[self.raw(t) for t in gt],
                         ground_truth_repeat=[self.raw(t) for t in gt if t in train_set])
        return Trace(source="model", model_name=self.model_name, checkpoint=self.checkpoint,
                     input=inp, actr=actr_sec, session=sess_sec, user=user_sec, new_tracks=new_sec,
                     scores=score_sec, evaluation=ev,
                     notes=["Skor memakai Eq. 7 versi paper: BL dan SPR asli untuk lagu yang pernah "
                            "didengar sebelum sesi target, tebakan g untuk lagu baru.",
                            "Ulang/baru pada evaluasi mengikuti definisi metrik resmi: lagu ada di riwayat "
                            "latih user (semua sesi sebelum 20 sesi terakhir)."])


def _vec_mat(m) -> list:
    return [[round(float(x), 5) for x in r] for r in np.asarray(m)]
