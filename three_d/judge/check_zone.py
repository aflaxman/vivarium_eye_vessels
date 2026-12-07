"""Scratch (judge): is the avascular zone of a thin plane a zone? Purely simulated network.

Usage: check_zone.py PREFIX PRESET OUT_JSON

The instrument's label zone_<slab> is grown from the fovea through the tissue that is free of
lumen in the slab. For slabs of the preset and for three thin planes of 12.5 um it prints the
share of the field that the label marks. Nothing is written but a small JSON file.
"""
import json
import sys
import time

import numpy as np
import pandas as pd

from vivarium_eye_vessels.octa import acquire, labels, presets, randomise, scene, surfaces

prefix, preset_name, out = sys.argv[1], sys.argv[2], sys.argv[3]
found: dict = {"prefix": prefix.rsplit("/", 1)[-1], "preset": preset_name}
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
step = 12.5
tops = {"z03": -87.5, "z06": -50.0, "z09": -12.5, "z12": 25.0}
thin = {
    name: presets.SlabRule(top=("IPL_INL", top), bottom=("IPL_INL", top + step), removal=False, gain=1.0)
    for name, top in tops.items()
}
preset = presets.preset(preset_name, slabs={**base.slabs, **thin})
made = scene.build_scene(nodes, segments, meta, surf, preset)
names = [*tops, "superficial", "deep", "all"]
shot = acquire.acquire(made, 1, randomise.Acquisition(motion=0.0), slabs=names)
t0 = time.time()
marks = labels.labels(made, shot, slabs=names, policies=False)
found["labels_s"] = round(time.time() - t0, 1)
field_mm2 = made.grid.field_mm ** 2
for name in names:
    zone = marks["zone_" + name].astype(bool)
    lumen = marks["lumen_" + name]
    found[name] = {
        "zone_share_of_field": round(float(zone.mean()), 4),
        "zone_area_mm2": round(float(zone.mean()) * field_mm2, 4),
        "share_of_field_with_lumen_at_least_half": round(float((lumen >= 0.5).mean()), 4),
        "zone_touches_the_edge_of_the_field": bool(zone[0].any() or zone[-1].any() or zone[:, 0].any() or zone[:, -1].any()),
    }
if "zone_outline" in marks:
    found["zone_outline_area_mm2"] = round(float(marks["zone_outline"].astype(bool).mean()) * field_mm2, 4)
json.dump(found, open(out, "w"), indent=1)
print(json.dumps(found, indent=1))
