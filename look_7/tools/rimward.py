"""rimward.py NAME=PATTERN ... : how the lines of a deep picture (300 x 300, 10 um) change from the outline of the dark middle outwards: by distance (um) from the outline: crest length a mm2, grey on crests (mean, 90th centile), ridge strength at 1.0 and 2.0 px on crests, black share, size of the gaps (mean distance to the nearest crest), length of the pieces of crest; all but the lengths over the mean at 700 um and more. LAYER=superficial for the upper picture."""
import glob, os, sys, warnings
sys.path.insert(0, "SCRATCH/tools_real")
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
import shape as Z
import thick as T
warnings.filterwarnings("ignore"); BINS = [0, 40, 80, 120, 180, 250, 350, 500, 700, 3000]; WHAT = ["crest mm/mm2", "grey on crests", "crest grey p90", "ridge 1.0", "ridge 2.0", "black share", "gap um", "piece um", "grey", "sd of crest grey"]


def one(f):
    a = np.asarray(Image.open(f).convert("L"), float); a[:2] = a[2]; a[-2:] = a[-3]; a[:, :2] = a[:, 2:3]; a[:, -2:] = a[:, -3:-2]; b = nd.zoom(a, 2, order=3, mode="nearest"); Z.LENGTH = 15.0
    k, t = Z.ridges(nd.gaussian_filter(b, 0.6)); dark = Z.middle_of(k); away = nd.zoom(nd.distance_transform_edt(~dark) * 5.0, .5, order=1); A = a / a[T.W].mean(); s = nd.gaussian_filter(A, .8)
    K = [T.ridge(A, x) for x in (1.0, 2.0)]; k1, th1 = K[0]; c = lambda d: nd.map_coordinates(k1, [T.yy + d * np.sin(th1), T.xx + d * np.cos(th1)], order=1, mode="nearest"); crest = (k1 >= c(1)) & (k1 > c(-1)) & (k1 > .25); lab, n = nd.label(crest, np.ones((3, 3))); size = np.bincount(lab.ravel(), minlength=n + 1); size[0] = 0; crest &= size[lab] >= 4
    far = nd.distance_transform_edt(~crest) * 10; inn = (T.xx > 8) & (T.xx < 291) & (T.yy > 8) & (T.yy < 291); out = []
    for lo, hi in zip(BINS[:-1], BINS[1:]):
        z = inn & (away > lo) & (away <= hi); c0 = z & crest
        out.append([c0.sum() * .011 / (z.sum() * 1e-4), s[c0].mean(), np.percentile(s[c0], 90), np.maximum(k1, 0)[c0].mean(), np.maximum(K[1][0], 0)[c0].mean(), (a[z] < 12).mean(), far[z].mean(), (size[lab[c0]]).mean() * 11, A[z].mean(), s[c0].std() / s[c0].mean()] if z.sum() > 100 and c0.sum() > 10 else [np.nan] * len(WHAT))
    return np.array(out)


if __name__ == "__main__":
    fam = {}
    with Pool(int(os.environ.get("JOBS", 2)), initializer=os.setsid) as pool:
        for a in sys.argv[1:]: n, _, p = a.partition("="); fam[n] = np.array(pool.map(one, [f for f in sorted(glob.glob(p)) if not any(k in f for k in T.LEAVE)]))
    print("um from the outline:", list(zip(BINS[:-1], BINS[1:])))
    for j, w in enumerate(WHAT):
        for n, v in fam.items(): m = v[:, :, j]; print(f"  {w:16s}{n:8s}" + " ".join(f"{x:7.3f}" if x < 9 else f"{x:7.1f}" for x in np.nanmean(m, 0)) + "   sd " + " ".join(f"{x:6.3f}" if x < 9 else f"{x:6.1f}" for x in np.nanstd(m, 0, ddof=1)))
