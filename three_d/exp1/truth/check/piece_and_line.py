"""Kind, bed, calibre and piece of a voxel, and its centre line, by brute force.

Usage: piece_and_line.py OUT_JSON EYE   (a simulated prototype eye at 3 mm, angiovue_3mm)

For 2,000 voxels drawn at random among those with lumen, on each of the two grids: the
distance from the voxel to every piece of the scene, then for the pieces that can reach it
(a) the rule of the module: has the piece lumen under one of the sixteen column centres,
    inside the depths of the voxel? The widest such piece, the first in the table among
    equals; and the share of lumen by the same rule;
(b) the geometry: does the axis come nearer to the box of the voxel than the radius?
For 300 of them the share of the box that lies in a lumen, on points 0.25 um apart.
Centre lines: every axis walked in steps of 0.05 um.
"""

from __future__ import annotations

import json
import sys
import time
from typing import Any

import numpy as np
import scipy.sparse as sp
from scipy.sparse.csgraph import connected_components

from common import prefix_of, read_scene

import tubes as tb  # noqa: E402

SEED = 20261205
SMALL = 1e-9


def to_every_piece(
    point: np.ndarray, a: np.ndarray, d: np.ndarray, dd: np.ndarray
) -> np.ndarray:
    p = point - a
    t = np.clip((p * d).sum(axis=1) / dd, 0.0, 1.0)
    off = p - t[:, None] * d
    return np.sqrt((off * off).sum(axis=1))


