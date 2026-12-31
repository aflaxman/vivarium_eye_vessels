"""net_twigs.py PATTERN...: in the network itself, the deep bed inside a ring 0.7 to 1.45 mm about the fovea: strands between forks and ends by what they end on, short ones a mm, the angle of forks."""
import glob, pickle, sys, os, numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
for pat in sys.argv[1:]:
    rows = []
    for f in sorted(glob.glob(pat)):
        nd, sg = pickle.load(open(f, "rb"))[:2]; x, y = nd["x"].to_numpy(), nd["y"].to_numpy(); s = sg[(sg["bed"] == 3)]; a, b, role = s["a"].to_numpy(), s["b"].to_numpy(), s["role"].to_numpy(); n = len(x)
        link = sg[(sg["role"] == 11)]; L = np.zeros(n, bool); L[link["a"]] = True; L[link["b"]] = True  # nodes on a capillary between beds
        d = np.bincount(a, minlength=n) + np.bincount(b, minlength=n); own = np.hypot(x[a] - x[b], y[a] - y[b]); inner = d == 2
        # strands: pieces that share a node of degree two are one
        m = len(a); first = np.full(n, -1); I, J = [], []
        for k, v in enumerate(np.r_[a, b]):
            if inner[v]:
                if first[v] >= 0: I.append(first[v]); J.append(k % m)
                else: first[v] = k % m
        c, of = connected_components(coo_matrix((np.ones(len(I)), (I, J)), shape=(m, m)), directed=False); length = np.bincount(of, own, c) * 1000; mx = np.bincount(of, (x[a] + x[b]) / 2 * own, c) / np.bincount(of, own, c); my = np.bincount(of, (y[a] + y[b]) / 2 * own, c) / np.bincount(of, own, c)
        ends = {}; v = np.r_[a, b]; o = np.r_[of, of]; e = ~inner[v]; open_, linked, forks = (np.bincount(o[e & w], minlength=c) for w in ((d[v] == 1) & ~L[v], (d[v] == 1) & L[v], d[v] >= 3)); vein = np.bincount(of, (role == 3) * own, c) / np.bincount(of, own, c) > 0.5
        r = np.hypot(mx, my); at = (r > 0.7) & (np.abs(mx) < 1.4) & (np.abs(my) < 1.4); mm = length[at].sum() / 1000; q = {}
        q["forks/mm"] = ((d >= 3) & (np.hypot(x, y) > 0.7) & (np.abs(x) < 1.4) & (np.abs(y) < 1.4)).sum() / mm; q["links on a fork"] = (L & (d >= 3)).sum() / max((d >= 3).sum(), 1)
        for name, w in (("begin(link)", at & (linked > 0)), ("tie", at & (linked == 0) & (open_ == 0)), ("open", at & (open_ > 0))):
            q[name + " share"] = length[w].sum() / length[at].sum(); q[name + " mean"] = length[w].mean() if w.any() else np.nan
            for lo, hi in ((0, 40), (40, 70), (70, 110)): q[f"{name} {lo}-{hi}/mm"] = (w & (length >= lo) & (length < hi)).sum() / mm
        q["crown share"] = length[at & vein].sum() / length[at].sum(); q["mm/mm2"] = mm / ((2.8**2) - np.pi * 0.49); rows.append(q)
    print(pat); print("   " + "  ".join(f"{k} {np.nanmean([r[k] for r in rows]):.3f}" for k in rows[0]))
