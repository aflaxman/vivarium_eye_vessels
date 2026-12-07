"""Scratch (judge): can a one-line rule find the copies in a stack of thin slabs made by the
instrument as built? Purely simulated network; nothing real is opened.

Usage: check_probe.py PREFIX PRESET OUT_JSON [TAIL_BY_CALIBRE_UM] [SEED]

The rule: a voxel is a copy when the next plane below has the same value to within 2 % (the
copy of a vessel is the same picture in every plane below it). Scored against the chain's own
mask of copies (record["replica"]) over the planes 0 to 16 of an 18-plane stack, and against
the truth "the voxel holds no lumen but is bright". A second rule for the lumen: bright and not
such a copy.
"""
import json
import sys

import numpy as np
import pandas as pd

from vivarium_eye_vessels.octa import acquire, presets, randomise, scene, surfaces

prefix, preset_name, out = sys.argv[1], sys.argv[2], sys.argv[3]
by_calibre = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
seed = int(sys.argv[5]) if len(sys.argv) > 5 else 1
found: dict = {"prefix": prefix.rsplit("/", 1)[-1], "preset": preset_name, "seed": seed, "tail_by_calibre_um": by_calibre}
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
preset = presets.preset(preset_name, slabs={**base.slabs, **thin}, tail_by_calibre_um=by_calibre)
made = scene.build_scene(nodes, segments, meta, surf, preset)
grid = made.grid
shot = acquire.acquire(made, seed, randomise.Acquisition(motion=0.0), slabs=names)
stack = np.stack([shot.linear[n] for n in names]).astype(np.float64)
copy = np.stack([shot.record["replica"][n] for n in names])
lumen = np.stack([grid.blocks(made.slabs[n].lumen) / 255.0 for n in names])


def dice(a: np.ndarray, b: np.ndarray) -> dict:
    hit = float((a & b).sum())
    return {
        "dice": round(2 * hit / max(1.0, float(a.sum() + b.sum())), 4),
        "precision": round(hit / max(1.0, float(a.sum())), 4),
        "recall": round(hit / max(1.0, float(b.sum())), 4),
    }


upper, lower = stack[:-1], stack[1:]
same_below = (np.abs(lower - upper) <= 0.02 * np.maximum(upper, 1e-9)) & (upper > 0.02)
found["rule_same_value_in_the_next_plane_against_the_chains_copy_mask"] = dice(same_below, copy[:-1])
bright = upper > 0.25  # V: about half of a capillary's picture value
no_lumen = lumen[:-1] < 0.25
found["share_of_bright_voxels_without_lumen"] = round(float((bright & no_lumen).sum() / max(1, bright.sum())), 4)
found["rule_bright_against_lumen_at_least_half"] = dice(bright, lumen[:-1] >= 0.5)
found["rule_bright_and_not_same_below_against_lumen_at_least_half"] = dice(bright & ~same_below, lumen[:-1] >= 0.5)
found["rule_bright_against_any_lumen"] = dice(bright, lumen[:-1] >= 0.25)
found["rule_bright_and_not_same_below_against_any_lumen"] = dice(bright & ~same_below, lumen[:-1] >= 0.25)
json.dump(found, open(out, "w"), indent=1)
print(json.dumps(found, indent=1))
