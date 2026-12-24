"""held_of_the_beds.py [without] EYE:X:Y:SIDE [...]: of fields with side trees with the defaults: what the intermediate and the deep bed hold (mm per mm^2, in cells of 0.25 mm of
the field proper) against what is asked of them there, by classes of what is asked; how many capillaries come down to the bed; and whether the field is whole.
`without` first: without the rule that leaves lines out where a bed thins out."""

import sys
import time

import numpy as np
from common import clock, eye, plan_of

from vivarium_eye_vessels.retina import capillaries
from vivarium_eye_vessels.vnv import capillary_anatomy

words = sys.argv[1:]
if words[0] == "without":
    words = words[1:]
    capillaries._beyond_the_slope = lambda build: None
    print("WITHOUT the rule that thins")
CELL = 0.25
for word in words:
    seed, x, y, side = word.split(":")
    seed, x, y, side = int(seed), float(x), float(y), float(side)
    state, table = eye(seed)
    begin = time.time()
    build = capillaries._built(state, table, (x, y), side, plan=plan_of(seed))
    nodes, segments, meta, grid = build.result
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    at = nodes[["x", "y", "depth"]].to_numpy()
    flat = np.hypot(at[a, 0] - at[b, 0], at[a, 1] - at[b, 1])
    middle = 0.5 * (at[a] + at[b])
    bed, role = segments["bed"].to_numpy(), segments["role"].to_numpy()
    count = int(round(side / CELL))
    i, j = (np.floor((middle[:, k] - c + side / 2) / CELL).astype(int) for k, c in ((0, x), (1, y)))
    inside = (i >= 0) & (i < count) & (j >= 0) & (j < count)
    fine = (np.arange(10) + 0.5) / 10 * CELL
    print(clock(), word, len(nodes), len(segments), f"{time.time() - begin:.0f} s")
    for label in (2, 3):
        held = np.zeros((count, count))
        some = inside & (bed == label)
        np.add.at(held, (i[some], j[some]), flat[some])
        held /= CELL**2
        asked = np.zeros((count, count))
        for p in range(count):
            for q in range(count):
                gx, gy = np.meshgrid(x - side / 2 + p * CELL + fine, y - side / 2 + q * CELL + fine)
                asked[p, q] = build.fields.length(label, gx, gy).mean()
        down = np.zeros((count, count))
        # capillaries between beds whose lower end lies on this bed, by their strands
        text = []
        for low, high in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8.5), (8.5, 12), (12, 40)):
            of = (asked >= low) & (asked < high)
            if of.sum() >= 3:
                text.append(f"asked {asked[of].mean():.1f}: held {held[of].mean():.1f} ({of.sum()} cells)")
        print(f"  bed {label}: held {held.mean():.2f} of {asked.mean():.2f} asked;", "; ".join(text))
    between = (bed == 4) & (role == 11) & inside
    strands = len(np.unique(segments["strand"].to_numpy()[between]))
    lines = {k: v for k, v in build.side_trees.of_beds["lines_of_the_intermediate_bed"].items() if k in ("left_out", "strands", "left_the_plane", "ends_in_the_open")}
    found = capillary_anatomy.without_a_way(capillary_anatomy.network(nodes, segments, meta, grid))
    print(f"  capillaries between beds {strands / side**2:.1f} per mm^2; lines of the intermediate bed in the built box {lines}; whole: {found}", flush=True)
