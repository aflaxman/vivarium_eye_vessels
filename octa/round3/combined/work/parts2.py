"""parts2.py PREFIX : the connected parts of the superficial bed's own vessels in the field proper: size and place of those that are not the largest"""
import sys, numpy as np, pandas as pd, json
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
prefix = sys.argv[1]
nodes = pd.read_parquet(prefix + "_nodes.parquet"); seg = pd.read_parquet(prefix + "_segments.parquet")
x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
a, b, bed, role = (seg[k].to_numpy() for k in ("a", "b", "bed", "role"))
m = (bed == 1) & (role != 0)
mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
m &= (np.abs(mx) <= 1.5) & (np.abs(my) <= 1.5)
length = np.hypot(x[a] - x[b], y[a] - y[b])
n = len(x)
_, lab = connected_components(coo_matrix((np.ones(m.sum()), (a[m], b[m])), shape=(n, n)), directed=False)
part = lab[a[m]]
size = np.bincount(part, length[m])
order = np.argsort(-size)
print("total mm", round(size.sum(), 1), "largest share", round(size[order[0]] / size.sum(), 3))
for k in order[1:8]:
    sel = part == k
    print("  part of", round(size[k], 2), "mm at", round(float(mx[m][sel].mean()), 2), round(float(my[m][sel].mean()), 2), "spans", round(float(np.ptp(mx[m][sel])), 2), "x", round(float(np.ptp(my[m][sel])), 2))
