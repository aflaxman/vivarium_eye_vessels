"""Settings of the family ha (comb_v21.py): less tidy ground on a base with fewer thin own vessels."""
import copy
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
F = json.loads((HERE / "mine" / "ff_a.json").read_text(encoding="utf-8"))
BASE = {
    **F, "steer": 4.5, "way_sd_deg": 15.0, "wiggle_deg": 24.0, "wiggle_mm": 0.024, "between_spread": 0.24,
    "patch_mm": 0.08, "between": 0.039, "lumen_spread": 0.16, "dash_signal": [0.45, 1.0],
    "gap_signal": 0.25, "stroke_mm": 0.075, "gap_mm": [0.010, 0.022], "signal_patch": 0.30,
    "sleeve_artery": 0.026, "sleeve_vein": 0.018, "sleeve_by_lumen": 0.9, "thread_um": 7.0,
    "join_reach": 0.045, "end_taper_mm": 0.30, "end_taper_to": 0.5,
    "simple_every": 0.12, "simple_um": [12.0, 19.0], "simple_mm": [0.12, 0.42], "simple_fork": 0.6,
}
FAMILY = {
    "ha_a": BASE,
    "ha_b": {**BASE, "signal_patch": 0.45, "steer": 3.2, "way_sd_deg": 18.0, "between_spread": 0.30},
}
for name, change in FAMILY.items():
    (HERE / "mine" / f"{name}.json").write_text(json.dumps(change), encoding="utf-8")
base = json.loads((HERE.parent / "makers_1_kit" / "tools" / "trial_camera.json").read_text())
cam = copy.deepcopy(base)
for cut in cam.values():
    cut["display"]["local_background"] = [0.68, 19.5]
    cut["display"]["white"] = 0.48
    cut["smooth_px"] = 0.62
    cut["beam_fwhm_um"] = 9.3
(HERE / "cams" / "band_p.json").write_text(json.dumps(cam), encoding="utf-8")
