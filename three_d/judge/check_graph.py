"""Scratch (judge): what a simulated reference network holds in depth, and what the instrument's
depth cells keep of it. Purely simulated networks; nothing real is opened; nothing is written but
a small JSON file of numbers.

Usage: check_graph.py PREFIX PRESET OUT_JSON

1. Lengths and lumen volumes by bed: in space, in the plane, and what a level-tube raster keeps.
2. How steep the pieces of each bed are.
3. For the vessels between beds (bed 4): the depth cells that the raster fills against the cells
   that a true tube touches, under the centre of every fine pixel.
4. Voxels (depth cell x fine pixel) that lumens of two kinds claim.
5. How thick a bed is in depth within a small tile (is a bed a sheet?).
6. Drawn vessels (arteries, veins) whose lower wall lies below a layer border.
"""
import json
import sys
import time

import numpy as np
import pandas as pd

from vivarium_eye_vessels.octa import presets, raster, scene, surfaces

prefix, preset_name, out = sys.argv[1], sys.argv[2], sys.argv[3]
t0 = time.time()
found: dict = {"prefix": prefix.rsplit("/", 1)[-1], "preset": preset_name}

nodes = pd.read_parquet(prefix + "_nodes.parquet")
segments = pd.read_parquet(prefix + "_segments.parquet")
meta = json.load(open(prefix + ".json"))
layer_grid = dict(np.load(prefix + "_layers.npz"))
try:
    scene.check_network(nodes, segments, meta)
    surf = surfaces.from_layer_grid(layer_grid)
    found["read_as"] = "exchange format"
except Exception:
    nodes, segments, meta, surf = scene.legacy_network(nodes, segments, meta, layer_grid=layer_grid)
    found["read_as"] = "legacy network (scene.legacy_network)"
preset = presets.PRESETS[preset_name]
made = scene.build_scene(nodes, segments, meta, surf, preset)
grid, pieces = made.grid, made.pieces
FINE, DZ = grid.fine_um, raster.DZ_UM
side, margin = grid.side_px, grid.margin_px
found["grid"] = {"a_scans": grid.a_scans, "fine_um": FINE, "cells": grid.cells, "k_top": grid.k_top}

# pieces whose middle lies in the field
middle = (pieces.start + pieces.end) / 2.0
in_field = ((middle >= margin) & (middle < side - margin)).all(axis=1) & (pieces.drawn_um > raster.THINNEST_UM)
in_plane = np.hypot(*(pieces.end - pieces.start).T) * FINE  # um
descent = np.abs(pieces.depth_um[:, 1] - pieces.depth_um[:, 0])
in_space = np.hypot(in_plane, descent)
r = pieces.radius_um
slope = np.degrees(np.arctan2(descent, in_plane))
found["pieces_in_field"] = int(in_field.sum())

# 1 and 2 -----------------------------------------------------------------------------------
by_bed = {}
for label, chosen in [("all", in_field)] + [(f"bed_{b}", in_field & (pieces.bed == b)) for b in range(5)]:
    if not chosen.any():
        continue
    w = in_space[chosen]
    tube = float((np.pi * r[chosen] ** 2 * in_space[chosen]).sum())
    level = float((np.pi * r[chosen] ** 2 * in_plane[chosen]).sum())
    by_bed[label] = {
        "pieces": int(chosen.sum()),
        "length_in_space_mm": round(float(w.sum()) / 1000.0, 2),
        "length_in_plane_mm": round(float(in_plane[chosen].sum()) / 1000.0, 2),
        "lumen_volume_tubes_mm3": round(tube * 1e-9, 5),
        "level_tube_over_tube_volume": round(level / tube, 4),
        "length_share_steeper_than_30deg": round(float(w[slope[chosen] > 30].sum() / w.sum()), 4),
        "length_share_steeper_than_60deg": round(float(w[slope[chosen] > 60].sum() / w.sum()), 4),
        "length_share_steeper_than_80deg": round(float(w[slope[chosen] > 80].sum() / w.sum()), 4),
        "pieces_without_length_in_plane": int((in_plane[chosen] < 1e-3).sum()),
        "piece_length_in_space_um_median": round(float(np.median(w)), 2),
        "lumen_diameter_um_median": round(float(np.median(2 * r[chosen])), 2),
    }
found["by_bed"] = by_bed

