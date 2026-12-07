"""Scratch probe for the 3D design (folder design_u). Purely simulated data; nothing real is opened.

Usage: probe_volume.py PREFIX PRESET OUT_JSON [SEED]

It reads one simulated network, builds a scene with the instrument's own code (read only) and
measures, in memory:

M1  whether a volume that is merged cell by cell and then projected gives the picture that the
    chain makes today (it projects each volume first and merges the projections);
M3  how far a plain threshold of the volume goes against the true lumen, on the bare cells and
    on a volume with an assumed axial blur and assumed tails;
M2  how much longer than wide a vessel looks in such a volume on a device's depth grid, by a
    stand-in for the elliptical quotient of Kuhlmann et al. 2022 (their mean 2.46, median 2.24);
M4  how often a device's slab rule (three slabs cut from the layer surfaces) names the true bed;
M6  how much of the deeper beds lies under a wide vessel, where a tail falls.

The label of every voxel is made as the scope reader's prototype made it (raster._covered, a
private generator of the raster). The axial blur, the tails and their decay are ASSUMPTIONS of
this probe; they are not in the instrument. Nothing is written but a small JSON file.
"""
import json
import math
import resource
import sys
import time

import numpy as np
import pandas as pd
from scipy import ndimage

from vivarium_eye_vessels.octa import acquire, presets, randomise, raster, scene, surfaces

prefix, preset_name, out = sys.argv[1], sys.argv[2], sys.argv[3]
seed = int(sys.argv[4]) if len(sys.argv) > 4 else 1
found: dict = {"prefix": prefix.rsplit("/", 1)[-1], "preset": preset_name, "seed": seed}
t_start = time.time()


def peak_mb() -> float:
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1)


def dice(a: np.ndarray, b: np.ndarray) -> float:
    both = float((a & b).sum())
    return 2.0 * both / max(1.0, float(a.sum()) + float(b.sum()))


def best_threshold_dice(volume: np.ndarray, truth: np.ndarray, inside: np.ndarray) -> dict:
    """The best Dice of volume > t against truth over a grid of thresholds, inside a region."""
    values = volume[inside]
    target = truth[inside]
    positive = values[values > 0]
    if not len(positive):
        return {"dice": 0.0}
    grid = np.unique(np.quantile(positive, np.linspace(0.0, 0.995, 120)))
    order = np.argsort(values)
    sorted_values = values[order]
    cum_true = np.concatenate([[0.0], np.cumsum(target[order].astype(np.float64))])
    total_true = cum_true[-1]
    best = {"dice": -1.0}
    for t in grid:
        at = np.searchsorted(sorted_values, t, side="right")  # values > t are from `at` on
        marked = len(values) - at
        hit = total_true - cum_true[at]
        d = 2.0 * hit / max(1.0, marked + total_true)
        if d > best["dice"]:
            best = {
                "dice": round(float(d), 4),
                "threshold": float(t),
                "marked_share": round(marked / len(values), 4),
                "precision": round(float(hit / max(1, marked)), 4),
                "recall": round(float(hit / max(1.0, total_true)), 4),
            }
    best["truth_share"] = round(float(total_true / len(values)), 4)
    return best


# ------------------------------------------------------------------------------------------
# the scene
# ------------------------------------------------------------------------------------------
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
made = scene.build_scene(nodes, segments, meta, surf, preset)
grid, pieces = made.grid, made.pieces
A, side, margin, f = grid.a_scans, grid.side_px, grid.margin_px, scene.FINE_PER_A_SCAN
occupied = np.flatnonzero(made.occupied)
cells = grid.k_top + occupied
K, k0 = len(cells), int(cells[0])
assert (np.diff(cells) == 1).all()
DZ = raster.DZ_UM
found["grid"] = {
    "a_scans": A,
    "pitch_um": grid.pitch_um,
    "cells_of_scene": grid.cells,
    "k_top": grid.k_top,
    "cells_with_lumen": K,
    "first_cell_with_lumen": k0,
    "volumes_of_preset": preset.volumes,
    "smooth_px": preset.smooth_px,
    "tail_weight": preset.tail_weight,
    "looks_max": preset.looks_max,
    "speckle_cv": preset.speckle_cv,
}

