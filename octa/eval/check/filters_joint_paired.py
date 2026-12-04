"""Audit: the rows 'earlier simulator only' against the best filter when the filter's parameters come
from the joint search of filters_joint_search.py (training images only), per test image.

    python -I filters_joint_paired.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "code"))
import datasets  # noqa: E402
import filters  # noqa: E402
import metrics  # noqa: E402

joint = json.loads((HERE / "out" / "filters_joint_search.json").read_text())
runs = HERE.parent / "runs"
lines = []
for test in ("giarratano", "rose1_svc", "octa500_3m"):
    tst = datasets.load(test, "test")
    best = max(("adaptive_threshold", "vesselness"), key=lambda m: joint[f"{test}/{m}"]["joint"]["train_score"])  # chosen by the TRAINING score
    j = joint[f"{test}/{best}"]["joint"]
    params = {k: (tuple(v) if isinstance(v, list) else v) for k, v in j["params"].items()}
    make_map = filters.METHODS[best][2]
    rows = {s.sid: metrics.score(filters.remove_small(make_map(filters._prep(s), **params) > j["cut"], j["min_size"]), s.target, s.centre, s.valid) for s in tst}
    f = np.array([rows[s.sid]["dice"] for s in tst])
    old_best = max(("adaptive_threshold", "vesselness"), key=lambda m: json.loads((runs / f"filter__{test}__{m}.json").read_text())["summary"]["dice"]["mean"])
    old = json.loads((runs / f"filter__{test}__{old_best}.json").read_text())
    t = (f"{test}: best filter by training score after the joint search: {best}, test Dice {f.mean():.4f} +- {f.std(ddof=1):.4f}, clDice {np.mean([r['cldice'] for r in rows.values()]):.3f}, "
         f"predicted fraction {np.mean([r['pred_fraction'] for r in rows.values()]):.3f}; best filter row of the tables: {old_best} {old['summary']['dice']['mean']:.4f}")
    print(t)
    lines.append(t)
    for name in (f"sim__kreitner__{test}__unet__s0", f"sim__kreitner__{test}__frnet__s0", f"sim__kreitnerstroke__{test}__unet__s0", f"sup__{test}__unet__s0"):
        p = runs / f"{name}.json"
        if not p.exists():
            continue
        rec = json.loads(p.read_text())
        d = np.array([r["dice"] for r in rec["per_image"]]) - f
        o = {r["sid"]: r["dice"] for r in old["per_image"]}
        d_old = np.array([r["dice"] - o[r["sid"]] for r in rec["per_image"]])
        t = (f"    {name:42s} minus the filter: {d.mean():+.4f} +- {d.std(ddof=1):.4f}, better on {int((d > 0).sum())} of {len(d)}"
             f"   (against the filter row of the tables: {d_old.mean():+.4f}, better on {int((d_old > 0).sum())})")
        print(t)
        lines.append(t)
(HERE / "out" / "filters_joint_paired.log").write_text("\n".join(lines) + "\n")
