"""arrivals_inside.py SEED ...: how far the ends of the vessels that arrive at the avascular zone, and all other nodes of the side trees, lie inside the line
of 240 points that is laid from arrival to arrival (um; an arrival between two of the points lies a little beside the line)."""
import sys
import time
from types import SimpleNamespace

import numpy as np
from scipy.spatial import cKDTree

from common import eye
from vivarium_eye_vessels.retina import capillaries, fields, tissue, wiring

for seed in map(int, sys.argv[1:]):
    begin = time.time()
    state, nodes = eye(seed)
    plan = wiring.eye_plan(state, nodes, {"side_trees": 1})
    build = SimpleNamespace(plan=plan, params=plan.params, state=state, key=tissue.seed_key(seed), lumen=1e-3 * plan.layers.traits["lumen"])
    forest = capillaries._grown_side_trees(build).forest
    line = fields._as_line(forest.rim)
    tips = 1e3 * fields._beyond(line, forest.tips[:, 0], forest.tips[:, 1])
    outside = 1e3 * fields._beyond(line, forest.x, forest.y)
    off = cKDTree(forest.tips[:, :2]).query(np.column_stack([forest.x, forest.y]))[0]
    print(
        f"eye {seed}: {len(tips)} arrivals, least {tips.min():.2f}, most {tips.max():.2f} um outside; nodes nearer than 20 um to one: least {outside[off < 0.02].min():.2f}; "
        f"all others: least {outside[off >= 0.02].min():.2f} um ({time.time() - begin:.0f} s)",
        flush=True,
    )
