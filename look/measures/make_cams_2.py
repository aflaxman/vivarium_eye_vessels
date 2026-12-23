"""Cameras about band_c: crisper ones, and a nearer local background."""
import copy
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
base = json.loads((HERE.parent / "makers_1_kit" / "tools" / "trial_camera.json").read_text())
VARIANTS = {
    "band_d": {"local_background": [0.65, 20.0], "white": 0.60, "smooth_px": 0.50},
    "band_e": {"local_background": [0.62, 16.0], "white": 0.56, "smooth_px": 0.60},
    "band_f": {"local_background": [0.65, 18.0], "white": 0.58, "smooth_px": 0.60, "beam_fwhm_um": 8.6},
}
for name, change in VARIANTS.items():
    cam = copy.deepcopy(base)
    for cut in cam.values():
        cut["display"]["local_background"] = change["local_background"]
        cut["display"]["white"] = change["white"]
        for key in ("smooth_px", "beam_fwhm_um"):
            if key in change:
                cut[key] = change[key]
    (HERE / "cams" / f"{name}.json").write_text(json.dumps(cam), encoding="utf-8")
    print(name, change)
