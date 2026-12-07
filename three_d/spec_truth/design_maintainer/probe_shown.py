"""Third probe of the maintainer's proposal: what "the scan could show" costs for one
still scan, and how large its file is. One prototype network with the preset plex_3mm,
which carries no notice; nothing random is drawn.

    python -B probe_shown.py NETWORK_PREFIX OUT.json
"""

from __future__ import annotations

import io
import json
import resource
import sys
import time
import zlib
from typing import Any

import numpy as np
import pandas as pd


def main(prefix: str, out: str) -> None:
    from vivarium_eye_vessels.octa import acquire, presets, scene

    nodes = pd.read_parquet(prefix + "_nodes.parquet")
    segments = pd.read_parquet(prefix + "_segments.parquet")
    with open(prefix + ".json") as file:
        meta = json.load(file)
    layer_grid = dict(np.load(prefix + "_layers.npz"))
    nodes, segments, meta, surfaces = scene.legacy_network(
        nodes, segments, meta, layer_grid=layer_grid
    )
    preset = presets.PRESETS["plex_3mm"]
    made = scene.build_scene(nodes, segments, meta, surfaces, preset)
    grid = made.grid
    began = time.perf_counter()
    sampled = acquire.cells_at_a_scans(made, preset.beam_fwhm_um, 0)
    read_seconds = time.perf_counter() - began
    began = time.perf_counter()
    shown = np.zeros((grid.cells, grid.a_scans, grid.a_scans), dtype=np.uint8)
    above = np.zeros((grid.a_scans, grid.a_scans))
    order = np.argsort(np.asarray(sampled.cells))
    for n in order:
        k = int(sampled.cells[n])
        lumen, looks = sampled.lumen[n], sampled.looks[n]
        seen = acquire.looks_seen(lumen, looks, above, preset.looks_max)
        shown[k - grid.k_top] = (np.asarray(sampled.signal[n]) > 0) & (seen > 0)
        above = above + lumen.astype(np.float64) * looks
    mask_seconds = time.perf_counter() - began
    buffer = io.BytesIO()
    np.lib.format.write_array(buffer, shown, allow_pickle=False)
    result: dict[str, Any] = {
        "network": prefix.rsplit("/", 1)[-1],
        "preset": "plex_3mm",
        "volumes": 1,
        "shape": list(shown.shape),
        "cells_with_lumen": int(len(order)),
        "seconds_cells_at_a_scans": round(read_seconds, 2),
        "seconds_looks_and_mask": round(mask_seconds, 2),
        "voxels_shown": int(shown.sum()),
        "raw_bytes": len(buffer.getvalue()),
        "deflate_6_bytes": len(zlib.compress(buffer.getvalue(), 6)),
        "peak_mb_of_the_process": round(
            resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1
        ),
    }
    with open(out, "w") as file:
        json.dump(result, file, indent=1)
        file.write("\n")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
