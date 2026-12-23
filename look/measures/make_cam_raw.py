"""raw.json: the trial camera without noise, without a local background: what the display is given."""
import copy
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
cam = json.loads((HERE / "cams" / "band_p.json").read_text())
one = copy.deepcopy(cam["stands"])
one["display"] = {"local_background": [0.0, 20.0], "white": 1.0}
one["noise0"] = {**one["noise0"], "offset": 0.0, "scale": 1e-6}
one["noise1"] = {"offset": 0.0, "scale": 1e-6}
soft = copy.deepcopy(one)
soft["smooth_px"] = 0.0
soft["flicker"] = {**soft["flicker"], "fast_blur": 0.0}
(HERE / "cams" / "raw.json").write_text(json.dumps({"stands": one, "unsmoothed": soft}), encoding="utf-8")
