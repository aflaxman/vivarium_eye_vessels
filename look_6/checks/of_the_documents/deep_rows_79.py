"""deep_rows_79.py NINE.json : the rows of the deep table of docs/validation.md, 7.9, on nine pictures (rows_f/deep/scripts/all_rows.py),
beside the published range and the column of the bed of 28 December."""
import json, sys
import numpy as np
N = json.load(open(sys.argv[1]))
K = [("dark middle: width, mm", 2), ("height, mm", 2), ("ridges 80-0 um inside the rim, mm a mm2", 1), ("ridges 0-60 um outside", 1), ("ridges 150-300", 1), ("ridges 500-900", 1), ("brightness of ridges 0-60 um outside", 2), ("brightness 500-900", 2),
     ("turn over 60 um farther out, deg", 1), ("along the rim 500-900", 2), ("goes on for 200 um", 2), ("gathering points a mm2", 1), ("strongest place", 2), ("eighth place", 2), ("50-80", 2), ("80-120", 2), ("circle 50 um", 1), ("circle 110 um", 1), ("circle 200 um", 1), ("grey under 0.3 mm", 3), ("likeness to the upper one in the dark middle", 2), ("grains 80: length over width", 2), ("grains 80: per mm2", 0)]
lines = open("SCRATCH/mend/docs/validation.md", encoding="utf-8").read().split("\n")
i = next(j for j, l in enumerate(lines) if l.startswith("*The deep slab*, where a ridge")); i = next(j for j in range(i, len(lines)) if lines[j].startswith("|---")) + 1
P = json.load(open("SCRATCH/rows_f/deep/out/published_first_cuts.json"))
for (k, d) in K:
    row = [c.strip() for c in lines[i].strip().strip("|").split("|")]; i += 1
    v = np.array([p[k] for p in N.values()]); r = lambda x: f"{x:.{d}f}".replace("-0.00", "0.00"); lo, hi = (float(a) for a in row[1].split(" to "))
    q = np.round(v, d); p = np.mean([x[k] for x in P.values()])
    print(f"{row[0][:88]:88s} | pub {row[1]:16s} mean {p:8.4f} | W3 {row[3]:16s} | now {r(v.min())} to {r(v.max())} mean {v.mean():.4f} | below {(q < lo).sum()} above {(q > hi).sum()}")
print("circles", {r: round(float(np.mean([p[f'circle {r} um'] for p in N.values()])), 2) for r in (50, 80, 110, 150, 200)})
