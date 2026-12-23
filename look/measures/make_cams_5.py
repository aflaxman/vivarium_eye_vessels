"""band_xK: band_p's display with the grain of the dark centre of the prints and less at the finest scale."""
import copy
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
base = json.loads((HERE / "cams" / "band_p.json").read_text())
for name, smooth, fast, slow, share, sigma, beam in (
    ("band_x1", 0.70, 0.90, 0.70, 0.68, 19.5, 9.3),
    ("band_x2", 0.70, 0.90, 0.70, 0.72, 19.5, 9.3),
    ("band_x3", 0.62, 0.90, 0.70, 0.72, 18.0, 9.3),
):
    cam = copy.deepcopy(base)
    for cut in cam.values():
        cut["display"]["local_background"] = [share, sigma]
        cut["noise0"].update({"corr_fast_px": fast, "corr_slow_px": slow})
        cut["smooth_px"], cut["beam_fwhm_um"] = smooth, beam
    (HERE / "cams" / f"{name}.json").write_text(json.dumps(cam), encoding="utf-8")
