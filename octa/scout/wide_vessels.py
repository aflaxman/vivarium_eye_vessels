"""Scout: how wide are the widest vessels of a 3 x 3 mm superficial slab, real against rendered?
The same rule on every picture: smooth, mask at half the plateau grey (95th percentile), then on
circles about the fovea the width of each vessel run is twice the distance transform at its middle."""

from __future__ import annotations

import glob
import json
import sys

import numpy as np
from PIL import Image
from scipy import ndimage


def measure(path: str, side_mm: float = 3.0) -> dict:
    image = np.asarray(Image.open(path).convert("L"), dtype=float)
    size = image.shape[0]
    um_per_px = 1000.0 * side_mm / size
    smooth = ndimage.gaussian_filter(image, 1.0)
    plateau = np.percentile(smooth, 95)
    mask = smooth > 0.5 * plateau
    distance = ndimage.distance_transform_edt(mask)
    heavy = ndimage.gaussian_filter(image, size / 25.0)
    lo, hi = int(0.3 * size), int(0.7 * size)
    row, col = np.unravel_index(np.argmin(heavy[lo:hi, lo:hi]), (hi - lo, hi - lo))
    centre = (row + lo, col + lo)
    out = {"um_per_px": um_per_px, "mask_fraction": float(mask.mean()), "median_grey": float(np.median(image)),
           "plateau_grey": float(plateau)}
    for radius_mm in (0.75, 1.0, 1.25):
        radius = radius_mm * 1000.0 / um_per_px
        angles = np.arange(0, 2 * np.pi, 0.5 / radius)
        rows = np.round(centre[0] + radius * np.sin(angles)).astype(int)
        cols = np.round(centre[1] + radius * np.cos(angles)).astype(int)
        inside = (rows >= 0) & (rows < size) & (cols >= 0) & (cols < size)
        on = np.zeros(len(angles), bool)
        on[inside] = mask[rows[inside], cols[inside]]
        width = np.zeros(len(angles))
        width[inside] = 2.0 * distance[rows[inside], cols[inside]] * um_per_px
        labels, count = ndimage.label(on)
        widths = sorted((float(width[labels == k].max()) for k in range(1, count + 1)), reverse=True)
        covered = float(inside.mean())
        out[f"r{radius_mm}"] = {
            "covered": covered,
            "top3_mean_um": float(np.mean(widths[:3])) if len(widths) >= 3 else None,
            "max_um": widths[0] if widths else None,
            "n_over_30um": int(sum(w >= 30 for w in widths)),
            "n_over_45um": int(sum(w >= 45 for w in widths)),
            "n_runs": count,
        }
    return out


def summarise(name: str, paths: list[str]) -> dict:
    rows = [measure(p) for p in paths]
    summary = {"name": name, "n": len(rows)}
    for key in ("mask_fraction", "median_grey", "plateau_grey"):
        values = np.array([r[key] for r in rows])
        summary[key] = [round(float(np.median(values)), 3), round(float(np.percentile(values, 25)), 3),
                        round(float(np.percentile(values, 75)), 3)]
    for ring in ("r0.75", "r1.0", "r1.25"):
        for key in ("top3_mean_um", "max_um", "n_over_30um", "n_over_45um", "n_runs"):
            values = np.array([r[ring][key] for r in rows if r[ring][key] is not None], dtype=float)
            summary[f"{ring}_{key}"] = [round(float(np.median(values)), 1), round(float(np.percentile(values, 25)), 1),
                                        round(float(np.percentile(values, 75)), 1)]
    return summary


if __name__ == "__main__":
    groups = json.loads(sys.argv[1])
    for name, pattern in groups.items():
        paths = sorted(glob.glob(pattern, recursive=True))
        if not paths:
            print(json.dumps({"name": name, "n": 0}))
            continue
        print(json.dumps(summarise(name, paths)))
