"""Scratch probe 2 for the 3D design (folder design_u). Purely simulated data.

Usage: probe_axial_forms.py PREFIX PRESET OUT_JSON [SEED]

Question: if the per-cell flow signal of one scan is given an axial shape (an ASSUMED Gaussian of
18 um full width at half maximum) and put on a device's depth grid (12.5 um), how far do the slab
projections of that volume lie from the slab maps that the chain makes today? Two ways to give
the shape are compared:

  sum form   a convolution along depth (the signal of a thin vessel is spread and its peak falls);
  max form   every cell keeps its value and lends it to its neighbours times the Gaussian with a
             peak of 1 (the largest value stands): the projection over all depths is unchanged.

and three ways to reach the device's grid: the mean of each depth sample, its largest value, and
the value at its centre. Nothing is written but a small JSON file. The volume used is that of
volume 0 of the scan alone (no merge), so that the chain's own map is reproduced exactly at the
start.
"""
import json
import sys
import time

import numpy as np
import pandas as pd
from scipy import ndimage

from vivarium_eye_vessels.octa import acquire, presets, randomise, raster, scene, surfaces

prefix, preset_name, out = sys.argv[1], sys.argv[2], sys.argv[3]
seed = int(sys.argv[4]) if len(sys.argv) > 4 else 1
t0 = time.time()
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
grid = made.grid
A, C, DZ = grid.a_scans, grid.cells, raster.DZ_UM
quiet = randomise.Acquisition(motion=0.0)
beam = acquire.beam_um(preset, quiet)
speckle_cv = preset.speckle_cv * quiet.speckle
unit = presets.plateau_gain(preset, quiet.speckle)
sampled = acquire.cells_at_a_scans(made, beam, 0)
K = len(sampled.cells)
first = int(sampled.cells[0]) - grid.k_top
flow = np.zeros((C, A, A), dtype=np.float32)
blood_above = np.zeros((A, A))
widest_under = np.zeros((A, A))
for n, k in enumerate(sampled.cells):
    with np.errstate(under="ignore"):
        under = sampled.lumen[n].astype(np.float64)
        of_lumen = sampled.looks[n]
        seen = acquire.looks_seen(under, of_lumen, blood_above, preset.looks_max)
        blood_above += under * of_lumen
        normals = acquire.speckle_normals(seed, "speckle", 0, int(k), (A, A), preset.speckle_corr, preset.speckle_depth_um)
        value = sampled.signal[n].astype(np.float64) * acquire.largest_look(
            normals, seen, speckle_cv, preset.look_law, preset.speckle_pairs
        )
        flow[first + n] = np.where(seen > 0, value, 0.0)
flow /= unit  # V
looks_all = np.minimum(blood_above, 1e9)  # looks of blood under the beam over all depths
wide = looks_all >= preset.looks_max  # A-scans that see a full plateau: wide vessels
thin = (looks_all > 0.8) & (looks_all < 3.5)  # A-scans over one or two capillaries
cell_of = grid.k_top + np.arange(C)
inside = {name: np.stack([made.slabs[name].holds(int(k)) for k in cell_of]) for name in made.slabs}

FWHM = 18.0
sigma = FWHM / 2.3548 / DZ
reach = int(4 * sigma + 0.5)
offsets = np.arange(-reach, reach + 1)
kernel = np.exp(-0.5 * (offsets / sigma) ** 2)


def sum_form(volume: np.ndarray) -> np.ndarray:
    return ndimage.gaussian_filter1d(volume, sigma, axis=0, mode="constant")


def max_form(volume: np.ndarray) -> np.ndarray:
    result = np.zeros_like(volume)
    for offset, weight in zip(offsets, kernel):
        shifted = np.zeros_like(volume)
        if offset > 0:
            shifted[offset:] = volume[:-offset]
        elif offset < 0:
            shifted[:offset] = volume[-offset:]
        else:
            shifted = volume
        np.maximum(result, weight * shifted, out=result)
    return result


