"""List the members of the .tar.gz by streaming (mode r|gz) and read Parquet metadata.

Members have no .parquet suffix; Parquet files are recognised by the PAR1 magic bytes.
"""
import io
import tarfile
from collections import OrderedDict
from dataclasses import dataclass, field

import pyarrow.parquet as pq

N_SAMPLE = 5
MAX_CHARS = 80


@dataclass
class Member:
    name: str
    size: int
    is_file: bool
    parquet: dict = field(default_factory=dict)   # num_rows, num_row_groups, columns, sample


def _short(v):
    s = str(v)
    return s if len(s) <= MAX_CHARS else s[:MAX_CHARS] + "..."


def _parquet_info(data: bytes) -> dict:
    pf = pq.ParquetFile(io.BytesIO(data))
    md = pf.metadata
    rows = pf.read_row_group(0).slice(0, N_SAMPLE).to_pylist() if md.num_row_groups else []
    return {"num_rows": md.num_rows, "num_row_groups": md.num_row_groups,
            "columns": [[f.name, str(f.type)] for f in pf.schema_arrow],
            "sample": [{k: (_short(v) if isinstance(v, (list, dict)) else v) for k, v in r.items()}
                       for r in rows]}


def inspect_archive(archive, progress=None) -> list[Member]:
    out = []
    with tarfile.open(archive, mode="r|gz") as tar:
        for m in tar:
            mem = Member(m.name, int(m.size), m.isfile())
            if m.isfile():
                data = tar.extractfile(m).read()
                if data[:4] == b"PAR1":
                    mem.parquet = _parquet_info(data)
                if progress:
                    progress(mem)
            out.append(mem)
    return out


def to_markdown(members: list[Member], archive_name: str) -> str:
    files = [m for m in members if m.is_file]
    folders = OrderedDict()
    for m in files:
        folders.setdefault(m.name.rsplit("/", 1)[0], []).append(m)
    L = [f"# DATA_SCHEMA: isi `{archive_name}`", "",
         "Dibuat otomatis oleh `scripts/01_inspect_archive.py` (streaming, tanpa ekstrak).",
         "File Parquet dikenali dari magic bytes `PAR1`, karena nama file di arsip tidak berakhiran `.parquet`.",
         "", "## Ringkasan per folder", "",
         "| Folder | Jumlah file | Ukuran total (GB) | Baris total |", "|---|---|---|---|"]
    for f, ms in sorted(folders.items()):
        rows = sum(m.parquet.get("num_rows", 0) for m in ms)
        L.append(f"| `{f}` | {len(ms)} | {sum(m.size for m in ms) / 1e9:.2f} | {rows:,} |")
    for f, ms in sorted(folders.items()):
        pqs = [m for m in ms if m.parquet]
        if not pqs:
            continue
        schemas = {tuple(map(tuple, m.parquet["columns"])) for m in pqs}
        L += ["", f"## Skema `{f}`", ""]
        L.append(f"Semua {len(pqs)} file Parquet di folder ini punya skema yang sama." if len(schemas) == 1
                 else f"{len(pqs)} file Parquet, {len(schemas)} skema berbeda; skema file pertama:")
        L += ["", "| Kolom | Tipe |", "|---|---|"]
        L += [f"| `{c}` | `{t}` |" for c, t in pqs[0].parquet["columns"]]
        L += ["", f"Contoh {N_SAMPLE} baris dari `{pqs[0].name}` (nilai panjang dipotong):", "", "```"]
        L += [str({k: (_short(v) if isinstance(v, str) else v) for k, v in r.items()})
              for r in pqs[0].parquet["sample"]]
        L.append("```")
    L += ["", "## Semua file", "", "| File | Ukuran (MB) | Baris | Row group |", "|---|---|---|---|"]
    for m in sorted(files, key=lambda m: m.name):
        p = m.parquet
        L.append(f"| `{m.name}` | {m.size / 1e6:.1f} | {p.get('num_rows', 0):,} | {p.get('num_row_groups', '')} |")
    return "\n".join(L) + "\n"
