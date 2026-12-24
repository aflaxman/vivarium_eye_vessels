"""patch_plans.py: gives the forests that were kept before a field asked for the segments under its trees the rows of these segments (``port_segment``), as
capillaries._grown_side_trees gives them now."""

import dataclasses
import os
import pickle

import numpy as np
from common import KEEP, clock

from vivarium_eye_vessels.retina import capillaries, fields

for path in sorted(KEEP.glob("plan_*.pkl")):
    with open(path, "rb") as file:
        plan, kept = pickle.load(file)
    (name, of_eye), = kept.items()
    if "port_segment" in of_eye.__dict__:
        continue
    axis_x, axis_y = of_eye.fine_axes
    drawn = fields.drawn(plan, (-axis_x, axis_x, -axis_y, axis_y), plan.params)
    segment = np.full(len(drawn.x), -1, dtype=np.int64)
    segment[drawn.b] = drawn.segment
    segment[drawn.a] = drawn.segment
    forest = of_eye.forest
    assert np.array_equal(drawn.x[forest.port_node], forest.port_x) and np.array_equal(drawn.y[forest.port_node], forest.port_y)
    held = segment[forest.port_node]
    held.setflags(write=False)
    values = {f.name: of_eye.__dict__.get(f.name) for f in dataclasses.fields(capillaries._SideTreesOfTheEye)}
    kept[name] = capillaries._SideTreesOfTheEye(**{**values, "port_segment": held})
    with open(f"{path}.part", "wb") as file:
        pickle.dump((plan, kept), file, protocol=5)
    os.replace(f"{path}.part", path)
    print(clock(), path.name, len(held), "trees", flush=True)
