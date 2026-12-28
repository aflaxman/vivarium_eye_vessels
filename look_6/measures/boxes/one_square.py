"""One square of a built deep bed: how much bed it needs about it (steps of 0.05 mm), and on which
side. one_square.py NAME X0 Y0 SIDE"""
import pickle
import sys

import fields_of as f
from part3 import factors, once

np = f.np
name, x0, y0, side = sys.argv[1], *map(float, sys.argv[2:5])
done = pickle.load(open(f"{f.OUT}/{name}.pkl", "rb"))
bed, box = done["drains"], done["laid_in"]
keep = once(bed)
a, b = bed["a"][keep], bed["b"][keep]
low = [np.minimum(bed[c][a], bed[c][b]) for c in ("x", "y")]
high = [np.maximum(bed[c][a], bed[c][b]) for c in ("x", "y")]
x, y = 0.5 * (low[0] + high[0]), 0.5 * (low[1] + high[1])
whole = factors(bed, keep)
within = (x >= x0) & (x < x0 + side) & (y >= y0) & (y < y0 + side)
print("room to the box", [round(v, 2) for v in (x0 - box[0], box[1] - x0 - side, y0 - box[2], box[3] - y0 - side)])


def others(far):
    cut = np.flatnonzero((low[0] >= x0 - far[0]) & (high[0] <= x0 + side + far[1]) & (low[1] >= y0 - far[2]) & (high[1] <= y0 + side + far[3]))
    of_cut = np.full(len(keep), np.nan)
    of_cut[cut] = factors(bed, keep[cut])
    by = np.abs(of_cut[within] / whole[within] - 1.0)
    return int((by > 1e-12).sum()), float(by.max())


for far in np.arange(0.9, 1.95, 0.05):
    n, by = others([far] * 4)
    print(f"{far:.2f} mm: {n} pieces, {100 * by:.2g} %")
