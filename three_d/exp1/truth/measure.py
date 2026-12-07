"""Measurements of the voxel truth on simulated eyes (prototype networks, read through
scene.legacy_network; their flow is not solved). Nothing real is read.

Usage: measure.py MODE PREFIX PRESET OUT_JSON
  volume   per bed: the voxels' lumen volume against pi r^2 length and against random points
  ends     per bed: pi r^2 length with half a ball at every free end of the group
  label    the largest en face share over each slab against the 2D lumen label, for a
           still and a moving scan
  cost     time and peak memory of drawing the truth and laying it on the model's grid
  digest   SHA-256 of every array of both grids (run twice, compare)
  finer    shares with 4 fine columns to an A-scan against 8
"""

from __future__ import annotations

import hashlib
import json
import resource
import sys
import time
import tracemalloc
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from vivarium_eye_vessels.octa import acquire, labels, presets, randomise, scene  # noqa: E402

import tubes as tb  # noqa: E402


def read_scene(prefix: str, preset: str) -> Any:
    nodes = pd.read_parquet(prefix + "_nodes.parquet")
    segments = pd.read_parquet(prefix + "_segments.parquet")
    meta = json.load(open(prefix + ".json"))
    layer_grid = dict(np.load(prefix + "_layers.npz"))
    nodes, segments, meta, surfaces = scene.legacy_network(
        nodes, segments, meta, layer_grid=layer_grid
    )
    return scene.build_scene(nodes, segments, meta, surfaces, presets.PRESETS[preset])


def peak_mb() -> float:
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1)


