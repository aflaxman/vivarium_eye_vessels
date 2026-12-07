"""Probes for the proposal on the rule of the truth volume. Simulated things only.

Usage: probe_rule.py planted OUT_JSON
       probe_rule.py eye PREFIX PRESET FINE OUT_JSON [TUBES_NPZ]
       probe_rule.py big TUBES_NPZ A_SCANS PITCH_UM FINE OUT_JSON

planted  single tubes at random places: the volume with 4, 8 and 16 columns to an A-scan
         against the volume of the body, the share of every voxel against 16 columns; and
         the rule of sample points (4 x 4 x 4 a voxel) against the same reference
eye      one prototype network on one preset: seconds, peak memory, exact sums with the
         chord ends rounded to 1/256 um, packed sizes; with TUBES_NPZ the tubes over the
         field are written for ``big``
big      four copies of such tubes side by side on a larger plane: seconds, peak memory
"""

from __future__ import annotations

import json
import resource
import sys
import time
import zlib
from typing import Any

import numpy as np

TRUTH = (
    "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b"
    "/scratchpad/three_d/exp1/truth"
)
sys.path.insert(0, TRUTH)
import tubes as tb  # noqa: E402

UNIT = 256.0
CELL_UNITS = 16 * 5 * 256
_plain_chords = tb.chords
ROUND = {"on": False}


def _chords(
    tubes: tb.Tubes, use: np.ndarray, plane: tb.Plane, rows: tuple[int, int] | None = None
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    piece, pixel, lo, hi = _plain_chords(tubes, use, plane, rows)
    if not ROUND["on"]:
        return piece, pixel, lo, hi
    lo, hi = np.floor(lo * UNIT + 0.5) / UNIT, np.floor(hi * UNIT + 0.5) / UNIT
    keep = hi > lo
    return piece[keep], pixel[keep], lo[keep], hi[keep]


tb.chords = _chords


def peak_mb() -> float:
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1)


def packed(array: np.ndarray) -> int:
    return len(zlib.compress(np.ascontiguousarray(array).tobytes(), 6))


def one_tube(a: np.ndarray, b: np.ndarray, radius: float) -> tb.Tubes:
    return tb.Tubes(
        a[None].astype(np.float64),
        b[None].astype(np.float64),
        np.array([radius]),
        np.array([3], dtype=np.int8),
        np.array([1], dtype=np.int8),
        np.array([0]),
    )


