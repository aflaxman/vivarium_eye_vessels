"""band_t, band_u: a smaller share of the local background, a softer grain."""
import copy
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
base = json.loads((HERE / "cams" / "band_p.json").read_text())
for name, (share, white, fast, slow, smooth) in {
    "band_t": (0.60, 0.48, 0.9, 0.7, 0.62),
    "band_u": (0.56, 0.50, 0.9, 0.7, 0.58),
}.items():
    cam = copy.deepcopy(base)
    for cut in cam.values():
        cut["display"]["local_background"] = [share, 19.5]
        cut["display"]["white"] = white
        cut["noise0"].update({"corr_fast_px": fast, "corr_slow_px": slow})
        cut["smooth_px"] = smooth
    (HERE / "cams" / f"{name}.json").write_text(json.dumps(cam), encoding="utf-8")
