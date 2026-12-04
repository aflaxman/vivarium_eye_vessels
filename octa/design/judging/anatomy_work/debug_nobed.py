import numpy as np
import flowgraph as fg, netlib as nl, wiring as wr
net = nl.load("mesh", "fovea3_2001")
w = wr.read(net); d = fg.direct(net)
tree = net.tree
roles = net.meta["roles"]
bed_vessel = ~tree & ~w.connector
any_bed = fg.passed(net, d, bed_vessel)
# venous attachment edges
att = (w.tree_degree > 0) & (w.degree > w.tree_degree)
e_seg = d.seg
ven_edge = ~tree[e_seg] & att[d.head] & (w.node_tree_kind[d.head] == 2)
val = np.where(bed_vessel[e_seg], 1.0, any_bed[d.tail])
print("venous arriving edges", ven_edge.sum(), "flow", d.q[ven_edge].sum(), "no-bed flow", (d.q * (1 - val))[ven_edge].sum())
bad = np.flatnonzero(ven_edge & (val < 0.5))
print("edges with mostly no-bed blood:", len(bad), "roles:", {roles[r]: int((net.role[e_seg[bad]] == r).sum()) for r in np.unique(net.role[e_seg[bad]])})
# trace one upstream
for e in bad[:6]:
    path = []
    node = d.tail[e]
    cur = e
    for _ in range(60):
        path.append((roles[net.role[e_seg[cur]]], int(net.bed[e_seg[cur]]), round(float(d.q[cur] * 1e6), 1)))
        ins = d.by_head[d.in_start[node]: d.in_start[node] + d.in_count[node]]
        if len(ins) == 0:
            path.append(("SOURCE node", int(w.tree_degree[node]), int(w.degree[node]), round(float(net.x[node]),3), round(float(net.y[node]),3)))
            break
        cur = ins[np.argmax(d.q[ins])]
        node = d.tail[cur]
    # compress
    comp = []
    for p in path:
        if comp and comp[-1][0] == p[0] and len(p) == 3:
            continue
        comp.append(p)
    print(comp[:14])
# sources: nodes without inflow that are not on trees
indeg = np.bincount(d.head, minlength=net.n_nodes); outdeg = np.bincount(d.tail, minlength=net.n_nodes)
src = (indeg == 0) & (outdeg > 0)
print("source nodes:", src.sum(), "on drawn vessels", (src & (w.tree_degree > 0)).sum(), "off them", (src & (w.tree_degree == 0)).sum(), "degree of those off:", np.bincount(w.degree[src & (w.tree_degree == 0)])[:6])
half = 1.5
inside = (np.abs(net.x) < half) & (np.abs(net.y) < half)
off = src & (w.tree_degree == 0)
print("off-tree sources inside field:", (off & inside).sum(), "outflow from them over total arterial inflow:", np.bincount(d.tail, weights=d.q, minlength=net.n_nodes)[off & inside].sum())
snk = (outdeg == 0) & (indeg > 0)
print("sink nodes:", snk.sum(), "off drawn vessels", (snk & (w.tree_degree == 0)).sum(), "inside field", (snk & (w.tree_degree == 0) & inside).sum(), "degree", np.bincount(w.degree[snk & (w.tree_degree == 0)])[:6])
