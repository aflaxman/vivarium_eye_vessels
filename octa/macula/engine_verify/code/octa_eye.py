"""Grow one eye with the patched copy (unchanged or best variant) and keep growth state and node table in the
form the bed generator's grow.py reads: work/octa/eyes/VARIANT/eye<seed>.pkl.

    pyk.sh code/octa_eye.py base|best SEED
"""
import pickle
import sys

from common import WORK, best_variant
from vivarium_eye_vessels.retina import network, plexus

variant, seed = sys.argv[1], int(sys.argv[2])
assert "/engine_verify/src/" in plexus.__file__, plexus.__file__
params = best_variant() if variant == "best" else {}
state = dict(plexus.run(seed, params))
nodes = network.vessel_network(state, seed)
state.pop("rng", None)
out = WORK / "octa" / "eyes" / variant
out.mkdir(parents=True, exist_ok=True)
with open(out / f"eye{seed}.pkl", "wb") as handle:
    pickle.dump((state, nodes), handle)
print(variant, seed, len(nodes), "rows", int(state["step"]), "steps", "refine rounds", state["params"]["refine_rounds"], flush=True)