def to_segments(points: np.ndarray, a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Distance of points (n, 3) to pieces (n, k, 3): the plain rule, not the chords."""
    along = b - a
    squared = (along**2).sum(axis=-1)
    offset = points[:, None, :] - a
    with np.errstate(all="ignore"):
        t = np.where(squared > 0, (offset * along).sum(axis=-1) / squared, 0.0)
    t = np.clip(t, 0.0, 1.0)
    return np.sqrt(((offset - t[..., None] * along) ** 2).sum(axis=-1))


def pieces_holding(
    points: np.ndarray, t: tb.Tubes, use: np.ndarray
) -> tuple[np.ndarray, int]:
    """How many of the tubes ``use`` hold each point, and how many points had more
    candidates than were looked at."""
    from scipy.spatial import cKDTree

    a, b, r = t.a_um[use], t.b_um[use], t.radius_um[use]
    reach = 0.5 * np.sqrt(((b - a) ** 2).sum(axis=1)) + r
    count = np.zeros(len(points), dtype=np.int64)
    cut = 0
    for chosen, most in ((reach <= 16.0, 48), (reach > 16.0, 128)):
        some = np.flatnonzero(chosen)
        if not len(some):
            continue
        tree = cKDTree(0.5 * (a[some] + b[some]))
        k = min(most, len(some))
        for begin in range(0, len(points), 50000):
            part = points[begin : begin + 50000]
            far, found = tree.query(part, k=k, distance_upper_bound=float(reach[some].max()))
            far, found = far.reshape(len(part), k), found.reshape(len(part), k)
            there = np.isfinite(far)
            cut += int(there[:, -1].sum()) if k < len(some) else 0
            of = some[np.where(there, found, 0)]
            inside = there & (to_segments(part, a[of], b[of]) < r[of])
            count[begin : begin + 50000] += inside.sum(axis=1)
    return count, cut


def union_by_random_points(
    t: tb.Tubes, use: np.ndarray, plane: tb.Plane, per_piece: int = 6, seed: int = 1
) -> dict[str, float]:
    """The volume of the union of the tubes ``use`` over the field, um^3, from points
    drawn evenly in every tube: each counts 1 / (the number of tubes that hold it)."""
    rng = np.random.default_rng(seed)
    a, b, r = t.a_um[use], t.b_um[use], t.radius_um[use]
    along = b - a
    long = np.sqrt((along**2).sum(axis=1))
    with np.errstate(all="ignore"):
        u = np.where(long[:, None] > 0, along / long[:, None], np.array([0.0, 0.0, 1.0]))
    other = np.where(
        np.abs(u[:, :1]) < 0.9, np.array([1.0, 0.0, 0.0]), np.array([0.0, 1.0, 0.0])
    )
    e1 = np.cross(u, other)
    e1 /= np.linalg.norm(e1, axis=1)[:, None]
    e2 = np.cross(u, e1)
    cylinder, balls = np.pi * r**2 * long, 4.0 / 3.0 * np.pi * r**3
    whole = cylinder + balls
    n, k = len(use), per_piece
    in_cylinder = rng.random((n, k)) < (cylinder / whole)[:, None]
    place = rng.random((n, k))[..., None] * along[:, None, :]
    off = r[:, None] * np.sqrt(rng.random((n, k)))
    turn = 2.0 * np.pi * rng.random((n, k))
    disc = off[..., None] * (
        np.cos(turn)[..., None] * e1[:, None, :] + np.sin(turn)[..., None] * e2[:, None, :]
    )
    way = rng.normal(size=(n, k, 3))
    way /= np.linalg.norm(way, axis=2)[..., None]
    ball = way * (r[:, None] * rng.random((n, k)) ** (1.0 / 3.0))[..., None]
    at_b = (ball * u[:, None, :]).sum(axis=2) >= 0
    points = np.where(
        in_cylinder[..., None],
        a[:, None, :] + place + disc,
        np.where(at_b[..., None], b[:, None, :], a[:, None, :]) + ball,
    )
    held, cut = pieces_holding(points.reshape(-1, 3), t, use)
    assert held.min() >= 1, "a point of a tube lies in no tube"
    low = plane.margin * plane.fine_um
    high = low + plane.a_scans * plane.pitch_um
    inside = ((points[..., :2] >= low) & (points[..., :2] < high)).all(axis=2)
    worth = inside / held.reshape(n, k)
    volume = float((whole * worth.mean(axis=1)).sum())
    error = float(np.sqrt((whole**2 * worth.var(axis=1, ddof=1) / k).sum()))
    return {"um3": volume, "standard_error_um3": error, "points_cut_short": cut}


def volume(prefix: str, preset: str) -> dict[str, Any]:
    made = read_scene(prefix, preset)
    t, plane = tb.of_scene(made)
    found: dict[str, Any] = {
        "pieces": len(t.radius_um),
        "fine_um": plane.fine_um,
        "groups": {},
    }
    groups = [(f"bed_{bed}", t.bed == bed) for bed in range(5)]
    groups += [("capillaries", t.kind == 3), ("arteries_and_veins", t.kind != 3)]
    groups += [("all", np.ones(len(t.bed), dtype=bool))]
    cylinders = tb.tube_volume_um3(t, plane)
    whole = tb.tube_volume_um3(t)
    for name, chosen in groups:
        start = time.time()
        truth = tb.draw(t, plane, chosen, lines=False)
        voxels_um3 = tb.volume_um3(truth)
        tubes_um3 = float(cylinders[chosen].sum())
        points = union_by_random_points(t, np.flatnonzero(chosen), plane)
        found["groups"][name] = {
            "pieces": int(chosen.sum()),
            "length_in_field_mm": round(
                float(tb.length_in_field_um(t, plane)[chosen].sum()) / 1e3, 2
            ),
            "voxels_mm3": voxels_um3 * 1e-9,
            "tubes_pi_r2_length_mm3": tubes_um3 * 1e-9,
            "voxels_over_tubes": round(voxels_um3 / tubes_um3, 4),
            "union_by_random_points_mm3": points["um3"] * 1e-9,
            "random_points_standard_error": round(
                points["standard_error_um3"] / points["um3"], 4
            ),
            "voxels_over_random_points": round(voxels_um3 / points["um3"], 4),
            "random_points_over_tubes": round(points["um3"] / tubes_um3, 4),
            "points_cut_short": points["points_cut_short"],
            "tubes_whole_pieces_mm3": float(whole[chosen].sum()) * 1e-9,
            "seconds": round(time.time() - start, 1),
        }
        print(name, found["groups"][name], flush=True)
        if name == "all":
            grid = tb.model_grid(truth, made)
            cell = plane.pitch_um**2 * tb.CELL_UM
            on_grid = float(grid["lumen"].sum(dtype=np.float64)) * cell
            found["model_grid_sum_over_store"] = (
                on_grid + float(grid["outside_um3"])
            ) / voxels_um3
            found["lumen_outside_the_depth_axis_um3"] = float(grid["outside_um3"])
    return found


def free_ends(prefix: str, preset: str) -> dict[str, Any]:
    """For every group drawn by itself: pi r^2 length plus half a ball at every end of
    a piece that no other piece of the group shares (a free end, over the field)."""
    made = read_scene(prefix, preset)
    t, plane = tb.of_scene(made)
    cylinders = tb.tube_volume_um3(t, plane)
    low = plane.margin * plane.fine_um
    high = low + plane.a_scans * plane.pitch_um
    found: dict[str, Any] = {"groups": {}}
    groups = [(f"bed_{bed}", t.bed == bed) for bed in range(5)]
    groups += [("capillaries", t.kind == 3), ("arteries_and_veins", t.kind != 3)]
    groups += [("all", np.ones(len(t.bed), dtype=bool))]
    for name, chosen in groups:
        some = np.flatnonzero(chosen)
        ends = t.nodes[some].reshape(-1)
        place = np.stack([t.a_um[some], t.b_um[some]], axis=1).reshape(-1, 3)
        radius = np.repeat(t.radius_um[some], 2)
        shared = np.bincount(ends)[ends]
        inside = ((place[:, :2] >= low) & (place[:, :2] < high)).all(axis=1)
        free = (shared == 1) & inside
        balls = float((2.0 / 3.0 * np.pi * radius[free] ** 3).sum())
        nodes_in = np.unique(ends[inside])
        degree = np.bincount(ends)[nodes_in]
        found["groups"][name] = {
            "tubes_pi_r2_length_mm3": float(cylinders[some].sum()) * 1e-9,
            "free_ends_in_field": int(free.sum()),
            "half_balls_at_free_ends_mm3": balls * 1e-9,
            "tubes_and_free_ends_mm3": (float(cylinders[some].sum()) + balls) * 1e-9,
            "nodes_in_field": int(len(nodes_in)),
            "nodes_where_three_or_more_pieces_meet": int((degree >= 3).sum()),
        }
    return found


def label(prefix: str, preset: str) -> dict[str, Any]:
    made = read_scene(prefix, preset)
    cover = tb.en_face(made)
    grid = made.grid
    found: dict[str, Any] = {"en_face_shape": list(cover.shape), "slabs": {}}
    share = tb.a_scan_share(cover, made)
    shots = {"still": acquire.acquire(made, 1, randomise.Acquisition(motion=0.0))}
    for seed in range(2, 12):
        shot = acquire.acquire(made, seed, randomise.Acquisition(motion=3.0))
        moved = [
            int(np.any(v["shift_px"] != 0, axis=-1).sum()) for v in shot.record["volumes"]
        ]
        if all(moved):
            shots["moving"] = shot
            found["moving"] = {
                "seed": seed,
                "motion": 3.0,
                "a_scans_displaced_by_volume": moved,
            }
            break
    for name, shot in shots.items():
        truth_2d = labels.labels(made, shot, policies=False)
        shifts = [v["shift_px"] for v in shot.record["volumes"]]
        if not shifts:
            shifts = [None] * made.preset.volumes
        for slab in made.slabs:
            if name == "still":
                one = tb.slab_cover(cover, made, slab)
                of_volumes = [one] * len(shifts)
                same_as_scene = bool(np.array_equal(one, made.slabs[slab].lumen))
            else:
                of_volumes = [tb.slab_cover(cover, made, slab, shift) for shift in shifts]
                same_as_scene = None
            mine, theirs = tb.slab_label(of_volumes), truth_2d[f"lumen_{slab}"]
            entry = {
                "same_as_the_2d_label": bool(np.array_equal(mine, theirs)),
                "largest_difference": float(np.abs(mine.astype(np.float64) - theirs).max()),
                "dtype": [str(mine.dtype), str(theirs.dtype)],
                "pixels": int(theirs.size),
                "fine_cover_same_as_scene_slab_lumen": same_as_scene,
            }
            if name == "still":
                inside = np.stack(
                    [made.slabs[slab].holds(int(grid.k_top + n)) for n in range(grid.cells)]
                )
                coarse = np.where(inside, share, 0.0).max(axis=0)
                entry["a_scan_means_first"] = {
                    "largest_shortfall": float((theirs - coarse).max()),
                    "mean_shortfall": float((theirs - coarse).mean()),
                    "never_above_the_label": bool((coarse <= theirs + 1e-6).all()),
                    "mean_label": float(theirs.mean()),
                }
            found["slabs"][f"{name}:{slab}"] = entry
            print(name, slab, entry, flush=True)
    return found


def cost(prefix: str, preset: str) -> dict[str, Any]:
    start = time.time()
    made = read_scene(prefix, preset)
    found: dict[str, Any] = {
        "scene_seconds": round(time.time() - start, 1),
        "peak_mb_after_scene": peak_mb(),
        "grid": {
            "a_scans": made.grid.a_scans,
            "cells": made.grid.cells,
            "pieces": len(made.pieces),
        },
    }
    tracemalloc.start()
    start = time.time()
    t, plane = tb.of_scene(made)
    truth = tb.draw(t, plane)
    found["draw_seconds"] = round(time.time() - start, 1)
    start = time.time()
    grid = tb.model_grid(truth, made)
    found["model_grid_seconds"] = round(time.time() - start, 1)
    found["new_memory_peak_mb_draw_and_grid"] = round(
        tracemalloc.get_traced_memory()[1] / 2**20, 1
    )
    tracemalloc.stop()
    found["peak_mb_of_the_process"] = peak_mb()
    found["store_mb"] = round(truth.nbytes / 2**20, 1)
    found["grid_arrays_mb"] = round(sum(a.nbytes for a in grid.values()) / 2**20, 1)
    found["counts"] = truth.counts
    found["voxels"] = int(grid["lumen"].size)
    found["voxels_with_lumen"] = int((grid["lumen"] > 0).sum())
    start = time.time()
    cover = tb.en_face(made)
    found["en_face_seconds"] = round(time.time() - start, 1)
    found["en_face_mb"] = round(cover.nbytes / 2**20, 1)
    found["peak_mb_with_en_face"] = peak_mb()
    return found


def digest(prefix: str, preset: str) -> dict[str, Any]:
    made = read_scene(prefix, preset)
    t, plane = tb.of_scene(made)
    truth = tb.draw(t, plane)
    found: dict[str, Any] = {}
    grids = {"model": tb.model_grid(truth, made)}
    if made.grid.a_scans == tb.EXPERIMENT_A_SCANS:
        grids["experiment"] = tb.experiment_grid(truth, made)
    for name, grid in grids.items():
        for array, values in sorted(grid.items()):
            raw = np.ascontiguousarray(values)
            found[f"{name}:{array}"] = hashlib.sha256(raw.tobytes()).hexdigest()
    cover = tb.en_face(made)
    found["en_face"] = hashlib.sha256(cover.tobytes()).hexdigest()
    return found


def finer(prefix: str, preset: str) -> dict[str, Any]:
    made = read_scene(prefix, preset)
    found: dict[str, Any] = {}
    shares = {}
    for fine in (4, 8):
        start = time.time()
        t, plane = tb.of_scene(made, fine)
        truth = tb.draw(t, plane)
        shares[fine] = tb.model_grid(truth, made)
        found[f"seconds_at_{fine}"] = round(time.time() - start, 1)
        found[f"volume_mm3_at_{fine}"] = tb.volume_um3(truth) * 1e-9
    a, b = (shares[fine]["lumen"].astype(np.float64) for fine in (4, 8))
    some = (a > 0) | (b > 0)
    found["voxels_with_lumen_in_either"] = int(some.sum())
    found["mean_share_at_8"] = float(b[some].mean())
    found["difference_rms"] = float(np.sqrt(((a - b)[some] ** 2).mean()))
    found["difference_mean_absolute"] = float(np.abs(a - b)[some].mean())
    found["difference_largest"] = float(np.abs(a - b).max())
    for level in (0.1, 0.25, 0.5):
        one, other = a >= level, b >= level
        found[f"dice_of_share_at_least_{level}"] = float(
            2 * (one & other).sum() / (one.sum() + other.sum())
        )
    found["lumen_in_4_not_in_8"] = int(((a > 0) & (b == 0)).sum())
    found["lumen_in_8_not_in_4"] = int(((b > 0) & (a == 0)).sum())
    same_piece = shares[4]["piece"][some] == shares[8]["piece"][some]
    found["same_piece_share"] = float(same_piece.mean())
    line4, line8 = shares[4]["line"] >= 0, shares[8]["line"] >= 0
    found["centre_line_voxels"] = [int(line4.sum()), int(line8.sum())]
    found["centre_line_same"] = bool(np.array_equal(shares[4]["line"], shares[8]["line"]))
    return found


if __name__ == "__main__":
    mode, prefix, preset, out = sys.argv[1:5]
    result = {"mode": mode, "network": prefix.rsplit("/", 1)[-1], "preset": preset}
    result.update(
        {
            "volume": volume,
            "ends": free_ends,
            "label": label,
            "cost": cost,
            "digest": digest,
            "finer": finer,
        }[mode](prefix, preset)
    )
    json.dump(result, open(out, "w"), indent=1)
    print(json.dumps(result, indent=1))
