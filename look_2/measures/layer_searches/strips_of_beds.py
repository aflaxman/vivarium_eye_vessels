"""mm per mm2 of each bed above a cut, by the distance outside the avascular zone: python strips_of_beds.py CUT NET.pkl ..."""
import json, pickle, sys
import os
sys.path.insert(0, os.environ.get("LOOK2_SRC", "/dev/shm/look2/src_g"))
import numpy as np
from vivarium_eye_vessels.octa import surfaces
cut = float(sys.argv[1]); edges = (0, 0.05, 0.1, 0.15, 0.2, 0.3, 0.45, 0.7, 1.0)
for path in sys.argv[2:]:
    nd, sg, meta, grid = pickle.load(open(path, "rb")); z = meta["avascular_zone"]
    if "outline" not in str(list(z))[:400]:
        print(list(z)[:20])
    line = np.array(z["outline_mm"] if "outline_mm" in z else z["outline"]); th = np.arctan2(line[:, 1], line[:, 0]); o = np.argsort(th); rr = np.hypot(line[:, 0], line[:, 1])[o]; th = th[o]
    x, y, d = (nd[c].to_numpy(float) for c in ("x", "y", "depth")); a, b = sg["a"].to_numpy(), sg["b"].to_numpy(); mx, my, mz = (x[a] + x[b]) / 2, (y[a] + y[b]) / 2, (d[a] + d[b]) / 2 * 1000; long = np.hypot(x[a] - x[b], y[a] - y[b]); r = np.hypot(mx, my); t = np.arctan2(my, mx); off = r - np.interp(t, np.r_[th - 2 * np.pi, th, th + 2 * np.pi], np.r_[rr, rr, rr])
    s = surfaces.from_layer_grid(grid); k = (np.abs(mx) < 1.45) & (np.abs(my) < 1.45); c = np.full(len(r), np.nan); c[k] = s.boundary("IPL_INL", mx[k], my[k]) - cut; up = k & (mz < c); area = lambda lo, hi: float(np.mean([np.pi * ((q + hi) ** 2 - (q + lo) ** 2) for q in rr])); role, bed = sg["role"].to_numpy(), sg["bed"].to_numpy()
    print(path.split("/")[-1], f"cut {cut}"); print("   strip mm       " + "".join(f"{lo:.2f}-{hi:.2f} " for lo, hi in zip(edges, edges[1:])))
    for name, q in (("drawn, trees 1", (bed <= 1) & ~np.isin(role, (7, 8, 9, 10))), ("ring 8 9", np.isin(role, (8, 9))), ("bed 1 lines", (bed == 1) & (role == 7)), ("bed 2 all", bed == 2), ("bed 3 all", bed == 3)):
        print(f"   {name:15s}" + "".join(f"{long[q & up & (off > lo) & (off <= hi)].sum() / area(lo, hi):8.1f}  " for lo, hi in zip(edges, edges[1:])))
