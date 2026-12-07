"""Second probe for the proposal: the packed size of the two bit arrays, and whether a
node of the network lies in a voxel that `line` gives to a piece at least as wide as the
pieces that meet at the node, by the formulas that the proposal puts into a README.

Simulated prototype network (legacy adapter), preset plex_3mm (no notice). Usage:
probe_nodes.py EYE OUT_JSON
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import probe_file as pf  # noqa: E402

tb = pf.tb


def main(eye: str, out: str) -> None:
    built, segments, meta = pf.read_scene(str(pf.NETWORKS / f"eye{eye}_3mm_fovea"))
    grid = built.grid
    tubes, plane = tb.of_scene(built)
    truth = tb.draw(tubes, plane)
    made = tb.voxels(truth, pf.TOP_UM, pf.STEP_UM, pf.CELLS)
    line, piece, bits = made["line"], made["piece"], made["classes"]
    result: dict[str, Any] = {"eye": eye, "preset": pf.PRESET}

    kinds = np.zeros(bits.shape, dtype=np.uint8)
    beds = np.zeros(bits.shape, dtype=np.uint8)
    for kind in range(3):
        for bed in range(5):
            has = (bits >> np.uint16(kind * 5 + bed)) & np.uint16(1)
            kinds |= (has << kind).astype(np.uint8)
            beds |= (has << bed).astype(np.uint8)
    result["bytes"] = {
        "kinds": len(pf.npz({"kinds": kinds})),
        "beds": len(pf.npz({"beds": beds})),
        "classes": len(pf.npz({"classes": bits})),
    }
    lumen = made["lumen"]
    result["voxels_with_two_beds_in_vessel"] = int(
        (((lumen >= 0.5) | (line >= 0)) & (np.bitwise_count(beds) > 1)).sum()
    )

    # every end of every piece, in the units of the grid, from the scene's own frame
    pitch = float(grid.pitch_um)
    x_mm, y_mm = np.asarray(grid.x_mm(), dtype=float), np.asarray(grid.y_mm(), dtype=float)
    result["x_mm_first_two"], result["y_mm_first_two"] = x_mm[:2].tolist(), y_mm[:2].tolist()
    field_mm = pitch * grid.a_scans / 1000.0
    centre_x = 0.5 * (x_mm[0] + x_mm[-1])
    centre_y = 0.5 * (y_mm[0] + y_mm[-1])
    radius_of_row = segments["radius"].to_numpy() * 1000.0
    ends = np.concatenate([tubes.a_um, tubes.b_um])
    rows_of_piece = np.concatenate([tubes.row, tubes.row])
    node = np.concatenate([tubes.nodes[:, 0], tubes.nodes[:, 1]])
    beyond = tb.A_SCANS_BEYOND
    column = ends[:, 0] / pitch - beyond
    row = ends[:, 1] / pitch - beyond
    cell = (ends[:, 2] - pf.TOP_UM) / pf.STEP_UM
    c, r, k = (
        np.floor(column).astype(int),
        np.floor(row).astype(int),
        np.floor(cell).astype(int),
    )
    inside = (
        (c >= 0)
        & (c < grid.a_scans)
        & (r >= 0)
        & (r < grid.a_scans)
        & (k >= 0)
        & (k < pf.CELLS)
    )
    held = line[k[inside], r[inside], c[inside]]
    own = rows_of_piece[inside]
    result["ends_in_field"] = int(inside.sum())
    result["ends_whose_voxel_has_no_line"] = int((held < 0).sum())
    wide_enough = radius_of_row[np.maximum(held, 0)] >= radius_of_row[own]
    result["ends_whose_line_piece_is_thinner_than_their_own"] = int(
        ((held >= 0) & ~wide_enough).sum()
    )
    result["ends_whose_line_piece_is_their_own"] = int((held == own).sum())

    # the same place from x and y in mm by the formulas of the proposal (not mirrored)
    x_of_end = x_mm[0] + (column - 0.5) * pitch / 1000.0
    y_of_end = y_mm[0] - (row - 0.5) * pitch / 1000.0
    column_again = (x_of_end - centre_x + field_mm / 2) * 1000 / pitch - 0.5
    row_again = (centre_y + field_mm / 2 - y_of_end) * 1000 / pitch - 0.5
    result["formula_round_trip_largest_error_voxels"] = float(
        max(
            np.abs(column_again - (column - 0.5)).max(), np.abs(row_again - (row - 0.5)).max()
        )
    )
    result["x_runs"] = "up" if x_mm[1] > x_mm[0] else "down"
    result["y_runs"] = "up" if y_mm[1] > y_mm[0] else "down"
    Path(out).write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
