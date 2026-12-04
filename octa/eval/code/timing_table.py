"""Markdown table of the time of each kind of run, from the run records (pilots and extras included)."""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paths  # noqa: E402

groups: dict[tuple, list[dict]] = defaultdict(list)
total = 0.0
for p in sorted(paths.RUNS.glob("*.json")) + sorted(paths.RUNS_DEV.glob("*.json")):
    if p.name.startswith("_"):
        continue
    r = json.loads(p.read_text())
    stage = {"filter_dev": "development: filter", "simulated_dev": "development: simulated"}.get(r.get("stage", "?"), r.get("stage", "?"))
    if r.get("weights_from_run"):  # a network scored from saved weights: no training in this record
        stage += ", saved weights"
    if p.name.startswith("pilot__"):
        stage = "pilot"
    if p.name.startswith("extra__"):
        stage = "extra"
    key = (stage, r.get("test_set", "-"), r.get("net", r.get("method", "-")), r.get("steps", "-"), r.get("crop", "-"), r.get("threads", 2 if "steps" in r else "-"))
    groups[key].append(r)
    total += r.get("train_time_s", r.get("search_time_s", 0.0)) + r.get("eval_time_s", 0.0)
print("| kind of run | test set | network or filter | steps | window, px | threads | runs | training or search per run, s (median; range) | scoring per run, s (median) |")
print("|---|---|---|---|---|---|---|---|---|")
order = {"filter": 0, "supervised": 1, "simulated": 2, "few_labels": 3, "extra": 4, "pilot": 5, "development: filter": 6, "development: simulated": 7,
         "development: simulated, saved weights": 8, "simulated, saved weights": 9}
for key in sorted(groups, key=lambda k: (order.get(k[0], 9), str(k[1]), str(k[2]), k[3] if isinstance(k[3], int) else 0, str(k[4]))):
    rs = groups[key]
    t = np.array([r.get("train_time_s", r.get("search_time_s", 0.0)) for r in rs])
    e = np.array([r.get("eval_time_s", 0.0) for r in rs])
    print(f"| {key[0]} | {key[1]} | {key[2]} | {key[3]} | {key[4]} | {key[5]} | {len(rs)} | {np.median(t):.0f}; {t.min():.0f}-{t.max():.0f} | {np.median(e):.0f} |")
print()
print(f"Sum over all records in runs/ and runs_dev/: {total / 60:.0f} min.")
