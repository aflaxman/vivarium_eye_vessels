"""Two cameras a little crisper than band_p, and ja_a with a brighter, more even ground."""
import copy
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
base = json.loads((HERE.parent / "makers_1_kit" / "tools" / "trial_camera.json").read_text())
for name, (background, white, smooth, beam) in {
    "band_q": ([0.68, 19.0], 0.49, 0.52, 9.0),
    "band_r": ([0.74, 20.0], 0.45, 0.55, 9.0),
}.items():
    cam = copy.deepcopy(base)
    for cut in cam.values():
        cut["display"]["local_background"] = background
        cut["display"]["white"] = white
        cut["smooth_px"] = smooth
        cut["beam_fwhm_um"] = beam
    (HERE / "cams" / f"{name}.json").write_text(json.dumps(cam), encoding="utf-8")
A = json.loads((HERE / "mine" / "ja_a.json").read_text(encoding="utf-8"))
FAMILY = {
    "jd_a": {**A, "drop_share": 0.09, "dash_signal": [1.0, 1.0], "gap_signal": 1.0, "signal_patch": 0.0,
             "between_spread": 0.16, "lumen_spread": 0.20, "thread_um": 7.4, "between": 0.037, "steer": 8.0},
    "jd_b": {**A, "drop_share": 0.09, "dash_signal": [1.0, 1.0], "gap_signal": 1.0, "signal_patch": 0.0,
             "between_spread": 0.16, "lumen_spread": 0.20, "thread_um": 7.4, "between": 0.037, "steer": 8.0,
             "kink_um": 14.0, "bend_um": 10.0, "steep_knee_um": 28.0},
}
for name, change in FAMILY.items():
    (HERE / "mine" / f"{name}.json").write_text(json.dumps(change), encoding="utf-8")