# 3 ------------------------------------------------------------------------------------------
def tube_cells(k_piece: np.ndarray) -> tuple[set, float, set, float]:
    """For the given pieces: the (cell, fine pixel) pairs that the raster fills, and those that a
    true tube touches under the pixel centre, with the lumen height (um) summed over the pairs."""
    drawn_pairs: set = set()
    true_pairs: set = set()
    drawn_height = true_height = 0.0
    for n in k_piece:
        a, b = pieces.start[n], pieces.end[n]
        za, zb = pieces.depth_um[n]
        rad = float(pieces.drawn_um[n])
        reach = rad / FINE + 1.0
        c0, c1 = int(np.floor(min(a[0], b[0]) - reach)), int(np.ceil(max(a[0], b[0]) + reach))
        r0, r1 = int(np.floor(min(a[1], b[1]) - reach)), int(np.ceil(max(a[1], b[1]) + reach))
        cols = np.arange(max(c0, 0), min(c1, side))
        rows = np.arange(max(r0, 0), min(r1, side))
        if not len(cols) or not len(rows):
            continue
        qx, qy = np.meshgrid(cols + 0.5, rows + 0.5)
        qx, qy = qx.ravel(), qy.ravel()
        d = b - a
        sq = float(d @ d)
        # the raster's rule: nearest point of the piece in the plane, one chord there
        t = np.zeros_like(qx) if sq <= 1e-9 else np.clip(((qx - a[0]) * d[0] + (qy - a[1]) * d[1]) / sq, 0.0, 1.0)
        dist = np.hypot(qx - a[0] - t * d[0], qy - a[1] - t * d[1]) * FINE
        inside = dist < rad
        axis = za + t * (zb - za)
        half = np.sqrt(np.maximum(rad * rad - dist * dist, 0.0))
        for q in np.flatnonzero(inside):
            lo, hi = axis[q] - half[q], axis[q] + half[q]
            for k in range(int(np.floor(lo / DZ)), int(np.floor(hi / DZ)) + 1):
                drawn_pairs.add((k, int(rows[q // len(cols)]) * side + int(cols[q % len(cols)])))
            drawn_height += hi - lo
        # the true tube (a capsule about the axis in space), under each pixel centre: by samples in depth
        zs = np.arange(min(za, zb) - rad - 0.25, max(za, zb) + rad + 0.5, 0.5)
        p = np.stack([np.repeat(qx * FINE, len(zs)), np.repeat(qy * FINE, len(zs)), np.tile(zs, len(qx))], axis=1)
        a3 = np.array([a[0] * FINE, a[1] * FINE, za])
        b3 = np.array([b[0] * FINE, b[1] * FINE, zb])
        d3 = b3 - a3
        tt = np.clip(((p - a3) @ d3) / max(float(d3 @ d3), 1e-12), 0.0, 1.0)
        near = np.linalg.norm(p - a3 - tt[:, None] * d3, axis=1) < rad
        near = near.reshape(len(qx), len(zs))
        for q in np.flatnonzero(near.any(axis=1)):
            inside_z = zs[near[q]]
            true_height += 0.5 * len(inside_z)
            pixel = int(rows[q // len(cols)]) * side + int(cols[q % len(cols)])
            for k in np.unique(np.floor(inside_z / DZ).astype(int)):
                true_pairs.add((int(k), pixel))
    return drawn_pairs, drawn_height, true_pairs, true_height


rng = np.random.default_rng(7)
between = np.flatnonzero(in_field & (pieces.bed == 4))
sample4 = np.sort(rng.choice(between, min(len(between), 6000), replace=False)) if len(between) else between
cells_check = {}
for label, chosen in (("bed_4_between_beds", sample4),):
    if not len(chosen):
        continue
    dp, dh, tp, th = tube_cells(chosen)
    cells_check[label] = {
        "pieces_checked": int(len(chosen)),
        "of_pieces_in_field": int(len(between)),
        "voxels_a_true_tube_touches": len(tp),
        "voxels_the_raster_fills": len(dp),
        "share_of_true_voxels_that_the_raster_fills": round(len(tp & dp) / max(1, len(tp)), 4),
        "share_of_raster_voxels_outside_the_true_tube": round(len(dp - tp) / max(1, len(dp)), 4),
        "lumen_height_raster_over_true": round(dh / max(th, 1e-9), 4),
    }
for b in (1, 3):
    some = np.flatnonzero(in_field & (pieces.bed == b))
    some = np.sort(rng.choice(some, min(len(some), 3000), replace=False))
    dp, dh, tp, th = tube_cells(some)
    cells_check[f"bed_{b}_sample"] = {
        "pieces_checked": int(len(some)),
        "share_of_true_voxels_that_the_raster_fills": round(len(tp & dp) / max(1, len(tp)), 4),
        "share_of_raster_voxels_outside_the_true_tube": round(len(dp - tp) / max(1, len(dp)), 4),
        "lumen_height_raster_over_true": round(dh / max(th, 1e-9), 4),
    }
found["cells_against_true_tubes"] = cells_check
found["seconds_after_tubes"] = round(time.time() - t0, 1)

# 4 ------------------------------------------------------------------------------------------
drawable = pieces.drawn_um > raster.THINNEST_UM
covers = {}
for kind, name in ((1, "artery"), (2, "vein"), (3, "capillary")):
    chosen = np.flatnonzero(drawable & (pieces.kind == kind))
    made_k = raster.occupancy(
        pieces.start[chosen], pieces.end[chosen], pieces.depth_um[chosen], pieces.drawn_um[chosen],
        grid.shape, FINE, grid.k_top, grid.cells,
    )
    covers[name] = made_k.cover[:, margin:-margin, margin:-margin] > 0
    del made_k
any_lumen = covers["artery"] | covers["vein"] | covers["capillary"]
total = int(any_lumen.sum())
both = {
    "artery_and_vein": int((covers["artery"] & covers["vein"]).sum()),
    "artery_and_capillary": int((covers["artery"] & covers["capillary"]).sum()),
    "vein_and_capillary": int((covers["vein"] & covers["capillary"]).sum()),
}
found["voxels_claimed_by_two_kinds"] = {
    "voxels_with_lumen_cell_x_fine_pixel": total,
    **both,
    "share_of_lumen_voxels_with_two_kinds": round(
        float(((covers["artery"].astype(np.int8) + covers["vein"] + covers["capillary"]) >= 2).sum()) / total, 5
    ),
    "share_of_capillary_voxels_inside_a_wide_lumen": round(
        float((covers["capillary"] & (covers["artery"] | covers["vein"])).sum()) / max(1, int(covers["capillary"].sum())), 5
    ),
}
# en face overlap in the plane against overlap in depth: columns (fine pixels) where an artery and a vein both have lumen
col_av = covers["artery"].any(axis=0) & covers["vein"].any(axis=0)
found["columns_with_artery_and_vein"] = {
    "fine_pixels": int(col_av.sum()),
    "of_them_with_a_shared_cell": int((covers["artery"] & covers["vein"]).any(axis=0)[col_av].sum()),
}
del covers, any_lumen

# 5 ------------------------------------------------------------------------------------------
sheet = {}
tile = 100.0 / FINE  # 100 um tiles
for b in range(4):
    some = np.flatnonzero(in_field & (pieces.bed == b) & (pieces.kind == 3))
    if len(some) < 200:
        continue
    mid = middle[some]
    z = pieces.depth_um[some].mean(axis=1)
    key = (np.floor(mid[:, 0] / tile).astype(int) * 10000 + np.floor(mid[:, 1] / tile).astype(int))
    order = np.argsort(key)
    key, z_sorted, w = key[order], z[order], in_space[some][order]
    starts = np.flatnonzero(np.r_[True, key[1:] != key[:-1]])
    ends = np.r_[starts[1:], len(key)]
    spreads, ranges = [], []
    for s, e in zip(starts, ends):
        if e - s >= 8:
            zz = z_sorted[s:e]
            spreads.append(float(zz.std()))
            ranges.append(float(np.percentile(zz, 95) - np.percentile(zz, 5)))
    sheet[f"bed_{b}"] = {
        "tiles_of_100um": len(spreads),
        "sd_of_axis_depth_within_a_tile_um_median": round(float(np.median(spreads)), 2),
        "range_5_to_95_within_a_tile_um_median": round(float(np.median(ranges)), 2),
        "axis_depth_um_median_over_field": round(float(np.median(z)), 1),
    }
found["is_a_bed_a_sheet"] = sheet

# 6 ------------------------------------------------------------------------------------------
x_mm = grid.centre_mm[0] - grid.field_mm / 2.0 + (middle[:, 0] - margin) * FINE / 1000.0
y_mm = grid.centre_mm[1] + grid.field_mm / 2.0 - (middle[:, 1] - margin) * FINE / 1000.0
walls = {}
wide = np.flatnonzero(in_field & (pieces.kind != 3) & (pieces.bed == 1) & (2 * r >= 15.0))
if len(wide):
    lower = pieces.depth_um[wide].max(axis=1) + r[wide]
    w = in_space[wide]
    walls["wide_pieces_15um_or_more"] = int(len(wide))
    for name in ("GCL_IPL", "IPL_INL", "INL_OPL", "OPL_ONL"):
        try:
            border = np.asarray(surf.boundary(name, x_mm[wide], y_mm[wide]), dtype=float)
        except Exception as error:
            walls[name] = f"no surface: {type(error).__name__}"
            continue
        below = lower > border
        walls[f"length_share_with_lower_wall_below_{name}"] = round(float(w[below].sum() / w.sum()), 4)
    walls["upper_wall_above_ILM_length_share"] = round(
        float(w[(pieces.depth_um[wide].min(axis=1) - r[wide]) < 0].sum() / w.sum()), 4
    )
found["walls_of_wide_vessels"] = walls
found["seconds"] = round(time.time() - t0, 1)
json.dump(found, open(out, "w"), indent=1)
print(json.dumps(found, indent=1))
