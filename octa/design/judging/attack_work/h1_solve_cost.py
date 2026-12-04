"""H1: what "one sparse direct solve" (5.4, per field) costs when the unknowns are, as written,
"the pressure at every node that a vessel of roles 2 to 12 touches": every node of every 10 um
piece, against a solve on the junctions alone.

A honeycomb of 26 mm/mm2 from the generator of 3.1 on SIDE x SIDE mm, cut into pieces of 10 um,
taken BEDS times (three beds without links between them), places at 0.25 mm.
Usage: h1_solve_cost.py SIDE BEDS pieces|junctions
"""
import json, resource, sys, time
import numpy as np
from scipy.spatial import cKDTree
import speclib as sl
import hemo

side, beds, mode = float(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
half = side / 2
n0 = (26.0 / sl.P["foam_length"]) ** 2
t0 = time.time()
mesh = sl.plexus_mesh(7000, 500, (-half, half, -half, half), lambda xy: np.full(len(xy), n0), lambda xy: np.zeros(len(xy)), lambda xy: np.ones(len(xy)),
                      lambda xy: np.zeros(len(xy), np.int64))
V, R = mesh["vertex"], mesh["edges"]
used = np.unique(R); remap = np.full(len(V), -1); remap[used] = np.arange(len(used)); MV = V[used]; a, b = remap[R[:, 0]], remap[R[:, 1]]
t_mesh = time.time() - t0
length = np.hypot(*(MV[a] - MV[b]).T) * 1.10
nj = len(MV)
g = np.arange(-half + 0.125, half, 0.25); X, Y = np.meshgrid(g, g); I, J = np.meshgrid(np.arange(len(g)), np.arange(len(g)))
P = np.column_stack([X.ravel(), Y.ravel()]); par = ((I + J) % 2).ravel()
tree = cKDTree(MV); feed = np.unique(tree.query(P[par == 0])[1]); drain = np.setdiff1d(np.unique(tree.query(P[par == 1])[1]), feed)
if mode == "pieces":
    cnt = np.maximum(np.ceil(length / 0.010).astype(int), 1)
    inner = cnt - 1                                  # nodes inside each vessel
    first = nj + np.cumsum(inner) - inner
    ea, eb, ln = [], [], []
    seg = np.repeat(np.arange(len(a)), cnt); k = np.arange(cnt.sum()) - np.repeat(np.cumsum(cnt) - cnt, cnt)
    left = np.where(k == 0, a[seg], first[seg] + k - 1); right = np.where(k == cnt[seg] - 1, b[seg], first[seg] + k)
    ea, eb, ln = left, right, (length / cnt)[seg]
    n1 = nj + int(inner.sum())
else:
    ea, eb, ln, n1 = a, b, length, nj
EA = np.concatenate([ea + n1 * k for k in range(beds)]); EB = np.concatenate([eb + n1 * k for k in range(beds)]); LN = np.tile(ln, beds)
n = n1 * beds
source = np.zeros(n); fixed = np.zeros(n, bool)
for k in range(beds):
    source[feed + n1 * k] = 121e-6; fixed[drain + n1 * k] = True
cond = hemo.conductance(np.full(len(EA), 0.00325), LN, 0.36)
# nodes in the order of their places, as 5.4 asks
t1 = time.time()
p, solved = hemo.solve(n, EA, EB, cond, source, fixed, np.zeros(n))
t_solve = time.time() - t1
out = dict(side_mm=side, beds=beds, mode=mode, unknowns=int(n), pieces=int(len(EA)), seconds_mesh=round(t_mesh, 2), seconds_solve=round(t_solve, 2),
           peak_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024), solved=float(solved.mean()), max_pressure_mmHg=float(np.nanmax(p) / hemo.MMHG))
print(json.dumps(out))
open("h1_solve_cost.jsonl", "a").write(json.dumps(out) + "\n")
