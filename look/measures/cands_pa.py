"""pa_a, pa_b: beds between kb_e (combed) and na_c, na_a (uneven net), with the trees of na_a."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
A = json.loads((HERE / "mine" / "na_a.json").read_text(encoding="utf-8"))
FAMILY = {
    "pa_a": {**A, "steer": 5.6, "steer_patches": 0.4, "period_sd": 0.23, "between_spread": 0.21, "patch_mm": 0.075, "way_sd_deg": 13.5,
             "drop_share": 0.08, "thread_um": 8.8},
    "pa_b": {**A, "steer": 4.4, "steer_patches": 0.6, "period_sd": 0.27, "between_spread": 0.25, "patch_mm": 0.065, "way_sd_deg": 15.0,
             "drop_share": 0.08, "thread_um": 8.8},
}
for name, change in FAMILY.items():
    (HERE / "mine" / f"{name}.json").write_text(json.dumps(change), encoding="utf-8")
