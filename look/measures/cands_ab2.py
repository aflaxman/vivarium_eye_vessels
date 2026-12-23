"""What of na_a a port needs: own vessels untouched (oa), no loss of signal in thin vessels and no blur
along the fast axis (camera band_w), the deeper beds in full (built with the factor 1)."""
import copy
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
A = json.loads((HERE / "mine" / "na_a.json").read_text(encoding="utf-8"))
(HERE / "mine" / "oa_a.json").write_text(json.dumps({**A, "kink_um": 0.0, "bend_um": 0.0, "steep_knee_um": 0.0, "steep_power_up": 1.0,
                                                      "end_taper_mm": 0.0}), encoding="utf-8")
cam = json.loads((HERE / "cams" / "band_v.json").read_text())
plain = copy.deepcopy(cam)
for cut in plain.values():
    cut.pop("flicker", None)
(HERE / "cams" / "band_w.json").write_text(json.dumps(plain), encoding="utf-8")
