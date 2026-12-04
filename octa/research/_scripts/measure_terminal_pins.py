"""Section 2.6: do terminals lie on their tissue sites?

The path model pins the ends of vessels (retina/geometry.py:757). This script counts
the terminals of each eye that lie more than 1 um from their site all the same, and
shows what moves them: with geometry._remove_crossings replaced by a function that
does nothing, the table is drawn again and the count repeated. Only this process is
patched; nothing is written to the package.

Usage: measure_terminal_pins.py [SEED ...]; writes cache/terminal_pins.json
"""

from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd

import common as c
from vivarium_eye_vessels.retina import geometry

MOVED_UM = 1.0


def terminal_displacement_um(state: dict, nodes: pd.DataFrame) -> np.ndarray:
    """Distance of every terminal of the node table from the tissue site it names."""
    parent = nodes["parent"].to_numpy()
    has_child = np.zeros(len(nodes), bool)
    has_child[nodes.index.get_indexer(parent[parent >= 0])] = True
    terminal = ~has_child & (parent >= 0)
    site = nodes["site"].to_numpy()[terminal]
    if (site < 0).any():
        raise ValueError("a terminal that names no tissue site")
    xy = nodes[["x", "y"]].to_numpy()[terminal]
    return np.hypot(*(xy - state["pts"][site]).T) * 1000.0


def main() -> None:
    seeds = [int(s) for s in sys.argv[1:]] or list(range(2001, 2013))
    record: dict = {"moved_means_farther_than_um": MOVED_UM, "eyes": {}}
    original = geometry._remove_crossings
    for seed in seeds:
        state, nodes = c.load(seed)
        d = terminal_displacement_um(state, nodes)
        geometry._remove_crossings = lambda pos, safe, parent, flow: 0
        try:
            plain = geometry.vessel_nodes(state, None)
        finally:
            geometry._remove_crossings = original
        d_plain = terminal_displacement_um(state, plain)
        stats = nodes.attrs["stats"]
        record["eyes"][str(seed)] = {
            "terminals": int(len(d)),
            "terminals_moved": int((d > MOVED_UM).sum()),
            "largest_displacement_um": float(d.max()),
            "nodes_touched_by_the_removal_of_crossings": int(
                stats["artery"]["uncrossed"] + stats["vein"]["uncrossed"]
            ),
            "terminals_moved_without_the_removal_of_crossings": int((d_plain > MOVED_UM).sum()),
            "largest_displacement_without_it_um": float(d_plain.max()),
        }
        print(seed, record["eyes"][str(seed)], flush=True)
    eyes = record["eyes"].values()
    record["terminals_moved_per_eye"] = {
        "mean": float(np.mean([e["terminals_moved"] for e in eyes])),
        "min": int(min(e["terminals_moved"] for e in eyes)),
        "max": int(max(e["terminals_moved"] for e in eyes)),
        "n": len(record["eyes"]),
    }
    record["largest_displacement_um"] = float(max(e["largest_displacement_um"] for e in eyes))
    record["moved_without_the_removal_of_crossings"] = int(
        sum(e["terminals_moved_without_the_removal_of_crossings"] for e in eyes)
    )
    with open(c.CACHE / "terminal_pins.json", "w") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({k: v for k, v in record.items() if k != "eyes"}, indent=1))


if __name__ == "__main__":
    main()
