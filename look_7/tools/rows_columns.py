"""rows_columns.py NAME=PATTERN ... : the autocorrelation of deep pictures along the rows (fast axis) and along the columns, by band and by distance, outside 0.95 mm from the middle; means of the pictures and the sd of the first family."""
import glob, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
y, x = np.mgrid[:300, :300]; R = np.hypot(x - 149.5, y - 149.5) * .01; W = ((R > .95) & (x > 4) & (x < 295) & (y > 4) & (y < 295)).astype(float)
BANDS = [(0, 1.0), (.7, 1.4), (1.4, 2.8), (2.8, 5.6), (5.6, 11.2), (11.2, 22.4)]; LAGS = (1, 2, 3, 4, 6, 8, 12, 16)
def one(p):
    a = np.asarray(Image.open(p).convert("L"), float); out = []
    for s, t in BANDS:
        b = (nd.gaussian_filter(a, s, mode="nearest") if s else a) - nd.gaussian_filter(a, t, mode="nearest"); b = b - (b * W).sum() / W.sum(); v = (b * b * W).sum() / W.sum()
        for ax in (1, 0):
            for l in LAGS: w = W * np.roll(W, l, ax); out.append((b * np.roll(b, l, ax) * w).sum() / w.sum() / v)
    return out
names = [f"band {s}-{t}, {w} {l}" for s, t in BANDS for w in ("along a row", "along a column") for l in LAGS]; fam = {}
for a in sys.argv[1:]: n, _, p = a.partition("="); fam[n] = np.array([one(f) for f in sorted(glob.glob(p))]); print(n, len(fam[n]))
F = next(iter(fam)); sd = fam[F].std(0, ddof=1); m = {n: v.mean(0) for n, v in fam.items()}
k = 0
for s, t in BANDS:
    print(f"band {s} to {t} px; distances {LAGS}")
    for w in ("row", "column"):
        for n in fam: print(f"   {w:7s}{n:8s}" + " ".join(f"{q:7.3f}" for q in m[n][k:k + len(LAGS)]) + ("" if n == F else "   z " + " ".join(f"{q:5.1f}" for q in ((m[n] - m[F]) / sd)[k:k + len(LAGS)])))
        k += len(LAGS)
