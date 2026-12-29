"""rim_beds.py PATTERN EYES CUT : true length per area (mm per mm2) in the superficial slab (lumen above ZEISS_IPL + CUT um), by the distance from the declared outline of the avascular zone: capillaries of the beds 1, 2, 3, ties between beds, and side trees and drawn vessels under and over 16 um of lumen."""
import pickle, sys, numpy as np
S = "SCRATCH"; sys.path[:0] = [S + "/mend/src"]
from matplotlib.path import Path
from scipy.spatial import cKDTree
from vivarium_eye_vessels.octa import surfaces
EDGE = [-.10, 0, .06, .15, .30, .45, .70, 1.0]; cut = float(sys.argv[3]); every = []
g = np.stack(np.meshgrid(np.arange(-1.48, 1.48, .01), np.arange(-1.48, 1.48, .01)), -1).reshape(-1, 2)
for e in sys.argv[2].split(","):
    nd, sg, meta, grid = pickle.load(open(sys.argv[1].replace("*", e), "rb")); s = surfaces.from_layer_grid(grid); ring = np.array(meta["avascular_zone"]["outline_mm"], float); t = cKDTree(ring); P = Path(ring); c = np.array(meta["field"]["centre"], float)
    far = lambda m: t.query(m)[0] * np.where(P.contains_points(m), -1, 1)
    G = g + c; area = np.histogram(far(G), EDGE)[0] * 1e-4
    x, y, h = (nd[k].to_numpy(float) for k in ("x", "y", "depth")); a, b = sg["a"].to_numpy(), sg["b"].to_numpy(); m = np.column_stack([(x[a] + x[b]) / 2, (y[a] + y[b]) / 2]); mh = (h[a] + h[b]) / 2 * 1000; L = np.hypot(x[a] - x[b], y[a] - y[b]); r = sg["radius"].to_numpy(float) * 1000; bed = sg["bed"].to_numpy(); role = sg["role"].to_numpy(); d = far(m)
    top = s.boundary("ZEISS_IPL", m[:, 0], m[:, 1]) + cut; ok = (np.abs(m - c) < 1.48).all(1) & (mh - r < top); tree = np.isin(role, (0, 1, 2, 3))
    rows = [np.histogram(d[ok & k], EDGE, weights=L[ok & k])[0] / area for k in (~tree & (bed == 1), ~tree & (bed == 2), ~tree & (bed == 3), ~tree & ~np.isin(bed, (1, 2, 3)), tree & (r < 8), tree & (r >= 8))]; every.append(rows)
v = np.median(np.array(every), 0); print("um from the outline  " + "".join(f"{1000 * p:5.0f}-{1000 * q:<5.0f}" for p, q in zip(EDGE[:-1], EDGE[1:])))
for n, q in zip(("bed 1", "bed 2", "bed 3", "other", "tree < 16 um", "tree >= 16 um"), v): print(f"{n:20s} " + "".join(f"{z:8.1f}   " for z in q))
print(f"{'all':20s} " + "".join(f"{z:8.1f}   " for z in np.median(np.array(every).sum(1), 0)))
