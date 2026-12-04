"""Stage 1: grow the eyes of the pilot once, for every capillary prototype to build on.

    py.sh 01_grow_eyes.py [SEED ...]        (default: the 32 seeds of common.SEEDS)

Writes work/eyes/eye<seed>.pkl = (state, node table) as plexus.run and network.vessel_network give
them, and work/records/eye<seed>.json. An eye that is there is not grown again.
"""

from __future__ import annotations

import os
import pickle
import sys
import time

import numpy as np

import common as c
from vivarium_eye_vessels.retina import network, plexus


def main() -> None:
    seeds = [int(s) for s in sys.argv[1:]] or list(c.SEEDS)
    c.EYES.mkdir(parents=True, exist_ok=True)
    for seed in seeds:
        path = c.EYES / f"eye{seed}.pkl"
        if path.exists() and (c.RECORDS / f"eye{seed}.json").exists():
            continue
        wall, cpu = time.time(), c.cpu_s()
        state = plexus.run(seed)
        grown = time.time() - wall
        nodes = network.vessel_network(state, seed)
        tmp = path.with_name(path.name + ".tmp")
        with open(tmp, "wb") as handle:
            pickle.dump((state, nodes), handle)
        os.replace(tmp, path)
        anat = state["anat"]
        parent = nodes["parent"].to_numpy()
        is_end = ~np.isin(nodes.index.to_numpy(), parent[parent >= 0])
        diameter_um = 2000.0 * nodes["radius"].to_numpy()
        record = dict(
            seed=seed,
            seconds_growth=round(grown, 1),
            seconds_geometry=round(time.time() - wall - grown, 1),
            cpu_s=round(c.cpu_s() - cpu, 1),
            load=list(os.getloadavg()),
            sites=int(len(state["pts"])),
            nodes=int(len(nodes)),
            index_is_range=bool(np.array_equal(nodes.index.to_numpy(), np.arange(len(nodes)))),
            disc=[float(anat["disc"][0]), float(anat["disc"][1])],
            disc_radius=float(anat["disc_radius"]),
            eye={k: float(v) for k, v in anat["eye"].items()},
            faz_radius_engine=float(anat["faz"]["radius"]),
            shared_edges_left=int(state.get("shared_edges_left", -1)),
            twig_ends=int(is_end.sum()),
            twig_ends_under_12um=int((is_end & (diameter_um < c.TWIG_UM)).sum()),
            thinnest_um=float(diameter_um.min()),
            peak_mb=round(c.peak_mb()),
        )
        c.write_json(c.RECORDS / f"eye{seed}.json", record)
        c.say("eye", seed, {k: record[k] for k in ("seconds_growth", "seconds_geometry", "sites", "nodes", "peak_mb", "load")})


if __name__ == "__main__":
    main()
