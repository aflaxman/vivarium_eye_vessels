"""(second agent) A CHECK OF MY OWN of the largest hole of the superficial bed, with no code of either judge: the largest circle with its centre in a
box that holds no centre line of the superficial bed (pieces that are not drawn, label bed 1) and no lumen of a drawn vessel, on points sampled every
2 um along every piece and a grid of 4 um; places within 0.5 mm of the foveal centre are left out (the avascular zone).

    python jc_owncircle.py X0 Y0 X1 Y1 NAME=PREFIX [NAME=PREFIX ...]      (the box in mm; every network has to save it)"""
import sys
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
x0, y0, x1, y1 = (float(v) for v in sys.argv[1:5])
H = 0.004
gx, gy = np.arange(x0, x1 + 1e-9, H), np.arange(y0, y1 + 1e-9, H)
px, py = np.meshgrid(gx, gy)
pts = np.column_stack([px.ravel(), py.ravel()])
keep = np.hypot(pts[:, 0], pts[:, 1]) >= 0.5
res = {}
for arg in sys.argv[5:]:
    name, prefix = arg.split("=", 1)
    n, s = pd.read_parquet(prefix + "_nodes.parquet"), pd.read_parquet(prefix + "_segments.parquet")
    x, y = n["x"].to_numpy(), n["y"].to_numpy()
    a, b, role, bed, rad = s["a"].to_numpy(), s["b"].to_numpy(), s["role"].to_numpy(), s["bed"].to_numpy(), s["radius"].to_numpy()
    def samples(sel):
        ax, ay, bx, by = x[a[sel]], y[a[sel]], x[b[sel]], y[b[sel]]
        k = np.maximum(1, np.ceil(np.hypot(bx - ax, by - ay) / 0.002).astype(int))
        owner = np.repeat(np.arange(len(k)), k + 1)
        t = (np.arange(len(owner)) - (np.cumsum(k + 1) - (k + 1))[owner]) / k[owner]
        return np.column_stack([ax[owner] + t * (bx - ax)[owner], ay[owner] + t * (by - ay)[owner]]), rad[sel][owner]
    cap, _ = samples((role != 0) & (bed == 1))
    drw, dr = samples(role == 0)
    d_cap, _ = cKDTree(cap).query(pts)
    d_d, j = cKDTree(drw).query(pts)
    free = np.minimum(d_cap, d_d - dr[j])
    free[~keep] = -1.0
    res[name] = free
    k = int(np.argmax(free))
    print(f"{name}: superficial pieces {int(((role != 0) & (bed == 1)).sum())}; the largest circle {2000 * free[k]:.1f} um across at ({pts[k, 0]:.3f}, {pts[k, 1]:.3f}) mm")
names = list(res)
for nm in names:
    k = int(np.argmax(res[nm]))
    print(f"   at the place of the largest circle of {nm}: " + "; ".join(f"{o} {2000 * max(res[o][k], 0):.1f} um" for o in names))