def by_points(
    a: np.ndarray, b: np.ndarray, radius: float, scans: int, pitch: float, beyond: int,
    count: int, deep: int,
) -> np.ndarray:
    """Share of every voxel by sample points: 4 x 4 column centres x ``deep`` depths."""
    fine = pitch / 4
    low = beyond * pitch
    centre = low + (np.arange(4 * scans) + 0.5) * fine
    z = (np.arange(deep * count) + 0.5) * (5.0 / deep)
    along = b - a
    squared = float((along * along).sum())
    share = np.zeros((count, scans, scans))
    for n, depth in enumerate(z):
        wx, wy, wz = centre[None, :] - a[0], centre[:, None] - a[1], depth - a[2]
        t = np.clip((wx * along[0] + wy * along[1] + wz * along[2]) / squared, 0.0, 1.0)
        dx, dy, dz = wx - t * along[0], wy - t * along[1], wz - t * along[2]
        inside = (dx * dx + dy * dy + dz * dz) <= radius * radius
        share[n // deep] += inside.reshape(scans, 4, scans, 4).sum(axis=(1, 3))
    return share / (16 * deep)


def planted() -> dict[str, Any]:
    rng = np.random.default_rng(20261205)
    scans, beyond, count = 24, 2, 44
    directions = {
        "level, along the rows": np.array([1.0, 0.0, 0.0]),
        "level, 30 degrees in the plane": np.array([0.8660254037844386, 0.5, 0.0]),
        "45 degrees down": np.array([0.7071067811865476, 0.0, 0.7071067811865476]),
        "along the beam": np.array([0.0, 0.0, 1.0]),
    }
    found: dict[str, Any] = {"seed": 20261205, "cell_um": 5.0, "rows": []}
    for pitch in (10.0, 18.75):
        for diameter in (4.0, 6.0, 8.0, 12.0, 20.0, 40.0, 100.0):
            if pitch > 10.0 and diameter > 8.0:
                continue
            radius = diameter / 2
            places = 24 if diameter <= 20 else 4
            long = 60.0 if diameter <= 40 else 40.0
            for name, unit in directions.items():
                exact = np.pi * radius**2 * long + 4.0 / 3.0 * np.pi * radius**3
                ratio: dict[int, list[float]] = {4: [], 8: [], 16: []}
                rms: dict[int, list[float]] = {4: [], 8: [], 16: []}
                worst: dict[int, float] = {4: 0.0, 8: 0.0, 16: 0.0}
                half: dict[int, list[int]] = {4: [0, 0], 8: [0, 0], 16: [0, 0]}
                p_rms: list[float] = []
                p_worst, p_ratio = 0.0, []
                for place in range(places):
                    centre = np.array(
                        [
                            (beyond + scans / 2) * pitch + rng.uniform(0, pitch),
                            (beyond + scans / 2) * pitch + rng.uniform(0, pitch),
                            110.0 + rng.uniform(0, 5.0),
                        ]
                    )
                    a, b = centre - 0.5 * long * unit, centre + 0.5 * long * unit
                    tubes = one_tube(a, b, radius)
                    shares = {}
                    for fine in (4, 8, 16):
                        plane = tb.Plane(scans, pitch, beyond, fine)
                        truth = tb.draw(tubes, plane, lines=False)
                        made = tb.voxels(truth, 0.0, 5.0, count)
                        assert float(made["outside_um3"]) == 0.0
                        shares[fine] = made["lumen"].astype(np.float64)
                    reference = shares[16]
                    cell = pitch * pitch * 5.0
                    for fine in (4, 8, 16):
                        ratio[fine].append(float(shares[fine].sum() * cell / exact))
                        some = (reference > 0) | (shares[fine] > 0)
                        gap = (shares[fine] - reference)[some]
                        rms[fine].append(float(np.sqrt((gap * gap).mean())))
                        worst[fine] = max(worst[fine], float(np.abs(gap).max()))
                        one, other = shares[fine] >= 0.5, reference >= 0.5
                        half[fine][0] += int((one != other).sum())
                        half[fine][1] += int((one | other).sum())
                    if place < 12 and diameter <= 20:
                        points = by_points(a, b, radius, scans, pitch, beyond, count, 4)
                        some = (reference > 0) | (points > 0)
                        gap = (points - reference)[some]
                        p_rms.append(float(np.sqrt((gap * gap).mean())))
                        p_worst = max(p_worst, float(np.abs(gap).max()))
                        p_ratio.append(float(points.sum() * cell / exact))
                row: dict[str, Any] = {
                    "pitch_um": pitch,
                    "diameter_um": diameter,
                    "direction": name,
                    "places": places,
                    "reference": "16 columns to an A-scan",
                }
                for fine in (4, 8, 16):
                    r = np.array(ratio[fine])
                    row[f"columns_{fine}"] = {
                        "volume_over_exact": [
                            round(float(r.min()), 4),
                            round(float(r.mean()), 4),
                            round(float(r.max()), 4),
                        ],
                        "share_rms": round(float(np.mean(rms[fine])), 4),
                        "share_worst": round(worst[fine], 4),
                        "half_lumen_voxels_that_differ": half[fine],
                    }
                if p_rms:
                    r = np.array(p_ratio)
                    row["points_4x4x4"] = {
                        "volume_over_exact": [
                            round(float(r.min()), 4),
                            round(float(r.mean()), 4),
                            round(float(r.max()), 4),
                        ],
                        "share_rms": round(float(np.mean(p_rms)), 4),
                        "share_worst": round(p_worst, 4),
                        "places": len(p_rms),
                    }
                found["rows"].append(row)
    return found


def read_scene(prefix: str, preset: str) -> Any:
    import pandas as pd

    from vivarium_eye_vessels.octa import presets, scene

    nodes = pd.read_parquet(prefix + "_nodes.parquet")
    segments = pd.read_parquet(prefix + "_segments.parquet")
    meta = json.load(open(prefix + ".json"))
    layer_grid = dict(np.load(prefix + "_layers.npz"))
    nodes, segments, meta, surfaces = scene.legacy_network(
        nodes, segments, meta, layer_grid=layer_grid
    )
    return scene.build_scene(nodes, segments, meta, surfaces, presets.PRESETS[preset])


def eye(prefix: str, preset: str, fine: int, tubes_npz: str | None) -> dict[str, Any]:
    start = time.time()
    made = read_scene(prefix, preset)
    grid = made.grid
    found: dict[str, Any] = {
        "network": prefix.rsplit("/", 1)[-1],
        "preset": preset,
        "fine_columns_to_an_a_scan": fine,
        "scene_seconds": round(time.time() - start, 1),
        "peak_mb_after_scene": peak_mb(),
        "a_scans": int(grid.a_scans),
        "pitch_um": float(grid.pitch_um),
        "k_top": int(grid.k_top),
        "cells": int(grid.cells),
        "pieces": int(len(made.pieces)),
    }
    tubes, plane = tb.of_scene(made, fine)
    ROUND["on"] = False
    start = time.time()
    plain = tb.draw(tubes, plane)
    found["draw_seconds_plain"] = round(time.time() - start, 1)
    start = time.time()
    plain_grid = tb.model_grid(plain, made)
    found["grid_seconds_plain"] = round(time.time() - start, 1)
    found["peak_mb_after_plain"] = peak_mb()
    plain_lumen = plain_grid["lumen"].astype(np.float64)
    plain_piece = plain_grid["piece"]
    del plain, plain_grid
    ROUND["on"] = True
    start = time.time()
    truth = tb.draw(tubes, plane)
    found["draw_seconds_rounded"] = round(time.time() - start, 1)
    start = time.time()
    on_grid = tb.model_grid(truth, made)
    found["grid_seconds_rounded"] = round(time.time() - start, 1)
    found["peak_mb_of_the_process"] = peak_mb()
    found["store_mb"] = round(truth.nbytes / 1e6, 1)
    found["counts"] = truth.counts
    scale = (fine // 4) ** 2
    units = np.rint(on_grid["lumen"].astype(np.float64) * CELL_UNITS * scale).astype(np.int64)
    back = (units / (CELL_UNITS * scale)).astype(np.float32)
    in_field = tb.in_field(truth)
    store_units = np.rint(truth.height_um[in_field] * UNIT).astype(np.int64)
    exact_heights = bool(np.array_equal(store_units / UNIT, truth.height_um[in_field]))
    outside_units = float(on_grid["outside_um3"]) / plane.fine_um**2 * UNIT
    found["rounded"] = {
        "every_height_is_a_whole_number_of_units": exact_heights,
        "units_in_the_voxels": int(units.sum()),
        "units_in_the_store_over_the_field": int(store_units.sum()),
        "units_outside_the_grid": outside_units,
        "float32_share_is_the_units_exactly": bool(np.array_equal(back, on_grid["lumen"])),
        "largest_units_in_a_voxel": int(units.max()),
        "voxels_with_lumen": int((units > 0).sum()),
        "voxels_with_a_piece": int((on_grid["piece"] >= 0).sum()),
        "voxels_with_lumen_and_no_piece": int(((units > 0) & (on_grid["piece"] < 0)).sum()),
        "voxels_with_a_piece_and_no_lumen": int(((units == 0) & (on_grid["piece"] >= 0)).sum()),
        "share_changed_by_rounding_worst": float(
            np.abs(on_grid["lumen"].astype(np.float64) - plain_lumen).max()
        ),
        "volume_rounded_over_plain": float(on_grid["lumen"].astype(np.float64).sum() / plain_lumen.sum()),
        "voxels_whose_piece_changed": int((on_grid["piece"] != plain_piece).sum()),
    }
    if fine == 4:
        second = tb.draw(tubes, plane, band_rows=96)
        same = all(
            np.array_equal(getattr(truth, name), getattr(second, name))
            for name in ("pixel", "height_um", "rank", "classes", "several", "offsets")
        )
        found["rounded"]["the_same_store_with_other_bands"] = bool(same)
        del second
    lumen = on_grid["lumen"]
    as_byte = np.where(units > 0, np.maximum(np.rint(lumen * 255.0), 1), 0).astype(np.uint8)
    calibre = np.rint(on_grid["calibre_um"].astype(np.float64) * 10).astype(np.uint16)
    sizes = {
        "lumen_uint16_units": packed(units.astype(np.uint16)),
        "lumen_uint8": packed(as_byte),
        "lumen_float16": packed(lumen.astype(np.float16)),
        "kind_uint8": packed(on_grid["kind"]),
        "bed_int8": packed(on_grid["bed"]),
        "calibre_uint16_tenths": packed(calibre),
        "piece_int32": packed(on_grid["piece"]),
        "line_int32": packed(on_grid["line"]),
        "classes_uint16": packed(on_grid["classes"]),
        "layer_uint8": packed(on_grid["layer"]),
    }
    if fine == 4:
        cover = tb.en_face(made)
        low, wide = int(grid.margin_px), 4 * int(grid.a_scans)
        of_field = cover[:, low : low + wide, low : low + wide]
        sizes["cover_fine_field_uint8"] = packed(of_field)
        found["cover_fine_field_raw_bytes"] = int(of_field.nbytes)
        sums = of_field.reshape(len(cover), grid.a_scans, 4, grid.a_scans, 4).sum(
            axis=(2, 4), dtype=np.uint16
        )
        sizes["cover_a_scan_sum_uint16"] = packed(sums)
        has_cover = sums > 0
        has_truth = units > 0
        found["truth_against_cells"] = {
            "voxels_with_lumen_by_true_tubes": int(has_truth.sum()),
            "voxels_with_cover_in_the_cells": int(has_cover.sum()),
            "true_tubes_only": int((has_truth & ~has_cover).sum()),
            "cells_only": int((has_cover & ~has_truth).sum()),
        }
        del cover
    found["packed_bytes"] = sizes
    found["voxels"] = int(units.size)
    kinds = on_grid["kind"]
    found["lumen_cells_first_last"] = [
        int(np.flatnonzero((units > 0).any(axis=(1, 2)))[0]) + int(grid.k_top),
        int(np.flatnonzero((units > 0).any(axis=(1, 2)))[-1]) + int(grid.k_top),
    ]
    found["voxels_by_kind"] = {str(k): int((kinds == k).sum()) for k in (1, 2, 3)}
    found["peak_mb_at_the_end"] = peak_mb()
    if tubes_npz:
        low = plane.margin * plane.fine_um
        high = low + plane.a_scans * plane.pitch_um
        both = np.concatenate([tubes.a_um[:, :2], tubes.b_um[:, :2]], axis=1)
        inside = ((both >= low) & (both < high)).all(axis=1)
        np.savez_compressed(
            tubes_npz,
            a_um=(tubes.a_um[inside] - [low, low, 0.0]).astype(np.float64),
            b_um=(tubes.b_um[inside] - [low, low, 0.0]).astype(np.float64),
            radius_um=tubes.radius_um[inside],
            kind=tubes.kind[inside],
            bed=tubes.bed[inside],
            side_um=np.float64(high - low),
        )
        found["tubes_over_the_field"] = int(inside.sum())
    return found


def big(tubes_npz: str, scans: int, pitch: float, fine: int) -> dict[str, Any]:
    held = np.load(tubes_npz)
    side = float(held["side_um"])
    plane = tb.Plane(scans, pitch, tb.A_SCANS_BEYOND, fine)
    low = plane.margin * plane.fine_um
    copies = int(round(scans * pitch / side))
    a, b, radius, kind, bed = [], [], [], [], []
    for i in range(copies):
        for j in range(copies):
            move = np.array([low + i * side, low + j * side, 0.0])
            a.append(held["a_um"] + move)
            b.append(held["b_um"] + move)
            radius.append(held["radius_um"])
            kind.append(held["kind"])
            bed.append(held["bed"])
    tubes = tb.Tubes(
        np.concatenate(a),
        np.concatenate(b),
        np.concatenate(radius),
        np.concatenate(kind),
        np.concatenate(bed),
        np.arange(sum(len(r) for r in radius)),
    )
    found: dict[str, Any] = {
        "tubes": tubes_npz.rsplit("/", 1)[-1],
        "copies": copies * copies,
        "pieces": int(len(tubes.radius_um)),
        "a_scans": scans,
        "pitch_um": pitch,
        "fine_columns_to_an_a_scan": fine,
        "fine_columns_a_side": plane.side,
        "peak_mb_before_drawing": peak_mb(),
    }
    ROUND["on"] = True
    start = time.time()
    truth = tb.draw(tubes, plane)
    found["draw_seconds"] = round(time.time() - start, 1)
    found["peak_mb_after_draw"] = peak_mb()
    found["store_mb"] = round(truth.nbytes / 1e6, 1)
    found["counts"] = truth.counts
    first = 5.0 * np.floor(truth.first_layer * 2.5 / 5.0) - 10.0
    count = int(np.ceil(((truth.first_layer + truth.layers) * 2.5 - first) / 5.0)) + 4
    start = time.time()
    made = tb.voxels(truth, float(first), 5.0, count)
    found["grid_seconds"] = round(time.time() - start, 1)
    found["cells"] = count
    found["voxels"] = int(made["lumen"].size)
    found["voxels_with_lumen"] = int((made["lumen"] > 0).sum())
    found["outside_um3"] = float(made["outside_um3"])
    found["grid_arrays_mb"] = round(
        sum(v.nbytes for v in made.values() if isinstance(v, np.ndarray)) / 1e6, 1
    )
    found["peak_mb_of_the_process"] = peak_mb()
    return found


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "planted":
        result, out = planted(), sys.argv[2]
    elif mode == "eye":
        result = eye(sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[6] if len(sys.argv) > 6 else None)
        out = sys.argv[5]
    else:
        result = big(sys.argv[2], int(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]))
        out = sys.argv[6]
    result["script"] = "design_rule/probe_rule.py " + mode
    result["made_utc"] = time.strftime("%Y-%m-%d %H:%M", time.gmtime())
    json.dump(result, open(out, "w"), indent=1)
    print(json.dumps(result, indent=1)[:6000])
