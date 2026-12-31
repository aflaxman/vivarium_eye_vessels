"""centres.py OUT.npz NAME=PATTERN ... : how bright, how wide and how crowded the lines are toward the gathering places of a deep picture (300 x 300, 10 um), and what the upper picture shows there.
Gathering places as shape.py finds them (lines within 250 um that point to a place), the N clearest of a picture (env N, 6), more than .45 mm outside the dark middle. In rings about each: grey of the picture smoothed by .8 px, grey on crests, strength of the ridge at 1.0 / 2.0 / 2.8 px on crests, crest length a mm2, share of black (< 12), the upper picture under a bell of 1.5 px; all over the mean of the field outside .45 mm. Also of the clearest place alone."""
import glob, os, sys, warnings
sys.path.insert(0, "SCRATCH/tools_real")
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
import shape as Z
import thick as T
import upper_on_deep as U
warnings.filterwarnings("ignore"); LEAVE = T.LEAVE; RINGS = [0, 30, 60, 100, 150, 200, 270, 350, 450]; N = int(os.environ.get("N", 6)); WHAT = ["grey", "grey on crests", "ridge 1.0", "ridge 2.0", "ridge 2.8", "crest mm/mm2", "black share", "upper wide"]


def one(f):
    a = np.asarray(Image.open(f).convert("L"), float); a[:2] = a[2]; a[-2:] = a[-3]; a[:, :2] = a[:, 2:3]; a[:, -2:] = a[:, -3:-2]; b = nd.zoom(a, 2, order=3, mode="nearest"); Z.LENGTH = 15.0
    k, t = Z.ridges(nd.gaussian_filter(b, 0.6)); dark = Z.middle_of(k); away = nd.distance_transform_edt(~dark) * 5.0; edge = np.zeros_like(dark); edge[24:-24, 24:-24] = True; out = ~dark & (away > 450) & edge
    sk, q = Z.lines_of(k, t, out); th = Z.direction(sk); G = Z.gathering(sk, th); G[~edge] = 0; G[away < 300] = 0; top = Z.peaks(G, 250)[:N]
    A = a / a[T.W].mean(); s = nd.gaussian_filter(A, .8); K = [T.ridge(A, x) for x in (1.0, 2.0, 2.8)]; k1, th1 = K[0]; c = lambda d: nd.map_coordinates(k1, [T.yy + d * np.sin(th1), T.xx + d * np.cos(th1)], order=1, mode="nearest"); crest = (k1 >= c(1)) & (k1 > c(-1)) & (k1 > .25)
    up = U.load(U.pair(f)); up = nd.gaussian_filter(up / up[T.W].mean(), 1.5); fld = T.W
    def of(z): c0 = crest & z; return [s[z].mean(), s[c0].mean() if c0.sum() > 3 else np.nan] + [np.maximum(x[0], 0)[c0].mean() if c0.sum() > 3 else np.nan for x in K] + [c0.sum() * .011 / (z.sum() * 1e-4), (a[z] < 12).mean(), up[z].mean()]
    ref = np.array(of(fld)); rows = []
    for p in top:
        y, x = p[0] / 2, p[1] / 2; d = np.hypot(T.yy - y, T.xx - x) * 10; rows.append([np.array(of((d >= lo) & (d < hi))) / ref for lo, hi in zip(RINGS[:-1], RINGS[1:])])
    return np.array(rows) if rows else np.full((1, len(RINGS) - 1, len(WHAT)), np.nan)


if __name__ == "__main__":
    fam = {}
    with Pool(int(os.environ.get("JOBS", 2)), initializer=os.setsid) as pool:
        for a in sys.argv[2:]: n, _, p = a.partition("="); fam[n] = pool.map(one, [f for f in sorted(glob.glob(p)) if U.pair(f) and not any(k in f for k in LEAVE)])
    print("rings (um):", list(zip(RINGS[:-1], RINGS[1:])))
    for j, w in enumerate(WHAT):
        for n, v in fam.items():
            m = np.array([np.nanmean(r[:, :, j], 0) for r in v]); print(f"  {w:16s}{n:8s}" + " ".join(f"{x:6.2f}" for x in np.nanmean(m, 0)) + "   sd " + " ".join(f"{x:5.2f}" for x in np.nanstd(m, 0, ddof=1)))
    print("the clearest place alone")
    for j, w in enumerate(WHAT[:5]):
        for n, v in fam.items(): m = np.array([r[0, :, j] for r in v]); print(f"  {w:16s}{n:8s}" + " ".join(f"{x:6.2f}" for x in np.nanmean(m, 0)))
