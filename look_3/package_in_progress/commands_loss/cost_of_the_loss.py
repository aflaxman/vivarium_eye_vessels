"""Seconds and megabytes of a scan of 3 mm with and without a loss, of one field with side trees: cost_of_the_loss.py PREFIX
The scene, then nominal scans of the seeds 1 to 3 and their labels, with plex_3mm_matched as it is and without its loss, in turns; the process at its most."""
import dataclasses
import sys
import time

import numpy as np

np.seterr(all="raise")
from vivarium_eye_vessels.octa.acquire import acquire
from vivarium_eye_vessels.octa.labels import labels
from vivarium_eye_vessels.octa.presets import PRESETS
from vivarium_eye_vessels.octa.randomise import Acquisition
from vivarium_eye_vessels.octa.scene import build_scene
from vivarium_eye_vessels.octa.surfaces import from_layer_grid
from vivarium_eye_vessels.retina import interchange


def most():
    with open("/proc/self/status") as status:
        return next(float(line.split()[1]) for line in status if line.startswith("VmHWM:")) / 1024.0


nodes, segments, meta, grid = interchange.load(sys.argv[1])
device = PRESETS["plex_3mm_matched"]
scenes = {name: build_scene(nodes, segments, meta, from_layer_grid(grid), one) for name, one in (("with", device), ("without", dataclasses.replace(device, removal_loss=0.0)))}
print(f"{sys.argv[1]}: {scenes['with'].counts['segments_in_field']:,} pieces, load {open('/proc/loadavg').read().split()[0]}")
spent = {(name, what): [] for name in scenes for what in ("scan", "labels")}
for seed in (1, 2, 3):
    for name in ("without", "with"):
        began = time.process_time()
        shot = acquire(scenes[name], seed, Acquisition())
        spent[name, "scan"].append(time.process_time() - began)
        began = time.process_time()
        labels(scenes[name], shot)
        spent[name, "labels"].append(time.process_time() - began)
        print(f"  {name} {seed}: at the most {most():.0f} MB", flush=True)
for (name, what), seconds in spent.items():
    print(f"  {what} {name} a loss: {', '.join(f'{one:.2f}' for one in seconds)} s of work")
