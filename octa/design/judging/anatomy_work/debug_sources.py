import sys
import numpy as np
import flowgraph as fg, netlib as nl, wiring as wr
design = sys.argv[1]
net = nl.load(design, "fovea3_2001")
w = wr.read(net); d = fg.direct(net)
roles = net.meta["roles"]
role_name = (lambda r: roles[str(r)][:28]) if isinstance(roles, dict) else (lambda r: roles[r])
indeg = np.bincount(d.head, minlength=net.n_nodes); outdeg = np.bincount(d.tail, minlength=net.n_nodes)
inside = (np.abs(net.x) < 1.5) & (np.abs(net.y) < 1.5)
print("cycle nodes", len(d.in_cycle))
ends = np.concatenate([net.a, net.b]); segs = np.concatenate([np.arange(net.n_segments)] * 2)
order = np.argsort(ends, kind="stable"); segs = segs[order]; ptr = np.concatenate([[0], np.cumsum(np.bincount(ends, minlength=net.n_nodes))])
for label, sel in (("sources", (indeg == 0) & (outdeg > 0)), ("sinks", (outdeg == 0) & (indeg > 0))):
    sel = sel & (w.tree_degree == 0) & inside
    print(label, "off drawn vessels inside the field:", sel.sum(), "degree", np.bincount(w.degree[sel]).tolist())
    combos = {}
    flows = []
    for node in np.flatnonzero(sel):
        s = segs[ptr[node]:ptr[node + 1]]
        key = tuple(sorted((role_name(net.role[k]), int(net.bed[k]), "nan" if not np.isfinite(net.flow[k]) else ("0" if net.flow[k] == 0 else "q")) for k in s))
        combos[key] = combos.get(key, 0) + 1
        flows.append(np.nansum(np.abs(net.flow[s])))
    for key, c in sorted(combos.items(), key=lambda kv: -kv[1])[:12]:
        print("   ", c, key)
    print("    flow through these nodes pL/s: median", 1e6 * np.median(flows) if flows else None, "sum", 1e6 * np.sum(flows))
    print("    pressure there:", np.round(np.nanquantile(net.pressure[sel], [0.05, 0.5, 0.95]), 2) if sel.any() else None)
# nodes of degree 1 anywhere inside the field
deg1 = (w.degree == 1) & inside
print("degree-1 nodes inside the field:", deg1.sum(), "on drawn vessels:", (deg1 & (w.tree_degree > 0)).sum())
# zero or unsolved flow segments inside the field by role
mx, my = (net.x[net.a] + net.x[net.b]) / 2, (net.y[net.a] + net.y[net.b]) / 2
seg_in = (np.abs(mx) < 1.5) & (np.abs(my) < 1.5)
bad = seg_in & (~np.isfinite(net.flow) | (net.flow == 0))
print("segments in field without flow:", bad.sum(), {role_name(r): int((net.role[bad] == r).sum()) for r in np.unique(net.role[bad])}, "nan", int((~np.isfinite(net.flow) & seg_in).sum()))
