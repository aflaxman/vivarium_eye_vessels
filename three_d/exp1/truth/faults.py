"""The faults of depth that a voxel label would carry as truth, counted and not mended.

Usage: faults.py OUT_JSON PRESET PREFIX [PREFIX ...]

For every network (simulated; a prototype network read through scene.legacy_network):
1. lumens through each other: places where the lumens of two pieces that are not joined
   nearby in the graph hold the same point, by kinds and beds;
2. lumen outside the layers that its bed belongs to, by bed, in voxels of the model's
   grid and in mm of vessel;
3. nodes a few nanometres apart;
4. how often the rule "the wider piece has the voxel" had to choose between two kinds
   or two beds, on the model's grid and on the grid of the experiment.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import scipy.sparse as sp
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).parent))
from vivarium_eye_vessels.octa import presets, scene  # noqa: E402

import tubes as tb  # noqa: E402

KIND = {1: "artery", 2: "vein", 3: "capillary"}
# Two pieces are taken to be joined nearby when at most ceil(2 (r1 + r2) / STEP_UM)
# pieces, and in any case at most LEAST_BETWEEN, lie between them along the graph: a
# branch that leaves through the wall of its trunk, and the neighbours of a piece along
# one vessel, are one lumen and no fault.
STEP_UM = 10.0
LEAST_BETWEEN = 2
WIDE_UM = 5.0


def read(prefix: str, preset: str) -> tuple[Any, pd.DataFrame, pd.DataFrame]:
    nodes = pd.read_parquet(prefix + "_nodes.parquet")
    segments = pd.read_parquet(prefix + "_segments.parquet")
    meta = json.load(open(prefix + ".json"))
    layer_grid = dict(np.load(prefix + "_layers.npz"))
    nodes, segments, meta, surfaces = scene.legacy_network(
        nodes, segments, meta, layer_grid=layer_grid
    )
    made = scene.build_scene(nodes, segments, meta, surfaces, presets.PRESETS[preset])
    return made, nodes, segments


# ----------------------------------------------------------------------------
# 1. lumens through each other
# ----------------------------------------------------------------------------
def overlaps(t: tb.Tubes, plane: tb.Plane, band_rows: int = 256) -> dict[str, np.ndarray]:
    """Every stretch of depth under a fine column that two pieces without a common
    node both hold: the key of the pair (wider x pieces + other), the fine column and
    the stretch."""
    count, rank = len(t.radius_um), tb.ranks(t)
    parts: list[tuple[np.ndarray, ...]] = []
    for row in range(0, plane.side, band_rows):
        rows = (row, min(row + band_rows, plane.side))
        piece, pixel, lo, hi = tb.chords(t, np.arange(count), plane, rows)
        if not len(piece):
            continue
        order = np.lexsort((lo, pixel))
        piece, pixel, lo, hi = piece[order], pixel[order], lo[order], hi[order]
        starts = np.flatnonzero(np.r_[True, pixel[1:] != pixel[:-1]])
        place = np.arange(len(pixel)) - np.repeat(starts, np.diff(np.r_[starts, len(pixel)]))
        for back in range(1, int(place.max()) + 1):
            j = np.flatnonzero(place >= back)
            i = j - back
            over = hi[i] > lo[j]
            i, j = i[over], j[over]
            one, other = t.nodes[piece[i]], t.nodes[piece[j]]
            apart = (
                (one[:, 0] != other[:, 0])
                & (one[:, 0] != other[:, 1])
                & (one[:, 1] != other[:, 0])
                & (one[:, 1] != other[:, 1])
            )
            i, j = i[apart], j[apart]
            wider = np.where(rank[piece[i]] > rank[piece[j]], piece[i], piece[j])
            thinner = piece[i] + piece[j] - wider
            parts.append((wider * count + thinner, pixel[j], lo[j], np.minimum(hi[i], hi[j])))
    key, pixel, lo, hi = (np.concatenate(p) for p in zip(*parts))
    return {"key": key, "pixel": pixel, "lo": lo, "hi": hi}


def joined(t: tb.Tubes, keys: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Whether the two pieces of every pair are joined nearby, and the number of pieces
    that may lie between them."""
    count = len(t.radius_um)
    wider, other = np.divmod(keys, count)
    between = np.ceil(2.0 * (t.radius_um[wider] + t.radius_um[other]) / STEP_UM).astype(int)
    between = np.maximum(between, LEAST_BETWEEN)
    hops = between + 1
    ends = t.nodes.reshape(-1)
    incidence = sp.csr_matrix(
        (np.ones(len(ends), dtype=np.int32), (np.repeat(np.arange(count), 2), ends)),
        shape=(count, int(ends.max()) + 1),
    )
    near = (incidence @ incidence.T).astype(bool).tocsr()
    result = np.zeros(len(keys), dtype=bool)

    def held(reach: sp.spmatrix, rows: np.ndarray | None, some: np.ndarray) -> None:
        if some.any():
            found = reach.tocoo()
            row = found.row if rows is None else rows[found.row]
            result[some] = np.isin(keys[some], row.astype(np.int64) * count + found.col)

    reach = near
    for step in range(2, 4):
        reach = (reach @ near).astype(bool)
    held(reach, None, hops == 3)
    wide = np.flatnonzero(t.radius_um > WIDE_UM)
    assert np.isin(wider[hops > 3], wide).all()
    reach = near[wide]
    for step in range(2, int(hops.max()) + 1 if len(hops) else 2):
        reach = (reach @ near).astype(bool)
        if step > 3:
            held(reach, wide, hops == step)
    return result, between