# ------------------------------------------------------------------------------------------
# the label of every voxel (as the scope reader's prototype): lumen share, owner piece
# ------------------------------------------------------------------------------------------
share = np.zeros((K, A, A), dtype=np.float32)
for n, k in enumerate(cells):
    share[n] = grid.blocks(made.cell(int(k)).cover) / raster.COVER_FULL
plane = side * side
drawable = np.flatnonzero(pieces.drawn_um > raster.THINNEST_UM)
p_start, p_end = pieces.start[drawable], pieces.end[drawable]
p_depth, p_radius = pieces.depth_um[drawable], pieces.drawn_um[drawable]
by_standing = np.lexsort((-np.arange(len(drawable)), p_radius))
standing = np.empty(len(drawable), dtype=np.int32)
standing[by_standing] = np.arange(len(drawable), dtype=np.int32)
best = np.full(K * plane, -1, dtype=np.int32)
for piece, pixel, cover, t, distance in raster._covered(p_start, p_end, p_radius / grid.fine_um, grid.shape):
    written = np.round(cover * 255.0) > 0
    piece, pixel, cover, t, distance = (a[written] for a in (piece, pixel, cover, t, distance))
    if not len(piece):
        continue
    axis = p_depth[piece, 0] + t * (p_depth[piece, 1] - p_depth[piece, 0])
    off_um = distance * grid.fine_um
    half = np.sqrt(np.maximum(p_radius[piece] ** 2 - off_um * off_um, 0.0))
    cell_low = np.floor((axis - half) / DZ).astype(np.intp)
    cell_high = np.floor((axis + half) / DZ).astype(np.intp)
    for deeper in range(int((cell_high - cell_low).max()) + 1):
        some = np.flatnonzero(cell_high - cell_low >= deeper)
        cell = cell_low[some] + deeper
        inside = (cell >= k0) & (cell < k0 + K)
        some, cell = some[inside], cell[inside]
        np.maximum.at(best, (cell - k0) * plane + pixel[some], standing[piece[some]])
best = best.reshape(K, side, side)[:, margin:-margin, margin:-margin]
owner_standing = best.reshape(K, A, f, A, f).max(axis=(2, 4))
del best
has = owner_standing >= 0
of_scene = drawable[by_standing[np.maximum(owner_standing, 0)]]
kind = np.where(has, pieces.kind[of_scene], 0).astype(np.int8)
bed = np.where(has, pieces.bed[of_scene], -1).astype(np.int8)
calibre = np.where(has, 2.0 * pieces.radius_um[of_scene], 0.0).astype(np.float32)  # lumen diameter, um
del owner_standing, of_scene
found["labels"] = {
    "voxels": int(K * A * A),
    "voxels_touching_lumen": int(has.sum()),
    "voxels_half_lumen_or_more": int((share >= 0.5).sum()),
    "by_bed": {str(b): int((bed == b).sum()) for b in range(5)},
    "by_kind": {str(c): int((kind == c).sum()) for c in (1, 2, 3)},
    "seconds_so_far": round(time.time() - t_start, 1),
}

# ------------------------------------------------------------------------------------------
# the flow signal of every cell and A-scan with its speckle, for each volume of the scan
# ------------------------------------------------------------------------------------------
quiet = randomise.Acquisition(motion=0.0)
beam = acquire.beam_um(preset, quiet)
speckle_cv = preset.speckle_cv * quiet.speckle
unit = presets.plateau_gain(preset, quiet.speckle)
flows, cleans = [], []
check = {}
for volume in range(preset.volumes):
    sampled = acquire.cells_at_a_scans(made, beam, volume)
    flow = np.zeros((K, A, A), dtype=np.float32)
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
    flows.append(flow)
    cleans.append(np.array(sampled.signal, dtype=np.float32))
    if volume == 0:
        projected = acquire.project(made, sampled, seed, 0, speckle_cv, ["all"])
        inside_all = np.stack([made.slabs["all"].holds(int(k)) for k in sampled.cells])
        check["largest_difference_from_project_volume_0_slab_all"] = float(
            np.abs(np.where(inside_all, flow, 0.0).max(axis=0) - projected.flow["all"]).max()
        )
