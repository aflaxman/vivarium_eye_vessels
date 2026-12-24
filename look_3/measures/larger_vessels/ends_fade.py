"""How larger vessels end and how bright they are: python ends_fade.py KIND=PIC ..."""
import sys
sys.path[:0] = ["/dev/shm/look2"]
from larger import *


def of_picture(raw):
    p, big, r, way, s = larger(raw); m, _, _ = middle_of(at_the_tissue(raw, REF).astype(float)); m = nd.zoom(m.astype(float), s.shape[0] / m.shape[0], order=1) > 0.5; away = nd.distance_transform_edt(~m) * UM
    soft = nd.gaussian_filter(big, 8 / UM); net = soft[(nd.distance_transform_edt(~s) * UM > 60) & (away > 60)]; level, spread = net.mean(), net.std(); z = (soft - level) / spread
    crest = nd.maximum_filter(z, size=5)
    nb = nd.convolve(s.astype(int), np.ones((3, 3), int), mode="constant") * s - s; yy, xx = np.nonzero(s & (nb == 1)); h, w = s.shape; back = {d: [] for d in (0, 30, 60, 100, 150, 200)}; on = {d: [] for d in (30, 60, 100, 150)}
    for y, x in zip(yy, xx):
        if min(y, x, h - 1 - y, w - 1 - x) * UM < 150 or away[y, x] < 120: continue
        path = [(y, x)]; seen = {(y, x)}
        while len(path) < 60:
            cy, cx = path[-1]; near = [(a, b) for a in range(cy - 1, cy + 2) for b in range(cx - 1, cx + 2) if (a, b) not in seen and 0 <= a < h and 0 <= b < w and s[a, b]]
            if not near: break
            seen.update(near); path.append(min(near, key=lambda q: abs(q[0] - cy) + abs(q[1] - cx)))
        P = np.array(path); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))] * UM
        if d[-1] < 210: continue
        for k in back: i = int(np.searchsorted(d, k)); back[k].append(crest[tuple(P[i])])
        i = int(np.searchsorted(d, 60)); u = (P[0] - P[i]) / np.hypot(*(P[0] - P[i]))
        for k in on:
            a, b = np.rint(P[0] + u * k / UM).astype(int)
            if 0 <= a < h and 0 <= b < w: on[k].append(max(crest[a, b], -9))
    sk = crest[s & (away > 120)]; vals = [np.mean(back[k]) for k in (200, 150, 100, 60, 30, 0)] + [np.mean(on[k]) for k in (30, 60, 100, 150)]
    q = nd.maximum_filter(nd.gaussian_filter(big, 14 / UM), 5)[s & (away > 120)]; share = [float(np.mean((q >= a) & (q < b))) for a, b in ((0, .3), (.3, .4), (.4, .5), (.5, .6), (.6, .75), (.75, 2))]
    return [len(back[0]), *vals, *share]


if __name__ == "__main__":
    kinds = {}; print(" " * 10 + "  n | back 200  150  100   60   30    0 | on 30   60  100  150 | share of length by brightness <.3 .4 .5 .6 .75 more")
    for a in sys.argv[1:]:
        n, f = a.split("=", 1); v = of_picture(G(f)); kinds.setdefault(n.split("_")[0], []).append(v); print(f"{n:10s}" + " ".join(f"{q:6.2f}" for q in v), flush=True)
    for k, v in kinds.items(): print(f"MEAN {k:6s}" + " ".join(f"{q:6.2f}" for q in np.mean(v, 0)))
