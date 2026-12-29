"""Compact view for the React UI: values copied unchanged, labels and counts consistent."""
from app.player_view import PLAYLIST_SIZE, parse_results, player_view


def _trace(n=40):
    rows = [{"rank": i + 1, "track": i + 1, "bl": 0.1, "spr": 0.2, "p": 0.3, "score": 1.0 - i / 100,
             "source": "riwayat" if i % 2 else "tebakan g", "repeat": False, "hit": i in (0, 20, 35)}
            for i in range(n)]
    return {"model_name": "REACTA-P", "fingerprints": {"1": {"hue": 10, "cells": [0] * 16}},
            "input": {"user_id": 7, "target_session_id": 9, "target_iso": "t", "ground_truth": [1, 21, 36],
                      "sessions": [{"session_id": 1, "start_iso": "a", "tracks": [500]},
                                   {"session_id": 2, "start_iso": "b", "tracks": [501]}]},
            "actr": {"tracks": [{"track": 500, "listen_times": [1]}, {"track": 501, "listen_times": [1, 2]}]},
            "scores": {"rows": rows, "n_candidates": 50000},
            "evaluation": {"k": 10, "metrics": {"recall": 33.3, "ndcg": 40.0}}}


def test_player_view():
    v = player_view(_trace(), lambda t: f"T{t}", lambda u: "U")
    assert len(v["playlist"]) == PLAYLIST_SIZE
    assert [r["rank"] for r in v["playlist"]] == list(range(1, 31))
    assert v["stats"]["hits_top_k"] == 1 and v["stats"]["hits_playlist"] == 2
    assert not any(r["heard"] for r in v["new_songs"])
    assert [s["session_id"] for s in v["sessions"]] == [2, 1]      # newest first
    assert v["often"][0] == {"track": 501, "count": 2}
    assert v["tracks"]["1"] == {"name": "T1", "fp": {"hue": 10, "cells": [0] * 16}}
    used = {r["track"] for r in v["playlist"] + v["new_songs"] + v["often"]} | {500, 501, 36}
    assert used <= {int(t) for t in v["tracks"]}


def test_parse_results_reads_first_table_only():
    md = ("x\n\n| Model | Run | NDCG | RepBias |\n|---|---|---|---|\n| A | 1 | 13.12 ± 0.00 | -0.54 ± 0.38 |\n"
          "| B | 3 | 1.50 ± 0.02 | 2.00 |\n\n| Model | Run | NDCG |\n|---|---|---|\n| C | 1 | 9 |\n")
    assert parse_results(md) == [{"model": "A", "runs": 1, "ndcg": 13.12, "repbias": -0.54},
                                 {"model": "B", "runs": 3, "ndcg": 1.5, "repbias": 2.0}]
