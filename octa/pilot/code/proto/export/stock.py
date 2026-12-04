"""Take stock of the real en face images by device: sizes, modes, formats, grey ranges.

Reads image files as data only (Pillow), executes nothing from the data directories.
    python -I stock.py OCTA_DIR
"""
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image

octa = Path(sys.argv[1])
data, restricted = octa / "data", octa / "restricted"

SETS = {
    "octagon healthy": (data / "octagon/unpacked/OCTAGON2.0/health_labeled", ("angio*.tif",)),
    "cardiff": (data / "cardiff_menstrual_octa/unpacked", ("*.jpg",)),
    "aroma train enface": (data / "aroma/unpacked/AROMA_train", ("*AngioEnface__*.png", "*AngioEnfaceProjectionRemoved__*.png")),
    "aroma test enface": (data / "aroma/unpacked/AROMA_test", ("*AngioEnface__*.png", "*AngioEnfaceProjectionRemoved__*.png")),
    "giarratano": (data / "giarratano_edinburgh/unpacked/original_images", ("*.tif",)),
    "ut_fsocta macula": (data / "ut_fsocta/unpacked/cropped/octa/macula", ("*.png",)),
    "edmond superficial": (data / "behcet_control_edmond/unpacked/Control/Superficial PNG", ("*.png",)),
    "edmond deep": (data / "behcet_control_edmond/unpacked/Control/Deep PNG", ("*.png",)),
    "mosaicking": (data / "octa_mosaicking/unpacked", ("*.jpeg",)),
    "coips": (data / "coips_quality/unpacked", ("*.png",)),
    "foctair": (data / "foctair/unpacked/images", ("*3X3 SUPERF*.png", "*6X6 SUPERF*.png")),
    "rose1 svc img": (restricted / "rose/unpacked/ROSE/ROSE-1/SVC", ("img/*.png", "img/*.tif")),
    "rose1 dvc img": (restricted / "rose/unpacked/ROSE/ROSE-1/DVC", ("img/*.png", "img/*.tif")),
    "rose1 svc_dvc img": (restricted / "rose/unpacked/ROSE/ROSE-1/SVC_DVC", ("img/*.png", "img/*.tif")),
    "rose2": (restricted / "rose/unpacked/ROSE/ROSE-2", ("original/*",)),
    "rose_o img": (restricted / "rose_o/unpacked/ROSE-O", ("img/*/*",)),
}

for name, (root, patterns) in SETS.items():
    files = sorted({f for pattern in patterns for f in root.rglob(pattern) if f.is_file()})
    kinds, formats = Counter(), Counter()
    lows, highs, zeros, tops, means = [], [], [], [], []
    for f in files:
        with Image.open(f) as im:
            formats[im.format] += 1
            a = np.asarray(im)
            kinds[(im.mode, a.shape)] += 1
            g = np.asarray(im.convert("L"), dtype=float)
            if a.ndim == 3 and a.shape[2] >= 3:
                spread = np.abs(a[..., 0].astype(int) - a[..., 1]).max() + np.abs(a[..., 1].astype(int) - a[..., 2]).max()
                kinds[("colour spread>8" if spread > 8 else "grey stored as colour",)] += 1
            lows.append(g.min()), highs.append(g.max()), means.append(g.mean())
            zeros.append((g <= 0).mean()), tops.append((g >= 255).mean())
    if not files:
        print(f"{name}: no files under {root}")
        continue
    print(
        f"{name}: {len(files)} files; formats {dict(formats)}; {dict(kinds)}\n"
        f"    min {np.min(lows):.0f}..{np.max(lows):.0f}, max {np.min(highs):.0f}..{np.max(highs):.0f}, "
        f"mean {np.mean(means):.1f} (sd {np.std(means):.1f}), share at 0: {np.mean(zeros):.4f}, at 255: {np.mean(tops):.4f}"
    )
