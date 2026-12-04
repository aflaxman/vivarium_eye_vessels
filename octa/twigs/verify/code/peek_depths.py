"""Where the drawn vessels of a design lie in depth against the capillaries of the superficial bed about them (lobules 6001)."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
O = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa")
for name, prefix in (("lobules", O / "round2/lobules/networks/6001_fovea3mm"), ("fitted", O / "round2/fitted/networks/6001_fovea3mm")):
    nodes = pd.read_parquet(str(prefix) + "_nodes.parquet"); seg = pd.read_parquet(str(prefix) + "_segments.parquet")
    x, y, z = (nodes[c].to_numpy(float) for c in ("x", "y", "depth"))
    a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
    mx, my, mz = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b]), 0.5 * (z[a] + z[b])
    length = np.sqrt((x[a]-x[b])**2 + (y[a]-y[b])**2 + (z[a]-z[b])**2)
    cap = (seg["kind"].to_numpy() == 3) & (seg["bed"].to_numpy() == 1)
    inside = (np.abs(mx) < 1.5) & (np.abs(my) < 1.5)
    print(name, "superficial capillary length in the 3 mm field, mm/mm2:", round(float(length[cap & inside].sum() / 9.0), 2), "| bed 0:", round(float(length[(seg["bed"].to_numpy() == 0) & inside].sum() / 9.0), 2), "| lumen median um", round(float(2000 * np.median(seg["radius"].to_numpy()[cap])), 2), "sd", round(float(2000 * np.std(seg["radius"].to_numpy()[cap])), 2))
    tree = cKDTree(np.c_[mx[cap], my[cap]])
    drawn = (seg["role"].to_numpy() == 0) & inside
    d, k = tree.query(np.c_[mx[drawn], my[drawn]], k=8)
    local = np.median(mz[cap][k], axis=1)
    off = 1000 * (mz[drawn] - local)
    lum = 2000 * seg["radius"].to_numpy()[drawn]
    for lo, hi in ((0, 15), (15, 20), (20, 30), (30, 99)):
        p = (lum >= lo) & (lum < hi)
        print(f"   drawn {lo}-{hi} um: depth minus the local capillaries, median {np.median(off[p]):+.1f} um (quartiles {np.percentile(off[p], 25):+.1f} to {np.percentile(off[p], 75):+.1f}); capillary depth there {1000 * np.median(local[p]):.0f} um; nearest capillary middle {1000 * np.median(d[p][:, 0]):.0f} um away in the plane")
    # capillary strand statistics: degree of nodes
    deg = np.bincount(np.r_[a[cap], b[cap]], minlength=len(nodes))
    print("   capillary node degrees (1,2,3,4+):", [int((deg == k).sum()) for k in (1, 2, 3)], int((deg >= 4).sum()), "| piece length median um", round(float(1000 * np.median(length[cap])), 1))
