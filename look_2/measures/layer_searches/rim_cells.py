"""The dark cells about the vessel-free middle of superficial pictures: python rim_cells.py NAME=PICTURE ...
The middle is the largest dark place near the centre. In strips of 0.1 mm outside its edge: the dark cells (connected places below a height of the smoothed picture, whose centre lies in the strip): how many a mm of edge, their area (um2, mean over area), length over width, how far their long axis runs along the edge (cos 2a, by area), and how much of the strip they cover."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from skimage.measure import regionprops
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles")
from greys2 import at_the_tissue
G = lambda p: np.asarray(Image.open(p).convert("L")); REF = G("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/controls_19/terheyden.png"); UP = 3


def cells(raw, height=55, strips=(0, 100, 200, 300)):
    p = at_the_tissue(raw, REF).astype(float); big = nd.zoom(nd.gaussian_filter(p, 0.6), UP, order=3); um = 10.0 / UP; dark = big < height; lab, n = nd.label(dark); yy, xx = np.mgrid[: big.shape[0], : big.shape[1]]; c = big.shape[0] / 2
    size = nd.sum(dark, lab, np.arange(1, n + 1)); near = np.bincount(lab[(np.hypot(yy - c, xx - c) < 40 * UP) & dark], minlength=n + 1)[1:]; middle = lab == 1 + int(np.argmax(np.where(near > 0, size, 0))); middle = nd.binary_opening(middle, iterations=int(20 / um)); mid, k = nd.label(middle); s = nd.sum(middle, mid, np.arange(1, k + 1)); middle = nd.binary_fill_holes(nd.binary_dilation(mid == 1 + int(np.argmax(s)), iterations=int(10 / um)))
    away, at = nd.distance_transform_edt(~middle, return_indices=True); away = away * um; dark &= ~middle; lab, n = nd.label(dark); props = regionprops(lab); out = []
    for lo, hi in zip(strips[:-1], strips[1:]):
        area, aspect, along = [], [], []
        for q in props:
            y, x = q.centroid; i, j = int(y), int(x); d = away[i, j]
            if not lo <= d < hi or q.area * um**2 < 150:
                continue
            ty, tx = at[0][i, j] - y, at[1][i, j] - x; radial = np.arctan2(ty, tx); axis = np.pi / 2 - q.orientation if False else np.arctan2(np.cos(q.orientation), np.sin(q.orientation)); area.append(q.area * um**2); aspect.append(q.major_axis_length / max(q.minor_axis_length, 1.0)); along.append(-np.cos(2 * (axis - radial)))
        area, aspect, along = (np.array(v) for v in (area, aspect, along)); ring = ((away >= lo) & (away < hi) & ~middle); edge = ring.sum() * um**2 / (hi - lo) * 1e-3; w = area * (aspect - 1) / (aspect + 1); out += [len(area) / edge, (area**2).sum() / area.sum(), (aspect * area).sum() / area.sum(), (along * w).sum() / w.sum(), dark[ring].mean()]
    return out


def about_the_middle(pic):
    v = cells(pic); return [v[0], v[5], v[10], *(float(np.log(max(v[i], 100.0))) for i in (1, 6, 11)), v[2], v[7], v[12], v[3], v[8], v[13], v[4], v[9], v[14]]


if __name__ == "__main__":
    kinds = {}; print("strips 0-100, 100-200, 200-300 um outside the edge: cells a mm, area um2, length over width, along the edge, dark share")
    for g in sys.argv[1:]:
        n, path = g.split("=", 1); v = cells(G(path)); kinds.setdefault(n.split("_")[0], []).append(v); print(f"{n:14s}" + " | ".join(f"{v[5 * i]:5.1f} {v[5 * i + 1]:6.0f} {v[5 * i + 2]:4.2f} {v[5 * i + 3]:+5.2f} {v[5 * i + 4]:.2f}" for i in range(3)))
    for k, v in kinds.items():
        a, s = np.mean(v, 0), np.std(v, 0, ddof=1); print(f"MEAN {k:9s}" + " | ".join(f"{a[5 * i]:5.1f} {a[5 * i + 1]:6.0f} {a[5 * i + 2]:4.2f} {a[5 * i + 3]:+5.2f} {a[5 * i + 4]:.2f}" for i in range(3))); print(f"  sd {k:9s}" + " | ".join(f"{s[5 * i]:5.1f} {s[5 * i + 1]:6.0f} {s[5 * i + 2]:4.2f} {s[5 * i + 3]:5.2f} {s[5 * i + 4]:.2f}" for i in range(3)))
