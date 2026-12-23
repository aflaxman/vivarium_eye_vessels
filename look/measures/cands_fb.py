"""Settings of the family fb: fa with lines that lie closer and hold their way farther."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
F = json.loads((HERE / "mine" / "fa_a.json").read_text(encoding="utf-8"))
FAMILY = {
    "fb_a": {**F, "between": 0.028, "wander_deg": 14.0, "wander_mm": 0.09, "thread_um": 6.0},
    "fb_b": {**F, "between": 0.030, "steer": 9.0, "way_sd_deg": 10.0, "wander_deg": 14.0, "wander_mm": 0.09,
             "between_spread": 0.22, "thread_um": 6.0, "smooth_ways": 0.05},
}
for name, change in FAMILY.items():
    (HERE / "mine" / f"{name}.json").write_text(json.dumps(change), encoding="utf-8")
    print(name)
