"""go_with.py REAL.json MEASURED.json NAME ... : how the greys of a picture go together between scans (rank correlation): real scans and drawn ones; and the robust spread of each in levels."""
import json, sys
import numpy as np
from scipy.stats import spearmanr
real = json.load(open(sys.argv[1]))["real"]; got = json.load(open(sys.argv[2])); R = ["grey_line", "grey_floor", "grey_middle", "floor_over_line", "black_share_far", "grain_middle_sd", "grey_skew", "beads", "width"]
rsd = lambda v: (np.nanpercentile(v, 84.13) - np.nanpercentile(v, 15.87)) / 2
for name, d in [("real", real)] + [(n, got[n]) for n in sys.argv[3:]]:
    M = np.array([[v.get(r, np.nan) for r in R] for v in d.values()], float); ok = np.isfinite(M).all(0); print(name, len(M)); r = spearmanr(M[:, ok]).statistic
    names = [a for a, o in zip(R, ok) if o]; print(" " * 18 + "".join(f"{a[:11]:>13s}" for a in names))
    for a, row, m, s in zip(names, r, np.nanmedian(M[:, ok], 0), [rsd(M[:, k]) for k in np.flatnonzero(ok)]): print(f"{a:18s}" + "".join(f"{x:13.2f}" for x in row) + f"    median {m:.3f} spread {s:.3f}")
