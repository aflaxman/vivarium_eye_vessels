"""How much of the bed of the nerve fibre layer lies, en face, on top of another capillary of the bed in another sheet (the two
centres nearer than 3 or 6 um in the plane, more than 8 um apart in depth), in the window of 1 x 1 mm at (2, 0); and how much
lies that near to a piece of its own depth that is no neighbour along the graph (within 40 um of path).
      python jw_stack.py PREFIX OUT.json"""
import json, sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from scipy import sparse
from scipy.sparse import csgraph
import interchange as ix

nodes, seg, meta = ix.load(sys.argv[1])
x, y, z = (nodes[c].to_numpy() for c in ("x", "y", "depth"))
a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
pick = np.flatnonzero((seg["bed"].to_numpy() == 0) & (seg["role"].to_numpy() != 0))
mx, my, mz = 0.5 * (x[a[pick]] + x[b[pick]]), 0.5 * (y[a[pick]] + y[b[pick]]), 0.5 * (z[a[pick]] + z[b[pick]])
keep = (np.abs(mx - 2.0) <= 0.56) & (np.abs(my) <= 0.56)
pick, mx, my, mz = pick[keep], mx[keep], my[keep], mz[keep]
inwin = (np.abs(mx - 2.0) <= 0.5) & (np.abs(my) <= 0.5)
length = np.hypot(x[a[pick]] - x[b[pick]], y[a[pick]] - y[b[pick]])
# graph distance between pieces of the bed: nodes -> local numbers
un, inv = np.unique(np.r_[a[pick], b[pick]], return_inverse=True)
la, lb = inv[: len(pick)], inv[len(pick):]
g = sparse.coo_matrix((length + 1e-9, (la, lb)), shape=(len(un), len(un))).tocsr(); g = g + g.T
tree = cKDTree(np.column_stack([mx, my]))
pairs = tree.query_pairs(0.006, output_type="ndarray")
i, j = pairs[:, 0], pairs[:, 1]
d = np.hypot(mx[i] - mx[j], my[i] - my[j]); dz = np.abs(mz[i] - mz[j])
other = dz > 0.008
# same depth: is j near i along the graph? (Dijkstra from the nodes of the pieces involved, limit 40 um)
same = np.flatnonzero(~other)
near_graph = np.zeros(len(same), bool)
src = np.unique(la[i[same]])
if len(src):
    for s0 in range(0, len(src), 500):
        ss = src[s0:s0 + 500]
        dist = csgraph.dijkstra(g, directed=False, indices=ss, limit=0.04)
        pos = {int(s): k for k, s in enumerate(ss)}
        for k, q in enumerate(same):
            r = pos.get(int(la[i[q]]))
            if r is not None:
                near_graph[k] = np.isfinite(dist[r, la[j[q]]]) or np.isfinite(dist[r, lb[j[q]]])
def share(mask_pairs, lim):
    hit = np.zeros(len(pick), bool)
    sel = mask_pairs & (d <= lim)
    hit[i[sel]] = True; hit[j[sel]] = True
    return float(length[hit & inwin].sum() / max(length[inwin].sum(), 1e-12))
far_same = np.zeros(len(i), bool); far_same[same[~near_graph]] = True
res = {"prefix": sys.argv[1], "length of the bed in the window (mm)": float(length[inwin].sum()),
       "share of the bed's length with a piece of ANOTHER sheet (more than 8 um apart in depth) nearer than 3 um en face": share(other, 0.003),
       "the same, nearer than 6 um": share(other, 0.006),
       "share with a piece at its own depth nearer than 6 um that is no neighbour within 40 um along the graph": share(far_same, 0.006),
       "the same, nearer than 3 um": share(far_same, 0.003)}
Path(sys.argv[2]).parent.mkdir(parents=True, exist_ok=True); Path(sys.argv[2]).write_text(json.dumps(res, indent=1) + "\n")
print(Path(sys.argv[1]).name, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in res.items() if k != "prefix"})
