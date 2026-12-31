"""spectrum.py NAME=PATTERN[:KEYS] ... : mean power spectrum of saved scans (300 x 300 pixels of 10 um; outside the dark middle's box nothing is cut away: the whole picture with a Hann window), as shares of the whole power over 0.1 cycles a pixel, in a coarse table of |fx| (along the scan line) by |fy| (from line to line); the first named is the yardstick, of the others the ratio to it is printed."""
import glob, sys, numpy as np
from PIL import Image
E = np.array([0, .01, .05, .1, .15, .2, .25, .3, .35, .4, .45, .5001]); fam = {}
def spec(p):
    a = np.asarray(Image.open(p).convert("L"), float); a = a - a.mean(); w = np.hanning(300)[:, None] * np.hanning(300)[None]; s = np.abs(np.fft.fft2(a * w)) ** 2; fy, fx = np.abs(np.fft.fftfreq(300))[:, None] * np.ones(300), np.ones((300, 1)) * np.abs(np.fft.fftfreq(300)); f = np.hypot(fx, fy); s = s / s[f > .02].sum(); h = lambda v: np.histogram2d(fy.ravel(), fx.ravel(), bins=[E, E], weights=v.ravel())[0]
    return h(s) / h(np.ones_like(s))
for a in sys.argv[1:]:
    n, rest = a.split("=", 1); pat, _, keys = rest.partition(":"); ps = [pat.replace("*", k) for k in keys.split(",")] if keys else sorted(glob.glob(pat)); fam[n] = np.mean([spec(p) for p in ps], 0)
first = next(iter(fam)); print("rows |fy| (line to line), columns |fx| (along the line); lower edges", " ".join(f"{v:.2f}" for v in E[:-1]))
for n, t in fam.items():
    print(n, "log10 of the mean power a cell" if n == first else "ratio to " + first)
    for i in range(len(E) - 1): print(f"  {E[i]:.2f} " + " ".join(f"{(np.log10(v) if n == first else v / r):6.2f}" for v, r in zip(t[i], fam[first][i])))
