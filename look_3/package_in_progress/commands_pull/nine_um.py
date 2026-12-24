"""nine_um.py BUILD ...: how many pieces of drawn vessels and side trees have a lumen of just 9 um, and which feet have a branch about as thin."""
import pickle
import sys
from collections import Counter

import numpy as np

from vivarium_eye_vessels.retina import capillaries, interchange

for name in sys.argv[1:]:
    with open(f"/dev/shm/pull_g/builds/{name}.pkl", "rb") as file:
        build = pickle.load(file)
    graph = build.graph
    of_trees = np.isin(graph.role, (*interchange.TREE_ROLES, *capillaries._ROLES_OF_SIDE_TREES)) & (graph.bed == 1)
    d = 2.0 * graph.radius[of_trees]
    near = d[np.abs(d - 0.009) < 1e-9]
    print(name, len(near), "pieces within 1e-9 mm of 9 um:", {repr(float(k)): v for k, v in Counter(near.tolist()).items()}, "at or above", int((near >= 0.009).sum()))
    roles = graph.role[of_trees]
    print("  by role, within 1e-9", {int(r): int(((np.abs(d - 0.009) < 1e-9) & (roles == r)).sum()) for r in np.unique(roles)})
    values, counts = np.unique(np.round(d * 1000, 6), return_counts=True)
    most = np.argsort(-counts)[:8]
    print("  most frequent lumens um", [(float(values[k]), int(counts[k])) for k in most])
    wide = np.flatnonzero(of_trees & (2.0 * graph.radius >= 0.009))
    count = np.bincount(np.r_[graph.a[wide], graph.b[wide]], minlength=len(graph.x))
    thin = []
    for node in np.flatnonzero(count == 3):
        meet = wide[(graph.a[wide] == node) | (graph.b[wide] == node)]
        thin.append(2000 * graph.radius[meet].min())
    thin = np.array(thin)
    print("  feet by the lumen of the branch um", np.histogram(thin, [9 - 1e-7, 9 + 1e-7, 9.5, 10, 11, 12, 14, 18, 25, 90])[0].tolist())
