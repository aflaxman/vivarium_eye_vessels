"""in_holes.py NETS PICTURES EYES : what the network holds in the empty places of a drawn superficial scan near the rim (hole_over60_near), beside what it holds in the rest of that zone and farther out: length per area (mm per mm2) of small vessels (lumen under 16 um) of the superficial bed above the bound of the slab, their median lumen, the distance to the next larger vessel, and the length weighted by the lumen squared."""
import os, pickle, sys, warnings; warnings.filterwarnings("ignore"); S = "SCRATCH"; sys.path[:0] = [S + "/tools_real", S + "/mend/src"]
import numpy as np, scipy.ndimage as nd
from PIL import Image
from scipy.spatial import cKDTree
from shape import *
from vivarium_eye_vessels.octa import surfaces
A = {}
for e in sys.argv[3].split(","):
    a = np.asarray(Image.open(sys.argv[2].replace("*", e)).convert("L"), float); a = nd.zoom(a, UP, order=3, mode="nearest"); h, w = a.shape; k, t = ridges(nd.gaussian_filter(a, 0.6)); dark = middle_of(k); away = nd.distance_transform_edt(~dark) * UM; edge = np.zeros_like(dark); edge[24:-24, 24:-24] = True; out = ~dark & (away > 450) & edge; sk, q = lines_of(k, t, out); gap = nd.distance_transform_edt(~sk) * UM; near = ~dark & (away > 20) & (away < 300) & edge; zones = {"holes": near & (gap > 60), "core of the holes": near & (gap > 75), "rest near": near & (gap <= 60), "far": out}
    n, sg, meta, grid = pickle.load(open(sys.argv[1].replace("*", e), "rb")); s = surfaces.from_layer_grid(grid); c = np.array(meta["field"]["centre"], float); x, y, d = (n[v].to_numpy(float) for v in ("x", "y", "depth")); i, j = sg["a"].to_numpy(), sg["b"].to_numpy(); mx, my, mh = (x[i] + x[j]) / 2, (y[i] + y[j]) / 2, (d[i] + d[j]) / 2 * 1000; L = np.hypot(x[i] - x[j], y[i] - y[j]); lum = sg["radius"].to_numpy(float) * 2000; role, bed = sg["role"].to_numpy(), sg["bed"].to_numpy(); up = mh < s.boundary("ZEISS_IPL", mx, my) - 16; small = up & (lum < 16)
    col = ((mx - c[0] + 1.5) * 1000 / UM).astype(int); row = ((1.5 - (my - c[1])) * 1000 / UM).astype(int); ins = (col >= 0) & (col < w) & (row >= 0) & (row < h); big = cKDTree(np.column_stack([mx, my])[up & (lum >= 16)])
    for name, z in zones.items():
        m = np.zeros(len(L), bool); m[ins] = z[row[ins], col[ins]]; m &= small; ar = z.sum() * UM**2 / 1e6; dd = big.query(np.column_stack([mx, my])[m])[0] if m.any() else np.zeros(0)
        A.setdefault(name, []).append((ar, L[m].sum(), (L[m] * lum[m] ** 2).sum(), np.median(lum[m]) if m.any() else np.nan, np.percentile(lum[m], 90) if m.any() else np.nan, np.median(dd) * 1000 if m.any() else np.nan))
for name, v in A.items(): v = np.array(v); print(f"{name:18s} area {v[:, 0].sum():.3f} mm2  length {v[:, 1].sum() / v[:, 0].sum():5.1f} mm per mm2  lumen {np.nanmedian(v[:, 3]):.1f} (90th {np.nanmedian(v[:, 4]):.1f}) um  length x lumen^2 {v[:, 2].sum() / v[:, 0].sum():6.0f}  to a larger vessel {np.nanmedian(v[:, 5]):.0f} um")
