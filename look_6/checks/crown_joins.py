"""crown_joins.py A.pkl [B.pkl ...]: in finished networks of 3 mm at the fovea: how many capillaries of the deep bed stand on a crown,
how many nodes of the deep bed's lines from which a capillary rises to a bed above lie within 0.02 mm of a crown, how many mm of the
deep bed's lines there are, and how wide its vessels are."""
import pickle, sys
import numpy as np
from scipy.spatial import cKDTree
from vivarium_eye_vessels.retina import interchange as ic

role_of = {n: k for k, n in enumerate(ic.ROLES)}
for path in sys.argv[1:]:
    nd, sg, meta, grid = pickle.load(open(path, "rb"))
    a, b, role, bed, r = (sg[c].to_numpy() for c in ("a", "b", "role", "bed", "radius"))
    x, y, z = nd["x"].to_numpy(), nd["y"].to_numpy(), nd["depth"].to_numpy()
    cx, cy = meta["field"]["centre"]
    mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
    inside = (np.abs(mx - cx) < 1.5) & (np.abs(my - cy) < 1.5)
    long = np.hypot(x[a] - x[b], y[a] - y[b])
    deep = bed == ic.DEEP
    crown = deep & (role == role_of["venule of a bed"])
    line = deep & ~crown
    n = len(nd)
    on_crown = np.zeros(n, bool); on_crown[a[crown]] = on_crown[b[crown]] = True
    on_line = np.zeros(n, bool); on_line[a[line]] = on_line[b[line]] = True
    pieces = np.bincount(np.r_[a[line], b[line]], minlength=n)
    here = (np.abs(x - cx) < 1.5) & (np.abs(y - cy) < 1.5)
    # nodes of lines from which a piece leaves the bed upward
    between = bed == ic.BETWEEN if hasattr(ic, "BETWEEN") else bed == 4
    up = np.zeros(n, bool); up[a[between]] = up[b[between]] = True
    leaves = up & on_line & ~on_crown & here & (pieces == 1)
    tree = cKDTree(np.column_stack([x[on_crown], y[on_crown]]))
    d, _ = tree.query(np.column_stack([x[leaves], y[leaves]]))
    area = 9.0
    w = 2e3 * r
    def half(m):
        o = np.argsort(w[m]); c = np.cumsum(long[m][o]); return w[m][o][np.searchsorted(c, 0.5 * c[-1])]
    print(path.split("/")[-2], path.split("/")[-1],
          "joins to crowns", int((on_crown & on_line & here).sum()),
          "| ends that rise", int(leaves.sum()), "within .02 of a crown", int((d < 0.02).sum()), "within .03", int((d < 0.03).sum()),
          "| lines mm/mm2 %.2f crowns %.2f" % (long[line & inside].sum() / area, long[crown & inside].sum() / area),
          "| half of the length wider than, lines %.2f crowns %.2f um" % (half(line & inside), half(crown & inside)), flush=True)
