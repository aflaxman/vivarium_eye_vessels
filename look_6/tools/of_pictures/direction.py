"""direction.py NAME=PICTURE[,PICTURE] ... : how the contrast at the finest wavelengths is shared among the directions of the lines (first the upright lines, then turned by 22.5 degrees each, the fifth the level ones), over its mean, in the outer field, the ring and the dark middle; and the share of the wavelengths."""
import sys, os; sys.argv_ = sys.argv; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, texture as T
from PIL import Image
from scipy import ndimage as nd
from scipy.stats import norm, rankdata


def of(p):
    im = np.asarray(Image.open(p).convert("L")).astype(float); n = im.shape[0]; m = T.middle(im); d = nd.distance_transform_edt(~m) * 3.0 / n; inner = nd.distance_transform_edt(m) * 3.0 / n; edge = np.zeros_like(m); edge[8:-8, 8:-8] = True
    if "singer" in p: edge[:60, :60] = False
    B = T.bank(n); r = {}
    for name, q in (("outer", (d > 0.45) & edge), ("ring", (d > 0) & (d <= 0.45) & edge), ("middle", inner > 0.1)):
        w = d > 0 if name != "middle" else inner > 0.05; z = np.zeros_like(im); z[w] = norm.ppf((rankdata(im[w] + 1e-6 * np.random.default_rng(3).normal(size=w.sum())) - 0.5) / w.sum()); F = np.fft.fft2(z)
        E = np.array([[(np.abs(np.fft.ifft2(F * B[i, k]))[q] ** 2).mean() for k in range(T.K)] for i in range(len(T.WAVES))]); r[name] = E
    return r


sets = [(a.split("=")[0], [of(p) for p in a.split("=")[1].split(",")]) for a in sys.argv_[1:]]
for zone in ("outer", "ring", "middle"):
    print(f"\n{zone}: share of the wavelengths " + " ".join(f"{w * 10:5.0f}" for w in T.WAVES))
    for name, s in sets: e = np.array([x[zone].sum(1) / x[zone].sum() for x in s]); print(f"  {name:26s}" + " ".join(f"{v:5.3f}" for v in e.mean(0)) + "   sd " + " ".join(f"{v:5.3f}" for v in (e.std(0, ddof=1) if len(s) > 1 else e[0] * 0)))
    for i in range(4):
        print(f" {T.WAVES[i] * 10:3.0f} um by direction (upright ... level ...)")
        for name, s in sets: e = np.array([x[zone][i] / x[zone][i].mean() for x in s]); print(f"  {name:26s}" + " ".join(f"{v:5.2f}" for v in e.mean(0)) + "   sd " + " ".join(f"{v:5.2f}" for v in (e.std(0, ddof=1) if len(s) > 1 else e[0] * 0)))
