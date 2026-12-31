"""by_bed.py PATTERN EYES : true length per area (mm per mm2) of the small vessels (lumen under 16 um) of each bed whose lumen reaches below the upper bound of the slab `deep`, farther than 0.45 mm outside the declared outline, and the share of the length of the deep bed that a piece of the intermediate bed crosses or runs beside within 10 um."""
import pickle, sys, numpy as np
S = "SCRATCH"; sys.path[:0] = [S + "/mend/src"]
from matplotlib.path import Path
from scipy.spatial import cKDTree
from vivarium_eye_vessels.octa import surfaces
g = np.stack(np.meshgrid(np.arange(-1.45, 1.45, .02), np.arange(-1.45, 1.45, .02)), -1).reshape(-1, 2)
for e in sys.argv[2].split(","):
    nd, sg, meta, grid = pickle.load(open(sys.argv[1].replace("*", e), "rb")); s = surfaces.from_layer_grid(grid); ring = np.array(meta["avascular_zone"]["outline_mm"], float); t = cKDTree(ring); P = Path(ring); c = np.array(meta["field"]["centre"], float); G = g + c; area = ((t.query(G)[0] > .45) & ~P.contains_points(G)).sum() * 4e-4
    x, y, h = (nd[k].to_numpy(float) for k in ("x", "y", "depth")); a, b = sg["a"].to_numpy(), sg["b"].to_numpy(); mx, my, mh = (x[a] + x[b]) / 2, (y[a] + y[b]) / 2, (h[a] + h[b]) / 2 * 1000; L = np.hypot(x[a] - x[b], y[a] - y[b]); r = sg["radius"].to_numpy(float) * 1000; bed = sg["bed"].to_numpy(); m = np.column_stack([mx, my]); out = (t.query(m)[0] > .45) & ~P.contains_points(m) & (np.abs(m - c) < 1.45).all(1); top = s.boundary("ZEISS_IPL", mx, my) - 16; ok = out & (r < 8) & (mh + r > top)
    o = [L[ok & (bed == B)].sum() / area for B in (1, 2, 3)]; q = ok & (bed == 3); near = cKDTree(m[ok & (bed == 2)]).query(m[q])[0] < .010; th = np.arctan2(y[b] - y[a], x[b] - x[a]); print(e, "bed 1, 2, 3 in the slab deep:", " ".join(f"{v:5.1f}" for v in o), " whole bed 2:", f"{L[out & (r < 8) & (bed == 2)].sum() / area:5.1f}", f" share of the deep length with a piece of the bed 2 within 10 um {L[q][near].sum() / L[q].sum():.2f}")
