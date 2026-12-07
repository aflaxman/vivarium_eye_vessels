"""The true tubes against the rule of the instrument's raster (a level tube about the
nearest point of the piece in the plane; a piece without length in the plane a disc at
the depth of its start), for the pieces of one bed of one simulated network: the share
of the voxels of the true tubes that the level rule fills, and the lumen height that it
keeps. A voxel here is a fine pixel in a depth cell of 5 um, under the pixel's centre.

Usage: against_level_tubes.py PREFIX PRESET OUT_JSON
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import faults  # noqa: E402
import tubes as tb  # noqa: E402

made, _, _ = faults.read(sys.argv[1], sys.argv[2])
t, plane = tb.of_scene(made)
columns = plane.side * plane.side
found: dict = {"network": sys.argv[1].rsplit("/", 1)[-1], "preset": sys.argv[2], "beds": {}}
for bed in range(5):
    use = np.flatnonzero(t.bed == bed)
    piece, pixel, lo, hi = tb.chords(t, use, plane)
    # the level rule: the same pieces laid flat give the pixels and the half heights
    flat = t._replace(
        a_um=np.column_stack([t.a_um[:, :2], np.zeros(len(t.bed))]),
        b_um=np.column_stack([t.b_um[:, :2], np.zeros(len(t.bed))]),
    )
    flat_piece, flat_pixel, flat_lo, flat_hi = tb.chords(flat, use, plane)
    row, column = np.divmod(flat_pixel, plane.side)
    centre = np.column_stack([column + 0.5, row + 0.5]) * plane.fine_um
    a, b = t.a_um[flat_piece], t.b_um[flat_piece]
    along = (b - a)[:, :2]
    squared = (along**2).sum(axis=1)
    with np.errstate(all="ignore"):
        place = np.where(
            squared > 1e-9 * plane.fine_um**2,
            ((centre - a[:, :2]) * along).sum(axis=1) / squared,
            0.0,
        )
    axis = a[:, 2] + np.clip(place, 0.0, 1.0) * (b[:, 2] - a[:, 2])
    level_lo, level_hi = axis + flat_lo, axis + flat_hi

    def cells(pixels: np.ndarray, low: np.ndarray, high: np.ndarray) -> np.ndarray:
        first = np.floor(low / tb.CELL_UM).astype(np.int64)
        count = np.floor(high / tb.CELL_UM).astype(np.int64) - first + 1
        which = np.repeat(np.arange(len(low)), count)
        cell = first[which] + (
            np.arange(len(which)) - np.repeat(np.cumsum(count) - count, count)
        )
        return np.unique((cell + 4096) * columns + pixels[which])

    true, level = cells(pixel, lo, hi), cells(flat_pixel, level_lo, level_hi)
    both = np.intersect1d(true, level, assume_unique=True)
    found["beds"][f"bed_{bed}"] = {
        "pieces": int(len(use)),
        "voxels_a_true_tube_touches": int(len(true)),
        "voxels_the_level_rule_fills": int(len(level)),
        "share_of_true_voxels_that_the_level_rule_fills": round(len(both) / len(true), 4),
        "share_of_level_voxels_outside_the_true_tube": round(1 - len(both) / len(level), 4),
        "lumen_height_level_over_true": round(
            float((level_hi - level_lo).sum() / (hi - lo).sum()), 4
        ),
    }
print(json.dumps(found, indent=1))
json.dump(found, open(sys.argv[3], "w"), indent=1)
