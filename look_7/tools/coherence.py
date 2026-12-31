"""coherence.py NAME=PATTERN ... : how line-like the texture of deep pictures is at a small scale (outside 0.95 mm from the middle, without border and corner).
coherence R: (l1 - l2) / (l1 + l2) of the structure tensor (gradients under 1 px, gathered under a Gaussian of R px), its mean weighted by the energy; 1 = straight stripes, 0 = no direction.
turn R: mean of cos 2(angle between the direction at a place and that R px farther ALONG it), weighted likewise: 1 = goes straight on. Medians of the pictures, and their robust sd for the first family."""
import glob, sys, warnings; warnings.filterwarnings("ignore")
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
import os


def one(p):
    a = np.asarray(Image.open(p).convert("L"), float)[4:-4, 4:-4]; r, c = np.mgrid[:292, :292]; m = np.hypot(r - 145.5, c - 145.5) > 95; m[:34, :34] = False; m[:8] = m[-8:] = False; m[:, :8] = m[:, -8:] = False
    b = nd.gaussian_filter(a, 1.0); gy, gx = np.gradient(b); xx, yy, xy = gx * gx, gy * gy, gx * gy; o = {}
    for R in (1.5, 2, 3, 4, 6, 9):
        f = lambda v: nd.gaussian_filter(v, R)
        X, Y, Z = f(xx), f(yy), f(xy); e = X + Y; d = np.hypot(X - Y, 2 * Z); o[f"coherence {R}"] = (d[m].sum() / e[m].sum())
    X, Y, Z = (nd.gaussian_filter(v, 1.5) for v in (xx, yy, xy)); e = X + Y; th = 0.5 * np.arctan2(2 * Z, X - Y) + np.pi / 2; w = np.hypot(X - Y, 2 * Z); cs, sn = np.cos(2 * th) * w, np.sin(2 * th) * w  # th: along the line
    for R in (3, 5, 8, 12, 20):
        s = 0.0; n = 0.0
        for sign in (1, -1):
            q = [r + sign * R * np.sin(th), c + sign * R * np.cos(th)]; C, S_, W = (nd.map_coordinates(v, q, order=1, mode="nearest") for v in (cs, sn, w)); k = np.sqrt(w * np.maximum(W, 1e-9)); s += (((np.cos(2 * th) * C + np.sin(2 * th) * S_) / np.maximum(W, 1e-9)) * k)[m].sum(); n += k[m].sum()
        o[f"goes on {R * 10} um"] = s / n
    v = b[m]; o["skewness of the greys"] = ((v - v.mean()) ** 3).mean() / v.std() ** 3
    L = -(nd.gaussian_filter(a, 1.2, order=(0, 2)) + nd.gaussian_filter(a, 1.2, order=(2, 0))); hxx, hyy, hxy = (nd.gaussian_filter(a, 1.2, order=k) for k in ((0, 2), (2, 0), (1, 1))); t = np.hypot(hxx - hyy, 2 * hxy) / 2; l1 = (hxx + hyy) / 2 - t; l2 = (hxx + hyy) / 2 + t; ridge = np.maximum(-l1, 0)
    k = m & (ridge > np.percentile(ridge[m], 80)); o["ridge: across over along"] = np.median(np.abs(l2[k]) / np.abs(l1[k])); return o


if __name__ == "__main__":
    fam = {}
    with Pool(int(os.environ.get("JOBS", 3)), initializer=os.setsid) as pool:
        for a in sys.argv[1:]: n, p = a.split("=", 1); fam[n] = pool.map(one, [f for f in sorted(glob.glob(p)) if "good062" not in f])
    first = next(iter(fam)); names = list(fam[first][0]); M = {n: {k: np.array([q[k] for q in v]) for k in names} for n, v in fam.items()}; print(f"{'':28s}{'sd':>7s}" + "".join(f"{n + ' (' + str(len(v)) + ')':>16s}" for n, v in fam.items()))
    for k in names:
        x = M[first][k]; sd = (np.percentile(x, 75) - np.percentile(x, 25)) / 1.349; print(f"{k:28s}{sd:7.3f}" + "".join(f"{np.median(M[n][k]):9.3f}{(np.median(M[n][k]) - np.median(x)) / sd:+7.1f}" for n in fam))
