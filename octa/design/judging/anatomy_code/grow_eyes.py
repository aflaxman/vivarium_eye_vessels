"""Grow the eyes of the judged networks with the package and keep their node tables."""

from __future__ import annotations

import json
import sys
import time

import numpy as np

from paths import WORK
from vivarium_eye_vessels.retina import network, plexus

out = WORK / "eyes"
out.mkdir(parents=True, exist_ok=True)
for seed in [int(s) for s in sys.argv[1:]] or [2001, 57]:
    target = out / f"eye{seed}_nodes.parquet"
    if target.exists():
        print(seed, "cached")
        continue
    t0 = time.time()
    state = plexus.run(seed)
    nodes = network.vessel_network(state, seed)
    anat = state["anat"]
    nodes.to_parquet(target)
    description = {
        "seed": seed,
        "disc": [float(v) for v in anat["disc"]],
        "disc_radius": float(anat["disc_radius"]),
        "fovea": [float(v) for v in anat["fovea"]],
        "cup_radius": float(anat["cup_radius"]),
        "eye": {k: float(v) for k, v in anat["eye"].items()},
        "anat_keys": sorted(anat.keys()),
        "n_sites": int(len(state["pts"])),
        "rows": int(len(nodes)),
        "columns": list(nodes.columns),
    }
    (out / f"eye{seed}.json").write_text(json.dumps(description, indent=1) + "\n")
    np.save(out / f"eye{seed}_sites.npy", np.asarray(state["pts"], float))
    print(seed, "grown in", round(time.time() - t0, 1), "s;", len(nodes), "rows; thinnest", round(2000 * float(nodes.radius[nodes.parent >= 0].min()), 2), "um; anat keys", sorted(anat.keys()))
