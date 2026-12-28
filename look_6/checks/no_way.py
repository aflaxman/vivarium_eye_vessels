"""no_way.py EYE[,EYE]: in how many cells of the lattice of the deep bed's lines a direction stands although nothing
drains there, and how many of them lie in the field that is saved. On the tree of PYTHONPATH."""
import os, pickle, sys, time
import numpy as np
from vivarium_eye_vessels.retina import capillaries, downhill, network, plexus

kept = []
before = downhill.towards_the_feet


def watched(side, first, shape, x, y, parent, outside, rule):
    flow = before(side, first, shape, x, y, parent, outside, rule)
    kept.append((side, first, shape, flow, outside))
    return flow


downhill.towards_the_feet = watched
for eye in map(int, sys.argv[1].split(",")):
    kept.clear()
    t = time.time()
    state = pickle.load(open(f"/dev/shm/d/states/eye_{eye}.pkl", "rb"))
    nodes = network.vessel_network(state, eye)
    state = {**state, "params": {**state["params"], "fine_axes": (3.6, 3.6)}}
    fx, fy = np.clip(0.12 * np.random.default_rng([13, eye]).normal(size=2), -0.3, 0.3)
    b = capillaries._begin(state, nodes, (float(fx), float(fy)), 3.0, {"side_trees": 1}, None, None, False, None)
    for step in capillaries._STEPS:
        b = step(b)
        if kept:
            break
    side, first, shape, flow, outside = kept[0]
    odd = flow.runs & ~flow.drains
    x, y = (side * (k + np.arange(n) + 0.5) for k, n in zip(first, shape))
    inside = (np.abs(x - fx) <= 1.5)[:, None] & (np.abs(y - fy) <= 1.5)[None, :]
    x, y = np.meshgrid(x, y, indexing="ij")
    out = outside(x, y)
    print(eye, "cells", odd.size, "nothing drains", int((~flow.drains).sum()), "with a direction", int(odd.sum()),
          "of them outside the edge", int((odd & (out > 0)).sum()), "and in the field", int((odd & inside & (out > 0)).sum()),
          "of", int((inside & (out > 0)).sum()), round(time.time() - t), "s", flush=True)
