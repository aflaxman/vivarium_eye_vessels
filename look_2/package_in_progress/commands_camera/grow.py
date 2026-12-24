"""Grow eyes that may be grown and save the network of a field of each, with side trees unless the
name of the field ends in _without:   grow.py OUT EYE:NAME:X:Y:SIDE [...]
(PYTHONPATH says of which tree the package is)."""
import resource
import sys
import time
from pathlib import Path

import numpy as np

np.seterr(all="raise")
from vivarium_eye_vessels.retina import capillaries, interchange, network, plexus, wiring

out = Path(sys.argv[1])
MAY = {6001, 11, 12, *range(2001, 2009)}
grown = {}
for word in sys.argv[2:]:
    eye, name, x, y, side = word.split(":")
    eye = int(eye)
    assert eye in MAY, eye
    to = out / f"{eye}_{name}"
    if Path(f"{to}.json").exists():
        continue
    began = time.time()
    if eye not in grown:
        state = plexus.run(eye)
        grown = {eye: (state, network.vessel_network(state, eye), {})}
    state, nodes, plans = grown[eye]
    params = {"side_trees": 0 if name.endswith("_without") else 1}
    if params["side_trees"] not in plans:
        plans[params["side_trees"]] = wiring.eye_plan(state, nodes, params)
    plan = plans[params["side_trees"]]
    made = capillaries.network(
        state, nodes, (float(x), float(y)), float(side), params, plan=plan, flow=False
    )
    interchange.save(to, *made)
    print(
        f"{to.name}: {len(made[1])} pieces, {time.time() - began:.0f} s, peak "
        f"{resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024} MB",
        flush=True,
    )
