"""ca_*: sharper cameras for pictures that then go the way of a print (up to 1024 pixels and back)."""
import copy
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
base = json.loads((HERE / "cams" / "band_p.json").read_text())
for name, smooth, share, sigma, beam, scale in (
    ("ca_1", 0.30, 0.68, 19.5, 9.3, 0.036),
    ("ca_2", 0.42, 0.68, 19.5, 9.3, 0.036),
    ("ca_3", 0.42, 0.74, 19.5, 9.3, 0.036),
    ("ca_4", 0.30, 0.74, 19.5, 8.6, 0.036),
    ("ca_5", 0.52, 0.69, 19.5, 9.3, 0.036),
):
    cam = copy.deepcopy(base)
    for cut in cam.values():
        cut["display"]["local_background"] = [share, sigma]
        cut["noise0"].update({"corr_fast_px": 0.85, "corr_slow_px": 0.60, "scale": scale})
        cut["smooth_px"], cut["beam_fwhm_um"] = smooth, beam
    (HERE / "cams" / f"{name}.json").write_text(json.dumps(cam), encoding="utf-8")
