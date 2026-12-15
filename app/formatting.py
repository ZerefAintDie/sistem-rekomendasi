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


def wave_path(v, width: float = 384.0, height: float = 40.0) -> str:
    """A vector drawn as a waveform: one vertical line per dim, up for positive, down for negative,
    scaled by max |v|. Returns the SVG path d attribute (one element, even for 1024 dims)."""
    v = np.asarray(v, float)
    if v.size == 0:
        return ""
    m = float(np.abs(v).max()) or 1.0
    mid, half, step = height / 2, height / 2 - 1, width / v.size
    parts = []
    for i, x in enumerate(v):
        dy = max(abs(x) / m * half, 0.4)          # keep zeros visible as a dot on the axis
        parts.append(f"M{(i + 0.5) * step:.1f} {mid:g}v{-dy if x >= 0 else dy:.1f}")
    return "".join(parts)


def numbers_text(v, digits: int = 4) -> str:
    """All values of a vector as one plain string (cheaper than one element per value)."""
    return "  ".join(num(x, digits) for x in v)


def fp_code(cells) -> str:
    """Fingerprint cells -2..2 as a 16-digit string 0..4, drawn into cells by app.js."""
    return "".join(str(int(c) + 2) for c in cells)


def heat_fill(x: float) -> str:
    """Attention weight 0..1 -> dark surface (#1d1d21) to light ink (#e6e6ec)."""
    t = max(0.0, min(1.0, float(x)))
    lo, hi = (29, 29, 33), (230, 230, 236)
    return "#{:02x}{:02x}{:02x}".format(*(round(a + (b - a) * t) for a, b in zip(lo, hi)))


def frac(x, total) -> float:
    """x / total clipped to 0..1, for bar widths. 0 when total is 0 or missing."""
    try:
        x, total = abs(float(x)), float(total)
    except (TypeError, ValueError):
        return 0.0
    return max(0.0, min(1.0, x / total)) if total else 0.0


def absmax(values) -> float:
    vals = [abs(float(x)) for x in values if x is not None]
    return max(vals) if vals else 0.0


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


# Metric tiles on the evaluation step, grouped by what they measure.
METRIC_GROUPS = [
    ("Semua lagu", ["recall", "ndcg"]),
    ("Lagu ulang", ["recall_rep", "ndcg_rep"]),
    ("Lagu baru", ["recall_exp", "ndcg_exp"]),
    ("Bias", ["rep_bias", "rep_ratio_rec", "rep_ratio_gt", "pop_bias"]),
]


def song_name(track) -> str:
    """Fictional title of a track ID, '' when aliases are off or the ID is a toy letter."""
    from app import aliases
    return aliases.current.track(track)


def user_name(user_id) -> str:
    from app import aliases
    return aliases.current.user(user_id)


def aliases_on() -> bool:
    from app import aliases
    return aliases.current.enabled


def register(env) -> None:
    env.filters.update(num=num, signed=signed, integer=integer, sci=sci, ln=ln)
    env.globals.update(song_name=song_name, user_name=user_name, aliases_on=aliases_on, norm=norm, wave_path=wave_path, numbers_text=numbers_text, fp_code=fp_code,
                       heat_fill=heat_fill, bar_parts=bar_parts,
                       bar_geometry=bar_geometry, frac=frac, absmax=absmax, METRIC_GROUPS=METRIC_GROUPS,
                       METRIC_LABELS=METRIC_LABELS, METRIC_HELP=METRIC_HELP)
