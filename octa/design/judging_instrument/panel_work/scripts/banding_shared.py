"""Check: is the row banding of a prototype's tiles the same pattern in every tile (a seeding fault, and a give-away
across tiles), or drawn anew per seed? (python -I -B banding_shared.py)

Row-mean profile of each kept native picture, minus its running median over 15 rows; Pearson correlation of these
residual profiles between every two pictures of a group. Independent banding gives correlations round 0."""
import json, itertools
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
W = Path(__file__).resolve().parent.parent
r = json.load(open(W / "renders.json"))
sel = json.load(open(W / "real_selection.json"))

def residual(path, axis):
    a = np.asarray(Image.open(path).convert("L"), dtype=float)[8:-8, 8:-8]
    m = a.mean(axis=axis)
    return m - ndimage.median_filter(m, 15, mode="nearest")

groups = {}
for name, v in r.items():
    groups.setdefault((v["prototype"], v["device"], v["slab"]), []).append(v["accepted"]["file"])
for e in sel["octagon"]:
    for slab in ("superficial", "deep"):
        groups.setdefault(("real", "triton", slab), []).append(e[slab]["path"])
for e in sel["aroma"]:
    for slab in ("superficial", "deep"):
        groups.setdefault(("real", "plex", slab), []).append(e[slab]["path"])
print(f"{'group':34s} {'rows: median corr (largest)':>30s} {'columns: median corr (largest)':>32s} {'SD of the row residual (grey)':>30s}")
for key in sorted(groups):
    out = []
    for axis in (1, 0):
        prof = [residual(p, axis) for p in groups[key]]
        c = [np.corrcoef(a, b)[0, 1] for a, b in itertools.combinations(prof, 2)]
        out.append((np.median(c), np.max(c), np.mean([p.std() for p in prof])))
    print(f"{' '.join(key):34s} {out[0][0]:18.3f} ({out[0][1]:.3f}) {out[1][0]:22.3f} ({out[1][1]:.3f}) {out[0][2]:24.2f}")
