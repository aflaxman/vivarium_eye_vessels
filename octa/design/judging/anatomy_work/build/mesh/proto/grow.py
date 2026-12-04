"""Grow an eye once and cache its growth state and node table (the package is only read)."""
from __future__ import annotations

import pickle
import sys
import time
from pathlib import Path

from vivarium_eye_vessels.retina import network, plexus

CACHE = Path(__file__).resolve().parent.parent / "cache"


def grown(seed: int, cache: bool = True):
    """(state, node table) of the eye of a seed, from the cache if it is there."""
    path = CACHE / f"eye{seed}.pkl"
    if cache and path.exists():
        with open(path, "rb") as handle:
            return pickle.load(handle)
    state = plexus.run(seed)
    nodes = network.vessel_network(state, seed)
    if cache:
        CACHE.mkdir(parents=True, exist_ok=True)
        keep = {k: v for k, v in state.items() if k != "rng"}
        with open(path, "wb") as handle:
            pickle.dump((keep, nodes), handle)
        return keep, nodes
    return state, nodes


if __name__ == "__main__":
    for seed in map(int, sys.argv[1:]):
        start = time.time()
        state, nodes = grown(seed)
        print(seed, len(state["pts"]), len(nodes), round(time.time() - start, 1), "s")
