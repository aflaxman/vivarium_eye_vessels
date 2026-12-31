"""bands.py NAME=PATTERN_OF_DEEP ... : the deep picture under large superficial vessels. The superficial picture under a Gaussian of 2.5 px (wide) names the places: its highest 2 %, 2-5, 5-10, 10-20, the rest (outside .75 mm).
Of each: grey, fine contrast (.7-2 px), middle contrast (2-5 px), share of black (< 12), 90th centile, share of bright, all over the same of the rest. Then the profile across the axis of the large vessels."""
import glob, os, sys
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
import upper_on_deep as U
y, x = np.mgrid[:300, :300]; R = np.hypot(x - 149.5, y - 149.5) * .01; W = (R > .75) & (x > 4) & (x < 295) & (y > 4) & (y < 295); g = lambda a, s: nd.gaussian_filter(a, s, mode="nearest")
LEAVE = ("good062", "good074", "good077", "good053", "good068"); CUT = [(98, 100), (95, 98), (90, 95), (80, 90)]; DIST = [0, 1, 2, 3, 4, 5, 6, 8, 10, 13]


def one(d):
    D, Up = U.load(d), U.load(U.pair(d)); w = g(Up, 2.5); f = (g(D, .7) - g(D, 2.0)); m = (g(D, 2.0) - g(D, 5.0)); rest = W & (w < np.percentile(w[W], 80)) & (w > np.percentile(w[W], 20)); out = []
    def of(z): q = D[z]; s = g(D, .8)[z]; return np.array([q.mean(), f[z].std(), m[z].std(), (q < 12).mean(), np.percentile(s, 90), np.percentile(s, 25), s.std() / s.mean()])
    r = of(rest)
    for lo, hi in CUT: z = W & (w >= np.percentile(w[W], lo)) & (w < np.percentile(w[W], hi) + (hi == 100)); out.append(of(z) / r)
    # axis of the large vessels: ridges of w above the 95th centile
    h = [nd.gaussian_filter(Up, 2.5, order=o) for o in ((0, 2), (2, 0), (1, 1))]; root = np.sqrt(((h[0] - h[1]) / 2) ** 2 + h[2] ** 2); th = 0.5 * np.arctan2(2 * h[2], h[0] - h[1]); lam = h[0] * np.cos(th) ** 2 + 2 * h[2] * np.cos(th) * np.sin(th) + h[1] * np.sin(th) ** 2; other = h[0] + h[1] - lam; ac = np.where(lam < other, th, th + np.pi / 2)
    c = lambda k: nd.map_coordinates(w, [y + k * np.sin(ac), x + k * np.cos(ac)], order=1, mode="nearest"); axis = (w >= c(1)) & (w > c(-1)) & (np.minimum(lam, other) < 0) & (w > np.percentile(w[W], 95)) & W
    dist = nd.distance_transform_edt(~axis); prof = []
    for a, b in zip(DIST[:-1], DIST[1:]): z = W & (dist >= a) & (dist < b); prof.append(of(z) / r if z.sum() > 30 else np.full(7, np.nan)); prof[-1] = np.append(prof[-1], w[z].mean() / w[rest].mean() if z.sum() > 30 else np.nan)
    return np.array(out), np.array(prof)


if __name__ == "__main__":
    fam = {}
    with Pool(int(os.environ.get("JOBS", 3)), initializer=os.setsid) as pool:
        for a in sys.argv[1:]: n, _, p = a.partition("="); fam[n] = pool.map(one, [f for f in sorted(glob.glob(p)) if U.pair(f) and not any(k in f for k in LEAVE)], chunksize=2)
    cols = ["grey", "fine contrast", "middle contrast", "black share", "90th centile", "25th centile", "sd/mean"]
    for i, (lo, hi) in enumerate(CUT):
        print(f"where the upper picture (wide) is in its {lo}-{hi} %: over the rest")
        for j, c in enumerate(cols): print(f"  {c:16s}" + "".join(f"  {n} {np.nanmean([r[0][i, j] for r in v]):.3f} ({np.nanstd([r[0][i, j] for r in v], ddof=1):.3f})" for n, v in fam.items()))
    print("profile across the axis of large vessels, distance in 10 um:", list(zip(DIST[:-1], DIST[1:])))
    for j, c in enumerate(cols + ["upper (wide)"]):
        for n, v in fam.items(): print(f"  {c:16s}{n:8s}" + " ".join(f"{np.nanmean([r[1][k, j] for r in v]):6.2f}" for k in range(len(DIST) - 1)))
