"""ring_depth.py EYES : what lies at the rim of the dark middle in the superficial slab: for the terminal ring (role 8), the innermost capillaries (9), the radials (10) and the superficial capillaries (7, bed 1) within 60 um of the declared outline: length (mm, a mean eye), share above the lower bound of the slab, median lumen, median depth below the inner limiting membrane, the bound there; and the share of the outline that a ring piece above the bound covers."""
import pickle, sys, numpy as np
S = "SCRATCH"; sys.path[:0] = [S + "/mend/src"]
from matplotlib.path import Path
from scipy.spatial import cKDTree
from vivarium_eye_vessels.octa import surfaces
off = -16.0; T = {}; cover = []
for e in sys.argv[1].split(","):
    nd, sg, meta, grid = pickle.load(open(f"/dev/shm/d/rows_f/net_{e}.pkl", "rb")); s = surfaces.from_layer_grid(grid); ring = np.array(meta["avascular_zone"]["outline_mm"], float); t = cKDTree(ring)
    x, y, h = (nd[k].to_numpy(float) for k in ("x", "y", "depth")); a, b = sg["a"].to_numpy(), sg["b"].to_numpy(); mx, my, mh = (x[a] + x[b]) / 2, (y[a] + y[b]) / 2, (h[a] + h[b]) / 2 * 1000; L = np.hypot(x[a] - x[b], y[a] - y[b]); lum = sg["radius"].to_numpy(float) * 2000; bed, role = sg["bed"].to_numpy(), sg["role"].to_numpy(); m = np.column_stack([mx, my]); d = t.query(m)[0] * 1000; low = s.boundary("ZEISS_IPL", mx, my) + off
    for r in range(12):
        for B in range(-1, 4):
            q = (role == r) & (bed == B) & (d < 60)
            if q.any(): T.setdefault((r, B), []).append((L[q].sum(), L[q & (mh < low)].sum(), np.median(lum[q]), np.median(mh[q]), np.median(low[q])))
    q = (role == 8) & (mh < low); cover.append((cKDTree(m[q]).query(ring)[0] < .02).mean() if q.any() else 0.0)
print("role bed: mm, share above the bound, lumen um, depth um, bound um")
for k in sorted(T): v = np.array(T[k]); print(k, f"{v[:, 0].sum() / len(cover):6.2f} {v[:, 1].sum() / v[:, 0].sum():5.2f} {np.median(v[:, 2]):5.1f} {np.median(v[:, 3]):5.0f} {np.median(v[:, 4]):5.0f}  in {len(v)} eyes")
print("share of the outline with a ring piece above the bound within 20 um:", np.round(cover, 2))
