"""EDA charts of the user sample -> docs/eda/*.png. Needs steps 02 and 03."""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from reacta.config import load_config, resolve  # noqa: E402
from reacta.data import eda  # noqa: E402
from reacta.utils.io import ensure_dir, read_json  # noqa: E402

BLUE, MUTED, INK, INK2, GRID = "#257de0", "#c4c4c4", "#191919", "#666666", "#e6e6e6"
MONTHS = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
plt.rcParams.update({"font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 12, "text.color": INK,
                     "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
                     "axes.edgecolor": MUTED, "axes.spines.top": False, "axes.spines.right": False})


def num(x, dec=0):
    """Indonesian number format: 1.234,5"""
    return f"{x:,.{dec}f}".translate(str.maketrans(",.", ".,"))


def new_chart(title, xlabel="", ylabel="", grid="y"):
    fig, ax = plt.subplots(figsize=(8, 4.5), layout="constrained")
    ax.set_title(title, loc="left", fontsize=15, fontweight="semibold", pad=14)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    if grid:
        ax.grid(axis=grid, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)
    return fig, ax


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/data.yaml")
    ap.add_argument("--out", default="docs/eda")
    args = ap.parse_args()
    cfg = load_config(resolve(args.config), kind="data")
    out = ensure_dir(resolve(args.out))
    sample, processed = Path(resolve(cfg.paths.sample)), Path(resolve(cfg.paths.processed))
    cols, min_s = cfg.columns.sessions, cfg.sampling.min_sessions

    manifest = read_json(sample / "manifest.json")
    stats = read_json(processed / "stats.json")
    ev = pd.read_parquet(sample / "events.parquet")
    sess = eda.session_table(ev, cols.user_id, cols.session_id, cols.ts)
    thousands = plt.FuncFormatter(lambda v, _: num(v))
    percent = plt.FuncFormatter(lambda v, _: f"{v:.0f}%")

    def save(fig, name):
        fig.savefig(out / name, dpi=200, facecolor="white")
        plt.close(fig)

    # 1. Sampling
    vals = [manifest["events_total"], manifest["events_kept"], stats["events_after_filter"]]
    labels = ["Data asli", f"Sampel {num(manifest['sample_permille'] / 10)}% user", f"User dengan ≥ {min_s} sesi"]
    fig, ax = new_chart("Jumlah event dari data asli sampai data yang dipakai", grid=None)
    ax.barh(labels, vals, height=0.5, color=[MUTED, BLUE, BLUE])
    for i, v in enumerate(vals):
        ax.text(v + vals[0] * 0.01, i, f"{num(v / 1e6, 1)} juta ({num(100 * v / vals[0], 1)}%)", va="center")
    ax.invert_yaxis()
    ax.set_xlim(0, vals[0] * 1.27)
    ax.xaxis.set_visible(False)
    ax.spines["bottom"].set_visible(False)
    save(fig, "01_sampling.png")

    # 2. Sessions per user
    n = sess.groupby(cols.user_id).size().to_numpy()
    top = 200
    counts, edges = np.histogram(np.minimum(n, top + 9), bins=np.arange(0, top + 11, 10))
    fig, ax = new_chart(f"Hanya {num(100 * (n >= min_s).mean(), 1)}% user sampel punya minimal {min_s} sesi",
                        "Jumlah sesi per user", "Jumlah user")
    ax.bar(edges[:-1], counts, width=8.8, align="edge", color=np.where(edges[:-1] >= min_s, BLUE, MUTED))
    ax.set_xticks([0, 50, 100, 150, 200], ["0", "50", "100", "150", "200+"])
    ax.yaxis.set_major_formatter(thousands)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in (MUTED, BLUE)]
    ax.legend(handles, [f"Dibuang: {num((n < min_s).sum())} user", f"Dipakai: {num((n >= min_s).sum())} user"],
              frameon=False, loc="upper right")
    save(fig, "02_sesi_per_user.png")

    # 3. Activity over time
    m = eda.sessions_per_day_by_month(sess["start"])
    first = pd.to_datetime(sess["start"].min(), unit="s")
    fig, ax = new_chart(f"Rata-rata sesi per hari, tiap bulan {first.year}",
                        f"Data dimulai {first.day} {MONTHS[first.month - 1]} {first.year}", "Sesi per hari")
    x = np.arange(len(m))
    ax.plot(x, m.to_numpy(), color=BLUE, linewidth=2, marker="o", markersize=8)
    for i in (0, len(m) - 1):
        ax.annotate(num(m.iloc[i]), (i, m.iloc[i]), xytext=(0, 11), textcoords="offset points", ha="center")
    ax.set_xticks(x, [MONTHS[p.month - 1] for p in m.index])
    ax.set_ylim(0, m.max() * 1.18)
    ax.yaxis.set_major_formatter(thousands)
    save(fig, "03_sesi_per_bulan.png")

    # 4. Hour of day
    h = eda.sessions_by_hour(sess["start"])
    peak = int(h.argmax())
    fig, ax = new_chart(f"Sesi paling banyak dimulai pukul {peak:02d}.00 UTC", "Jam mulai sesi (UTC)", "Jumlah sesi")
    ax.bar(np.arange(24), h, width=0.8, color=BLUE)
    ax.text(peak, h[peak] + h.max() * 0.02, num(h[peak]), ha="center")
    ax.set_xticks(range(0, 24, 3), [f"{i:02d}" for i in range(0, 24, 3)])
    ax.yaxis.set_major_formatter(thousands)
    save(fig, "04_jam_mendengar.png")

    # 5. Popularity
    share = eda.cumulative_play_share(ev[cols.track_id], stats["n_items"]) * 100
    xs = np.linspace(0, 100, len(share))
    k = round(0.05 * stats["n_items"])
    fig, ax = new_chart(f"5% lagu terpopuler mencakup {num(share[k])}% pemutaran",
                        "Persen lagu di katalog, dari yang paling populer", "Persen dari semua pemutaran")
    ax.plot(xs, share, color=BLUE, linewidth=2)
    ax.plot([5], [share[k]], "o", color=BLUE, markersize=9, markeredgecolor="white", markeredgewidth=2)
    ax.annotate(f"{num(k)} lagu: {num(share[k], 1)}%", (5, share[k]), xytext=(12, -5), textcoords="offset points")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 104)
    ax.xaxis.set_major_formatter(percent)
    ax.yaxis.set_major_formatter(percent)
    save(fig, "05_popularitas_lagu.png")

    # 6. Repeat listening
    z = np.load(processed / "sessions.npz")
    rep = eda.repeat_share_by_session(z["sess_tracks"], z["user_ptr"], min_s) * 100
    fig, ax = new_chart(f"Di sesi ke-{min_s}, {num(rep[-1])}% lagu sudah pernah didengar user",
                        f"Sesi ke- (user dengan ≥ {min_s} sesi)", "Persen lagu ulang")
    ax.plot(np.arange(1, min_s + 1), rep, color=BLUE, linewidth=2)
    ax.plot([min_s], [rep[-1]], "o", color=BLUE, markersize=8)
    ax.annotate(f"{num(rep[-1], 1)}%", (min_s, rep[-1]), xytext=(0, 11), textcoords="offset points", ha="center")
    ax.set_xticks([1, 10, 20, 30, 40, 50] if min_s == 50 else np.linspace(1, min_s, 6).round())
    ax.set_ylim(0, 100)
    ax.yaxis.set_major_formatter(percent)
    save(fig, "06_lagu_ulang.png")

    print("events", vals, "| users", len(n), int((n >= min_s).sum()), "| median sessions", np.median(n))
    print("per day", m.round().to_dict(), "| peak hour", peak, h[peak])
    print("share top 1/5/20 %", [round(share[int(stats["n_items"] * q)], 1) for q in (0.01, 0.05, 0.2)],
          "| never played", stats["n_items"] - ev[cols.track_id].nunique())
    print("repeat share at session 2, 10, last:", rep[[1, 9, -1]].round(1))


if __name__ == "__main__":
    main()
