"""Scratch prototype: what a label for every voxel, and a per-cell export of the flow signal, cost.

Usage: voxel_truth.py PREFIX PRESET OUT_JSON [SEED]

Reads a purely simulated network, builds a scene with the instrument's own code (read only)
and measures, in memory:

1. the lumen share of every (depth cell, A-scan) as the scene holds it today (public code);
2. the piece that owns every (depth cell, fine pixel), by the raster's own pairs of piece and
   pixel (raster._covered, private) with the depth rule of raster.occupancy, and from it the
   kind, the bed and the calibre of every voxel; and the true share of the voxel's volume
   that is lumen (the height of lumen in the cell, which the raster computes for the looks
   and does not keep);
3. the flow signal of every cell and A-scan with its speckle, before the maximum over the
   cells of a slab (the loop of acquire.project with its public steps), held against
   acquire.project;
4. the layer of every voxel from the surfaces.

Nothing is written but a small JSON file of numbers. Sizes of compressed arrays are measured
in memory (numpy.savez_compressed into a buffer).
"""
import io
import json
import resource
import sys
import time

import numpy as np
import pandas as pd

from vivarium_eye_vessels.octa import acquire, presets, randomise, raster, scene, surfaces

prefix, preset_name, out = sys.argv[1], sys.argv[2], sys.argv[3]
seed = int(sys.argv[4]) if len(sys.argv) > 4 else 1
with_scan = not (len(sys.argv) > 5 and sys.argv[5] == "noscan")  # "noscan": the labels alone, no acquisition
found: dict = {"prefix": prefix.rsplit("/", 1)[-1], "preset": preset_name, "seed": seed, "with_scan": with_scan}


def clock() -> tuple[float, float]:
    return time.time(), time.process_time()


def since(start: tuple[float, float]) -> dict:
    return {"wall": round(time.time() - start[0], 2), "cpu": round(time.process_time() - start[1], 2)}


def packed(**arrays: np.ndarray) -> int:
    buffer = io.BytesIO()
    np.savez_compressed(buffer, **arrays)
    return int(buffer.getbuffer().nbytes)


def peak_mb() -> float:
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1)


nodes = pd.read_parquet(prefix + "_nodes.parquet")
segments = pd.read_parquet(prefix + "_segments.parquet")
meta = json.load(open(prefix + ".json"))
layer_grid = dict(np.load(prefix + "_layers.npz"))
preset = presets.PRESETS[preset_name]
try:
    scene.check_network(nodes, segments, meta)
    surf = surfaces.from_layer_grid(layer_grid)
except Exception:
    nodes, segments, meta, surf = scene.legacy_network(nodes, segments, meta, layer_grid=layer_grid)

start = clock()
made = scene.build_scene(nodes, segments, meta, surf, preset)
found["scene_s"] = since(start)
grid, pieces = made.grid, made.pieces
A, side, margin, f = grid.a_scans, grid.side_px, grid.margin_px, scene.FINE_PER_A_SCAN
occupied = np.flatnonzero(made.occupied)
cells = grid.k_top + occupied
K, k0 = len(cells), int(cells[0])
assert (np.diff(cells) == 1).all(), "the cells with lumen are one run"
found["grid"] = {"a_scans": A, "cells": grid.cells, "cells_with_lumen": K, "first": k0, "pitch_um": grid.pitch_um}
voxel_um3 = grid.pitch_um * grid.pitch_um * raster.DZ_UM

# ---------------------------------------------------------------------------------------------
# 1. the lumen share of every cell and A-scan, as the scene holds it (public code only)
# ---------------------------------------------------------------------------------------------
start = clock()
share = np.zeros((K, A, A), dtype=np.uint8)
fine_sum = 0.0
for n, k in enumerate(cells):
    cover = made.cell(int(k)).cover
    share[n] = np.rint(grid.blocks(cover)).astype(np.uint8)  # 255 = the whole pixel over lumen
    fine_sum += float(cover[margin:-margin, margin:-margin].sum(dtype=np.float64)) / raster.COVER_FULL
found["lumen_share_volume"] = {
    "seconds": since(start),
    "shape": [K, A, A],
    "bytes_raw_uint8": int(share.nbytes),
    "bytes_compressed": packed(lumen_share=share),
    "voxels_with_any_lumen": int((share > 0).sum()),
    "share_of_voxels_with_any_lumen": round(float((share > 0).mean()), 4),
    "voxels_at_least_half_lumen": int((share >= 128).sum()),
}
# what the cover of the cells adds up to if it is read as a share of the voxel's volume
cover_volume_um3 = fine_sum * grid.fine_um * grid.fine_um * raster.DZ_UM

