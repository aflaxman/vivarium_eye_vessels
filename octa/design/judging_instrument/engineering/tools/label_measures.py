"""Three numbers of a vessel label, by one definition for public labels and prototype labels.

    fraction          share of the pixels that are labelled
    length_mm_per_mm2 length of the label's centre line per area: the label itself where it is a
                      one-pixel line, else its skeleton (scikit-image skeletonize); steps between
                      4-neighbours count 1 pixel, diagonal steps sqrt(2)
    width_px          labelled area over that length (the mean stroke width), in pixels
    width_edt_px      median over skeleton pixels of 2 x (distance to the background) - 1: the
                      local stroke width, not pulled up by junctions and blobs

Known bias, the same on both sides: a skeleton on a pixel grid is up to 8 % long (staircases).
"""
from __future__ import annotations

import numpy as np
from scipy import ndimage as ndi
from skimage.morphology import skeletonize


def line_length_px(lines: np.ndarray) -> float:
    """Length of one-pixel lines in pixels (steps between 8-neighbours)."""
    lines = np.asarray(lines, bool)
    straight = (lines[:, 1:] & lines[:, :-1]).sum() + (lines[1:, :] & lines[:-1, :]).sum()
    down_right = lines[1:, 1:] & lines[:-1, :-1] & ~lines[1:, :-1] & ~lines[:-1, 1:]
    down_left = lines[1:, :-1] & lines[:-1, 1:] & ~lines[1:, 1:] & ~lines[:-1, :-1]
    return float(straight + np.sqrt(2.0) * (down_right.sum() + down_left.sum()))


def measure(mask: np.ndarray, um: float, lines: bool = False, valid: np.ndarray | None = None) -> dict:
    """lines: the mask is already a one-pixel centre line (no skeleton is taken)."""
    mask = np.asarray(mask, bool)
    if valid is not None:
        mask = mask & valid
    area_px = float(mask.size if valid is None else valid.sum())
    skeleton = mask if lines else skeletonize(mask)
    length = line_length_px(skeleton)
    out = {
        "fraction": float(mask.sum() / area_px),
        "length_mm_per_mm2": float(length * um / 1000.0 / (area_px * (um / 1000.0) ** 2)),
        "width_px": float(mask.sum() / length) if length > 0 else float("nan"),
    }
    if not lines and mask.any():
        distance = ndi.distance_transform_edt(mask)
        out["width_edt_px"] = float(np.median(2.0 * distance[skeleton] - 1.0)) if skeleton.any() else float("nan")
    return out


def summary(rows: list[dict]) -> dict:
    """Median and quartiles over pictures of every number."""
    keys = sorted({k for r in rows for k in r})
    out = {"n": len(rows)}
    for k in keys:
        v = np.array([r[k] for r in rows if k in r and np.isfinite(r[k])], float)
        if len(v):
            out[k] = {"median": float(np.median(v)), "q1": float(np.percentile(v, 25)), "q3": float(np.percentile(v, 75)), "min": float(v.min()), "max": float(v.max())}
    return out
