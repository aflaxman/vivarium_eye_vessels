"""Grow eyes with the package and keep (state without its generator, node table) where the
copies of the three prototypes look for a grown eye. The judge's own files."""
from __future__ import annotations

import pickle
import sys
import time

from paths import WORK
from vivarium_eye_vessels.retina import network, plexus

cache = WORK / "build" / "cache_shared"
for seed in [int(s) for s in sys.argv[1:]]:
    path = cache / f"eye{seed}.pkl"
    if path.exists():
        continue
    start = time.time()
    state = plexus.run(seed)
    nodes = network.vessel_network(state, seed)
    keep = {k: v for k, v in state.items() if k != "rng"}
    with open(path, "wb") as handle:
        pickle.dump((keep, nodes), handle)
    print(seed, round(time.time() - start, 1), "s", flush=True)
