"""The node table of an eye, grown once with the pinned engine and kept (read only afterwards).

    node_table(seed) -> DataFrame (x, y, parent, radius, vtype, flow, site; attrs["anat"])

Nothing here changes an eye: the engine is run as it is and its output is stored.
"""
from __future__ import annotations

import pickle
import sys
import time
from pathlib import Path

import pandas as pd

CACHE = Path(__file__).resolve().parent.parent / "work" / "eyes"


def node_table(seed: int) -> pd.DataFrame:
    path = CACHE / f"eye{int(seed)}.pkl"
    if path.exists():
        with open(path, "rb") as handle:
            return pickle.load(handle)
    from vivarium_eye_vessels.retina import network, plexus

    start = time.time()
    state = plexus.run(int(seed))
    nodes = network.vessel_network(state, int(seed))
    CACHE.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    with open(tmp, "wb") as handle:
        pickle.dump(nodes, handle)
    tmp.rename(path)
    print(f"grew eye {seed} in {time.time() - start:.1f} s ({len(nodes)} nodes)", file=sys.stderr, flush=True)
    return nodes


if __name__ == "__main__":
    for s in sys.argv[1:]:
        node_table(int(s))
