"""Scratch: the two-plane scan that the first experiment would train on, from data on disk.

Usage: two_planes.py PREFIX OUT_JSON [SEED]

A 3 mm reference network (purely simulated) is scanned with the pattern of the AngioVue HD
6 mm preset cut down to the central 3 mm (same pitch of 15 um, 200 x 200 A-scans), whose deep
slab is exported without removal of projections, as the real pairs of that kind are. Measured
in memory: seconds, what each pixel of the deep slab is by the labels that the instrument
writes today (a copy of a vessel above, a vessel of the slab that the scan shows, neither),
and the same with the tails of the scan switched off (the twin that holds the truth picture).
Nothing is written but a small JSON file of numbers.
"""
import json
import sys
import time

import numpy as np
import pandas as pd

from vivarium_eye_vessels.octa import acquire, labels, presets, randomise, scene, surfaces

prefix, out = sys.argv[1], sys.argv[2]
seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
found: dict = {"prefix": prefix.rsplit("/", 1)[-1], "seed": seed}

nodes = pd.read_parquet(prefix + "_nodes.parquet")
segments = pd.read_parquet(prefix + "_segments.parquet")
meta = json.load(open(prefix + ".json"))
layer_grid = dict(np.load(prefix + "_layers.npz"))
try:
    scene.check_network(nodes, segments, meta)
    surf = surfaces.from_layer_grid(layer_grid)
except Exception:
    nodes, segments, meta, surf = scene.legacy_network(nodes, segments, meta, layer_grid=layer_grid)

for by_calibre in (0.0, 37.5):
    preset = presets.preset(
        "angiovue_6mm_hd", field_mm=3.0, a_scans=200, b_scans=200, export_pixels=200, tail_by_calibre_um=by_calibre
    )
    start = time.time()
    made = scene.build_scene(nodes, segments, meta, surf, preset)
    scene_s = round(time.time() - start, 2)
    start = time.time()
    shot = acquire.acquire(made, seed, randomise.Acquisition(motion=0.0))
    scan_s = round(time.time() - start, 2)
    twin = acquire.acquire(made, seed, randomise.Acquisition(motion=0.0, tails=0.0))
    start = time.time()
    marks = labels.labels(made, shot, policies=False)
    labels_s = round(time.time() - start, 2)
    copy = marks["replica_deep"].astype(bool)
    shown = marks["visible_deep"].astype(bool)
    lumen_deep = marks["lumen_deep"] >= 0.5
    lumen_sup = marks["lumen_superficial"] >= 0.5
    wide = marks["calibre"] >= 25.0
    deep, deep_truth = shot.linear["deep"].astype(np.float64), twin.linear["deep"].astype(np.float64)
    sup = shot.linear["superficial"].astype(np.float64)
    beside = ~wide & (np.abs(deep) >= 0)  # every pixel that is not on a wide vessel
    found[f"tail_by_calibre_{by_calibre:g}"] = {
        "grid": [made.grid.a_scans, made.grid.pitch_um],
        "slabs": sorted(shot.images),
        "raw_pictures": sorted(shot.raw),
        "scene_s": scene_s, "scan_s": scan_s, "labels_s": labels_s, "labels": len(marks),
        "deep_slab_share_copy": round(float(copy.mean()), 4),
        "deep_slab_share_shown_vessel_not_copy": round(float((shown & ~copy).mean()), 4),
        "deep_slab_share_neither": round(float((~shown & ~copy).mean()), 4),
        "of_the_copies_on_superficial_lumen": round(float((copy & lumen_sup).sum() / max(copy.sum(), 1)), 4),
        "of_the_copies_on_wide_vessels": round(float((copy & wide).sum() / max(copy.sum(), 1)), 4),
        "share_of_wide_vessel_pixels_that_are_copy": round(float((copy & wide).sum() / max(wide.sum(), 1)), 4),
        "share_of_picture_on_wide_vessels": round(float(wide.mean()), 4),
        "true_deep_lumen_hidden_by_a_copy": round(float((lumen_deep & copy).sum() / max(lumen_deep.sum(), 1)), 4),
        "mean_deep_v_on_wide_and_beside": [round(float(deep[wide].mean()), 4), round(float(deep[beside].mean()), 4)],
        "mean_truth_deep_v_on_wide_and_beside": [
            round(float(deep_truth[wide].mean()), 4), round(float(deep_truth[beside].mean()), 4)
        ],
        "correlation_deep_superficial": round(float(np.corrcoef(deep.ravel(), sup.ravel())[0, 1]), 4),
        "correlation_truth_deep_superficial": round(float(np.corrcoef(deep_truth.ravel(), sup.ravel())[0, 1]), 4),
        "share_of_pixels_changed_by_the_tails": round(float((np.abs(deep - deep_truth) > 0.02).mean()), 4),
    }
json.dump(found, open(out, "w"), indent=1)
print(json.dumps(found, indent=1))