def slab_maps(volume: np.ndarray) -> dict:
    return {name: np.where(where, volume, 0.0).max(axis=0) for name, where in inside.items()}


def row(maps: dict, reference: dict) -> dict:
    result = {}
    for name in maps:
        entry = {}
        for label, where in (("over_wide_vessels", wide), ("over_one_or_two_capillaries", thin)):
            has = where & (reference["all"] > 0)
            if has.sum() > 50:
                entry[label] = {
                    "a_scans": int(has.sum()),
                    "chain_mean_v": round(float(reference[name][has].mean()), 4),
                    "volume_mean_v": round(float(maps[name][has].mean()), 4),
                }
        result[name] = entry
    return result


today = slab_maps(flow)
found = {
    "prefix": prefix.rsplit("/", 1)[-1],
    "preset": preset_name,
    "seed": seed,
    "assumed_axial_fwhm_um": FWHM,
    "a_scans_over_wide_vessels": int(wide.sum()),
    "a_scans_over_one_or_two_capillaries": int(thin.sum()),
    "check_all_slab_equals_project": float(
        np.abs(today["all"] * unit - acquire.project(made, sampled, seed, 0, speckle_cv, ["all"]).flow["all"]).max()
    ),
    "at_5um": {"sum_form": row(slab_maps(sum_form(flow)), today), "max_form": row(slab_maps(max_form(flow)), today)},
}

# the device's depth grid: samples of 12.5 um counted from the ILM (cell 0), so that sample borders
# and cell borders meet every 25 um
DEVICE = 12.5
top_um = DZ * grid.k_top
edges5 = top_um + DZ * np.arange(C + 1)
n_samples = int((edges5[-1] - 0.0) // DEVICE)
sample_edges = DEVICE * np.arange(n_samples + 1)
sample_centres = sample_edges[:-1] + DEVICE / 2
cell_centres = grid.cell_centres_um


def to_device(volume: np.ndarray, how: str) -> np.ndarray:
    result = np.zeros((n_samples, A, A), dtype=np.float32)
    if how == "centre":
        index = np.clip(np.round((sample_centres - cell_centres[0]) / DZ).astype(int), 0, C - 1)
        below = np.clip(np.floor((sample_centres - cell_centres[0]) / DZ).astype(int), 0, C - 2)
        part = ((sample_centres - cell_centres[below]) / DZ)[:, None, None]
        return (volume[below] * (1 - part) + volume[below + 1] * part).astype(np.float32)
    for s in range(n_samples):
        lo, hi = sample_edges[s], sample_edges[s + 1]
        weights = np.clip(np.minimum(edges5[1:], hi) - np.maximum(edges5[:-1], lo), 0.0, DZ) / DZ
        some = np.flatnonzero(weights > 0)
        if how == "mean":
            result[s] = sum(weights[c] * volume[c] for c in some) / weights[some].sum()
        else:  # the largest value of the cells that the sample touches by half a cell or more
            most = [c for c in some if weights[c] >= 0.5] or list(some)
            result[s] = np.max(np.stack([volume[c] for c in most]), axis=0)
    return result


def device_slab_maps(volume: np.ndarray) -> dict:
    maps = {}
    for name in made.slabs:
        slab = made.slabs[name]
        top = np.where(slab.first <= grid.k_top, -1e9, slab.top_um) if hasattr(slab, "top_um") else None
        where = (sample_centres[:, None, None] >= top[None]) & (sample_centres[:, None, None] < slab.bottom_um[None])
        maps[name] = np.where(where, volume, 0.0).max(axis=0)
    return maps


device = {}
for form, shaped in (("sum_form", sum_form(flow)), ("max_form", max_form(flow)), ("no_shape", flow)):
    for how in ("mean", "largest", "centre"):
        device[f"{form}__{how}"] = row(device_slab_maps(to_device(shaped, how)), today)
found["on_device_grid_12p5um"] = device
found["seconds"] = round(time.time() - t0, 1)
json.dump(found, open(out, "w"), indent=1)
print(json.dumps(found))
