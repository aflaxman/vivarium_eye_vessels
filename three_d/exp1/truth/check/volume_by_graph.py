"""The lumen volume of every bed from the graph, by code that uses none of tubes.py, held
against what tubes.py draws; and the same volume on the two grids.

Usage: volume_by_graph.py OUT_JSON PRESET EYE [EYE ...]   (simulated prototype eyes at 3 mm)

Three numbers from the graph, per group of pieces, over the field:
  cylinders   the sum of pi r^2 length (length of the axis over the field);
  joints      at every node where exactly two pieces of the group meet, with the angle phi
              by which the vessel turns and the smaller radius r: the two cylinders overlap
              in (4/3) r^3 tan(phi/2) on the inside of the bend (counted twice by the sum)
              and leave a wedge of the same size open on the outside; a ball at the node
              fills (2/3) r^3 phi of it;
  union       the volume of all points within the radius of some piece of the group, on a
              lattice of points 1.5 um apart (each point counted once), which is what a
              label for every voxel has to hold.
"""

from __future__ import annotations

import json
import sys
import time
from typing import Any

import numpy as np

from common import prefix_of, read_scene

import tubes as tb  # noqa: E402

STEP_UM = 1.5


def ends_of(scene: Any) -> tuple[np.ndarray, np.ndarray]:
    """The two ends of every piece, um: x and y from the corner of the fine grid, depth."""
    pieces, fine = scene.pieces, float(scene.grid.fine_um)
    a = np.column_stack([pieces.start * fine, pieces.depth_um[:, 0]])
    b = np.column_stack([pieces.end * fine, pieces.depth_um[:, 1]])
    return a, b


def length_over_field(a: np.ndarray, b: np.ndarray, low: float, high: float) -> np.ndarray:
    """Length in space of the part of every axis that lies over the square field."""
    t0, t1 = np.zeros(len(a)), np.ones(len(a))
    for axis in (0, 1):
        d = b[:, axis] - a[:, axis]
        for edge, sign in ((low, 1.0), (high, -1.0)):
            # sign * (a + t d - edge) >= 0
            offset = sign * (a[:, axis] - edge)
            rate = sign * d
            with np.errstate(all="ignore"):
                cut = -offset / rate
            t0 = np.where(rate > 0, np.maximum(t0, cut), t0)
            t1 = np.where(rate < 0, np.minimum(t1, cut), t1)
            out = (rate == 0) & (offset < 0)
            t1 = np.where(out, -1.0, t1)
    return np.linalg.norm(b - a, axis=1) * np.clip(t1 - t0, 0.0, 1.0)


def lattice(
    a: np.ndarray,
    b: np.ndarray,
    r: np.ndarray,
    bit: np.ndarray,
    low: float,
    high: float,
    z_low: float,
    z_high: float,
    step: float = STEP_UM,
    offset: float = 0.5,
) -> np.ndarray:
    """A bit for every group at every lattice point over the field that lies within the
    radius of one of its pieces."""
    n = int(np.ceil((high - low) / step))
    nz = int(np.ceil((z_high - z_low) / step))
    held = np.zeros((nz, n, n), dtype=np.uint8)
    origin = np.array([low, low, z_low])
    sizes = np.array([n, n, nz])
    first = np.ceil((np.minimum(a, b) - r[:, None] - origin) / step - offset).astype(np.int64)
    last = np.floor((np.maximum(a, b) + r[:, None] - origin) / step - offset).astype(np.int64)
    first, last = np.maximum(first, 0), np.minimum(last, sizes - 1)
    some = np.flatnonzero((last >= first).all(axis=1))
    for p in some:
        (i0, j0, k0), (i1, j1, k1) = first[p], last[p]
        x = origin[0] + (np.arange(i0, i1 + 1) + offset) * step - a[p, 0]
        y = (origin[1] + (np.arange(j0, j1 + 1) + offset) * step - a[p, 1])[:, None]
        z = (origin[2] + (np.arange(k0, k1 + 1) + offset) * step - a[p, 2])[:, None, None]
        d = b[p] - a[p]
        dd = float(d @ d)
        if dd > 0:
            t = np.clip((x * d[0] + y * d[1] + z * d[2]) / dd, 0.0, 1.0)
            far = (x - t * d[0]) ** 2 + (y - t * d[1]) ** 2 + (z - t * d[2]) ** 2
        else:
            far = x**2 + y**2 + z**2
        part = held[k0 : k1 + 1, j0 : j1 + 1, i0 : i1 + 1]
        part |= (far < r[p] * r[p]).astype(np.uint8) * bit[p]
    return held


