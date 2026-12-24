"""Which vessels of 14 um and more run beside another (40 to 130 um, within 25 degrees, not joined to it within 0.3 mm of way): share of the length by role and by the role and the type of the neighbour: python who_beside.py NET.pkl ..."""
import sys, pickle
import numpy as np
from scipy.spatial import cKDTree
for f in sys.argv[1:]:
    nd, sg, meta, grid = pickle.load(open(f, "rb")); x, y = nd.x.to_numpy(), nd.y.to_numpy(); d = 2000 * sg.radius.to_numpy(); k = np.isin(sg.role, (0, 1, 2, 3)) & (d >= 14); g = sg[k]; a, b = g.a.to_numpy(), g.b.to_numpy(); mx, my = (x[a] + x[b]) / 2, (y[a] + y[b]) / 2; t = np.arctan2(y[b] - y[a], x[b] - x[a]); L = np.hypot(x[a] - x[b], y[a] - y[b]); inside = (np.abs(mx) < 1.45) & (np.abs(my) < 1.45); role = np.where(np.isin(g.role, (0, 1)), 0, 1); kind = g.kind.to_numpy(); strand = g.strand.to_numpy()
    tree = cKDTree(np.c_[mx, my]); tot = {}; hit = {}
    for i in np.flatnonzero(inside):
        n = np.array(tree.query_ball_point((mx[i], my[i]), 0.13)); dx, dy = mx[n] - mx[i], my[n] - my[i]; across = np.abs(-dx * np.sin(t[i]) + dy * np.cos(t[i])); along = np.abs(dx * np.cos(t[i]) + dy * np.sin(t[i])); q = n[(across > 0.04) & (along < 0.02) & (np.cos(2 * (t[n] - t[i])) > np.cos(np.radians(50)))]; tot[role[i]] = tot.get(role[i], 0) + L[i]
        if len(q): j = q[np.argmin(np.hypot(mx[q] - mx[i], my[q] - my[i]))]; key = (role[i], role[j], "same" if kind[i] == kind[j] else "other"); hit[key] = hit.get(key, 0) + L[i]
    T = sum(tot.values()); print(f.split("/")[-1], {("kept", "side")[k]: round(v / 9, 2) for k, v in tot.items()}, "mm a mm2; beside another", round(sum(hit.values()) / T, 3)); print("    ", {f"{('kept', 'side')[a]} by {('kept', 'side')[b]} {c}": round(v / T, 3) for (a, b, c), v in sorted(hit.items(), key=lambda q: -q[1])})