# ---------------------------------------------------------------------------------------------
# 2. the owner of every fine voxel, and the true share of its volume that is lumen
# ---------------------------------------------------------------------------------------------
start = clock()
plane = side * side
drawable = np.flatnonzero(pieces.drawn_um > raster.THINNEST_UM)
p_start, p_end = pieces.start[drawable], pieces.end[drawable]
p_depth, p_radius = pieces.depth_um[drawable], pieces.drawn_um[drawable]
# the widest piece has a voxel that several claim; among equals the one that stands first
by_standing = np.lexsort((-np.arange(len(drawable)), p_radius))
standing = np.empty(len(drawable), dtype=np.int32)
standing[by_standing] = np.arange(len(drawable), dtype=np.int32)
best = np.full(K * plane, -1, dtype=np.int32)
fraction = np.zeros(K * plane, dtype=np.float32)  # share of the fine voxel's volume that is lumen
pairs = 0
for piece, pixel, cover, t, distance in raster._covered(p_start, p_end, p_radius / grid.fine_um, grid.shape):
    written = np.round(cover * 255.0) > 0  # the pairs that raster.occupancy writes a cover for
    piece, pixel, cover, t, distance = (a[written] for a in (piece, pixel, cover, t, distance))
    if not len(piece):
        continue
    axis = p_depth[piece, 0] + t * (p_depth[piece, 1] - p_depth[piece, 0])
    off_um = distance * grid.fine_um
    half = np.sqrt(np.maximum(p_radius[piece] ** 2 - off_um * off_um, 0.0))
    low, high = axis - half, axis + half
    cell_low = np.floor(low / raster.DZ_UM).astype(np.intp)
    cell_high = np.floor(high / raster.DZ_UM).astype(np.intp)
    for deeper in range(int((cell_high - cell_low).max()) + 1):
        some = np.flatnonzero(cell_high - cell_low >= deeper)
        cell = cell_low[some] + deeper
        inside = (cell >= k0) & (cell < k0 + K)
        some, cell = some[inside], cell[inside]
        index = (cell - k0) * plane + pixel[some]
        np.maximum.at(best, index, standing[piece[some]])
        top = raster.DZ_UM * cell
        height = np.clip(np.minimum(high[some], top + raster.DZ_UM) - np.maximum(low[some], top), 0.0, raster.DZ_UM)
        np.maximum.at(fraction, index, (cover[some] * height / raster.DZ_UM).astype(np.float32))
        pairs += len(some)
found["owner_on_fine_grid"] = {"seconds": since(start), "pairs_of_piece_and_fine_voxel": int(pairs), "peak_mb": peak_mb()}

