"""The course of the larger vessels as readers named it: python course.py KIND=PIC ...
turns: share of the length whose heading changes by more than 80 degrees over 0.5 mm; back: vessels that turn by more than 150 degrees over at most 1.2 mm, a picture; beside: share of the length with another larger vessel 40 to 130 um beside it that runs within 25 degrees of it;
stars: places with five arms or more (at 55 um); fours: with four; blind: free ends inside the picture whose vessel is 20 um wide or more 60 to 120 um before its end, and all free ends; rings: lines that run round the dark middle (within 30 degrees) for every one that does not, at 30-130 and 130-300 um from its edge."""
import sys, warnings
warnings.filterwarnings("ignore")
sys.path[:0] = ["SCRATCH/agents/up_rows/scripts"]
import numpy as np
from scipy import ndimage as nd
from skimage.morphology import skeletonize
from larger import *
from larger import larger as trace
from counting import ways_of


def ordered(pix):
    left = {tuple(p) for p in pix}; ends = [p for p in left if sum((p[0] + a, p[1] + b) in left for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b) == 1]
    at = ends[0] if ends else next(iter(left)); out = [at]; left.remove(at)
    while True:
        n = [(at[0] + a, at[1] + b) for a, b in ((0, 1), (1, 0), (0, -1), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)) if (at[0] + a, at[1] + b) in left]
        if not n: return np.array(out, float)
        at = n[0]; out.append(at); left.remove(at)


def course(raw):
    p, big, r, way, s = trace(raw); m, _, _ = middle_of(at_the_tissue(raw, REF).astype(float)); m = nd.zoom(m.astype(float), s.shape[0] / m.shape[0], order=1) > 0.5; h, w = s.shape; nb = nd.convolve(s.astype(int), np.ones((3, 3), int), mode="constant") * s - s; joint = s & (nb >= 3); t = ways_of(s); area = 9.0; total = s.sum() * UM * 1.12 / 1000
    # pieces between joints, joined on through two-armed joints would be longer; a piece is enough
    lab, n = nd.label(s & ~nd.binary_dilation(joint, np.ones((3, 3))), np.ones((3, 3))); bent, length, back = 0.0, 0.0, 0
    for i, box in enumerate(nd.find_objects(lab), 1):
        pix = np.argwhere(lab[box] == i) + [box[0].start, box[1].start]
        if len(pix) * UM < 250: continue
        c = nd.gaussian_filter1d(ordered(pix), 25 / UM, axis=0, mode="nearest"); d = np.gradient(c, axis=0); a = np.unwrap(np.arctan2(d[:, 0], d[:, 1])); step = np.hypot(*d.T) * UM; at = np.cumsum(step); length += at[-1]; k = np.searchsorted(at, at + 500.0); ok = k < len(at); turn = np.abs(a[np.minimum(k, len(a) - 1)] - a); bent += step[ok][turn[ok] > np.radians(80)].sum(); g = np.searchsorted(at, at + 1200.0); far = max((np.abs(a[j : max(j + 1, min(e, len(a)))] - a[j]).max() for j, e in enumerate(g)), default=0.0); back += far > np.radians(150)
    ys, xs = np.nonzero(s); beside = np.zeros(len(ys), bool); piece = nd.label(s, np.ones((3, 3)))[0]
    for dist in np.arange(40, 131, 10):
        for sign in (1, -1):
            y2, x2 = np.rint(ys + sign * np.cos(t[ys, xs]) * dist / UM).astype(int), np.rint(xs - sign * np.sin(t[ys, xs]) * dist / UM).astype(int); g = (y2 >= 1) & (x2 >= 1) & (y2 < h - 1) & (x2 < w - 1)
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    q = np.zeros(len(ys), bool); q[g] = s[y2[g] + dy, x2[g] + dx] & (np.cos(2 * (t[y2[g] + dy, x2[g] + dx] - t[ys[g], xs[g]])) > np.cos(np.radians(50))); beside |= q
    jl, jn = nd.label(nd.binary_dilation(joint, np.ones((3, 3)), iterations=2)); arms = []
    for y, x in nd.center_of_mass(joint, jl, range(1, jn + 1)):
        if min(y, x, h - 1 - y, w - 1 - x) * UM < 80: continue
        f = np.linspace(0, 2 * np.pi, 181)[:-1]; ring = s[np.rint(y + 55 / UM * np.sin(f)).astype(int), np.rint(x + 55 / UM * np.cos(f)).astype(int)] | s[np.rint(y + 60 / UM * np.sin(f)).astype(int), np.rint(x + 60 / UM * np.cos(f)).astype(int)]; ring = nd.binary_closing(np.r_[ring, ring[:4]], iterations=1)[:180]; arms.append(int(((~ring) & np.roll(ring, -1)).sum()))
    arms = np.array(arms); body = nd.zoom(p, UP, order=3) > 0.55; half = nd.distance_transform_edt(body) * UM; ends = s & (nb == 1); wide = 0; free = 0; away = nd.distance_transform_edt(~m) * UM
    for y, x in np.argwhere(ends):
        if min(y, x, h - 1 - y, w - 1 - x) * UM < 100 or away[y, x] < 60: continue
        free += 1; yy, xx = np.ogrid[-y : h - y, -x : w - x]; r2 = np.hypot(yy, xx) * UM; k = s & (r2 > 60) & (r2 < 120) & (piece == piece[y, x]); wide += bool(k.any()) and 2 * np.median(half[k]) >= 20
    cy, cx = nd.center_of_mass(m); q3 = nd.zoom(p * 255, 1.5, order=3) if False else p; fine = skeletonize(nd.gaussian_filter(nd.zoom(p, UP, order=3), 1.0) > 0.33); ft = ways_of(fine, 3.0); dy, dx = np.gradient(nd.gaussian_filter(away, 3)); edge = np.arctan2(dx, -dy); rings = []
    for lo, hi in ((30, 130), (130, 300)):
        k = fine & (away > lo) & (away <= hi); c = np.abs(np.cos(ft[k] - edge[k])); rings.append(float((c > np.cos(np.radians(30))).mean()))
    return [bent / max(length, 1), back, float(beside.mean()), float((arms >= 5).sum()), float((arms == 4).sum()), float(wide), float(free), *rings]


NAMES = ["turns", "back", "beside", "stars", "fours", "blind wide", "free", "rings 30-130", "rings 130-300"]
if __name__ == "__main__":
    kinds = {}; print(f"{'':14s}" + "".join(f"{n:>14s}" for n in NAMES))
    for g in sys.argv[1:]:
        n, path = g.split("=", 1); v = course(G(path)); kinds.setdefault(n.split("_")[0], []).append(v); print(f"{n:14s}" + "".join(f"{a:14.3f}" for a in v), flush=True)
    for k, v in kinds.items():
        if len(v) > 1: print(f"MEAN {k:9s}" + "".join(f"{a:14.3f}" for a in np.mean(v, 0))); print(f"  sd {k:9s}" + "".join(f"{a:14.3f}" for a in np.std(v, 0, ddof=1)))
