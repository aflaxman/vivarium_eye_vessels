import sys, json
import numpy as np, pandas as pd
from matplotlib.path import Path as MP
for pre in sys.argv[1:]:
    n = pd.read_parquet(pre + "_nodes.parquet"); s = pd.read_parquet(pre + "_segments.parquet"); meta = json.load(open(pre + ".json"))
    ring = np.array(meta["avascular_zone_outline_mm"]); roles = meta["roles"]
    x, y = n["x"].to_numpy(), n["y"].to_numpy()
    a, b = s["a"].to_numpy(), s["b"].to_numpy()
    mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
    ang = np.arctan2(ring[:, 1], ring[:, 0]); o = np.argsort(ang); rr = np.hypot(ring[:, 0], ring[:, 1])[o]; ang = ang[o]
    lim = np.interp(np.arctan2(my, mx), ang, rr, period=2 * np.pi)
    inside = lim - np.hypot(mx, my)
    m = inside > 0.002
    print(pre.split("/")[-1], "pieces more than 2 um inside the outline (radially):", int(m.sum()))
    for (bed, role), g in s[m].assign(ins=1e3 * inside[m], mx=mx[m], my=my[m]).groupby(["bed", "role"]):
        print(f"   bed {bed} role {roles[role]}: {len(g)} pieces, deepest {g['ins'].max():.1f} um, about ({g['mx'].mean():.3f}, {g['my'].mean():.3f}), lumen {2e3 * g['radius'].mean():.1f}")
