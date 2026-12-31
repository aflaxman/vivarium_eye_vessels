"""feet_count.py PATTERN EYES : the feet of the collecting venules in the field proper, their distances, and the length of the crown that hangs on each."""
import pickle, sys, numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
for e in sys.argv[2].split(","):
    nd, sg, meta, grid = pickle.load(open(sys.argv[1].replace("*", e), "rb")); cx, cy = meta["field"]["centre"]; x, y = nd["x"].to_numpy() - cx, nd["y"].to_numpy() - cy; a, b = sg["a"].to_numpy(), sg["b"].to_numpy(); role, bed = sg["role"].to_numpy(), sg["bed"].to_numpy()
    on = np.zeros(len(x), int); on[a[role == 6]] |= 1; on[b[role == 6]] |= 1; c = (bed == 3) & (role == 3); on[a[c]] |= 2; on[b[c]] |= 2; five = np.zeros(len(x), bool); five[a[role == 5]] = five[b[role == 5]] = True; three = np.zeros(len(x), bool); three[a[bed == 3]] = three[b[bed == 3]] = True; feet = np.flatnonzero((five | ((on & 1) > 0)) & three)
    inside = feet[(np.abs(x[feet]) < 1.5) & (np.abs(y[feet]) < 1.5)]; n, of = connected_components(coo_matrix((np.ones(c.sum()), (a[c], b[c])), shape=(len(x),) * 2), directed=False); L = np.bincount(of[a[c]], np.hypot(x[a[c]] - x[b[c]], y[a[c]] - y[b[c]]), n); own = L[of[inside]]; d = cKDTree(np.c_[x[feet], y[feet]]).query(np.c_[x[inside], y[inside]], k=2)[0][:, 1]
    print(e, "feet in the field", len(inside), "per mm2 outside the dark middle", round(len(inside) / 7.6, 2), "; next foot mm", np.round(np.quantile(d, (.1, .5, .9)), 2), "; crown length mm", np.round(np.quantile(own, (.1, .25, .5, .75, .9)), 2), flush=True)
