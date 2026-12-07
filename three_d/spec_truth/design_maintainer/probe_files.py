"""Probe for the proposal of the maintainer: what the truth volume of one scene costs as
a file. One simulated prototype network (not an eye of the package), read through the
legacy adapter, on the preset plex_3mm, which carries no notice. Nothing random is drawn.
The tubes are drawn by the scratch module of experiment 3D-1, which is read only here.

    python -B probe_files.py NETWORK_PREFIX TUBES_DIRECTORY OUT.json
"""

from __future__ import annotations

import gzip
import hashlib
import io
import json
import resource
import struct
import sys
import time
import zipfile
import zlib
from typing import Any

import numpy as np
import pandas as pd


def peak_mb() -> float:
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1)


def npy(array: np.ndarray) -> bytes:
    buffer = io.BytesIO()
    np.lib.format.write_array(buffer, np.ascontiguousarray(array), allow_pickle=False)
    return buffer.getvalue()


def npz(arrays: dict[str, np.ndarray], level: int) -> bytes:
    """A zip of .npy members without the time of writing, deflated at a stated level."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED, compresslevel=level) as archive:
        for name, array in arrays.items():
            member = zipfile.ZipInfo(f"{name}.npy")
            member.compress_type = zipfile.ZIP_DEFLATED
            with archive.open(member, "w", force_zip64=True) as file:
                np.lib.format.write_array(
                    file, np.ascontiguousarray(array), allow_pickle=False
                )
    return buffer.getvalue()


def nifti(array: np.ndarray, voxel_mm: tuple[float, float, float], level: int) -> bytes:
    """A NIfTI-1 file of one array (depth, row, column), written by hand and gzipped
    without a time: 348 bytes of head, 4 of extension, the array in the order of the
    format (the first axis runs fastest)."""
    codes = {"uint8": (2, 8), "int16": (4, 16), "int32": (8, 32), "uint16": (512, 16)}
    code, bits = codes[array.dtype.name]
    data = np.ascontiguousarray(array.transpose(2, 1, 0))  # x = column, y = row, z = depth
    head = bytearray(348)
    struct.pack_into("<i", head, 0, 348)
    struct.pack_into("<8h", head, 40, 3, *data.shape, 1, 1, 1, 1)
    struct.pack_into("<hh", head, 70, code, bits)
    struct.pack_into("<8f", head, 76, 1.0, *voxel_mm, 0.0, 0.0, 0.0, 0.0)
    struct.pack_into("<f", head, 108, 352.0)
    struct.pack_into("<f", head, 112, 1.0)
    struct.pack_into("<B", head, 123, 2)  # mm
    struct.pack_into("<hh", head, 252, 0, 1)  # qform 0, sform 1
    struct.pack_into("<4f", head, 280, voxel_mm[0], 0.0, 0.0, 0.0)
    struct.pack_into("<4f", head, 296, 0.0, voxel_mm[1], 0.0, 0.0)
    struct.pack_into("<4f", head, 312, 0.0, 0.0, voxel_mm[2], 0.0)
    head[344:348] = b"n+1\0"
    body = bytes(head) + b"\0\0\0\0" + data.tobytes(order="F")
    return gzip.compress(body, compresslevel=level, mtime=0)


def main(prefix: str, tubes_directory: str, out: str) -> None:
    sys.path.insert(0, tubes_directory)
    import tubes as tb
    from vivarium_eye_vessels.octa import presets, scene

    started = time.perf_counter()
    nodes = pd.read_parquet(prefix + "_nodes.parquet")
    segments = pd.read_parquet(prefix + "_segments.parquet")
    with open(prefix + ".json") as file:
        meta = json.load(file)
    layer_grid = dict(np.load(prefix + "_layers.npz"))
    nodes, segments, meta, surfaces = scene.legacy_network(
        nodes, segments, meta, layer_grid=layer_grid
    )
    made_scene = scene.build_scene(
        nodes, segments, meta, surfaces, presets.PRESETS["plex_3mm"]
    )
    result: dict[str, Any] = {
        "network": prefix.rsplit("/", 1)[-1],
        "preset": "plex_3mm",
        "zlib": zlib.ZLIB_RUNTIME_VERSION,
        "numpy": np.__version__,
        "scene_seconds": round(time.perf_counter() - started, 2),
        "peak_mb_after_scene": peak_mb(),
    }
    grid = made_scene.grid
    started = time.perf_counter()
    tubes, plane = tb.of_scene(made_scene)
    truth = tb.draw(tubes, plane)
    made = tb.model_grid(truth, made_scene)
    result["truth_seconds"] = round(time.perf_counter() - started, 2)
    result["peak_mb_after_truth"] = peak_mb()
    lumen = made["lumen"].astype(np.float64)
    shape = lumen.shape
    result["shape"] = list(shape)
    result["k_top"] = int(grid.k_top)
    has = lumen > 0
    result["voxels"] = int(lumen.size)
    result["voxels_with_lumen"] = int(has.sum())

    u16 = np.rint(lumen * 65535.0).astype(np.uint16)
    u8 = np.rint(lumen * 255.0).astype(np.uint8)
    ten_thousandths = np.rint(lumen * 10000.0).astype(np.uint16)
    result["lumen_codes"] = {
        "sum_of_shares": float(lumen.sum()),
        "uint16_over_65535": {
            "sum": float(u16.sum(dtype=np.int64) / 65535.0),
            "lumen_voxels_with_code_0": int((has & (u16 == 0)).sum()),
            "largest_error": float(np.abs(u16 / 65535.0 - lumen).max()),
        },
        "uint16_over_10000": {
            "sum": float(ten_thousandths.sum(dtype=np.int64) / 10000.0),
            "lumen_voxels_with_code_0": int((has & (ten_thousandths == 0)).sum()),
            "largest_error": float(np.abs(ten_thousandths / 10000.0 - lumen).max()),
        },
        "uint8_over_255": {
            "sum": float(u8.sum(dtype=np.int64) / 255.0),
            "lumen_voxels_with_code_0": int((has & (u8 == 0)).sum()),
            "largest_error": float(np.abs(u8 / 255.0 - lumen).max()),
        },
    }
    calibre_tenths = np.rint(made["calibre_um"].astype(np.float64) * 10.0).astype(np.uint16)
    axis = (made["line"] >= 0).astype(np.uint8)

    started = time.perf_counter()
    a, per = grid.a_scans, 4
    margin = grid.margin_px
    cells_a = np.zeros(shape, dtype=np.uint16)
    fine = np.zeros((shape[0], grid.side_px, grid.side_px), dtype=np.uint8)
    for n in range(shape[0]):
        cover = np.asarray(made_scene.cell(grid.k_top + n).cover)
        fine[n] = cover
        field = cover[margin : margin + per * a, margin : margin + per * a]
        cells_a[n] = field.reshape(a, per, a, per).sum(axis=(1, 3), dtype=np.uint16)
    result["cells_seconds"] = round(time.perf_counter() - started, 2)
    fine_field = fine[:, margin : margin + per * a, margin : margin + per * a]

    candidates: dict[str, np.ndarray] = {
        "lumen_uint16_65535": u16,
        "lumen_uint16_10000": ten_thousandths,
        "lumen_uint8_255": u8,
        "lumen_float16": made["lumen"].astype(np.float16),
        "lumen_float32": made["lumen"],
        "kind_uint8": made["kind"],
        "bed_int8": made["bed"],
        "calibre_uint16_tenths": calibre_tenths,
        "calibre_float32": made["calibre_um"],
        "piece_int32": made["piece"],
        "line_int32": made["line"],
        "axis_uint8": axis,
        "classes_uint16": made["classes"],
        "several_uint8": made["several"].astype(np.uint8),
        "layer_uint8": made["layer"],
        "cells_uint16_sum_of_16": cells_a,
        "cover_fine_field_and_margin_uint8": fine,
        "cover_fine_field_uint8": np.ascontiguousarray(fine_field),
    }
    sizes: dict[str, Any] = {}
    for name, array in candidates.items():
        raw = npy(array)
        entry: dict[str, Any] = {"raw_bytes": len(raw)}
        for level in (1, 6, 9):
            began = time.perf_counter()
            packed = zlib.compress(raw, level)
            entry[f"deflate_{level}_bytes"] = len(packed)
            entry[f"deflate_{level}_seconds"] = round(time.perf_counter() - began, 3)
        sizes[name] = entry
    result["arrays"] = sizes

    proposed = {
        "lumen": u16,
        "kind": made["kind"],
        "bed": made["bed"],
        "calibre": calibre_tenths,
        "piece": made["piece"],
        "axis": made["line"],
        "layer": made["layer"],
        "cells": cells_a,
    }
    files: dict[str, Any] = {}
    for level in (6, 9):
        began = time.perf_counter()
        first = npz(proposed, level)
        seconds = time.perf_counter() - began
        second = npz(proposed, level)
        files[f"npz_level_{level}"] = {
            "bytes": len(first),
            "seconds": round(seconds, 2),
            "same_bytes_twice": first == second,
            "sha256": hashlib.sha256(first).hexdigest(),
        }
    began = time.perf_counter()
    read = np.load(io.BytesIO(npz(proposed, 6)))
    back = {name: read[name] for name in proposed}
    files["npz_read_seconds"] = round(time.perf_counter() - began, 2)
    files["npz_comes_back_the_same"] = all(
        np.array_equal(back[name], array) and back[name].dtype == array.dtype
        for name, array in proposed.items()
    )
    voxel_mm = (grid.pitch_um / 1000.0, grid.pitch_um / 1000.0, 0.005)
    of_nifti: dict[str, Any] = {}
    total = 0
    began = time.perf_counter()
    for name, array in proposed.items():
        stored = array.astype(np.uint8) if array.dtype == np.int8 else array
        one, two = nifti(stored, voxel_mm, 6), nifti(stored, voxel_mm, 6)
        of_nifti[name] = {"bytes": len(one), "same_bytes_twice": one == two}
        total += len(one)
    files["nifti_gz_level_6"] = {
        "one_file_an_array": of_nifti,
        "bytes": total,
        "seconds_for_two_writes": round(time.perf_counter() - began, 2),
    }
    result["files"] = files
    arrays_digest = hashlib.sha256()
    for name, array in proposed.items():
        arrays_digest.update(name.encode())
        arrays_digest.update(npy(array))
    result["sha256_of_the_arrays"] = arrays_digest.hexdigest()
    result["peak_mb_of_the_process"] = peak_mb()
    with open(out, "w") as file:
        json.dump(result, file, indent=1)
        file.write("\n")
    print(json.dumps({k: v for k, v in result.items() if k != "arrays"}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
