"""band_s: between band_p and band_q, with less and rounder noise."""
import copy
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
base = json.loads((HERE.parent / "makers_1_kit" / "tools" / "trial_camera.json").read_text())
cam = copy.deepcopy(base)
for cut in cam.values():
    cut["display"]["local_background"] = [0.68, 19.5]
    cut["display"]["white"] = 0.48
    cut["smooth_px"] = 0.56
    cut["beam_fwhm_um"] = 9.2
    cut["noise0"].update({"scale": 0.028, "corr_fast_px": 0.62, "corr_slow_px": 0.6})
(HERE / "cams" / "band_s.json").write_text(json.dumps(cam), encoding="utf-8")
