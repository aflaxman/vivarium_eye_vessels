"""net_density.py NAME=PATTERN ... : of finished networks, the deep bed's capillaries in the field proper outside 0.9 mm: mm a mm2, junctions and free ends a mm2, mean length between junctions weighted by length, spread of the lumen; the same for the intermediate bed."""
import glob, pickle, sys
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
for a in sys.argv[1:]:
    n, p = a.split("=", 1); R = []
    for f in sorted(glob.glob(p))[:3]:
        nd, sg, meta, grid = pickle.load(open(f, "rb")); x, y = nd["x"].to_numpy(float), nd["y"].to_numpy(float); A, B, bed, role, r = (sg[c].to_numpy() for c in ("a", "b", "bed", "role", "radius")); cx, cy = meta["field"]["centre"]; h = meta["field"].get("side", 3.0) / 2; row = []
        for b in (3, 2):
            m = (bed == b) & np.isin(role, (3, 7, 9)); mx, my = (x[A] + x[B]) / 2, (y[A] + y[B]) / 2; inn = m & (np.abs(mx - cx) < h) & (np.abs(my - cy) < h) & (np.hypot(mx, my) > 0.9); L = np.hypot(x[A] - x[B], y[A] - y[B]); g = np.linspace(-h, h, 301); gx, gy = np.meshgrid(g + cx, g + cy); area = (2 * h) ** 2 * (np.hypot(gx, gy) > 0.9).mean()
            deg = np.bincount(np.r_[A[m], B[m]], minlength=len(x)); at = (np.abs(x - cx) < h) & (np.abs(y - cy) < h) & (np.hypot(x, y) > 0.9); J, E = ((deg >= 3) & at).sum() / area, ((deg == 1) & at).sum() / area
            ids = np.flatnonzero(inn); two = np.full((len(x), 2), -1)  # pieces joined at nodes of degree two
            a2, b2 = A[ids], B[ids]; k = np.r_[ids, ids]; e = np.r_[a2, b2]; o = np.argsort(e, kind="stable"); e, k = e[o], k[o]; s = np.flatnonzero((e[1:] == e[:-1]) & (deg[e[1:]] == 2)); c, of = connected_components(coo_matrix((np.ones(len(s)), (k[s], k[s + 1])), shape=(len(A), len(A))), directed=False); W = np.bincount(of[ids], weights=1000 * L[ids]); W = W[W > 0]
            row += [L[inn].sum() / area, J, E, (W**2).sum() / W.sum(), 2000 * np.average(r[inn], weights=L[inn]), np.sqrt(np.cov(r[inn], aweights=L[inn])) / np.average(r[inn], weights=L[inn])]
        R.append(row)
    v = np.mean(R, 0); print(f"{n:10s} deep: {v[0]:5.1f} mm/mm2, {v[1]:5.0f} joints, {v[2]:4.0f} ends a mm2, {v[3]:5.0f} um between joints, lumen {v[4]:.1f} um (spread {v[5]:.2f}) | middle: {v[6]:5.1f}, {v[7]:4.0f}, {v[8]:4.0f}, {v[9]:4.0f}, {v[10]:.1f} ({v[11]:.2f})")