found["flow_check"] = check
found["unit_v"] = float(unit)
merged_cells = sum(flows) / len(flows)  # a volume merged cell by cell (what a device's volume would be)
clean_cells = sum(cleans) / len(cleans)

# ------------------------------------------------------------------------------------------
# M1: projecting the merged volume against merging the projections (today's chain)
# ------------------------------------------------------------------------------------------
m1 = {}
for name in made.slabs:
    inside = np.stack([made.slabs[name].holds(int(k)) for k in cells])
    chain = sum(np.where(inside, flow, 0.0).max(axis=0) for flow in flows) / len(flows)
    of_volume = np.where(inside, merged_cells, 0.0).max(axis=0)
    chain_s = ndimage.gaussian_filter(chain.astype(np.float64), preset.smooth_px, mode="nearest")
    volume_s = ndimage.gaussian_filter(of_volume.astype(np.float64), preset.smooth_px, mode="nearest")
    widest = np.where(inside, calibre, 0.0).max(axis=0)
    covered = np.where(inside, share, 0.0).max(axis=0)
    classes = {
        "wide_vessels_20um_or_more": widest >= 20.0,
        "capillaries_only_at_least_half_covered": (widest > 0) & (widest < 10.0) & (covered >= 0.5),
        "any_lumen": widest > 0,
    }
    row = {}
    for label, where in classes.items():
        if where.sum() < 50:
            continue
        row[label] = {
            "pixels": int(where.sum()),
            "chain_mean_v": round(float(chain_s[where].mean() / unit), 4),
            "volume_mean_v": round(float(volume_s[where].mean() / unit), 4),
            "volume_over_chain": round(float(volume_s[where].mean() / chain_s[where].mean()), 4),
            "chain_cv": round(float(chain_s[where].std() / chain_s[where].mean()), 4),
            "volume_cv": round(float(volume_s[where].std() / volume_s[where].mean()), 4),
        }
    row["correlation_of_the_two_pictures"] = round(float(np.corrcoef(chain_s.ravel(), volume_s.ravel())[0, 1]), 5)
    if "wide_vessels_20um_or_more" in row and "capillaries_only_at_least_half_covered" in row:
        row["capillary_over_wide_chain"] = round(
            row["capillaries_only_at_least_half_covered"]["chain_mean_v"] / row["wide_vessels_20um_or_more"]["chain_mean_v"], 4
        )
        row["capillary_over_wide_volume"] = round(
            row["capillaries_only_at_least_half_covered"]["volume_mean_v"] / row["wide_vessels_20um_or_more"]["volume_mean_v"], 4
        )
    m1[name] = row
found["M1_projection_of_merged_volume_against_chain"] = m1

# ------------------------------------------------------------------------------------------
# the full depth axis of the scene, the surfaces, the region between ILM and OPL_ONL + 9 um
# ------------------------------------------------------------------------------------------
x, y = np.meshgrid(grid.x_mm(), grid.y_mm())
bound = {}
for name in ("ILM", "NFL_GCL", "GCL_IPL", "IPL_INL", "INL_OPL", "OPL_ONL", "RPE", "BM"):
    try:
        bound[name] = np.asarray(surf.boundary(name, x, y), dtype=np.float64)
    except Exception as error:  # a surface that the legacy file does not hold
        found.setdefault("surfaces_missing", []).append(f"{name}: {type(error).__name__}")
found["surfaces_um_min_max"] = {n: [round(float(b.min()), 1), round(float(b.max()), 1)] for n, b in bound.items()}
C = grid.cells
centres = grid.cell_centres_um  # of the cells of the scene, um below the ILM
first = k0 - grid.k_top  # index of the first cell with lumen on the scene's axis


