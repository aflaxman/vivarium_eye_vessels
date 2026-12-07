"""The numbers, equalities and costs of the draft specification of the truth volume, made again.

Simulated prototype networks only, read through the legacy adapter: not eyes of the package.
The tubes are those of the scratch module of experiment 3D-1 (read only), with the chord ends
rounded to whole steps by the wrapper of ``design_rule/probe_rule.py``. What is new here is the
laying of the lines on the voxels band by band (the form that the draft asks of the package),
a union of the tubes counted on lattice points, and the checks.

Usage: probe_numbers.py cost  EYE PRESET OUT_JSON [WRITE_DIR]
       probe_numbers.py check EYE PRESET OUT_JSON [WRITE_DIR]
       probe_numbers.py union EYE PRESET OUT_JSON
       probe_numbers.py big   TUBES_NPZ A_SCANS PITCH_UM OUT_JSON

cost   one scene in the form of the draft and nothing else: scene, truth in bands of 16 A-scan
       rows, layer, the cells file, both packed (and written); seconds and peak memory
check  the same, then: the banded arrays against the scratch form all at once, units conserved,
       the largest cover over a slab against the slab's lumen and against the 2D lumen label of
       a still scan, each kind and bed drawn by itself (seconds), digests
union  each kind and bed drawn by itself against the union of its tubes on lattice points
big    a stand-in for a 6 mm field (copies of a 3 mm field side by side), truth only, in bands
"""

from __future__ import annotations

import hashlib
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

BASE = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad"
sys.path.insert(0, f"{BASE}/three_d/spec_truth/design_rule")
import probe_rule as pr  # noqa: E402

tb = pr.tb
FIRST_CELL, CELLS, UNITS, BAND = -4, 64, 20480, 16


def peak_mb() -> float:
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1)


