"""The larger vessels of a picture (300 x 300, 10 um a px) as a skeleton, and how they run: python larger.py NAME=PICTURE ... [--show OUT.png]"""
import sys
from pathlib import Path
L = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"
sys.path.insert(0, L)
import numpy as np
from scipy import ndimage as nd
from scipy.signal import fftconvolve
from skimage.morphology import skeletonize
from skimage.filters import apply_hysteresis_threshold
from rim_cells import G, REF, at_the_tissue
from outline import middle_of
UP, UM = 2, 5.0
ANGLES = np.arange(24) * np.pi / 24


def kernel(angle, wide=8.0, flank=26.0, long=45.0):
    n = int(3 * long / UM); yy, xx = np.mgrid[-n : n + 1, -n : n + 1] * UM; u, v = xx * np.cos(angle) + yy * np.sin(angle), -xx * np.sin(angle) + yy * np.cos(angle)
    e = np.exp(-0.5 * (u / long) ** 2); a, b = e * np.exp(-0.5 * (v / wide) ** 2), e * np.exp(-0.5 * (v / flank) ** 2); return a / a.sum() - b / b.sum()


WIDTHS = ((7.0, 24.0, 45.0), (12.0, 38.0, 50.0), (20.0, 60.0, 60.0))
KERNELS = [[kernel(a, *w) for a in ANGLES] for w in WIDTHS]


def response(p):
    big = nd.zoom(p, UP, order=3); q = np.pad(big, 40, mode="reflect"); r = np.stack([[fftconvolve(q, k, mode="same")[40:-40, 40:-40] for k in of] for of in KERNELS]).max(0); return big, r.max(0), ANGLES[r.argmax(0)]


def pruned(s, least_um):
    s = s.copy()
    for _ in range(3):
        nb = nd.convolve(s.astype(int), np.ones((3, 3), int), mode="constant") * s - s; joint = s & (nb >= 3); fat = nd.binary_dilation(joint, np.ones((3, 3))); lab, n = nd.label(s & ~fat, np.ones((3, 3))); ends = s & (nb == 1)
        if not n: return s
        size = np.bincount(lab.ravel(), minlength=n + 1) * UM * 1.12; has_end = np.zeros(n + 1, bool); has_end[np.unique(lab[ends])] = True; meets = np.zeros(n + 1, bool); meets[np.unique(lab[nd.binary_dilation(fat, np.ones((3, 3)))])] = True
        yy, xx = np.nonzero(ends); edge = (np.minimum(np.minimum(yy, xx), np.minimum(s.shape[0] - 1 - yy, s.shape[1] - 1 - xx)) < 3); at_edge = np.zeros(n + 1, bool); at_edge[lab[yy[edge], xx[edge]]] = True
        gone = has_end & meets & (size < least_um) & ~at_edge; gone[0] = False
        if not gone.any(): break
        s = skeletonize(s & ~gone[lab])
    lab, n = nd.label(s, np.ones((3, 3))); size = np.bincount(lab.ravel()) * UM * 1.12; keep = size >= 250; keep[0] = False; return keep[lab]


def larger(raw, high=0.27, low=0.17, least=100.0):
    p = at_the_tissue(raw, REF).astype(float) / 255.0; big, r, way = response(p); mask = apply_hysteresis_threshold(r, low, high); return p, big, r, way, pruned(skeletonize(mask), least)


def numbers(raw, **more):
    p, big, r, way, s = larger(raw, **more); m, _, _ = middle_of(at_the_tissue(raw, REF).astype(float)); m = nd.zoom(m.astype(float), s.shape[0] / m.shape[0], order=1) > 0.5; away = nd.distance_transform_edt(~m) * UM
    nb = nd.convolve(s.astype(int), np.ones((3, 3), int), mode="constant") * s - s; joint = s & (nb >= 3); _, joints = nd.label(joint, np.ones((3, 3))); ends = s & (nb == 1); yy, xx = np.nonzero(ends); inside = np.minimum(np.minimum(yy, xx), np.minimum(s.shape[0] - 1 - yy, s.shape[1] - 1 - xx)) > 8; free = int(inside.sum())
    length = s.sum() * UM * 1.12 / 1000.0; lab, parts = nd.label(s, np.ones((3, 3))); holes = nd.label(~s)[1] - 1  # closed regions, those cut by the border counted too
    cy, cx = nd.center_of_mass(m); ys, xs = np.nonzero(s); out = np.hypot(ys - cy, xs - cx) * UM; radial = np.arctan2(ys - cy, xs - cx); c = np.cos(way[ys, xs] - radial) ** 2; near, far = (out > 400) & (out < 900), (out >= 900) & (out < 1500)
    dist = nd.distance_transform_edt(~s) * UM; field = away > 100; d = dist[field]; ey, ex = yy[inside], xx[inside]; end_away = away[ey, ex]
    return {"mm a mm2": length / 9.0, "free ends a mm": free / length, "joints a mm": joints / length, "closed": holes, "radial 0.4-0.9": float(c[near].mean()) if near.any() else np.nan, "radial 0.9-1.5": float(c[far].mean()) if far.any() else np.nan,
            "mean way to one": float(d.mean()), "sd/mean": float(d.std() / d.mean()), "ends within 0.25 of middle": float(np.mean(end_away < 250)) if len(end_away) else np.nan, "0.25 mm ring mm a mm2": float(s[(away > 0) & (away < 250)].sum() * UM * 1.12 / 1000 / (((away > 0) & (away < 250)).sum() * UM**2 / 1e6))}


if __name__ == "__main__":
    args = sys.argv[1:]; show = None
    if "--show" in args: i = args.index("--show"); show = args[i + 1]; del args[i : i + 2]
    kinds, tiles = {}, []
    for a in args:
        n, f = a.split("=", 1); raw = G(f); v = numbers(raw); kinds.setdefault(n.split("_")[0], []).append(list(v.values()))
        if len(kinds) == 1 and len(kinds[n.split("_")[0]]) == 1: print(" " * 14, " | ".join(v))
        print(f"{n:14s} " + " ".join(f"{q:8.2f}" for q in v.values()))
        if show:
            p, big, r, way, s = larger(raw); rgb = np.repeat((big.clip(0, 1) * 150)[..., None], 3, 2); fat = nd.binary_dilation(s); rgb[fat] = [255, 80, 40]; tiles.append(rgb.astype(np.uint8))
    for k, v in kinds.items():
        print(f"MEAN {k:9s} " + " ".join(f"{q:8.2f}" for q in np.nanmean(v, 0))); print(f"sd   {k:9s} " + " ".join(f"{q:8.2f}" for q in np.nanstd(v, 0, ddof=1)))
    if show:
        from PIL import Image
        cols = 4; rows = (len(tiles) + cols - 1) // cols; h = tiles[0].shape[0]; sheet = np.full((rows * (h + 8), cols * (h + 8), 3), 255, np.uint8)
        for i, t in enumerate(tiles): y, x = divmod(i, cols); sheet[y * (h + 8) : y * (h + 8) + h, x * (h + 8) : x * (h + 8) + h] = t
        Image.fromarray(sheet).save(show)
