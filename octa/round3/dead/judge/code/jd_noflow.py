"""What is a vessel that lies on a way by the graph and carries nothing in the second judge's solve?
python jd_noflow.py PREFIX FLOW.npz EYE_CACHE OUT.json"""
import json, sys
from pathlib import Path
import numpy as np
import netlib as nl, r2graph as rg, wiring as wr

prefix, flow_path, out = sys.argv[1], sys.argv[2], sys.argv[3]
net = nl.load("dead", "x", prefix)
f = np.load(flow_path)
q = np.full(net.n_segments, np.nan); q[f["segment"]] = f["flow"]
p = f["pressure"]
w = wr.read(net); st = rg.strand_table(net, w)
seg = np.flatnonzero(~net.tree); row = st.row_of_segment[seg]
s_q = np.bincount(row, np.abs(np.nan_to_num(q[seg])) * net.length3[seg], len(st.ids)) / np.maximum(st.len3, 1e-12)
cx, cy = net.centre; half = net.side / 2
in_field = (np.abs(st.x - cx) <= half) & (np.abs(st.y - cy) <= half)
typical = np.median(s_q[in_field & (st.lumen_um < 10)])
still = np.flatnonzero(in_field & (s_q < 1e-9 * typical))
degree = net.degree()
kindbits = w.node_tree_kind
role = net.role
rows = []
for s in still:
    ea, eb = int(st.end_a[s]), int(st.end_b[s])
    pieces = seg[row == s]
    def node(v):
        if v < 0: return None
        others = [int(i) for i in np.flatnonzero(((net.a == v) | (net.b == v)) & ~net.tree)]
        return {"xy": [round(float(net.x[v]), 4), round(float(net.y[v]), 4)], "degree": int(degree[v]), "on_drawn": {0: "no", 1: "artery", 2: "vein", 3: "both"}[int(kindbits[v])], "pressure_mmHg": None if not np.isfinite(p[v]) else round(float(p[v]), 3),
                "vessels_not_drawn_at_it": len(others), "their_flows_over_typical": [round(float(abs(np.nan_to_num(q[i])) / typical), 6) for i in others][:6]}
    rows.append({"mm": round(float(st.len3[s]), 4), "bed": int(st.bed[s]), "roles": sorted(set(int(r) for r in role[pieces])), "kinds": sorted(set(int(k) for k in net.kind[pieces])), "lumen_um": round(float(st.lumen_um[s]), 2),
                 "end_a": node(ea), "end_b": node(eb), "same_end": ea == eb})
Path(out).parent.mkdir(parents=True, exist_ok=True)
Path(out).write_text(json.dumps({"prefix": prefix, "roles": net.meta.get("roles"), "typical_pl_s": 1e6 * float(typical), "vessels": rows}, indent=1) + "\n")
print(json.dumps(rows, indent=0)[:3000]); print(net.meta.get("roles"))
