"""Where the capillaries of bed 0 with their centre below the NFL/GCL surface lie
(one simulated prototype network): depth of the centre, thickness of the nerve fibre
layer at the place, distance from the fovea. Numbers only."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import faults  # noqa: E402
import tubes as tb  # noqa: E402

made, nodes, segments = faults.read(sys.argv[1], sys.argv[2])
t, plane = tb.of_scene(made)
g = made.grid
middle = 0.5 * (t.a_um + t.b_um)
x = (
    g.centre_mm[0]
    - g.field_mm / 2
    + (middle[:, 0] / plane.fine_um - plane.margin) * plane.fine_um / 1e3
)
y = (
    g.centre_mm[1]
    + g.field_mm / 2
    - (middle[:, 1] / plane.fine_um - plane.margin) * plane.fine_um / 1e3
)
nfl = np.asarray(made.surfaces.boundary("NFL_GCL", x, y), dtype=np.float64)
long = tb.length_in_field_um(t, plane) / 1e3
some = (t.kind == 3) & (t.bed == 0) & (long > 0)
below = some & (middle[:, 2] > nfl)
fovea = made.meta["anat"]["fovea"]
far = np.hypot(x - fovea[0], y - fovea[1])


def spread(values: np.ndarray) -> list[float]:
    return [round(float(v), 2) for v in np.percentile(values, [5, 25, 50, 75, 95])]


found = {
    "network": sys.argv[1].rsplit("/", 1)[-1],
    "bed_0_length_mm": round(float(long[some].sum()), 2),
    "centre_below_NFL_GCL_mm": round(float(long[below].sum()), 2),
    "percentiles": "5, 25, 50, 75, 95",
    "below:depth_of_centre_um": spread(middle[below, 2]),
    "below:nfl_thickness_um": spread(nfl[below]),
    "below:centre_below_the_surface_by_um": spread((middle[:, 2] - nfl)[below]),
    "below:mm_from_fovea": spread(far[below]),
    "inside:depth_of_centre_um": spread(middle[some & ~below, 2]),
    "inside:nfl_thickness_um": spread(nfl[some & ~below]),
    "all_bed_0:least_depth_of_centre_um": round(float(middle[some, 2].min()), 3),
    "below:share_within_2um_of_the_surface": round(
        float(long[below & (middle[:, 2] - nfl < 2.0)].sum() / long[below].sum()), 3
    ),
}
print(json.dumps(found, indent=1))
json.dump(found, open(sys.argv[3], "w"), indent=1)
