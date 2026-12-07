"""How many tubes every tube field of the cache holds and how long they are, from the
network files of the fields (protocol, 2.8; addendum 2, 1.1 and 8.6): printed by the gate
for the report, beside S4, and read by no rule.

    PYTHONPATH=../src_octa/src /opt/vev/bin/python -B tube_lengths.py [OUT_JSON]

A tube is a chain of pieces: a new tube begins where a piece does not start at the node
at which the piece before it ends. A drawn length below 30 um is set to 30 um, so a tube
"at 30 um" is one of exactly three pieces of 10 um. Simulated fields only; no file of an
eye is opened.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

import places

SHORTEST_UM = 30.0
PIECE_UM = 10.0
WITHIN_UM = 0.01


def tubes_of(prefix: str | Path) -> dict[str, Any]:
    """The number of tubes of a tube field, the share of them at 30 um, the share that
    are shorter, and their mean length."""
    nodes = pd.read_parquet(str(prefix) + "_nodes.parquet")
    segments = pd.read_parquet(str(prefix) + "_segments.parquet")
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    place = nodes[["x", "y", "depth"]].to_numpy()
    piece_um = np.linalg.norm(place[a] - place[b], axis=1) * 1000.0
    begins = np.ones(len(a), dtype=bool)
    begins[1:] = a[1:] != b[:-1]
    tube = np.cumsum(begins) - 1
    length_um = np.bincount(tube, weights=piece_um)
    pieces = np.bincount(tube)
    at_30 = (pieces == 3) & (np.abs(length_um - SHORTEST_UM) <= WITHIN_UM)
    return {
        "tubes": int(len(length_um)),
        "pieces": int(len(a)),
        "share_of_tubes_at_30_um": round(float(at_30.mean()), 4),
        "share_of_tubes_shorter_than_30_um": round(
            float((length_um < SHORTEST_UM - WITHIN_UM).mean()), 4
        ),
        "mean_length_um": round(float(length_um.mean()), 1),
    }


def of_the_cache() -> dict[str, dict[str, Any]]:
    """Every tube field whose network the cache holds, by its number."""
    found = {}
    for path in sorted((places.cache_root() / "tubes").glob("field*_segments.parquet")):
        field = path.name[len("field") : -len("_segments.parquet")]
        found[field] = tubes_of(str(path)[: -len("_segments.parquet")])
    return found


def main() -> int:
    places.guard("gate")
    found = of_the_cache()
    text = json.dumps(found, indent=1)
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
