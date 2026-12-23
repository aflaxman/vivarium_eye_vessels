"""Settings of the family fe (comb_v20.py): a slant at the wall that fades, wavy lines."""
import copy
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
F = json.loads((HERE / "mine" / "fd_a.json").read_text(encoding="utf-8"))
BASE = {
    **F, "wander_deg": 11.0, "wander_mm": 0.12, "wiggle_deg": 18.0, "wiggle_mm": 0.028, "lean": 1.1,
    "lean_mm": 0.05, "stem_wider": 0.0, "between_spread": 0.10, "steer": 7.0, "way_sd_deg": 12.0,
    "smooth_ways": 0.04, "steer_wall": 0.0,
}
FAMILY = {
    "fe_a": BASE,
    "fe_b": {**BASE, "wiggle_deg": 28.0, "between": 0.037, "thread_um": 6.2},
    "fe_c": {**BASE, "wiggle_deg": 24.0, "steer": 5.0, "way_sd_deg": 14.0},
}
for name, change in FAMILY.items():
    (HERE / "mine" / f"{name}.json").write_text(json.dumps(change), encoding="utf-8")
base = json.loads((HERE.parent / "makers_1_kit" / "tools" / "trial_camera.json").read_text())
cam = copy.deepcopy(base)
for cut in cam.values():
    cut["display"]["local_background"] = [0.68, 19.0]
    cut["display"]["white"] = 0.57
    cut["smooth_px"] = 0.62
    cut["beam_fwhm_um"] = 9.3
(HERE / "cams" / "band_g.json").write_text(json.dumps(cam), encoding="utf-8")
