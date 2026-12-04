"""Grow the eyes of the engineering trial once and put them in the cache of every prototype copy.

    python grow_eyes.py SEED [SEED ...]

Every prototype reads (state, node table) from ../cache/eye<seed>.pkl of its own folder. The
mesh and the units prototype cache the state without its generator, the growth prototype with it;
the same is written here, so that all three build on one and the same grown eye.
"""

from __future__ import annotations

import json
import pickle
import resource
import sys
import time
from pathlib import Path

import numpy as np

from vivarium_eye_vessels.retina import network, plexus

HERE = Path(__file__).resolve().parent.parent


def main() -> None:
    record = {}
    for seed in map(int, sys.argv[1:]):
        start = time.time()
        cpu = time.process_time()
        state = plexus.run(seed)
        grown = time.time() - start
        nodes = network.vessel_network(state, seed)
        drawn = time.time() - start - grown
        without = {k: v for k, v in state.items() if k != "rng"}
        (HERE / "eyes").mkdir(exist_ok=True)
        with open(HERE / "eyes" / f"eye{seed}_full.pkl", "wb") as handle:
            pickle.dump((state, nodes), handle)
        for design, payload in (("mesh", without), ("units", without), ("growth", state)):
            cache = HERE / design / "cache"
            cache.mkdir(parents=True, exist_ok=True)
            with open(cache / f"eye{seed}.pkl", "wb") as handle:
                pickle.dump((payload, nodes), handle)
        anat = state["anat"]
        pts = state["pts"]
        record[seed] = dict(
            seconds_growth=round(grown, 1),
            seconds_geometry=round(drawn, 1),
            cpu_s=round(time.process_time() - cpu, 1),
            sites=int(len(pts)),
            nodes=int(len(nodes)),
            disc=[float(anat["disc"][0]), float(anat["disc"][1])],
            disc_radius=float(anat["disc_radius"]),
            eye={k: float(v) for k, v in anat["eye"].items()},
            faz={k: (float(v) if not isinstance(v, list) else [[float(a), float(b)] for a, b in v]) for k, v in anat["faz"].items()},
            extent=[float(pts[:, 0].min()), float(pts[:, 0].max()), float(pts[:, 1].min()), float(pts[:, 1].max())],
            shared_edges_left=int(state.get("shared_edges_left", -1)),
            index_is_range=bool(np.array_equal(nodes.index.to_numpy(), np.arange(len(nodes)))),
            peak_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0),
        )
        print(seed, json.dumps(record[seed]), flush=True)
    path = HERE / "eyes" / "eyes.json"
    old = json.loads(path.read_text()) if path.exists() else {}
    old.update({str(k): v for k, v in record.items()})
    path.write_text(json.dumps(old, indent=1) + "\n")


if __name__ == "__main__":
    main()
