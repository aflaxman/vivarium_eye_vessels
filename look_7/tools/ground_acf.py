"""ground_acf.py NAME=PATTERN ... : the likeness of the grey of the ground (deep pictures, 100 um and more inside the outline of the dark middle, greys above 60 cut) with itself at lags of 0 to 8 pixels along a row (x) and across rows (y); and the share of the variance that is left in means of blocks of 7 x 7. Mean over the scans."""
import glob, os, sys
S = "SCRATCH"; sys.path.insert(0, S + "/tools_real")
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
import shape
LO, HI = map(float, os.environ.get("IN", "100,900").split(",")); AGAIN = ("good062", "good074", "good077", "good053", "good068"); N = 9
def one(f):
    d = np.minimum(np.asarray(Image.open(f).convert("L"), float), 60); k, _ = shape.ridges(nd.gaussian_filter(nd.zoom(d, shape.UP, order=3, mode="nearest"), 0.6)); m = shape.middle_of(k)
    q = (nd.distance_transform_edt(m))[::shape.UP, ::shape.UP] * shape.UM; g = (q > LO) & (q <= HI)
    if g.sum() < 800: return None
    v = np.where(g, d - d[g].mean(), 0.0); a = np.zeros((N, N))
    for i in range(N):
        for j in range(N):
            w = g[i:, j:] & g[:g.shape[0] - i, :g.shape[1] - j]; a[i, j] = (v[i:, j:] * v[:v.shape[0] - i, :v.shape[1] - j])[w].mean()
    a /= a[0, 0]; full = nd.uniform_filter(g.astype(float), 7) > .999; b = nd.uniform_filter(v, 7); c = nd.uniform_filter(v, (1, 25)); fr = nd.uniform_filter(g.astype(float), (1, 25)) > .999; return a, b[full].var() / v[g].var() * 49, (c[fr].var() / v[g].var() * 25 if fr.sum() > 50 else np.nan)
if __name__ == "__main__":
    with Pool(4, initializer=os.setsid) as pool:
        for s in sys.argv[1:]:
            n, p = s.split("=", 1); r = [x for x in pool.map(one, [f for f in sorted(glob.glob(p)) if not any(g in f for g in AGAIN)], chunksize=2) if x]; a = np.mean([x[0] for x in r], 0); print(f"{n} {len(r)}: 49 x variance of block means {np.median([x[1] for x in r]):.2f}, 25 x variance of means of 25 along a row {np.nanmedian([x[2] for x in r]):.2f}")
            for i in range(N): print("  y", i, " ".join(f"{v:+.3f}" for v in a[i]))
