"""noise_xy.py NAME=FOLDER ... : what changes from one scan of an eye to the next, by the brightness of the place in the OTHER scan: its size and its likeness at lags along the row (x) and across the rows (y), and on the diagonals. "saved" = the five pairs; a folder has pk_EYE_{0,1}[_deep].png."""
import glob, os, sys
import numpy as np
from multiprocessing import Pool
from scipy import ndimage
sys.path[:0] = ["SCRATCH/tools_real"]
import repeats as P
S = "SCRATCH/real/aroma_open/"
LAGS = [(0, 0), (1, 0), (2, 0), (3, 0), (4, 0), (0, 1), (0, 2), (0, 3), (0, 4), (1, 1), (1, -1), (2, 1), (2, -1), (1, 2), (1, -2), (2, 2), (2, -2)]  # x, y
CLASSES = ["darkest 25 %", "25-50 %", "50-75 %", "75-90 %", "brightest 10 %", "dark middle"]


def one(files):
    u1, d1, u2, d2 = (P.load(f) for f in files)
    if files[0] == files[1]: dy = dx = np.zeros_like(d1); inside = np.ones(d1.shape, bool); b = d2; said = "still"
    else: dy, dx, inside, said = P.registered(u1, d1, u2, d2); b = P.warped(d2, dy, dx, 3)
    a = d1; n = a.shape[0]; yy, xx = np.mgrid[:n, :n]; g = ndimage.gaussian_filter(b, .8); ga = ndimage.gaussian_filter(a, .8); soft = ndimage.gaussian_filter((a + b) / 2, 5); low = soft < .52 * np.median(soft); lab, _ = ndimage.label(low); c = lab[140:160, 140:160]; k = np.bincount(c[c > 0]).argmax() if (c > 0).any() else 0
    mid = ndimage.binary_opening(lab == k, iterations=3) if k else np.zeros_like(low); far = ndimage.distance_transform_edt(~mid) > 10; core = ndimage.distance_transform_edt(mid) > 8; edge = (yy > 5) & (yy < n - 6) & (xx > 5) & (xx < n - 6); use = inside & far & edge; q = np.percentile(g[use], [25, 50, 75, 90]); out = []
    for c in range(6):
        sel = (use & (g >= ([-1, *q][c])) & (g < ([*q, 1e9][c]))) if c < 5 else (inside & core & edge)
        iy, ix = np.nonzero(sel); row = []
        if len(iy) < 200: out.append([[np.nan, np.nan]] * len(LAGS) + [[np.nan, np.nan]]); continue
        a0 = a[iy, ix]; b0 = b[iy, ix]
        for x, y in LAGS:
            aa = ab = 0
            for s in (1, -1): p = a[iy + s * y, ix + s * x]; r = b[iy + s * y, ix + s * x]; aa += np.mean(a0 * p) - a0.mean() * p.mean(); ab += np.mean(a0 * r) - a0.mean() * r.mean()
            row.append([aa / 2, ab / 2])
        out.append(row + [[a0.mean(), b0.mean()]])
    return np.array(out, float), said


def main():
    pairs = {}
    for k in sys.argv[1:]:
        n, f = k.split("=", 1) if "=" in k else (k, None)
        if n == "saved": pairs[n] = [[S + x + t for x in p for t in ("_superficial.png", "_deep.png")] for p in (("good062", "good020"), ("good074", "good031"), ("good077", "good036"), ("good053", "good010"), ("good068", "good025"))]; pairs[n] += [[p[2], p[3], p[0], p[1]] for p in pairs[n]]
        else:
            eyes = sorted({os.path.basename(x).split("_")[1] for x in glob.glob(f + "/pk_*_1_deep.png")})[:int(os.environ.get("MOST", 8))]
            up = lambda e, s: f"{f}/pk_{e}_{s}.png" if os.path.exists(f"{f}/pk_{e}_{s}.png") else f"{f}/pk_{e}_{s}_deep.png"
            pairs[n] = [[up(e, s) if t == 0 else f"{f}/pk_{e}_{s}_deep.png" for s in o for t in (0, 1)] for e in eyes for o in ((0, 1), (1, 0))]
            pairs[n] = [[x[1], x[1], x[3], x[3]] if x[0] == x[1] else x for x in pairs[n]]
    with Pool(int(os.environ.get("JOBS", 4)), initializer=os.setsid) as pool: got = {n: pool.map(one, p, chunksize=1) for n, p in pairs.items()}
    np.savez("/dev/shm/d/fit/noise_xy.npz", **{n: np.array([x[0] for x in g]) for n, g in got.items()}); print("likeness of what changes at lags x1 x2 x3 | y1 y2 y3 | (1,1) (1,-1) (2,1) (1,2) (2,2); size = sd of what changes; mean grey")
    for c, name in enumerate(CLASSES):
        print(name)
        for n, g in got.items():
            o = np.array([x[0] for x in g])[:, c]; N = o[:, :-1, 0] - o[:, :-1, 1]; r = N / N[:, :1]; m, s = np.nanmean(r, 0), np.nanstd(r, 0) ; at = lambda *ls: " ".join(f"{m[LAGS.index(l)]:5.2f}" for l in ls)
            print(f"   {n:8s} {at((1, 0), (2, 0), (3, 0))} | {at((0, 1), (0, 2), (0, 3))} | {at((1, 1), (1, -1), (2, 1), (1, 2), (2, 2))} | size {np.nanmean(np.sqrt(np.maximum(N[:, 0], 0))):5.1f} mean {np.nanmean(o[:, -1, 0]):5.1f} (sd of x1 {s[1]:.2f}, y1 {s[5]:.2f}) | own sd {np.nanmean(np.sqrt(o[:, 0, 0])):5.1f}")


if __name__ == "__main__": main()
