"""na_*: the trees of kb_e with thinner ends, on a bed that is less combed."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
A = json.loads((HERE / "mine" / "kb_e.json").read_text(encoding="utf-8"))
A = {**A, "self_uneven": 0.55, "self_deg": [30.0, 62.0], "self_deg_sd": 13.0, "self_ease_mm": 0.40, "self_beyond_mm": 0.075,
     "self_law": 2.7, "sleeve_patches": 0.7, "sleeve_artery": 0.028, "sleeve_vein": 0.022, "sleeve_by_lumen": 1.2,
     "ways_twigs_um": 999.0, "lumen_held": [0.62, 1.5], "lumen_spread": 0.20}
FAMILY = {
    "na_a": {**A, "steer": 3.5, "steer_patches": 0.7, "period_sd": 0.30, "between_spread": 0.28, "patch_mm": 0.06, "way_sd_deg": 16.0,
             "drop_share": 0.06},
    "na_b": {**A, "steer": 2.4, "steer_patches": 0.9, "period_sd": 0.34, "between_spread": 0.35, "patch_mm": 0.05, "way_sd_deg": 20.0,
             "drop_share": 0.04},
    "na_c": {**A, "steer": 5.0, "steer_patches": 0.5, "period_sd": 0.26, "between_spread": 0.24, "patch_mm": 0.07, "way_sd_deg": 14.0,
             "drop_share": 0.10},
}
for name, change in FAMILY.items():
    (HERE / "mine" / f"{name}.json").write_text(json.dumps(change), encoding="utf-8")
