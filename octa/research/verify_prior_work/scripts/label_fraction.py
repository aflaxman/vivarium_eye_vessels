"""Fraction of label pixels marked as vessel, per image, for every image file in a directory.

Usage: python3 -I label_fraction.py DIR [--thick]

Prints n, image sizes, grey levels, mean, SD (n-1), min, max of the fraction of pixels above half of
the image maximum. With --thick also prints, per image set, the mean width of the labelled
structures estimated as area / skeleton-free proxy: 2 * area / perimeter (pixels), where the
perimeter is the number of vessel-background 4-neighbour edges.
"""
import os
import sys

import numpy as np
from PIL import Image


def main() -> None:
    folder = sys.argv[1]
    thick = "--thick" in sys.argv[2:]
    names = sorted(
        n for n in os.listdir(folder) if n.lower().endswith((".png", ".bmp", ".tif", ".tiff", ".jpg"))
    )
    fracs, sizes, levels, widths = [], set(), set(), []
    for name in names:
        img = np.array(Image.open(os.path.join(folder, name)))
        if img.ndim == 3:
            img = img[..., :3].max(axis=2)
        sizes.add(img.shape)
        levels.add(len(np.unique(img)))
        if img.max() == 0:
            vessel = np.zeros(img.shape, dtype=bool)
        else:
            vessel = img > (img.max() / 2.0)
        fracs.append(vessel.mean())
        if thick:
            edges = (vessel[1:, :] != vessel[:-1, :]).sum() + (vessel[:, 1:] != vessel[:, :-1]).sum()
            widths.append(2.0 * vessel.sum() / max(edges, 1))
    f = np.array(fracs)
    print(f"{folder}")
    print(f"  n {len(f)}  sizes {sorted(sizes)}  grey-level counts {sorted(levels)}")
    print(f"  fraction mean {f.mean():.4f}  sd {f.std(ddof=1):.4f}  min {f.min():.4f}  max {f.max():.4f}")
    if thick:
        w = np.array(widths)
        print(f"  2*area/perimeter (px) mean {w.mean():.2f}  sd {w.std(ddof=1):.2f}")


if __name__ == "__main__":
    main()
