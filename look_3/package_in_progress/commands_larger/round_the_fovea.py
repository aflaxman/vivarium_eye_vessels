"""round_the_fovea.py [NAME=VALUE ...]: of the eleven eyes, how the drawn vessels run 0.9 to 1.5 mm from the fovea: the mean
square of the cosine between a kept segment and the way to the fovea, by length; 0.5 is no direction, 1 towards the fovea."""
import sys

import numpy as np
from common import EYES, eye

from vivarium_eye_vessels.retina import wiring


def number(text):
    parts = tuple(float(v) for v in text.split(","))
    return parts if len(parts) > 1 else parts[0]


given = {a.split("=")[0]: number(a.split("=")[1]) for a in sys.argv[1:] if "=" in a}
found = []
for seed in EYES:
    state, nodes = eye(seed)
    plan = wiring.eye_plan(state, nodes, {"side_trees": 1, **given})
    table = plan.table
    x, y, up, role = (table[c].to_numpy() for c in ("x", "y", "parent", "role"))
    rows = np.flatnonzero((up >= 0) & (role == 0))
    way = np.column_stack([x[rows] - x[up[rows]], y[rows] - y[up[rows]]])
    at = 0.5 * np.column_stack([x[rows] + x[up[rows]], y[rows] + y[up[rows]]])
    far, long = np.hypot(*at.T), np.hypot(*way.T)
    some = (far > 0.9) & (far < 1.5) & (long > 0)
    cosine = (way * at).sum(axis=1)[some] / (far * long)[some]
    found.append(float((cosine**2 * long[some]).sum() / long[some].sum()))
print(given, "by eye", np.round(found, 2).tolist(), f"mean {np.mean(found):.3f}, sd {np.std(found, ddof=1):.3f}")
