"""Grow an eye and cache its growth state and node table (the package is only read)."""
from __future__ import annotations

import pickle
import sys
import time
from pathlib import Path

CACHE = Path(__file__).resolve().parent.parent / "cache"


def grown(seed: int):
    """(state, nodes) of the eye of ``seed``, from the cache or grown now."""
    from vivarium_eye_vessels.retina import network, plexus

    path = CACHE / f"eye{seed}.pkl"
    if path.is_symlink() and not path.exists():
        raise FileNotFoundError(f"{path} is a link to a cache of another stage that is gone: nothing is written through it")
    if path.exists():
        with open(path, "rb") as handle:
            return pickle.load(handle)
    start = time.time()
    state = plexus.run(seed)
    nodes = network.vessel_network(state, seed)
    state = dict(state)
    state.pop("rng", None)
    CACHE.mkdir(parents=True, exist_ok=True)
    with open(path, "wb") as handle:
        pickle.dump((state, nodes), handle)
    print(f"grew eye {seed} in {time.time() - start:.1f} s", file=sys.stderr)
    return state, nodes


if __name__ == "__main__":
    for seed in sys.argv[1:]:
        grown(int(seed))
