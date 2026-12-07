"""Count the depth cells of a scene for several presets on one reference network. No scan is taken.

Usage: count_cells.py PREFIX OUT_JSON PRESET [PRESET ...]
"""
import json
import sys
import time

import numpy as np
import pandas as pd

from vivarium_eye_vessels.octa import presets, raster, scene, surfaces

prefix, out, names = sys.argv[1], sys.argv[2], sys.argv[3:]
nodes0 = pd.read_parquet(prefix + "_nodes.parquet")
segments0 = pd.read_parquet(prefix + "_segments.parquet")
meta0 = json.load(open(prefix + ".json"))
layer_grid = dict(np.load(prefix + "_layers.npz"))
try:
    scene.check_network(nodes0, segments0, meta0)
    nodes, segments, meta, surf = nodes0, segments0, meta0, surfaces.from_layer_grid(layer_grid)
except Exception:
    nodes, segments, meta, surf = scene.legacy_network(nodes0, segments0, meta0, layer_grid=layer_grid)

found = {"prefix": prefix.rsplit("/", 1)[-1], "segments": int(len(segments)), "presets": {}}
for name in names:
    preset = presets.PRESETS[name]
    t0, c0 = time.time(), time.process_time()
    made = scene.build_scene(nodes, segments, meta, surf, preset)
    grid = made.grid
    occupied = np.flatnonzero(made.occupied)
    lowest = {slab: float(s.bottom_um.max()) for slab, s in made.slabs.items()}
    entry = {
        "scene_s_wall_cpu": [round(time.time() - t0, 2), round(time.process_time() - c0, 2)],
        "a_scans": grid.a_scans,
        "volumes": preset.volumes,
        "pitch_um": round(grid.pitch_um, 3),
        "fine_side_px": grid.side_px,
        "cells": grid.cells,
        "k_top": grid.k_top,
        "k_bottom": grid.k_bottom,
        "depth_um": [raster.DZ_UM * grid.k_top, raster.DZ_UM * grid.k_bottom],
        "cells_with_lumen": int(len(occupied)),
        "cells_with_lumen_first_last": [int(grid.k_top + occupied[0]), int(grid.k_top + occupied[-1])],
        "pieces": len(made.pieces),
        "pieces_over_15um": int(made.counts["segments_over_15um"]),
        "scene_sparse_bytes": int(made.nbytes),
        "slab_bottom_max_um": {k: round(v, 1) for k, v in lowest.items()},
        "slab_cells_mean": {
            slab: round(float((s.end.astype(int) - s.first.astype(int)).mean()), 2)
            for slab, s in made.slabs.items()
        },
        "voxels_all_cells": int(grid.cells * grid.a_scans * grid.a_scans),
        "voxels_cells_with_lumen": int(len(occupied) * grid.a_scans * grid.a_scans),
    }
    # the surfaces of the layer model at the A-scans: how thick the retina is in the field
    x, y = np.meshgrid(grid.x_mm(), grid.y_mm())
    for surface in ("ILM", "OPL_ONL", "RPE", "BM"):
        try:
            depth = surf.boundary(surface, x, y)
            entry[f"surface_{surface}_um_min_max"] = [round(float(depth.min()), 1), round(float(depth.max()), 1)]
        except Exception as problem:
            entry[f"surface_{surface}_um_min_max"] = str(problem)[:80]
    found["presets"][name] = entry
    del made
json.dump(found, open(out, "w"), indent=1)
for name, entry in found["presets"].items():
    print(name, json.dumps(entry))
