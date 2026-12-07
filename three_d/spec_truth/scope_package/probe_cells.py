"""What the depth cells of a scene of the instrument hold, on one prototype network.

A probe for the scope of the truth volume. It reads one prototype network through the
legacy adapter, builds the scene of a preset that carries no notice, and writes numbers:
the grid, whether the largest cover over the cells of a slab is the lumen of that slab on
the fine pixels, how far the same falls short when the sixteen fine pixels of an A-scan are
averaged first, and how many bytes the cells take raw and deflated. Nothing real is read,
no picture is made and no array is written.

    python -B probe_cells.py NETWORK_PREFIX PRESET OUT.json
"""

from __future__ import annotations

import io
import json
import resource
import sys
import time
import zipfile
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from vivarium_eye_vessels.octa import raster
from vivarium_eye_vessels.octa.presets import PRESETS, terms
from vivarium_eye_vessels.octa.scene import (
    FINE_PER_A_SCAN,
    Scene,
    build_scene,
    legacy_network,
)


def deflated(array: np.ndarray) -> int:
    """Bytes of an archive of one array, written as the data set command writes its
    label files: a member of a zip file, deflated at the default level."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        member = zipfile.ZipInfo("array.npy")
        member.compress_type = zipfile.ZIP_DEFLATED
        with archive.open(member, "w", force_zip64=True) as file:
            np.lib.format.write_array(file, np.ascontiguousarray(array), allow_pickle=False)
    return len(buffer.getvalue())


def scene_of(prefix: Path, preset_name: str) -> tuple[Scene, dict[str, Any]]:
    """The scene of a prototype network for a preset, centred on the field of the network,
    and the description of the network as its file holds it."""
    described = json.loads(
        prefix.with_name(f"{prefix.name}.json").read_text(encoding="utf-8")
    )
    with np.load(prefix.with_name(f"{prefix.name}_layers.npz"), allow_pickle=False) as held:
        layer_grid = {name: held[name] for name in held.files}
    nodes, segments, meta, surfaces = legacy_network(
        pd.read_parquet(prefix.with_name(f"{prefix.name}_nodes.parquet")),
        pd.read_parquet(prefix.with_name(f"{prefix.name}_segments.parquet")),
        described,
        layer_grid=layer_grid,
    )
    return build_scene(nodes, segments, meta, surfaces, PRESETS[preset_name]), described


def main(prefix: Path, preset_name: str, out: Path) -> None:
    """Measure the cells of one scene and write the numbers."""
    if terms(preset_name) is not None:
        raise SystemExit(f"{preset_name} carries a notice: the probe takes another preset.")
    started = time.perf_counter()
    scene, described = scene_of(prefix, preset_name)
    built = time.perf_counter()
    grid = scene.grid
    margin, f, scans = grid.margin_px, FINE_PER_A_SCAN, grid.a_scans
    side = f * scans
    full = float(raster.COVER_FULL)

    fine = np.zeros((grid.cells, side, side), dtype=np.uint8)
    for number in np.flatnonzero(scene.occupied).tolist():
        cover = scene.cell(grid.k_top + number).cover
        fine[number] = cover[margin : margin + side, margin : margin + side]
    drawn = time.perf_counter()
    blocks = fine.reshape(grid.cells, scans, f, scans, f)
    sums = blocks.sum(axis=(2, 4), dtype=np.uint16)
    share = (sums / (full * f * f)).astype(np.float32)

    slabs: dict[str, Any] = {}
    for name, slab in scene.slabs.items():
        inside = np.zeros((grid.cells, scans, scans), dtype=bool)
        for number in range(grid.cells):
            inside[number] = slab.holds(grid.k_top + number)
        inside_fine = np.repeat(np.repeat(inside, f, axis=1), f, axis=2)
        largest_fine = np.where(inside_fine, fine, 0).max(axis=0)
        label = grid.blocks(slab.lumen) / full
        from_fine = grid.blocks(largest_fine) / full
        from_a_scans = np.where(inside, share, 0.0).max(axis=0)
        short = label - from_a_scans
        cells_with_lumen = np.where(inside, sums > 0, False)
        slabs[name] = {
            "largest_fine_cover_is_the_lumen_of_the_slab_bytes": bool(
                np.array_equal(largest_fine, slab.lumen)
            ),
            "label_from_fine_pixels_largest_difference": float(
                np.abs(label - from_fine).max()
            ),
            "label_mean": float(label.mean()),
            "a_scan_share_first_shortfall_mean": float(short.mean()),
            "a_scan_share_first_shortfall_largest": float(short.max()),
            "a_scan_share_first_ever_above_the_label": bool((short < -1e-6).any()),
            "pixels_short_by_more_than_0.05": int((short > 0.05).sum()),
            "pixels": int(short.size),
            "cells_of_the_slab_at_an_a_scan_least_most": [
                int(inside.sum(axis=0).min()),
                int(inside.sum(axis=0).max()),
            ],
            "voxels_with_lumen_in_the_slab": int(cells_with_lumen.sum()),
        }
    in_some_slab = np.zeros((grid.cells, scans, scans), dtype=bool)
    for slab in scene.slabs.values():
        for number in range(grid.cells):
            in_some_slab[number] |= slab.holds(grid.k_top + number)
    with_lumen = sums > 0

    field = described["field"]
    half = field["side"] / 2.0
    crossings = described.get("crossings") or []
    cx, cy = field["centre"]
    in_field = [c for c in crossings if abs(c["x"] - cx) <= half and abs(c["y"] - cy) <= half]
    in_margin = [
        c
        for c in crossings
        if abs(c["x"] - cx) <= half + field["margin"]
        and abs(c["y"] - cy) <= half + field["margin"]
    ]
    result = {
        "what": "depth cells of one scene of the instrument, simulated prototype network",
        "network": prefix.name,
        "preset": preset_name,
        "grid": {
            "a_scans": scans,
            "pitch_um": grid.pitch_um,
            "fine_um": grid.fine_um,
            "fine_pixels_a_side_of_the_field": side,
            "fine_pixels_a_side_with_margin": grid.side_px,
            "k_top": grid.k_top,
            "cells": grid.cells,
            "cells_with_lumen": int(scene.occupied.sum()),
            "cell_um": raster.DZ_UM,
        },
        "pieces_that_reach_the_grid": len(scene.pieces),
        "counts": {
            name: (dict(value) if hasattr(value, "items") else value)
            for name, value in scene.counts.items()
        },
        "slabs": slabs,
        "voxels_a_scan_grid": int(sums.size),
        "voxels_with_lumen_a_scan_grid": int(with_lumen.sum()),
        "voxels_with_lumen_in_no_slab": int((with_lumen & ~in_some_slab).sum()),
        "fine_voxels_with_cover": int(np.count_nonzero(fine)),
        "bytes": {
            "fine_cover_uint8_raw": int(fine.nbytes),
            "fine_cover_uint8_deflated": deflated(fine),
            "a_scan_sum_of_16_uint16_raw": int(sums.nbytes),
            "a_scan_sum_of_16_uint16_deflated": deflated(sums),
            "a_scan_share_float32_raw": int(share.nbytes),
            "a_scan_share_float32_deflated": deflated(share),
        },
        "crossings_in_the_description": {
            "listed": len(crossings),
            "in_field_and_margin": len(in_margin),
            "in_the_field": len(in_field),
            "keys_of_one": sorted(crossings[0]) if crossings else [],
        },
        "seconds": {
            "network_and_scene": built - started,
            "cells_onto_one_array": drawn - built,
            "all": time.perf_counter() - started,
        },
        "peak_mb_of_the_process": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0,
    }
    out.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]))
