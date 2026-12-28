"""zone_of of proto/look/measures/belt.py, word for word (the dark centre that supply.py uses)."""
import numpy as np
from scipy import ndimage


def zone_of(raw: np.ndarray) -> np.ndarray:
    """The dark centre: the connected dark place that holds the darkest spot, holes filled."""
    v = raw.astype(float)
    soft = ndimage.gaussian_filter(v, 6.0)
    h, w = raw.shape
    yy, xx = np.mgrid[:h, :w]
    near = np.hypot(yy - h / 2, xx - w / 2) < 50 if max(h, w) == 300 else np.ones((h, w), bool)
    i, j = np.unravel_index(np.where(near, soft, np.inf).argmin(), soft.shape)
    dark = ndimage.gaussian_filter(v, 1.0) < soft[i, j] + 0.45 * (np.median(soft) - soft[i, j])
    dark = ndimage.binary_opening(dark, iterations=3)
    label, _ = ndimage.label(dark)
    if not label[i, j]:
        raise SystemExit("no dark centre found")
    return ndimage.binary_fill_holes(label == label[i, j])
