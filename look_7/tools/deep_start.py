"""deep_start.py NETS EYES : lines of the deep and of the intermediate bed by the distance (um) from the superficial outline (smooth radius by direction): length per area (mm per mm2) of all, of what lies in the deep slab, and median lumen; beside it the radius at which the layer model begins each bed."""
import pickle, sys, numpy as np
S = "SCRATCH"; sys.path[:0] = [S + "/mend/src"]
from vivarium_eye_vessels.octa import surfaces, presets
if __name__ != "__main__": sys.argv = ["x", "x", ""]
E = np.array([-50, 0, 50, 100, 150, 200, 250, 300, 350, 400, 500, 600, 800]); T = {}
def radius(p, th): t = np.arctan2(p[:, 1], p[:, 0]); o = np.argsort(t); return np.interp(th, np.r_[t[o] - 2 * np.pi, t[o], t[o] + 2 * np.pi], np.tile(np.hypot(p[:, 0], p[:, 1])[o], 3))
for e in sys.argv[2].split(","):
    nd, sg, meta, grid = pickle.load(open(sys.argv[1].replace("*", e), "rb")); s = surfaces.from_layer_grid(grid); ring = np.array(meta["avascular_zone"]["outline_mm"], float); x, y, h = (nd[k].to_numpy(float) for k in ("x", "y", "depth")); a, b = sg["a"].to_numpy(), sg["b"].to_numpy(); mx, my, mh = (x[a] + x[b]) / 2, (y[a] + y[b]) / 2, (h[a] + h[b]) / 2 * 1000; L = np.hypot(x[a] - x[b], y[a] - y[b]); lum = sg["radius"].to_numpy(float) * 2000; bed, role = sg["bed"].to_numpy(), sg["role"].to_numpy(); th = np.arctan2(my, mx); d = (np.hypot(mx, my) - radius(ring, th)) * 1000
    top = s.boundary("ZEISS_IPL", mx, my) - 16; tt = np.linspace(-np.pi, np.pi, 721)[:-1]; R = radius(ring, tt) * 1000
    for i, (lo, hi) in enumerate(zip(E, E[1:])):
        area = (((R + hi) ** 2 - np.maximum(R + lo, 0) ** 2) / 2).mean() * 2 * np.pi / 1e6
        for B in (2, 3):
            q = (bed == B) & (d > lo) & (d <= hi); T.setdefault((B, i), []).append((L[q].sum() / area, L[q & (mh > top)].sum() / area, np.average(lum[q], weights=L[q]) if q.any() else np.nan))
print("um from the superficial outline " + "".join(f"{lo:>6}-{hi:<4}" for lo, hi in zip(E, E[1:])))
for B, n in ((2, "intermediate"), (3, "deep")):
    for j, w in enumerate(("mm per mm2", "in the slab", "lumen um")): print(f"{n:13s}{w:12s}       " + "".join(f"{np.nanmedian([v[j] for v in T[B, i]]):11.2f}" for i in range(len(E) - 1)))
