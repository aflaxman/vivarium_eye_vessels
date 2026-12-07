"""Scratch (judge): what a 3D network could learn as a shortcut from a stack of thin slabs made
by the instrument as built (design A's version zero). Purely simulated network; nothing real is
opened; nothing is written but a small JSON file of numbers.

Usage: check_stack.py PREFIX PRESET OUT_JSON [SEED]

Planes of 12.5 um at fixed offsets from IPL_INL, as in design A's thin_stack.py, no removal.
Measured: (1) how alike the copy (tail) of one plane is to the copy in the next plane;
(2) how alike the static noise of two planes of one zone is; (3) what the planes below the
noise zones hold where no vessel lies above; (4) how alike two planes are in their in situ
flow, for comparison.
"""
import json
import sys
import time

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from vivarium_eye_vessels.octa import acquire, presets, randomise, scene, surfaces

prefix, preset_name, out = sys.argv[1], sys.argv[2], sys.argv[3]
seed = int(sys.argv[4]) if len(sys.argv) > 4 else 1
found: dict = {"prefix": prefix.rsplit("/", 1)[-1], "preset": preset_name, "seed": seed}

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
step, first_um, last_um = 12.5, -125.0, 100.0
count = int(round((last_um - first_um) / step))
names = [f"z{n:02d}" for n in range(count)]
thin = {
    name: presets.SlabRule(
        top=("IPL_INL", first_um + n * step), bottom=("IPL_INL", first_um + (n + 1) * step), removal=False, gain=1.0
    )
    for n, name in enumerate(names)
}
preset = presets.preset(preset_name, slabs={**base.slabs, **thin})
made = scene.build_scene(nodes, segments, meta, surf, preset)
grid = made.grid
t0 = time.time()
full = acquire.acquire(made, seed, randomise.Acquisition(motion=0.0), slabs=names)
no_tails = acquire.acquire(made, seed, randomise.Acquisition(motion=0.0, tails=0.0), slabs=names)
only_flow = acquire.acquire(made, seed, randomise.Acquisition(motion=0.0, tails=0.0, background=0.0), slabs=names)
found["three_scans_s"] = round(time.time() - t0, 1)

stack = np.stack([full.linear[n] for n in names]).astype(np.float64)
twin = np.stack([no_tails.linear[n] for n in names]).astype(np.float64)  # flow and noise, no copy
flow = np.stack([only_flow.linear[n] for n in names]).astype(np.float64)  # in situ flow alone
copy = np.stack([full.record["replica"][n] for n in names])
clean = np.stack([full.clean[n] for n in names]).astype(np.float64)
found["tops_um_from_IPL_INL"] = [first_um + n * step for n in range(count)]
found["mean_value_v"] = [round(float(p.mean()), 4) for p in stack]
found["share_copy"] = [round(float(m.mean()), 4) for m in copy]


def corr(a: np.ndarray, b: np.ndarray) -> float:
    if a.size < 50 or a.std() == 0 or b.std() == 0:
        return float("nan")
    return round(float(np.corrcoef(a.ravel(), b.ravel())[0, 1]), 4)


# (1) the copy of one plane against the copy of the next: at the pixels that are copy in both
pairs = []
for n in range(count - 1):
    both = copy[n] & copy[n + 1]
    if both.sum() < 500:
        continue
    a, b = stack[n][both], stack[n + 1][both]
    pairs.append(
        {
            "planes": [n, n + 1],
            "pixels_copy_in_both": int(both.sum()),
            "correlation": corr(a, b),
            "share_equal_to_1e-6_v": round(float((np.abs(a - b) < 1e-6).mean()), 4),
            "share_lower_plane_not_below_upper": round(float((b >= a - 1e-9).mean()), 4),
            "mean_abs_difference_v": round(float(np.abs(a - b).mean()), 5),
        }
    )
found["copy_of_one_plane_against_the_next"] = pairs

# (4) for comparison: the in situ flow of one plane against the next, where both hold flow
flows = []
for n in range(count - 1):
    both = (flow[n] > 0.05) & (flow[n + 1] > 0.05)
    if both.sum() < 500:
        continue
    flows.append({"planes": [n, n + 1], "pixels": int(both.sum()), "correlation": corr(flow[n][both], flow[n + 1][both])})
found["in_situ_flow_of_one_plane_against_the_next"] = flows

# (2) the static noise: planes of one zone at the pixels without any flow signal in either plane
noise = []
for n in range(count - 1):
    quiet = (clean[n] < 1e-4) & (clean[n + 1] < 1e-4) & (twin[n] > 0) & (twin[n + 1] > 0)
    zero_n = float((twin[n][(clean[n] < 1e-4)] == 0).mean()) if (clean[n] < 1e-4).any() else float("nan")
    row = {"planes": [n, n + 1], "pixels_noise_above_0_in_both": int(quiet.sum()),
           "share_of_flow_free_pixels_that_are_0_in_the_upper_plane": round(zero_n, 4)}
    if quiet.sum() >= 500:
        rho = spearmanr(twin[n][quiet], twin[n + 1][quiet]).statistic
        row["rank_correlation"] = round(float(rho), 4)
        row["correlation"] = corr(twin[n][quiet], twin[n + 1][quiet])
    noise.append(row)
found["noise_of_one_plane_against_the_next"] = noise

# (3) what a plane holds without tails: the share of pixels that are exactly 0
found["share_of_pixels_exactly_0_without_tails"] = [round(float((p == 0).mean()), 4) for p in twin]
found["share_of_pixels_exactly_0_with_tails"] = [round(float((p == 0).mean()), 4) for p in stack]
json.dump(found, open(out, "w"), indent=1)
print(json.dumps(found, indent=1))
