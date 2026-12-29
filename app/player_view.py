"""Compact view of a Trace for the React player UI (web/). Display only, no model math.

A full trace carries attention matrices and every vector; the player needs the ranked
songs, the listening history and this target's metrics. Values are copied unchanged.
"""
import re

PLAYLIST_SIZE = 30     # songs in the Discover Weekly playlist (metrics still use the trace's top k)
NEW_SHELF_SIZE = 10    # songs in the "new for you" shelf
OFTEN_SHELF_SIZE = 10  # songs in the "often played" shelf


def _row(r: dict) -> dict:
    # "heard" = the user played it before the target session, so BL and SPR come from history.
    return {"rank": r["rank"], "track": r["track"], "bl": r["bl"], "spr": r["spr"], "p": r["p"],
            "score": r["score"], "heard": r["source"] == "riwayat", "hit": r["hit"]}


def player_view(tr: dict, track_name, user_name) -> dict:
    """tr: Trace dict with "fingerprints". track_name / user_name: id -> display name ("" if none)."""
    inp, ev = tr["input"], tr["evaluation"]
    rows = [_row(r) for r in tr["scores"]["rows"]]
    playlist = rows[:PLAYLIST_SIZE]
    new_songs = [r for r in rows if not r["heard"]][:NEW_SHELF_SIZE]
    often = sorted(({"track": a["track"], "count": len(a["listen_times"])} for a in tr["actr"]["tracks"]),
                   key=lambda a: -a["count"])[:OFTEN_SHELF_SIZE]
    sessions = [{"session_id": s["session_id"], "time": s["start_iso"], "tracks": s["tracks"]}
                for s in reversed(inp["sessions"])]
    truth = inp["ground_truth"]

    ids = {r["track"] for r in playlist + new_songs + often} | set(truth)
    for s in sessions:
        ids.update(s["tracks"])
    fps = tr.get("fingerprints") or {}
    top = rows[:ev["k"]]
    return {
        "user": {"id": inp["user_id"], "name": user_name(inp["user_id"])},
        "target": {"session_id": inp["target_session_id"], "time": inp["target_iso"], "tracks": truth},
        "model_name": tr["model_name"],
        "n_candidates": tr["scores"]["n_candidates"],
        "tracks": {str(t): {"name": track_name(t), "fp": fps.get(str(t))} for t in sorted(ids)},
        "playlist": playlist,
        "new_songs": new_songs,
        "often": often,
        "sessions": sessions,
        "stats": {"k": ev["k"], "hits_top_k": sum(r["hit"] for r in top),
                  "hits_playlist": sum(r["hit"] for r in playlist), "n_truth": len(set(truth)),
                  "recall": ev["metrics"].get("recall"), "ndcg": ev["metrics"].get("ndcg")},
    }


def parse_results(markdown: str) -> list:
    """Model rows of the first results table in docs/RESULTS.md (written by 05_evaluate.py).

    That file is in git, so it is available even without outputs/results.
    """
    header, out = None, []
    for line in markdown.splitlines():
        if not line.startswith("|"):
            if out:
                break
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells[0] == "Model":
            header = cells
        elif header and not set(cells[0]) <= {"-", ":"}:
            values = {}
            for name, cell in zip(header[2:], cells[2:]):
                m = re.match(r"[-−+]?\d+(?:\.\d+)?", cell)
                values[name.lower()] = float(m.group().replace("−", "-")) if m else None
            out.append({"model": cells[0], "runs": int(cells[1]), **values})
    return out
