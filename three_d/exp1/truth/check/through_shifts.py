"""The voxels of a displaced scan, read again from the fine voxels by a plain rule.

Usage: through_shifts.py OUT_JSON EYE   (a simulated prototype eye at 3 mm, angiovue_3mm)

One moving scan (scan seed 2, motion 3.0). For each of its volumes the experiment's grid
through the shifts of that volume is held against a reading written here: the fine voxels
of the store are laid out as full arrays, and every A-scan sums (for the share) or takes
the widest piece (for the piece) over the sixteen fine columns that begin sy fine rows
above and sx fine columns to the right of its own. That is the rule which the 2D label of
the instrument follows (label_check.py holds it against labels.labels).
"""

from __future__ import annotations

import json
import sys
from typing import Any

import numpy as np

from common import prefix_of, read_scene

from vivarium_eye_vessels.octa import acquire, randomise  # noqa: E402

import tubes as tb  # noqa: E402

F = 4


def measure(eye: int) -> dict[str, Any]:
    scene = read_scene(prefix_of(eye), "angiovue_3mm")
    grid = scene.grid
    tubes, plane = tb.of_scene(scene)
    truth = tb.draw(tubes, plane)
    shot = acquire.acquire(scene, 2, randomise.Acquisition(motion=3.0))
    n, margin, side = int(grid.a_scans), int(grid.margin_px), plane.side
    samples, per = tb.EXPERIMENT_SAMPLES, 5
    height = np.zeros((samples, side * side), dtype=np.float64)
    rank = np.full((samples, side * side), -1, dtype=np.int32)
    for number in range(truth.layers):
        sample = (truth.first_layer + number) // per
        if not 0 <= sample < samples:
            continue
        some = slice(int(truth.offsets[number]), int(truth.offsets[number + 1]))
        np.add.at(height[sample], truth.pixel[some], truth.height_um[some])
        np.maximum.at(rank[sample], truth.pixel[some], truth.rank[some])
    height, rank = height.reshape(samples, side, side), rank.reshape(samples, side, side)
    own = margin + F * np.arange(n)
    still = tb.experiment_grid(truth, scene)
    found: dict[str, Any] = {
        "eye": eye,
        "preset": "angiovue_3mm",
        "scan_seed": 2,
        "motion": 3.0,
    }
    for volume, record in enumerate(shot.record["volumes"]):
        shifts = np.asarray(record["shift_px"])
        made = tb.experiment_grid(truth, scene, shifts)
        rows = own[:, None] - shifts[..., 1].astype(np.int64)
        columns = own[None, :] + shifts[..., 0].astype(np.int64)
        total = np.zeros((samples, n, n))
        widest = np.full((samples, n, n), -1, dtype=np.int32)
        for di in range(F):
            for dj in range(F):
                total += height[:, rows + di, columns + dj]
                np.maximum(widest, rank[:, rows + di, columns + dj], out=widest)
        share = total / (F * F * tb.EXPERIMENT_STEP_UM)
        piece = np.where(widest >= 0, tubes.row[truth.by_rank[np.maximum(widest, 0)]], -1)
        moved = np.any(shifts != 0, axis=-1)
        found[f"volume_{volume}"] = {
            "a_scans_displaced": int(moved.sum()),
            "largest_shift_fine_pixels": int(np.abs(shifts).max()),
            "share_largest_difference": float(np.abs(share - made["lumen"]).max()),
            "piece_differs_in_voxels": int((piece != made["piece"]).sum()),
            "kind_follows_piece": bool(
                np.array_equal(
                    made["kind"][made["piece"] >= 0] > 0,
                    np.ones(int((made["piece"] >= 0).sum()), bool),
                )
            ),
            "same_as_still_where_not_displaced": bool(
                all(
                    np.array_equal(made[name][:, ~moved], still[name][:, ~moved])
                    for name in (
                        "lumen",
                        "piece",
                        "kind",
                        "bed",
                        "calibre_um",
                        "line",
                        "classes",
                        "several",
                        "layer",
                    )
                )
            ),
            "displaced_columns_that_differ_from_still": int(
                (made["lumen"][:, moved] != still["lumen"][:, moved]).any(axis=0).sum()
            ),
            "lumen_volume_mm3": float(made["lumen"].sum(dtype=np.float64))
            * float(grid.pitch_um) ** 2
            * tb.EXPERIMENT_STEP_UM
            * 1e-9,
        }
        print(volume, json.dumps(found[f"volume_{volume}"]), flush=True)
    found["still_lumen_volume_mm3"] = (
        float(still["lumen"].sum(dtype=np.float64)) * float(grid.pitch_um) ** 2 * 12.5e-9
    )
    return found


if __name__ == "__main__":
    result = {"script": "check/through_shifts.py"}
    result.update(measure(int(sys.argv[2])))
    json.dump(result, open(sys.argv[1], "w"), indent=1)
