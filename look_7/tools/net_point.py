"""net_point.py PATTERN EYES : pointing of the drawn pieces at the nearest foot (and about every foot, all pieces) by distance: mean of cos 2(piece - radius), weighted by length x lumen area, for the crowns (role 3 of bed 3), the capillaries (role 7 of bed 3) and the beds above it (bed 2, bed 4), and the length a mm2 of each by distance. env MORE=1: by eye."""
import glob, os, pickle, sys
import numpy as np
from scipy.spatial import cKDTree
RINGS = [(0, 40), (40, 100), (100, 160), (160, 230), (230, 310), (310, 400), (400, 500)]
eyes = sys.argv[2].split(","); T = {}
for e in eyes:
    f = glob.glob(sys.argv[1].replace("*", e))[0]; nodes, seg, meta, grid = pickle.load(open(f, "rb")); X, Y = nodes["x"].to_numpy(), nodes["y"].to_numpy(); c = meta["field"]["centre"]; a, b, bed, role, rad = (seg[k].to_numpy() for k in ("a", "b", "bed", "role", "radius"))
    foot = np.intersect1d(np.unique(np.r_[a[np.isin(role, (5, 6))], b[np.isin(role, (5, 6))]]), np.unique(np.r_[a[bed == 3], b[bed == 3]])); P = np.column_stack([X[foot], Y[foot]]); tree = cKDTree(P); mx, my = (X[a] + X[b]) / 2, (Y[a] + Y[b]) / 2; inside = (np.abs(mx - c[0]) < 1.5) & (np.abs(my - c[1]) < 1.5) & (np.hypot(mx, my) > .5); L = np.hypot(X[a] - X[b], Y[a] - Y[b]); th = np.arctan2(Y[b] - Y[a], X[b] - X[a])
    kinds = {"crowns": (bed == 3) & (role == 3), "capillaries": (bed == 3) & (role == 7), "bed 2": bed == 2, "bed 4": bed == 4}
    pf = P[(np.abs(P[:, 0] - c[0]) < 1.5) & (np.abs(P[:, 1] - c[1]) < 1.5)]
    for k, m in kinds.items():
        z = np.nonzero(m & inside)[0]; t2 = cKDTree(np.column_stack([mx[z], my[z]]))
        for j, (lo, hi) in enumerate(RINGS):
            for p in pf:
                q = np.array(t2.query_ball_point(p, hi / 1e3), int)
                if not len(q): continue
                q = z[q]; dx, dy = mx[q] - p[0], my[q] - p[1]; d = np.hypot(dx, dy) * 1e3; q, dx, dy = q[d >= lo], dx[d >= lo], dy[d >= lo]; w = L[q] * rad[q] ** 2; cc = np.cos(2 * (th[q] - np.arctan2(dy, dx))); r = T.setdefault((k, j), [0., 0., 0., 0]); r[0] += (w * cc).sum(); r[1] += w.sum(); r[2] += L[q].sum(); r[3] += np.pi * (hi ** 2 - lo ** 2) / 1e6
    T["feet"] = T.get("feet", 0) + len(pf) / 9 / len(eyes)
print(f"{sys.argv[1]}  feet a mm2 {T['feet']:.2f}   rings {RINGS}")
for k in ("crowns", "capillaries", "bed 2", "bed 4"):
    row = [T.get((k, j), [0, 1, 0, 1]) for j in range(len(RINGS))]; print(f"  {k:12s} pointing " + " ".join(f"{r[0] / max(r[1], 1e-12):6.3f}" for r in row) + "    mm/mm2 " + " ".join(f"{r[2] / r[3]:6.2f}" for r in row) + "    weight " + " ".join(f"{r[1] / r[3] * 1e5:6.2f}" for r in row))
