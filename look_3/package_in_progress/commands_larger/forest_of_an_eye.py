"""forest_of_an_eye.py SEED [NAME=VALUE ...]: the side trees of an eye grown as a field grows them, and how often two trees leave
one node of a drawn vessel, or two within 30 um of its axis on one side; the counts of the forest and its seconds."""
import sys
import time
from types import SimpleNamespace

import numpy as np
from common import eye

from vivarium_eye_vessels.retina import capillaries, side_trees, tissue, wiring


def number(text):
    parts = tuple(float(v) for v in text.split(","))
    return parts if len(parts) > 1 else parts[0]


seed = int(sys.argv[1])
state, nodes = eye(seed)
params = {"side_trees": 1, **{a.split("=")[0]: number(a.split("=")[1]) for a in sys.argv[2:] if "=" in a}}
begin = time.time()
plan = wiring.eye_plan(state, nodes, params)
of_plan = time.time() - begin
held = {}
grow = side_trees.grow


def noted(*given, **named):
    held["x"], held["y"], held["vtype"], held["a"], held["b"], held["radius"] = given[1], given[2], given[4], given[5], given[6], given[3]
    return grow(*given, **named)


side_trees.grow = noted
build = SimpleNamespace(plan=plan, params=plan.params, state=state, key=tissue.seed_key(seed), lumen=1e-3 * plan.layers.traits["lumen"])
begin = time.time()
forest = capillaries._grown_side_trees(build).forest
seconds = time.time() - begin
x, y = held["x"], held["y"]
order = np.lexsort((held["vtype"], y, x))
place = np.empty(len(order), dtype=np.int64)
place[order] = np.arange(len(order))
d = side_trees._Vessels(x[order], y[order], held["radius"][order], held["vtype"][order], place[held["a"]], place[held["b"]])
first = np.flatnonzero(forest.parent < 0)
port = place[forest.port_node]
way = np.column_stack([forest.x[first], forest.y[first]]) - d.xy[port]
side = np.sign(d.tangent[port, 0] * way[:, 1] - d.tangent[port, 1] * way[:, 0]).astype(int)
some = ~forest.port_tip & (forest.generation[first] >= 1)
port, side, tree = port[some], side[some], np.flatnonzero(some)
key = port * 4 + side
_, count = np.unique(key, return_counts=True)
by = np.lexsort((d.far[port], side, d.top[port]))
near = (np.diff(d.top[port][by]) == 0) & (np.diff(side[by]) == 0) & (np.diff(d.far[port][by]) < 0.03)
print(f"eye {seed} {params}: plan {of_plan:.1f} s, forest {seconds:.1f} s; {forest.record}")
print(f"   {len(port)} trees at the sides of drawn vessels; nodes with two on one side {int((count > 1).sum())}, two within 30 um on one side {int(near.sum())}")
