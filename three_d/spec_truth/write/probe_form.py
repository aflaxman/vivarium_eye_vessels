"""One truth file and one cells file in the form of the draft specification, from a prototype
network, and the README's lines run on them.

The tubes are those of the scratch module of experiment 3D-1 (read only), with the chord ends
rounded to whole steps by the wrapper of ``design_rule/probe_rule.py``. The network is a simulated
prototype read through the legacy adapter: not an eye of the package. Nothing random is drawn.
"""

from __future__ import annotations

import hashlib
import io
import json
import os
import resource
import sys
import time
import zipfile
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

BASE = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad"
sys.path.insert(0, f"{BASE}/three_d/spec_truth/design_rule")
import probe_rule as pr  # noqa: E402

from vivarium_eye_vessels.octa import presets, scene  # noqa: E402

tb = pr.tb
FIRST_CELL, CELLS, UNITS = -4, 64, 20480


def npz(arrays: dict[str, np.ndarray]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, array in arrays.items():
            member = zipfile.ZipInfo(f"{name}.npy")
            member.compress_type = zipfile.ZIP_DEFLATED
            with archive.open(member, "w", force_zip64=True) as file:
                np.lib.format.write_array(file, np.ascontiguousarray(array), allow_pickle=False)
    return buffer.getvalue()


def peak_mb() -> float:
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1)


