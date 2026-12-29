"""Pure summary statistics of the user sample, used by scripts/07_eda.py."""
import numpy as np
import pandas as pd


def session_table(ev: pd.DataFrame, user: str, session: str, ts: str) -> pd.DataFrame:
    """One row per session with its start time."""
    return ev.groupby([user, session], as_index=False).agg(start=(ts, "min"))


def sessions_per_day_by_month(start: pd.Series) -> pd.Series:
    """Mean sessions per day in each month. Months may be partial, so divide by days with data."""
    day = pd.to_datetime(start, unit="s").dt.floor("D")
    per_day = day.value_counts()
    return per_day.groupby(per_day.index.to_period("M")).mean().sort_index()


def sessions_by_hour(start: pd.Series) -> np.ndarray:
    return np.bincount(pd.to_datetime(start, unit="s").dt.hour, minlength=24)


def cumulative_play_share(track_ids: pd.Series, n_items: int) -> np.ndarray:
    """Share of plays covered by the k most played tracks, k = 0..n_items."""
    counts = track_ids.value_counts().to_numpy()
    counts = np.pad(counts, (0, n_items - len(counts)))
    return np.concatenate([[0.0], np.cumsum(counts) / counts.sum()])


def repeat_share_by_session(sess_tracks: np.ndarray, user_ptr: np.ndarray, n_sessions: int) -> np.ndarray:
    """Share of tracks already heard in an earlier session, for each user's first n_sessions sessions."""
    seen, total = np.zeros(n_sessions), np.zeros(n_sessions)
    for a, b in zip(user_ptr[:-1], user_ptr[1:]):
        heard = set()
        for i, row in enumerate(sess_tracks[a:min(b, a + n_sessions)]):
            tracks = [t for t in row.tolist() if t > 0]
            seen[i] += sum(t in heard for t in tracks)
            total[i] += len(tracks)
            heard.update(tracks)
    return seen / total
