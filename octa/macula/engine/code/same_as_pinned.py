"""Does the copy of the engine, with its new parameters at their defaults, grow the eye of the pinned engine?

    py.sh code/same_as_pinned.py SEED [SEED ...]

Compares the growth state (parents, flows and pressures of both trees, tissue sites) and the node table with
the eye that the harness keeps (octa/macula/harness/work/eyes/eye<seed>.pkl: grown with wt/engine_pin) and the
node table with the one the verification of the thin-twigs experiment keeps.
"""
import pickle
import sys
from pathlib import Path

import numpy as np

from vivarium_eye_vessels.retina import network, plexus

S = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad")
assert "octa/macula/engine/src" in plexus.__file__
for seed in [int(a) for a in sys.argv[1:]]:
    state = plexus.run(seed)
    nodes = network.vessel_network(state, seed)
    out = []
    kept = S / "octa/macula/harness/work/eyes" / f"eye{seed}.pkl"
    if kept.exists():
        theirs, their_nodes = pickle.loads(kept.read_bytes())
        same = np.array_equal(theirs["pts"], state["pts"])
        for vt in (1, 2):
            a, b = theirs["trees"][vt], state["trees"][vt]
            same &= np.array_equal(a.par, b.par) and np.array_equal(a.flow, b.flow) and np.array_equal(a.pressure, b.pressure) and np.array_equal(a.attached, b.attached)
        out.append(f"state equal to the harness's (sites, parents, flows, pressures, to the last bit): {bool(same)}; steps {state['step']} and {theirs['step']}")
        out.append(f"node table equal to the harness's: {len(nodes) == len(their_nodes) and all(np.array_equal(nodes[c].to_numpy(), their_nodes[c].to_numpy()) for c in nodes.columns)}")
    other = S / "octa/twigs/verify/work/eyes" / f"eye{seed}.pkl"
    if other.exists():
        theirs = pickle.loads(other.read_bytes())
        out.append(f"node table equal to the verification's: {len(nodes) == len(theirs) and all(np.array_equal(nodes[c].to_numpy(), theirs[c].to_numpy()) for c in nodes.columns)}")
    print(seed, "|", " | ".join(out), flush=True)
