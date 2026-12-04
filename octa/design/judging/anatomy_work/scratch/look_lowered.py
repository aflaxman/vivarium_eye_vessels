"""Scratch: what the node column 'lowered' of the design growth holds in the temporal-superior field."""
import numpy as np
import netlib as nl
from scipy.spatial import cKDTree

net = nl.load("growth", "temporal_2001")
print(net.extra.keys())
low = net.extra["node_lowered"]
print("lowered um: quantiles", np.round(1000 * np.quantile(low, [0, 0.5, 0.75, 0.9, 0.95, 0.99, 1.0]), 1), "share > 1 um", (low > 0.001).mean())
p = nl.pieces(net)
tree = net.tree[p.seg]
d = net.diameter_um[p.seg]
for lo, hi in ((0, 20), (20, 40), (40, 80), (80, 400)):
    pick = tree & (d >= lo) & (d < hi)
    print(f"drawn {lo}-{hi} um: length in the saved network {p.len2[pick].sum():.2f} mm, depth of centre {1000*np.average(p.depth[pick], weights=p.len2[pick]) if pick.any() else float('nan'):.1f} um")
big = tree & (d >= 40)
kd = cKDTree(np.column_stack([p.x[big], p.y[big]]))
xy = np.column_stack([net.x, net.y])
dist, idx = kd.query(xy)
rad = net.radius[p.seg][big][idx]
for lo, hi in ((0, 0.02), (0.02, 0.05), (0.05, 0.1), (0.1, 0.2), (0.2, 0.4), (0.4, 1.0), (1.0, 5.0)):
    sel = (dist >= lo) & (dist < hi)
    if sel.any():
        print(f"nodes {lo}-{hi} mm from a drawn vessel of 40 um or more: n {sel.sum()}, lowered mean {1000*low[sel].mean():.1f} um, p50 {1000*np.median(low[sel]):.1f}, p95 {1000*np.quantile(low[sel],0.95):.1f}")
# along the diagonal
for e in (4.5, 5.0, 5.5, 6.0, 6.5, 7.0, 7.5):
    c = (-e / np.sqrt(2), e / np.sqrt(2))
    sel = (np.abs(net.x - c[0]) < 0.2) & (np.abs(net.y - c[1]) < 0.2)
    pb = (np.abs(p.x - c[0]) < 0.2) & (np.abs(p.y - c[1]) < 0.2) & tree
    print(e, "patch: nodes", sel.sum(), "lowered mean", round(1000 * low[sel].mean(), 1), "max", round(1000 * low[sel].max(), 1), "| drawn vessels in patch: widest", round(d[pb].max() if pb.any() else 0, 1), "um, length >=40um", round(p.len2[pb & (d >= 40)].sum(), 2))
