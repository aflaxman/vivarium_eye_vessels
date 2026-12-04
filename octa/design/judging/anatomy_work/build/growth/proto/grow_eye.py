"""Grow one eye and cache its growth state and node table (not part of the model: a cache
so that the prototype need not grow an eye for every field).

    python grow_eye.py SEED CACHE_DIR
"""
from __future__ import annotations

import pickle
import resource
import sys
import time
from pathlib import Path

from vivarium_eye_vessels.retina import network, plexus


def grown(seed: int, cache: str | Path) -> tuple[dict, "pd.DataFrame"]:
    cache = Path(cache)
    cache.mkdir(parents=True, exist_ok=True)
    path = cache / f"eye{seed}.pkl"
    if path.exists():
        with open(path, "rb") as handle:
            return pickle.load(handle)
    state = plexus.run(seed)
    nodes = network.vessel_network(state, seed)
    with open(path, "wb") as handle:
        pickle.dump((state, nodes), handle)
    return state, nodes


if __name__ == "__main__":
    started = time.time()
    state, nodes = grown(int(sys.argv[1]), sys.argv[2])
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
    print(f"seed {sys.argv[1]}: {len(state['pts'])} sites, {len(nodes)} nodes, "
          f"{time.time() - started:.1f} s, peak {peak:.0f} MB")
