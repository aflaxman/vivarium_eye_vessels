"""The line round the dark middle: python rimline.py NAME=PICTURE ...
On the unrolled rim (unrolled.py, -50 to 160 um) the closed way along the outline that is brightest at a cost for leaving its height: first within -40 to 45 um; then a second one 25 to 90 um outside the first. Of each: mean height, 10 % height, share of the way below 80, longest dark stretch (um), dark stretches a mm; and how far the first strays (rms slope)."""
import sys
sys.path.insert(0, "/dev/shm/look2")
from unrolled import *


def way_along(t, lo, hi, stiff=2.2):
    """t: rows by distance (row 0 the innermost), columns along; lo, hi: arrays of allowed rows. Closed way by dynamic programming run twice round."""
    h, n = t.shape; u = np.concatenate([t, t], 1); L, H = np.concatenate([lo, lo]), np.concatenate([hi, hi]); rows = np.arange(h); cost = -u.astype(float); ok = (rows[:, None] >= L[None]) & (rows[:, None] <= H[None]); cost[~ok] = 1e6; best = cost[:, 0].copy(); back = np.zeros(u.shape, np.int8); steps = np.arange(-2, 3)
    for j in range(1, 2 * n):
        c = np.full((5, h), 1e9)
        for q, d in enumerate(steps):
            a = np.roll(best, d); a = a.copy()
            if d > 0: a[:d] = 1e9
            if d < 0: a[d:] = 1e9
            c[q] = a + stiff * 10 * d * d
        k = c.argmin(0); best = c[k, rows] + cost[:, j]; back[:, j] = steps[k]
    r = int(best.argmin()); way = np.zeros(2 * n, int)
    for j in range(2 * n - 1, -1, -1):
        way[j] = r; r = r - back[r, j] if j else r
    return way[n // 2 : n // 2 + n], np.arange(n // 2, n // 2 + n) % n


def of(v, px=4.0):
    dark = v < 80; w = np.concatenate([dark, dark]); lab, k = nd.label(w); size = np.bincount(lab)[1:] * px if k else np.array([0.0]); m = len(v) * px / 1000; return [float(v.mean()), float(np.percentile(v, 10)), float(dark.mean()), float(min(size.max(), len(v) * px)), k / 2 / m]


def rimline(raw):
    t, _ = strip_of(raw, -50.0, 160.0); t = nd.gaussian_filter(t[::-1], (0.8, 0.8)); n = t.shape[1]; at0 = lambda d: int(round((d + 50) / 4)); w, c = way_along(t, np.full(n, at0(-40)), np.full(n, at0(45))); first = np.empty(n, int); first[c] = w; v1 = t[first, np.arange(n)]
    w2, c2 = way_along(t, np.minimum(first + 7, t.shape[0] - 1), np.minimum(first + 23, t.shape[0] - 1)); second = np.empty(n, int); second[c2] = w2; v2 = t[second, np.arange(n)]; between = np.array([t[a + 2 : b - 1, j].min() if b - 1 > a + 2 else 255 for j, (a, b) in enumerate(zip(first, second))]); slope = np.diff(nd.gaussian_filter1d(first.astype(float), 3, mode="wrap")); inside = np.array([t[max(a - 9, 0) : max(a - 4, 1), j].max() for j, a in enumerate(first)])
    return of(v1) + of(v2) + [float(np.sqrt(np.mean(slope**2))), float(np.mean(between)), float((inside > 90).mean())]


if __name__ == "__main__":
    kinds = {}; print("first line: mean, 10 %, share dark, longest dark um, dark a mm | second line: the same | slope, dark between the two, share of spurs inside")
    for a in sys.argv[1:]:
        n, f = a.split("=", 1); v = rimline(G(f)); kinds.setdefault(n.split("_")[0], []).append(v); print(f"{n:12s} " + " ".join(f"{q:7.2f}" for q in v))
    for k, v in kinds.items(): print(f"MEAN {k:7s} " + " ".join(f"{q:7.2f}" for q in np.mean(v, 0))); print(f"sd   {k:7s} " + " ".join(f"{q:7.2f}" for q in np.std(v, 0, ddof=1)))