def counted(held: np.ndarray, bits: list[int]) -> tuple[np.ndarray, np.ndarray]:
    """Points with each bit, and with any, for every level of depth."""
    by_level = np.zeros((len(bits) + 1, len(held)), dtype=np.int64)
    for k in range(len(held)):
        level = held[k]
        for n, bit in enumerate(bits):
            by_level[n, k] = int(np.count_nonzero(level & bit))
        by_level[-1, k] = int(np.count_nonzero(level))
    return by_level[:-1], by_level[-1]


def joints(
    a: np.ndarray,
    b: np.ndarray,
    r: np.ndarray,
    nodes: np.ndarray,
    chosen: np.ndarray,
    low: float,
    high: float,
) -> dict[str, float]:
    """What the joints of a group of pieces do to a sum of cylinders, over the field."""
    some = np.flatnonzero(chosen)
    ends = nodes[some].reshape(-1)
    place = np.stack([a[some], b[some]], axis=1).reshape(-1, 3)
    # the direction that leaves the node along the piece
    away = np.stack([b[some] - a[some], a[some] - b[some]], axis=1).reshape(-1, 3)
    long = np.linalg.norm(away, axis=1)
    with np.errstate(all="ignore"):
        away = away / long[:, None]
    radius = np.repeat(r[some], 2)
    inside = ((place[:, :2] >= low) & (place[:, :2] < high)).all(axis=1) & (long > 0)
    order = np.argsort(ends, kind="stable")
    ends, away, radius, inside = ends[order], away[order], radius[order], inside[order]
    starts = np.flatnonzero(np.r_[True, ends[1:] != ends[:-1]])
    degree = np.diff(np.r_[starts, len(ends)])
    two = starts[(degree == 2) & inside[starts]]
    cosine = np.clip(-(away[two] * away[two + 1]).sum(axis=1), -1.0, 1.0)
    phi = np.arccos(cosine)
    least = np.minimum(radius[two], radius[two + 1])
    folded = phi > 2.6
    overlap = (4.0 / 3.0) * least**3 * np.tan(np.minimum(phi, 2.6) / 2.0)
    wedge = (2.0 / 3.0) * least**3 * phi
    free = starts[(degree == 1) & inside[starts]]
    return {
        "nodes_in_field": int(inside[starts].sum()),
        "nodes_with_two_pieces": int(len(two)),
        "nodes_with_three_or_more_pieces": int(((degree >= 3) & inside[starts]).sum()),
        "free_ends": int(len(free)),
        "turn_degrees_median": float(np.degrees(np.median(phi))) if len(phi) else 0.0,
        "turn_degrees_95th": float(np.degrees(np.percentile(phi, 95))) if len(phi) else 0.0,
        "turns_above_149_degrees": int(folded.sum()),
        "overlap_at_bends_um3": float(overlap.sum()),
        "wedge_that_a_ball_fills_um3": float(wedge.sum()),
        "half_balls_at_free_ends_um3": float((2.0 / 3.0 * np.pi * radius[free] ** 3).sum()),
        "radius_differs_at_bends": int((radius[two] != radius[two + 1]).sum()),
    }


