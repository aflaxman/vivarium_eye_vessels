"""A second reading of the bed-0 count, from the raw files of one simulated network
alone (no instrument code): the share of the capillary length of bed 0, in the square
of the field, whose middle lies below the surface z_nfl_gcl of the layer file."""

from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd
from scipy.interpolate import RegularGridInterpolator

prefix = sys.argv[1]
nodes = pd.read_parquet(prefix + "_nodes.parquet")
segments = pd.read_parquet(prefix + "_segments.parquet")
meta = json.load(open(prefix + ".json"))
layers = dict(np.load(prefix + "_layers.npz"))
place = nodes[["x", "y", "depth"]].to_numpy()
a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
middle = 0.5 * (place[a] + place[b])
long = np.linalg.norm(place[a] - place[b], axis=1)
surface = RegularGridInterpolator((layers["y"], layers["x"]), layers["z_nfl_gcl"])
half = meta["field"]["side"] / 2.0
cx, cy = meta["field"]["centre"]
inside = (np.abs(middle[:, 0] - cx) < half) & (np.abs(middle[:, 1] - cy) < half)
some = inside & (segments["kind"].to_numpy() == 3) & (segments["bed"].to_numpy() == 0)
depth = surface(np.column_stack([middle[some, 1], middle[some, 0]]))
below = middle[some, 2] > depth
found = {
    "network": prefix.rsplit("/", 1)[-1],
    "y_of_the_layer_file_rises": bool(layers["y"][1] > layers["y"][0]),
    "bed_0_capillary_length_mm_pieces_with_middle_in_field": round(
        float(long[some].sum()), 2
    ),
    "of_it_with_middle_below_z_nfl_gcl_mm": round(float(long[some][below].sum()), 2),
    "share": round(float(long[some][below].sum() / long[some].sum()), 4),
    "roles_of_those_pieces": {
        str(k): int(v)
        for k, v in zip(
            *np.unique(segments["role"].to_numpy()[some][below], return_counts=True)
        )
    },
    "roles_of_bed_0": {
        str(k): int(v)
        for k, v in zip(*np.unique(segments["role"].to_numpy()[some], return_counts=True))
    },
    "role_names": meta.get("roles"),
}
print(json.dumps(found, indent=1))
