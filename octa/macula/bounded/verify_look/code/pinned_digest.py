"""One whole run of the PINNED engine (wt/engine_pin/src, commit c632059) of a fresh eye, held leaf by leaf
against my whole run of the same eye with my copy at its defaults (work/digests/SEED__U.json).

    PYTHONPATH=<pinned src> python code/pinned_digest.py SEED [SEED ...]   -> work/pinned_against_copy.md
"""
import json
import sys

import numpy as np

from common import WORK, digest
from vivarium_eye_vessels.retina import network, plexus

assert "/wt/engine_pin/src/" in plexus.__file__, plexus.__file__
lines = [f"pinned engine: {plexus.__file__} ({len(plexus.PARAMS)} parameters)", "", "| eye | leaves of the pinned state | equal in my copy's unchanged run | leaves of the pinned node table | equal | leaves that differ |", "|---|---|---|---|---|---|"]
for seed in map(int, sys.argv[1:]):
    with np.errstate(all="ignore"):
        state = plexus.run(seed, {})
    nodes = network.vessel_network(state, seed)
    pinned = dict(state=digest(state), nodes=digest(nodes))
    mine = json.loads((WORK / "digests" / f"{seed}__U.json").read_text())
    s_equal = sum(1 for k, v in pinned["state"].items() if mine["state"].get(k) == v)
    n_equal = sum(1 for k, v in pinned["nodes"].items() if mine["nodes"].get(k) == v)
    differ = [k for k, v in pinned["state"].items() if mine["state"].get(k) != v] + ["nodes" + k for k, v in pinned["nodes"].items() if mine["nodes"].get(k) != v]
    lines.append(f"| {seed} | {len(pinned['state'])} | {s_equal} | {len(pinned['nodes'])} | {n_equal} | {', '.join(differ[:8]) or 'none'}{' ...' if len(differ) > 8 else ''} ({len(differ)}) |")
    print(lines[-1], flush=True)
(WORK / "pinned_against_copy.md").write_text("\n".join(lines) + "\n")
