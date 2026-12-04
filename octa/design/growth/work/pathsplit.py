import sys
import numpy as np
import interchange as ix
for prefix in sys.argv[1:]:
    nodes, seg, meta = ix.load(prefix)
    x, y, d = (nodes[k].to_numpy() for k in ("x", "y", "depth"))
    a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
    L = np.sqrt((x[a]-x[b])**2 + (y[a]-y[b])**2 + (d[a]-d[b])**2)
    r = np.hypot(0.5*(x[a]+x[b]), 0.5*(y[a]+y[b]))
    ann = (r > 0.5) & (r < 1.4)
    area = np.pi*(1.4**2-0.5**2)
    q = np.abs(seg["flow"].to_numpy())*1e6; D = 2000*seg["radius"].to_numpy(); role = seg["role"].to_numpy()
    t = nodes["tree_node"].to_numpy()
    feed = np.isin(role, (1, 6)) & (t[a] >= 0) & ann
    Q = q[feed].sum()/area
    own = np.isin(role, (2, 3, 4, 5, 7))
    parts = {"capillaries below 8 um": ann & own & (D < 8), "bed vessels of 8 um and more": ann & own & (D >= 8),
             "feeders, dives, a1": ann & np.isin(role, (1, 6, 8)), "venules of the beds": ann & np.isin(role, (9, 10))}
    print(prefix.split("/")[-1], "Q %.0f pL/s per mm2" % Q)
    tot = 0
    for name, m in parts.items():
        ql = (q[m]*L[m]).sum()/area
        tot += ql
        print("   %-30s length %.1f mm/mm2, mean flow %.1f pL/s, path share %.3f mm" % (name, L[m].sum()/area, ql/max(L[m].sum()/area, 1e-9), ql/Q))
    print("   flow-weighted path from tree to tree: %.3f mm" % (tot/Q))
