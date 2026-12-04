"""Guess for each OCTA-CVD image whether the scan is centred on the macula or on the optic disc.

usage: octa_cvd_scan_type.py DATASET_DIR OUT.csv [--limit=N]

Two features:
  wide   - 99.5th percentile of the superficial slab after a 9x9 px grey opening: only vessels wider
           than about 9 px (120 um at 13.4 um/px) stay bright, and those exist around the disc.
  hole   - darkest 48x48 px window of the 'Choriocapillaris' slab inside the central 60 % of the image,
           divided by the slab's median: the nerve head has no choriocapillaris and shows as a dark hole.
A scan is called 'disc' when hole < 0.45 or (wide >= 90 and hole < 0.62); otherwise 'macula' when
wide < 90; otherwise 'unclear' (mostly scans without angiographic contrast). The thresholds were set by
looking at 300 images; the guess is a working aid, not a label of the dataset.
"""
import csv
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage


def features(root: str, name: str) -> tuple[float, float]:
    sup = np.asarray(Image.open(os.path.join(root, "OCTA-Enface", "Superficial", name)).convert("L"), dtype=np.float32)
    wide = float(np.percentile(ndimage.grey_opening(sup, size=(9, 9)), 99.5))
    cc = np.asarray(Image.open(os.path.join(root, "OCTA-Enface", "Choriocapillaris", name)).convert("L"), dtype=np.float32)
    smooth = ndimage.uniform_filter(cc, size=48)
    h, w = smooth.shape
    centre = smooth[int(0.2 * h) : int(0.8 * h), int(0.2 * w) : int(0.8 * w)]
    hole = float(centre.min() / max(float(np.median(cc)), 1.0))
    return wide, hole


def label(wide: float, hole: float) -> str:
    if hole < 0.45 or (wide >= 90 and hole < 0.62):
        return "disc"
    if wide < 90:
        return "macula"
    return "unclear"


def main() -> None:
    root, out = sys.argv[1], sys.argv[2]
    limit = 0
    for arg in sys.argv[3:]:
        if arg.startswith("--limit="):
            limit = int(arg.split("=")[1])
    names = sorted(os.listdir(os.path.join(root, "OCTA-Enface", "Superficial")))
    if limit:
        names = names[:: max(1, len(names) // limit)][:limit]
    counts: dict[str, int] = {}
    cross: dict[tuple[bool, bool], int] = {}
    with open(out, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["image", "wide", "hole", "guess"])
        for name in names:
            wide, hole = features(root, name)
            guess = label(wide, hole)
            counts[guess] = counts.get(guess, 0) + 1
            cross[(wide >= 58, hole < 0.55)] = cross.get((wide >= 58, hole < 0.55), 0) + 1
            writer.writerow([name, f"{wide:.1f}", f"{hole:.3f}", guess])
    print("guess counts:", counts)
    print("cross table (wide>=58, hole<0.55):", cross)


if __name__ == "__main__":
    main()
