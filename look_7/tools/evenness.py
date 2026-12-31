"""evenness.py NAME=PATTERN ... : how even is the outer field of a deep picture (beyond 1 mm from the middle, 60 um from the border)? Ridges: places where the second derivative across a line, under a Gaussian of 1.2 px, is a maximum across it
(no threshold but that it is a bright line); strength = that second derivative. Printed: quantiles of the strength of all ridges over its mean (dim and bright population), the same of the grey at the ridges and of the grey of the
valleys (dark lines), the spread of the strength taken as a mean along a ridge over about 50, 100 and 200 um, and of its mean over places of 150, 300 and 600 um. First family: its spread between pictures in brackets, the others in spreads."""
import glob, os, sys, warnings; warnings.filterwarnings("ignore")
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
S0 = float(os.environ.get("S0", 1.2)); yy, xx = np.mgrid[:300, :300] - 149.5; FAR = np.hypot(yy, xx) > 100; FAR[:6] = FAR[-6:] = False; FAR[:, :6] = FAR[:, -6:] = False


def ridges(a, s):
    g = lambda dy, dx: nd.gaussian_filter(a, s, order=(dy, dx)); hyy, hxx, hxy = g(2, 0), g(0, 2), g(1, 1); t = 0.5 * np.arctan2(2 * hxy, hxx - hyy)  # direction of one eigenvector
    c, d = np.cos(t), np.sin(t); l1 = hxx * c * c + 2 * hxy * c * d + hyy * d * d; l2 = hxx + hyy - l1; across = np.where(l1 < l2, t, t + np.pi / 2); lo = np.minimum(l1, l2); up = np.where(l1 > l2, t, t + np.pi / 2); hi = np.maximum(l1, l2); v = nd.gaussian_filter(a, s)
    def top(z, ang):
        cx, cy = np.cos(ang), np.sin(ang); r, q = np.mgrid[:a.shape[0], :a.shape[1]].astype(float); f = lambda k: nd.map_coordinates(z, [r + k * cy, q + k * cx], order=1, mode="nearest"); return (z > f(1)) & (z >= f(-1))
    return v, (lo < 0) & top(v, across), -lo, (hi > 0) & top(-v, up), hi


def one(p):
    a = np.asarray(Image.open(p).convert("L"), float); v, on, k, off, w = ridges(a, S0); m = on & FAR; o = {}; s = k[m]; g = v[m]; q = v[off & FAR]; mean = v[FAR].mean()
    for u in (5, 10, 25, 50, 75, 90, 95, 99): o[f"strength {u:2d} %"] = np.percentile(s, u) / s.mean()
    o["strength cv"] = s.std() / s.mean()
    for u in (5, 25, 50, 75, 95): o[f"grey of ridges {u:2d} %"] = np.percentile(g, u) / mean
    for u in (5, 25, 50, 75, 95): o[f"grey of valleys {u:2d} %"] = np.percentile(q, u) / mean
    o["ridge mm/mm2"] = m.sum() * 0.0112 / (FAR.sum() * 1e-4)
    lab, n = nd.label(on, np.ones((3, 3)))
    for um in (50, 100, 200):  # along the ridge: mean of the strengths of ridge pixels of the same piece within um/2 of the place (a disc cut by the piece)
        r = um / 20; o[f"along {um}"] = np.nan
        num, den = nd.gaussian_filter(np.where(on, k, 0.0), r / 2), nd.gaussian_filter(on.astype(float), r / 2); z = (num / np.maximum(den, 1e-9))[m]; o[f"along {um}"] = z.std() / z.mean()
    for um in (150, 300, 600):
        r = um / 40; num, den = nd.gaussian_filter(np.where(m, k, 0.0), r), nd.gaussian_filter(m.astype(float), r); z = (num / np.maximum(den, 1e-9))[FAR]; o[f"place {um}"] = z.std() / z.mean()
    for um in (150, 300, 600):  # density of the strong half of the ridges
        r = um / 40; strong = m & (k > np.median(s)); num, den = nd.gaussian_filter(strong.astype(float), r), nd.gaussian_filter(FAR.astype(float), r); z = (num / np.maximum(den, 1e-9))[FAR]; o[f"density {um}"] = z.std() / z.mean()
    return o


if __name__ == "__main__":
    fam = {}
    with Pool(int(os.environ.get("JOBS", 3)), initializer=os.setsid) as pool:
        for a in sys.argv[1:]: n, _, p = a.partition("="); fam[n] = pool.map(one, sorted(glob.glob(p)))
    first = next(iter(fam)); names = list(fam[first][0]); print(f"{'':24s}" + "".join(f"{n:>17s}" for n in fam) + "   pictures " + " ".join(str(len(v)) for v in fam.values()))
    for k in names:
        x = np.array([o[k] for o in fam[first]]); mu, sd = np.nanmean(x), np.nanstd(x, ddof=1); print(f"{k:24s}{mu:9.3f} ({sd:.3f})" + "".join(f"{np.nanmean([o[k] for o in v]):10.3f} {(np.nanmean([o[k] for o in v]) - mu) / sd:+5.1f} " for n, v in fam.items() if n != first))