def chords(
    qx: np.ndarray, qy: np.ndarray, a: np.ndarray, b: np.ndarray, r: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """Top and bottom of the lumen of piece n under place n (NaN: none): the lowest place
    of a convex function by cutting in three, its two crossings of the radius by halving."""
    d = b - a
    dd = np.maximum((d * d).sum(axis=1), 1e-300)

    def far(z: np.ndarray) -> np.ndarray:
        p = np.stack([qx, qy, z], axis=1) - a
        t = np.clip((p * d).sum(axis=1) / dd, 0.0, 1.0)
        off = p - t[:, None] * d
        return (off * off).sum(axis=1)

    above = np.minimum(a[:, 2], b[:, 2]) - r - 1.0
    below = np.maximum(a[:, 2], b[:, 2]) + r + 1.0
    low, high = above.copy(), below.copy()
    for _ in range(110):
        one, two = low + (high - low) / 3.0, high - (high - low) / 3.0
        left = far(one) < far(two)
        high, low = np.where(left, two, high), np.where(left, low, one)
    nearest = 0.5 * (low + high)
    inside = far(nearest) < r * r
    edges = []
    for out in (above, below):
        within = nearest.copy()
        out = out.copy()
        for _ in range(64):
            middle = 0.5 * (out + within)
            held = far(middle) < r * r
            within, out = np.where(held, middle, within), np.where(held, out, middle)
        edges.append(0.5 * (out + within))
    return np.where(inside, edges[0], np.nan), np.where(inside, edges[1], np.nan)


def axis_to_box(
    a: np.ndarray, b: np.ndarray, low: np.ndarray, high: np.ndarray
) -> np.ndarray:
    """The least distance from each straight piece to one box."""

    def far(t: np.ndarray) -> np.ndarray:
        p = a + t[:, None] * (b - a)
        off = np.maximum(np.maximum(low - p, p - high), 0.0)
        return np.sqrt((off * off).sum(axis=1))

    lo, hi = np.zeros(len(a)), np.ones(len(a))
    for _ in range(90):
        one, two = lo + (hi - lo) / 3.0, hi - (hi - lo) / 3.0
        left = far(one) < far(two)
        hi, lo = np.where(left, two, hi), np.where(left, lo, one)
    return far(0.5 * (lo + hi))


def check_grid(
    name: str,
    made: dict[str, np.ndarray],
    first_um: float,
    step_um: float,
    a: np.ndarray,
    b: np.ndarray,
    r: np.ndarray,
    pieces: Any,
    plane: tb.Plane,
    rng: np.random.Generator,
    count: int = 2000,
    dense: int = 300,
) -> dict[str, Any]:
    low_um = plane.margin * plane.fine_um
    pitch, fine = plane.pitch_um, plane.fine_um
    d = b - a
    dd = np.maximum((d * d).sum(axis=1), 1e-300)
    with_lumen = np.argwhere(made["lumen"] > 0)
    chosen = with_lumen[rng.choice(len(with_lumen), count, replace=False)]
    half = 0.5 * np.array([pitch, pitch, step_um])
    reach = float(np.linalg.norm(half))
    offsets = (np.arange(4) + 0.5) * fine
    found = {
        "voxels": count,
        "voxels_with_lumen_on_the_grid": int(len(with_lumen)),
        "piece_differs_from_the_rule": 0,
        "share_largest_difference_from_the_rule": 0.0,
        "several_differs_from_the_rule": 0,
        "classes_differ_from_the_rule": 0,
        "kind_bed_or_calibre_differs_from_the_piece": 0,
        "piece_differs_from_the_geometry": 0,
        "of_them_the_same_calibre": 0,
        "of_them_another_kind": 0,
        "of_them_another_bed": 0,
        "calibre_short_of_the_geometry_um": [],
        "voxels_where_the_rule_finds_no_lumen": 0,
    }
    true_share, drawn_share = [], []
    for number, (k, i, j) in enumerate(chosen):
        corner = np.array([low_um + j * pitch, low_um + i * pitch, first_um + k * step_um])
        box_low, box_high = corner, corner + 2.0 * half
        near = np.flatnonzero(to_every_piece(corner + half, a, d, dd) < r + reach)
        # (a) the rule of the module
        qx = np.repeat(corner[0] + offsets, 4)
        qy = np.tile(corner[1] + offsets, 4)
        n = len(near)
        top, bottom = chords(
            np.tile(qx, n),
            np.tile(qy, n),
            np.repeat(a[near], 16, 0),
            np.repeat(b[near], 16, 0),
            np.repeat(r[near], 16),
        )
        part = np.minimum(bottom, box_high[2]) - np.maximum(top, box_low[2])
        part = np.where(np.isfinite(part), part, 0.0).reshape(n, 16)
        holds = (part > SMALL).any(axis=1)
        if not holds.any():
            found["voxels_where_the_rule_finds_no_lumen"] += 1
            continue
        holders = near[holds]
        widest = holders[np.lexsort((holders, -r[holders]))[0]]
        height = 0.0
        tops = np.maximum(top, box_low[2]).reshape(n, 16)
        bottoms = np.minimum(bottom, box_high[2]).reshape(n, 16)
        for column in range(16):
            reach_down = -np.inf
            for at in np.argsort(tops[:, column]):
                if not part[at, column] > 0:
                    continue
                start = max(tops[at, column], reach_down)
                if bottoms[at, column] > start:
                    height += bottoms[at, column] - start
                    reach_down = bottoms[at, column]
        share = height / (16.0 * step_um)
        found["piece_differs_from_the_rule"] += int(
            made["piece"][k, i, j] != pieces.row[widest]
        )
        found["share_largest_difference_from_the_rule"] = max(
            found["share_largest_difference_from_the_rule"],
            abs(share - float(made["lumen"][k, i, j])),
        )
        found["several_differs_from_the_rule"] += int(
            bool(made["several"][k, i, j]) != (len(holders) > 1)
        )
        bits = 0
        for p in holders:
            bits |= 1 << ((int(pieces.kind[p]) - 1) * 5 + int(pieces.bed[p]))
        found["classes_differ_from_the_rule"] += int(int(made["classes"][k, i, j]) != bits)
        found["kind_bed_or_calibre_differs_from_the_piece"] += int(
            made["kind"][k, i, j] != pieces.kind[widest]
            or made["bed"][k, i, j] != pieces.bed[widest]
            or abs(float(made["calibre_um"][k, i, j]) - 2.0 * r[widest]) > 1e-4
        )
        # (b) the geometry
        touching = near[axis_to_box(a[near], b[near], box_low, box_high) < r[near]]
        if not len(touching):
            found["voxels_that_no_axis_reaches"] = (
                found.get("voxels_that_no_axis_reaches", 0) + 1
            )
            continue
        widest_true = touching[np.lexsort((touching, -r[touching]))[0]]
        if widest_true != widest:
            found["piece_differs_from_the_geometry"] += 1
            found["of_them_the_same_calibre"] += int(r[widest_true] == r[widest])
            found["of_them_another_kind"] += int(
                pieces.kind[widest_true] != pieces.kind[widest]
            )
            found["of_them_another_bed"] += int(pieces.bed[widest_true] != pieces.bed[widest])
            found["calibre_short_of_the_geometry_um"].append(
                round(2.0 * float(r[widest_true] - r[widest]), 3)
            )
        if number < dense:
            steps = [
                (np.arange(round(2.0 * h / 0.25)) + 0.5) * (2.0 * h / round(2.0 * h / 0.25))
                for h in half
            ]
            x, y, z = np.meshgrid(*steps, indexing="ij")
            points = corner + np.stack([x.ravel(), y.ravel(), z.ravel()], axis=1)
            inside = np.zeros(len(points), dtype=bool)
            for p in touching:
                off = points - a[p]
                t = np.clip(off @ d[p] / dd[p], 0.0, 1.0)
                off = off - t[:, None] * d[p]
                inside |= (off * off).sum(axis=1) < r[p] * r[p]
            true_share.append(float(inside.mean()))
            drawn_share.append(float(made["lumen"][k, i, j]))
    short = np.array(found.pop("calibre_short_of_the_geometry_um"))
    found["calibre_short_of_the_geometry_um_median_and_largest"] = (
        [float(np.median(short)), float(short.max())] if len(short) else [0.0, 0.0]
    )
    one, other = np.array(drawn_share), np.array(true_share)
    found["share_against_points_0p25um"] = {
        "voxels": int(len(one)),
        "mean_drawn": float(one.mean()),
        "mean_by_points": float(other.mean()),
        "root_mean_square_difference": float(np.sqrt(((one - other) ** 2).mean())),
        "largest_difference": float(np.abs(one - other).max()),
        "at_least_half_by_both": [int((one >= 0.5).sum()), int((other >= 0.5).sum())],
        "at_least_half_by_one_only": int(((one >= 0.5) != (other >= 0.5)).sum()),
    }
    return found


def lines(
    made: dict[str, np.ndarray],
    first_um: float,
    step_um: float,
    a: np.ndarray,
    b: np.ndarray,
    r: np.ndarray,
    pieces: Any,
    plane: tb.Plane,
) -> dict[str, Any]:
    """The centre lines of a grid against every axis walked in steps of 0.05 um."""
    count, scans = made["line"].shape[0], plane.a_scans
    low_um, pitch = plane.margin * plane.fine_um, plane.pitch_um
    by_rank = np.lexsort((-np.arange(len(r)), r))
    rank = np.empty(len(r), dtype=np.int64)
    rank[by_rank] = np.arange(len(r))
    best = np.full(count * scans * scans, -1, dtype=np.int64)
    long = np.linalg.norm(b - a, axis=1)
    samples = np.maximum(np.ceil(long / 0.05).astype(np.int64), 1)
    passes = np.zeros(len(r), dtype=bool)
    own: list[np.ndarray] = []
    for begin in range(0, len(r), 4000):
        some = np.arange(begin, min(begin + 4000, len(r)))
        which = np.repeat(some, samples[some])
        place = np.arange(len(which)) - np.repeat(
            np.cumsum(samples[some]) - samples[some], samples[some]
        )
        t = (place + 0.5) / samples[which]
        at = a[which] + t[:, None] * (b[which] - a[which])
        j = np.floor((at[:, 0] - low_um) / pitch).astype(np.int64)
        i = np.floor((at[:, 1] - low_um) / pitch).astype(np.int64)
        k = np.floor((at[:, 2] - first_um) / step_um).astype(np.int64)
        ok = (i >= 0) & (i < scans) & (j >= 0) & (j < scans) & (k >= 0) & (k < count)
        voxel = (k[ok] * scans + i[ok]) * scans + j[ok]
        pair = np.unique(voxel * len(r) + which[ok])
        own.append(pair)
        np.maximum.at(best, pair // len(r), rank[pair % len(r)])
        passes[np.unique(which[ok])] = True
    walked = np.where(best >= 0, pieces.row[by_rank[np.maximum(best, 0)]], -1)
    line = made["line"].reshape(-1)
    pairs = np.concatenate(own)
    voxel_of, piece_of = pairs // len(r), pairs % len(r)
    has_own = np.zeros(len(r), dtype=bool)
    row_to_piece = np.full(int(pieces.row.max()) + 1, -1, dtype=np.int64)
    row_to_piece[pieces.row] = np.arange(len(r))
    owners = line[line >= 0]
    has_own[np.unique(row_to_piece[owners])] = True
    # of the pieces without a voxel of their own: is every voxel of theirs held by a wider one?
    hidden = passes & ~has_own
    of_hidden = hidden[piece_of]
    held_by_wider = np.ones(len(r), dtype=bool)
    wider = (line[voxel_of] >= 0) & (
        rank[row_to_piece[np.maximum(line[voxel_of], 0)]] > rank[piece_of]
    )
    np.logical_and.at(held_by_wider, piece_of[of_hidden], wider[of_hidden])
    # are the voxels of one piece, as the grid names them, connected (26 neighbours)?
    grid = made["line"]
    index = np.full(grid.shape, -1, dtype=np.int64)
    on = grid >= 0
    index[on] = np.arange(int(on.sum()))
    one, other = [], []
    for dk in (-1, 0, 1):
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                if (dk, di, dj) <= (0, 0, 0):
                    continue
                here = tuple(
                    slice(max(0, -s), grid.shape[n] - max(0, s))
                    for n, s in enumerate((dk, di, dj))
                )
                there = tuple(
                    slice(max(0, s), grid.shape[n] - max(0, -s))
                    for n, s in enumerate((dk, di, dj))
                )
                same = (grid[here] >= 0) & (grid[here] == grid[there])
                one.append(index[here][same])
                other.append(index[there][same])
    one, other = np.concatenate(one), np.concatenate(other)
    total = int(on.sum())
    graph = sp.csr_matrix(
        (np.ones(len(one), dtype=np.int8), (one, other)), shape=(total, total)
    )
    _, label = connected_components(graph, directed=False)
    parts = np.unique(np.stack([grid[on], label]), axis=1)
    pieces_named, n_parts = np.unique(parts[0], return_counts=True)
    return {
        "pieces": int(len(r)),
        "pieces_whose_axis_passes_the_grid": int(passes.sum()),
        "of_them_with_a_voxel_of_their_own": int((passes & has_own).sum()),
        "of_them_without": int(hidden.sum()),
        "without_and_every_voxel_held_by_a_wider_or_earlier_piece": int(
            (hidden & held_by_wider).sum()
        ),
        "pieces_named_whose_axis_does_not_pass": int((has_own & ~passes).sum()),
        "voxels_on_a_line_by_the_module": int((line >= 0).sum()),
        "voxels_on_a_line_by_walking": int((walked >= 0).sum()),
        "walked_and_not_in_the_module": int(((walked >= 0) & (line < 0)).sum()),
        "in_the_module_and_not_walked": int(((walked < 0) & (line >= 0)).sum()),
        "in_both_and_another_piece": int(
            ((walked >= 0) & (line >= 0) & (walked != line)).sum()
        ),
        "walked_names_a_wider_piece_than_the_module": int(
            (
                (walked >= 0)
                & (line >= 0)
                & (
                    rank[row_to_piece[np.maximum(walked, 0)]]
                    > rank[row_to_piece[np.maximum(line, 0)]]
                )
            ).sum()
        ),
        "line_voxels_without_lumen": int(((made["line"] >= 0) & (made["lumen"] <= 0)).sum()),
        "pieces_named_on_the_grid": int(len(pieces_named)),
        "of_them_in_more_than_one_connected_part": int((n_parts > 1).sum()),
    }


def main(out: str, eye: int) -> None:
    start = time.time()
    scene = read_scene(prefix_of(eye), "angiovue_3mm")
    grid, pieces = scene.grid, scene.pieces
    fine = float(grid.fine_um)
    a = np.column_stack([pieces.start * fine, pieces.depth_um[:, 0]])
    b = np.column_stack([pieces.end * fine, pieces.depth_um[:, 1]])
    r = np.asarray(pieces.radius_um, dtype=np.float64)
    tubes, plane = tb.of_scene(scene)
    truth = tb.draw(tubes, plane)
    rng = np.random.default_rng(SEED)
    results: dict[str, Any] = {
        "script": "check/piece_and_line.py",
        "eye": eye,
        "network": f"eye{eye}_3mm_fovea (prototype, read through scene.legacy_network)",
        "preset": "angiovue_3mm",
        "seed_of_the_draw_of_voxels": SEED,
    }
    # the slip in tubes.length_in_field_um: pieces that do not move along x or y
    low = plane.margin * plane.fine_um
    high = low + plane.a_scans * plane.pitch_um
    still = ((b - a)[:, :2] == 0).any(axis=1)
    beside = ((a[:, :2] < low) | (a[:, :2] >= high)) & ((b - a)[:, :2] == 0)
    results["pieces_without_extent_along_x_or_y"] = int(still.sum())
    results["of_them_beside_the_field_on_that_axis"] = int(beside.any(axis=1).sum())
    results["their_length_by_tubes_py_um"] = float(
        tb.length_in_field_um(tubes, plane)[beside.any(axis=1)].sum()
    )
    results["their_beds"] = np.bincount(pieces.bed[beside.any(axis=1)], minlength=5).tolist()
    grids = {
        "model": (tb.model_grid(truth, scene), tb.CELL_UM * grid.k_top, tb.CELL_UM),
        "experiment": (tb.experiment_grid(truth, scene), 0.0, tb.EXPERIMENT_STEP_UM),
    }
    for name, (made, first_um, step_um) in grids.items():
        began = time.time()
        results[f"{name}:voxels"] = check_grid(
            name, made, first_um, step_um, a, b, r, pieces, plane, rng
        )
        results[f"{name}:voxels"]["seconds"] = round(time.time() - began, 1)
        print(name, json.dumps(results[f"{name}:voxels"]), flush=True)
        began = time.time()
        results[f"{name}:lines"] = lines(made, first_um, step_um, a, b, r, pieces, plane)
        results[f"{name}:lines"]["seconds"] = round(time.time() - began, 1)
        print(name, json.dumps(results[f"{name}:lines"]), flush=True)
        json.dump(results, open(out, "w"), indent=1)
    results["seconds"] = round(time.time() - start, 1)
    json.dump(results, open(out, "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]))