def main(eye: str, preset: str) -> None:
    here = Path(__file__).resolve().parent
    out = here / "form"
    prefix = f"{BASE}/octa/round3/combined/networks/{eye}_3mm_fovea"
    nodes = pd.read_parquet(prefix + "_nodes.parquet")
    segments = pd.read_parquet(prefix + "_segments.parquet")
    meta = json.load(open(prefix + ".json"))
    layer_grid = dict(np.load(prefix + "_layers.npz"))
    nodes, segments, meta, surfaces = scene.legacy_network(nodes, segments, meta, layer_grid=layer_grid)
    made = scene.build_scene(nodes, segments, meta, surfaces, presets.PRESETS[preset])
    grid = made.grid
    found: dict[str, Any] = {
        "network": f"{eye}_3mm_fovea",
        "preset": preset,
        "a_scans": int(grid.a_scans),
        "scene_cells": [int(grid.k_top), int(grid.k_top + grid.cells - 1)],
        "file_cells": [FIRST_CELL, FIRST_CELL + CELLS - 1],
    }
    tubes, plane = tb.of_scene(made, 4)
    pr.ROUND["on"] = True
    start = time.time()
    store = tb.draw(tubes, plane)
    found["draw_seconds"] = round(time.time() - start, 1)
    start = time.time()
    on = tb._on_grid(store, made, 5.0 * FIRST_CELL, 5.0, CELLS, None)
    found["grid_seconds"] = round(time.time() - start, 1)
    found["lumen_outside_the_standard_axis_um3"] = float(on["outside_um3"])
    units = np.rint(on["lumen"].astype(np.float64) * UNITS).astype(np.int64)
    found["shares_are_whole_units"] = bool(np.array_equal((units / UNITS).astype(np.float32), on["lumen"]))
    lumen = units.astype(np.uint16)
    piece, centreline = on["piece"], on["line"]
    radius_mm = segments["radius"].to_numpy()
    calibre = np.where(piece >= 0, np.float32(2.0) * (radius_mm[piece] * 1000.0), 0.0).astype(np.float32)
    found["calibre_largest_difference_from_the_scratch_array_um"] = float(
        np.abs(calibre - on["calibre_um"]).max()
    )
    kinds = np.zeros(lumen.shape, np.uint8)
    beds = np.zeros(lumen.shape, np.uint8)
    for k in range(3):
        for b in range(5):
            has = ((on["classes"] >> (k * 5 + b)) & 1).astype(np.uint8)
            kinds |= has << k
            beds |= has << b
    vessel = ((lumen >= UNITS // 2) | (centreline >= 0)).astype(np.uint8)
    pitch_mm = float(grid.pitch_um) / 1000.0
    cx, cy = (float(v) for v in grid.centre_mm)
    half = float(grid.field_mm) / 2.0
    origin = np.array([(FIRST_CELL + 0.5) * 0.005, cy + half - pitch_mm / 2.0, cx - half + pitch_mm / 2.0])
    step = np.array([0.005, -pitch_mm, pitch_mm])
    truth = {
        "lumen": lumen,
        "vessel": vessel,
        "piece": piece,
        "kind": on["kind"],
        "bed": on["bed"],
        "calibre_um": calibre,
        "centreline": centreline,
        "kinds": kinds,
        "beds": beds,
        "layer": on["layer"],
        "origin_mm": origin,
        "step_mm": step,
        "first_cell": np.array([FIRST_CELL], np.int64),
        "lines": np.array([4], np.int64),
    }
    found["types"] = {name: str(array.dtype) for name, array in truth.items()}
    found["one_mind"] = {
        "lumen_and_piece": bool(np.array_equal(lumen > 0, piece >= 0)),
        "kind": bool(np.array_equal(lumen > 0, truth["kind"] > 0)),
        "bed": bool(np.array_equal(lumen > 0, truth["bed"] >= 0)),
        "calibre": bool(np.array_equal(lumen > 0, calibre > 0)),
        "kinds": bool(np.array_equal(lumen > 0, kinds > 0)),
        "beds": bool(np.array_equal(lumen > 0, beds > 0)),
        "kinds_has_the_bit_of_kind": bool(
            ((kinds[piece >= 0] >> (truth["kind"][piece >= 0] - 1)) & 1).all()
        ),
        "beds_has_the_bit_of_bed": bool(((beds[piece >= 0] >> truth["bed"][piece >= 0]) & 1).all()),
    }
    found["counts"] = {
        "voxels": int(lumen.size),
        "voxels_lumen": int((lumen > 0).sum()),
        "voxels_vessel": int(vessel.sum()),
        "voxels_centreline": int((centreline >= 0).sum()),
        "centreline_voxels_below_half": int(((centreline >= 0) & (lumen < UNITS // 2)).sum()),
        "centreline_voxels_without_lumen": int(((centreline >= 0) & (lumen == 0)).sum()),
        "voxels_two_kinds": int((np.bitwise_count(kinds) > 1).sum()),
        "voxels_two_beds": int((np.bitwise_count(beds) > 1).sum()),
        "voxels_artery_and_vein": int(((kinds & 3) == 3).sum()),
        "lumen_units": int(units.sum()),
        "lumen_units_in_vessel": int(units[vessel > 0].sum()),
        "first_and_last_plane_with_lumen": [
            int(np.flatnonzero((lumen > 0).any(axis=(1, 2)))[0]),
            int(np.flatnonzero((lumen > 0).any(axis=(1, 2)))[-1]),
        ],
    }
    start = time.time()
    packed = npz(truth)
    found["pack_seconds"] = round(time.time() - start, 1)
    found["truth_file_bytes"] = len(packed)
    found["truth_file_same_bytes_twice"] = packed == npz(truth)
    found["packed_bytes_by_array"] = {name: len(npz({name: array})) for name, array in truth.items()}

    margin = (int(grid.side_px) - 4 * int(grid.a_scans)) // 2
    full = tb.en_face(made)
    cover = np.zeros((CELLS, 4 * grid.a_scans, 4 * grid.a_scans), np.uint8)
    lost = 0
    for number in range(int(grid.cells)):
        index = int(grid.k_top) + number - FIRST_CELL
        plane_of_field = full[number, margin : margin + 4 * grid.a_scans, margin : margin + 4 * grid.a_scans]
        if 0 <= index < CELLS:
            cover[index] = plane_of_field
        else:
            lost += int((plane_of_field > 0).sum())
    del full
    found["fine_pixels_with_cover_outside_the_file"] = lost
    cells: dict[str, np.ndarray] = {"cover": cover}
    depth = np.arange(CELLS)[:, None, None]
    equal: dict[str, Any] = {}
    for name, slab in made.slabs.items():
        first = np.clip(np.asarray(slab.first, np.int64) - FIRST_CELL, 0, CELLS).astype(np.int16)
        end = np.clip(np.asarray(slab.end, np.int64) - FIRST_CELL, 0, CELLS).astype(np.int16)
        cells[f"slab_first_{name}"], cells[f"slab_end_{name}"] = first, end
        inside = (depth >= first) & (depth < end)
        inside = np.repeat(np.repeat(inside, 4, axis=1), 4, axis=2)
        fine = np.where(inside, cover, 0).max(axis=0)
        equal[name] = {
            "largest_cover_is_the_slab_s_lumen_byte_for_byte": bool(np.array_equal(fine, slab.lumen)),
            "a_scans_whose_slab_ends_below_the_file": int((np.asarray(slab.end) - FIRST_CELL > CELLS).sum()),
            "cells_of_the_slab_in_the_file": [int((end - first).min()), int((end - first).max())],
        }
    found["slabs"] = equal
    cells["first_cell"] = np.array([FIRST_CELL], np.int64)
    packed_cells = npz(cells)
    found["cells_file_bytes"] = len(packed_cells)
    a = int(grid.a_scans)
    on_a_scans = cover.reshape(CELLS, a, 4, a, 4).sum(axis=(2, 4), dtype=np.uint16)
    found["truth_against_cells"] = {
        "voxels_truth_only": int(((lumen > 0) & (on_a_scans == 0)).sum()),
        "voxels_cells_only": int(((lumen == 0) & (on_a_scans > 0)).sum()),
    }
    del on_a_scans

    name = f"e{eye[3:]}_ffovea_p9"
    for folder in ("truth", "cells", "shown", "networks"):
        (out / folder).mkdir(parents=True, exist_ok=True)
    (out / "truth" / f"{name}.npz").write_bytes(packed)
    (out / "cells" / f"{name}.npz").write_bytes(packed_cells)
    np.savez_compressed(out / "shown" / f"{name}_s000.npz", shown=np.zeros(lumen.shape, np.uint8))
    nodes[["x", "y", "depth"]].to_parquet(out / "networks" / f"{name}_nodes.parquet")
    segments.to_parquet(out / "networks" / f"{name}_segments.parquet")
    digest = hashlib.sha256()
    for key in sorted(truth):
        array = np.ascontiguousarray(truth[key])
        digest.update(f"{key} {array.dtype.str} {array.shape}\n".encode())
        digest.update(array.tobytes())
    pd.DataFrame({"scene": [name], "truth_sha256": [digest.hexdigest()]}).to_parquet(out / "scenes.parquet")
    pd.DataFrame({"id": [f"{name}_s000"], "scene": [name]}).to_parquet(out / "scans.parquet")
    del truth, cells, cover, packed, packed_cells

    os.chdir(out)
    names: dict[str, Any] = {}
    start = time.time()
    exec(compile((here / "readme_lines.py").read_text(), "readme_lines.py", "exec"), names)
    found["readme_lines_seconds"] = round(time.time() - start, 1)
    voxels = names["voxels"]
    shape = np.array(lumen.shape)
    inside_grid = ((voxels >= 0) & (voxels < shape)).all(axis=1)
    widest = np.zeros(len(nodes))
    for end_name in ("a", "b"):
        np.maximum.at(widest, segments[end_name].to_numpy(), radius_mm)
    used = np.zeros(len(nodes), bool)
    used[segments["a"].to_numpy()] = True
    used[segments["b"].to_numpy()] = True
    ask = inside_grid & used
    k, i, j = (voxels[ask, n] for n in range(3))
    line = centreline[k, i, j]
    as_wide = (line >= 0) & (radius_mm[np.maximum(line, 0)] >= widest[ask] - 1e-12)
    found["readme"] = {
        "nodes_in_the_grid": int(ask.sum()),
        "of_them_in_a_voxel_whose_centreline_names_a_piece_at_least_as_wide": int(as_wide.sum()),
        "of_them_in_a_voxel_without_a_centreline": int((line < 0).sum()),
        "digest_same": bool(names["same"]),
        "lumen_mm3_by_the_readme_line": float(names["lumen_mm3"]),
        "label_shape_and_type": [list(names["label"].shape), str(names["label"].dtype)],
        "label_mean_is_the_mean_of_the_slab_s_lumen": bool(
            abs(float(names["label"].mean()) - float(made.slabs["superficial"].lumen.mean()) / 255.0) < 1e-6
        ),
        "share_largest": float(names["share"].max()),
        "classes_found": [int(v) for v in np.unique(names["classes"])],
    }
    found["peak_mb_of_the_process"] = peak_mb()
    (here / f"probe_form_{eye}_{preset}.json").write_text(json.dumps(found, indent=1) + "\n")
    print(json.dumps(found, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
