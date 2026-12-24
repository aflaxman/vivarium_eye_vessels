import dataclasses
import numpy as np
from octa_helpers import ARTERY, FLAT, PATTERN, network, vessel
from vivarium_eye_vessels.octa.acquire import acquire
from vivarium_eye_vessels.octa.presets import preset
from vivarium_eye_vessels.octa.randomise import Acquisition
from vivarium_eye_vessels.octa.scene import build_scene
plain = dataclasses.replace(preset("plex_3mm", **PATTERN), smooth_px=0.0, looks_max=40.0)
tables = network([vessel((0.0, 0.205), 0.0, 60.0, 45.0, kind=ARTERY), vessel((-0.245, 0.0), 90.0, 30.0, 150.0, bed=3), vessel((0.205, 0.0), 90.0, 5.0, 150.0, bed=3)])
for loss in (0.0, 0.6):
    made = build_scene(*tables, FLAT, dataclasses.replace(plain, removal_loss=loss))
    shot = acquire(made, 2, Acquisition(speckle=0.0, background=0.0, motion=0.0))
    print(loss, shot.record["plateau_gain"])
    print(np.round(shot.linear["deep"][[10, 25, 27, 29, 31, 33, 35, 60]][:, [20, 23, 24, 25, 26, 27, 50, 69, 70, 71]], 3))
    print(np.round(shot.clean["deep"][[10, 29, 60]][:, [23, 24, 25, 26, 27, 70]], 3))
    print({k: np.round(v[[10, 27, 29, 60], 25], 3) for k, v in shot.record["lost_to_removal"].items()})
