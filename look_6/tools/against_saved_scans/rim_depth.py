"""rim_depth.py EYES [OFFSET] : for the superficial slab: length of small vessels (lumen under 16 um) per area by distance from the edge of the declared avascular zone, by bed, the share of it above the lower bound of the slab, median lumen, median depth, the depth of the bound."""
import pickle, sys, numpy as np
S = "SCRATCH"; sys.path[:0] = [S + "/mend/src"]
from matplotlib.path import Path
from scipy.spatial import cKDTree
from vivarium_eye_vessels.octa import surfaces
off = float(sys.argv[2]) if len(sys.argv) > 2 else -16.0; bins = [-50, 0, 50, 100, 150, 200, 300, 450, 700]; A = {}; area = np.zeros(len(bins) - 1)
for e in sys.argv[1].split(","):
    nd, sg, meta, grid = pickle.load(open(f"/dev/shm/d/rows_f/net_{e}.pkl", "rb")); s = surfaces.from_layer_grid(grid); z = meta["avascular_zone"]; ring = np.array(next(v for k, v in z.items() if hasattr(v, "__len__") and len(v) > 50))
    t = cKDTree(ring); P = Path(ring); g = np.stack(np.meshgrid(np.arange(-1.6, 1.6, .02), np.arange(-1.6, 1.6, .02)), -1).reshape(-1, 2); d = t.query(g)[0] * 1000 * np.where(P.contains_points(g), -1, 1); area += np.histogram(d, bins)[0] * 4e-4
    x, y, h = (nd[k].to_numpy(float) for k in ("x", "y", "depth")); a, b = sg["a"].to_numpy(), sg["b"].to_numpy(); mx, my, mh = (x[a] + x[b]) / 2, (y[a] + y[b]) / 2, (h[a] + h[b]) / 2 * 1000; L = np.hypot(x[a] - x[b], y[a] - y[b]); lum = sg["radius"].to_numpy(float) * 2000; bed = sg["bed"].to_numpy(); ok = lum < 16; m = np.column_stack([mx, my]); dd = t.query(m)[0] * 1000 * np.where(P.contains_points(m), -1, 1); low = s.boundary("ZEISS_IPL", mx, my) + off
    for B in (0, 1, 2, 3):
        for i in range(len(bins) - 1):
            q = ok & (bed == B) & (dd >= bins[i]) & (dd < bins[i + 1]); A.setdefault((B, i), []).append((L[q].sum(), L[q & (mh < low)].sum(), np.median(lum[q]) if q.any() else np.nan, np.median(mh[q]) if q.any() else np.nan, np.median(low[q]) if q.any() else np.nan))
print("mm per mm2, share above the bound, lumen, depth, bound (um), by distance from the edge of the zone (um)", bins)
for B in (0, 1, 2, 3): print("bed", B, " ".join(f"| {sum(v[0] for v in A[B, i]) / area[i]:5.1f} {sum(v[1] for v in A[B, i]) / max(sum(v[0] for v in A[B, i]), 1e-9):4.2f} {np.nanmedian([v[2] for v in A[B, i]]):4.1f} {np.nanmedian([v[3] for v in A[B, i]]):3.0f} {np.nanmedian([v[4] for v in A[B, i]]):3.0f}" for i in range(len(bins) - 1)))
print("superficial slab in all:", " ".join(f"{sum(sum(v[1] for v in A[B, i]) for B in (0, 1, 2, 3)) / area[i]:5.1f}" for i in range(len(bins) - 1)))
