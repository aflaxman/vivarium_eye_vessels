"""Lumens (um) of the drawn vessels and of the side trees by distance from the fovea, weighted by length: python lumens_by_r.py NET.pkl ..."""
import sys, pickle
import numpy as np
tot = {}
for f in sys.argv[1:]:
    nd, sg, meta, grid = pickle.load(open(f, "rb")); x, y = nd.x.to_numpy(), nd.y.to_numpy(); a, b = sg.a.to_numpy(), sg.b.to_numpy(); L = np.hypot(x[a] - x[b], y[a] - y[b]); r = np.hypot((x[a] + x[b]) / 2, (y[a] + y[b]) / 2); inside = (np.abs(x[a]) < 1.5) & (np.abs(y[a]) < 1.5); d = 2000 * sg.radius.to_numpy()
    for name, roles in (("kept", (0, 1)), ("side", (2, 3))):
        for lo, hi in ((.4, .9), (.9, 1.5), (1.5, 2.2)):
            k = np.isin(sg.role, roles) & (r >= lo) & (r < hi) & inside & (d >= 14); o = np.argsort(d[k]); c = np.cumsum(L[k][o]) / max(L[k].sum(), 1e-9); q = [float(d[k][o][np.searchsorted(c, p)]) if k.any() else np.nan for p in (.1, .5, .9)]; area = np.pi * (hi**2 - lo**2) if hi <= 1.5 else 9 - np.pi * 2.25; tot.setdefault((name, lo), []).append([*q, L[k].sum() / area])
for k, v in tot.items(): print(k, "lumen 10, 50, 90 %:", np.round(np.nanmean([w[:3] for w in v], 0), 1), "mm a mm2 of 14 um and more:", round(float(np.mean([w[3] for w in v])), 2))
