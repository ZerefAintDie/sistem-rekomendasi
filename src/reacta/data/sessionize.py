"""Events -> sessions per user, cut to the first K tracks.

Dataset sessions (session_id) are used when present (official deezer.py); the
session time is the ts of its first event. Otherwise a gap > gap_minutes starts
a new session (CLAUDE.md default).
"""
import numpy as np
import pandas as pd


def sessionize(ev: pd.DataFrame, cols, tmap: dict, max_len: int = 10,
               use_dataset_sessions: bool = True, gap_minutes: float = 30) -> dict:
    """Returns user_ids [U] (sorted), user_ptr [U+1], sess_ids [S], sess_ts [S],
    sess_tracks [S, K] (internal ids, 0 = pad) and n_unknown_events."""
    u, t, s, ts = cols.user_id, cols.track_id, cols.session_id, cols.ts
    df = pd.DataFrame({"u": ev[u].to_numpy(np.int64), "t": ev[t].to_numpy(np.int64),
                       "ts": ev[ts].to_numpy(np.int64)})
    if use_dataset_sessions:
        df["s"] = ev[s].to_numpy(np.int64)
        df = df.sort_values(["u", "s", "ts"], kind="stable")
    else:
        df = df.sort_values(["u", "ts"], kind="stable")
        new = (df["u"].diff() != 0) | (df["ts"].diff() > gap_minutes * 60)
        df["s"] = new.cumsum().to_numpy() - 1
        df["s"] -= df.groupby("u")["s"].transform("min")
    df["item"] = df["t"].map(tmap).fillna(0).astype(np.int64)
    n_unknown = int((df["item"] == 0).sum())
    df = df[df["item"] > 0]

    # session table: first ts per (user, session), ordered by time within user
    first = df.groupby(["u", "s"], sort=False)["ts"].min().rename("sts").reset_index()
    first = first.sort_values(["u", "sts", "s"], kind="stable").reset_index(drop=True)
    first["row"] = np.arange(len(first))
    df = df.merge(first[["u", "s", "row"]], on=["u", "s"], how="left", sort=False)
    df = df.sort_values(["row", "ts"], kind="stable")
    df["pos"] = df.groupby("row").cumcount()
    df = df[df["pos"] < max_len]

    S = len(first)
    sess_tracks = np.zeros((S, max_len), dtype=np.int32)
    sess_tracks[df["row"].to_numpy(), df["pos"].to_numpy()] = df["item"].to_numpy()
    users, counts = np.unique(first["u"].to_numpy(), return_counts=True)
    return {"user_ids": users.astype(np.int64),
            "user_ptr": np.concatenate([[0], np.cumsum(counts)]).astype(np.int64),
            "sess_ids": first["s"].to_numpy(np.int64),
            "sess_ts": first["sts"].to_numpy(np.int64),
            "sess_tracks": sess_tracks,
            "n_unknown_events": n_unknown}
