"""Three things done again: the bytes of the arrays, the cost at 6 mm, the faults of depth.

Usage: again.py digest OUT_JSON EYE          SHA-256 of every array (3 mm, angiovue_3mm)
       again.py cost OUT_JSON EYE            time and peak memory at 6 mm (angiovue_6mm_hd)
       again.py faults OUT_JSON EYE          the faults of depth by other code (3 mm)

Simulated prototype networks, read through scene.legacy_network. Nothing real is read.
"""

from __future__ import annotations

import hashlib
import json
import resource
import sys
import time
from collections import deque
from typing import Any

import numpy as np
from scipy.spatial import cKDTree

from common import HERE, prefix_of, read_scene, read_tables

import tubes as tb  # noqa: E402


def peak_mb() -> float:
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1)


def digest(eye: int) -> dict[str, Any]:
    scene = read_scene(prefix_of(eye), "angiovue_3mm")
    tubes, plane = tb.of_scene(scene)
    truth = tb.draw(tubes, plane)
    found: dict[str, Any] = {}
    grids = {
        "model": tb.model_grid(truth, scene),
        "experiment": tb.experiment_grid(truth, scene),
    }
    for name, grid in grids.items():
        for array, values in sorted(grid.items()):
            raw = np.ascontiguousarray(values)
            found[f"{name}:{array}"] = hashlib.sha256(raw.tobytes()).hexdigest()
    found["en_face"] = hashlib.sha256(tb.en_face(scene).tobytes()).hexdigest()
    return found


def cost(eye: int) -> dict[str, Any]:
    found: dict[str, Any] = {"preset": "angiovue_6mm_hd", "network": f"eye{eye}_6mm_fovea"}
    start = time.time()
    scene = read_scene(prefix_of(eye, "6mm"), "angiovue_6mm_hd")
    found["scene_seconds"], found["peak_mb_after_scene"] = (
        round(time.time() - start, 1),
        peak_mb(),
    )
    found["grid"] = [int(scene.grid.cells), int(scene.grid.a_scans), int(scene.grid.a_scans)]
    found["pieces"] = int(len(scene.pieces))
    start = time.time()
    tubes, plane = tb.of_scene(scene)
    truth = tb.draw(tubes, plane)
    found["draw_seconds"], found["peak_mb_after_draw"] = (
        round(time.time() - start, 1),
        peak_mb(),
    )
    start = time.time()
    made = tb.model_grid(truth, scene)
    found["model_grid_seconds"] = round(time.time() - start, 1)
    found["peak_mb_after_model_grid"] = peak_mb()
    found["store_mb"] = round(truth.nbytes / 2**20, 1)
    found["grid_arrays_mb"] = round(
        sum(np.asarray(v).nbytes for v in made.values()) / 2**20, 1
    )
    found["voxels_with_lumen"] = int((made["lumen"] > 0).sum())
    found["lumen_outside_the_grid_um3"] = float(made["outside_um3"])
    start = time.time()
    cover = tb.en_face(scene)
    found["en_face_seconds"], found["en_face_mb"] = round(time.time() - start, 1), round(
        cover.nbytes / 2**20, 1
    )
    found["peak_mb_of_the_process"] = peak_mb()
    return found


def between_axes(
    p1: np.ndarray, q1: np.ndarray, p2: np.ndarray, q2: np.ndarray
) -> np.ndarray:
    """The least distance between two straight pieces, for every pair."""
    d1, d2, w = q1 - p1, q2 - p2, p1 - p2
    a, e = np.maximum((d1 * d1).sum(1), 1e-300), np.maximum((d2 * d2).sum(1), 1e-300)
    b, c, f = (d1 * d2).sum(1), (d1 * w).sum(1), (d2 * w).sum(1)
    denom = a * e - b * b
    s = np.where(
        denom > 1e-12 * a * e, np.clip((b * f - c * e) / np.maximum(denom, 1e-300), 0, 1), 0.0
    )
    t = (b * s + f) / e
    s = np.where(t < 0, np.clip(-c / a, 0, 1), np.where(t > 1, np.clip((b - c) / a, 0, 1), s))
    t = np.clip(t, 0.0, 1.0)
    off = (p1 + s[:, None] * d1) - (p2 + t[:, None] * d2)
    return np.sqrt((off * off).sum(1))