def npz(arrays: dict[str, np.ndarray]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, array in arrays.items():
            member = zipfile.ZipInfo(f"{name}.npy")
            member.compress_type = zipfile.ZIP_DEFLATED
            with archive.open(member, "w", force_zip64=True) as file:
                np.lib.format.write_array(file, np.ascontiguousarray(array), allow_pickle=False)
    return buffer.getvalue()


def digest_of(arrays: dict[str, np.ndarray]) -> str:
    digest = hashlib.sha256()
    for name in sorted(arrays):
        array = np.ascontiguousarray(arrays[name])
        digest.update(f"{name} {array.dtype.str} {array.shape}\n".encode())
        digest.update(array.tobytes())
    return digest.hexdigest()


def read_scene(eye: str, preset: str) -> tuple[Any, pd.DataFrame]:
    from vivarium_eye_vessels.octa import presets, scene

    prefix = f"{BASE}/octa/round3/combined/networks/{eye}_3mm_fovea"
    nodes = pd.read_parquet(prefix + "_nodes.parquet")
    segments = pd.read_parquet(prefix + "_segments.parquet")
    meta = json.load(open(prefix + ".json"))
    layer_grid = dict(np.load(prefix + "_layers.npz"))
    nodes, segments, meta, surfaces = scene.legacy_network(nodes, segments, meta, layer_grid=layer_grid)
    return scene.build_scene(nodes, segments, meta, surfaces, presets.PRESETS[preset]), segments


def in_bands(
    tubes: Any,
    plane: Any,
    first_cell: int,
    cells: int,
    chosen: np.ndarray | None = None,
    band: int = BAND,
    labels: bool = True,
) -> dict[str, Any]:
    """The lines of the field drawn ``band`` A-scan rows at a time, laid on the voxels and
    dropped. Units are whole steps of merged chord: 20480 to a cell of 5 um."""
    scans, side, f = plane.a_scans, plane.side, plane.fine
    columns, low = side * side, plane.margin
    count = len(tubes.radius_um)
    use = np.arange(count) if chosen is None else np.flatnonzero(chosen)
    rank_of = tb.ranks(tubes)
    by_rank = np.argsort(rank_of)
    bit_by_rank = tb.class_bits(tubes.kind, tubes.bed)[by_rank]
    shape = (cells, scans, scans)
    units = np.zeros(shape, np.int64)
    top = np.full(shape, -1, np.int32) if labels else None
    classes = np.zeros(shape, np.uint16) if labels else None
    outside = on_lines = most = n_chords = 0
    per = 2  # layers of 2.5 um to a cell
    for start in range(0, scans, band):
        rows = (low + f * start, low + f * min(start + band, scans))
        piece, pixel, lo, hi = tb.chords(tubes, use, plane, rows)
        if not len(piece):
            continue
        n_chords += len(piece)
        key, height, rank, bits, _, _ = tb._lumen_voxels(piece, pixel, lo, hi, rank_of, bit_by_rank, columns)
        most = max(most, len(key))
        steps = np.rint(height * pr.UNIT).astype(np.int64)
        if not np.array_equal(steps / pr.UNIT, height):
            raise AssertionError("A height is no whole number of steps.")
        row, column = np.divmod(key % columns, side)
        in_field = (column >= low) & (column < low + f * scans)
        sample = (key // columns - tb._BASE - per * first_cell) // per
        held = in_field & (sample >= 0) & (sample < cells)
        on_lines += int(steps[in_field].sum())
        outside += int(steps[in_field & ~held].sum())
        voxel = (sample[held] * scans + (row[held] - low) // f) * scans + (column[held] - low) // f
        np.add.at(units.reshape(-1), voxel, steps[held])
        if labels:
            np.maximum.at(top.reshape(-1), voxel, rank[held].astype(np.int32))
            np.bitwise_or.at(classes.reshape(-1), voxel, bits[held])
    scale = (f // 4) ** 2 * int(round(pr.UNIT * 16 * 5.0)) // 20480  # 1 for both patterns
    found: dict[str, Any] = {
        "units": units,
        "units_on_the_lines_over_the_field": on_lines,
        "units_outside_the_axis": outside,
        "chords": n_chords,
        "most_fine_voxels_in_a_band": most,
        "scale": scale,
    }
    if not labels:
        return found
    line = np.full(shape, -1, np.int32)
    line_key, line_rank = tb._line_voxels(tubes, use, plane, rank_of)
    row, column = np.divmod(line_key % columns, side)
    sample = (line_key // columns - tb._BASE - per * first_cell) // per
    held = (
        (column >= low) & (column < low + f * scans) & (row >= low) & (row < low + f * scans)
        & (sample >= 0) & (sample < cells)
    )
    voxel = (sample[held] * scans + (row[held] - low) // f) * scans + (column[held] - low) // f
    np.maximum.at(line.reshape(-1), voxel, line_rank[held].astype(np.int32))
    has, has_line = top >= 0, line >= 0
    tube = by_rank[np.where(has, top, 0)]
    found["piece"] = np.where(has, tubes.row[tube], -1).astype(np.int32)
    found["kind"] = np.where(has, tubes.kind[tube], 0).astype(np.uint8)
    found["bed"] = np.where(has, tubes.bed[tube], -1).astype(np.int8)
    found["radius_um"] = np.where(has, tubes.radius_um[tube], 0.0)
    found["centreline"] = np.where(has_line, tubes.row[by_rank[np.where(has_line, line, 0)]], -1).astype(np.int32)
    found["classes"] = classes
    return found


def truth_arrays(made: Any, segments: pd.DataFrame, drawn: dict[str, Any]) -> dict[str, np.ndarray]:
    grid = made.grid
    lumen = drawn["units"].astype(np.uint16)
    piece, centreline = drawn["piece"], drawn["centreline"]
    radius_mm = segments["radius"].to_numpy()
    calibre = np.where(piece >= 0, np.float32(2.0) * (radius_mm[piece] * 1000.0), 0.0).astype(np.float32)
    kinds = np.zeros(lumen.shape, np.uint8)
    beds = np.zeros(lumen.shape, np.uint8)
    for k in range(3):
        for b in range(5):
            has = ((drawn["classes"] >> (k * 5 + b)) & 1).astype(np.uint8)
            kinds |= has << k
            beds |= has << b
    centres = 5.0 * FIRST_CELL + 5.0 * (np.arange(CELLS) + 0.5)
    names = [name for name in tb.SURFACE_ORDER if tb._has(made.surfaces, name)]
    layer = tb.layer_of(made.surfaces.boundary, grid.x_mm(), grid.y_mm(), centres, names, None, float(grid.fine_um))
    pitch_mm = float(grid.pitch_um) / 1000.0
    cx, cy = (float(v) for v in grid.centre_mm)
    half = float(grid.field_mm) / 2.0
    return {
        "lumen": lumen,
        "vessel": ((lumen >= UNITS // 2) | (centreline >= 0)).astype(np.uint8),
        "piece": piece,
        "kind": drawn["kind"],
        "bed": drawn["bed"],
        "calibre_um": calibre,
        "centreline": centreline,
        "kinds": kinds,
        "beds": beds,
        "layer": layer,
        "origin_mm": np.array([(FIRST_CELL + 0.5) * 0.005, cy + half - pitch_mm / 2.0, cx - half + pitch_mm / 2.0]),
        "step_mm": np.array([0.005, -pitch_mm, pitch_mm]),
        "first_cell": np.array([FIRST_CELL], np.int64),
        "lines": np.array([4], np.int64),
    }


def cells_arrays(made: Any) -> tuple[dict[str, np.ndarray], int]:
    grid = made.grid
    a, margin = int(grid.a_scans), int(grid.margin_px)
    cover = np.zeros((CELLS, 4 * a, 4 * a), np.uint8)
    lost = 0
    for number in np.flatnonzero(made.occupied):
        index = int(grid.k_top) + int(number) - FIRST_CELL
        of_field = made.cell(int(grid.k_top + number)).cover[margin : margin + 4 * a, margin : margin + 4 * a]
        if 0 <= index < CELLS:
            cover[index] = of_field
        else:
            lost += int((of_field > 0).sum())
    cells: dict[str, np.ndarray] = {"cover": cover}
    for name, slab in made.slabs.items():
        cells[f"slab_first_{name}"] = np.clip(np.asarray(slab.first, np.int64) - FIRST_CELL, 0, CELLS).astype(np.int16)
        cells[f"slab_end_{name}"] = np.clip(np.asarray(slab.end, np.int64) - FIRST_CELL, 0, CELLS).astype(np.int16)
    cells["first_cell"] = np.array([FIRST_CELL], np.int64)
    return cells, lost


def one_scene(eye: str, preset: str, write: str | None, check: bool) -> dict[str, Any]:
    clock = time.time()
    found: dict[str, Any] = {"network": f"{eye}_3mm_fovea", "preset": preset, "form": "bands of 16 A-scan rows"}
    seconds: dict[str, float] = {}
    peaks: dict[str, float] = {"start": peak_mb()}
    start = time.time()
    made, segments = read_scene(eye, preset)
    grid = made.grid
    seconds["scene"] = round(time.time() - start, 2)
    peaks["after_scene"] = peak_mb()
    found["a_scans"], found["pitch_um"] = int(grid.a_scans), float(grid.pitch_um)
    found["scene_cells"] = [int(grid.k_top), int(grid.k_top + grid.cells - 1)]
    tubes, plane = tb.of_scene(made, 4)
    found["pieces"] = int(len(tubes.radius_um))
    pr.ROUND["on"] = True
    start = time.time()
    drawn = in_bands(tubes, plane, FIRST_CELL, CELLS)
    seconds["truth_in_bands"] = round(time.time() - start, 2)
    peaks["after_truth_in_bands"] = peak_mb()
    start = time.time()
    truth = truth_arrays(made, segments, drawn)
    seconds["arrays_and_layer"] = round(time.time() - start, 2)
    lumen = truth["lumen"]
    found["conserved"] = {
        "units_in_the_voxels": int(drawn["units"].sum()),
        "units_on_the_lines_over_the_field": int(drawn["units_on_the_lines_over_the_field"]),
        "units_outside_the_axis": int(drawn["units_outside_the_axis"]),
        "largest_units_in_a_voxel": int(drawn["units"].max()),
    }
    piece = truth["piece"]
    found["one_mind"] = {
        "piece": bool(np.array_equal(lumen > 0, piece >= 0)),
        "kind": bool(np.array_equal(lumen > 0, truth["kind"] > 0)),
        "bed": bool(np.array_equal(lumen > 0, truth["bed"] >= 0)),
        "calibre": bool(np.array_equal(lumen > 0, truth["calibre_um"] > 0)),
        "kinds": bool(np.array_equal(lumen > 0, truth["kinds"] > 0)),
        "beds": bool(np.array_equal(lumen > 0, truth["beds"] > 0)),
        "kinds_has_the_bit_of_kind": bool(((truth["kinds"][piece >= 0] >> (truth["kind"][piece >= 0] - 1)) & 1).all()),
        "beds_has_the_bit_of_bed": bool(((truth["beds"][piece >= 0] >> truth["bed"][piece >= 0]) & 1).all()),
    }
    start = time.time()
    packed = npz(truth)
    seconds["pack_truth"] = round(time.time() - start, 2)
    peaks["after_truth_packed"] = peak_mb()
    start = time.time()
    cells, lost = cells_arrays(made)
    seconds["cells"] = round(time.time() - start, 2)
    start = time.time()
    packed_cells = npz(cells)
    seconds["pack_cells"] = round(time.time() - start, 2)
    peaks["after_cells_packed"] = peak_mb()
    if write:
        out = Path(write)
        for folder in ("truth", "cells"):
            (out / folder).mkdir(parents=True, exist_ok=True)
        (out / "truth" / f"{eye}.npz").write_bytes(packed)
        (out / "cells" / f"{eye}.npz").write_bytes(packed_cells)
    seconds["all_of_the_scene"] = round(time.time() - clock, 2)
    found["seconds"], found["peak_mb"] = seconds, peaks
    found["bytes"] = {
        "truth_file": len(packed),
        "cells_file": len(packed_cells),
        "truth_file_sha256": hashlib.sha256(packed).hexdigest(),
        "cells_file_sha256": hashlib.sha256(packed_cells).hexdigest(),
        "truth_arrays_digest": digest_of(truth),
        "cells_arrays_digest": digest_of(cells),
        "truth_in_memory": int(sum(a.nbytes for a in truth.values())),
        "cover_in_memory": int(cells["cover"].nbytes),
    }
    cover = cells["cover"]
    a = int(grid.a_scans)
    on_a_scans = cover.reshape(CELLS, a, 4, a, 4).sum(axis=(2, 4), dtype=np.uint16)
    planes = np.flatnonzero((lumen > 0).any(axis=(1, 2)))
    vessel = truth["vessel"] > 0
    total = int(drawn["units"].sum())
    found["counts"] = {
        "voxels_lumen": int((lumen > 0).sum()),
        "voxels_vessel": int(vessel.sum()),
        "voxels_centreline": int((truth["centreline"] >= 0).sum()),
        "centreline_voxels_below_half": int(((truth["centreline"] >= 0) & (lumen < UNITS // 2)).sum()),
        "centreline_voxels_without_lumen": int(((truth["centreline"] >= 0) & (lumen == 0)).sum()),
        "voxels_two_kinds": int((np.bitwise_count(truth["kinds"]) > 1).sum()),
        "voxels_artery_and_vein": int(((truth["kinds"] & 3) == 3).sum()),
        "first_and_last_plane_with_lumen": [int(planes[0]), int(planes[-1])],
        "lumen_units_in_vessel": int(drawn["units"][vessel].sum()),
        "share_of_the_lumen_in_vessel": float(drawn["units"][vessel].sum() / total),
        "volume_of_the_vessel_voxels_over_the_lumen": float(vessel.sum() * UNITS / total),
        "voxels_truth_only": int(((lumen > 0) & (on_a_scans == 0)).sum()),
        "voxels_cells_only": int(((lumen == 0) & (on_a_scans > 0)).sum()),
        "voxels_with_cover": int((on_a_scans > 0).sum()),
        "a_scans_with_cover_and_no_lumen": int(((on_a_scans > 0).any(axis=0) & ~(lumen > 0).any(axis=0)).sum()),
        "fine_pixels_with_cover_outside_the_file": lost,
    }
    del on_a_scans
    if not check:
        found["peak_mb_of_the_process"] = peak_mb()
        return found

    # the cover against the slabs and against the 2D lumen label of a still scan
    from vivarium_eye_vessels.octa import acquire, labels, randomise

    start = time.time()
    shot = acquire.acquire(made, 1, randomise.Acquisition(motion=0.0))
    two_d = labels.labels(made, shot, policies=False)
    seconds["a_still_scan_and_its_labels"] = round(time.time() - start, 2)
    depth = np.arange(CELLS)[:, None, None]
    slabs: dict[str, Any] = {}
    for name, slab in made.slabs.items():
        first, end = cells[f"slab_first_{name}"], cells[f"slab_end_{name}"]
        inside = (depth >= first) & (depth < end)
        fine = np.where(np.repeat(np.repeat(inside, 4, axis=1), 4, axis=2), cover, 0).max(axis=0)
        label = (fine.astype(np.float32) / np.float32(255)).reshape(a, 4, a, 4).mean(axis=(1, 3))
        theirs = two_d[f"lumen_{name}"]
        entry: dict[str, Any] = {
            "largest_cover_is_the_slab_s_lumen_byte_for_byte": bool(np.array_equal(fine, slab.lumen)),
            "label_by_the_readme_line_equals_lumen_label": bool(np.array_equal(label, theirs)),
            "largest_difference": float(np.abs(label.astype(np.float64) - theirs.astype(np.float64)).max()),
            "types": [str(label.dtype), str(theirs.dtype)],
            "label_mean": float(theirs.mean()),
            "a_scans_whose_slab_ends_below_the_file": int((np.asarray(slab.end) - FIRST_CELL > CELLS).sum()),
        }
        means_first = cover.reshape(CELLS, a, 4, a, 4).mean(axis=(2, 4)) / 255.0
        short = theirs.astype(np.float64) - np.where(inside, means_first, 0.0).max(axis=0)
        entry["a_scan_means_first"] = {
            "never_above_the_label": bool((short > -1e-6).all()),
            "mean_shortfall": float(short.mean()),
            "largest_shortfall": float(short.max()),
            "pixels_short_by_more_than_0p05": int((short > 0.05).sum()),
        }
        slabs[name] = entry
    found["slabs"] = slabs
    del cover, cells, packed_cells, packed

    # the banded arrays against the scratch form all at once
    start = time.time()
    store = tb.draw(tubes, plane)
    on = tb._on_grid(store, made, 5.0 * FIRST_CELL, 5.0, CELLS, None)
    seconds["scratch_form_all_at_once"] = round(time.time() - start, 2)
    scratch_units = np.rint(on["lumen"].astype(np.float64) * UNITS).astype(np.int64)
    found["bands_against_all_at_once"] = {
        "lumen": bool(np.array_equal(scratch_units, drawn["units"])),
        "piece": bool(np.array_equal(on["piece"], truth["piece"])),
        "centreline": bool(np.array_equal(on["line"], truth["centreline"])),
        "classes": bool(np.array_equal(on["classes"], drawn["classes"])),
        "layer": bool(np.array_equal(on["layer"], truth["layer"])),
        "kind": bool(np.array_equal(on["kind"], truth["kind"])),
        "bed": bool(np.array_equal(on["bed"], truth["bed"])),
    }
    del store, on, scratch_units

    # every kind and every bed drawn by itself: the columns of a row that need it
    alone: dict[str, Any] = {}
    start_all = time.time()
    groups = {f"kind{k}": tubes.kind == k for k in (1, 2, 3)}
    groups.update({f"bed{b}": tubes.bed == b for b in range(5)})
    groups["arteries_and_veins"] = tubes.kind < 3
    layer = truth["layer"]
    for name, chosen in groups.items():
        start = time.time()
        got = in_bands(tubes, plane, FIRST_CELL, CELLS, chosen=chosen, labels=False)
        alone[name] = {
            "pieces": int(chosen.sum()),
            "units": int(got["units"].sum()),
            "seconds": round(time.time() - start, 2),
        }
        if name.startswith("bed"):
            by_layer = np.bincount(layer.reshape(-1), weights=got["units"].reshape(-1), minlength=12)
            alone[name]["units_by_layer"] = [int(v) for v in by_layer]
            labelled = int(drawn["units"][truth["bed"] == int(name[3:])].sum())
            alone[name]["units_summed_over_the_voxels_labelled_with_it"] = labelled
            alone[name]["labelled_over_alone"] = labelled / max(int(got["units"].sum()), 1)
    seconds["nine_draws_by_kind_and_bed"] = round(time.time() - start_all, 2)
    both = alone["kind1"]["units"] + alone["kind2"]["units"] - alone["arteries_and_veins"]["units"]
    alone["units_that_arteries_and_veins_both_hold"] = int(both)
    alone["of_the_lumen_of_arteries_and_veins"] = both / alone["arteries_and_veins"]["units"]
    found["drawn_alone"] = alone
    found["peak_mb_of_the_process"] = peak_mb()
    return found


def lattice_union(tubes: Any, chosen: np.ndarray, plane: Any, mark: np.ndarray, top_um: float, step: float) -> int:
    """Lattice points ``step`` apart over the field (centres of cubes that tile it) that lie
    within the radius of the axis of a chosen piece, each counted once."""
    mark[:] = False
    nz, ny, nx = mark.shape
    low = plane.margin * plane.fine_um
    origin = np.array([low, low, top_um])
    use = np.flatnonzero(chosen & (tubes.radius_um > 0))
    a, b, r = tubes.a_um[use], tubes.b_um[use], tubes.radius_um[use].astype(np.float64)
    least = np.minimum(a, b) - r[:, None]
    most = np.maximum(a, b) + r[:, None]
    limit = np.array([nx - 1, ny - 1, nz - 1])
    i0 = np.maximum(np.ceil((least - origin) / step - 0.5), 0).astype(np.int64)
    i1 = np.minimum(np.floor((most - origin) / step - 0.5), limit).astype(np.int64)
    n3 = np.maximum(i1 - i0 + 1, 0)
    boxes = n3.prod(axis=1)
    some = np.flatnonzero(boxes > 0)
    ends = np.cumsum(boxes[some])
    begin = 0
    while begin < len(some):
        done = int(ends[begin - 1]) if begin else 0
        stop = max(begin + 1, int(np.searchsorted(ends, done + 3_000_000, side="right")))
        p = some[begin:stop]
        count = boxes[p]
        of = p[np.repeat(np.arange(len(p)), count)]
        local = np.arange(int(count.sum())) - np.repeat(np.cumsum(count) - count, count)
        ix = i0[of, 0] + local % n3[of, 0]
        iy = i0[of, 1] + (local // n3[of, 0]) % n3[of, 1]
        iz = i0[of, 2] + local // (n3[of, 0] * n3[of, 1])
        wx = origin[0] + (ix + 0.5) * step - a[of, 0]
        wy = origin[1] + (iy + 0.5) * step - a[of, 1]
        wz = origin[2] + (iz + 0.5) * step - a[of, 2]
        along = (b - a)[of]
        squared = along[:, 0] * along[:, 0] + along[:, 1] * along[:, 1] + along[:, 2] * along[:, 2]
        with np.errstate(all="ignore"):
            t = (wx * along[:, 0] + wy * along[:, 1] + wz * along[:, 2]) / np.where(squared > 0, squared, 1.0)
        t = np.clip(t, 0.0, 1.0)
        dx, dy, dz = wx - t * along[:, 0], wy - t * along[:, 1], wz - t * along[:, 2]
        inside = dx * dx + dy * dy + dz * dz <= r[of] * r[of]
        mark[iz[inside], iy[inside], ix[inside]] = True
        begin = stop
    return int(mark.sum())


def union(eye: str, preset: str) -> dict[str, Any]:
    made, _ = read_scene(eye, preset)
    tubes, plane = tb.of_scene(made, 4)
    del made
    pr.ROUND["on"] = True
    step, top = 1.5, 5.0 * FIRST_CELL
    side = plane.a_scans * plane.pitch_um
    across = int(round(side / step))
    deep = int(np.ceil(230.0 / step))
    found: dict[str, Any] = {
        "network": f"{eye}_3mm_fovea",
        "preset": preset,
        "lattice_step_um": step,
        "lattice": [deep, across, across],
        "lattice_tiles_the_field": bool(abs(across * step - side) < 1e-9),
        "depths_um": [top, top + deep * step],
        "groups": {},
    }
    mark = np.zeros((deep, across, across), bool)
    groups: dict[str, np.ndarray] = {"all": np.ones(len(tubes.radius_um), bool)}
    groups.update({f"kind{k}": tubes.kind == k for k in (1, 2, 3)})
    groups.update({f"bed{b}": tubes.bed == b for b in range(5)})
    voxel_um3 = plane.pitch_um * plane.pitch_um * 5.0
    low = plane.margin * plane.fine_um
    for name, chosen in groups.items():
        start = time.time()
        got = in_bands(tubes, plane, FIRST_CELL, CELLS, chosen=chosen, labels=False)
        units = int(got["units"].sum())
        seconds_units = round(time.time() - start, 1)
        start = time.time()
        points = lattice_union(tubes, chosen, plane, mark, top, step)
        length = tb.length_in_field_um(tubes, plane)[chosen]
        cylinders = float((np.pi * tubes.radius_um[chosen] ** 2 * length).sum())
        found["groups"][name] = {
            "pieces": int(chosen.sum()),
            "length_over_the_field_mm": float(length.sum()) / 1000.0,
            "units": units,
            "units_outside_the_axis": int(got["units_outside_the_axis"]),
            "voxels_um3": units * voxel_um3 / UNITS,
            "union_by_lattice_points_um3": points * step**3,
            "voxels_over_union": units * voxel_um3 / UNITS / max(points * step**3, 1e-9),
            "voxels_over_pi_r2_length": units * voxel_um3 / UNITS / max(cylinders, 1e-9),
            "lattice_points": points,
            "seconds_units": seconds_units,
            "seconds_lattice": round(time.time() - start, 1),
        }
        print(name, json.dumps(found["groups"][name]), flush=True)
    del low
    found["peak_mb_of_the_process"] = peak_mb()
    return found


def big(tubes_npz: str, scans: int, pitch: float) -> dict[str, Any]:
    held = np.load(tubes_npz)
    side_um = float(held["side_um"])
    fine = 4 if pitch <= 10.0 else 8
    plane = tb.Plane(scans, pitch, tb.A_SCANS_BEYOND, fine)
    low = plane.margin * plane.fine_um
    copies = int(round(scans * pitch / side_um))
    moves = [np.array([low + i * side_um, low + j * side_um, 0.0]) for i in range(copies) for j in range(copies)]
    tubes = tb.Tubes(
        np.concatenate([held["a_um"] + move for move in moves]),
        np.concatenate([held["b_um"] + move for move in moves]),
        np.concatenate([held["radius_um"]] * len(moves)),
        np.concatenate([held["kind"]] * len(moves)),
        np.concatenate([held["bed"]] * len(moves)),
        np.arange(len(held["radius_um"]) * len(moves)),
    )
    pr.UNIT = 256.0 * 16 / (fine * fine)
    pr.ROUND["on"] = True
    found: dict[str, Any] = {
        "tubes": tubes_npz.rsplit("/", 1)[-1],
        "copies": len(moves),
        "pieces": int(len(tubes.radius_um)),
        "a_scans": scans,
        "pitch_um": pitch,
        "lines_to_an_a_scan_side": fine,
        "step_um": 1.0 / pr.UNIT,
        "band_a_scan_rows": BAND,
        "peak_mb_before": peak_mb(),
    }
    start = time.time()
    drawn = in_bands(tubes, plane, FIRST_CELL, CELLS)
    found["seconds_truth_in_bands"] = round(time.time() - start, 1)
    found["peak_mb_after_truth_in_bands"] = peak_mb()
    lumen = drawn["units"].astype(np.uint16)
    piece, centreline = drawn["piece"], drawn["centreline"]
    kinds = np.zeros(lumen.shape, np.uint8)
    beds = np.zeros(lumen.shape, np.uint8)
    for k in range(3):
        for b in range(5):
            has = ((drawn["classes"] >> (k * 5 + b)) & 1).astype(np.uint8)
            kinds |= has << k
            beds |= has << b
    truth = {
        "lumen": lumen,
        "vessel": ((lumen >= UNITS // 2) | (centreline >= 0)).astype(np.uint8),
        "piece": piece,
        "kind": drawn["kind"],
        "bed": drawn["bed"],
        "calibre_um": (2.0 * drawn["radius_um"]).astype(np.float32),
        "centreline": centreline,
        "kinds": kinds,
        "beds": beds,
        "layer": np.zeros(lumen.shape, np.uint8),
    }
    found["conserved"] = {
        "units_in_the_voxels": int(drawn["units"].sum()),
        "units_on_the_lines_over_the_field": int(drawn["units_on_the_lines_over_the_field"]),
        "units_outside_the_axis": int(drawn["units_outside_the_axis"]),
        "largest_units_in_a_voxel": int(drawn["units"].max()),
        "most_fine_voxels_in_a_band": int(drawn["most_fine_voxels_in_a_band"]),
        "chords": int(drawn["chords"]),
    }
    found["voxels"] = int(lumen.size)
    found["voxels_lumen"] = int((lumen > 0).sum())
    found["voxels_centreline"] = int((centreline >= 0).sum())
    found["centreline_voxels_without_lumen"] = int(((centreline >= 0) & (lumen == 0)).sum())
    found["truth_in_memory_bytes"] = int(sum(a.nbytes for a in truth.values()))
    start = time.time()
    packed = npz(truth)
    found["seconds_pack"] = round(time.time() - start, 1)
    found["truth_file_bytes_layer_all_0"] = len(packed)
    found["packed_bytes_by_array"] = {name: len(npz({name: array})) for name, array in truth.items()}
    found["peak_mb_of_the_process"] = peak_mb()
    return found


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode in ("cost", "check"):
        result = one_scene(sys.argv[2], sys.argv[3], sys.argv[5] if len(sys.argv) > 5 else None, mode == "check")
        out = sys.argv[4]
    elif mode == "union":
        result, out = union(sys.argv[2], sys.argv[3]), sys.argv[4]
    else:
        result, out = big(sys.argv[2], int(sys.argv[3]), float(sys.argv[4])), sys.argv[5]
    result["script"] = f"attack_numbers/probe_numbers.py {mode}"
    result["made_utc"] = time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())
    Path(out).write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))
