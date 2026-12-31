"""spectrum2.py REAL_PATTERN NAME=PATTERN ... : mean log power of a picture by frequency along x (columns, the scan line) and along y (rows), of 64 x 64 windows outside the dark middle, each divided by its own variance; prints for every version the difference from the real ones in units of the spread between real eyes, and in dB."""
import glob, os, re, sys, warnings
import numpy as np
from PIL import Image
from scipy import ndimage as nd
warnings.filterwarnings("ignore")
eye = lambda f: int(re.findall(r"(\d{3})", os.path.basename(f))[0]); W = 64; h = np.hanning(W); H = np.outer(h, h); E = np.array([0, 2, 4, 7, 11, 16, 22, 28, 33])
def one(f):
    a = np.asarray(Image.open(f).convert("L"), float); o = []
    for i in range(4, 300 - W, 26):
        for j in range(4, 300 - W, 26):
            if np.hypot(i + W / 2 - 150, j + W / 2 - 150) < 95: continue
            w = a[i:i + W, j:j + W]; w = (w - w.mean()) * H; p = np.abs(np.fft.fft2(w)) ** 2; o.append(p / p.sum())
    p = np.mean(o, axis=0); q = np.zeros((W // 2 + 1, W // 2 + 1)); n = np.zeros_like(q)
    for u in range(W):
        for v in range(W): i, j = min(u, W - u), min(v, W - v); q[i, j] += p[u, v]; n[i, j] += 1
    q /= n; B = np.array([[q[E[i]:E[i + 1], E[j]:E[j + 1]].mean() for j in range(8)] for i in range(8)]); return 10 * np.log10(B)
real = [one(f) for f in sorted(glob.glob(sys.argv[1])) if eye(f) != 62]; m = np.median(real, axis=0); s = (np.percentile(real, 75, axis=0) - np.percentile(real, 25, axis=0)) / 1.349; c = [f"{(E[j] + E[j + 1] - 1) / 2 / W:.2f}" for j in range(8)]
print("rows: frequency along y, columns: along x, cycles a pixel of 10 um;", len(real), "real")
print("real, dB\n        " + "".join(f"{v:>7s}" for v in c)); [print(f"{c[i]:>8s}" + "".join(f"{v:7.1f}" for v in m[i])) for i in range(8)]
for arg in sys.argv[2:]:
    name, p = arg.split("=", 1); F = sorted(glob.glob(p)); d = np.median([one(f) for f in F], axis=0) - m
    print(f"{name}, {len(F)} pictures: difference, dB (in robust SD)\n        " + "".join(f"{v:>13s}" for v in c)); [print(f"{c[i]:>8s}" + "".join(f"{d[i, j]:+6.1f} ({d[i, j] / s[i, j]:+4.1f})" for j in range(8))) for i in range(8)]
