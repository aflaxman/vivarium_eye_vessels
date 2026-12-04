"""Centre-line length per area and mean stroke width of binary vessel labels.

Usage: python3 -I label_length.py FIELD_MM DIR [DIR ...]

For every label image: Zhang-Suen thinning; skeleton length = orthogonal links * 1 + diagonal links
* sqrt(2) (a diagonal link is counted only where it is not short-cut by an orthogonal path), in
pixels; converted with pixel size = FIELD_MM / image width. Mean width = label area / skeleton
length. Chain-code lengths overestimate the true length of a digital curve by a few per cent.
"""
import os
import sys

import numpy as np
from PIL import Image


def thin(mask: np.ndarray) -> np.ndarray:
    img = mask.astype(np.uint8).copy()
    changed = True
    while changed:
        changed = False
        for step in (0, 1):
            p = np.pad(img, 1)
            p2, p3, p4 = p[:-2, 1:-1], p[:-2, 2:], p[1:-1, 2:]
            p5, p6, p7 = p[2:, 2:], p[2:, 1:-1], p[2:, :-2]
            p8, p9 = p[1:-1, :-2], p[:-2, :-2]
            neighbours = p2 + p3 + p4 + p5 + p6 + p7 + p8 + p9
            seq = [p2, p3, p4, p5, p6, p7, p8, p9, p2]
            transitions = sum(((seq[i] == 0) & (seq[i + 1] == 1)).astype(np.uint8) for i in range(8))
            if step == 0:
                cond = (p2 * p4 * p6 == 0) & (p4 * p6 * p8 == 0)
            else:
                cond = (p2 * p4 * p8 == 0) & (p2 * p6 * p8 == 0)
            remove = (img == 1) & (neighbours >= 2) & (neighbours <= 6) & (transitions == 1) & cond
            if remove.any():
                img[remove] = 0
                changed = True
    return img.astype(bool)


def skeleton_length(skel: np.ndarray) -> float:
    s = skel
    orth = (s[:, :-1] & s[:, 1:]).sum() + (s[:-1, :] & s[1:, :]).sum()
    d1 = s[:-1, :-1] & s[1:, 1:] & ~s[:-1, 1:] & ~s[1:, :-1]
    d2 = s[:-1, 1:] & s[1:, :-1] & ~s[:-1, :-1] & ~s[1:, 1:]
    return float(orth + np.sqrt(2.0) * (d1.sum() + d2.sum()))


def main() -> None:
    field_mm = float(sys.argv[1])
    dens, widths, fracs = [], [], []
    for folder in sys.argv[2:]:
        for name in sorted(os.listdir(folder)):
            if not name.lower().endswith((".png", ".bmp", ".tif")):
                continue
            img = np.array(Image.open(os.path.join(folder, name)))
            if img.ndim == 3:
                img = img[..., :3].max(axis=2)
            mask = img > (img.max() / 2.0)
            px_mm = field_mm / mask.shape[1]
            length_mm = skeleton_length(thin(mask)) * px_mm
            area_mm2 = mask.sum() * px_mm**2
            field_area = mask.size * px_mm**2
            dens.append(length_mm / field_area)
            widths.append(1000.0 * area_mm2 / max(length_mm, 1e-9))
            fracs.append(mask.mean())
    d, w, f = np.array(dens), np.array(widths), np.array(fracs)
    print(f"n {len(d)}; field {field_mm} mm; label fraction {f.mean():.4f}")
    print(f"  centre-line length per area: mean {d.mean():.2f} mm/mm^2  sd {d.std(ddof=1):.2f}  min {d.min():.2f}  max {d.max():.2f}")
    print(f"  mean stroke width (area/length): mean {w.mean():.1f} um  sd {w.std(ddof=1):.1f}  min {w.min():.1f}  max {w.max():.1f}")


if __name__ == "__main__":
    main()