def faults(eye: int) -> dict[str, Any]:
    nodes, segments, meta, surfaces = read_tables(prefix_of(eye))
    found: dict[str, Any] = {"network": f"eye{eye}_3mm_fovea", "preset": "angiovue_3mm"}
    # nodes close together, in the whole network files
    place = nodes[["x", "y", "depth"]].to_numpy(dtype=np.float64) * 1000.0
    tree = cKDTree(place)
    nearest = tree.query(place, k=2)[0][:, 1]
    found["nodes"] = int(len(place))
    found["nearest_two_nodes_nm"] = round(float(nearest.min()) * 1000.0, 3)
    for limit_nm in (10.0, 100.0, 1000.0):
        both_ways = int(tree.count_neighbors(tree, limit_nm / 1000.0)) - len(place)
        found[f"pairs_of_nodes_within_{limit_nm:g}_nm"] = both_ways // 2

    scene = read_scene(prefix_of(eye), "angiovue_3mm")
    grid, pieces = scene.grid, scene.pieces
    fine = float(grid.fine_um)
    a = np.column_stack([pieces.start * fine, pieces.depth_um[:, 0]])
    b = np.column_stack([pieces.end * fine, pieces.depth_um[:, 1]])
    r = np.asarray(pieces.radius_um, dtype=np.float64)
    ends = np.asarray(pieces.nodes)
    count = len(r)

    # lumens that hold a common point: every pair of pieces without a common node whose
    # axes come nearer than the sum of the radii
    middle, reach = 0.5 * (a + b), 0.5 * np.linalg.norm(b - a, axis=1) + r
    small = np.flatnonzero(reach <= 14.0)
    big = np.flatnonzero(reach > 14.0)
    small_tree = cKDTree(middle[small])
    pairs = [small[small_tree.query_pairs(28.0, output_type="ndarray")]]
    if len(big):
        big_tree = cKDTree(middle[big])
        pairs.append(
            big[big_tree.query_pairs(2.0 * float(reach[big].max()), output_type="ndarray")]
        )
        found_small = small_tree.query_ball_point(middle[big], reach[big] + 14.0)
        one = np.repeat(big, [len(f) for f in found_small])
        other = small[np.concatenate([np.asarray(f, dtype=np.int64) for f in found_small])]
        pairs.append(np.column_stack([one, other]))
    pair = np.concatenate(pairs)
    i, j = pair[:, 0], pair[:, 1]
    apart = (
        (ends[i, 0] != ends[j, 0])
        & (ends[i, 0] != ends[j, 1])
        & (ends[i, 1] != ends[j, 0])
        & (ends[i, 1] != ends[j, 1])
    )
    i, j = i[apart], j[apart]
    close = np.linalg.norm(middle[i] - middle[j], axis=1) < reach[i] + reach[j]
    i, j = i[close], j[close]
    gap = np.concatenate(
        [
            between_axes(
                a[i[s : s + 500000]],
                b[i[s : s + 500000]],
                a[j[s : s + 500000]],
                b[j[s : s + 500000]],
            )
            for s in range(0, len(i), 500000)
        ]
    )
    depth_of_overlap = r[i] + r[j] - gap
    held = depth_of_overlap > 0
    i, j, depth_of_overlap = i[held], j[held], depth_of_overlap[held]
    mine = np.unique(np.minimum(i, j) * count + np.maximum(i, j))
    found["pairs_without_a_common_node_whose_tubes_meet_by_geometry"] = int(len(mine))

    # the pairs that the author's count finds under a column centre, by the author's code
    sys.path.insert(0, str(HERE.parent))
    import faults as theirs  # noqa: E402

    tubes, plane = tb.of_scene(scene)
    seen = np.unique(theirs.overlaps(tubes, plane)["key"])
    first, second = np.divmod(seen, count)
    seen = np.unique(np.minimum(first, second) * count + np.maximum(first, second))
    found["pairs_under_a_column_centre_by_the_authors_code"] = int(len(seen))
    found["of_them_not_met_by_geometry"] = int((~np.isin(seen, mine)).sum())
    extra = ~np.isin(np.minimum(i, j) * count + np.maximum(i, j), seen)
    found["met_by_geometry_and_under_no_column_centre"] = int(
        len(np.unique((np.minimum(i, j) * count + np.maximum(i, j))[extra]))
    )
    if extra.any():
        side_um = float(grid.side_px * fine)
        field = (
            float(grid.margin_px * fine),
            float(grid.margin_px * fine + grid.a_scans * grid.pitch_um),
        )
        # where the two axes are nearest: taken as the middle between the two middles
        near = 0.5 * (middle[i[extra]] + middle[j[extra]])[:, :2]
        on_grid = ((near >= 0.0) & (near < side_um)).all(axis=1)
        in_field = ((near >= field[0]) & (near < field[1])).all(axis=1)
        deep = depth_of_overlap[extra] > 2.5
        found["of_them_between_pieces_over_the_fine_grid"] = int(on_grid.sum())
        found["of_them_between_pieces_over_the_field"] = int(in_field.sum())
        found["of_them_deeper_than_2p5_um"] = int(deep.sum())
        found["deeper_than_2p5_um_and_over_the_field"] = int((deep & in_field).sum())
        found["their_overlap_depth_um_median_and_largest"] = [
            round(float(np.median(depth_of_overlap[extra])), 3),
            round(float(depth_of_overlap[extra].max()), 3),
        ]

    # the rule "joined nearby", walked piece by piece
    at_node: dict[int, list[int]] = {}
    for p in range(count):
        at_node.setdefault(int(ends[p, 0]), []).append(p)
        at_node.setdefault(int(ends[p, 1]), []).append(p)

    def steps_between(start: int, goal: int, most: int) -> bool:
        seen_here, queue = {start}, deque([(start, 0)])
        while queue:
            p, far = queue.popleft()
            if p == goal:
                return True
            if far == most:
                continue
            for node in (int(ends[p, 0]), int(ends[p, 1])):
                for q in at_node[node]:
                    if q not in seen_here:
                        seen_here.add(q)
                        queue.append((q, far + 1))
        return False

    def through(keys: np.ndarray) -> int:
        first, second = np.divmod(keys, count)
        allowed = np.maximum(np.ceil(2.0 * (r[first] + r[second]) / 10.0).astype(int), 2)
        return sum(
            not steps_between(int(p), int(q), int(n) + 1)
            for p, q, n in zip(first, second, allowed)
        )

    found["pairs_through_each_other_of_the_authors_pairs"] = through(seen)
    found["pairs_through_each_other_by_geometry"] = through(mine)

    # lumen outside the layers of its bed, in mm of vessel over the field
    low = float(grid.margin_px * fine)
    high = low + float(grid.a_scans * grid.pitch_um)
    from volume_by_graph import length_over_field

    long = length_over_field(a, b, low, high) / 1000.0
    x = grid.centre_mm[0] - grid.field_mm / 2 + (middle[:, 0] - low) / 1000.0
    y = grid.centre_mm[1] + grid.field_mm / 2 - (middle[:, 1] - low) / 1000.0
    z = middle[:, 2]
    surface = {
        name: np.asarray(scene.surfaces.boundary(name, x, y), dtype=np.float64)
        for name in ("NFL_GCL", "GCL_IPL", "IPL_INL", "INL_OPL")
    }
    kind, bed = np.asarray(pieces.kind), np.asarray(pieces.bed)
    nerve = (kind == 3) & (bed == 0)
    drawn = (kind != 3) & (bed == 1)
    middle_bed = (kind == 3) & (bed == 2)
    top = surface["GCL_IPL"] + 0.6 * (surface["IPL_INL"] - surface["GCL_IPL"])
    bottom = surface["IPL_INL"] + 0.45 * (surface["INL_OPL"] - surface["IPL_INL"])
    found["mm_of_vessel"] = {
        "capillaries_of_bed_0": round(float(long[nerve].sum()), 2),
        "capillaries_of_bed_0_centre_below_NFL_GCL": round(
            float(long[nerve & (z > surface["NFL_GCL"])].sum()), 3
        ),
        "drawn_vessels": round(float(long[drawn].sum()), 2),
        "drawn_vessels_lower_wall_below_GCL_IPL": round(
            float(long[drawn & (z + r > surface["GCL_IPL"])].sum()), 3
        ),
        "drawn_vessels_lower_wall_below_IPL_INL": round(
            float(long[drawn & (z + r > surface["IPL_INL"])].sum()), 3
        ),
        "capillaries_of_bed_2": round(float(long[middle_bed].sum()), 2),
        "capillaries_of_bed_2_lumen_reaching_outside": round(
            float(long[middle_bed & ((z - r < top) | (z + r > bottom))].sum()), 3
        ),
        "between_beds_all_kinds": round(float(long[bed == 4].sum()), 2),
        "between_beds_all_kinds_by_tubes_py": round(
            float(tb.length_in_field_um(tubes, plane)[bed == 4].sum()) / 1000.0, 2
        ),
    }
    return found


if __name__ == "__main__":
    mode, out, eye = sys.argv[1], sys.argv[2], int(sys.argv[3])
    began = time.time()
    result = {"script": f"check/again.py {mode}", "eye": eye}
    result.update({"digest": digest, "cost": cost, "faults": faults}[mode](eye))
    result["seconds"] = round(time.time() - began, 1)
    json.dump(result, open(out, "w"), indent=1)
    print(json.dumps(result, indent=1))
