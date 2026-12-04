"""The layout variants on four OCTAGON check eyes (out/mine__octagon__self_w__variants.jsonl) beside the same
eyes as built (out/mine__octagon__self_w.jsonl, seed 1): miss against the real eyes, in SE of the pairs.
    python analyse_variants_octagon.py   -> out/mine__octagon__self_w__variants.md
"""
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent.parent / "out"
STATS = ("ridge_over_Vs", "ridge_fwhm_um", "beading", "cut15_over_W", "ends_per_mm", "closed_share")
LABELS = ("spec", "ne:W-D17", "ne:W-I1")
rows = [json.loads(line) for line in (OUT / "mine__octagon__self_w__variants.jsonl").read_text().splitlines()]
keys = sorted({r["key"] for r in rows})
rows += [dict(r) for r in map(json.loads, (OUT / "mine__octagon__self_w.jsonl").read_text().splitlines()) if r["key"] in keys and r["seed"] in (0, 1) and r["variant"] in ("real", "base")]
by = defaultdict(dict)
for r in rows:
    by[(r["variant"], r["label"])][r["key"]] = r
text = [f"# OCTAGON, {len(keys)} check eyes ({', '.join(keys)}), one seed: miss against the real eyes (in SE of the pairs)", "", "| layout | label | " + " | ".join(STATS) + " |", "|---|---|" + "---|" * len(STATS)]
result = {}
for variant in ("base", "lumen-1", "lumen+1", "less_random"):
    for label in LABELS:
        cells = []
        for s in STATS:
            d = np.array([by[(variant, label)][k][s] - by[("real", "real")][k][s] for k in keys if k in by[(variant, label)] and by[(variant, label)][k].get(s) is not None and by[("real", "real")][k].get(s) is not None])
            if len(d) < 3:
                cells.append("-")
                continue
            se = d.std(ddof=1) / np.sqrt(len(d))
            result[f"{variant}|{label}|{s}"] = [float(d.mean()), float(d.mean() / se)]
            cells.append(f"{d.mean():+.3f} ({d.mean() / se:+.1f})")
        text.append(f"| {variant} | {label} | " + " | ".join(cells) + " |")
(OUT / "mine__octagon__self_w__variants.md").write_text("\n".join(text) + "\n")
(OUT / "mine__octagon__self_w__variants.json").write_text(json.dumps(result, indent=1) + "\n")
print("\n".join(text))
