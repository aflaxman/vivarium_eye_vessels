"""How much of each kind of vessel a positive class by lumen share would hold, on the
grid of the experiment (304 x 304 A-scans x 16 samples of 12.5 um), for simulated
prototype networks. Numbers only.

For every voxel that the centre line of a piece passes: is the voxel at least half
lumen, at least a quarter, at least a tenth, or lumen at all? Counted by the bed and
by the lumen diameter of the piece on the line. A count of centre-line voxels stands
for a length of vessel.

Usage: positive_class.py OUT_JSON PRESET PREFIX [PREFIX ...]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import faults  # noqa: E402
import tubes as tb  # noqa: E402

LEVELS = (0.5, 0.25, 0.1)
WIDTHS = ((0.0, 8.0), (8.0, 15.0), (15.0, 25.0), (25.0, np.inf))


def of_eye(prefix: str, preset: str) -> dict[str, np.ndarray]:
    made, _, _ = faults.read(prefix, preset)
    t, plane = tb.of_scene(made)
    grid = tb.experiment_grid(tb.draw(t, plane), made)
    on_line = grid["line"] >= 0
    tube = np.searchsorted(t.row, grid["line"][on_line])
    assert (t.row[tube] == grid["line"][on_line]).all()
    share = grid["lumen"][on_line]
    counts: dict[str, np.ndarray] = {}

    def count(name: str, some: np.ndarray) -> None:
        held = [int(some.sum())] + [int((share[some] >= level).sum()) for level in LEVELS]
        counts[name] = np.array(held + [int((share[some] > 0).sum())])

    capillary = t.kind[tube] == 3
    for bed in range(5):
        count(f"capillaries of bed {bed}", capillary & (t.bed[tube] == bed))
    count("capillaries", capillary)
    count("arteries and veins", ~capillary)
    width = 2.0 * t.radius_um[tube]
    for low, high in WIDTHS:
        count(f"lumen {low:g} to {high:g} um", (width >= low) & (width < high))
    count("all vessels", np.ones(len(tube), dtype=bool))
    counts["voxels: with lumen, at least 0.5, 0.25, 0.1"] = np.array(
        [int((grid["lumen"] > 0).sum())] + [int((grid["lumen"] >= lv).sum()) for lv in LEVELS]
    )
    return counts


if __name__ == "__main__":
    out, preset, prefixes = sys.argv[1], sys.argv[2], sys.argv[3:]
    total: dict[str, np.ndarray] = {}
    result: dict[str, Any] = {
        "what": "Centre-line voxels of the experiment's grid by the lumen share of their "
        "voxel; simulated prototype networks; truth/positive_class.py",
        "preset": preset,
        "columns": ["centre-line voxels", *[f"share >= {lv}" for lv in LEVELS], "share > 0"],
        "eyes": {},
    }
    for prefix in prefixes:
        counts = of_eye(prefix, preset)
        result["eyes"][prefix.rsplit("/", 1)[-1]] = {k: v.tolist() for k, v in counts.items()}
        for name, values in counts.items():
            total[name] = total.get(name, 0) + values
    result["all_eyes"] = {name: values.tolist() for name, values in total.items()}
    result["all_eyes_as_shares_of_the_centre_line_voxels"] = {
        name: [round(float(v) / max(int(values[0]), 1), 4) for v in values[1:]]
        for name, values in total.items()
        if not name.startswith("voxels:")
    }
    json.dump(result, open(out, "w"), indent=1)
    print(json.dumps(result["all_eyes"], indent=1))
    print(json.dumps(result["all_eyes_as_shares_of_the_centre_line_voxels"], indent=1))
