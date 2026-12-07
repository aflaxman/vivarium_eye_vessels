"""Scratch (judge): how the instrument's raster draws a steep piece in depth.

Synthetic pieces only; no network and no real data. For a piece of lumen radius 3 um on a fine
grid of 2.467 um (angiovue_3mm) it prints which depth cells of 5 um get cover under the pixels
of the piece, and what a true tube of that radius would touch. Writes a small JSON file.
"""
import json
import sys

import numpy as np

from vivarium_eye_vessels.octa import raster

out = sys.argv[1]
FINE = 9.868421052631579 / 4.0
DZ = raster.DZ_UM
found: dict = {"fine_um": FINE, "cell_um": DZ, "radius_um": 3.0, "cases": {}}


def true_cells(x0: float, x1: float, z0: float, z1: float, r: float, cells: int) -> list[int]:
    """Depth cells that a tube of radius r about the straight axis touches (any pixel)."""
    touched = set()
    for t in np.linspace(0.0, 1.0, 2001):
        z = z0 + t * (z1 - z0)
        for k in range(int(np.floor((z - r) / DZ)), int(np.floor((z + r) / DZ)) + 1):
            if 0 <= k < cells:
                touched.add(k)
    return sorted(touched)


def true_height_on_axis(x0: float, x1: float, z0: float, z1: float, r: float) -> float:
    """Vertical chord of the tube through its axis, um: 2 r / cos(slope), at most the tube's span."""
    in_plane = abs(x1 - x0) * FINE
    length = float(np.hypot(in_plane, z1 - z0))
    if in_plane < 1e-9:
        return abs(z1 - z0) + 2 * r
    return min(2 * r * length / in_plane, abs(z1 - z0) + 2 * r)


cases = {
    "level_40um_long": (10.0, 10.0 + 40.0 / FINE, 40.0, 40.0),
    "slope_45deg_40um_down": (10.0, 10.0 + 40.0 / FINE, 20.0, 60.0),
    "slope_63deg_20um_in_plane_40um_down": (10.0, 10.0 + 20.0 / FINE, 20.0, 60.0),
    "slope_76deg_10um_in_plane_40um_down": (10.0, 10.0 + 10.0 / FINE, 20.0, 60.0),
    "slope_86deg_3um_in_plane_40um_down": (10.0, 10.0 + 3.0 / FINE, 20.0, 60.0),
    "vertical_40um_down": (10.0, 10.0, 20.0, 60.0),
    # the same descent as a chain of four pieces of 10 um of depth, as a network cuts a vessel
    "chain_of_4_slope_76deg": None,
    "chain_of_4_vertical": None,
}
CELLS = 20
shape = (24, 40)
for name, case in cases.items():
    if case is not None:
        x0, x1, z0, z1 = case
        start = np.array([[x0, 12.5]])
        end = np.array([[x1, 12.5]])
        depth = np.array([[z0, z1]])
        radius = np.array([3.0])
    else:
        steep = name.endswith("76deg")
        step_px = (2.5 / FINE) if steep else 0.0
        xs = 10.0 + step_px * np.arange(5)
        zs = 20.0 + 10.0 * np.arange(5)
        start = np.column_stack([xs[:-1], np.full(4, 12.5)])
        end = np.column_stack([xs[1:], np.full(4, 12.5)])
        depth = np.column_stack([zs[:-1], zs[1:]])
        radius = np.full(4, 3.0)
        x0, x1, z0, z1 = xs[0], xs[-1], zs[0], zs[-1]
    made = raster.occupancy(start, end, depth, radius, shape, FINE, 0, CELLS)
    cover = made.cover.astype(np.float64) / raster.COVER_FULL
    cells_drawn = [int(k) for k in range(CELLS) if cover[k].any()]
    # along the row of the axis: for every pixel the cells with cover, to see holes under a pixel
    row = 12
    columns = np.flatnonzero(cover[:, row, :].any(axis=0))
    per_pixel = {int(c): [int(k) for k in np.flatnonzero(cover[:, row, c] > 0)] for c in columns}
    # the largest run of depth cells without cover between the first and the last drawn cell, anywhere
    drawn = np.zeros(CELLS, dtype=bool)
    drawn[cells_drawn] = True
    gaps = [int(k) for k in range(cells_drawn[0], cells_drawn[-1] + 1) if not drawn[k]] if cells_drawn else []
    # lumen volume that the cells hold if the height of lumen in a cell is kept (level tube rule):
    # per fine pixel: cover x chord height; summed
    # (computed here from the same rule as the raster: half = sqrt(r^2 - d^2), one chord per pixel)
    volume_cover = float(cover.sum()) * FINE * FINE * DZ  # cover read as a share of volume
    in_plane = abs(x1 - x0) * FINE
    length = float(np.hypot(in_plane, z1 - z0))
    found["cases"][name] = {
        "in_plane_um": round(in_plane, 2),
        "descent_um": z1 - z0,
        "length_in_space_um": round(length, 2),
        "cells_drawn": cells_drawn,
        "cells_a_true_tube_touches": true_cells(x0, x1, z0, z1, 3.0, CELLS),
        "cells_missing_between_first_and_last": gaps,
        "cells_under_each_pixel_of_the_axis_row": per_pixel,
        "true_vertical_chord_on_axis_um": round(true_height_on_axis(x0, x1, z0, z1, 3.0), 1),
        "drawn_vertical_chord_on_axis_um": 6.0,
        "tube_volume_um3": round(float(np.pi * 9.0 * length), 1),
        "level_tube_volume_um3": round(float(np.pi * 9.0 * in_plane + 4.0 / 3.0 * np.pi * 27.0), 1),
        "cover_read_as_volume_um3": round(volume_cover, 1),
    }
json.dump(found, open(out, "w"), indent=1)
print(json.dumps(found, indent=1))
