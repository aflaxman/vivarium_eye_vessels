"""Coordinator's own check of one claim: a single grey cut against the hand labels, training regions 1 to 21 only."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

root = Path(sys.argv[1])
regions = [str(i) for i in range(1, 22)]  # training part only, named one by one
dirs = sorted(p.name for p in root.iterdir() if p.is_dir())
print("folders:", dirs)
orig = next(d for d in dirs if "orig" in d.lower())
seg = next(d for d in dirs if "segment" in d.lower())
pics, labs = [], []
for r in regions:
    a = np.asarray(Image.open(root / orig / f"{r}.tif"))
    b = np.asarray(Image.open(root / seg / f"{r}.png"))
    if a.ndim == 3:
        a = a[..., 0]
    if b.ndim == 3:
        b = b[..., 0]
    pics.append(a.astype(float))
    labs.append(b > 0)
print("shape", pics[0].shape, "dtype range", min(p.min() for p in pics), max(p.max() for p in pics))
print("marked fraction", np.mean([l.mean() for l in labs]).round(3))


def dice(m, l):
    return 2 * (m & l).sum() / (m.sum() + l.sum())


best = None
for cut in range(30, 110):
    per = [dice(p >= cut, l) for p, l in zip(pics, labs)]
    pooled = dice(np.concatenate([(p >= cut).ravel() for p in pics]), np.concatenate([l.ravel() for l in labs]))
    if best is None or np.mean(per) > best[1]:
        best = (cut, np.mean(per), pooled)
    if cut in (55, 60, 63, 65, 70):
        print(f"cut {cut}: mean Dice per region {np.mean(per):.3f}, pooled {pooled:.3f}")
print("best cut by mean per region:", best)
