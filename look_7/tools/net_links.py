"""net_links.py NAME=PATTERN ... : the deep bed (bed 3) of finished networks as threads between joints: joints and ends a mm2, length, length of a link (median, by length, share shorter than 80 um by number), what the joints are made of (role of the shortest link at it), how the links meet (smallest angle), and how far one can go straight on through joints. env EYES."""
import glob, os, pickle, sys
import numpy as np
eyes = os.environ.get("EYES", "507,508,510,511,513,516").split(",")
print(f"{'':12s}{'mm/mm2':>8s}{'joints':>8s}{'ends':>8s}{'link um':>9s}{'by len':>8s}{'<80 um':>8s}{'<50 um':>8s}{'joints/mm':>10s}{'cells':>8s}   (a mm2; outside .5 mm)")
for a in sys.argv[1:]:
    n, _, p = a.partition("="); rows = []
    for e in eyes:
        f = glob.glob(p.replace("*", e))
        if not f: continue
        nodes, seg, meta, grid = pickle.load(open(f[0], "rb")); X, Y = nodes["x"].to_numpy(), nodes["y"].to_numpy(); A, B, bed, role = (seg[k].to_numpy() for k in ("a", "b", "bed", "role")); m = (bed == 3) & (A != B); c = meta["field"]["centre"]; ins = lambda x, y: (np.abs(x - c[0]) < 1.4) & (np.abs(y - c[1]) < 1.4) & (np.hypot(x, y) > .5)
        i, j = A[m], B[m]; L = np.hypot(X[i] - X[j], Y[i] - Y[j]); N = len(X); deg = np.bincount(np.r_[i, j], minlength=N); others = np.bincount(np.r_[A[~m], B[~m]], minlength=N)
        import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components
        # links: pieces joined through nodes of degree 2
        k = np.arange(len(i)); two = deg == 2; ends_ = np.r_[i, j]; of = np.r_[k, k]; o = np.argsort(ends_, kind="stable"); es, os_ = ends_[o], of[o]; first = np.searchsorted(es, np.nonzero(two)[0]); u, v = os_[first], os_[first + 1]; lab = connected_components(sp.coo_matrix((np.ones(len(u)), (u, v)), (len(i), len(i))), directed=False)[1]; long_ = np.bincount(lab, L); mx, my = np.bincount(lab, L * (X[i] + X[j]) / 2) / np.maximum(long_, 1e-12), np.bincount(lab, L * (Y[i] + Y[j]) / 2) / np.maximum(long_, 1e-12); w = ins(mx, my) & (long_ > 0)
        area = 2.8 ** 2 - np.pi * .25; near = ins(X, Y); J = ((deg >= 3) & near).sum() / area; E = ((deg == 1) & near).sum() / area; ll = long_[w] * 1e3; tot = L[ins((X[i] + X[j]) / 2, (Y[i] + Y[j]) / 2)].sum() / area; V = near & (deg > 0); cells = ((deg[near] > 0).sum() * 0 + ins((X[i] + X[j]) / 2, (Y[i] + Y[j]) / 2).sum() - V.sum()) / area
        rows.append([tot, J, E, np.median(ll), (ll ** 2).sum() / ll.sum(), (ll < 80).mean(), (ll < 50).mean(), J / tot, cells])
    if rows: r = np.mean(rows, 0); print(f"{n:12s}{r[0]:8.1f}{r[1]:8.0f}{r[2]:8.0f}{r[3]:9.0f}{r[4]:8.0f}{r[5]:8.2f}{r[6]:8.2f}{r[7]:10.2f}{r[8]:8.0f}")
