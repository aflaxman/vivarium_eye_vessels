"""The outline of the vessel-free middle and the threads beside it: python outline.py NAME=PICTURE ...
Outline (height 55 of the smoothed picture, opened with 20 um, closed with 10): share of its convex hull, length over that of its hull, corners a mm (places where the outline of 30 um smoothing turns by more than 60 degrees within 60 um).
Threads (ridges above height 100) in 0-150 and 150-300 um outside: length (mm a mm2), junctions a mm of thread, ends a mm, mean length of a piece between ends and junctions (um)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy import ndimage as nd
from skimage.measure import find_contours, regionprops
from skimage.morphology import convex_hull_image, skeletonize
from rim_cells import G, REF, UP, at_the_tissue


def middle_of(p):
    big = nd.zoom(nd.gaussian_filter(p, 0.6), UP, order=3); um = 10.0 / UP; dark = big < 55; lab, n = nd.label(dark); yy, xx = np.mgrid[: big.shape[0], : big.shape[1]]; c = big.shape[0] / 2
    size = nd.sum(dark, lab, np.arange(1, n + 1)); near = np.bincount(lab[(np.hypot(yy - c, xx - c) < 40 * UP) & dark], minlength=n + 1)[1:]; m = lab == 1 + int(np.argmax(np.where(near > 0, size, 0))); m = nd.binary_opening(m, iterations=int(20 / um)); mid, k = nd.label(m); s = nd.sum(m, mid, np.arange(1, k + 1)); return nd.binary_fill_holes(nd.binary_dilation(mid == 1 + int(np.argmax(s)), iterations=int(10 / um))), big, um


def outline(raw):
    p = at_the_tissue(raw, REF).astype(float); m, big, um = middle_of(p); hull = convex_hull_image(m); c = max(find_contours(m.astype(float), 0.5), key=len) * um
    step = np.hypot(*np.diff(c, axis=0).T); s = np.concatenate([[0], np.cumsum(step)]); n = int(s[-1] / 5); q = np.column_stack([np.interp(np.arange(n) * s[-1] / n, s, c[:, i]) for i in (0, 1)]); sm = nd.gaussian_filter1d(q, 15.0 / 5, axis=0, mode="wrap"); d = np.roll(sm, -1, 0) - sm; way = np.hypot(*d.T).sum()
    h = max(find_contours(hull.astype(float), 0.5), key=len) * um; hs = np.column_stack([nd.gaussian_filter1d(h[:, i], 6, mode="wrap") for i in (0, 1)]); hull_way = np.hypot(*(np.roll(hs, -1, 0) - hs).T).sum()
    a = np.unwrap(np.arctan2(d[:, 1], d[:, 0])); a2 = np.concatenate([a, a[:14] + (a[-1] - a[0] + (a[1] - a[0]))]); turn = np.abs(a2[12 : 12 + n] - a2[:n])[: n - 1]; big_turn = turn > np.deg2rad(60); lab, k = nd.label(big_turn)
    out = [m.sum() / hull.sum(), way / hull_way, k / (way / 1000), float(np.sqrt(np.mean(turn**2)))]
    away = nd.distance_transform_edt(~m) * um; ridge = skeletonize(big > 100); nb = nd.convolve(ridge.astype(int), np.ones((3, 3), int), mode="constant") - 1
    for lo, hi in ((0, 150), (150, 300)):
        ring = (away > lo) & (away <= hi); r = ridge & ring; length = r.sum() * um * 1.12 / 1000; joint = ridge & (nb >= 3); jl, j = nd.label(joint & ring, np.ones((3, 3))); ends = (ridge & (nb == 1) & ring).sum(); pieces, k2 = nd.label(ridge & ~nd.binary_dilation(joint, np.ones((3, 3))), np.ones((3, 3))); of = np.unique(pieces[r & (pieces > 0)]); size = np.bincount(pieces.ravel())[of] * um * 1.12 if len(of) else np.array([np.nan]); out += [length / (ring.sum() * um**2 / 1e6), j / length, ends / length, float((size**2).sum() / size.sum())]
    return out


if __name__ == "__main__":
    kinds = {}; print("outline: share of hull, length over hull, corners a mm, rms turn in 60 um | 0-150 um: mm a mm2, junctions a mm, ends a mm, piece um | 150-300 um")
    for g in sys.argv[1:]:
        n, path = g.split("=", 1); v = outline(G(path)); kinds.setdefault(n.split("_")[0], []).append(v); print(f"{n:14s} {v[0]:.3f} {v[1]:.3f} {v[2]:5.2f} {v[3]:.2f} | " + " | ".join(f"{v[4 + 4 * i]:5.1f} {v[5 + 4 * i]:5.2f} {v[6 + 4 * i]:5.2f} {v[7 + 4 * i]:5.0f}" for i in (0, 1)))
    for k, v in kinds.items():
        a, s = np.mean(v, 0), np.std(v, 0, ddof=1)
        for w, name in ((a, "MEAN"), (s, "sd")):
            print(f"{name:5s}{k:9s} {w[0]:.3f} {w[1]:.3f} {w[2]:5.2f} {w[3]:.2f} | " + " | ".join(f"{w[4 + 4 * i]:5.1f} {w[5 + 4 * i]:5.2f} {w[6 + 4 * i]:5.2f} {w[7 + 4 * i]:5.0f}" for i in (0, 1)))
