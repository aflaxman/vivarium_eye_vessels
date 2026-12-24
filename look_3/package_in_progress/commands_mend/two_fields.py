"""two_fields.py [NAME=VALUE ...] EYE:X:Y:SIDE EYE:X:Y:SIDE: two fields of one eye that overlap, with side trees: the pieces of the overlap of what they save that only one of them
holds, by bed, and where they lie. Numbers of the deeper beds and of the crowns can be given (their plan is that of the defaults)."""

import sys
import time

import numpy as np
from common import clock, eye, plan_of

from vivarium_eye_vessels.retina import capillaries


def number(text):
    parts = tuple(float(v) for v in text.split(","))
    return parts if len(parts) > 1 else parts[0]


given = {a.split("=")[0]: number(a.split("=")[1]) for a in sys.argv[1:] if "=" in a}
one, two = [word for word in sys.argv[1:] if "=" not in word]
built, boxes = [], []
for word in (one, two):
    seed, x, y, side = word.split(":")
    seed, x, y, side = int(seed), float(x), float(y), float(side)
    state, table = eye(seed)
    begin = time.time()
    plan = plan_of(seed, given)
    nodes, segments, meta, _ = capillaries.network(state, table, (x, y), side, plan=plan)
    half = side / 2 + plan.params["margin"]
    boxes.append((x - half, x + half, y - half, y + half))
    at = np.round(nodes[["x", "y", "depth"]].to_numpy() * 1e6).astype(np.int64)
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    lumen = np.round(segments["radius"].to_numpy() * 1e9).astype(np.int64)
    rows = np.column_stack([at[a], at[b], lumen, segments["bed"].to_numpy(), segments["role"].to_numpy()])
    built.append((rows, 0.5 * (nodes[["x", "y"]].to_numpy()[a] + nodes[["x", "y"]].to_numpy()[b])))
    print(clock(), word, len(rows), "pieces", f"{time.time() - begin:.0f} s", flush=True)
x0, x1, y0, y1 = (f(boxes[0][k], boxes[1][k]) for k, f in enumerate((max, min, max, min)))
sets = []
for rows, middle in built:
    inside = (middle[:, 0] >= x0) & (middle[:, 0] <= x1) & (middle[:, 1] >= y0) & (middle[:, 1] <= y1)
    # a piece whose middle lies on the border to 1 nm is not asked
    sets.append({tuple(row): tuple(at) for row, at in zip(rows[inside].tolist(), middle[inside].tolist())})
print(f"overlap {x0:.3f} to {x1:.3f}, {y0:.3f} to {y1:.3f}: {len(sets[0])} and {len(sets[1])} pieces")
for name, mine, other in (("first", sets[0], sets[1]), ("second", sets[1], sets[0])):
    alone = [row for row in mine if row not in other]
    where = np.array([mine[row] for row in alone]).reshape(-1, 2)
    places = {row[:6] for row in other}
    print(
        f"  only in the {name}: {len(alone)} pieces, {sum(row[:6] in places for row in alone)} of them with another lumen or label alone; by bed "
        f"{dict(zip(*(v.tolist() for v in np.unique([row[7] for row in alone], return_counts=True)))) if alone else {}}"
        + (f"; x {where[:, 0].min():.3f} to {where[:, 0].max():.3f}, y {where[:, 1].min():.3f} to {where[:, 1].max():.3f}" if alone else "")
    )
