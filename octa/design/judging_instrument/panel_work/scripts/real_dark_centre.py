"""Measurement: is the dark centre of real deep slabs wider than that of the superficial slab of the same scan?
(python -I -B real_dark_centre.py)

Centre: darkest place of the blurred superficial picture (as in real_fixation.py). Radial profile of the mean grey
round it; the radius of the dark centre is where the profile first reaches half of its level between 0.9 and 1.2 mm."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
W = Path(__file__).resolve().parent.parent
screen = json.load(open(W / "real_screen.json"))

def read(path):
    return np.asarray(Image.open(path).convert("L"), dtype=float)

def centre(a, um):
    s = ndimage.gaussian_filter(a, 90.0 / um)
    yy, xx = np.indices(a.shape); c = (a.shape[0] - 1) / 2
    s[np.hypot(xx - c, yy - c) * um > 750.0] = np.inf
    return np.unravel_index(np.argmin(s), s.shape)

def radius(a, um, rc):
    yy, xx = np.indices(a.shape)
    r = np.hypot(xx - rc[1], yy - rc[0]) * um
    edges = np.arange(0.0, 1250.0, 25.0)
    prof = np.array([a[(r >= lo) & (r < lo + 25.0)].mean() for lo in edges])
    plateau = prof[(edges >= 900) & (edges < 1200)].mean()
    floor = prof[:2].mean()
    level = floor + 0.5 * (plateau - floor)
    above = np.flatnonzero(prof >= level)
    return float(edges[above[0]] + 12.5) if len(above) else float("nan")

rows = {}
by_eye = {}
for e in screen["octagon"]:
    by_eye.setdefault((e["age"], e["subject"], e["eye"]), {})[e["slab"]] = e["path"]
pairs = {"OCTAGON (Triton), 36 eyes": [(v["superficial"], v["deep"], 3000 / 320) for v in by_eye.values()],
         "AROMA Good (PLEX), 109 scans": [(a["superficial"]["path"], a["deep"]["path"], 10.0) for a in screen["aroma"] if a["quality"] == "Good"]}
for name, items in pairs.items():
    out = []
    for sup_path, deep_path, um in items:
        sup, deep = read(sup_path), read(deep_path)
        rc = centre(sup, um)
        out.append((radius(sup, um, rc), radius(deep, um, rc)))
    v = np.array(out)
    ok = np.isfinite(v).all(axis=1)
    v = v[ok]
    print(f"{name}: radius of the dark centre, superficial {np.median(v[:, 0]):.0f} um (quartiles {np.percentile(v[:, 0], 25):.0f} to {np.percentile(v[:, 0], 75):.0f}), deep {np.median(v[:, 1]):.0f} um ({np.percentile(v[:, 1], 25):.0f} to {np.percentile(v[:, 1], 75):.0f}); deep minus superficial median {np.median(v[:, 1] - v[:, 0]):+.0f} um; deep wider in {int((v[:, 1] > v[:, 0]).sum())} of {len(v)}")
