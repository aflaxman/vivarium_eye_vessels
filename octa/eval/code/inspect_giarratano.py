"""Look for structure in the numbering of the Giarratano regions (which region, which scan).

Run with python -I. Prints per file: label fraction, mean grey, the size of the largest vessel-free
component (a foveal region has a large one), and the correlation of border strips with other files.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

G = Path(
    "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa"
    "/data/giarratano_edinburgh/unpacked"
)

rows = []
imgs = {}
for i in range(1, 56):
    im = np.asarray(Image.open(G / "original_images" / f"{i}.tif")).astype(float)
    lb = np.asarray(Image.open(G / "segmented_images" / f"{i}.png")).astype(bool)
    imgs[i] = im
    bg, n = ndi.label(~lb)
    sizes = ndi.sum(~lb, bg, index=range(1, n + 1)) if n else [0]
    edt = ndi.distance_transform_edt(~lb)
    rows.append((i, lb.mean(), im.mean(), im.std(), max(sizes), edt.max()))
print(" id  frac  mean   sd  largest_bg  max_inscribed_radius_px")
for r in rows:
    flag = "  <- foveal?" if r[5] >= 9 else ""
    print(f"{r[0]:3d} {r[1]:.3f} {r[2]:5.1f} {r[3]:5.1f} {int(r[4]):6d} {r[5]:6.1f}{flag}")
