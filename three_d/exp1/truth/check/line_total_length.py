"""How much centre line lies in a voxel that is marked as on a centre line?

Usage: line_total_length.py OUT_JSON EYE   (a simulated prototype eye at 3 mm, angiovue_3mm)

Every axis is walked in steps of 0.02 um; a voxel's length of centre line is the number of
steps that fall in it times the step, all pieces together.
"""

from __future__ import annotations

import json
import sys
from typing import Any

import numpy as np

from common import prefix_of, read_scene

import tubes as tb  # noqa: E402

STEP = 0.02


def measure(eye: int) -> dict[str, Any]:
    scene = read_scene(prefix_of(eye), "angiovue_3mm")
    grid, pieces = scene.grid, scene.pieces
    fine = float(grid.fine_um)
    a = np.column_stack([pieces.start * fine, pieces.depth_um[:, 0]])
    b = np.column_stack([pieces.end * fine, pieces.depth_um[:, 1]])
    tubes, plane = tb.of_scene(scene)
    truth = tb.draw(tubes, plane)
    low_um, pitch, scans = plane.margin * plane.fine_um, plane.pitch_um, plane.a_scans
    long = np.linalg.norm(b - a, axis=1)
    samples = np.maximum(np.ceil(long / STEP).astype(np.int64), 1)
    found: dict[str, Any] = {"eye": eye, "preset": "angiovue_3mm", "step_um": STEP}
    grids = {
        "model": (tb.model_grid(truth, scene), tb.CELL_UM * grid.k_top, tb.CELL_UM),
        "experiment": (tb.experiment_grid(truth, scene), 0.0, tb.EXPERIMENT_STEP_UM),
    }
    for name, (made, first_um, step_um) in grids.items():
        count = made["line"].shape[0]
        length = np.zeros(count * scans * scans)
        for begin in range(0, len(long), 2000):
            some = np.arange(begin, min(begin + 2000, len(long)))
            which = np.repeat(some, samples[some])
            place = np.arange(len(which)) - np.repeat(
                np.cumsum(samples[some]) - samples[some], samples[some]
            )
            t = (place + 0.5) / samples[which]
            at = a[which] + t[:, None] * (b[which] - a[which])
            j = np.floor((at[:, 0] - low_um) / pitch).astype(np.int64)
            i = np.floor((at[:, 1] - low_um) / pitch).astype(np.int64)
            k = np.floor((at[:, 2] - first_um) / step_um).astype(np.int64)
            ok = (i >= 0) & (i < scans) & (j >= 0) & (j < scans) & (k >= 0) & (k < count)
            voxel = (k[ok] * scans + i[ok]) * scans + j[ok]
            length += np.bincount(
                voxel, weights=(long[which] / samples[which])[ok], minlength=len(length)
            )
        on = made["line"].reshape(-1) >= 0
        of_line = length[on]
        capillary = made["kind"].reshape(-1)[on] == 3
        found[name] = {
            "voxels_on_a_centre_line": int(on.sum()),
            "centre_line_mm_in_them": float(of_line.sum()) / 1000.0,
            "centre_line_mm_in_voxels_not_marked": float(length[~on].sum()) / 1000.0,
            "share_with_less_than_0p1_um": float((of_line < 0.1).mean()),
            "share_with_less_than_1_um": float((of_line < 1.0).mean()),
            "share_with_less_than_2p5_um": float((of_line < 2.5).mean()),
            "median_um": float(np.median(of_line)),
            "of_capillary_voxels_share_with_less_than_1_um": float(
                (of_line[capillary] < 1.0).mean()
            ),
            "mean_lumen_share_where_less_than_1_um": float(
                made["lumen"].reshape(-1)[on][of_line < 1.0].mean()
            ),
            "mean_lumen_share_where_1_um_or_more": float(
                made["lumen"].reshape(-1)[on][of_line >= 1.0].mean()
            ),
        }
        print(name, json.dumps(found[name]), flush=True)
    return found


if __name__ == "__main__":
    result = {"script": "check/line_total_length.py"}
    result.update(measure(int(sys.argv[2])))
    json.dump(result, open(sys.argv[1], "w"), indent=1)
