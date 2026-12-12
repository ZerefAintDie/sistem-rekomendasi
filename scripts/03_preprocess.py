"""Sessions, user filter, split, F/C, popularity and per-session ACT-R features."""
import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import torch  # noqa: E402

from reacta.config import load_config, resolve  # noqa: E402
from reacta.data.actr_features import session_spread, user_session_features  # noqa: E402
from reacta.data.cooccurrence import build_cooccurrence, build_correlation  # noqa: E402
from reacta.data.embeddings import embeddings_from_frame, id_map  # noqa: E402
from reacta.data.popularity import global_popularity, user_track_sets  # noqa: E402
from reacta.data.processed import save_bundle  # noqa: E402
from reacta.data.sequences import build_samples, filter_users, window  # noqa: E402
from reacta.data.sessionize import sessionize  # noqa: E402
from reacta.evaluation.metrics import repeat_ratio  # noqa: E402
from reacta.utils.logging import get_logger  # noqa: E402
from reacta.utils.seed import set_seed  # noqa: E402


def rep_ratio_gt(sess_tracks, ends, users, train_ptr, train_tracks):
    """Mean (per user, then over users) share of target tracks already heard in training."""
    per_user = {}
    for e, u in zip(ends, users):
        hist = set(train_tracks[train_ptr[u]:train_ptr[u + 1]].tolist())
        gt = set(sess_tracks[e][sess_tracks[e] > 0].tolist())
        per_user.setdefault(u, []).append(repeat_ratio(gt, hist))
    return 100.0 * float(np.mean([np.mean(v) for v in per_user.values()]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/data.yaml")
    ap.add_argument("--model-config", default="configs/model.yaml")
    args = ap.parse_args()
    cfg = load_config(resolve(args.config), kind="data")
    mcfg = load_config(resolve(args.model_config), kind="model")
    log = get_logger()
    set_seed(cfg.seed)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    sample_dir, out_dir = resolve(cfg.paths.sample), resolve(cfg.paths.processed)
    t0 = time.time()

    emb_df = pd.read_parquet(sample_dir / "track_embeddings.parquet")
    emb = embeddings_from_frame(emb_df, cfg.columns.embeddings, cfg.normalize_embeddings)
    del emb_df
    tmap = id_map(emb["track_ids"])
    n_items = len(tmap)
    log.info(f"embeddings: {n_items} tracks, svd {emb['svd'].shape}, audio {emb['audio'].shape}")

    ev = pd.read_parquet(sample_dir / "events.parquet")
    n_events = len(ev)
    ses = sessionize(ev, cfg.columns.sessions, tmap, cfg.session.max_len,
                     cfg.session.use_dataset_sessions, cfg.session.gap_minutes)
    del ev
    log.info(f"sessionized: {len(ses['user_ids'])} users, {len(ses['sess_ts'])} sessions, "
             f"{ses['n_unknown_events']} events with unknown track")
    n_users_before = len(ses["user_ids"])
    ses = filter_users(ses, cfg.sampling.min_sessions, cfg.sampling.max_users, cfg.seed)
    U, S = len(ses["user_ids"]), len(ses["sess_ts"])
    n_events_after = int((ses["sess_tracks"] > 0).sum())
    log.info(f"after filter (>= {cfg.sampling.min_sessions} sessions): {U} users, {S} sessions")

    smp = build_samples(ses["user_ptr"], cfg.sequence.seq_len, cfg.sequence.train_step,
                        cfg.split.n_valid, cfg.split.n_test, cfg.split.seed)
    n_train = smp["n_train"]
    log.info(f"samples: train {len(smp['train_end'])}, valid {len(smp['valid_end'])}, "
             f"test {len(smp['test_end'])}; valid offsets {smp['valid_offsets'].tolist()}")

    F = build_cooccurrence(ses["sess_tracks"], ses["user_ptr"], n_train, n_items)
    C = build_correlation(F)
    log.info(f"F nnz {F.nnz:,}, C nnz {C.nnz:,}")
    train_ptr, train_tracks = user_track_sets(ses["sess_tracks"], ses["user_ptr"], n_train)
    pop = global_popularity(train_ptr, train_tracks, n_items)

    K, nf = cfg.session.max_len, mcfg.num_favs
    feats = {"raw": np.zeros((S, K), np.float32), "sess_bl": np.zeros((S, K), np.float32),
             "hist_bl": np.zeros((S, K), np.float32), "fav_ids": np.zeros((S, nf), np.int32),
             "fav_bl": np.zeros((S, nf), np.float32)}
    ptr = ses["user_ptr"]
    for u in range(U):
        a, b = ptr[u], ptr[u + 1]
        f = user_session_features(ses["sess_ts"][a:b].astype(np.float64), ses["sess_tracks"][a:b],
                                  mcfg.alpha, mcfg.bl_log, nf, device)
        for k, v in f.items():
            feats[k][a:b] = v
        if u % 2000 == 0:
            log.info(f"ACT-R features: user {u}/{U}")
    feats["spr"] = session_spread(ses["sess_tracks"], ptr, C, device)

    # statistics
    _, pos = window(smp["train_end"], cfg.sequence.seq_len)
    pos_tracks = ses["sess_tracks"][pos]
    pos_unseen = int(((pos_tracks > 0) & (feats["hist_bl"][pos] == 0)).sum())
    pos_total = int((pos_tracks > 0).sum())
    stats = {
        "events_in_sample": n_events,
        "users_in_sample": n_users_before,
        "users": U, "sessions": S, "events_after_filter": n_events_after,
        "sessions_per_user": {"mean": float(np.diff(ptr).mean()), "median": float(np.median(np.diff(ptr))),
                              "max": int(np.diff(ptr).max())},
        "n_items": n_items,
        "tracks_heard_in_train": int((pop[1:] > 0).sum()),
        "train_samples": int(len(smp["train_end"])),
        "valid_samples": int(len(smp["valid_end"])),
        "test_samples": int(len(smp["test_end"])),
        "valid_offsets": smp["valid_offsets"].tolist(),
        "test_offsets": smp["test_offsets"].tolist(),
        "F_nnz": int(F.nnz), "C_nnz": int(C.nnz),
        "rep_ratio_gt_valid": rep_ratio_gt(ses["sess_tracks"], smp["valid_end"], smp["valid_user"],
                                           train_ptr, train_tracks),
        "rep_ratio_gt_test": rep_ratio_gt(ses["sess_tracks"], smp["test_end"], smp["test_user"],
                                          train_ptr, train_tracks),
        "train_positive_slots": pos_total,
        "train_positive_slots_without_history": pos_unseen,
        "seconds": round(time.time() - t0, 1),
    }
    save_bundle(out_dir,
                sessions={k: ses[k] for k in ["user_ids", "user_ptr", "sess_ids", "sess_ts", "sess_tracks"]},
                embeddings=emb, samples=smp, features=feats,
                popularity={"popularity": pop, "train_ptr": train_ptr, "train_tracks": train_tracks},
                F=F, C=C, stats=stats)
    log.info(f"stats: {stats}")


if __name__ == "__main__":
    main()
