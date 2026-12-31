"""power_ratio.py SAVED_PATTERN NAME=PATTERN ... : the mean power of deep pictures by frequency along (fx) and across (fy) the rows, in cells of 0.05 per pixel, as the logarithm (base 2) of version over saved scans, every picture over its own total first; below it the standard error of the mean of the saved ones. Both signs of fx apart (a skewed blur shows as a difference)."""
import glob, os, sys
import numpy as np
from PIL import Image
AGAIN = ("good062", "good074", "good077", "good053", "good068")
def spec(f):
    a = np.asarray(Image.open(f).convert("L"), float); w = np.hanning(300); w = np.outer(w, w); a = (a - (a * w).sum() / w.sum()) * w; P = np.abs(np.fft.fft2(a)) ** 2; fy, fx = np.meshgrid(np.fft.fftfreq(300), np.fft.fftfreq(300), indexing="ij"); u, v = np.minimum((np.abs(fy) / .05).astype(int), 9), np.minimum((np.abs(fx) / .05).astype(int), 9); s = np.sign(fx * fy); out = np.zeros((2, 10, 10))
    for k, m in enumerate((s >= 0, s <= 0)): out[k] = np.bincount((u * 10 + v)[m], P[m], 100).reshape(10, 10) / np.bincount((u * 10 + v)[m], minlength=100).reshape(10, 10)
    return np.log2(out / P.sum())
def fam(p): return np.array([spec(f) for f in sorted(glob.glob(p)) if not any(k in f for k in AGAIN)])
R = fam(sys.argv[1]); np.set_printoptions(precision=2, suppress=True, linewidth=170); print("saved: log2 power (mean of both signs), rows fy, columns fx"); print(R.mean((0, 1))); print("standard error of the mean"); print((R.mean(1).std(0) / np.sqrt(len(R))).round(3)); print("saved: + less - diagonal"); print((R[:, 0] - R[:, 1]).mean(0))
for a in sys.argv[2:]:
    n, p = a.split("=", 1); M = fam(p); print(f"\n{n} {len(M)}: log2 of its power over that of saved scans"); print(M.mean((0, 1)) - R.mean((0, 1)))
