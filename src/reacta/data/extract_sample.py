"""Stream the archive (tarfile mode r|gz) and keep a deterministic user sample.

A user is kept when user_hash(user_id, seed) % 1000 < sample_permille. All
track embeddings are kept (50k-track catalogue, CLAUDE.md Sec. 4.3). Archive
members carry no .parquet suffix, so Parquet files are found by prefix.
"""
import io
import tarfile

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

MASK64 = (1 << 64) - 1
GOLDEN = 0x9E3779B97F4A7C15


def _mix(z: int) -> int:
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK64
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK64
    return z ^ (z >> 31)


def user_hash(user_id: int, seed: int) -> int:
    """splitmix64 finaliser of user_id + seed * golden-gamma (mod 2^64)."""
    return _mix((int(user_id) + int(seed) * GOLDEN) & MASK64)


def _mix_np(z: np.ndarray) -> np.ndarray:
    z = (z ^ (z >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
    z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
    return z ^ (z >> np.uint64(31))


def in_sample(user_ids: np.ndarray, permille: int, seed: int) -> np.ndarray:
    with np.errstate(over="ignore"):
        off = np.uint64((int(seed) * GOLDEN) & MASK64)
        h = _mix_np(np.asarray(user_ids).astype(np.int64).astype(np.uint64) + off)
    return (h % np.uint64(1000)) < np.uint64(permille)


def stream_extract(archive, sessions_prefix: str, embeddings_prefix: str, user_col: str,
                   permille: int, seed: int, progress=None):
    """Returns (events DataFrame, embeddings DataFrame, stats{files, rows_total, rows_kept})."""
    ev_parts, emb_parts = [], []
    st = {"files": 0, "rows_total": 0, "rows_kept": 0}
    with tarfile.open(archive, mode="r|gz") as tar:
        for m in tar:
            if not m.isfile():
                continue
            if m.name.startswith(embeddings_prefix):
                emb_parts.append(pq.read_table(io.BytesIO(tar.extractfile(m).read())))
            elif m.name.startswith(sessions_prefix):
                t = pq.read_table(io.BytesIO(tar.extractfile(m).read()))
                keep = in_sample(t.column(user_col).to_numpy(), permille, seed)
                st["files"] += 1
                st["rows_total"] += t.num_rows
                st["rows_kept"] += int(keep.sum())
                ev_parts.append(t.filter(pa.array(keep)))
                if progress:
                    progress(m.name, st)
    ev = pa.concat_tables(ev_parts).to_pandas() if ev_parts else pd.DataFrame()
    emb = pa.concat_tables(emb_parts).to_pandas() if emb_parts else pd.DataFrame()
    return ev, emb, st
