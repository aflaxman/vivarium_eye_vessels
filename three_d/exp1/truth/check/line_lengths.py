"""For every voxel on a centre line: how much of the axis of the piece it names lies in it.

Usage: line_lengths.py OUT_JSON EYE   (a simulated prototype eye at 3 mm, angiovue_3mm)

The box of the voxel is cut out of the axis by the plain rule for a straight line and a box
(the stretch of the line's parameter that lies between each pair of faces).
"""

from __future__ import annotations

import json
import sys
from typing import Any

import numpy as np

from common import prefix_of, read_scene

import tubes as tb  # noqa: E402


def inside_box(a: np.ndarray, b: np.ndarray, low: np.ndarray, high: np.ndarray) -> np.ndarray:
    """Length of each straight piece from a to b that lies in its box, um."""
    t0, t1 = np.zeros(len(a)), np.ones(len(a))
    d = b - a
    for axis in range(3):
        moving = d[:, axis] != 0
        with np.errstate(all="ignore"):
            one = (low[:, axis] - a[:, axis]) / d[:, axis]
            two = (high[:, axis] - a[:, axis]) / d[:, axis]
        within = (a[:, axis] >= low[:, axis]) & (a[:, axis] <= high[:, axis])
        t0 = np.where(moving, np.maximum(t0, np.minimum(one, two)), np.where(within, t0, 2.0))
        t1 = np.where(moving, np.minimum(t1, np.maximum(one, two)), t1)
    return np.linalg.norm(d, axis=1) * np.clip(t1 - t0, 0.0, None)


def measure(eye: int) -> dict[str, Any]:
    scene = read_scene(prefix_of(eye), "angiovue_3mm")
    grid, pieces = scene.grid, scene.pieces
    fine = float(grid.fine_um)
    a = np.column_stack([pieces.start * fine, pieces.depth_um[:, 0]])
    b = np.column_stack([pieces.end * fine, pieces.depth_um[:, 1]])
    tubes, plane = tb.of_scene(scene)
    truth = tb.draw(tubes, plane)
    row_to_piece = np.full(int(pieces.row.max()) + 1, -1, dtype=np.int64)
    row_to_piece[pieces.row] = np.arange(len(pieces.row))
    low_um, pitch = plane.margin * plane.fine_um, plane.pitch_um
    found: dict[str, Any] = {"eye": eye, "preset": "angiovue_3mm"}
    grids = {
        "model": (tb.model_grid(truth, scene), tb.CELL_UM * grid.k_top, tb.CELL_UM),
        "experiment": (tb.experiment_grid(truth, scene), 0.0, tb.EXPERIMENT_STEP_UM),
    }
    for name, (made, first_um, step_um) in grids.items():
        at = np.argwhere(made["line"] >= 0)
        piece = row_to_piece[made["line"][made["line"] >= 0]]
        low = np.column_stack(
            [
                low_um + at[:, 2] * pitch,
                low_um + at[:, 1] * pitch,
                first_um + at[:, 0] * step_um,
            ]
        )
        high = low + np.array([pitch, pitch, step_um])
        long = inside_box(a[piece], b[piece], low, high)
        whole = np.linalg.norm(b[piece] - a[piece], axis=1)
        found[name] = {
            "voxels_on_a_centre_line": int(len(at)),
            "named_piece_does_not_pass_the_box": int((long <= 0).sum()),
            "passes_for_less_than_1e-6_um": int(((long > 0) & (long < 1e-6)).sum()),
            "passes_for_less_than_0p05_um": int((long < 0.05).sum()),
            "passes_for_less_than_1_um": int((long < 1.0).sum()),
            "of_them_pieces_shorter_than_1_um": int(((long < 1.0) & (whole < 1.0)).sum()),
            "shortest_passage_um": float(long.min()),
            "median_passage_um": float(np.median(long)),
        }
        print(name, json.dumps(found[name]), flush=True)
    return found


if __name__ == "__main__":
    result = {"script": "check/line_lengths.py"}
    result.update(measure(int(sys.argv[2])))
    json.dump(result, open(sys.argv[1], "w"), indent=1)