def on_scene_axis(of_lumen_cells: np.ndarray, fill: float = 0.0) -> np.ndarray:
    whole = np.full((C, A, A), fill, dtype=np.float32)
    whole[first : first + K] = of_lumen_cells
    return whole


flow5 = on_scene_axis(merged_cells) / unit  # in V
share5 = on_scene_axis(share)
bed5 = on_scene_axis(bed.astype(np.float32), fill=-1).astype(np.int8)
cal5 = on_scene_axis(calibre)
roi5 = (centres[:, None, None] >= bound["ILM"][None]) & (centres[:, None, None] < (bound["OPL_ONL"] + 9.0)[None])
found["roi"] = {
    "what": "cells between the ILM and OPL_ONL + 9 um (the slab 'all')",
    "voxels_5um": int(roi5.sum()),
    "mean_thickness_um": round(float(roi5.sum(axis=0).mean() * DZ), 1),
    "lumen_touching_share": round(float((share5 > 0)[roi5].mean()), 4),
    "lumen_half_share": round(float((share5 >= 0.5)[roi5].mean()), 4),
}

# ------------------------------------------------------------------------------------------
# M4: a device's slab rule against the true bed (three slabs cut from the surfaces, Lavia's split)
# ------------------------------------------------------------------------------------------
z = centres[:, None, None]
top_mid = (bound["IPL_INL"] - 9.0)[None]
top_deep = (bound["INL_OPL"] + 6.0)[None]
bottom = (bound["OPL_ONL"] + 9.0)[None]
slab_of = np.full((C, A, A), 3, dtype=np.int8)  # 3: below every slab
slab_of[z < bottom] = 2  # deep plexus slab
slab_of[z < top_deep] = 1  # intermediate slab
slab_of[z < top_mid] = 0  # superficial slab
owned = bed5 >= 0
table = np.zeros((5, 4), dtype=np.int64)
np.add.at(table, (bed5[owned].astype(np.intp), slab_of[owned].astype(np.intp)), 1)
want = {0: 0, 1: 0, 2: 1, 3: 2}
right = sum(int(table[b, s]) for b, s in want.items())
in_beds = int(table[:4].sum())
found["M4_slab_rule_against_bed"] = {
    "slabs": ["superficial: ILM to IPL_INL - 9", "intermediate: to INL_OPL + 6", "deep plexus: to OPL_ONL + 9", "below"],
    "voxels_touching_lumen_by_bed_and_slab": {str(b): [int(v) for v in table[b]] for b in range(5)},
    "share_of_bed_voxels_in_the_slab_of_their_bed": {
        str(b): round(float(table[b, s] / max(1, table[b].sum())), 4) for b, s in want.items()
    },
    "all_four_beds_together": round(right / max(1, in_beds), 4),
    "between_beds_voxels_share_of_all": round(float(table[4].sum() / max(1, table.sum())), 4),
}

# ------------------------------------------------------------------------------------------
# M6: how much of the deeper beds lies under a wide vessel (where a tail falls)
# ------------------------------------------------------------------------------------------
widest_above = np.zeros((C, A, A), dtype=np.float32)
running = np.zeros((A, A), dtype=np.float32)
for c in range(C):
    widest_above[c] = running
    running = np.maximum(running, cal5[c])
m6 = {}
for b, label in ((1, "superficial"), (2, "intermediate"), (3, "deep")):
    of_bed = (bed5 == b) & (cal5 < 10.0)
    m6[label] = {
        "capillary_voxels": int(of_bed.sum()),
        "under_a_vessel_of_20um_or_more": round(float((widest_above[of_bed] >= 20.0).mean()), 4),
        "under_a_vessel_of_10um_or_more": round(float((widest_above[of_bed] >= 10.0).mean()), 4),
        "under_any_lumen": round(float((widest_above[of_bed] > 0).mean()), 4),
    }
found["M6_capillary_voxels_under_other_vessels"] = m6

# ------------------------------------------------------------------------------------------
# volumes with an assumed axial blur and assumed tails, on a device's depth grid (ASSUMPTIONS)
# ------------------------------------------------------------------------------------------
DEVICE_DZ = 12.5  # um: 2 mm in 160 samples, the angiography volume of the AngioVue as OCTA-500 and Kuhlmann have it
H0 = 37.5  # um: the specification's start value of the tail weight by calibre


