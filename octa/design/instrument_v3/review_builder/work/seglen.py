"""How long is one segment of the node table (what a tree_segment of the exchange format names)?"""
import time, numpy as np
from vivarium_eye_vessels.retina import network
t = time.time()
nodes = network.generate(11)
print("generated in", round(time.time() - t, 1), "s;", len(nodes), "nodes")
par = nodes["parent"].to_numpy()
has = par >= 0
xy = nodes[["x", "y"]].to_numpy()
length = np.full(len(nodes), np.nan)
length[has] = np.hypot(*(xy[has] - xy[par[has]]).T) * 1000.0
# in a 3 mm field at the fovea
inside = has & (np.abs(xy[:, 0]) <= 1.5) & (np.abs(xy[:, 1]) <= 1.5)
for name, sel in (("whole eye", has), ("3 mm field at the fovea", inside)):
    L = length[sel]
    print(f"{name}: {sel.sum()} segments; length um: median {np.median(L):.1f}, quartiles {np.percentile(L, 25):.1f} to {np.percentile(L, 75):.1f}, 95th {np.percentile(L, 95):.1f}, max {L.max():.1f}; total {L.sum() / 1000:.1f} mm")
# how many segments does a vessel between two forks have? children counts
children = np.bincount(par[has], minlength=len(nodes))
# a run: chain of nodes with exactly one child
fork_or_tip = (children != 1)
runs = []
for start in np.flatnonzero(has & inside):
    pass
# count segments per unbranched run by walking up from each node whose child count != 1
import collections
count = collections.Counter()
ends = np.flatnonzero(fork_or_tip & has & inside)
lens = []
for e in ends[:20000]:
    n, total, k = e, 0.0, 0
    while True:
        total += length[n]; k += 1
        p = par[n]
        if p < 0 or children[p] != 1:
            break
        n = p
    lens.append((k, total))
lens = np.array(lens)
print(f"vessels between forks in the 3 mm field (ending there): {len(lens)}; segments per vessel median {np.median(lens[:,0]):.0f} (quartiles {np.percentile(lens[:,0],25):.0f} to {np.percentile(lens[:,0],75):.0f}); length um median {np.median(lens[:,1]):.0f}, 75th {np.percentile(lens[:,1],75):.0f}, 95th {np.percentile(lens[:,1],95):.0f}")
