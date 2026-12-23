"""Settings of the family ia (comb_v22.py): hc_a whose vessels run out in tapering branches."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
A = json.loads((HERE / "mine" / "hc_a.json").read_text(encoding="utf-8"))
BASE = {**A, "tip_mm": [0.30, 0.65], "end_taper_mm": 0.25, "end_taper_to": 0.7}
FAMILY = {
    "ia_a": BASE,
    "ia_b": {**BASE, "steer": 7.0, "way_sd_deg": 11.0, "wiggle_deg": 18.0, "steer_near": 9.0, "near_mm": 0.4, "stroke_near": 4.0},
}
for name, change in FAMILY.items():
    (HERE / "mine" / f"{name}.json").write_text(json.dumps(change), encoding="utf-8")
