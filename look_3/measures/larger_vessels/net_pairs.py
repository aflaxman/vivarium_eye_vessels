"""The neighbours across the capillaries of a net itself: python net_pairs.py NAME ...  (nets_32/NAME_EYE.pkl of 115, 117, 118): density of parallel (within 25 degrees) capillaries at a distance across, for what chance gives; and the length of capillaries and all, mm a mm2, by role"""
import sys, pickle
import numpy as np
from scipy.spatial import cKDTree
E = (6, 10, 14, 18, 22, 26, 30, 34, 38, 42, 46, 50, 55, 60, 70, 80, 100)
print("um from          " + "".join(f"{q:6d}" for q in E[:-1]))
for name in sys.argv[1:]:
    got, lens = [], []
    for e in (115, 117, 118):
        try: nd, sg, meta, grid = pickle.load(open(f"/dev/shm/look2/nets_32/{name}_{e}.pkl", "rb"))
        except FileNotFoundError: continue
        x, y = nd.x.to_numpy(), nd.y.to_numpy(); bed = sg["layer"].to_numpy() if "layer" in sg else (sg["bed"].to_numpy() if "bed" in sg else np.ones(len(sg))); role = sg.role.to_numpy(); a, b = sg.a.to_numpy(), sg.b.to_numpy(); mx, my = (x[a] + x[b]) / 2, (y[a] + y[b]) / 2; L = np.hypot(x[a] - x[b], y[a] - y[b]); inside = (np.abs(mx) < 1.45) & (np.abs(my) < 1.45); z = nd.z.to_numpy() if "z" in nd else None
        k = inside & (role == 7) & (bed == 1); 
        if not len(lens) and name == sys.argv[1] and e == 115: print("columns", list(sg.columns), "beds of role 7", np.unique(bed[role == 7], return_counts=True))
        lens.append([L[inside & (role == r) & ((bed == 1) | (r < 7))].sum() / 8.41 for r in (0, 1, 2, 3, 4, 7, 8, 9, 11)])
        # points every 6 um along the capillaries of the upper bed
        i = np.flatnonzero(k); n = np.maximum(1, np.rint(L[i] / 0.006).astype(int)); w = np.repeat(i, n); f = np.concatenate([(np.arange(q) + 0.5) / q for q in n]); px, py = x[a[w]] + f * (x[b[w]] - x[a[w]]), y[a[w]] + f * (y[b[w]] - y[a[w]]); t = np.arctan2(y[b[w]] - y[a[w]], x[b[w]] - x[a[w]]); P = np.c_[px, py] * 1000; tree = cKDTree(P); rng = np.random.default_rng(1); pick = rng.permutation(len(P))[:5000]; dens = len(P) / (2900.0**2)
        near = tree.query_ball_point(P[pick], E[-1]); I = np.repeat(pick, [len(q) for q in near]); J = np.concatenate([np.array(q, int) for q in near]); d = P[J] - P[I]; across = np.abs(-d[:, 0] * np.sin(t[I]) + d[:, 1] * np.cos(t[I])); along = np.abs(d[:, 0] * np.cos(t[I]) + d[:, 1] * np.sin(t[I])); par = np.cos(2 * (t[J] - t[I])) > np.cos(np.radians(50)); ok = par & (along < 0.47 * across)
        h = np.histogram(across[ok], E)[0]; lo, hi = np.array(E[:-1]), np.array(E[1:]); area = 0.47 * 2 * (hi**2 - lo**2); got.append(h / (len(pick) * dens * area * 25 / 90))
    print(f"{name:16s} " + "".join(f"{q:6.2f}" for q in np.mean(got, 0)) + "  | mm a mm2: " + " ".join(f"{q:5.2f}" for q in np.mean(lens, 0)))
