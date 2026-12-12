"""Collect per-run result JSONs into the RESULTS.md table (mean ± std over seeds)."""
import re
from collections import defaultdict
from pathlib import Path

import numpy as np

from reacta.utils.io import read_json

COLS = [("ndcg", "NDCG"), ("recall", "Recall"), ("ndcg_rep", "NDCG_Rep"), ("recall_rep", "Recall_Rep"),
        ("ndcg_exp", "NDCG_Exp"), ("recall_exp", "Recall_Exp"), ("rep_bias", "RepBias"),
        ("pop_bias", "PopBias")]

PAPER = {
    "ACT-R-Repeat": [10.74, 10.34, 11.70, 11.90, 0.00, 0.00, 16.21, 28.05],
    "ACT-R-BPR": [7.41, 6.92, 7.26, 7.07, 1.78, 2.59, -21.28, 6.46],
    "PISA-U": [8.34, 7.72, 8.39, 8.26, 2.01, 2.89, 1.87, 27.88],
    "PISA-P": [8.88, 8.19, 8.86, 8.68, 2.36, 3.34, 1.48, 25.54],
    "REACTA-U": [8.56, 7.87, 8.45, 8.26, 2.65, 3.71, 0.33, 27.20],
    "REACTA-P": [9.35, 8.57, 9.10, 8.89, 3.30, 4.52, 0.09, 23.96],
}
ORDER = ["ACT-R-Repeat", "ACT-R-BPR", "PISA-U", "PISA-P", "REACTA-U", "REACTA-P",
         "REACTA-U (skor resmi)", "REACTA-P (skor resmi)"]


def display_name(stem: str) -> str | None:
    if stem == "actr_repeat":
        return "ACT-R-Repeat"
    if stem.startswith("actr_bpr"):
        return "ACT-R-BPR"
    m = re.match(r"(pisa|reacta)_([UP])_seed\d+(?:_(paper|official))?$", stem)
    if not m:
        return None
    name = f"{m.group(1).upper()}-{m.group(2)}"
    return name + (" (skor resmi)" if m.group(3) == "official" else "")


def collect(res_dir: Path, split: str) -> dict:
    groups = defaultdict(list)
    for p in sorted(res_dir.glob(f"{split}_*.json")):
        name = display_name(p.stem[len(split) + 1:])
        if name:
            groups[name].append(read_json(p))
    return groups


def _fmt(vals) -> str:
    vals = np.asarray(vals, dtype=float)
    return f"{vals.mean():.2f} ± {vals.std():.2f}"


def write_results_md(res_dir, split: str, stats: dict, out_path, tcfg=None):
    groups = collect(Path(res_dir), split)
    mean = {n: {k: float(np.mean([r[k] for r in runs])) for k, _ in COLS} for n, runs in groups.items()}
    lines = ["# RESULTS: replikasi REACTA pada sampel Deezer", "",
             "Dibuat otomatis oleh `scripts/05_evaluate.py`. Semua angka dalam persen, top-10, "
             f"split `{split}`.", "",
             "## Data", "",
             f"- User: {stats['users']:,} (dari {stats['users_in_sample']:,} user sampel 2 %, filter ≥ 50 sesi)",
             f"- Sesi: {stats['sessions']:,}; target {split}: {stats[f'{split}_samples']:,}; "
             f"jendela latih: {stats['train_samples']:,}",
             f"- RepRatio-GT ({split}): {stats[f'rep_ratio_gt_{split}']:.2f} % (paper, data penuh: 83,79 %)",
             "", "## Hasil (rata-rata ± std antar run)", "",
             "| Model | Run | " + " | ".join(c for _, c in COLS) + " |",
             "|---|---|" + "---|" * len(COLS)]
    for name in ORDER:
        if name not in groups:
            continue
        runs = groups[name]
        cells = [_fmt([r[k] for r in runs]) for k, _ in COLS]
        lines.append(f"| {name} | {len(runs)} | " + " | ".join(cells) + " |")
    lines += ["", "## Angka paper (Tabel 1, data penuh, 5 run)", "",
              "| Model | " + " | ".join(c for _, c in COLS) + " |", "|---|" + "---|" * len(COLS)]
    for name, vals in PAPER.items():
        lines.append(f"| {name} | " + " | ".join(f"{v:.2f}" for v in vals) + " |")

    lines += ["", "## Cek arah yang diharapkan (CLAUDE.md §3.4)", ""]

    def best(prefix, key):
        cands = [n for n in mean if n.startswith(prefix) and "resmi" not in n]
        return max(cands, key=lambda n: mean[n][key]) if cands else None

    r, p = best("REACTA", "ndcg_exp"), best("PISA", "ndcg_exp")
    if all(n in mean for n in [r, p, "ACT-R-BPR", "ACT-R-Repeat"]):
        e = {n: mean[n]["ndcg_exp"] for n in [r, p, "ACT-R-BPR", "ACT-R-Repeat"]}
        chain = f"{r} {e[r]:.2f} > {p} {e[p]:.2f} > ACT-R-BPR {e['ACT-R-BPR']:.2f} > ACT-R-Repeat {e['ACT-R-Repeat']:.2f}"
        ok = e[r] > e[p] > e["ACT-R-BPR"] > e["ACT-R-Repeat"] and e["ACT-R-Repeat"] == 0
        lines.append(f"- Urutan NDCG_Exp terbaik per keluarga: {chain} → {'terpenuhi' if ok else 'tidak terpenuhi'}.")
        rexp = {n: mean[n]["recall_exp"] for n in [r, p, "ACT-R-BPR", "ACT-R-Repeat"]}
        ok2 = rexp[r] > rexp[p] > rexp["ACT-R-BPR"] > rexp["ACT-R-Repeat"]
        lines.append(f"- Urutan Recall_Exp ({r} {rexp[r]:.2f}, {p} {rexp[p]:.2f}, ACT-R-BPR "
                     f"{rexp['ACT-R-BPR']:.2f}, ACT-R-Repeat {rexp['ACT-R-Repeat']:.2f}) → "
                     f"{'terpenuhi' if ok2 else 'tidak terpenuhi'}.")
    cands = [n for n in mean if "resmi" not in n]
    if cands:
        closest = min(cands, key=lambda n: abs(mean[n]["rep_bias"]))
        lines.append(f"- RepBias paling dekat 0: {closest} ({mean[closest]['rep_bias']:.2f}) → "
                     f"{'REACTA' if closest.startswith('REACTA') else 'bukan REACTA'}.")
    for v in "UP":
        a, b = f"REACTA-{v}", f"PISA-{v}"
        if a in mean and b in mean:
            lines.append(f"- {a} vs {b}: NDCG_Exp {mean[a]['ndcg_exp']:.2f} vs {mean[b]['ndcg_exp']:.2f}, "
                         f"NDCG {mean[a]['ndcg']:.2f} vs {mean[b]['ndcg']:.2f}.")
    out_path = Path(out_path)
    notes = out_path.with_name("RESULTS_NOTES.md")
    if notes.exists():
        lines += ["", notes.read_text(encoding="utf-8").strip()]
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
