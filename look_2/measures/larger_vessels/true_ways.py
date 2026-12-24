"""Which way the vessels of nets run (true geometry), by lumen and role: python true_ways.py NET.pkl ..."""
import sys, os, pickle
import numpy as np
sys.path.insert(0, os.environ.get("LOOK2_SRC", "/dev/shm/look2/src_f"))
rows = {}
for f in sys.argv[1:]:
    n, s, about, grid = pickle.load(open(f, "rb")); x, y = n["x"].to_numpy(), n["y"].to_numpy(); a, b = s["a"].to_numpy(), s["b"].to_numpy(); role, lum = s["role"].to_numpy(), 2000 * s["radius"].to_numpy()
    mx, my = (x[a] + x[b]) / 2, (y[a] + y[b]) / 2; dx, dy = x[b] - x[a], y[b] - y[a]; l = np.hypot(dx, dy); t, at, r = np.arctan2(dy, dx), np.arctan2(my, mx), np.hypot(mx, my); inside = (np.abs(mx) < 1.5) & (np.abs(my) < 1.5); side = np.abs(np.cos(at)) > np.sqrt(0.5)
    for name, roles in (("drawn", (0, 1)), ("side trees", (2, 3))):
        for lo, hi in ((9, 13), (13, 18), (18, 25), (25, 40), (40, 90)):
            for ring in ((0.4, 0.9), (0.9, 1.5)):
                k = np.isin(role, roles) & inside & (lum >= lo) & (lum < hi) & (r > ring[0]) & (r < ring[1])
                v = [l[k].sum()]
                for w in (side, ~side): q = k & w; v += [l[q].sum(), (l[q] * np.cos(2 * t[q])).sum(), (l[q] * np.cos(2 * (t[q] - at[q]))).sum()]
                rows.setdefault((name, lo, hi, ring), []).append(v)
print("role, lumen um, ring mm: mm an eye | beside: mm, cos2 way, cos2 to radius | above and below: the same")
for k, v in rows.items():
    v = np.sum(v, 0); c = len(sys.argv) - 1
    if v[0] / c > 0.2: print(f"{k[0]:10s} {k[1]:3d}-{k[2]:3d} {k[3][0]}-{k[3][1]}: {v[0]/c:6.1f} | {v[1]/c:5.1f} {v[2]/max(v[1],1e-9):6.2f} {v[3]/max(v[1],1e-9):6.2f} | {v[4]/c:5.1f} {v[5]/max(v[4],1e-9):6.2f} {v[6]/max(v[4],1e-9):6.2f}")
