"""Second probe of the maintainer's proposal. (a) Whether a deflate level that is given
to a zip archive reaches a member that is opened with a ZipInfo, and whether level 6 is
the default. (b) The new memory that one band of fine rows takes while its tubes are
drawn, by the scratch module of experiment 3D-1 (read only), on one prototype network
with the preset plex_3mm, which carries no notice.

    python -B probe_bands.py NETWORK_PREFIX TUBES_DIRECTORY OUT.json
"""

from __future__ import annotations

import io
import json
import sys
import time
import tracemalloc
import zipfile
import zlib
from typing import Any

import numpy as np
import pandas as pd


def by_open(array: np.ndarray, level: int | None) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED, compresslevel=level) as archive:
        member = zipfile.ZipInfo("a.npy")
        member.compress_type = zipfile.ZIP_DEFLATED
        with archive.open(member, "w", force_zip64=True) as file:
            np.lib.format.write_array(file, array, allow_pickle=False)
    return buffer.getvalue()


def by_writestr(array: np.ndarray, level: int) -> bytes:
    inner = io.BytesIO()
    np.lib.format.write_array(inner, array, allow_pickle=False)
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        member = zipfile.ZipInfo("a.npy")
        archive.writestr(member, inner.getvalue(), zipfile.ZIP_DEFLATED, compresslevel=level)
    return buffer.getvalue()


def main(prefix: str, tubes_directory: str, out: str) -> None:
    sys.path.insert(0, tubes_directory)
    import tubes as tb
    from vivarium_eye_vessels.octa import presets, scene

    result: dict[str, Any] = {
        "python": sys.version.split()[0],
        "zlib": zlib.ZLIB_RUNTIME_VERSION,
    }
    rng = np.random.default_rng(1)
    planted = (rng.random((40, 64, 64)) < 0.05).astype(np.uint16) * rng.integers(
        1, 65535, (40, 64, 64), dtype=np.uint16
    )
    result["levels"] = {
        "open_with_ZipInfo_level_None": len(by_open(planted, None)),
        "open_with_ZipInfo_level_1": len(by_open(planted, 1)),
        "open_with_ZipInfo_level_9": len(by_open(planted, 9)),
        "open_gives_the_same_bytes_whatever_the_level": by_open(planted, 1)
        == by_open(planted, 9)
        == by_open(planted, None),
        "writestr_level_1": len(by_writestr(planted, 1)),
        "writestr_level_6": len(by_writestr(planted, 6)),
        "writestr_level_9": len(by_writestr(planted, 9)),
        "writestr_level_6_is_the_bytes_of_open": by_writestr(planted, 6)
        == by_open(planted, None),
        "date_of_a_member": list(zipfile.ZipInfo("a.npy").date_time),
    }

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
    tubes, plane = tb.of_scene(made_scene)
    use = np.arange(len(tubes.radius_um))
    rank_of = tb.ranks(tubes)
    by_rank = np.argsort(rank_of)
    bits = tb.class_bits(tubes.kind, tubes.bed)[by_rank]
    columns = plane.side * plane.side
    bands: dict[str, Any] = {}
    for a_scans in (16, 32, 64):
        rows = a_scans * plane.fine
        peaks, kept, seconds = [], [], 0.0
        for row in range(0, plane.side, rows):
            tracemalloc.start()
            began = time.perf_counter()
            piece, pixel, lo, hi = tb.chords(
                tubes, use, plane, (row, min(row + rows, plane.side))
            )
            if len(piece):
                *made, runs = tb._lumen_voxels(piece, pixel, lo, hi, rank_of, bits, columns)
                kept.append(sum(array.nbytes for array in made))
            seconds += time.perf_counter() - began
            peaks.append(tracemalloc.get_traced_memory()[1])
            tracemalloc.stop()
        bands[f"{a_scans}_a_scans"] = {
            "bands": len(peaks),
            "largest_new_memory_mb": round(max(peaks) / 2**20, 1),
            "largest_store_of_a_band_mb": round(max(kept) / 2**20, 1),
            "seconds_all_bands": round(seconds, 2),
        }
    result["bands_of_fine_rows"] = bands
    result["grid"] = {
        "a_scans": int(made_scene.grid.a_scans),
        "cells": int(made_scene.grid.cells),
        "pieces": int(len(use)),
    }
    with open(out, "w") as file:
        json.dump(result, file, indent=1)
        file.write("\n")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
