"""Part means of the four statistics of the cost of 4.3, step 2, on the real ROSE-1 training scans, from the
forms experiment's rows of the real pictures. Means and SDs over parts only are printed (ROSE-1: Ma et al.
2021; Hao et al. 2022; doi:10.5281/zenodo.12775880): no value of a single scan.

Usage: python -I part_means.py OCTA_DIR
"""
import json
import math
import sys

import numpy as np

O = sys.argv[1]
rows = {}
with open(O + "/restricted/forms/fit/real__rose1.jsonl") as handle:
    for line in handle:
        row = json.loads(line)
        rows[row["key"]] = row
assert len(rows) == 30
splits = json.load(open(O + "/forms/out/splits.json"))["parts"]["rose1"]
every = sorted(rows)
unread = ["train_11", "train_14", "train_17", "train_26", "train_29"]
named_check = ["train_%02d" % n for n in (2, 5, 8, 11, 14, 17, 20, 23, 26, 29)]
parts = {
    "all 30 scans": every,
    "forms fit list (20)": splits["fit"],
    "forms check list (10)": splits["check"],
    "4.3 as reviewed: fit part (20)": [k for k in every if k not in named_check],
    "4.3 as reviewed: check part (10)": named_check,
    "4.3 reworked: fit part (25)": [k for k in every if k not in unread],
    "4.3 reworked: check part (5)": unread,
}
stats = ["wide_grain_cv", "ridge_over_V", "ridge_beading_cv", "V_over_W"]
for name, keys in parts.items():
    out = []
    for s in stats:
        v = np.array([rows[k][s] for k in keys], dtype=float)
        v = v[np.isfinite(v)]
        out.append(f"{s} {v.mean():.3f} (SD {v.std(ddof=1):.3f}, n {len(v)})")
    print(f"{name}: " + "; ".join(out))
a = np.array([rows[k]["wide_grain_cv"] for k in parts["4.3 reworked: fit part (25)"]], dtype=float)
b = np.array([rows[k]["wide_grain_cv"] for k in parts["4.3 reworked: check part (5)"]], dtype=float)
se = math.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
print(f"reworked parts, grain of wide vessels: difference {a.mean() - b.mean():+.4f}, SE of the difference {se:.4f}, "
      f"ratio {abs(a.mean() - b.mean()) / se:.2f}")
a = np.array([rows[k]["wide_grain_cv"] for k in parts["4.3 as reviewed: fit part (20)"]], dtype=float)
b = np.array([rows[k]["wide_grain_cv"] for k in parts["4.3 as reviewed: check part (10)"]], dtype=float)
se = math.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
print(f"parts as reviewed, grain of wide vessels: difference {a.mean() - b.mean():+.4f}, SE {se:.4f}, ratio {abs(a.mean() - b.mean()) / se:.2f}")
