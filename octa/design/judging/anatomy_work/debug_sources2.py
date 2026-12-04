import numpy as np
from scipy.spatial import cKDTree
import flowgraph as fg, netlib as nl, wiring as wr
net = nl.load("mesh", "fovea3_2001")
w = wr.read(net); d = fg.direct(net, ~net.tree)
print("cycle nodes without drawn vessels:", len(d.in_cycle))
roles = net.meta["roles"]
indeg = np.bincount(d.head, minlength=net.n_nodes); outdeg = np.bincount(d.tail, minlength=net.n_nodes)
qout = np.bincount(d.tail, weights=d.q, minlength=net.n_nodes); qin = np.bincount(d.head, weights=d.q, minlength=net.n_nodes)
inside = (np.abs(net.x) < 1.5) & (np.abs(net.y) < 1.5)
src = (qout - qin > 1e-9) & (w.tree_degree == 0) & inside
print("nodes off the drawn vessels inside the field with net outflow > 1e-3 pL/s:", src.sum(), "net outflow mm3/s", (qout - qin)[src].sum())
snk = (qin - qout > 1e-9) & (w.tree_degree == 0) & inside
print("with net inflow:", snk.sum(), (qin - qout)[snk].sum())
att = (w.tree_degree > 0) & (w.degree > w.tree_degree) & inside
art = att & (w.node_tree_kind == 1); ven = att & (w.node_tree_kind == 2)
print("net outflow of non-drawn vessels at arterial nodes:", (qout - qin)[art].sum(), "at venous nodes net inflow:", (qin - qout)[ven].sum())
pts = np.column_stack([net.x, net.y, net.depth])
tree = cKDTree(pts)
near_other = 0
for node in np.flatnonzero(src)[:400]:
    dist, idx = tree.query(pts[node], k=4)
    close = [(int(i), round(float(dd) * 1000, 3)) for dd, i in zip(dist[1:], idx[1:]) if dd < 0.003]
    near_other += bool(close)
print("of the sources, with another node within 3 um:", near_other)
# where are the sources: which bed, are they near a dive/feeder end?
bed_of = np.full(net.n_nodes, -1)
bed_of[net.a] = net.bed; bed_of[net.b] = net.bed
print("sources by bed of an incident segment:", np.bincount(bed_of[src] + 1).tolist(), "(index 0 = none, 1 = NFL, 2 = S, 3 = I, 4 = D, 5 = connecting)")
big = np.flatnonzero(src & ((qout - qin) > 2e-5))
print("sources above 20 pL/s:", len(big), "sum", (qout - qin)[big].sum())
# distance of each big source to the nearest arterial tree node (projected)
tn = np.flatnonzero((w.node_tree_kind & 1) > 0)
t2 = cKDTree(np.column_stack([net.x[tn], net.y[tn]]))
dd, _ = t2.query(np.column_stack([net.x[big], net.y[big]]))
print("their distance to the nearest drawn artery (projected) um: median", 1000 * np.median(dd), "p10", 1000 * np.quantile(dd, 0.1), "p90", 1000 * np.quantile(dd, 0.9))
print("their depth um:", np.round(1000 * np.quantile(net.depth[big], [0.1, 0.5, 0.9]), 1))
print("meta flow:", {k: v for k, v in net.meta["flow"].items()})
