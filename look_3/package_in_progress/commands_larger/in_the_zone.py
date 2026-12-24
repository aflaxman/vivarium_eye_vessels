"""in_the_zone.py [NAME=VALUE ...]: how far drawn vessels of the eleven eyes reach into the declared outline of the avascular zone
and into the nerve head, with the eddies and without: nodes of drawn vessels inside, and the deepest (um)."""
import sys

import numpy as np
from common import EYES, eye

from vivarium_eye_vessels.retina import fields, wiring


def number(text):
    parts = tuple(float(v) for v in text.split(","))
    return parts if len(parts) > 1 else parts[0]


given = {a.split("=")[0]: number(a.split("=")[1]) for a in sys.argv[1:] if "=" in a}
box = (-1.6, 1.6, -1.6, 1.6)
for seed in EYES:
    state, nodes = eye(seed)
    said = []
    for more in ({}, {"side_tree_eddy": 0.0}, {"side_tree_eddy": 0.0, "side_tree_away": 0.0, "side_tree_meander_um": 0.0}):
        plan = wiring.eye_plan(state, nodes, {"side_trees": 1, **given, **more})
        drawn = fields.drawn(plan, box, plan.params)
        of_box = fields.BedFields(plan, drawn, box, plan.params)
        out = 1e3 * of_box.outside(1, drawn.x, drawn.y)
        said.append(f"{int((out < 0).sum())} nodes, nearest {out.min():.0f} um, within 50 um {int((out < 50).sum())}")
    print(f"{seed}: with the eddies {said[0]}; without {said[1]}; no map {said[2]}", flush=True)
