"""List the archive members and Parquet schemas into docs/DATA_SCHEMA.md."""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from reacta.config import resolve  # noqa: E402
from reacta.data.inspect_archive import inspect_archive, to_markdown  # noqa: E402
from reacta.utils.io import write_json  # noqa: E402
from reacta.utils.logging import get_logger  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--archive", default="data/raw/deezer-recsys25.tar.gz")
    ap.add_argument("--out", default="docs/DATA_SCHEMA.md")
    args = ap.parse_args()
    log = get_logger()
    archive = resolve(args.archive)
    members = inspect_archive(
        archive, progress=lambda m: log.info(f"{m.name} ({m.size / 1e6:,.1f} MB)"))
    resolve(args.out).write_text(to_markdown(members, archive.name), encoding="utf-8")
    write_json([m.__dict__ for m in members], resolve("data/interim/archive_members.json"))
    log.info(f"wrote {args.out}")


if __name__ == "__main__":
    main()
