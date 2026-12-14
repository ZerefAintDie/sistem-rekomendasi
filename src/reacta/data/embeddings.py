"""Track embeddings: SVD (m_v) and audio (a_v), and the track_id -> internal id map.

Internal ids are 1..N in the order of `track_ids` sorted ascending; 0 is padding.
"""
import numpy as np
import pandas as pd


def _svd_rows(col: pd.Series, is_struct: bool) -> np.ndarray:
    """svd stored as struct<list: list<struct<item: double>>> (see docs/DATA_SCHEMA.md)."""
    if is_struct:
        return np.array([[e["item"] for e in row["list"]] for row in col], dtype=np.float32)
    return np.stack(col.to_numpy()).astype(np.float32)


def l2_normalize(x: np.ndarray) -> np.ndarray:
    n = np.linalg.norm(x, axis=1, keepdims=True)
    return (x / np.where(n > 0, n, 1.0)).astype(np.float32)


def embeddings_from_frame(df: pd.DataFrame, cols, normalize: bool = True) -> dict:
    df = df.sort_values(cols.track_id, kind="stable").reset_index(drop=True)
    svd = _svd_rows(df[cols.svd], bool(cols.get("svd_struct", False)))
    audio = np.stack(df[cols.audio].to_numpy()).astype(np.float32)
    if normalize:
        svd, audio = l2_normalize(svd), l2_normalize(audio)
    return {"track_ids": df[cols.track_id].to_numpy(np.int64),
            "artist_ids": df[cols.artist_id].to_numpy(np.int64),
            "svd": svd, "audio": audio}


def id_map(track_ids: np.ndarray) -> dict:
    """raw track_id -> internal id (1-based)."""
    return {int(t): i + 1 for i, t in enumerate(np.asarray(track_ids).tolist())}
