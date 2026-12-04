"""Keep growth state and node table of one eye under one variant in the form the bed generator's grow.py reads:
work/octa/eyes/VARIANT/eye<seed>.pkl (the state without its generator, and network.vessel_network(state, seed)).

    py.sh code/octa_eye.py VARIANT SEED

The eye is closed from the kept state of its development (code/grow.py: developed, closed), which gives the
state of a whole run leaf for leaf (work/identity_final.txt, work/two_processes.md).
"""
import json
import pickle
import sys

import grow
from common import WORK
from vivarium_eye_vessels.retina import network

name, seed = sys.argv[1], int(sys.argv[2])
out = WORK / "octa" / "eyes" / name
out.mkdir(parents=True, exist_ok=True)
snapshot, _ = grow.developed(seed, True)
params = json.loads(grow._variant_file(name).read_text())["plexus"]
state, _ = grow.closed(snapshot, params)
nodes = network.vessel_network(state, seed)
state = dict(state)
state.pop("rng", None)
with open(out / f"eye{seed}.pkl", "wb") as handle:
    pickle.dump((state, nodes), handle)
print(name, seed, "kept:", len(nodes), "rows,", int(state["step"]), "steps, refine_rounds", state["params"]["refine_rounds"], "bound", state["params"]["refine_bound"], "slack", state["params"]["refine_slack"], flush=True)
