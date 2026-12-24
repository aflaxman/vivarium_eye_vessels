"""inside_the_rim.py SEED X Y SIDE: which nodes of what is not drawn lie inside the line at which the vessels arrive at the avascular zone, and how far.

    run.sh TREE inside_the_rim.py 12 0.6137 -0.4051 1.5"""
import sys
import time

import numpy as np

from common import eye
from vivarium_eye_vessels.retina import capillaries, interchange, wiring

SUPERFICIAL = interchange.SUPERFICIAL
seed, x, y, side = int(sys.argv[1]), *(float(a) for a in sys.argv[2:5])
state, table = eye(seed)
np.seterr(all="raise")
begin = time.time()
layers = capillaries.eye_layers(state, capillaries.SIDE_TREE_LAYERS)
plan = wiring.eye_plan(state, table, {"side_trees": 1}, layers)
build = capillaries._built(state, table, (x, y), side, plan=plan)
of_box, graph, course = build.fields, build.graph, build.courses
names = {v: k for k, v in vars(interchange).items() if k.isupper() and isinstance(v, (int, np.integer))}
made = np.isin(graph.role, interchange.TREE_ROLES, invert=True)
at = np.unique(np.r_[graph.a[made], graph.b[made]])
outside = of_box.outside(SUPERFICIAL, graph.x[at], graph.y[at])
print(f"{seed} ({x}, {y}) {side} mm, {time.time() - begin:.0f} s: least {1e3 * outside.min():.2f} um outside; below 0: {(outside < 0).sum()}, below 1 um: {(outside < 0.001).sum()}")
place = {int(k): "ring" for k in np.unique(np.r_[graph.a[graph.role == interchange.RING_ROLE], graph.b[graph.role == interchange.RING_ROLE]])}
for node in at[np.argsort(outside)][:12].tolist():
    of = np.flatnonzero((graph.a == node) | (graph.b == node))
    roles = sorted(graph.role[of].tolist())
    beds = sorted(graph.bed[of].tolist()) if hasattr(graph, "bed") else []
    far = float(of_box.outside(SUPERFICIAL, graph.x[node], graph.y[node]))
    print(f"   node {node}: {1e3 * far:.2f} um outside, ({graph.x[node]:.4f}, {graph.y[node]:.4f}, {graph.depth[node]:.4f}), roles {roles}, beds {beds}, {place.get(node, '')}")
along = of_box.outside(SUPERFICIAL, course.x, course.y)
inside = np.minimum(along[course.a], along[course.b])
vessels = np.unique(course.vessel[(inside < -0.0005) & made[course.vessel]])
print(f"   courses of what is not drawn: least {1e3 * inside[made[course.vessel]].min():.2f} um; vessels with a piece more than 0.5 um inside: {len(vessels)}")
tied = build.result[2]["side_trees"]["lines"]["tied_to_others"]
print("   tied to others", tied)
