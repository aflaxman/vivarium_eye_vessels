"""How many nodes of a prototype network fall outside the grid of a truth volume, by the
two lines of the draft's README (7.5). Prototype eye 6001, 3 mm about the fovea, read
through the legacy adapter; the pattern is 300 A-scans of 10 um (plex_3mm)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from vivarium_eye_vessels.octa import scene


def main() -> None:
    prefix = Path(sys.argv[1])
    nodes = pd.read_parquet(f"{prefix}_nodes.parquet")
    segments = pd.read_parquet(f"{prefix}_segments.parquet")
    meta = json.loads(Path(f"{prefix}.json").read_text())
    layers = dict(np.load(f"{prefix}_layers.npz"))
    read = scene.legacy_network(nodes, segments, meta, layer_grid=layers)
    nodes = read[0]
    field = read[2]["field"]
    a_scans, pitch = 300, 0.01
    cx, cy = (float(v) for v in field["centre"])
    half = a_scans * pitch / 2
    origin = np.array([-0.0175, cy + half - pitch / 2, cx - half + pitch / 2])
    step = np.array([0.005, -pitch, pitch])
    places = nodes[["depth", "y", "x"]].to_numpy()
    voxels = np.floor((places - origin) / step + 0.5).astype(int)
    shape = np.array([64, a_scans, a_scans])
    below = (voxels < 0).any(axis=1)
    above = (voxels >= shape).any(axis=1)
    wraps = below & ~above & (voxels >= -shape).all(axis=1)
    out = {
        "network": prefix.name,
        "field_of_the_network": {k: field[k] for k in ("centre", "side", "margin")},
        "nodes": int(len(nodes)),
        "nodes_in_the_grid": int((~below & ~above).sum()),
        "nodes_with_an_index_below_0": int(below.sum()),
        "nodes_with_an_index_beyond_the_shape": int(above.sum()),
        "nodes_that_numpy_would_read_at_a_wrapped_place_without_an_error": int(wraps.sum()),
        "depth_mm_least_greatest": [float(places[:, 0].min()), float(places[:, 0].max())],
    }
    Path(sys.argv[2]).write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
