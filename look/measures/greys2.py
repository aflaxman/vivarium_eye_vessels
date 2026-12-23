"""Greys brought to those of a reference outside the dark middle, so that the size of an eye's dark
middle does not darken or lighten its tissue."""

from __future__ import annotations

import numpy as np
from scipy import ndimage

AWAY = 45  # pixels of 10 um about the darkest place that are left out


def outside(picture: np.ndarray) -> np.ndarray:
    soft = ndimage.gaussian_filter(picture.astype(float), 14.0)
    h, w = picture.shape
    yy, xx = np.mgrid[:h, :w]
    near = np.hypot(yy - h / 2, xx - w / 2) < AWAY if max(h, w) == 300 else np.ones((h, w), dtype=bool)
    i, j = np.unravel_index(np.where(near, soft, np.inf).argmin(), soft.shape)
    return np.hypot(yy - i, xx - j) >= AWAY


def at_the_tissue(picture: np.ndarray, of: np.ndarray) -> np.ndarray:
    counts = np.bincount(picture[outside(picture)].ravel(), minlength=256).astype(float)
    share = (np.cumsum(counts) - 0.5 * counts) / counts.sum()
    ordered = np.sort(of[outside(of)].ravel()).astype(float)
    level = np.interp(share * (len(ordered) - 1), np.arange(len(ordered)), ordered)
    return np.clip(np.rint(level), 0, 255).astype(np.uint8)[picture]
