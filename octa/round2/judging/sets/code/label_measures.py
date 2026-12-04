"""What a label marks: one code for the real training labels and for the labels of the sets.

    mask_measures(mask)    a label of pixels (all, large, thick): pixel fraction, length of its skeleton
                           (mm per mm2), stroke width = area over skeleton length (px), and the share of
                           the skeleton that is locally 1 to 2, 3 to 4, 5 and more pixels wide
    line_measures(lines)   a label of one-pixel lines (thin): pixel fraction, length (mm per mm2)

Lengths are counted as the pilot and the measuring judge count them: a step to one of the four
neighbours is 1 pixel, a diagonal step sqrt(2), and a diagonal step is not counted where two straight
steps already join the pixels. Pixel size 3000 / 304 um on both sides.
"""

from __future__ import annotations

import numpy as np
from scipy import ndimage as ndi
from skimage.morphology import skeletonize

UM = 3000.0 / 304.0


def length_px(lines: np.ndarray) -> float:
    s = np.asarray(lines, dtype=bool)
    straight = (s[:, 1:] & s[:, :-1]).sum() + (s[1:, :] & s[:-1, :]).sum()
    diagonal = (s[1:, 1:] & s[:-1, :-1] & ~s[1:, :-1] & ~s[:-1, 1:]).sum() + (s[1:, :-1] & s[:-1, 1:] & ~s[1:, 1:] & ~s[:-1, :-1]).sum()
    return float(straight + np.sqrt(2.0) * diagonal)


def per_area(length: float, pixels: int, um: float = UM) -> float:
    """mm of line per mm2 of picture."""
    return float(length / pixels / (um / 1000.0)) if pixels else float("nan")


def mask_measures(mask: np.ndarray, valid: np.ndarray | None = None, um: float = UM) -> dict:
    mask = np.asarray(mask, dtype=bool)
    valid = np.ones(mask.shape, bool) if valid is None else valid
    mask = mask & valid
    n = int(valid.sum())
    skeleton = skeletonize(mask) if mask.any() else mask
    length = length_px(skeleton)
    out = dict(fraction=float(mask.sum() / n), skeleton_mm_per_mm2=per_area(length, n, um), width_px=float(mask.sum() / length) if length > 0 else float("nan"))
    if skeleton.any():
        local = 2.0 * ndi.distance_transform_edt(mask)[skeleton] - 1.0  # exact for strokes of odd width, one pixel low for even ones (the pilot's measure)
        out.update(share_1_to_2_px=float((local < 2.5).mean()), share_3_to_4_px=float(((local >= 2.5) & (local < 4.5)).mean()), share_5_px_or_more=float((local >= 4.5).mean()),
                   local_width_p50=float(np.percentile(local, 50)), local_width_p90=float(np.percentile(local, 90)))
        opened = ndi.binary_opening(mask, structure=np.ones((3, 3), bool))
        out["area_kept_by_3x3_opening"] = float(opened.sum() / mask.sum())
    return out


def line_measures(lines: np.ndarray, valid: np.ndarray | None = None, um: float = UM) -> dict:
    lines = np.asarray(lines, dtype=bool)
    valid = np.ones(lines.shape, bool) if valid is None else valid
    lines = lines & valid
    n = int(valid.sum())
    return dict(fraction=float(lines.sum() / n), length_mm_per_mm2=per_area(length_px(lines), n, um))


def grown(lines: np.ndarray) -> np.ndarray:
    """Centre lines grown by one pixel, as the harness grows the ROSE-1 deep label (3 x 3)."""
    return ndi.binary_dilation(lines, structure=np.ones((3, 3), bool))


def largest_free_disc_px(mask: np.ndarray) -> float:
    """Radius of the largest disc without label inside a picture (the pilot's way to tell a region that
    holds the avascular zone from one beside it)."""
    return float(ndi.distance_transform_edt(~np.pad(np.asarray(mask, dtype=bool), 1, constant_values=True)).max())


def summary(rows: list[dict]) -> dict:
    """Mean, SD between pictures, and the number of pictures, per key."""
    out: dict = {"n": len(rows)}
    keys = sorted({k for r in rows for k in r})
    for k in keys:
        values = np.array([r[k] for r in rows if k in r and r[k] is not None and np.isfinite(r[k])], dtype=float)
        if values.size:
            out[k] = dict(mean=float(values.mean()), sd=float(values.std()), min=float(values.min()), max=float(values.max()), n=int(values.size))
    return out


def tiles_91(picture: np.ndarray) -> dict:
    """The five regions of 91 x 91 px that the set of Giarratano et al. cuts from a 3 mm scan, about the
    middle of a picture of 304 px: one on the fovea and four that share a row or a column of pixels with it."""
    h, w = picture.shape
    r0, c0 = (h - 91) // 2, (w - 91) // 2
    step = 90
    places = {"fovea": (r0, c0), "superior": (r0 - step, c0), "inferior": (r0 + step, c0), "left": (r0, c0 - step), "right": (r0, c0 + step)}
    return {name: picture[r : r + 91, k : k + 91] for name, (r, k) in places.items()}