# the same on the voxels of the A-scans: the widest piece that touches the voxel
start = clock()
best = best.reshape(K, side, side)[:, margin:-margin, margin:-margin]
fraction = fraction.reshape(K, side, side)[:, margin:-margin, margin:-margin]
owner_standing = best.reshape(K, A, f, A, f).max(axis=(2, 4))
true_share = fraction.reshape(K, A, f, A, f).mean(axis=(2, 4), dtype=np.float64)
true_volume_um3 = float(fraction.sum(dtype=np.float64)) * grid.fine_um * grid.fine_um * raster.DZ_UM
has = owner_standing >= 0
of_drawable = np.where(has, by_standing[np.maximum(owner_standing, 0)], -1)  # index among the drawable pieces
piece_of_scene = np.where(has, drawable[np.maximum(of_drawable, 0)], -1)
row_of_table = np.where(has, pieces.row[np.maximum(piece_of_scene, 0)], -1).astype(np.int32)
kind = np.where(has, pieces.kind[np.maximum(piece_of_scene, 0)], 0).astype(np.uint8)
bed = np.where(has, pieces.bed[np.maximum(piece_of_scene, 0)] + 1, 0).astype(np.uint8)  # 0 none, 1..5
calibre = np.where(has, np.rint(20.0 * pieces.radius_um[np.maximum(piece_of_scene, 0)]), 0).astype(np.uint16)  # 0.1 um
true_share_u8 = np.rint(255.0 * np.clip(true_share, 0.0, 1.0)).astype(np.uint8)
found["label_volume"] = {
    "seconds_to_reduce_and_look_up": since(start),
    "shape": [K, A, A],
    "voxels": int(K * A * A),
    "voxels_with_an_owner": int(has.sum()),
    "agree_with_lumen_share": float(((share > 0) == has).mean()),
    "owner_without_share": int((has & (share == 0)).sum()),
    "share_without_owner": int((~has & (share > 0)).sum()),
    "voxels_by_kind": {str(k): int((kind == k).sum()) for k in (1, 2, 3)},
    "voxels_by_bed": {str(b - 1): int((bed == b).sum()) for b in (1, 2, 3, 4, 5)},
    "pieces_that_own_a_voxel": int(len(np.unique(row_of_table[has]))),
    "bytes_raw": {
        "piece_int32": int(row_of_table.nbytes),
        "kind_uint8": int(kind.nbytes),
        "bed_uint8": int(bed.nbytes),
        "calibre_uint16": int(calibre.nbytes),
        "volume_share_uint8": int(true_share_u8.nbytes),
    },
    "bytes_compressed": {
        "piece_int32": packed(piece=row_of_table),
        "kind_uint8": packed(kind=kind),
        "bed_uint8": packed(bed=bed),
        "calibre_uint16": packed(calibre=calibre),
        "volume_share_uint8": packed(volume_share=true_share_u8),
        "all_five_and_lumen_share": packed(
            piece=row_of_table, kind=kind, bed=bed, calibre=calibre, volume_share=true_share_u8, lumen_share=share
        ),
    },
}
# the lumen volume three ways: tubes of the pieces whose middle lies in the field, the cover of
# the cells read as a share of volume, and the height of lumen in every cell
middle = (pieces.start + pieces.end) / 2.0
in_field = ((middle >= margin) & (middle < side - margin)).all(axis=1) & (pieces.drawn_um > raster.THINNEST_UM)
length_um = np.sqrt(
    (((pieces.end - pieces.start) * grid.fine_um) ** 2).sum(axis=1) + (pieces.depth_um[:, 1] - pieces.depth_um[:, 0]) ** 2
)
tubes_um3 = float((np.pi * pieces.drawn_um[in_field] ** 2 * length_um[in_field]).sum())
field_um3 = (grid.field_mm * 1000.0) ** 2
found["lumen_volume"] = {
    "tubes_pi_r2_l_mm3": tubes_um3 / 1e9,
    "cover_of_cells_read_as_volume_mm3": cover_volume_um3 / 1e9,
    "height_of_lumen_in_cells_mm3": true_volume_um3 / 1e9,
    "cover_over_tubes": round(cover_volume_um3 / tubes_um3, 3),
    "height_over_tubes": round(true_volume_um3 / tubes_um3, 3),
    "tubes_as_um_of_blood_per_place": round(tubes_um3 / field_um3, 3),
    "length_of_pieces_in_field_mm": round(float(length_um[in_field].sum()) / 1000.0, 1),
}
del best, fraction, owner_standing, true_share, of_drawable, piece_of_scene

# the cover of each kind with public code only: raster.occupancy once for each kind
start = clock()
by_kind = np.zeros((3, K, A, A), dtype=np.uint8)
for number, code in enumerate((1, 2, 3)):
    chosen = np.flatnonzero((pieces.kind == code) & (pieces.drawn_um > raster.THINNEST_UM))
    drawn = raster.occupancy(
        pieces.start[chosen], pieces.end[chosen], pieces.depth_um[chosen], pieces.drawn_um[chosen],
        grid.shape, grid.fine_um, k0, K,
    )
    by_kind[number] = np.rint(grid.blocks(drawn.cover)).astype(np.uint8)
    del drawn
found["cover_by_kind_public_code"] = {
    "seconds": since(start),
    "bytes_raw": int(by_kind.nbytes),
    "bytes_compressed": packed(by_kind=by_kind),
    "largest_of_the_three_is_the_lumen_share": float((by_kind.max(axis=0) == share).mean()),
    "voxels_with_two_kinds": int(((by_kind > 0).sum(axis=0) >= 2).sum()),
    "peak_mb": peak_mb(),
}
del by_kind

