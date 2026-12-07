"""A probe of the scratch voxel truth on the model's own grid (depth cells of 5 um).

Usage: probe_model_grid.py TRUTH_DIR NETWORKS_DIR PRESET OUT_JSON EYE [EYE ...]

For each simulated prototype eye (read through scene.legacy_network; nothing real):
1. the depth axis of the scene, and what the description and the layer file hold;
2. of the voxels that a centre line passes, how many hold at least a half, a quarter, a
   tenth of lumen, by the kind and the calibre of the piece on the line (the count that
   truth/positive_class.py makes on the experiment's grid, made here on the cells);
3. the bytes of the arrays when they are packed (numpy.savez_compressed into memory;
   no file is written), with the lumen share kept in three ways;
4. seconds and the peak memory of the process.
"""

from __future__ import annotations

import io
import json
import resource
import sys
import time
from typing import Any

import numpy as np
import pandas as pd

LEVELS = (0.5, 0.25, 0.1)
WIDTHS = ((0.0, 8.0), (8.0, 15.0), (15.0, 25.0), (25.0, np.inf))


def peak_mb() -> float:
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1)


def packed(arrays: dict[str, np.ndarray]) -> int:
    """Bytes of the arrays as one compressed npz, made in memory."""
    buffer = io.BytesIO()
    np.savez_compressed(buffer, **arrays)
    return buffer.getbuffer().nbytes


def of_eye(
    prefix: str, preset_name: str, tb: Any, scene: Any, presets: Any
) -> dict[str, Any]:
    start = time.time()
    nodes = pd.read_parquet(prefix + "_nodes.parquet")
    segments = pd.read_parquet(prefix + "_segments.parquet")
    meta = json.load(open(prefix + ".json"))
    layer_grid = dict(np.load(prefix + "_layers.npz"))
    found: dict[str, Any] = {
        "network": prefix.rsplit("/", 1)[-1],
        "preset": preset_name,
        "description_keys": sorted(meta),
        "description_has_crossings": "crossings" in meta,
        "description_has_format_version": "format_version" in meta,
        "flow": meta.get("flow"),
        "layer_file_arrays": sorted(layer_grid),
        "segment_columns": list(segments.columns),
        "node_columns": list(nodes.columns),
    }
    nodes, segments, meta, surfaces = scene.legacy_network(
        nodes, segments, meta, layer_grid=layer_grid
    )
    made = scene.build_scene(nodes, segments, meta, surfaces, presets.PRESETS[preset_name])
    found["scene_seconds"] = round(time.time() - start, 1)
    grid = made.grid
    x, y = np.meshgrid(grid.x_mm(), grid.y_mm())
    inner = np.asarray(surfaces.boundary("ILM", x, y), dtype=np.float64)
    found["grid"] = {
        "a_scans": int(grid.a_scans),
        "pitch_um": float(grid.pitch_um),
        "k_top": int(grid.k_top),
        "cells": int(grid.cells),
        "cells_with_lumen_by_the_instrument": int(np.asarray(made.occupied).sum()),
        "pieces_of_the_scene": int(len(made.pieces)),
        "inner_surface_um_least_and_greatest": [float(inner.min()), float(inner.max())],
        "pieces_whose_drawn_radius_is_not_the_lumen_radius": int(
            (np.asarray(made.pieces.drawn_um) != np.asarray(made.pieces.radius_um)).sum()
        ),
        "pieces_too_thin_for_the_instrument": int(made.counts["segments_too_thin"]),
        "scene_notes": len(made.notes),
        "scene_is_legacy": bool(made.legacy),
    }

    start = time.time()
    t, plane = tb.of_scene(made)
    truth = tb.draw(t, plane)
    found["draw_seconds"] = round(time.time() - start, 1)
    start = time.time()
    cells = tb.model_grid(truth, made)
    found["model_grid_seconds"] = round(time.time() - start, 1)

    lumen = cells["lumen"]
    has, on_line = lumen > 0, cells["line"] >= 0
    half = lumen >= 0.5
    with_lumen = np.flatnonzero(has.any(axis=(1, 2)))
    found["voxels"] = {
        "all": int(lumen.size),
        "with_lumen": int(has.sum()),
        "at_least_half": int(half.sum()),
        "at_least_a_quarter": int((lumen >= 0.25).sum()),
        "at_least_a_tenth": int((lumen >= 0.1).sum()),
        "on_a_centre_line": int(on_line.sum()),
        "half_or_centre_line": int((half | on_line).sum()),
        "half_and_not_on_a_centre_line": int((half & ~on_line).sum()),
        "claimed_by_several_pieces": int(cells["several"].sum()),
        "in_layer_0_above_the_inner_surface_with_lumen": int(
            (has & (cells["layer"] == 0)).sum()
        ),
        "first_and_last_cell_with_lumen": [
            int(grid.k_top + with_lumen[0]),
            int(grid.k_top + with_lumen[-1]),
        ],
        "outside_um3": float(cells["outside_um3"]),
        "lumen_volume_share_in_half_or_line": float(
            lumen[half | on_line].sum(dtype=np.float64) / lumen.sum(dtype=np.float64)
        ),
        "lumen_volume_share_in_half": float(
            lumen[half].sum(dtype=np.float64) / lumen.sum(dtype=np.float64)
        ),
    }

    tube = np.searchsorted(t.row, cells["line"][on_line])
    assert (t.row[tube] == cells["line"][on_line]).all()
    share = lumen[on_line]
    counts: dict[str, list[int]] = {}

    def count(name: str, some: np.ndarray) -> None:
        counts[name] = [int(some.sum())] + [int((share[some] >= lv).sum()) for lv in LEVELS]

    capillary = t.kind[tube] == 3
    count("capillaries", capillary)
    for bed in range(5):
        count(f"capillaries of bed {bed}", capillary & (t.bed[tube] == bed))
    count("arteries and veins", ~capillary)
    width = 2.0 * t.radius_um[tube]
    for low, high in WIDTHS:
        count(f"lumen {low:g} to {high:g} um", (width >= low) & (width < high))
    found["centre_line_voxels_then_at_least_0p5_0p25_0p1"] = counts

    start = time.time()
    arrays = {name: np.asarray(value) for name, value in cells.items()}
    names = (
        "lumen",
        "piece",
        "kind",
        "bed",
        "calibre_um",
        "line",
        "classes",
        "several",
        "layer",
    )
    found["packed_bytes_each"] = {name: packed({name: arrays[name]}) for name in names}
    found["raw_bytes_each"] = {name: int(arrays[name].nbytes) for name in names}
    found["packed_bytes_all_nine"] = packed({name: arrays[name] for name in names})
    found["packed_bytes_lumen_as_float16"] = packed({"lumen": lumen.astype(np.float16)})
    as_byte = np.rint(lumen.astype(np.float64) * 255.0).astype(np.uint8)
    found["packed_bytes_lumen_as_uint8_of_255"] = packed({"lumen": as_byte})
    found["lumen_voxels_that_round_to_0_of_255"] = int((has & (as_byte == 0)).sum())
    found["largest_error_of_float16"] = float(
        np.abs(lumen.astype(np.float16).astype(np.float64) - lumen).max()
    )
    cover = tb.en_face(made)
    found["en_face"] = {
        "shape": list(cover.shape),
        "raw_bytes": int(cover.nbytes),
        "packed_bytes": packed({"en_face": cover}),
        "packed_bytes_field_only": packed(
            {
                "en_face": cover[
                    :, grid.margin_px : -grid.margin_px, grid.margin_px : -grid.margin_px
                ]
            }
        ),
    }
    found["packing_seconds"] = round(time.time() - start, 1)
    found["peak_mb_of_the_process_so_far"] = peak_mb()
    return found


