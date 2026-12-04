"""How much of a disc field's blood enters through the ties of the bed of the nerve fibre layer, by judge B's solve (its saved
flow per piece): every tie is a run without a branch, so its flow is the flow of its pieces (the mean of abs(flow) over them).
      python jw_head_inflow.py PREFIX FLOW.npz SOLVE.json OUT.json"""
import json, sys
from pathlib import Path
import numpy as np
from scipy import sparse
from scipy.sparse import csgraph
import jm_bed as B

net = B.load(sys.argv[1])
x, y, a, b, role, bed, kind, radius = (net[k] for k in ("x", "y", "a", "b", "role", "bed", "kind", "radius"))
n = len(x)
f = np.load(sys.argv[2]); q = np.full(len(a), np.nan); q[f["segment"]] = f["flow"]
solve = json.loads(Path(sys.argv[3]).read_text())
total_ul_min = solve["demand"]["total_inflow_ul_min"] if "demand" in solve else [v for k, v in solve.items() if isinstance(v, dict) and "total_inflow_ul_min" in v][0]["total_inflow_ul_min"]
total_pl_s = total_ul_min * 1e6 / 60.0
drawn = role == 0
dnode = np.zeros(n, bool); dnode[a[drawn]] = True; dnode[b[drawn]] = True
res = {"prefix": sys.argv[1], "total inflow of the field (pL/s)": total_pl_s}
for label, r in (("arterial ties", 1), ("venous ties", 2)):
    t = np.flatnonzero(~drawn & (bed == 4) & (role == r) & np.isfinite(q))
    extra = n + np.arange(2 * len(t))
    ua = np.where(dnode[a[t]], extra[: len(t)], a[t]); ub = np.where(dnode[b[t]], extra[len(t):], b[t])
    _, comp = csgraph.connected_components(sparse.coo_matrix((np.ones(len(t)), (ua, ub)), shape=(n + 2 * len(t),) * 2), directed=False)
    cp = comp[ua]
    ids, inv = np.unique(cp, return_inverse=True)
    flow = np.bincount(inv, np.abs(q[t])) / np.bincount(inv)          # pL/s? the solve's unit is mm^3/s
    flow_pl = 1e6 * flow
    res[label] = dict(ties=int(len(ids)), flow_through_them_pl_s=float(flow_pl.sum()), share_of_the_total_inflow=float(flow_pl.sum() / total_pl_s),
                      flow_per_tie_pl_s=dict(median=float(np.median(flow_pl)), q75=float(np.quantile(flow_pl, 0.75)), p95=float(np.quantile(flow_pl, 0.95)), most=float(flow_pl.max())),
                      ties_with_more_than_50_pl_s=int((flow_pl > 50).sum()), ties_with_more_than_200_pl_s=int((flow_pl > 200).sum()))
Path(sys.argv[4]).write_text(json.dumps(res, indent=1) + "\n")
print(Path(sys.argv[1]).name, {k: ({kk: (round(vv, 3) if isinstance(vv, float) else vv) for kk, vv in v.items()} if isinstance(v, dict) else round(v, 1)) for k, v in res.items() if k != "prefix"})
