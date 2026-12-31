"""thick.py OUT.npz NAME=PATTERN ... : is there an order of size among the vessels of a deep picture (300 x 300, 10 um)? Outside .5 mm from the dark middle's edge (radius > .8 mm), the picture less its
wide mean (sigma 12 px) over the wide mean of the field. Ridges at sigma 1.0, 1.4, 2.0, 2.8, 4.0 px (the larger curvature of the Hessian, times sigma^1.5: a line of Gaussian profile has its largest answer at its own width).
Of every crest pixel (largest across the line over the scales): the scale, the strength, the length of its piece. Printed by version: mean (spread) of mm of crest a mm2 by width class and by strength class, the share of
long strong pieces, how the strength of a line goes with its width."""
import glob, os, sys, warnings
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
warnings.filterwarnings("ignore")
LEAVE = ("good062", "good074", "good077", "good053", "good068"); SIG = [1.0, 1.4, 2.0, 2.8, 4.0]
yy, xx = np.mgrid[:300, :300]; R = np.hypot(xx - 149.5, yy - 149.5) * .01; W = (R > .75) & (xx > 8) & (xx < 291) & (yy > 8) & (yy < 291); AREA = W.sum() * 1e-4


def ridge(a, s):
    h = [nd.gaussian_filter(a, s, order=o, mode="nearest") for o in ((0, 2), (2, 0), (1, 1))]; root = np.sqrt(((h[0] - h[1]) / 2) ** 2 + h[2] ** 2); lam = (h[0] + h[1]) / 2 - root; th = 0.5 * np.arctan2(2 * h[2], h[0] - h[1]) + np.pi / 2  # th: across the ridge
    return -lam * s ** 1.5, th


def one(path):
    a = np.asarray(Image.open(path).convert("L"), float); a = a / a[W].mean(); K, T = zip(*[ridge(a, s) for s in SIG]); K = np.array(K); T = np.array(T); best = K.argmax(0); k = K.max(0); th = np.take_along_axis(T, best[None], 0)[0]
    out = []
    # crests by scale of its own: for every scale its own crests; and the crests of the largest answer
    def crest(k, th): c = lambda d: nd.map_coordinates(k, [yy + d * np.sin(th), xx + d * np.cos(th)], order=1, mode="nearest"); return (k >= c(1)) & (k > c(-1))
    o = {}
    for i, s in enumerate(SIG):
        c = crest(K[i], T[i]) & W; v = K[i][c]; # strengths of the crests of this scale in units of the mean of the field
        for q in (50, 75, 90, 95, 99): o[f"s{s} p{q}"] = np.percentile(v, q)
        o[f"s{s} sd/mean"] = v[v > 0].std() / v[v > 0].mean()
    c = crest(k, th) & W & (k > .25)
    lab, n = nd.label(c, np.ones((3, 3))); size = np.bincount(lab.ravel(), minlength=n + 1); size[0] = 0; big = size[lab] >= 5; c &= big; w = np.array(SIG)[best[c]]; v = k[c]; b = nd.gaussian_filter(a, .8)[c]
    for s in SIG: o[f"mm/mm2 w{s}"] = (w == s).sum() * .011 / AREA
    for lo, hi in ((.25, .5), (.5, .8), (.8, 1.2), (1.2, 1.7), (1.7, 9)): o[f"mm/mm2 k{lo}-{hi}"] = ((v >= lo) & (v < hi)).sum() * .011 / AREA
    o["wide and strong mm/mm2"] = ((w >= 2.0) & (v > 1.0)).sum() * .011 / AREA; o["corr width strength"] = np.corrcoef(np.log(w), np.log(v))[0, 1]
    for q in (5, 25, 50, 75, 95): o[f"crest grey p{q}"] = np.percentile(b, q)
    # long bright pieces: crests at sigma 2 above a threshold, linked
    c2 = crest(K[2], T[2]) & W; t = np.percentile(K[2][c2], 85); c3 = c2 & (K[2] > t); lab, n = nd.label(c3, np.ones((3, 3))); size = np.bincount(lab.ravel(), minlength=n + 1)[1:]
    for l in (10, 20, 30): o[f"top15% at 2 px in pieces >= {l} px, share"] = size[size >= l].sum() / max(size.sum(), 1)
    o["top15% at 2 px longest"] = np.sort(size)[-3:].mean()
    return o


if __name__ == "__main__":
    fam = {}
    with Pool(int(os.environ.get("JOBS", 2)), initializer=os.setsid) as pool:
        for a in sys.argv[2:]: n, _, p = a.partition("="); fam[n] = pool.map(one, [f for f in sorted(glob.glob(p)) if not any(k in f for k in LEAVE)])
    keys = list(next(iter(fam.values()))[0]); np.savez(sys.argv[1], keys=np.array(keys), **{n: np.array([[r[k] for k in keys] for r in v]) for n, v in fam.items()})
    names = list(fam); print(f"{'':42s}" + "".join(f"{n[:14]:>16s}" for n in names)); ref = np.array([[r[k] for k in keys] for r in fam[names[0]]])
    for j, k in enumerate(keys): print(f"{k:42s}" + "".join(f"{np.nanmean([r[k] for r in v]):8.3f}" + (f" ({ref[:, j].std(ddof=1):.3f})" if n == names[0] else f" {(np.nanmean([r[k] for r in v]) - np.nanmean(ref[:, j])) / ref[:, j].std(ddof=1):+6.2f} ") for n, v in fam.items()))
