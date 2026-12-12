"""Stream the archive and save the user sample to data/sample/."""
import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from reacta.config import load_config, resolve  # noqa: E402
from reacta.data.extract_sample import stream_extract  # noqa: E402
from reacta.utils.io import ensure_dir, write_json, write_parquet  # noqa: E402
from reacta.utils.logging import get_logger  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/data.yaml")
    args = ap.parse_args()
    cfg = load_config(resolve(args.config), kind="data")
    log = get_logger()
    out = ensure_dir(resolve(cfg.paths.sample))
    cols = cfg.columns.sessions

    def progress(name, st):
        if st["files"] % 50 == 0:
            log.info(f"{st['files']} files, kept {st['rows_kept']:,}/{st['rows_total']:,} rows")

    ev, emb, stats = stream_extract(
        resolve(cfg.paths.archive), cfg.archive.sessions_prefix, cfg.archive.embeddings_prefix,
        cols.user_id, cfg.sampling.sample_permille, cfg.seed, progress)
    write_parquet(ev, out / "events.parquet")
    write_parquet(emb, out / "track_embeddings.parquet")
    manifest = {
        "created_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "archive": cfg.paths.archive,
        "seed": cfg.seed,
        "sample_permille": cfg.sampling.sample_permille,
        "session_files": stats["files"],
        "events_total": stats["rows_total"],
        "events_kept": stats["rows_kept"],
        "users_kept": int(ev[cols.user_id].nunique()) if len(ev) else 0,
        "sessions_kept": int(ev.groupby(cols.user_id)[cols.session_id].nunique().sum()) if len(ev) else 0,
        "tracks_in_embeddings": int(len(emb)),
    }
    write_json(manifest, out / "manifest.json")
    log.info(f"manifest: {manifest}")


if __name__ == "__main__":
    main()
