"""Make the network of one field of one eye in the interchange format.

    python make_network.py SEED CENTRE_X CENTRE_Y SIDE_MM OUT_PREFIX [CACHE_DIR]

Prints the time and the peak resident memory of the process.
"""

from __future__ import annotations

import json
import resource
import sys
import time
from pathlib import Path

import interchange as ix
from beds import Field
from grow_eye import grown


def make(seed: int, centre: tuple[float, float], side: float, prefix: str, cache: str, verbose: bool = True,
         params: dict | None = None) -> dict:
    started = time.time()
    state, table = grown(seed, cache)
    grown_in = time.time() - started
    field = Field(state, table, seed, centre, side, params=params, verbose=verbose)
    nodes, segments, meta = field.build()
    built_in = time.time() - started - grown_in
    meta["cost"] = dict(
        eye_s=round(grown_in, 1),
        field_s=round(built_in, 1),
        cpu_s=round(sum(resource.getrusage(resource.RUSAGE_SELF)[:2]), 1),
        peak_memory_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024),
        nodes=int(len(nodes)),
        segments=int(len(segments)),
    )
    ix.save(prefix, nodes, segments, meta)
    return meta


if __name__ == "__main__":
    seed, cx, cy, side, prefix = int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
    cache = sys.argv[6] if len(sys.argv) > 6 else str(Path(__file__).resolve().parent.parent / "cache")
    meta = make(seed, (cx, cy), side, prefix, cache)
    print(json.dumps({k: meta[k] for k in ("cost", "timing_s", "notes", "bed_traits", "layer_traits")}, indent=1, default=float))
    nodes, segments, _ = ix.load(prefix)
    print(ix.length_per_area(nodes, segments, (cx, cy), side).round(2).to_string(index=False))
