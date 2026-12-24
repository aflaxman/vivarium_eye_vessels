"""turns_of_eyes.py AWAY:WHOLE:NONE[:EDDY] ...: with these numbers of the turn about the fovea (and of the eddies, the defaults where none is given), in the eleven eyes:
how much the turn and the eddies shear the tissue, how many pairs of vessels of one type come to cross, and how long the longest drawn segment is on the fine mesh.
No door is asked."""

import math
import sys

import numpy as np
from common import EYES, eye

from vivarium_eye_vessels.retina import ARTERY, VEIN, wiring
from vivarium_eye_vessels.vnv import capillary_anatomy as ca

wiring._SHEARED_APART = math.inf
wiring._MOST_SHEAR = math.inf


def of_the_turn(away, whole, none):
    """The shear of the turn, root mean square over the ring in which it fades, summed up on a grid."""
    t = (np.arange(4000) + 0.5) / 4000
    r = whole + t * (none - whole)
    slope = away * 6 * t * (1 - t) / (none - whole)
    return math.sqrt(0.5 * np.average((r * slope) ** 2, weights=r))


def of_one_type(x, y, parent, rows):
    ends = x[rows], y[rows], x[parent[rows]], y[parent[rows]]
    i, j, _, _, at_x, at_y = ca._cross_points(*ends, *ends)
    i, j = rows[i], rows[j]
    common = (parent[i] == j) | (parent[j] == i) | (parent[i] == parent[j]) | (i == j)
    some = (i < j) & ~common
    return np.column_stack([at_x, at_y])[some]


for word in sys.argv[1:]:
    away, whole, none, *eddy = (float(part) for part in word.split(":"))
    params = {"side_trees": 1, "side_tree_away": away, "side_tree_away_mm": (whole, none)}
    if eddy:
        params["side_tree_eddy"] = eddy[0]
    pairs, longest, near = [], [], []
    for seed in EYES:
        state, nodes = eye(seed)
        plan = wiring.eye_plan(state, nodes, params)
        table = plan.table
        x, y, parent, vtype = (table[c].to_numpy() for c in ("x", "y", "parent", "vtype"))
        axis_x, axis_y = state["params"]["fine_axes"]
        hangs = np.flatnonzero((parent >= 0) & ((x / axis_x) ** 2 + (y / axis_y) ** 2 <= 1))
        found = [of_one_type(x, y, parent, hangs[vtype[hangs] == kind]) for kind in (ARTERY, VEIN)]
        pairs.append(tuple(len(one) for one in found))
        long = np.hypot(x[hangs] - x[parent[hangs]], y[hangs] - y[parent[hangs]])
        longest.append(float(long.max()))
        near.append(int((long > 0.11).sum()))
    p = plan.params
    eddies = wiring._usual_shear(p["side_tree_eddy"], p["side_tree_eddy_mm"], p["side_tree_eddy_every"])
    turn = of_the_turn(away, whole, none)
    print(
        f"{word}: shear of the turn {turn:.2f}, of the eddies {eddies:.2f}, together {math.hypot(turn, eddies):.2f}; pairs of one type (arteries, veins) "
        f"{sum(a for a, _ in pairs)}, {sum(v for _, v in pairs)} by eye {pairs}; longest segment {max(longest):.3f} mm, over 0.11 mm {sum(near)}",
        flush=True,
    )
