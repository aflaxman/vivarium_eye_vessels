"""Two networks of one eye side by side: how many pieces of each kind and bed, how long, how thick,
and how much of the one lies within 6 um of the other."""
import pickle, sys
import numpy as np
from scipy.spatial import cKDTree

def of(path):
    with open(path, "rb") as f:
        d = pickle.load(f)
    return d

def parts(net):
    n, s = net["nodes"], net["segments"]
    return n, s

a, b = (of(p) for p in sys.argv[1:3])
print({k: type(v).__name__ for k, v in a.items()} if isinstance(a, dict) else type(a))
def tables(net):
    if isinstance(net, dict):
        return net["nodes"], net["segments"]
    return net[0], net[1]
na, sa = tables(a); nb, sb = tables(b)
for name, (n, s) in {"a": (na, sa), "b": (nb, sb)}.items():
    x, y = n["x"].to_numpy(), n["y"].to_numpy()
    p, q = s["a"].to_numpy(), s["b"].to_numpy()
    long = np.hypot(x[p] - x[q], y[p] - y[q])
    print(name, len(n), len(s))
    for (kind, bed), g in s.groupby(["kind", "bed"]):
        i = g.index.to_numpy() if s.index.is_monotonic_increasing else None
        m = (s["kind"].to_numpy() == kind) & (s["bed"].to_numpy() == bed)
        print("   kind", kind, "bed", bed, "pieces", int(m.sum()), "mm %.2f" % long[m].sum(), "mean radius um %.3f" % (1000 * np.average(s["radius"].to_numpy()[m], weights=long[m] + 1e-9)))
def middles(n, s, bed):
    x, y = n["x"].to_numpy(), n["y"].to_numpy()
    m = s["bed"].to_numpy() == bed
    p, q = s["a"].to_numpy()[m], s["b"].to_numpy()[m]
    mid = np.column_stack([(x[p] + x[q]) / 2, (y[p] + y[q]) / 2])
    return mid, np.hypot(x[p] - x[q], y[p] - y[q])
for bed in sorted(set(sa["bed"])):
    ma, la = middles(na, sa, bed); mb, lb = middles(nb, sb, bed)
    if not len(ma) or not len(mb): continue
    da, _ = cKDTree(mb).query(ma); db, _ = cKDTree(ma).query(mb)
    print("bed", bed, "of a within 6 um of b: %.4f" % (la[da < 0.006].sum() / la.sum()), "of b within 6 um of a: %.4f" % (lb[db < 0.006].sum() / lb.sum()), "exactly: %.4f" % (la[da < 1e-9].sum() / la.sum()))
