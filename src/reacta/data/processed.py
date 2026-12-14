"""Save / load the preprocessed bundle in data/processed/."""
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import scipy.sparse as sp

from reacta.utils.io import ensure_dir, load_npz, read_json, save_npz, write_json

GROUPS = ("sessions", "embeddings", "samples", "features", "popularity")


@dataclass
class Bundle:
    sessions: dict       # user_ids, user_ptr, sess_ids, sess_ts, sess_tracks [S, K] (internal ids, 0 = pad)
    embeddings: dict     # track_ids, artist_ids, svd [N, d], audio [N, d'] (row i = internal id i + 1)
    samples: dict        # {train,valid,test}_{user,end}, n_train, valid_offsets, test_offsets
    features: dict       # raw, sess_bl, hist_bl, spr [S, K]; fav_ids, fav_bl [S, num_favs]
    popularity: dict     # popularity [N+1], train_ptr, train_tracks
    F: sp.csr_matrix     # [N, N] co-occurrence, 0-based (row = current track, col = previous track)
    C: sp.csr_matrix     # D^-1/2 F D^-1/2
    stats: dict = field(default_factory=dict)

    @property
    def n_items(self) -> int:
        return int(len(self.embeddings["track_ids"]))


def save_bundle(out_dir, sessions, embeddings, samples, features, popularity, F, C, stats) -> None:
    out = ensure_dir(out_dir)
    for name, arrays in zip(GROUPS, (sessions, embeddings, samples, features, popularity)):
        save_npz(out / f"{name}.npz", **{k: np.asarray(v) for k, v in arrays.items()})
    sp.save_npz(out / "cooccurrence_F.npz", sp.csr_matrix(F))
    sp.save_npz(out / "correlation_C.npz", sp.csr_matrix(C))
    write_json(stats, out / "stats.json")


def load_bundle(in_dir) -> Bundle:
    d = Path(in_dir)
    groups = {name: load_npz(d / f"{name}.npz") for name in GROUPS}
    stats = read_json(d / "stats.json") if (d / "stats.json").exists() else {}
    return Bundle(**groups, F=sp.load_npz(d / "cooccurrence_F.npz").tocsr(),
                  C=sp.load_npz(d / "correlation_C.npz").tocsr(), stats=stats)