def measure(eye: int, preset: str, second_lattice: bool) -> dict[str, Any]:
    start = time.time()
    scene = read_scene(prefix_of(eye), preset)
    grid, pieces = scene.grid, scene.pieces
    a, b = ends_of(scene)
    r = np.asarray(pieces.radius_um, dtype=np.float64)
    bed = np.asarray(pieces.bed).astype(np.int64)
    low = float(grid.margin_px * grid.fine_um)
    high = low + float(grid.a_scans * grid.pitch_um)
    tubes, plane = tb.of_scene(scene)
    found: dict[str, Any] = {
        "eye": eye,
        "network": f"eye{eye}_3mm_fovea (prototype, read through scene.legacy_network)",
        "preset": preset,
        "pieces": int(len(r)),
        "of_scene_gives_the_same_ends": bool(
            np.array_equal(tubes.a_um, a) and np.array_equal(tubes.b_um, b)
        ),
        "lattice_step_um": STEP_UM,
        "highest_wall_um_below_ilm": float((np.minimum(a[:, 2], b[:, 2]) - r).min()),
        "lowest_wall_um_below_ilm": float((np.maximum(a[:, 2], b[:, 2]) + r).max()),
        "groups": {},
    }
    z_low, z_high = -30.0, 210.0
    assert found["highest_wall_um_below_ilm"] > z_low
    assert found["lowest_wall_um_below_ilm"] < z_high
    bits = [1 << n for n in range(5)]
    held = lattice(a, b, r, (1 << bed).astype(np.uint8), low, high, z_low, z_high)
    by_bed, any_bed = counted(held, bits)
    found["lattice_seconds"] = round(time.time() - start, 1)
    depth = z_low + (np.arange(len(held)) + 0.5) * STEP_UM
    del held
    point = STEP_UM**3
    second: dict[int, float] = {}
    if second_lattice:
        other = lattice(
            a, b, r, (1 << bed).astype(np.uint8), low, high, z_low, z_high, 1.9, 0.31
        )
        of_bed, of_any = counted(other, bits)
        second = {n: float(of_bed[n].sum()) * 1.9**3 for n in range(5)}
        second[5] = float(of_any.sum()) * 1.9**3
        del other
    cylinder = np.pi * r * r * length_over_field(a, b, low, high)
    found["length_over_field_same_as_tubes_py"] = float(
        np.abs(length_over_field(a, b, low, high) - tb.length_in_field_um(tubes, plane)).max()
    )
    cell = float(grid.pitch_um) ** 2
    groups = [(f"bed_{n}", bed == n, by_bed[n]) for n in range(5)]
    groups.append(("all", np.ones(len(bed), dtype=bool), any_bed))
    for number, (name, chosen, points) in enumerate(groups):
        began = time.time()
        truth = tb.draw(tubes, plane, chosen, lines=False)
        store = tb.volume_um3(truth)
        model = tb.voxels(truth, tb.CELL_UM * grid.k_top, tb.CELL_UM, int(grid.cells))
        sample = tb.voxels(truth, 0.0, tb.EXPERIMENT_STEP_UM, tb.EXPERIMENT_SAMPLES)
        in_model = float(model["lumen"].sum(dtype=np.float64)) * cell * tb.CELL_UM
        in_sample = (
            float(sample["lumen"].sum(dtype=np.float64)) * cell * tb.EXPERIMENT_STEP_UM
        )
        union = float(points.sum()) * point
        cylinders = float(cylinder[chosen].sum())
        at_joints = joints(a, b, r, pieces.nodes, chosen, low, high)
        chain = (
            cylinders
            - at_joints["overlap_at_bends_um3"]
            + at_joints["wedge_that_a_ball_fills_um3"]
            + at_joints["half_balls_at_free_ends_um3"]
        )
        entry = {
            "pieces": int(chosen.sum()),
            "cylinders_mm3": cylinders * 1e-9,
            "joints": at_joints,
            "overlap_at_bends_over_cylinders": at_joints["overlap_at_bends_um3"] / cylinders,
            "wedge_that_a_ball_fills_over_cylinders": at_joints["wedge_that_a_ball_fills_um3"]
            / cylinders,
            "bend_overlap_less_ball_wedge_over_cylinders": (
                at_joints["overlap_at_bends_um3"] - at_joints["wedge_that_a_ball_fills_um3"]
            )
            / cylinders,
            "half_balls_at_free_ends_over_cylinders": at_joints["half_balls_at_free_ends_um3"]
            / cylinders,
            "cylinders_with_bends_balls_and_free_ends_mm3": chain * 1e-9,
            "union_on_lattice_mm3": union * 1e-9,
            "union_over_cylinders": union / cylinders,
            "tubes_py_store_mm3": store * 1e-9,
            "tubes_py_over_union": store / union,
            "tubes_py_over_cylinders": store / cylinders,
            "tubes_py_over_cylinders_with_bends_balls_and_free_ends": store / chain,
            "model_grid_mm3": in_model * 1e-9,
            "model_grid_outside_um3": float(model["outside_um3"]),
            "experiment_grid_mm3": in_sample * 1e-9,
            "experiment_grid_outside_um3": float(sample["outside_um3"]),
            "experiment_over_model_grid": in_sample / in_model,
            "model_grid_over_store": (in_model + float(model["outside_um3"])) / store,
            "experiment_grid_over_store": (in_sample + float(sample["outside_um3"])) / store,
            "model_grid_over_union": in_model / union,
            "experiment_grid_over_union": in_sample / union,
            "union_above_the_ilm_um3": float(points[depth < 0].sum()) * point,
            "union_below_200_um_um3": float(points[depth > 200.0].sum()) * point,
            "largest_share_model": float(model["lumen"].max()),
            "largest_share_experiment": float(sample["lumen"].max()),
            "seconds": round(time.time() - began, 1),
        }
        if second:
            entry["union_on_second_lattice_1p9um_mm3"] = second[number] * 1e-9
            entry["second_lattice_over_first"] = second[number] / union
        found["groups"][name] = entry
        print(eye, name, json.dumps(entry), flush=True)
    found["seconds"] = round(time.time() - start, 1)
    return found


if __name__ == "__main__":
    out, preset = sys.argv[1], sys.argv[2]
    eyes = [int(eye) for eye in sys.argv[3:]]
    results = {"script": "check/volume_by_graph.py", "eyes": {}}
    for number, eye in enumerate(eyes):
        results["eyes"][str(eye)] = measure(eye, preset, second_lattice=number == 0)
        json.dump(results, open(out, "w"), indent=1)
