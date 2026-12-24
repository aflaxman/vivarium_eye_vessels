"""The deep picture of the package with a loss of one half beside that of the trial of the brief (LOSS=0.5 in its acquire.py), on one tree each:
    LOSS=0.5 run.sh trial against_the_trial.py trial.npz; run.sh wt against_the_trial.py wt.npz; run.sh wt against_the_trial.py --compare trial.npz wt.npz
plex_3mm_matched in the small pattern of the tests on two networks of the tests, four scans each: the picture, the map before the display, and the picture before
the removal, which the trial dims and the package does not."""
import dataclasses
import sys

import numpy as np

if sys.argv[1] == "--compare":
    one, other = (np.load(name) for name in sys.argv[2:4])
    for part in one.files:
        print(part, "the same bytes" if np.array_equal(one[part], other[part]) else f"differ at {(one[part] != other[part]).mean():.3f} of the pixels")
    sys.exit()

from octa_helpers import FLAT, PATTERN, eye_in_depth, little_eye

from vivarium_eye_vessels.octa.acquire import acquire
from vivarium_eye_vessels.octa.presets import preset
from vivarium_eye_vessels.octa.randomise import Acquisition
from vivarium_eye_vessels.octa.scene import build_scene
from vivarium_eye_vessels.octa.surfaces import from_layer_grid

device = preset("plex_3mm_matched", **PATTERN)
if hasattr(device, "removal_loss"):
    device = dataclasses.replace(device, removal_loss=0.5)
nodes, segments, meta, grid = eye_in_depth()
scenes = {"little eye": build_scene(*little_eye(), FLAT, device), "eye in depth": build_scene(nodes, segments, meta, from_layer_grid(grid), device)}
found = {}
for name, made in scenes.items():
    for seed, scan in ((1, Acquisition()), (2, Acquisition(motion=3.0, floaters=2, tilt=0.2))):
        shot = acquire(made, seed, scan)
        for part in ("images", "linear", "raw"):
            for slab, array in getattr(shot, part).items():
                found[f"{name} {seed} {part} {slab}"] = array
np.savez(sys.argv[1], **found)
