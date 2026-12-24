import dataclasses
import sys
import time

import numpy as np

np.seterr(all="raise")
from vivarium_eye_vessels.octa import acquire as acq
from vivarium_eye_vessels.octa import labels as lab
from vivarium_eye_vessels.octa import motion, presets, randomise, surfaces, truth
from vivarium_eye_vessels.octa import scene as sc
from vivarium_eye_vessels.octa.randomise import Acquisition
from vivarium_eye_vessels.retina import interchange

QUIET_DRIFT = Acquisition(speckle=0.0, background=0.0, tails=0.0, processing=0.0, motion=1.0)
QUIET_REST = dataclasses.replace(QUIET_DRIFT, motion=0.0)


def load(name):
    return interchange.load(f"/dev/shm/larger_f/camera/nets/{name}")


def with_motion(device, **changes):
    return dataclasses.replace(device, motion=dataclasses.replace(device.motion, **changes))


def without_events(device):
    return with_motion(device, event_rate=0.0, strip_rate=(0.0, 0.0))


def scene_of(net, device, centre=None):
    nodes, segments, meta, grid = net
    centre = centre or tuple(meta["field"]["centre"])
    return sc.build_scene(nodes, segments, meta, surfaces.from_layer_grid(grid), device, centre)
