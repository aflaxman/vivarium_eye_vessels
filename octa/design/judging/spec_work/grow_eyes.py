"""Grow eyes with the package (read only) and keep what the experiments need.

    python grow_eyes.py SEED [SEED ...]
"""
import pickle
import sys
import time
from pathlib import Path

import numpy as np

from vivarium_eye_vessels.retina import ARTERY, VEIN, network, plexus

OUT = Path(__file__).resolve().parent / "eyes"
for seed in [int(s) for s in sys.argv[1:]]:
    target = OUT / f"eye{seed}.pkl"
    if target.exists():
        continue
    t = time.time()
    state = plexus.run(seed)
    nodes = network.vessel_network(state, seed)
    keep = dict(
        seed=seed,
        anat=state["anat"],
        pts=state["pts"],
        weight=np.asarray(state["mesh"]["weight"]),
        is_disc=np.asarray(state["mesh"]["is_disc"]),
        par={k: np.asarray(state["trees"][k].par) for k in (ARTERY, VEIN)},
        flow={k: np.asarray(state["trees"][k].flow) for k in (ARTERY, VEIN)},
        nodes=nodes,
    )
    with open(target, "wb") as handle:
        pickle.dump(keep, handle)
    print(seed, "grown in", round(time.time() - t, 1), "s", len(nodes), "nodes", flush=True)