def tail_weight(calibre_um: np.ndarray) -> np.ndarray:
    return preset.tail_weight * (1.0 - np.exp(-calibre_um / H0)) / (1.0 - math.exp(-35.0 / H0))


def with_tails(volume: np.ndarray, decay_um: float) -> tuple[np.ndarray, np.ndarray]:
    """The volume with a tail under every voxel that holds flow: the weight by the calibre of the
    vessel times the value above, fading by exp(-distance / decay_um); math.inf: no fading.
    Returns the volume and its tail part."""
    fade = 1.0 if math.isinf(decay_um) else math.exp(-DZ / decay_um)
    tail = np.zeros_like(volume)
    running_tail = np.zeros((A, A), dtype=np.float32)
    for c in range(C):
        tail[c] = running_tail
        source = tail_weight(cal5[c]) * volume[c]
        running_tail = np.maximum(running_tail * fade, source.astype(np.float32))
    return np.maximum(volume, tail), tail


def blurred(volume: np.ndarray, fwhm_um: float) -> np.ndarray:
    if fwhm_um <= 0:
        return volume
    return ndimage.gaussian_filter1d(volume, fwhm_um / 2.3548 / DZ, axis=0, mode="constant")


def on_device_grid(volume: np.ndarray) -> np.ndarray:
    """Means over depth samples of DEVICE_DZ, counted from the top of the scene's axis."""
    top_um = DZ * grid.k_top
    edges5 = top_um + DZ * np.arange(C + 1)
    samples = int((edges5[-1] - top_um) // DEVICE_DZ)
    edges = top_um + DEVICE_DZ * np.arange(samples + 1)
    cumulative = np.concatenate([np.zeros((1, A, A), dtype=np.float64), np.cumsum(volume, axis=0, dtype=np.float64) * DZ])
    at = (edges - top_um) / DZ
    low = np.clip(np.floor(at).astype(int), 0, C)
    high = np.clip(low + 1, 0, C)
    part = (at - low)[:, None, None]
    integral = cumulative[low] * (1.0 - part) + cumulative[high] * part
    return (np.diff(integral, axis=0) / DEVICE_DZ).astype(np.float32)


device_centres = DZ * grid.k_top + DEVICE_DZ * (np.arange(int(C * DZ // DEVICE_DZ)) + 0.5)
roi_dev = (device_centres[:, None, None] >= bound["ILM"][None]) & (
    device_centres[:, None, None] < (bound["OPL_ONL"] + 9.0)[None]
)
share_dev = on_device_grid(share5)  # the share of the device's voxel that lies over lumen (en face share, mean over depth)
truth_half_dev = share_dev >= 0.5
truth_any_dev = share_dev > 0.02

def spread_max(volume: np.ndarray, fwhm_um: float) -> np.ndarray:
    """The max form of an axial shape: every cell lends its value to its neighbours in depth times a
    Gaussian whose peak is 1, and the largest value stands (the projection over all depths is kept)."""
    sigma = fwhm_um / 2.3548 / DZ
    reach = int(4 * sigma + 0.5)
    result = volume.copy()
    for offset in range(1, reach + 1):
        weight = math.exp(-0.5 * (offset / sigma) ** 2)
        np.maximum(result[offset:], weight * volume[:-offset], out=result[offset:])
        np.maximum(result[:-offset], weight * volume[offset:], out=result[:-offset])
    return result


def on_device_grid_largest(volume: np.ndarray) -> np.ndarray:
    """The largest value of the cells that a depth sample of DEVICE_DZ holds by half a cell or more."""
    top_um = DZ * grid.k_top
    edges5 = top_um + DZ * np.arange(C + 1)
    samples = int(C * DZ // DEVICE_DZ)
    result = np.zeros((samples, A, A), dtype=np.float32)
    for s in range(samples):
        lo, hi = top_um + DEVICE_DZ * s, top_um + DEVICE_DZ * (s + 1)
        weights = np.clip(np.minimum(edges5[1:], hi) - np.maximum(edges5[:-1], lo), 0.0, DZ) / DZ
        some = np.flatnonzero(weights > 0)
        most = [c for c in some if weights[c] >= 0.5] or list(some)
        result[s] = np.max(np.stack([volume[c] for c in most]), axis=0)
    return result


def shaped(volume: np.ndarray, form: str, fwhm_um: float) -> np.ndarray:
    if form == "sum":
        return on_device_grid(blurred(volume, fwhm_um))
    if form == "max":
        return on_device_grid_largest(spread_max(volume, fwhm_um))
    return on_device_grid(volume)


variants = {
    "bare_cells_binned": ("none", 0.0, None),
    "sum_blur_18um": ("sum", 18.0, None),
    "sum_blur_18um_tail_decay_50um": ("sum", 18.0, 50.0),
    "sum_blur_18um_tail_decay_100um": ("sum", 18.0, 100.0),
    "max_spread_18um": ("max", 18.0, None),
    "max_spread_18um_tail_decay_25um": ("max", 18.0, 25.0),
    "max_spread_18um_tail_decay_50um": ("max", 18.0, 50.0),
    "max_spread_18um_tail_decay_100um": ("max", 18.0, 100.0),
    "max_spread_18um_tail_no_decay": ("max", 18.0, math.inf),
}

# the vessels on whose axes the stretch is read: pieces of the field with a lumen of 12 um or more
middle = (pieces.start + pieces.end) / 2.0
direction = pieces.end - pieces.start
length_px = np.hypot(direction[:, 0], direction[:, 1])
wide = np.flatnonzero(
    (2.0 * pieces.radius_um >= 12.0)
    & ((middle >= margin + 8 * f) & (middle < side - margin - 8 * f)).all(axis=1)
    & (length_px > 0.5)
)
rng = np.random.default_rng(12345)
if len(wide) > 6000:
    wide = np.sort(rng.choice(wide, 6000, replace=False))
col = ((middle[wide, 0] - margin) // f).astype(int)
row = ((middle[wide, 1] - margin) // f).astype(int)
axis_um = pieces.depth_um[wide].mean(axis=1)
sample = np.clip(((axis_um - DZ * grid.k_top) // DEVICE_DZ).astype(int), 0, len(device_centres) - 1)
along_x = np.abs(direction[wide, 0]) >= np.abs(direction[wide, 1])  # the vessel runs more along the columns
cosine = np.where(along_x, np.abs(direction[wide, 0]), np.abs(direction[wide, 1])) / length_px[wide]
diameter = 2.0 * pieces.radius_um[wide]


def run_through(mask_line: np.ndarray, at: int) -> int:
    if not mask_line[at]:
        return 0
    lo = at
    while lo > 0 and mask_line[lo - 1]:
        lo -= 1
    hi = at
    while hi < len(mask_line) - 1 and mask_line[hi + 1]:
        hi += 1
    return hi - lo + 1


def stretch(mask: np.ndarray) -> dict:
    """A stand-in for the elliptical quotient: at the axis of each chosen vessel the run of marked
    voxels along depth (um) over the run across the vessel in the plane (um, corrected for the
    angle of the vessel to the grid)."""
    depth_um, width_um, used = [], [], []
    for n in range(len(wide)):
        s, r, c = sample[n], row[n], col[n]
        d = run_through(mask[:, r, c], s)
        if d == 0:
            continue
        w = run_through(mask[s, :, c], r) if along_x[n] else run_through(mask[s, r, :], c)
        depth_um.append(d * DEVICE_DZ)
        width_um.append(w * grid.pitch_um * cosine[n])
        used.append(n)
    if len(used) < 20:
        return {"vessel_places_marked": len(used)}
    depth_um, width_um, used = np.array(depth_um), np.array(width_um), np.array(used)
    quotient = depth_um / width_um
    result = {
        "vessel_places_marked": int(len(used)),
        "of_places_asked": int(len(wide)),
        "width_um_mean_sd": [round(float(width_um.mean()), 1), round(float(width_um.std()), 1)],
        "depth_um_mean_sd": [round(float(depth_um.mean()), 1), round(float(depth_um.std()), 1)],
        "quotient_mean_sd_median": [
            round(float(quotient.mean()), 2),
            round(float(quotient.std()), 2),
            round(float(np.median(quotient)), 2),
        ],
    }
    for label, lo, hi in (("lumen_12_to_20um", 12.0, 20.0), ("lumen_20_to_40um", 20.0, 40.0), ("lumen_40um_or_more", 40.0, 1e9)):
        some = (diameter[used] >= lo) & (diameter[used] < hi)
        if some.sum() >= 20:
            result[label] = {
                "places": int(some.sum()),
                "width_um_mean": round(float(width_um[some].mean()), 1),
                "depth_um_mean": round(float(depth_um[some].mean()), 1),
                "quotient_median": round(float(np.median(quotient[some])), 2),
            }
    return result


m2, m3 = {}, {}
m3["bare_cells_5um_against_half_lumen"] = best_threshold_dice(flow5, share5 >= 0.5, roi5)
m3["bare_cells_5um_against_any_lumen"] = best_threshold_dice(flow5, share5 > 0, roi5)
m3["bare_cells_5um_noise_free_against_half_lumen"] = best_threshold_dice(on_scene_axis(clean_cells), share5 >= 0.5, roi5)
for label, (form, fwhm, decay) in variants.items():
    volume, tail = (flow5, np.zeros_like(flow5)) if decay is None else with_tails(flow5, decay)
    device = shaped(volume, form, fwhm)
    entry = {
        "threshold_against_half_lumen": best_threshold_dice(device, truth_half_dev, roi_dev),
        "threshold_against_any_lumen": best_threshold_dice(device, truth_any_dev, roi_dev),
    }
    if decay is not None:
        in_situ = shaped(flow5, form, fwhm)
        whole = device[roi_dev]
        entry["share_of_signal_in_roi_that_is_tail"] = round(float(1.0 - in_situ[roi_dev].sum() / max(1e-9, whole.sum())), 4)
        only_tail = (device > in_situ + 1e-6) & (share_dev <= 0.02) & roi_dev
        entry["share_of_roi_voxels_that_hold_tail_and_no_lumen"] = round(float(only_tail.sum() / roi_dev.sum()), 4)
    m3[label] = entry
    values = device[roi_dev]
    marks = {}
    for marked_share in (0.03, 0.054, 0.10):
        cut = float(np.quantile(values, 1.0 - marked_share))
        mask = (device > cut) & roi_dev
        marks[f"brightest_{marked_share:g}_of_roi"] = {"cut_v": round(cut, 4), **stretch(mask)}
    m2[label] = marks
# the stretch of the truth itself: the lumen of the same vessels on the device's grid
m2["true_lumen_any_share"] = {"lumen": stretch((share_dev > 0.02) & roi_dev)}
m2["true_lumen_half_share"] = {"lumen": stretch(truth_half_dev & roi_dev)}
found["M3_plain_threshold_against_true_lumen"] = m3
found["M2_stretch_on_device_grid"] = {
    "device_voxel_um": [grid.pitch_um, grid.pitch_um, DEVICE_DZ],
    "roi_voxels": int(roi_dev.sum()),
    "roi_mean_thickness_samples": round(float(roi_dev.sum(axis=0).mean()), 2),
    "published_kuhlmann_2022": {
        "quotient_mean_sd_median": [2.46, 1.82, 2.24],
        "width_um_mean_sd": [30.4, 10.7],
        "depth_um_mean_sd": [68.8, 32.7],
        "marked_share_of_roi": [0.03, 0.10],
        "roi_thickness_voxels": [13, 17],
    },
    "variants": m2,
}
found["peak_mb"] = peak_mb()
found["seconds"] = round(time.time() - t_start, 1)
json.dump(found, open(out, "w"), indent=1)
print(json.dumps(found, indent=1))
