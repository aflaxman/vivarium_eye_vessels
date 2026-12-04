"""Where in the bed the pressure is used: dissipation of the pieces that are not stems, by their distance in
the plane from the nearest node of a stem (arterial, venous), and by the speed of red cells in them."""
import sys, json
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
prefix, npz = sys.argv[1], sys.argv[2]
seg = pd.read_parquet(f"{prefix}_segments.parquet"); nodes = pd.read_parquet(f"{prefix}_nodes.parquet"); meta = json.load(open(f"{prefix}.json"))
z = np.load(npz); s, q, p = z["segment"], z["flow"], z["pressure"]
A, B = seg["a"].to_numpy(), seg["b"].to_numpy()
a, b = A[s], B[s]
role, kind, bed, rad = (seg[k].to_numpy()[s] for k in ("role", "kind", "bed", "radius"))
names = meta["roles"]; x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
infield = (np.abs(mx) <= 1.5) & (np.abs(my) <= 1.5)
dp = p[a] - p[b]; diss = np.where(np.isfinite(q * dp), q * dp, 0.0); tot = diss[infield].sum()
drawn = np.isin(seg["role"].to_numpy(), [0] + ([names.index("dissolving stem")] if "dissolving stem" in names else []))
K = seg["kind"].to_numpy()
speed = np.abs(q) / (np.pi * np.maximum(rad - 0.0009, 0.25 * rad) ** 2)
notdrawn = ~np.isin(role, [0] + ([names.index("dissolving stem")] if "dissolving stem" in names else []))
for nm, k in (("arterial", 1), ("venous", 2)):
    m = drawn & (K == k)
    pts = np.unique(np.r_[A[m], B[m]])
    d, _ = cKDTree(np.column_stack([x[pts], y[pts]])).query(np.column_stack([mx, my]))
    print(f"share of the dissipation in pieces that are not drawn, by distance from the nearest drawn {nm} vessel:")
    for lo, hi in ((0, 0.03), (0.03, 0.06), (0.06, 0.1), (0.1, 0.2), (0.2, 0.4), (0.4, 9)):
        m2 = infield & notdrawn & (d >= lo) & (d < hi)
        Lm = np.hypot(x[a] - x[b], y[a] - y[b])[m2].sum()
        print(f"   {int(1e3*lo):4d}-{int(1e3*hi):4d} um: {diss[m2].sum()/tot:.3f}  (length {Lm:.0f} mm, median speed {np.median(speed[m2]) if m2.any() else 0:.2f} mm/s)")
print("share of dissipation by speed of red cells (not drawn):")
for lo, hi in ((0, 0.5), (0.5, 1), (1, 2), (2, 4), (4, 8), (8, 1e9)):
    m2 = infield & notdrawn & (speed >= lo) & (speed < hi)
    print(f"   {lo}-{hi} mm/s: {diss[m2].sum()/tot:.3f}  length share {np.hypot(x[a]-x[b], y[a]-y[b])[m2].sum()/np.hypot(x[a]-x[b], y[a]-y[b])[infield & notdrawn].sum():.3f}")
