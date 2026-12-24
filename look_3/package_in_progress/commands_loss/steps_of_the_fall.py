"""How the deep picture falls with the brightness of the superficial one, with the preset plex_3mm_matched without a loss and with it, on fields of grown eyes:

    run.sh wt steps_of_the_fall.py LOSS[,LOSS ...] PREFIX [PREFIX ...]

By the brief: the superficial picture over its 99.5th percentile in seven steps, and at the places of each step the 97th, 90th and 80th percentile of the deep
picture over its mean. The edges of the steps between the first (0.05) and the last (0.8) are not in the brief: 0.05, 0.1, 0.2, 0.35, 0.5, 0.8 here.
Four nominal scans of each field. And the grain of the dark centre: the standard deviation of the deep picture over white, in the dark middle (within 0.35 mm)
and in a ring of 0.1 mm beside the first vessels (where the lumen of the deep slab begins)."""
import dataclasses
import sys
from pathlib import Path

import numpy as np

np.seterr(all="raise")
from vivarium_eye_vessels.octa.acquire import acquire
from vivarium_eye_vessels.octa.presets import PRESETS
from vivarium_eye_vessels.octa.randomise import Acquisition
from vivarium_eye_vessels.octa.scene import build_scene
from vivarium_eye_vessels.octa.surfaces import from_layer_grid
from vivarium_eye_vessels.retina import interchange

EDGES = [0.0, 0.05, 0.1, 0.2, 0.35, 0.5, 0.8, np.inf]
losses = [float(word) for word in sys.argv[1].split(",")]
found = {loss: [] for loss in losses}
lost = {loss: [] for loss in losses}
for prefix in sys.argv[2:]:
    nodes, segments, meta, grid = interchange.load(Path(prefix))
    for loss in losses:
        device = dataclasses.replace(PRESETS["plex_3mm_matched"], removal_loss=loss)
        made = build_scene(nodes, segments, meta, from_layer_grid(grid), device)
        of_scans = []
        for seed in range(1, 5):
            shot = acquire(made, seed, Acquisition(), ["superficial", "deep"])
            above, deep = (shot.images[slab].astype(float) for slab in ("superficial", "deep"))
            above /= np.percentile(above, 99.5)
            steps = [deep[(above >= low) & (above < high)] for low, high in zip(EDGES, EDGES[1:])]
            of_scans.append([[np.percentile(step, share) / deep.mean() for step in steps] for share in (97, 90, 80)])
            lost[loss] += [float(share.mean()) for share in shot.record["lost_to_removal"].values()]
        found[loss].append(np.mean(of_scans, axis=0))
        print(Path(prefix).name, "loss", loss, "97th:", np.round(found[loss][-1][0], 2), flush=True)
for loss in losses:
    mean = np.mean(found[loss], axis=0)
    print(f"loss {loss}, mean of {len(found[loss])} eyes, share lost in the mean of a picture {np.mean(lost[loss]) if lost[loss] else 0:.3f}")
    for share, row in zip((97, 90, 80), mean):
        print(f"  {share}th percentile over the mean of the picture: {np.round(row, 2)}")
