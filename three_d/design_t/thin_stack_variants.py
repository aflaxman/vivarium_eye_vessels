"""Scratch: the stack of thin slabs under three declared choices of the built chain.

Usage: thin_stack_variants.py PREFIX PRESET OUT_JSON REMOVAL(0|1) TAIL_BY_CALIBRE_UM [STEP_UM] [SEED]

Measures, in memory, on a purely simulated network: how long a wide vessel runs on in depth
in the stack (its bright run along the A-scan over its calibre), what share of the bright
voxels holds no lumen, and how far the largest value over the planes lies from one slab of
the same span. Nothing is written but a small JSON file of numbers.
"""
import json
import resource
import sys
import time

import numpy as np
import pandas as pd

from vivarium_eye_vessels.octa import acquire, labels, presets, randomise, scene, surfaces

prefix, preset_name, out = sys.argv[1], sys.argv[2], sys.argv[3]
removal = sys.argv[4] == "1"
by_calibre = float(sys.argv[5])
step = float(sys.argv[6]) if len(sys.argv) > 6 else 12.5
seed = int(sys.argv[7]) if len(sys.argv) > 7 else 1
found: dict = {
    "prefix": prefix.rsplit("/", 1)[-1], "preset": preset_name, "step_um": step, "seed": seed,
    "removal_in_the_planes": removal, "tail_by_calibre_um": by_calibre,
}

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
first_um, last_um = -125.0, 100.0
count = int(round((last_um - first_um) / step))
names = [f"z{n:02d}" for n in range(count)]
thin = {
    name: presets.SlabRule(
        top=("IPL_INL", first_um + n * step), bottom=("IPL_INL", first_um + (n + 1) * step), removal=removal, gain=1.0
    )
    for n, name in enumerate(names)
}
span = presets.SlabRule(top=("IPL_INL", first_um), bottom=("IPL_INL", last_um), removal=False, gain=1.0)
preset = presets.preset(preset_name, slabs={**base.slabs, **thin, "span": span}, tail_by_calibre_um=by_calibre)

made = scene.build_scene(nodes, segments, meta, surf, preset)
grid = made.grid
start = time.time(), time.process_time()
shot = acquire.acquire(made, seed, randomise.Acquisition(motion=0.0), slabs=[*names, "span", "all"])
found["scan_s"] = [round(time.time() - start[0], 2), round(time.process_time() - start[1], 2)]
stack = np.stack([shot.linear[name] for name in names]).astype(np.float64)  # V; display gain 1
replica = np.stack([shot.record["replica_left" if removal else "replica"][name] for name in names])

# the truth of every plane, from the scene: the share of the pixel over lumen in a cell of the plane
lumen = np.stack([grid.blocks(made.slabs[name].lumen) / 255.0 for name in names])
found["truth_share_any_lumen"] = round(float((lumen > 0).mean()), 4)

start = time.time(), time.process_time()
general = labels.labels(made, shot, slabs=[names[0]], policies=False)
found["labels_one_plane_s"] = [round(time.time() - start[0], 2), round(time.process_time() - start[1], 2)]
calibre = general["calibre"]  # um; lumen diameter of the widest vessel over the pixel centre

largest = stack.max(axis=0)
whole = shot.linear["span"].astype(np.float64)
found["projection_of_the_stack_against_one_slab"] = {
    "correlation": round(float(np.corrcoef(largest.ravel(), whole.ravel())[0, 1]), 4),
    "mean_stack_v": round(float(largest.mean()), 4),
    "mean_slab_v": round(float(whole.mean()), 4),
    "mean_abs_difference_v": round(float(np.abs(largest - whole).mean()), 4),
}

# how far a vessel runs on in depth: at the pixels on the axis of vessels of a calibre class, the
# planes whose value is at least half of the largest value of that A-scan, as one run through
# the brightest plane, times the step, over the calibre
half = stack >= 0.5 * largest[None]
brightest = stack.argmax(axis=0)
planes = np.arange(count)[:, None, None]
below = np.where(planes >= brightest[None], half, True)
above = np.where(planes <= brightest[None], half, True)
# the run through the brightest plane: down to the first plane below it that fails, up likewise
fails_below = np.where(planes > brightest[None], ~half, False)
first_fail_below = np.where(fails_below.any(axis=0), fails_below.argmax(axis=0), count)
fails_above = np.where(planes < brightest[None], ~half, False)
last_fail_above = np.where(fails_above.any(axis=0), count - 1 - fails_above[::-1].argmax(axis=0), -1)
run_um = (first_fail_below - last_fail_above - 1) * step
classes = {"8_to_12_um": (8.0, 12.0), "15_to_25_um": (15.0, 25.0), "25_to_40_um": (25.0, 40.0), "over_40_um": (40.0, 1e9)}
found["run_in_depth_over_calibre"] = {}
for name, (low, high) in classes.items():
    chosen = (calibre >= low) & (calibre < high) & (largest > 0.3 * np.percentile(largest, 99))
    if chosen.sum() < 50:
        found["run_in_depth_over_calibre"][name] = {"pixels": int(chosen.sum())}
        continue
    ratio = run_um[chosen] / calibre[chosen]
    found["run_in_depth_over_calibre"][name] = {
        "pixels": int(chosen.sum()),
        "run_um_median": round(float(np.median(run_um[chosen])), 1),
        "ratio_median": round(float(np.median(ratio)), 2),
        "ratio_mean": round(float(ratio.mean()), 2),
        "ratio_sd": round(float(ratio.std()), 2),
    }
# a labeller who marks every voxel above half of the plateau of wide vessels
plateau = float(np.median(largest[calibre >= 25.0])) if (calibre >= 25.0).any() else float(np.percentile(largest, 99))
bright = stack > 0.5 * plateau
found["threshold_at_half_plateau"] = {
    "plateau_v": round(plateau, 3),
    "share_of_voxels_bright": round(float(bright.mean()), 4),
    "of_the_bright_without_lumen": round(float((bright & (lumen < 0.25)).sum() / max(bright.sum(), 1)), 4),
    "of_the_bright_marked_as_copy_by_the_chain": round(float((bright & replica).sum() / max(bright.sum(), 1)), 4),
    "share_of_true_lumen_voxels_bright": round(float((bright & (lumen >= 0.5)).sum() / max((lumen >= 0.5).sum(), 1)), 4),
}
found["mean_value_per_plane_v"] = [round(float(plane.mean()), 4) for plane in stack]
found["share_copy_per_plane"] = [round(float(mask.mean()), 4) for mask in replica]
found["peak_mb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1)
json.dump(found, open(out, "w"), indent=1)
print(json.dumps(found, indent=1))