# ---------------------------------------------------------------------------------------------
# 3. the flow signal of every cell and A-scan, with its speckle, before the maximum over a slab
# ---------------------------------------------------------------------------------------------
kind_of_scan = randomise.Acquisition(motion=0.0)
beam = acquire.beam_um(preset, kind_of_scan)
speckle_cv = preset.speckle_cv * kind_of_scan.speckle
unit = presets.plateau_gain(preset, kind_of_scan.speckle)
per_volume = []
start_all = clock()
for volume in range(preset.volumes if with_scan else 0):
    start = clock()
    sampled = acquire.cells_at_a_scans(made, beam, volume)
    under_beam_s = since(start)
    start = clock()
    flow = np.zeros((len(sampled.cells), A, A), dtype=np.float32)
    blood_above = np.zeros((A, A))
    for n, k in enumerate(sampled.cells):
        with np.errstate(under="ignore"):
            under = sampled.lumen[n].astype(np.float64)
            of_lumen = sampled.looks[n]
            are_seen = acquire.looks_seen(under, of_lumen, blood_above, preset.looks_max)
            blood_above += under * of_lumen
            normals = acquire.speckle_normals(
                seed, "speckle", volume, int(k), (A, A), preset.speckle_corr, preset.speckle_depth_um
            )
            value = sampled.signal[n].astype(np.float64) * acquire.largest_look(
                normals, are_seen, speckle_cv, preset.look_law, preset.speckle_pairs
            )
            flow[n] = np.where(are_seen > 0, value, 0.0)
    per_cell_s = since(start)
    start = clock()
    slab = "retina" if "retina" in made.slabs else "all"
    projected = acquire.project(made, sampled, seed, volume, speckle_cv, [slab])
    project_one_slab_s = since(start)
    start = clock()
    acquire.project(made, sampled, seed, volume, speckle_cv, list(made.slabs))
    project_all_slabs_s = since(start)
    inside = np.stack([made.slabs[slab].holds(int(k)) for k in sampled.cells])
    largest = np.where(inside, flow, 0.0).max(axis=0)
    per_volume.append(
        {
            "cells_under_the_beam_s": under_beam_s,
            "per_cell_loop_s": per_cell_s,
            "project_one_slab_s": project_one_slab_s,
            "project_all_slabs_s": project_all_slabs_s,
            "slab_checked": slab,
            "largest_difference_from_project": float(np.abs(largest - projected.flow[slab]).max()),
            "largest_value": float(projected.flow[slab].max()),
        }
    )
    if volume == 0:
        merged_flow = flow / preset.volumes
        clean = sampled.signal / preset.volumes
    else:
        merged_flow += flow / preset.volumes
        clean = clean + sampled.signal / preset.volumes
if not with_scan:
    merged_flow = np.zeros((1, 1, 1), dtype=np.float32)
    clean = np.zeros((1, 1, 1), dtype=np.float32)
in_v = merged_flow / unit
as_bytes = np.rint(255.0 * np.clip(in_v / 1.5, 0.0, 1.0)).astype(np.uint8)  # 0 to 1.5 V in 256 steps
found["flow_volume"] = {
    "volumes_of_the_device": preset.volumes,
    "per_volume": per_volume,
    "seconds_all": since(start_all),
    "shape": list(merged_flow.shape),
    "unit_v": float(unit),
    "share_of_voxels_with_flow": round(float((merged_flow > 0).mean()), 4),
    "bytes_raw_float32": int(merged_flow.nbytes),
    "bytes_compressed": {
        "flow_float32": packed(flow=merged_flow),
        "flow_float16": packed(flow=merged_flow.astype(np.float16)),
        "flow_uint8_0_to_1p5_v": packed(flow=as_bytes),
        "clean_signal_float32": packed(clean=clean.astype(np.float32)),
        "clean_signal_uint8": packed(clean=np.rint(255.0 * np.clip(clean, 0.0, 1.0)).astype(np.uint8)),
    },
    "peak_mb": peak_mb(),
}

# ---------------------------------------------------------------------------------------------
# 4. the layer of every voxel, from the surfaces at the A-scans
# ---------------------------------------------------------------------------------------------
start = clock()
x, y = np.meshgrid(grid.x_mm(), grid.y_mm())
depths, names = [], []
for name in ("ILM", "NFL_GCL", "GCL_IPL", "IPL_INL", "INL_OPL", "OPL_ONL", "HFL_ONL", "ELM", "EZ", "RPE", "BM"):
    try:
        depths.append(surf.boundary(name, x, y))
        names.append(name)
    except Exception:
        pass
centres = grid.cell_centres_um
layer = np.zeros((grid.cells, A, A), dtype=np.uint8)
for depth in depths:
    layer += (centres[:, None, None] >= depth[None, :, :]).astype(np.uint8)
found["layer_volume"] = {
    "seconds": since(start),
    "surfaces": names,
    "shape": list(layer.shape),
    "bytes_raw_uint8": int(layer.nbytes),
    "bytes_compressed": packed(layer=layer),
    "surfaces_at_a_scans_float32_bytes": int(len(names) * A * A * 4),
}
found["peak_mb_end"] = peak_mb()
found["voxel_um"] = [grid.pitch_um, grid.pitch_um, raster.DZ_UM]
json.dump(found, open(out, "w"), indent=1)
print(json.dumps(found, indent=1))