def main() -> None:
    truth_dir, networks, preset_name, out = sys.argv[1:5]
    sys.path.insert(0, truth_dir)
    import tubes as tb
    from vivarium_eye_vessels.octa import presets, scene

    result: dict[str, Any] = {
        "script": "scope_truth/probe_model_grid.py",
        "what": "The scratch truth (three_d/exp1/truth/tubes.py) on the model's own grid; "
        "simulated prototype networks read through scene.legacy_network; no seed",
        "preset": preset_name,
        "eyes": {},
    }
    total: dict[str, np.ndarray] = {}
    for eye in sys.argv[5:]:
        found = of_eye(f"{networks}/eye{eye}_3mm_fovea", preset_name, tb, scene, presets)
        result["eyes"][eye] = found
        for name, values in found["centre_line_voxels_then_at_least_0p5_0p25_0p1"].items():
            total[name] = total.get(name, 0) + np.array(values)
        print(eye, json.dumps(found["grid"]), json.dumps(found["voxels"]), flush=True)
        json.dump(result, open(out, "w"), indent=1)
    result["all_eyes_centre_line_voxels"] = {k: v.tolist() for k, v in total.items()}
    result["all_eyes_shares_at_least_0p5_0p25_0p1"] = {
        name: [round(float(v) / max(int(values[0]), 1), 4) for v in values[1:]]
        for name, values in total.items()
    }
    json.dump(result, open(out, "w"), indent=1)
    print(json.dumps(result["all_eyes_shares_at_least_0p5_0p25_0p1"], indent=1))


if __name__ == "__main__":
    main()
