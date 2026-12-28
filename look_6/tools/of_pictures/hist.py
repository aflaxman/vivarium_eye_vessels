"""hist.py NAME=GLOB ... : the greys far from the dark middle (0.5 mm and more), over their mean: quantiles of single pixels, of the picture under blurs of 10, 20, 40 and 80 um, and the power in bands of wavelength (um) over the whole."""
import glob, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from shape import zone
Q = (1, 5, 10, 25, 50, 75, 90, 95, 99)
BANDS = ((20, 30), (30, 40), (40, 55), (55, 75), (75, 100), (100, 150), (150, 250), (250, 500), (500, 1000))


def measure(p):
    im = np.asarray(Image.open(p).convert("L")).astype(float); valid = np.ones(im.shape, bool); valid[:36, :36] = False
    d = nd.distance_transform_edt(~zone(im)) * 0.01; far = (d > 0.5) & valid; m = im[far].mean(); r = {}
    for b in (0.0, 1.0, 2.0, 4.0, 8.0):
        v = (nd.gaussian_filter(im, b) if b else im)[far] / m
        for q in Q: r[f"blur {int(b * 10):2d} um p{q}"] = np.percentile(v, q)
    w = np.where(far, im / m - 1, 0.0); h = np.hanning(300); F = np.abs(np.fft.fftshift(np.fft.fft2(w))) ** 2
    f = np.hypot(*np.meshgrid(*[np.fft.fftshift(np.fft.fftfreq(300, 0.01))] * 2)); tot = F[(f > 1) & (f < 50)].sum()
    for lo, hi in BANDS: r[f"power {lo}-{hi} um"] = F[(f > 1000 / hi) & (f <= 1000 / lo)].sum() / tot
    return r


sets = []
for a in sys.argv[1:]:
    n, g = a.split("="); files = sorted(q for h in g.split(",") for q in glob.glob(h)); sets.append((n, [measure(p) for p in files]))
print(f"{'':20s}" + "".join(f"{n[:9]:>10s}" for n, _ in sets) + "    sd of the first")
for k in sets[0][1][0]: print(f"{k:20s}" + "".join(f"{np.mean([q[k] for q in v]):10.3f}" for _, v in sets) + f"{np.std([q[k] for q in sets[0][1]], ddof=1):10.3f}")
