"""X10, the numbers: width of the capillary-free zone beside kept arteries of 20 to 70 um (by the length that is missing, as I2)
and the share of bed 1 lost, when a share of the border edges is taken out."""
import pickle, sys
import numpy as np
from scipy.spatial import cKDTree
import rig2
from rig2 import sl
from tissue import hash01
for seed in (4242, 3011, 3004):
    m = pickle.load(open(f"b1_{seed}_2.3_arteries.pkl", "rb"))
    v, e, border, ring, ves = m["vertex"], m["edges"], m["border"], m["ring"], m["ves"]
    art = ves["kept"] & (ves["vtype"] == 1) & (2e3 * ves["radius"] >= 20) & (2e3 * ves["radius"] < 70) & (np.abs(ves["xy"]) < 1.7).all(axis=1)
    tree = cKDTree(ves["xy"][art]); rad = ves["radius"][art]
    g = np.arange(-1.5 + 0.002, 1.5, 0.004); gx, gy = np.meshgrid(g, g); grid = np.column_stack([gx.ravel(), gy.ravel()])
    bins = np.arange(0.0, 0.1651, 0.005); mids = 0.5 * (bins[1:] + bins[:-1])
    def wall(q):
        d, i = tree.query(q, distance_upper_bound=0.25); ok = np.isfinite(d); out = np.full(len(q), np.inf); out[ok] = d[ok] - rad[i[ok]]; return out
    far = lambda q: np.hypot(q[:, 0], q[:, 1]) > 0.7
    dg = wall(grid); den = np.histogram(dg[far(grid) & np.isfinite(dg)], bins=bins)[0] * 0.004**2
    row = []
    for share in (0.0, 0.25, 0.5, 1.0):
        gone = border & ~ring & (hash01(seed, 990, np.arange(len(e))) < share)
        e1 = e[~gone]; e2 = e1[rig2.prune(v, e1)]
        a, b = v[e2[:, 0]], v[e2[:, 1]]; L = np.hypot(*(b - a).T); cnt = np.maximum(np.ceil(L / 0.003).astype(int), 1)
        seg = np.repeat(np.arange(len(a)), cnt); first = np.cumsum(cnt) - cnt; t = (np.arange(cnt.sum()) - first[seg] + 0.5) / cnt[seg]
        p = a[seg] + (b[seg] - a[seg]) * t[:, None]; w = (L / cnt)[seg]
        dc = wall(p); num = np.histogram(dc[far(p) & np.isfinite(dc)], bins=bins, weights=w[far(p) & np.isfinite(dc)])[0]
        dens = num / np.maximum(den, 1e-12); plateau = float(np.average(dens[(mids > 0.1) & (mids < 0.16)], weights=den[(mids > 0.1) & (mids < 0.16)]))
        width = float(1e3 * ((1 - dens[mids < 0.09] / plateau) * 0.005).sum())
        inner = (np.abs(0.5 * (a + b)) < 1.5).all(axis=1)
        row.append((share, width, float(L[inner].sum() / 9.0)))
    print(seed, " | ".join(f"share {s}: zone {w:.0f} um a side, bed 1 {d:.1f} mm/mm2" for s, w, d in row))
