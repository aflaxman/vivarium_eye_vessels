"""What a sum over the labels gives for the volume of a bed, on the two grids.

Usage: bed_by_label.py OUT_JSON EYE [EYE ...]   (simulated prototype eyes, angiovue_3mm)

A voxel has one share of lumen (of all pieces together) and one bed and kind (of its widest
piece). So the lumen of the voxels that are labelled with a bed is not the lumen of that
bed. This counts the difference, against the bed drawn by itself.
"""

from __future__ import annotations

import json
import sys
from typing import Any

import numpy as np

from common import prefix_of, read_scene

import tubes as tb  # noqa: E402


def measure(eye: int) -> dict[str, Any]:
    scene = read_scene(prefix_of(eye), "angiovue_3mm")
    grid = scene.grid
    tubes, plane = tb.of_scene(scene)
    truth = tb.draw(tubes, plane, lines=False)
    cell = float(grid.pitch_um) ** 2
    grids = {
        "model": (
            tb.voxels(truth, tb.CELL_UM * grid.k_top, tb.CELL_UM, int(grid.cells)),
            5.0,
        ),
        "experiment": (tb.voxels(truth, 0.0, 12.5, 16), 12.5),
    }
    groups = [(f"bed_{n}", tubes.bed == n) for n in range(5)]
    groups += [("capillaries", tubes.kind == 3), ("arteries_and_veins", tubes.kind != 3)]
    found: dict[str, Any] = {"eye": eye, "preset": "angiovue_3mm", "groups": {}}
    for name, chosen in groups:
        alone = tb.volume_um3(tb.draw(tubes, plane, chosen, lines=False))
        entry: dict[str, Any] = {"drawn_by_itself_mm3": alone * 1e-9}
        for grid_name, (made, step) in grids.items():
            if name.startswith("bed_"):
                labelled = made["bed"] == int(name[-1])
            elif name == "capillaries":
                labelled = made["kind"] == 3
            else:
                labelled = (made["kind"] == 1) | (made["kind"] == 2)
            by_label = float(made["lumen"][labelled].sum(dtype=np.float64)) * cell * step
            entry[f"{grid_name}_grid_by_label_mm3"] = by_label * 1e-9
            entry[f"{grid_name}_grid_by_label_over_itself"] = round(by_label / alone, 4)
        found["groups"][name] = entry
        print(eye, name, json.dumps(entry), flush=True)
    return found


if __name__ == "__main__":
    results = {
        "script": "check/bed_by_label.py",
        "eyes": [measure(int(e)) for e in sys.argv[2:]],
    }
    json.dump(results, open(sys.argv[1], "w"), indent=1)
