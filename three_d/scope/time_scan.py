"""Time one scan of a reference network and count what the scene and the shot hold in depth.

Usage: time_scan.py PREFIX PRESET OUT_JSON [SEED]

Reads a purely simulated network (the prototype's files), builds a scene, takes one scan of
the kind of render_field.py (Acquisition(motion=0.0)) and its labels, and counts cells and
bytes. Writes numbers only (a JSON file); no array is kept.
"""
import json
import resource
import sys
import time

import numpy as np
import pandas as pd

from vivarium_eye_vessels.octa import acquire, labels, presets, randomise, raster, scene, surfaces

prefix, preset_name, out = sys.argv[1], sys.argv[2], sys.argv[3]
seed = int(sys.argv[4]) if len(sys.argv) > 4 else 1
found: dict = {"prefix": prefix.rsplit("/", 1)[-1], "preset": preset_name, "seed": seed}


def cpu() -> float:
    return time.process_time()


def peak_mb() -> float:
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0


nodes = pd.read_parquet(prefix + "_nodes.parquet")
segments = pd.read_parquet(prefix + "_segments.parquet")
meta = json.load(open(prefix + ".json"))
layer_grid = dict(np.load(prefix + "_layers.npz"))
preset = presets.PRESETS[preset_name]
found["network"] = {"nodes": int(len(nodes)), "segments": int(len(segments))}
found["layer_grid"] = {key: list(map(int, value.shape)) for key, value in layer_grid.items()}
try:
    scene.check_network(nodes, segments, meta)
    surf = surfaces.from_layer_grid(layer_grid)
    found["read_as"] = "exchange format"
except Exception as problem:  # the prototype's files are of before the format
    found["read_as"] = "legacy_network: " + str(problem)[:160]
    nodes, segments, meta, surf = scene.legacy_network(nodes, segments, meta, layer_grid=layer_grid)

t0, c0 = time.time(), cpu()
made = scene.build_scene(nodes, segments, meta, surf, preset)
found["scene_s"] = {"wall": round(time.time() - t0, 2), "cpu": round(cpu() - c0, 2)}
grid = made.grid
occupied = np.flatnonzero(made.occupied)
found["grid"] = {
    "a_scans": grid.a_scans,
    "field_mm": grid.field_mm,
    "pitch_um": round(grid.pitch_um, 4),
    "fine_um": round(grid.fine_um, 4),
    "fine_side_px": grid.side_px,
    "k_top": grid.k_top,
    "k_bottom": grid.k_bottom,
    "cells": grid.cells,
    "depth_from_um": raster.DZ_UM * grid.k_top,
    "depth_to_um": raster.DZ_UM * grid.k_bottom,
    "cells_with_lumen": int(len(occupied)),
    "first_cell_with_lumen": int(grid.k_top + occupied[0]),
    "last_cell_with_lumen": int(grid.k_top + occupied[-1]),
}
found["pieces"] = {
    "in_scene": len(made.pieces),
    "by_kind": {str(k): int((made.pieces.kind == k).sum()) for k in np.unique(made.pieces.kind)},
    "by_bed": {str(b): int((made.pieces.bed == b).sum()) for b in np.unique(made.pieces.bed)},
    "depth_um_min": round(float(made.pieces.depth_um.min()), 2),
    "depth_um_max": round(float(made.pieces.depth_um.max()), 2),
    "radius_um_min": round(float(made.pieces.radius_um.min()), 3),
    "radius_um_max": round(float(made.pieces.radius_um.max()), 3),
}
found["scene_bytes"] = {
    "nbytes_sparse": int(made.nbytes),
    "dense_one_array_cells_x_fine": int(grid.cells * grid.side_px * grid.side_px),
}
found["counts"] = {k: (dict(v) if hasattr(v, "items") else v) for k, v in made.counts.items()}
found["slabs"] = {}
for name, slab in made.slabs.items():
    found["slabs"][name] = {
        "top_um_min_max": [round(float(slab.top_um.min()), 1), round(float(slab.top_um.max()), 1)],
        "bottom_um_min_max": [round(float(slab.bottom_um.min()), 1), round(float(slab.bottom_um.max()), 1)],
        "first_cell_min_max": [int(slab.first.min()), int(slab.first.max())],
        "end_cell_min_max": [int(slab.end.min()), int(slab.end.max())],
        "cells_per_a_scan_mean": round(float((slab.end.astype(int) - slab.first.astype(int)).mean()), 2),
    }
found["notes"] = list(made.notes)
found["peak_mb_after_scene"] = round(peak_mb(), 1)

kind = randomise.Acquisition(motion=0.0)
t0, c0 = time.time(), cpu()
shot = acquire.acquire(made, seed, kind)
found["first_scan_s"] = {"wall": round(time.time() - t0, 2), "cpu": round(cpu() - c0, 2)}
t0, c0 = time.time(), cpu()
shot2 = acquire.acquire(made, seed + 1, kind)
found["second_scan_s"] = {"wall": round(time.time() - t0, 2), "cpu": round(cpu() - c0, 2)}
found["pictures"] = {name: list(picture.shape) for name, picture in shot.images.items()}
found["raw"] = {name: list(picture.shape) for name, picture in shot.raw.items()}
found["volumes"] = preset.volumes
found["record_counts"] = json.loads(json.dumps(shot.record["counts"], default=float))
found["plateau_gain"] = float(shot.record["plateau_gain"])
found["peak_mb_after_scans"] = round(peak_mb(), 1)

# what the scene keeps of the cells at the A-scans (one beam, each fast axis)
sampled = acquire.cells_at_a_scans(made, acquire.beam_um(preset, kind), 0)
found["sampled"] = {
    "shape_cells_rows_columns": list(map(int, sampled.signal.shape)),
    "dtype": str(sampled.signal.dtype),
    "bytes_signal": int(sampled.signal.nbytes),
    "bytes_signal_lumen_looks": int(sampled.signal.nbytes + sampled.lumen.nbytes + sampled.looks.nbytes),
    "cells_first_last": [int(sampled.cells[0]), int(sampled.cells[-1])],
    "share_of_voxels_with_signal": round(float((sampled.signal > 0).mean()), 4),
    "share_of_voxels_with_lumen_above_half": round(float((sampled.lumen > 0.5).mean()), 5),
}

t0, c0 = time.time(), cpu()
made_labels = labels.labels(made, shot, policies=False)
found["labels_s"] = {"wall": round(time.time() - t0, 2), "cpu": round(cpu() - c0, 2)}
found["labels"] = {name: [str(a.dtype), list(a.shape)] for name, a in sorted(made_labels.items())}
found["labels_bytes"] = int(sum(a.nbytes for a in made_labels.values()))
found["peak_mb_end"] = round(peak_mb(), 1)

json.dump(found, open(out, "w"), indent=1)
print(json.dumps(found, indent=1))
