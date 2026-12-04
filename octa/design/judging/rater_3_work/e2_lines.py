"""E2: horizontal (and vertical) line artifacts: rows whose mean stands out from their neighbours."""

import json
import os
import sys

import numpy as np
from PIL import Image

TILES = sys.argv[1]


def outliers(profile: np.ndarray, half: int = 6) -> list[tuple[int, float]]:
    n = len(profile)
    excess = np.zeros(n)
    for i in range(n):
        lo, hi = max(0, i - half), min(n, i + half + 1)
        neighbours = np.concatenate([profile[lo : max(lo, i - 2)], profile[min(hi, i + 3) : hi]])
        excess[i] = profile[i] - np.median(neighbours)
    spread = 1.4826 * np.median(np.abs(excess - np.median(excess)))
    score = excess / max(spread, 1e-6)
    return [(i, float(excess[i]), float(score[i])) for i in range(n) if abs(score[i]) > 6]


manifest = json.load(open(os.path.join(TILES, "manifest.json")))
for entry in manifest:
    a = np.asarray(Image.open(os.path.join(TILES, entry["file"]))).astype(float)
    rows = outliers(a.mean(axis=1))
    cols = outliers(a.mean(axis=0))
    text = []
    for i, excess, score in rows:
        row = a[i]
        base = (a[max(0, i - 6)] + a[min(607, i + 6)]) / 2
        gain = row - base
        covered = (gain > 0.5 * max(excess, 1)).mean() if excess > 0 else (gain < 0.5 * excess).mean()
        text.append(f"r{i}:{excess:+.0f}(z{score:.0f},cov{covered:.2f},sd{gain.std():.0f})")
    ctext = [f"c{i}:{excess:+.0f}(z{score:.0f})" for i, excess, score in cols]
    print(entry["file"][5:8], entry["slab"][:3], " ".join(text) if text else "-", "|", " ".join(ctext) if ctext else "-")
