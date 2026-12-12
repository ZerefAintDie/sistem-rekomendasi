"""Jinja filters and small view helpers (display only, no model math)."""
import math

import numpy as np
from markupsafe import Markup


def num(x, digits: int = 3) -> str:
    """Indonesian number format: comma decimal, dot thousands. None/NaN -> 'tidak ada'."""
    if x is None:
        return "tidak ada"
    try:
        x = float(x)
    except (TypeError, ValueError):
        return str(x)
    if math.isnan(x):
        return "tidak ada"
    if math.isinf(x):
        return "tak hingga" if x > 0 else "minus tak hingga"
    s = f"{x:,.{digits}f}"
    s = s.replace(",", "_").replace(".", ",").replace("_", ".")
    return s.replace("-", "−")   # true minus sign, not a dash


def signed(x, digits: int = 2) -> str:
    if x is None:
        return "tidak ada"
    return ("+" if float(x) > 0 else "") + num(x, digits)


def integer(x) -> str:
    return num(x, 0)


def sci(x, digits: int = 3) -> str:
    """Small values such as (t_s - t_k)^-alpha in seconds: 0,000123 -> 1,230 x 10^-4."""
    x = float(x)
    if x == 0 or 1e-3 <= abs(x) < 1e5:
        return num(x, digits + 2 if abs(x) < 1 else digits)
    e = int(math.floor(math.log10(abs(x))))
    exp = str(e).replace("-", "−")
    return Markup(f'<span class="sci">{num(x / 10 ** e, digits)}&#8239;×&#8239;10<sup>{exp}</sup></span>')


def ln(x) -> float:
    x = float(x)
    return math.log(x) if x > 0 else float("nan")


def norm(v) -> float:
    return float(np.linalg.norm(np.asarray(v, float))) if v else 0.0


def strip_cells(v, width: float = 384.0) -> list:
    """Cells of a vector strip: x, width, fill. Diverging scale around 0, scaled by max |v|."""
    v = np.asarray(v, float)
    if v.size == 0:
        return []
    m = float(np.abs(v).max()) or 1.0
    w = width / v.size
    cells = []
    for i, x in enumerate(v):
        t = min(abs(x) / m, 1.0)
        # positive -> blue (#2b5c8a), negative -> orange (#a8501c), 0 -> surface
        r, g, b = (43, 92, 138) if x >= 0 else (168, 80, 28)
        fill = f"rgb({round(255 + (r - 255) * t)},{round(255 + (g - 255) * t)},{round(255 + (b - 255) * t)})"
        cells.append({"x": round(i * w, 2), "w": round(w + 0.05, 2), "fill": fill, "v": float(x), "i": i})
    return cells


def heat_fill(x: float) -> str:
    """Attention weight 0..1 -> white to blue."""
    t = max(0.0, min(1.0, float(x)))
    return f"rgb({round(255 - 212 * t)},{round(255 - 163 * t)},{round(255 - 117 * t)})"


def bar_parts(row: dict, scale: float, zero: float, width: float) -> list:
    """Stacked horizontal bar for BL, SPR, P of one score row.

    Positive parts stack right of the zero line, negative parts stack left.
    scale: pixels per unit. Returns [{"key", "x", "w"}].
    """
    pos, neg, parts = zero, zero, []
    for key in ("bl", "spr", "p"):
        val = float(row[key])
        w = abs(val) * scale
        if val >= 0:
            parts.append({"key": key, "x": pos, "w": w})
            pos += w
        else:
            neg -= w
            parts.append({"key": key, "x": neg, "w": w})
    return parts


def bar_geometry(rows: list, width: float = 260.0) -> dict:
    """Shared scale so bars of all rows are comparable."""
    if not rows:
        return {"scale": 1.0, "zero": 0.0, "width": width}
    pos = max(sum(max(float(r[k]), 0) for k in ("bl", "spr", "p")) for r in rows)
    neg = max(sum(max(-float(r[k]), 0) for k in ("bl", "spr", "p")) for r in rows)
    span = (pos + neg) or 1.0
    scale = width / span
    return {"scale": scale, "zero": neg * scale, "width": width}


METRIC_LABELS = {
    "recall": "Recall", "ndcg": "NDCG", "recall_rep": "Recall_Rep", "ndcg_rep": "NDCG_Rep",
    "recall_exp": "Recall_Exp", "ndcg_exp": "NDCG_Exp", "rep_ratio_rec": "Rasio ulang di rekomendasi",
    "rep_ratio_gt": "Rasio ulang di ground truth", "rep_bias": "RepBias", "pop_bias": "PopBias",
    "recall@2": "Recall@2", "ndcg@2": "NDCG@2", "ndcg@3": "NDCG@3", "ndcg_exp@3": "NDCG_Exp@3",
    "rep_bias@2": "RepBias@2", "rep_bias@3": "RepBias@3",
}

METRIC_HELP = {
    "recall": "Bagian lagu ground truth yang muncul di top-K.",
    "ndcg": "Seperti recall, tetapi lagu yang benar di peringkat atas bernilai lebih besar.",
    "recall_rep": "Recall khusus lagu ground truth yang sudah pernah didengar.",
    "ndcg_rep": "NDCG khusus lagu ground truth yang sudah pernah didengar.",
    "recall_exp": "Recall khusus lagu ground truth yang belum pernah didengar (eksplorasi).",
    "ndcg_exp": "NDCG khusus lagu ground truth yang belum pernah didengar (eksplorasi).",
    "rep_ratio_rec": "Persen lagu ulang di top-K.",
    "rep_ratio_gt": "Persen lagu ulang di ground truth.",
    "rep_bias": "Rasio ulang rekomendasi dikurangi rasio ulang ground truth. Ideal 0.",
    "pop_bias": "Rata-rata popularitas global lagu di top-K, dikali 100.",
}


def register(env) -> None:
    env.filters.update(num=num, signed=signed, integer=integer, sci=sci, ln=ln)
    env.globals.update(norm=norm, strip_cells=strip_cells, heat_fill=heat_fill, bar_parts=bar_parts,
                       bar_geometry=bar_geometry, METRIC_LABELS=METRIC_LABELS, METRIC_HELP=METRIC_HELP)
