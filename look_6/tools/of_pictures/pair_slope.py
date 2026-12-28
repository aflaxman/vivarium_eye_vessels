"""pair_slope.py NAME=UPFOLDER,DEEPFOLDER ... : how the fine structure of the deep picture goes with that of the superficial one of the same scan
(slope of the one on the other and their correlation, between two blurs of 6 and 15 um), by the distance outside the rim of the deep dark middle; the published pairs first."""
import glob, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage
S = os.path.dirname(os.path.abspath(__file__)) + "/../../"


def rim(a):
    s = a.shape[0]; mm = s / 3.0; g = ndimage.gaussian_filter(a, 0.045 * mm); yy, xx = np.mgrid[:s, :s]
    big = ndimage.gaussian_filter(a, 0.15 * mm); near = np.hypot(yy - s / 2, xx - s / 2) < 0.6 * mm
    cy, cx = np.unravel_index(np.argmin(np.where(near, big, 1e9)), g.shape); far = np.hypot(yy - cy, xx - cx)
    level = 0.5 * np.median(g[(far > 0.7 * mm) & (far < 1.1 * mm)]); lab, _ = ndimage.label(g < level); mid = lab == lab[cy, cx]
    mid = ndimage.binary_fill_holes(mid & (far < 1.0 * mm)); return ndimage.distance_transform_edt(~mid) / mm, mid


def one(up, deep):
    u, d = (np.asarray(Image.open(p).convert("L"), float) for p in (up, deep)); mm = d.shape[0] / 3.0
    if u.shape != d.shape: u = np.asarray(Image.open(up).convert("L").resize(d.shape[::-1], Image.BICUBIC), float)
    off, mid = rim(d); fine = lambda a: ndimage.gaussian_filter(a, 0.006 * mm) - ndimage.gaussian_filter(a, 0.015 * mm)
    fu, fd = fine(u), fine(d); s = d.shape[0]; yy, xx = np.mgrid[:s, :s]; label = (yy < 0.36 * mm) & (xx < 0.36 * mm)
    out = []
    for lo, hi in ((0.0, 0.1), (0.1, 0.3), (0.3, 0.6), (0.6, 3.0)):
        z = (off > lo) & (off <= hi) & ~mid & ~label; a, b = fu[z] - fu[z].mean(), fd[z] - fd[z].mean()
        out += [(a * b).sum() / (a * a).sum(), (a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum())]
    return out


def line(name, rows):
    r = np.array(rows); print(f"{name:12s}", " ".join(f"{m:6.2f} ({lo:5.2f} {hi:5.2f})" for m, lo, hi in zip(r.mean(0), r.min(0), r.max(0))))


print(" " * 12, "slope and correlation at 0 to 0.1, 0.1 to 0.3, 0.3 to 0.6, beyond 0.6 mm outside the rim: mean (least, greatest)")
line("published", [one(f"{S}real/up/{n}.png", f"{S}real/deep/{n}.png") for n in ("sacconi", "singer", "terheyden", "zheng")])
for arg in sys.argv[1:]:
    name, folder = arg.split("=", 1)
    line(name, [one(p.replace("_deep.png", ".png"), p) for p in sorted(glob.glob(folder + "/pk_???_deep.png"))])
