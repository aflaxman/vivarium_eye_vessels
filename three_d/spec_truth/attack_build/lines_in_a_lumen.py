"""How many sample lines fall inside the lumen of a tube along the beam, at random places:
the volume that the rule of R3.4 gives such a tube is that count times the square of the
line distance over pi r^2 (the two balls aside). Seed 7, 400,000 places a case."""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np


def counts(diameter_um: float, apart_um: float, places: int, seed: int) -> dict[str, object]:
    rng = np.random.default_rng(seed)
    ox, oy = rng.uniform(0, apart_um, places), rng.uniform(0, apart_um, places)
    grid = np.arange(-8, 10) * apart_um
    radius = diameter_um / 2
    inside = np.zeros(places, dtype=np.int64)
    for a in grid:
        for b in grid:
            inside += (a - ox) * (a - ox) + (b - oy) * (b - oy) <= radius * radius
    values, number = np.unique(inside, return_counts=True)
    expected = math.pi * radius * radius / (apart_um * apart_um)
    return {
        "lumen_um": diameter_um,
        "lines_apart_um": apart_um,
        "share_of_places_by_lines_inside": {
            int(v): round(float(n) / places, 4) for v, n in zip(values, number)
        },
        "volume_over_true_by_lines_inside": {int(v): round(v / expected, 3) for v in values},
    }


def main() -> None:
    cases = [(4.0, 2.5), (6.0, 2.5), (8.0, 2.5), (12.0, 2.5), (4.0, 18.75 / 8), (6.0, 18.75 / 8)]
    out = {"seed": 7, "places": 400000, "cases": [counts(d, a, 400000, 7) for d, a in cases]}
    out["chance_that_24_places_miss_six_lines_at_6_um"] = round(
        (1 - out["cases"][1]["share_of_places_by_lines_inside"].get(6, 0.0)) ** 24, 3
    )
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out))


if __name__ == "__main__":
    main()
