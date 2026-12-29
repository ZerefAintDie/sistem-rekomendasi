"""Load data + model once and serve traces to the routes.

The UI never computes model values itself: every number comes from
reacta.explain.tracer (real model) or reacta.explain.toy_example (hand example).
"""
import os
import threading
import traceback
from collections import OrderedDict
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from app import aliases
from reacta.config import Config, load_config, resolve
from reacta.explain.fingerprint import build_index, fingerprints_for

READY, LOADING, NO_DATA, NO_MODEL, FAILED = "ready", "loading", "no_data", "no_model", "error"


class NotFound(Exception):
    """A user or target session that the sample does not contain."""


@dataclass
class Status:
    state: str = LOADING
    message: str = "Data dan model sedang dimuat."
    detail: str = ""
    checkpoint: str = ""
    model_name: str = ""
    info: dict = field(default_factory=dict)


def _iso(ts) -> str:
    return datetime.fromtimestamp(int(ts), tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


class TraceService:
    def __init__(self, app_config: str = "configs/app.yaml"):
        self.cfg = load_config(resolve(app_config), kind="app")
        self.status = Status()
        self._lock = threading.Lock()
        self._cache: OrderedDict = OrderedDict()
        self.bundle = self.tracer = self.fp_index = None
        self._user_index: dict = {}
        self._users: list = []

    # ------------------------------------------------------------------ loading
    def checkpoint_path(self) -> Path:
        override = os.environ.get("REACTA_APP_CHECKPOINT")
        if override:
            return Path(override)
        tcfg = load_config(resolve(self.cfg.configs.train), kind="train")
        return resolve(tcfg.paths.checkpoints) / self.cfg.checkpoint

    def load(self) -> None:
        try:
            self._load()
        except Exception as err:  # surfaced in the UI error state
            self.status = Status(FAILED, "Data atau model gagal dimuat.",
                                 detail=f"{type(err).__name__}: {err}\n{traceback.format_exc(limit=3)}")

    def _load(self) -> None:
        import torch

        from reacta.data.processed import load_bundle
        from reacta.data.torch_dataset import WindowBatcher
        from reacta.evaluation.evaluate import TargetActr
        from reacta.explain.tracer import Tracer
        from reacta.training.trainer import build_model, pick_device

        dcfg = load_config(resolve(self.cfg.configs.data), kind="data")
        tcfg = load_config(resolve(self.cfg.configs.train), kind="train")
        processed = resolve(dcfg.paths.processed)
        if not (processed / "samples.npz").exists():
            self.status = Status(NO_DATA, "Data olahan belum ada.",
                                 detail=f"Folder {processed} belum berisi hasil preprocess. "
                                        "Jalankan scripts/02_extract_sample.py lalu scripts/03_preprocess.py.")
            return
        self.bundle = load_bundle(processed)
        self._index_users()
        self._build_aliases()
        self.fp_index = build_index(self.bundle.embeddings["track_ids"], self.bundle.embeddings["svd"])
        ck_path = self.checkpoint_path()
        if not ck_path.exists():
            self.status = Status(NO_MODEL, "Model REACTA belum dilatih.",
                                 detail=f"Checkpoint {ck_path.name} tidak ditemukan di {ck_path.parent}. "
                                        "Jalankan scripts/04_train.py --model reacta --variant P.",
                                 checkpoint=ck_path.name, info=self._info())
            return
        device = pick_device(self.cfg.device)
        ck = torch.load(ck_path, map_location=device, weights_only=False)
        if ck.get("kind") != "reacta":
            raise ValueError(f"{ck_path.name} bukan checkpoint REACTA (kind={ck.get('kind')})")
        mp = Config(ck["model_params"])
        model = build_model("reacta", self.bundle, mp, device)
        model.load_state_dict(ck["state"], strict=False)
        model.eval()
        name = f"REACTA-{ck.get('variant', '?')}"
        self.tracer = Tracer(self.bundle, model, TargetActr(self.bundle, mp.alpha, mp.bl_log, device),
                             WindowBatcher(self.bundle, mp.seq_len, device), mp, tcfg,
                             checkpoint=ck_path.name, model_name=name)
        self.status = Status(READY, "Model siap.", checkpoint=ck_path.name, model_name=name,
                             info=self._info())

    def _index_users(self) -> None:
        s, ses = self.bundle.samples, self.bundle.sessions
        split = self.cfg.split
        users, counts = np.unique(s[f"{split}_user"], return_counts=True)
        raw = ses["user_ids"]
        rows = []
        for u, n in zip(users, counts):
            uid = int(raw[u])
            self._user_index[uid] = int(u)
            rows.append({"user_id": uid, "n_targets": int(n),
                         "n_sessions": int(ses["user_ptr"][u + 1] - ses["user_ptr"][u])})
        rows.sort(key=lambda r: r["user_id"])
        self._users = rows

    def _build_aliases(self) -> None:
        """Fictional display names (configs/app.yaml: aliases). Display only, IDs stay in traces."""
        acfg = self.cfg.get("aliases") or {}
        if not acfg.get("enabled", False):
            aliases.current = aliases.Aliases()
            return
        aliases.current = aliases.build_aliases(self.bundle.embeddings["track_ids"],
                                                [r["user_id"] for r in self._users],
                                                seed=int(acfg.get("seed", 0)))
        for r in self._users:
            r["name"] = aliases.current.user(r["user_id"])

    def _info(self) -> dict:
        st = self.bundle.stats
        return {"users": len(self._users), "split": self.cfg.split,
                "events_after_filter": int(st.get("events_after_filter", 0)),
                "n_items": int(self.bundle.n_items)}

    # ------------------------------------------------------------------ queries
    def users(self, query: str = "") -> dict:
        rows = self._users
        q = query.strip().lower()
        if q:
            rows = [r for r in rows if str(r["user_id"]).startswith(q) or q in r.get("name", "").lower()]
        limit = int(self.cfg.get("user_list_limit", 200))
        return {"total": len(rows), "users": rows[:limit], "limit": limit}

    def _internal(self, user_id: int) -> int:
        if user_id not in self._user_index:
            raise NotFound(f"User {user_id} tidak ada di sampel {self.cfg.split}. Hanya user dengan "
                           "minimal 50 sesi yang masuk sampel.")
        return self._user_index[user_id]

    def targets(self, user_id: int) -> list:
        u = self._internal(user_id)
        s, ses = self.bundle.samples, self.bundle.sessions
        split = self.cfg.split
        ends = np.sort(s[f"{split}_end"][s[f"{split}_user"] == u])
        return [{"session_id": int(ses["sess_ids"][e]), "time": _iso(ses["sess_ts"][e]), "end": int(e)}
                for e in ends]

    def trace(self, user_id: int, session_id: int) -> dict:
        if self.tracer is None:
            raise RuntimeError(self.status.message)
        key = (user_id, session_id)
        with self._lock:
            if key in self._cache:
                self._cache.move_to_end(key)
                return self._cache[key]
        match = [t for t in self.targets(user_id) if t["session_id"] == session_id]
        if not match:
            raise NotFound(f"Sesi {session_id} bukan sesi target {self.cfg.split} milik user {user_id}.")
        u = self._internal(user_id)
        with self._lock:
            tr = self.tracer.trace(u, match[0]["end"], top_n=int(self.cfg.top_n),
                                   n_actr=int(self.cfg.get("n_actr", 30)),
                                   n_new=int(self.cfg.get("n_new", 10))).to_dict()
            tr["fingerprints"] = fingerprints_for(self.fp_index, tr)
            self._cache[key] = tr
            while len(self._cache) > int(self.cfg.get("trace_cache", 64)):
                self._cache.popitem(last=False)
        return tr

    @staticmethod
    def toy() -> dict:
        from reacta.explain.toy_example import toy_trace
        tr = toy_trace().to_dict()
        tr["fingerprints"] = {}   # toy tracks (A, B, C, D) have no SVD embedding: shown as letters
        return tr
