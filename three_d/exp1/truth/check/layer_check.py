"""The layer of every voxel and the frame of the arrays, on one eye.

Usage: layer_check.py OUT_JSON EYE   (a simulated prototype eye at 3 mm, angiovue_3mm)

1. The frame: a node of the network at (x, y) mm lies in the voxel whose row and column the
   tubes give it. Is the centre of that A-scan, by the grid of the instrument, within half
   an A-scan of the node? (A flipped or swapped axis would fail.)
2. The layer of every voxel of both grids, counted again from the surfaces one A-scan at a
   time.
"""

from __future__ import annotations

import json
import sys
from typing import Any

import numpy as np

from common import prefix_of, read_scene, read_tables

import tubes as tb  # noqa: E402


def measure(eye: int) -> dict[str, Any]:
    nodes, segments, meta, surfaces = read_tables(prefix_of(eye))
    scene = read_scene(prefix_of(eye), "angiovue_3mm")
    grid, pieces = scene.grid, scene.pieces
    tubes, plane = tb.of_scene(scene)
    truth = tb.draw(tubes, plane)
    low, pitch = plane.margin * plane.fine_um, plane.pitch_um
    found: dict[str, Any] = {"eye": eye, "preset": "angiovue_3mm"}
    # 1. the frame, from the node table itself
    x = nodes["x"].to_numpy(dtype=np.float64)[pieces.nodes[:, 0]]
    y = nodes["y"].to_numpy(dtype=np.float64)[pieces.nodes[:, 0]]
    depth = nodes["depth"].to_numpy(dtype=np.float64)[pieces.nodes[:, 0]] * 1000.0
    j = np.floor((tubes.a_um[:, 0] - low) / pitch).astype(np.int64)
    i = np.floor((tubes.a_um[:, 1] - low) / pitch).astype(np.int64)
    inside = (i >= 0) & (i < grid.a_scans) & (j >= 0) & (j < grid.a_scans)
    off_x = np.abs(grid.x_mm()[j[inside]] - x[inside]) * 1000.0
    off_y = np.abs(grid.y_mm()[i[inside]] - y[inside]) * 1000.0
    found["frame"] = {
        "nodes_in_field": int(inside.sum()),
        "largest_distance_to_the_a_scan_centre_um": [float(off_x.max()), float(off_y.max())],
        "half_an_a_scan_um": pitch / 2.0,
        "depth_same_as_node_table": bool(np.array_equal(tubes.a_um[:, 2], depth)),
        "row_0_is_superior": bool(grid.y_mm()[0] > grid.y_mm()[-1]),
        "column_0_has_the_smallest_x": bool(grid.x_mm()[0] < grid.x_mm()[-1]),
    }
    # 2. the layers
    grids = {
        "model": tb.model_grid(truth, scene),
        "experiment": tb.experiment_grid(truth, scene),
    }
    for name, made in grids.items():
        names = [str(n) for n in made["surfaces"]]
        centres = float(made["top_um"]) + float(made["step_um"]) * (
            np.arange(len(made["lumen"])) + 0.5
        )
        wrong = 0
        for row in range(grid.a_scans):
            xs = grid.x_mm()
            ys = np.full(grid.a_scans, grid.y_mm()[row])
            at = np.stack(
                [np.asarray(scene.surfaces.boundary(n, xs, ys), float) for n in names]
            )
            count = (centres[:, None, None] >= at[None]).sum(axis=1)
            wrong += int((count != made["layer"][:, row, :]).sum())
        has = made["lumen"] > 0
        found[name] = {
            "surfaces": names,
            "voxels": int(made["layer"].size),
            "layers_that_differ": wrong,
            "lumen_voxels_by_layer": {
                tb.LAYER_NAMES[n]: int((has & (made["layer"] == n)).sum())
                for n in range(len(names) + 1)
                if (has & (made["layer"] == n)).any()
            },
        }
    return found


if __name__ == "__main__":
    result = {"script": "check/layer_check.py"}
    result.update(measure(int(sys.argv[2])))
    json.dump(result, open(sys.argv[1], "w"), indent=1)
    print(json.dumps(result, indent=1))
