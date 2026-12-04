"""Independent measurements on the public synthetic labels (1216 x 1216) of the OCTA-seg repository.

Usage: python3 -I kreitner_labels.py LABEL_DIR N [FIELD_MM]

For the first N labels (sorted by name): fraction of vessel pixels; vessel-free centre by
(a) flood fill of the background from the image centre (4-connected),
(b) the same after closing gaps: flood fill restricted to background pixels farther than G pixels
    from any vessel (erosion of the background by a square of half-width G), then grown back by G,
(c) the largest vessel-free disc whose centre lies within 0.3 mm of the image centre.
"""
import os
import sys
from collections import deque

import numpy as np
from PIL import Image


def flood(mask_free: np.ndarray, seed: tuple[int, int]) -> np.ndarray:
    h, w = mask_free.shape
    out = np.zeros_like(mask_free, dtype=bool)
    if not mask_free[seed]:
        return out
    queue = deque([seed])
    out[seed] = True
    while queue:
        y, x = queue.popleft()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            yy, xx = y + dy, x + dx
            if 0 <= yy < h and 0 <= xx < w and mask_free[yy, xx] and not out[yy, xx]:
                out[yy, xx] = True
                queue.append((yy, xx))
    return out


def box_min(a: np.ndarray, g: int) -> np.ndarray:
    """Erosion of a boolean array by a (2g+1) square (separable)."""
    if g == 0:
        return a.copy()
    out = a.copy()
    for shift in range(1, g + 1):
        out[shift:, :] &= a[:-shift, :]
        out[:-shift, :] &= a[shift:, :]
    b = out.copy()
    for shift in range(1, g + 1):
        out[:, shift:] &= b[:, :-shift]
        out[:, :-shift] &= b[:, shift:]
    return out


def box_max(a: np.ndarray, g: int) -> np.ndarray:
    return ~box_min(~a, g)


def largest_disc(vessel: np.ndarray, px_mm: float, search_mm: float = 0.3, step: int = 4) -> float:
    """Radius (mm) of the largest vessel-free disc centred within search_mm of the image centre."""
    h, w = vessel.shape
    cy, cx = h // 2, w // 2
    win = int(round(1.0 / px_mm))  # vessels within 1 mm of the centre are enough
    y0, y1, x0, x1 = max(0, cy - win), min(h, cy + win), max(0, cx - win), min(w, cx + win)
    vy, vx = np.nonzero(vessel[y0:y1, x0:x1])
    vy = (vy + y0).astype(np.float32)
    vx = (vx + x0).astype(np.float32)
    s = int(round(search_mm / px_mm))
    best = 0.0
    centres = [
        (yy, xx)
        for yy in range(cy - s, cy + s + 1, step)
        for xx in range(cx - s, cx + s + 1, step)
        if (yy - cy) ** 2 + (xx - cx) ** 2 <= s * s and not vessel[yy, xx]
    ]
    for start in range(0, len(centres), 256):
        chunk = np.array(centres[start : start + 256], dtype=np.float32)
        d2 = (chunk[:, 0:1] - vy[None, :]) ** 2 + (chunk[:, 1:2] - vx[None, :]) ** 2
        best = max(best, float(np.sqrt(d2.min(axis=1)).max()))
    return best * px_mm


def main() -> None:
    label_dir, n = sys.argv[1], int(sys.argv[2])
    field_mm = float(sys.argv[3]) if len(sys.argv) > 3 else 3.0
    names = sorted(x for x in os.listdir(label_dir) if x.endswith(".png"))[:n]
    res: dict[str, list[float]] = {}
    for name in names:
        img = np.array(Image.open(os.path.join(label_dir, name)))
        if img.ndim == 3:
            img = img[..., 0]
        levels = np.unique(img)
        vessel = img > (img.max() / 2.0)
        h, w = vessel.shape
        px_mm = field_mm / w
        seed = (h // 2, w // 2)
        res.setdefault("n_grey_levels", []).append(len(levels))
        res.setdefault("size_px", []).append(w)
        res.setdefault("vessel_fraction", []).append(vessel.mean())
        res.setdefault("vessel_fraction_gt0", []).append((img > 0).mean())
        free = ~vessel
        region = flood(free, seed)
        res.setdefault("flood_area_mm2", []).append(region.sum() * px_mm**2)
        for g in (2, 4, 6):
            eroded = box_min(free, g)
            reg = flood(eroded, seed)
            if reg.any():
                reg = box_max(reg, g) & free
            res.setdefault(f"flood_area_gap{2 * g}px_mm2", []).append(reg.sum() * px_mm**2)
        res.setdefault("largest_disc_diam_mm", []).append(2 * largest_disc(vessel, px_mm))
        vy, vx = np.nonzero(vessel)
        dcen = np.sqrt((vy - seed[0]) ** 2 + (vx - seed[1]) ** 2).min() * px_mm
        res.setdefault("centre_to_nearest_vessel_mm", []).append(dcen)
    print("labels:", len(names))
    for key, vals in res.items():
        v = np.array(vals, dtype=float)
        line = f"{key:28s} mean {v.mean():.4f}  sd {v.std(ddof=1):.4f}  min {v.min():.4f}  max {v.max():.4f}"
        if key.endswith("mm2"):
            d = 2 * np.sqrt(v / np.pi)
            line += f"   eq.diam mean {d.mean():.3f} sd {d.std(ddof=1):.3f}"
        print(line)


if __name__ == "__main__":
    main()
