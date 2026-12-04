"""The fit's cost statistics for the proposal as section 8.2 writes it (labels prop:*, rendered by run_mine.py
with theirs=1) on a check part, beside the fit's own check rows of the other labels.

    python prop_cost.py octagon | giarratano   -> out/prop_cost__SET.md
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FORMS = HERE.parents[1]
name = sys.argv[1]
kind = {"octagon": "self_w", "giarratano": "hand_w", "rose1": "self_w"}[name]
RESTRICTED = FORMS.parent / "restricted" / "forms"
real_path = {"octagon": FORMS / "fit" / "out" / "real__octagon.jsonl", "giarratano": FORMS / "out" / "real__giarratano.jsonl", "rose1": RESTRICTED / "fit" / "real__rose1.jsonl"}[name]
stats = ("ridge_over_V", "ridge_beading_cv", "wide_grain_cv", "wide_edge_um", "V_over_W") if name != "giarratano" else ("ridge_over_W", "ridge_beading_cv")
tag = "__prop" if name != "rose1" else ""
extra = ("ridge_fwhm_um",)
real = {r["key"]: r for r in map(json.loads, real_path.read_text().splitlines())}
sd = {s: float(np.std([r[s] for r in real.values() if r["part"] == "fit" and r.get(s) is not None], ddof=1)) for s in stats + extra}
rows = defaultdict(lambda: defaultdict(list))
for r in map(json.loads, ((FORMS / "fit" / "out" if name != "rose1" else RESTRICTED / "fit") / f"check__{name}__{kind}.jsonl").read_text().splitlines()):
    if r["label"] in ("spec", "vl", "ne:W-D17", "ne:W-I1", "ne:LN-D17", "fit:LN-D17", "fit:W-D17", "fit:W-I1"):
        rows[r["label"]][r["key"]].append({s: r.get(s) for s in stats + extra})
mine = (HERE.parent / "out" if name != "rose1" else RESTRICTED / "verify") / f"mine__{name}__{kind}{tag}.jsonl"
have = set(rows)  # labels that the fit rendered on this check part: its rows are used; mine only for the others
for r in map(json.loads, mine.read_text().splitlines()):
    if r["label"] != "real" and r["label"] not in have:
        rows[r["label"]][r["key"]].append({s: r.get("their_" + s) for s in stats + extra})
keys = sorted(k for k in real if real[k]["part"] == "check")
text = [f"# {name} check part: the fit's cost statistics, miss in SD of the fit part (in SE of the pairs)", "", "| label | " + " | ".join(stats) + " | cost | cost without the edge | width of ridges (um) |", "|---|" + "---|" * (len(stats) + 3)]
for label in ("spec", "vl", "ne:W-D17", "ne:W-I1", "prop:W-D17", "prop:W-I1", "ne:LN-D17", "fit:LN-D17", "fit:W-D17", "fit:W-I1"):
    if label not in rows:
        continue
    cells, cost, noedge = [], 0.0, 0.0
    for s in stats + extra:
        d = np.array([np.mean([x[s] for x in rows[label][k] if x[s] is not None]) - real[k][s] if rows[label].get(k) and any(x[s] is not None for x in rows[label][k]) and real[k].get(s) is not None else np.nan for k in keys])
        m, se = np.nanmean(d), np.nanstd(d, ddof=1) / np.sqrt(np.isfinite(d).sum())
        if s in stats:
            cells.append(f"{m / sd[s]:+.2f} ({m / se:+.1f})")
            cost += (m / sd[s]) ** 2
            noedge += 0.0 if s == "wide_edge_um" else (m / sd[s]) ** 2
        else:
            width = f"{m:+.2f} ({m / se:+.1f} SE)"
    text.append(f"| {label} | " + " | ".join(cells) + f" | {cost:.2f} | {noedge:.2f} | {width} |")
(HERE.parent / "out" / f"prop_cost__{name}.md").write_text("\n".join(text) + "\n")
print("\n".join(text))
