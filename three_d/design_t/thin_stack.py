"""Scratch: can the instrument AS BUILT write a stack of thin slabs (a coarse volume)?

Usage: thin_stack.py PREFIX PRESET OUT_JSON [STEP_UM] [SEED]

Reads a purely simulated network. Gives the preset thin slabs of STEP_UM um, cut at fixed
offsets from the surface IPL_INL (a slab from the ILM would take every cell above its top),
builds one scene, takes one scan with the public door (acquire.acquire) and the labels
(labels.labels) and measures, in memory: seconds, peak memory, packed sizes, how far the
largest value over the planes lies from the picture of one slab of the same span, and the
share of copies (tails) per plane. Nothing is written but a small JSON file of numbers.
"""
import io
import json
import resource
import sys
import time

import numpy as np
import pandas as pd

from vivarium_eye_vessels.octa import acquire, labels, presets, randomise, scene, surfaces

prefix, preset_name, out = sys.argv[1], sys.argv[2], sys.argv[3]
step = float(sys.argv[4]) if len(sys.argv) > 4 else 12.5
seed = int(sys.argv[5]) if len(sys.argv) > 5 else 1
found: dict = {"prefix": prefix.rsplit("/", 1)[-1], "preset": preset_name, "step_um": step, "seed": seed}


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
try:
    scene.check_network(nodes, segments, meta)
    surf = surfaces.from_layer_grid(layer_grid)
except Exception:
    nodes, segments, meta, surf = scene.legacy_network(nodes, segments, meta, layer_grid=layer_grid)

base = presets.PRESETS[preset_name]
# planes at fixed offsets from IPL_INL: from 125 um above it to 100 um below it
first_um, last_um = -125.0, 100.0
count = int(round((last_um - first_um) / step))
names = [f"z{n:02d}" for n in range(count)]
thin = {
    name: presets.SlabRule(
        top=("IPL_INL", first_um + n * step), bottom=("IPL_INL", first_um + (n + 1) * step), removal=True, gain=1.0
    )
    for n, name in enumerate(names)
}
span = presets.SlabRule(top=("IPL_INL", first_um), bottom=("IPL_INL", last_um), removal=False, gain=1.0)
preset = presets.preset(preset_name, slabs={**base.slabs, **thin, "span": span})
found["planes"] = count

start = time.time(), time.process_time()
made = scene.build_scene(nodes, segments, meta, surf, preset)
found["scene_s"] = [round(time.time() - start[0], 2), round(time.process_time() - start[1], 2)]
grid = made.grid
found["grid"] = {"a_scans": grid.a_scans, "pitch_um": grid.pitch_um, "cells": grid.cells}
thickness = np.stack([made.slabs[name].thickness_um for name in names])
found["plane_thickness_um_mean"] = [round(float(t.mean()), 2) for t in thickness]

start = time.time(), time.process_time()
shot = acquire.acquire(made, seed, randomise.Acquisition(motion=0.0), slabs=[*names, "span", "all", "superficial", "deep"])
found["scan_s"] = [round(time.time() - start[0], 2), round(time.process_time() - start[1], 2)]
found["peak_mb_after_scan"] = peak_mb()

after = np.stack([shot.linear[name] for name in names])  # as the device shows it: tails removed by its rule
found["stack_shape"] = list(after.shape)
replica = np.stack([shot.record["replica"][name] for name in names])
replica_left = np.stack([shot.record["replica_left"][name] for name in names])
removed = np.stack([shot.record["removed_flow"][name] for name in names])
clean = np.stack([shot.clean[name] for name in names])  # the noise-free flow signal of the plane, 0 to 1
found["has_raw_pictures"] = sorted(shot.raw)[:3]

as_bytes = np.rint(255.0 * np.clip(after / 1.5, 0.0, 1.0)).astype(np.uint8)
found["bytes"] = {
    "stack_uint8_raw": int(as_bytes.nbytes),
    "stack_uint8_packed": packed(stack=as_bytes),
    "stack_png_like_8bit_pictures_packed": packed(**{name: shot.images[name] for name in names}),
    "three_masks_packed": packed(replica=replica, replica_left=replica_left, removed_flow=removed),
}

# the largest value over the planes against the one slab of the same span
largest = after.max(axis=0)
whole = shot.linear["span"]
found["projection_of_the_stack_against_one_slab"] = {
    "correlation": round(float(np.corrcoef(largest.ravel(), whole.ravel())[0, 1]), 4),
    "mean_stack": round(float(largest.mean()), 4),
    "mean_slab": round(float(whole.mean()), 4),
    "mean_abs_difference": round(float(np.abs(largest - whole).mean()), 4),
    "share_of_pixels_within_0p05": round(float((np.abs(largest - whole) < 0.05).mean()), 4),
}
clean_largest = clean.max(axis=0)
found["noise_free_projection_against_one_slab"] = {
    "largest_difference": float(np.abs(clean_largest - shot.clean["span"]).max()),
    "mean_abs_difference": float(np.abs(clean_largest - shot.clean["span"]).mean()),
}

# what a plane holds: copies before the removal, copies left after it, flow that the removal took
found["per_plane"] = {
    "share_replica_before_removal": [round(float(m.mean()), 4) for m in replica],
    "share_replica_left": [round(float(m.mean()), 4) for m in replica_left],
    "share_removed_flow": [round(float(m.mean()), 4) for m in removed],
    "share_with_flow_signal": [round(float((c > 0.05).mean()), 4) for c in clean],
    "mean_value_v": [round(float(a.mean()), 4) for a in after],
}

start = time.time(), time.process_time()
made_labels = labels.labels(made, shot, slabs=names, policies=False)
found["labels_s"] = [round(time.time() - start[0], 2), round(time.process_time() - start[1], 2)]
found["labels_count"] = len(made_labels)
found["labels_names_of_one_plane"] = sorted(key for key in made_labels if key.endswith("_z08"))
per_plane = {key: value for key, value in made_labels.items() if any(key.endswith("_" + name) for name in names)}
found["labels_packed_bytes_per_plane_arrays"] = packed(**per_plane)
lumen = np.stack([made_labels["lumen_" + name] for name in names])
found["truth"] = {
    "share_of_voxels_with_lumen_at_least_half": round(float((lumen >= 0.5).mean()), 4),
    "share_of_voxels_with_any_lumen": round(float((lumen > 0).mean()), 4),
    "lumen_stack_uint8_packed": packed(lumen=np.rint(255 * lumen).astype(np.uint8)),
}
# bright voxels of the stack before removal that hold no lumen: what a threshold would call vessel
if shot.raw:
    before = np.stack([shot.raw[name].astype(np.float64) for name in names])
    shown = np.stack([shot.images[name].astype(np.float64) for name in names])
    cut = 0.5 * np.percentile(shot.images["all"], 99)
    found["threshold_reading"] = {
        "cut_grey": round(float(cut), 1),
        "bright_before_removal": round(float((before > cut).mean()), 4),
        "bright_as_shown": round(float((shown > cut).mean()), 4),
        "of_the_bright_before_removal_without_lumen": round(float(((before > cut) & (lumen < 0.25)).sum() / max((before > cut).sum(), 1)), 4),
        "of_the_bright_as_shown_without_lumen": round(float(((shown > cut) & (lumen < 0.25)).sum() / max((shown > cut).sum(), 1)), 4),
    }
found["peak_mb_end"] = peak_mb()
json.dump(found, open(out, "w"), indent=1)
print(json.dumps(found, indent=1))
