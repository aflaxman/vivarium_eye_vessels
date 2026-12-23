"""Cameras of the band test: the trial camera with a stronger, nearer local background and more
smoothing, so that its pictures take the spectrum of the real prints."""
import copy
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
base = json.loads((HERE.parent / "makers_1_kit" / "tools" / "trial_camera.json").read_text())
VARIANTS = {
    "band_a": ([0.57, 20.0], 0.62, 0.66),
    "band_b": ([0.62, 22.0], 0.68, 0.62),
    "band_c": ([0.70, 20.0], 0.68, 0.56),
}
for name, (background, smooth, white) in VARIANTS.items():
    cam = copy.deepcopy(base)
    for cut in cam.values():
        cut["display"]["local_background"] = background
        cut["display"]["white"] = white
        cut["smooth_px"] = smooth
    (HERE / "cams" / f"{name}.json").write_text(json.dumps(cam), encoding="utf-8")
    print(name, background, smooth, white)
