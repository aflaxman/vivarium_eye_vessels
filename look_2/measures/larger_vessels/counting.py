"""Counts on the trace of the larger vessels (skeleton at 5 um a pixel)."""
import numpy as np
from scipy import ndimage as nd
UM = 5.0


def counted(s, way_at, m):
    """The numbers of larger.numbers and ways.ways on a skeleton; way_at gives the direction at pixels."""
    nb = nd.convolve(s.astype(int), np.ones((3, 3), int), mode="constant") * s - s; joint = s & (nb >= 3); _, joints = nd.label(joint, np.ones((3, 3))); ends = s & (nb == 1); yy, xx = np.nonzero(ends); inside = np.minimum(np.minimum(yy, xx), np.minimum(s.shape[0] - 1 - yy, s.shape[1] - 1 - xx)) > 8
    length = s.sum() * UM * 1.12 / 1000.0; holes = nd.label(~s)[1] - 1; cy, cx = nd.center_of_mass(m); ys, xs = np.nonzero(s); out, at, t = np.hypot(ys - cy, xs - cx) * UM, np.arctan2(ys - cy, xs - cx), way_at[ys, xs]; away = nd.distance_transform_edt(~m) * UM; dist = nd.distance_transform_edt(~s) * UM; d = dist[away > 100]; side = np.abs(np.cos(at)) > np.sqrt(0.5); v = [length / 9.0, inside.sum() / length, joints / length, holes, d.mean(), d.std() / d.mean()]
    for lo, hi in ((400, 900), (900, 1500)):
        for w in (side, ~side):
            k = w & (out > lo) & (out < hi); v += [float(np.cos(2 * t[k]).mean()), float(np.cos(2 * (t[k] - at[k])).mean()), int(k.sum()) * UM * 1.12 / 1000] if k.any() else [np.nan, np.nan, 0.0]
    return v


NAMES = ["mm a mm2", "ends a mm", "joints a mm", "closed", "way to one", "sd/mean"] + [f"{q} {w} {r}" for r in ("near", "far") for w in ("beside", "above") for q in ("cos2 way", "cos2 radius", "mm")]


def ways_of(s, sigma=6.0):
    """The direction of a skeleton at its pixels, over about 60 um: the longer axis of the pixels about it."""
    p = s.astype(float); yy, xx = np.mgrid[: s.shape[0], : s.shape[1]].astype(float); g = lambda q: nd.gaussian_filter(q, sigma); w = np.maximum(g(p), 1e-9); mx, my = g(p * xx) / w, g(p * yy) / w; cxx, cyy, cxy = g(p * xx * xx) / w - mx**2, g(p * yy * yy) / w - my**2, g(p * xx * yy) / w - mx * my; return 0.5 * np.arctan2(2 * cxy, cxx - cyy)


