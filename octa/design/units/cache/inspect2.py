import numpy as np, pandas as pd
from grow import grown
state, nodes = grown(2001)
n = len(nodes)
par = nodes["parent"].to_numpy()
ids = nodes.index.to_numpy()
assert (ids == np.arange(n)).all()
flow = nodes["flow"].to_numpy()
child_sum = np.zeros(n); np.add.at(child_sum, par[par >= 0], flow[par >= 0])
nchild = np.zeros(n, int); np.add.at(nchild, par[par >= 0], 1)
leak = flow - child_sum
print("leak stats", np.percentile(leak, [0, 1, 50, 99, 100]), (leak < -1e-9).sum(), "sum", leak.sum(), "roots", flow[par < 0])
term = nchild == 0
x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
inside = (np.abs(x) <= 1.5) & (np.abs(y) <= 1.5)
print("terminals in 3mm:", (term & inside & (nodes.vtype == 1)).sum(), (term & inside & (nodes.vtype == 2)).sum())
print("leak in field: at terminals", leak[term & inside].sum(), "non-terminal", leak[~term & inside].sum())
site = nodes["site"].to_numpy()
print("nodes with site", (site >= 0).sum(), "leak at site-less nodes", np.abs(leak[site < 0]).max())
# leak by diameter class of non-terminal nodes within field
d = 2000 * nodes["radius"].to_numpy()
for lo, hi in ((0, 12), (12, 15), (15, 20), (20, 30), (30, 60), (60, 400)):
    m = inside & (d >= lo) & (d < hi) & (leak > 1e-9)
    print(lo, hi, "nodes", m.sum(), "leak", leak[m].sum().round(3), "terminal share", (leak[m & term].sum() / max(leak[m].sum(), 1e-9)).round(2))
w = state["mesh"]["weight"]; pts = state["pts"]
ins = (np.abs(pts[:, 0]) <= 1.5) & (np.abs(pts[:, 1]) <= 1.5)
print("site weight in field", w[ins].sum(), "sites", ins.sum(), "per mm2", w[ins].sum() / 9)
# twig = terminal branch: walk up from terminal until a node with >1 children
twig_len = []
for t in np.flatnonzero(term & inside):
    L = 0.0; k = t
    while par[k] >= 0 and nchild[par[k]] == 1:
        L += np.hypot(x[k] - x[par[k]], y[k] - y[par[k]]); k = par[k]
    if par[k] >= 0:
        L += np.hypot(x[k] - x[par[k]], y[k] - y[par[k]])
    twig_len.append(L)
print("twig length um pct", np.percentile(1000 * np.array(twig_len), [5, 25, 50, 75, 95]))
print("terminal diameter", np.percentile(d[term & inside], [5, 50, 95]))
print(nodes.attrs["stats"]); print(nodes.attrs["metadata"].keys())
print("pressure A", np.percentile(state["trees"][1].pressure, [0, 50, 100]), "V", np.percentile(state["trees"][2].pressure, [0, 50, 100]))
