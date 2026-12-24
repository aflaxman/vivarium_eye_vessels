"""The step from one B-scan to the next, in the plan of a drift and as the A-scans read it, um, root mean square along either axis over 40 seeds."""
import dataclasses
import math

import numpy as np
from octa_helpers import with_drift

from vivarium_eye_vessels.octa import motion
from vivarium_eye_vessels.octa.motion import plan
from vivarium_eye_vessels.octa.presets import PRESETS
from vivarium_eye_vessels.octa.scene import Grid


def planned_and_read(device, amount):
    grid = Grid((0.0, 0.0), device.field_mm, device.a_scans, 0, 1)
    still = np.zeros((device.a_scans, 2))
    planned, read = [], []
    for seed in range(40):
        walk = plan(device, seed, 0, amount, 0).offset_um
        shift, cut = motion.shifts(grid, 0, walk, (still, still), 24)
        planned.append(np.diff(walk, axis=0))
        read.append(np.diff(shift[:, 0], axis=0) * grid.fine_um)
    return tuple(round(math.sqrt(np.square(steps).mean()), 4) for steps in (planned, read))


calm = dataclasses.replace(PRESETS["plex_3mm"], motion=dataclasses.replace(PRESETS["plex_3mm"].motion, event_rate=0.0))
for um in (1.97, 2.0):
    print(um, {amount: planned_and_read(with_drift(calm, um, 0.0, 0.02), amount) for amount in (1.0, 0.5, 0.25)})
