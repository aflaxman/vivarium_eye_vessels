"""bias.py NAME=GLOB ... : is there one direction in a deep picture (of the raster), or one about the dark middle? Mean of cos 2(angle) and sin 2(angle) of the lines (1: all run along a row), and of cos 2(angle to the ray from the middle) by distance from the rim (1: all run to the middle, -1: all run round it)."""
import glob, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from skimage.measure import label


def measure(p):
    im = np.asarray(Image.open(p).convert("L")).astype(float)
    valid = np.ones(im.shape, bool); valid[:36, :36] = False
    s = nd.gaussian_filter(im, 6); yy, xx = np.mgrid[:300, :300]; mid = np.hypot(yy - 149.5, xx - 149.5) < 60
    lo, hi = np.percentile(s[mid], 5), np.median(s[np.hypot(yy - 149.5, xx - 149.5) > 90])
    dark = s < (lo + hi) / 2; lab = label(dark); ids = lab[mid]; ids = ids[ids > 0]
    dark = nd.binary_fill_holes(lab == np.bincount(ids).argmax()); dark = nd.binary_opening(dark, iterations=5); lab = label(dark); dark = lab == np.bincount(lab[lab > 0]).argmax()
    d = nd.distance_transform_edt(~dark) * 0.01; body = (d > 0.05) & valid
    f = nd.gaussian_filter(im, 0.8); gy, gx = np.gradient(f)
    J = [nd.gaussian_filter(q, 1.5) for q in (gx * gx, gy * gy, gx * gy)]
    z = -((J[0] - J[1]) + 2j * J[2])  # along the line, not across it
    a = np.abs(z); u = z / np.maximum(a, 1e-9); w = np.sqrt(a) * body
    r = {"along_rows": (w * u.real).sum() / w.sum(), "diagonal": (w * u.imag).sum() / w.sum()}
    # direction of steepest way from the rim, from a smooth distance
    ds = nd.gaussian_filter(np.where(dark, -nd.distance_transform_edt(dark) * 0.01, d), 8); py, px = np.gradient(ds); ray = (px + 1j * py) / np.maximum(np.hypot(px, py), 1e-9); c = (u * np.conj(ray ** 2)).real
    for lo_, hi_ in ((0.0, 0.05), (0.05, 0.1), (0.1, 0.2), (0.2, 0.35), (0.35, 0.5), (0.5, 0.8), (0.8, 1.5)):
        q = (d > lo_) & (d <= hi_) & valid; ww = np.sqrt(a)[q]; r[f"to_the_rim_{lo_}"] = (ww * c[q]).sum() / ww.sum()
    return r


sets = []
for a in sys.argv[1:]:
    n, g = a.split("="); files = sorted(q for h in g.split(",") for q in glob.glob(h)); sets.append((n, [measure(p) for p in files]))
print(f"{'':18s}" + "".join(f"{n[:9]:>10s}" for n, _ in sets))
for k in sets[0][1][0]: print(f"{k:18s}" + "".join(f"{np.median([q[k] for q in v]):10.3f}" for _, v in sets))
for n, v in sets[4:7]: print(n, "each:", " | ".join(" ".join(f"{q[k]:.2f}" for k in list(q)[2:6]) for q in v))
