"""The highest and the lowest wall of a lumen in each of the eight 3 mm networks, from the
tables alone (field and margin): does a grid from 0 to 200 um below the ILM hold them?

Usage: walls.py OUT_JSON
"""

from __future__ import annotations

import json
import sys

import numpy as np

from common import prefix_of, read_tables

found = {"script": "check/walls.py", "eyes": {}}
for eye in range(6001, 6009):
    nodes, segments, meta, surfaces = read_tables(prefix_of(eye))
    depth = nodes["depth"].to_numpy(dtype=np.float64) * 1000.0
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    r = segments["radius"].to_numpy(dtype=np.float64) * 1000.0
    top = np.minimum(depth[a], depth[b]) - r
    bottom = np.maximum(depth[a], depth[b]) + r
    found["eyes"][str(eye)] = {
        "pieces": int(len(r)),
        "highest_wall_um": round(float(top.min()), 2),
        "lowest_wall_um": round(float(bottom.max()), 2),
        "thinnest_lumen_um": round(2.0 * float(r.min()), 3),
        "widest_lumen_um": round(2.0 * float(r.max()), 2),
        "pieces_of_0p2_um_radius_or_less": int((r <= 0.2).sum()),
    }
    print(eye, found["eyes"][str(eye)], flush=True)
json.dump(found, open(sys.argv[1], "w"), indent=1)
