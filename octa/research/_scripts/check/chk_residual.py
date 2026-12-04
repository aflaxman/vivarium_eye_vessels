"""Where do the pixels differ when thin rows are added in layer 0 and the labeller's random
rules (threshold drift, wobble, wander, rim) are switched off?"""
import json
import numpy as np
import chk_lib as L
from chk_tables import stand_in, plain, state
from vivarium_eye_vessels.vnv import observation

off = {"edge_jitter_px": 0.0, "edge_slow_px": 0.0, "rim_stop_thin": 0.0, "rim_stop_wide": 0.0, "vis_sigma": 0.0, "wander_px": 0.0}
layer0 = stand_in()
disc = np.asarray(state["anat"]["disc"], float)
res = {}
for frame in ("07_h", "12_h"):
    a = observation.render(plain, frame, 5, params=off)["all"]
    b = observation.render(layer0, frame, 5, params=off)["all"]
    rows, cols = np.nonzero(a != b)
    col_d, row_d = observation.to_native(np.array([disc[0]]), np.array([disc[1]]), frame)
    col_d, row_d = col_d[0] / observation.REDUCTION, row_d[0] / observation.REDUCTION
    r_mm = np.hypot(cols - col_d, rows - row_d) * observation.MM_PER_WORKING_PX
    res[frame] = {
        "pixels_that_differ": int(len(rows)),
        "within_disc_radius": int((r_mm <= state["anat"]["disc_radius"]).sum()),
        "within_1p5_disc_radii": int((r_mm <= 1.5 * state["anat"]["disc_radius"]).sum()),
        "distance_from_disc_mm_max": float(r_mm.max()) if len(r_mm) else 0.0,
    }
    # with the cup rule off as well (cup parameters to zero where they exist)
    cup_keys = [k for k in observation.PARAMS if "cup" in k]
    res[frame]["cup_parameters"] = {k: observation.PARAMS[k] for k in cup_keys}
print(json.dumps(res, indent=1, default=str))
