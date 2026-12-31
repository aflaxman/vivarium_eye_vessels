"""one_sided.py NAME=PATTERN ... : is a picture the same read from either side? For lags along rows, along columns and along both diagonals the skewness of the increments I(x + d) - I(x) outside 1 mm about the middle: 0 where a picture
has no preferred side. Mean over the pictures of a family, the standard error of the mean, and the share of the pictures above 0."""
import glob, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
LAGS = (1, 2, 4, 8, 16, 32); WAYS = {"row ->": (0, 1), "column v": (1, 0), "diag \\": (1, 1), "diag /": (-1, 1)}
yy, xx = np.mgrid[:300, :300] - 149.5; FAR = np.hypot(yy, xx) > 100; FAR[:4] = FAR[-4:] = False; FAR[:, :4] = FAR[:, -4:] = False


def one(f):
    a = np.asarray(Image.open(f).convert("L"), float); a = a - ndi.gaussian_filter(a, 25); out = []
    for dy, dx in WAYS.values():
        for l in LAGS:
            b = np.roll(a, (-dy * l, -dx * l), (0, 1)); ok = FAR & np.roll(FAR, (-dy * l, -dx * l), (0, 1))
            ok[:, 300 - l:] &= dx <= 0; ok[:, :l] &= dx >= 0
            if dy: ok[300 - l:] &= dy < 0; ok[:l] &= dy > 0
            d = (b - a)[ok]; out.append((d ** 3).mean() / (d ** 2).mean() ** 1.5)
    return out


fam = {}
for arg in sys.argv[1:]: n, _, p = arg.partition("="); fam[n] = np.array([one(f) for f in sorted(glob.glob(p))])
for i, (w, l) in enumerate((w, l) for w in WAYS for l in LAGS):
    print(f"{w:9s} lag {l:2d} px  " + "   ".join(f"{n} {v[:, i].mean():+.4f} +- {v[:, i].std(ddof=1) / len(v) ** .5:.4f} ({(v[:, i] > 0).mean():.2f})" for n, v in fam.items()))
