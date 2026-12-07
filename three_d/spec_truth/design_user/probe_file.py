"""Probe for the proposal of the truth volume: what a file of a scene would weigh, how
long a recipient's loader takes, and counts that the choices of the proposal lean on.

Simulated prototype networks only (read through scene.legacy_network; flow not solved),
the preset plex_3mm, which carries no notice. The scratch raster of true tubes is
imported read only. Nothing random is drawn.

Usage: probe_file.py EYE OUT_JSON
"""

from __future__ import annotations

import gzip
import io
import json
import resource
import struct
import sys
import time
import zipfile
from pathlib import Path
from typing import Any, Mapping

import numpy as np
import pandas as pd

SCRATCH = Path(
    "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad"
)
sys.path.insert(0, str(SCRATCH / "three_d/exp1/truth"))
import tubes as tb  # noqa: E402
from vivarium_eye_vessels.octa import acquire, presets, scene  # noqa: E402

NETWORKS = SCRATCH / "octa/round3/combined/networks"
PRESET = "plex_3mm"
TOP_UM, STEP_UM, CELLS = -20.0, 5.0, 64


def npz(arrays: Mapping[str, np.ndarray]) -> bytes:
    """As the data set of the instrument writes an archive of arrays."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, array in arrays.items():
            member = zipfile.ZipInfo(f"{name}.npy")
            member.compress_type = zipfile.ZIP_DEFLATED
            with archive.open(member, "w", force_zip64=True) as file:
                np.lib.format.write_array(
                    file, np.ascontiguousarray(array), allow_pickle=False
                )
    return buffer.getvalue()


def nifti(array: np.ndarray, spacing_um: tuple[float, float, float]) -> bytes:
    """A NIfTI-1 file of one array, written with numpy and gzip alone (a probe of the
    size, not a proposal of a writer)."""
    codes = {"uint8": (2, 8), "int16": (4, 16), "int32": (8, 32), "float32": (16, 32)}
    code, bits = codes[str(array.dtype)]
    header = bytearray(348)
    struct.pack_into("<i", header, 0, 348)
    struct.pack_into("<8h", header, 40, 3, *array.shape[::-1], 1, 1, 1, 1)
    struct.pack_into("<hh", header, 70, code, bits)
    struct.pack_into("<8f", header, 76, 1.0, *spacing_um, 0.0, 0.0, 0.0, 0.0)
    struct.pack_into("<f", header, 108, 352.0)
    struct.pack_into("<f", header, 112, 1.0)
    header[123] = 3
    header[344:348] = b"n+1\0"
    raw = bytes(header) + b"\0\0\0\0" + np.ascontiguousarray(array).tobytes()
    buffer = io.BytesIO()
    with gzip.GzipFile(fileobj=buffer, mode="wb", mtime=0) as file:
        file.write(raw)
    return buffer.getvalue()


def read_scene(prefix: str) -> tuple[Any, pd.DataFrame, dict[str, Any]]:
    nodes = pd.read_parquet(prefix + "_nodes.parquet")
    segments = pd.read_parquet(prefix + "_segments.parquet")
    meta = json.load(open(prefix + ".json"))
    layer_grid = dict(np.load(prefix + "_layers.npz"))
    nodes, segments, meta, surfaces = scene.legacy_network(
        nodes, segments, meta, layer_grid=layer_grid
    )
    built = scene.build_scene(nodes, segments, meta, surfaces, presets.PRESETS[PRESET])
    return built, segments, meta


def shown_by_a_still_scan(built: Any, shape: tuple[int, int, int]) -> np.ndarray:
    """Which cells of the fixed grid a still scan of the preset reads at each A-scan:
    noise-free signal above 0 and looks seen above 0 (the two public functions of the
    acquisition, as the protocol of the first experiment names them)."""
    preset = presets.PRESETS[PRESET]
    first = int(round(TOP_UM / STEP_UM))
    shown = np.zeros(shape, dtype=bool)
    for volume in range(int(preset.volumes)):
        sampled = acquire.cells_at_a_scans(built, preset.beam_fwhm_um, volume)
        above = np.zeros(shape[1:])
        for at, k in enumerate(sampled.cells):
            lumen, looks = sampled.lumen[at], sampled.looks[at]
            seen = acquire.looks_seen(lumen, looks, above, preset.looks_max)
            above = above + lumen.astype(np.float64) * looks
            index = int(k) - first
            if 0 <= index < shape[0]:
                shown[index] |= (sampled.signal[at] > 0) & (seen > 0)
    return shown


def main(eye: str, out: str) -> None:
    result: dict[str, Any] = {"eye": eye, "preset": PRESET, "grid": [TOP_UM, STEP_UM, CELLS]}
    started = time.perf_counter()
    built, segments, meta = read_scene(str(NETWORKS / f"eye{eye}_3mm_fovea"))
    result["scene_s"] = round(time.perf_counter() - started, 2)
    grid = built.grid
    result["a_scans"], result["pitch_um"] = int(grid.a_scans), float(grid.pitch_um)
    result["scene_k_top"], result["scene_cells"] = int(grid.k_top), int(grid.cells)

    started = time.perf_counter()
    tubes, plane = tb.of_scene(built)
    truth = tb.draw(tubes, plane)
    result["draw_s"] = round(time.perf_counter() - started, 2)
    started = time.perf_counter()
    made = tb._on_grid(truth, built, TOP_UM, STEP_UM, CELLS, None)
    result["grid_s"] = round(time.perf_counter() - started, 2)
    lumen, piece, line = made["lumen"], made["piece"], made["line"]
    shape = lumen.shape
    result["shape"] = list(shape)
    result["outside_um3"] = float(made["outside_um3"])
    holds = np.flatnonzero((lumen > 0).any(axis=(1, 2)))
    result["cells_with_lumen"] = [int(holds[0]), int(holds[-1])]
    result["depth_of_lumen_um"] = [
        TOP_UM + STEP_UM * int(holds[0]),
        TOP_UM + STEP_UM * (int(holds[-1]) + 1),
    ]

    vessel = (lumen >= 0.5) | (line >= 0)
    half = lumen >= 0.5
    voxel_um3 = grid.pitch_um**2 * STEP_UM
    total = float(lumen.sum(dtype=np.float64))
    result["counts"] = {
        "voxels": int(lumen.size),
        "lumen_above_0": int((lumen > 0).sum()),
        "lumen_at_least_half": int(half.sum()),
        "line": int((line >= 0).sum()),
        "vessel_half_or_line": int(vessel.sum()),
        "rim_lumen_but_no_vessel": int(((lumen > 0) & ~vessel).sum()),
        "share_of_lumen_volume_in_vessel": round(
            float(lumen[vessel].sum(dtype=np.float64)) / total, 4
        ),
        "share_of_lumen_volume_in_rim": round(
            float(lumen[(lumen > 0) & ~vessel].sum(dtype=np.float64)) / total, 4
        ),
        "lumen_mm3": round(total * voxel_um3 / 1e9, 6),
    }
    # how the three kinds divide the vessel voxels, and where the holder of the line
    # and the holder of the lumen are of two kinds
    kind = made["kind"]
    kind_of_line = np.where(line >= 0, segments["kind"].to_numpy()[np.maximum(line, 0)], 0)
    result["kinds_of_vessel_voxels"] = [int((kind[vessel] == n).sum()) for n in (1, 2, 3)]
    result["line_and_piece_of_two_kinds"] = int(((line >= 0) & (kind_of_line != kind)).sum())
    bits = made["classes"]
    artery = (bits & np.uint16(0b11111)) > 0
    vein = (bits & np.uint16(0b11111 << 5)) > 0
    capillary = (bits & np.uint16(0b11111 << 10)) > 0
    kinds_there = artery.astype(np.int8) + vein + capillary
    result["vessel_voxels_with_two_kinds"] = int((vessel & (kinds_there > 1)).sum())
    result["vessel_voxels_with_artery_and_vein"] = int((vessel & artery & vein).sum())
    result["half_voxels_with_two_kinds"] = int((half & (kinds_there > 1)).sum())

    # pieces and their voxels
    in_field = np.unique(piece[piece >= 0])
    on_line = np.unique(line[line >= 0])
    result["pieces"] = {
        "of_the_scene": int(len(tubes.radius_um)),
        "holding_a_voxel_in_piece": int(len(in_field)),
        "holding_a_voxel_in_line": int(len(on_line)),
    }

    # what a still scan could show
    started = time.perf_counter()
    shown = shown_by_a_still_scan(built, shape)
    result["shown_s"] = round(time.perf_counter() - started, 2)
    result["shown"] = {
        "voxels_shown": int(shown.sum()),
        "vessel_voxels_not_shown": int((vessel & ~shown).sum()),
        "share_of_vessel_voxels_not_shown": round(
            float((vessel & ~shown).sum()) / vessel.sum(), 4
        ),
        "shown_without_any_lumen": int((shown & ~(lumen > 0)).sum()),
        "shown_and_vessel": int((shown & vessel).sum()),
    }
    # is the part not shown a run from some depth downward in each A-scan?
    last_shown = np.where(
        shown.any(axis=0), shape[0] - 1 - np.argmax(shown[::-1], axis=0), -1
    )
    depth_index = np.arange(shape[0])[:, None, None]
    below = vessel & ~shown & (depth_index > last_shown[None])
    result["shown"]["vessel_not_shown_that_lies_below_the_last_shown_cell"] = int(below.sum())

    # the file as proposed, and other encodings
    calibre = made["calibre_um"]
    layer = made["layer"]
    grid_arrays = {
        "depth_top_um": np.float64(TOP_UM),
        "depth_step_um": np.float64(STEP_UM),
        "pitch_um": np.float64(grid.pitch_um),
    }
    proposed = {
        "lumen": lumen.astype(np.float16),
        "kind": kind.astype(np.uint8),
        "bed": made["bed"].astype(np.int8),
        "calibre_um": calibre.astype(np.float16),
        "piece": piece.astype(np.int32),
        "line": line.astype(np.int32),
        "layer": layer.astype(np.uint8),
        **grid_arrays,
    }
    sizes = {name: len(npz({name: array})) for name, array in proposed.items()}
    whole = npz(proposed)
    result["file_bytes"] = {"whole": len(whole), "by_array": sizes}
    result["other_encodings_bytes"] = {
        "lumen_float32": len(npz({"lumen": lumen})),
        "lumen_uint8_255": len(npz({"lumen": np.round(lumen * 255).astype(np.uint8)})),
        "calibre_float32": len(npz({"calibre_um": calibre})),
        "calibre_uint16_tenths": len(
            npz({"calibre": np.round(calibre.astype(np.float64) * 10).astype(np.uint16)})
        ),
        "vessel_bool": len(npz({"vessel": vessel.astype(np.uint8)})),
        "shown_bytes": len(npz({"shown": shown.astype(np.uint8)})),
        "shown_packed_bits": len(npz({"shown": np.packbits(shown, axis=None)})),
        "classes_uint16": len(npz({"classes": bits})),
        "several": len(npz({"several": made["several"].astype(np.uint8)})),
        "nifti_gz_lumen_float32": len(
            nifti(lumen.astype(np.float32), (grid.pitch_um,) * 2 + (5.0,))
        ),
        "nifti_gz_kind_uint8": len(
            nifti(kind.astype(np.uint8), (grid.pitch_um,) * 2 + (5.0,))
        ),
        "nifti_gz_piece_int32": len(
            nifti(piece.astype(np.int32), (grid.pitch_um,) * 2 + (5.0,))
        ),
        "scene_own_cells_lumen_float16": len(
            npz({"lumen": tb.model_grid(truth, built)["lumen"].astype(np.float16)})
        ),
    }
    result["raw_bytes_in_memory"] = int(sum(array.nbytes for array in proposed.values()))
    float16_error = float(np.abs(lumen.astype(np.float16).astype(np.float64) - lumen).max())
    result["float16_largest_error_of_a_share"] = float16_error
    result["calibre_float16_largest_error_um"] = float(
        np.abs(calibre.astype(np.float16).astype(np.float64) - calibre).max()
    )
    result["byte_rounds_to_0"] = int(((lumen > 0) & (np.round(lumen * 255) == 0)).sum())

    # the same bytes twice, and the loader of a recipient
    result["same_bytes_twice"] = whole == npz(proposed)
    path = Path(out).with_suffix(".npz")
    path.write_bytes(whole)
    started = time.perf_counter()
    read = np.load(path)
    loaded = {name: read[name] for name in read.files}
    result["load_all_s"] = round(time.perf_counter() - started, 3)
    started = time.perf_counter()
    one = np.load(path)["lumen"]
    result["load_lumen_s"] = round(time.perf_counter() - started, 3)
    result["loaded_not_equal"] = [
        name
        for name in proposed
        if loaded[name].dtype != np.asarray(proposed[name]).dtype
        or loaded[name].tobytes() != np.asarray(proposed[name]).tobytes()
    ]
    result["nan_in"] = [
        name
        for name in proposed
        if np.asarray(proposed[name]).dtype.kind == "f" and np.isnan(proposed[name]).any()
    ]
    path.unlink()

    # a voxel to its piece and back, with the tables
    k, r, c = (int(v[0]) for v in np.nonzero(line >= 0))
    row = int(line[k, r, c])
    a = tubes.a_um[np.flatnonzero(tubes.row == row)[0]] if hasattr(tubes, "row") else None
    result["first_line_voxel"] = [k, r, c, row]
    result["tubes_fields"] = list(tubes._fields)
    order = np.argsort(piece, axis=None, kind="stable")
    started = time.perf_counter()
    sorted_piece = piece.ravel()[order]
    begin = np.searchsorted(sorted_piece, row)
    end = np.searchsorted(sorted_piece, row, side="right")
    result["voxels_of_that_piece"] = int(end - begin)
    result["piece_to_voxels_index_s"] = round(time.perf_counter() - started, 3)

    result["peak_mb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1)
    Path(out).write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