def through_each_other(t: tb.Tubes, plane: tb.Plane) -> dict[str, Any]:
    count = len(t.radius_um)
    found = overlaps(t, plane)
    pairs, of_pair = np.unique(found["key"], return_inverse=True)
    are_joined, between = joined(t, pairs)
    fault = ~are_joined[of_pair]
    key, pixel = found["key"][fault], found["pixel"][fault]
    lo, hi = found["lo"][fault], found["hi"][fault]
    out: dict[str, Any] = {
        "pairs_of_pieces_without_a_common_node_whose_lumens_overlap": int(len(pairs)),
        "of_them_joined_nearby_in_the_graph": int(are_joined.sum()),
        "pairs_through_each_other": int((~are_joined).sum()),
        "pieces_allowed_between_two_joined_pieces_largest": (
            int(between.max()) if len(between) else 0
        ),
    }
    f, low = plane.fine, plane.margin
    high = low + f * plane.a_scans
    row, column = np.divmod(pixel, plane.side)
    inside = (row >= low) & (row < high) & (column >= low) & (column < high)
    key, pixel, lo, hi = key[inside], pixel[inside], lo[inside], hi[inside]
    row, column = row[inside], column[inside]
    wider, other = np.divmod(key, count)

    # the volume that two lumens both claim, each place once
    _, _, _, run_lo, run_hi = tb.merged(pixel, lo, hi)
    out["volume_claimed_twice_um3_in_field"] = float(
        (run_hi - run_lo).sum() * plane.fine_um**2
    )

    which, layer, _ = tb._spread(lo, hi)
    cell = layer // 2
    voxel = (cell + 4096) * plane.a_scans**2 + ((row - low) // f)[which] * plane.a_scans
    voxel += ((column - low) // f)[which]
    fine_voxel = (layer + 4096) * plane.side**2 + pixel[which]
    out["fine_voxels_in_field"] = int(len(np.unique(fine_voxel)))
    out["voxels_of_the_model_grid"] = int(len(np.unique(voxel)))

    kind_pair = np.sort(np.stack([t.kind[wider], t.kind[other]]), axis=0)
    bed_pair = np.sort(np.stack([t.bed[wider], t.bed[other]]), axis=0)
    by_kind: dict[str, dict[str, int]] = {}
    for one in (1, 2, 3):
        for two in range(one, 4):
            some = (kind_pair[0] == one) & (kind_pair[1] == two)
            name = f"{KIND[one]} and {KIND[two]}"
            by_kind[name] = {
                "pairs_of_pieces": int(len(np.unique(key[some]))),
                "voxels_of_the_model_grid": int(len(np.unique(voxel[some[which]]))),
                "fine_voxels": int(len(np.unique(fine_voxel[some[which]]))),
            }
    out["by_kinds"] = by_kind
    by_bed: dict[str, dict[str, int]] = {}
    capillaries = (kind_pair[0] == 3) & (kind_pair[1] == 3)
    for one in range(5):
        for two in range(one, 5):
            for label, chosen in (
                ("capillaries", capillaries),
                ("any kind", np.ones_like(capillaries)),
            ):
                some = chosen & (bed_pair[0] == one) & (bed_pair[1] == two)
                if some.any():
                    by_bed.setdefault(label, {})[f"bed {one} and bed {two}"] = {
                        "pairs_of_pieces": int(len(np.unique(key[some]))),
                        "voxels_of_the_model_grid": int(len(np.unique(voxel[some[which]]))),
                    }
    out["by_beds"] = by_bed

    # places: the pairs that hang together through a common piece or a common node
    pieces = np.unique(np.r_[wider, other])
    index = np.full(count, -1, dtype=np.int64)
    index[pieces] = np.arange(len(pieces))
    unique_pairs = np.unique(key)
    a, b = np.divmod(unique_pairs, count)
    ends = t.nodes[pieces].reshape(-1)
    incidence = sp.csr_matrix(
        (np.ones(len(ends), dtype=np.int32), (np.repeat(np.arange(len(pieces)), 2), ends)),
        shape=(len(pieces), int(t.nodes.max()) + 1),
    )
    graph = (incidence @ incidence.T) + sp.csr_matrix(
        (np.ones(len(a), dtype=np.int32), (index[a], index[b])), shape=(len(pieces),) * 2
    )
    out["places_in_field"] = (
        int(connected_components(graph, directed=False)[0]) if len(pieces) else 0
    )
    out["pairs_through_each_other_in_field"] = int(len(unique_pairs))
    return out


# ----------------------------------------------------------------------------
# 2. lumen outside the layers of its bed
# ----------------------------------------------------------------------------
def bands(surface: dict[str, np.ndarray]) -> dict[str, tuple[np.ndarray, np.ndarray, str]]:
    """Top and bottom, um, between which the lumen of each group belongs, with the
    source of the rule. The groups are the capillaries of each bed, then the arteries
    and veins of each bed; those of bed 1 are the drawn vessels."""
    ilm, nfl, gcl = surface["ILM"], surface["NFL_GCL"], surface["GCL_IPL"]
    ipl, inl, opl = surface["IPL_INL"], surface["INL_OPL"], surface["OPL_ONL"]
    of_bed = [
        (ilm, nfl, "nerve fibre layer (specification target C5)"),
        (
            nfl,
            0.5 * (ipl + inl),
            "ASSUMED from specification 2.2: ganglion cell layer, and down to the middle "
            "of the inner nuclear layer where the sheets become one at the zone",
        ),
        (
            gcl + 0.6 * (ipl - gcl),
            ipl + 0.45 * (inl - ipl),
            "the thickness of the intermediate bed (specification 2.2, target M1)",
        ),
        (
            ipl,
            opl,
            "ASSUMED from specification 2.2 (axis within 1 um of INL_OPL): inner nuclear "
            "and outer plexiform layer",
        ),
        (ilm, opl, "ASSUMED for vessels between beds: between ILM and OPL_ONL"),
    ]
    out = {f"capillaries of bed {bed}": of_bed[bed] for bed in range(5)}
    for bed in range(5):
        out[f"arteries and veins of bed {bed}"] = of_bed[bed]
    out["arteries and veins of bed 1"] = (
        ilm,
        inl,
        "drawn vessels: lower wall above INL_OPL (specification target H2)",
    )
    return out


def group_of(kind: np.ndarray, bed: np.ndarray) -> np.ndarray:
    """0 to 4 for the capillaries of a bed, 5 to 9 for the arteries and veins of a bed,
    -1 for none."""
    return np.where(kind == 3, bed, np.where(kind > 0, 5 + bed, -1))


def outside_layers(
    made: Any, t: tb.Tubes, plane: tb.Plane, grid: dict[str, np.ndarray]
) -> dict:
    surfaces, g = made.surfaces, made.grid
    names = [str(name) for name in grid["surfaces"]]
    # in mm of vessel, at the middle of every piece, weighted by its length over the field
    middle = 0.5 * (t.a_um + t.b_um)
    x = (
        g.centre_mm[0]
        - g.field_mm / 2
        + (middle[:, 0] / plane.fine_um - plane.margin) * plane.fine_um / 1e3
    )
    y = (
        g.centre_mm[1]
        + g.field_mm / 2
        - (middle[:, 1] / plane.fine_um - plane.margin) * plane.fine_um / 1e3
    )
    at = {name: np.asarray(surfaces.boundary(name, x, y), dtype=np.float64) for name in names}
    long = tb.length_in_field_um(t, plane) / 1e3
    z, r = middle[:, 2], t.radius_um
    layer = sum((z >= at[name]).astype(int) for name in names)
    group = group_of(t.kind, t.bed)
    out: dict[str, Any] = {"rules": {}, "mm_of_vessel": {}, "voxels": {}}
    for number, (name, (top, bottom, source)) in enumerate(bands(at).items()):
        some = group == number
        total = float(long[some].sum())
        entry = {
            "length_mm": round(total, 2),
            "by_layer_of_the_centre_mm": {
                tb.LAYER_NAMES[n]: round(float(long[some & (layer == n)].sum()), 3)
                for n in range(len(names) + 1)
                if (some & (layer == n)).any()
            },
            "centre_outside_mm": round(
                float(long[some & ((z < top) | (z > bottom))].sum()), 3
            ),
            "lumen_reaching_outside_mm": round(
                float(long[some & ((z - r < top) | (z + r > bottom))].sum()), 3
            ),
            "lumen_reaching_above_mm": round(float(long[some & (z - r < top)].sum()), 3),
            "lumen_reaching_below_mm": round(float(long[some & (z + r > bottom)].sum()), 3),
        }
        if name == "arteries and veins of bed 1":
            for border in ("GCL_IPL", "IPL_INL", "INL_OPL", "OPL_ONL"):
                entry[f"lower_wall_below_{border}_mm"] = round(
                    float(long[some & (z + r > at[border])].sum()), 3
                )
            wide = some & (2 * r >= 15.0)
            entry["of_15um_or_more_length_mm"] = round(float(long[wide].sum()), 2)
            entry["of_15um_or_more_lower_wall_below_GCL_IPL_mm"] = round(
                float(long[wide & (z + r > at["GCL_IPL"])].sum()), 3
            )
            entry["of_15um_or_more_lower_wall_below_INL_OPL_mm"] = round(
                float(long[wide & (z + r > at["INL_OPL"])].sum()), 3
            )
        out["rules"][name] = source
        out["mm_of_vessel"][name] = entry

    # in voxels of the model's grid, by the piece that has the voxel
    xx, yy = np.meshgrid(g.x_mm(), g.y_mm())
    on = {
        name: np.asarray(surfaces.boundary(name, xx, yy), dtype=np.float64) for name in names
    }
    centres = (
        float(grid["top_um"]) + float(grid["step_um"]) * (np.arange(len(grid["lumen"])) + 0.5)
    )[:, None, None]
    has = grid["lumen"] > 0
    group = group_of(grid["kind"].astype(np.int64), grid["bed"].astype(np.int64))
    cell_um3 = plane.pitch_um**2 * float(grid["step_um"])
    for number, (name, (top, bottom, _)) in enumerate(bands(on).items()):
        some = has & (group == number)
        beyond = some & ((centres < top[None]) | (centres >= bottom[None]))
        out["voxels"][name] = {
            "voxels_with_lumen": int(some.sum()),
            "by_layer_of_the_voxel": {
                tb.LAYER_NAMES[n]: int((some & (grid["layer"] == n)).sum())
                for n in range(len(names) + 1)
                if (some & (grid["layer"] == n)).any()
            },
            "voxels_outside": int(beyond.sum()),
            "voxels_above": int((some & (centres < top[None])).sum()),
            "voxels_below": int((some & (centres >= bottom[None])).sum()),
            "lumen_outside_mm3": float(grid["lumen"][beyond].sum(dtype=np.float64))
            * cell_um3
            * 1e-9,
        }
    return out


# ----------------------------------------------------------------------------
# 3. nodes nanometres apart
# ----------------------------------------------------------------------------
def close_nodes(nodes: pd.DataFrame, segments: pd.DataFrame) -> dict[str, Any]:
    place = nodes[["x", "y", "depth"]].to_numpy(dtype=np.float64)
    pairs = cKDTree(place).query_pairs(1e-3, output_type="ndarray")
    apart = np.linalg.norm(place[pairs[:, 0]] - place[pairs[:, 1]], axis=1) * 1e6
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    low, high = np.minimum(a, b), np.maximum(a, b)
    of_piece = np.isin(pairs[:, 0] * len(place) + pairs[:, 1], low * len(place) + high)
    long = np.linalg.norm(place[a] - place[b], axis=1) * 1e6
    out: dict[str, Any] = {"nodes": int(len(place)), "pieces": int(len(a))}
    for limit in (1.0, 10.0, 100.0, 1000.0):
        some = apart <= limit
        out[f"pairs_of_nodes_within_{limit:g}_nm"] = int(some.sum())
        out[f"of_them_the_two_ends_of_one_piece_{limit:g}_nm"] = int((some & of_piece).sum())
        out[f"pieces_no_longer_than_{limit:g}_nm"] = int((long <= limit).sum())
    out["nearest_two_nodes_nm"] = round(float(apart.min()), 3) if len(apart) else None
    out["shortest_piece_nm"] = round(float(long.min()), 3)
    out["pieces_of_length_0"] = int((long == 0).sum())
    return out


# ----------------------------------------------------------------------------
# 4. how often the wider piece had to be chosen
# ----------------------------------------------------------------------------
def ties(grid: dict[str, np.ndarray]) -> dict[str, Any]:
    has = grid["lumen"] > 0
    classes = grid["classes"][has].astype(np.int64)
    kinds = np.stack([(classes >> (5 * k)) & 31 for k in range(3)]) > 0
    beds = (
        np.stack(
            [
                ((classes >> b) | (classes >> (5 + b)) | (classes >> (10 + b))) & 1
                for b in range(5)
            ]
        )
        > 0
    )
    out: dict[str, Any] = {
        "voxels": int(has.size),
        "voxels_with_lumen": int(has.sum()),
        "claimed_by_several_pieces": int(grid["several"][has].sum()),
        "claimed_by_two_or_more_kinds": int((kinds.sum(axis=0) > 1).sum()),
        "claimed_by_two_or_more_beds": int((beds.sum(axis=0) > 1).sum()),
        "claimed_by_two_or_more_kinds_or_beds": int(((classes & (classes - 1)) != 0).sum()),
        "at_least_half_lumen": int((grid["lumen"] >= 0.5).sum()),
        "on_a_centre_line": int((grid["line"] >= 0).sum()),
        "on_a_centre_line_without_lumen": int(((grid["line"] >= 0) & ~has).sum()),
    }
    names = ("artery", "vein", "capillary")
    out["kinds_together"] = {
        f"{names[i]} and {names[j]}": int((kinds[i] & kinds[j]).sum())
        for i in range(3)
        for j in range(i + 1, 3)
    }
    out["beds_together"] = {
        f"bed {i} and bed {j}": int((beds[i] & beds[j]).sum())
        for i in range(5)
        for j in range(i + 1, 5)
    }
    holder = grid["kind"][has]
    out["kind_of_the_piece_that_has_a_voxel_of_two_kinds"] = {
        names[k - 1]: int(((kinds.sum(axis=0) > 1) & (holder == k)).sum()) for k in (1, 2, 3)
    }
    return out


def of_eye(prefix: str, preset: str) -> dict[str, Any]:
    start = time.time()
    made, nodes, segments = read(prefix, preset)
    t, plane = tb.of_scene(made)
    truth = tb.draw(t, plane)
    grid = tb.model_grid(truth, made)
    found: dict[str, Any] = {
        "network": prefix.rsplit("/", 1)[-1],
        "seed_of_the_eye": made.meta["seed"],
        "preset": preset,
        "pieces_of_the_scene": len(t.radius_um),
        "lumen_volume_in_field_mm3": tb.volume_um3(truth) * 1e-9,
        "lumens_through_each_other": through_each_other(t, plane),
        "outside_the_layers_of_the_bed": outside_layers(made, t, plane, grid),
        "nodes_close_together": close_nodes(nodes, segments),
        "the_wider_piece_has_the_voxel": {"model_grid": ties(grid)},
    }
    if made.grid.a_scans == tb.EXPERIMENT_A_SCANS:
        found["the_wider_piece_has_the_voxel"]["experiment_grid"] = ties(
            tb.experiment_grid(truth, made)
        )
    found["seconds"] = round(time.time() - start, 1)
    return found


if __name__ == "__main__":
    out, preset, prefixes = sys.argv[1], sys.argv[2], sys.argv[3:]
    result: dict[str, Any] = {
        "what": "Faults of depth in simulated prototype networks, counted and not mended. "
        "Made by truth/faults.py with truth/tubes.py; read through scene.legacy_network; "
        "the flow of these networks is not solved.",
        "rule_for_two_different_vessels": "Two pieces whose lumens hold a common point are "
        "counted as two vessels through each other unless they share a node or at most "
        f"max({LEAST_BETWEEN}, ceil(2 (r1 + r2) / {STEP_UM:g} um)) pieces lie between them "
        "along the graph. The threshold is an assumption of this count and was not varied.",
        "eyes": {},
    }
    for prefix in prefixes:
        found = of_eye(prefix, preset)
        result["eyes"][found["network"]] = found
        print(json.dumps(found, indent=1), flush=True)
        json.dump(result, open(out, "w"), indent=1)
