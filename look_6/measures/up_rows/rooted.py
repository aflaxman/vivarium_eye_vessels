"""Fine lines that hang on larger vessels: python rooted.py NAME=PICTURE ...
The skeleton of the picture above height T, without the larger vessels (trace and 12 um beside their walls). A part is rooted if it comes within 18 um of the wall. Printed for T = 90, 120: share of the length that is rooted, length-weighted mean way from the root along rooted parts (um), share of all fine length that lies more than 100 um and 200 um along from its root; mean height at 20-60, 60-120, 120-200 um from the nearest larger vessel; angle at which rooted parts leave (median, degrees); number of roots a mm of larger vessel."""
import sys
sys.path.insert(0, "SCRATCH/agents/up_rows/scripts")
from larger import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra


def walls(raw, p):
    s = larger(raw)[4]; fine = nd.zoom(nd.gaussian_filter(p, 0.5), 4, order=3); t = nd.zoom(s.astype(float), fine.shape[0] / s.shape[0], order=1) > 0.4; d = nd.distance_transform_edt(fine > 150) * 2.5; half = nd.maximum_filter(np.where(t, d, 0), 5); lab = nd.distance_transform_edt(~t, return_indices=True); r = half[lab[1][0], lab[1][1]]; return fine, t, lab[0] * 2.5 - np.clip(r, 5, 40), lab[1]


def numbers(raw):
    p = at_the_tissue(raw, REF).astype(float); big, trace, off, near = walls(raw, p); m, _, _ = middle_of(p); m = nd.zoom(m.astype(float), big.shape[0] / m.shape[0], order=1) > 0.5; out = nd.distance_transform_edt(~m) * 2.5; field = (out > 150); field[:20] = field[-20:] = False; field[:, :20] = field[:, -20:] = False; v = []
    ty, tx = np.nonzero(trace); way = None
    for T in (90, 120):
        s = skeletonize(big > T) & (off > 6) & field; ys, xs = np.nonzero(s); idx = -np.ones(s.shape, int); idx[ys, xs] = np.arange(len(ys)); I, J, W = [], [], []
        for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
            y2, x2 = ys + dy, xs + dx; ok = (y2 < s.shape[0]) & (x2 >= 0) & (x2 < s.shape[1]); j = np.full(len(ys), -1); j[ok] = idx[y2[ok], x2[ok]]; k = j >= 0; I += list(np.flatnonzero(k)); J += list(j[k]); W += [2.5 * np.hypot(dy, dx)] * int(k.sum())
        n = len(ys); g = coo_matrix((W, (I, J)), (n, n)).tocsr(); roots = np.flatnonzero(off[ys, xs] < 18); d = dijkstra(g, directed=False, indices=roots, min_only=True) if len(roots) else np.full(n, np.inf); has = np.isfinite(d); v += [has.mean(), float(d[has].mean()), float((has & (d > 100)).mean()), float((has & (d > 200)).mean())]
        if T == 90:
            rl, rn = nd.label(nd.binary_dilation(s & (off < 18), np.ones((3, 3))), np.ones((3, 3))); L = trace.sum() * 2.5 * 1.1 / 1000; h = [float(big[(s) & (off > a) & (off < b)].mean()) for a, b in ((20, 60), (60, 120), (120, 200))]; v += [rn / L, *h]
    return v


if __name__ == "__main__":
    kinds = {}; print("T 90: rooted share | mean way | >100 | >200 | roots a mm | height at 20-60, 60-120, 120-200 || T 120: rooted | mean way | >100 | >200")
    for a in sys.argv[1:]:
        n, f = a.split("=", 1); v = numbers(G(f)); kinds.setdefault(n.split("_")[0], []).append(v)
        if n.startswith("real"): print(f"{n:12s} " + " ".join(f"{q:7.2f}" for q in v))
    for k, v in kinds.items(): print(f"MEAN {k:7s} " + " ".join(f"{q:7.2f}" for q in np.mean(v, 0))); print(f"sd   {k:7s} " + " ".join(f"{q:7.2f}" for q in np.std(v, 0, ddof=1)))
