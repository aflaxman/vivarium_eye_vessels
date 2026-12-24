"""The fine net of superficial pictures, away from wide vessels and the dark middle: how long its lines hold together and how they end. Greys brought to one distribution; ridges of the picture smoothed by 0.7 px.
python net_pieces.py NAME=PICTURE ...   For heights 60, 90, 120, 150: mm of middle line per mm2, median and 90th percentile length of its connected pieces (um), free ends per mm, meeting points per mm"""
import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles")
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from skimage.morphology import skeletonize
from greys2 import at_the_tissue
G = lambda p: np.asarray(Image.open(p).convert("L")); REF = G("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/controls_19/terheyden.png"); K = np.ones((3, 3))


def where(p):
    """The net: not within 40 um of a wide vessel, nor within 0.55 mm of the middle, nor under the letter."""
    s = nd.gaussian_filter(p.astype(float), 1.6); wide = nd.binary_opening(s > 150, iterations=1); lab, n = nd.label(wide, K); size = nd.sum(wide, lab, np.arange(1, n + 1)); wide = np.isin(lab, 1 + np.flatnonzero(size > 60)); yy, xx = np.mgrid[: p.shape[0], : p.shape[1]]
    return (nd.distance_transform_edt(~wide) > 4) & (np.hypot(yy - 150, xx - 150) > 55) & ~((yy < 40) & (xx < 40)) & (yy > 3) & (xx > 3) & (yy < 296) & (xx < 296)


def pieces(raw):
    p = at_the_tissue(raw, REF); ok = where(p); area = ok.sum() * 1e-4; s = nd.gaussian_filter(p.astype(float), 0.7); out = []
    for h in (60, 90, 120, 150):
        line = skeletonize(s > h) & ok; around = nd.convolve(line.astype(int), K, mode="constant") - 1; lab, n = nd.label(line, K); size = nd.sum(line, lab, np.arange(1, n + 1)) * 11.2; size = size[size > 15]; mm = size.sum() * 1e-3; ends = (line & (around == 1)).sum(); meet = (line & (around >= 3)).sum(); order = np.sort(size)[::-1]; half = order[np.searchsorted(np.cumsum(order), 0.5 * order.sum())]; out += [mm / area, float(half), float(ends / mm), float(meet / mm)]
    return out + [ok.mean()]


if __name__ == "__main__":
    np.set_printoptions(linewidth=220, suppress=True); print("name          over 60: mm/mm2, half of it in pieces above (um), ends a mm, meetings a mm | 90 | 120 | 150 | share of the picture"); kinds = {}
    for g in sys.argv[1:]:
        n, path = g.split("=", 1); v = pieces(G(path)); kinds.setdefault(n.split("_")[0], []).append(v); print(f"{n:14s}" + " | ".join(f"{v[4 * i]:5.1f} {v[4 * i + 1]:5.0f} {v[4 * i + 2]:4.1f} {v[4 * i + 3]:4.1f}" for i in range(4)) + f" | {v[16]:.2f}")
    for k, v in kinds.items():
        a = np.mean(v, 0); print(f"MEAN {k:9s}" + " | ".join(f"{a[4 * i]:5.1f} {a[4 * i + 1]:5.0f} {a[4 * i + 2]:4.1f} {a[4 * i + 3]:4.1f}" for i in range(4)))
