"""band_v: the camera nearest by the patch distance with the noise in the signal, as the package has it."""
import copy
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
base = json.loads((HERE / "cams" / "band_p.json").read_text())
cam = copy.deepcopy(base)
for cut in cam.values():
    cut["display"]["local_background"] = [0.53, 24.0]
    cut["display"]["white"] = 0.55
    cut["noise0"].update({"offset": 0.030, "scale": 0.038, "corr_fast_px": 1.0, "corr_slow_px": 0.9})
    cut["smooth_px"] = 0.53
    cut["beam_fwhm_um"] = 9.6
(HERE / "cams" / "band_v.json").write_text(json.dumps(cam), encoding="utf-8")
