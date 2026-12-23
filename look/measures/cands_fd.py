"""Settings of the family fd: fc_a with ways that turn more slowly."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
F = json.loads((HERE / "mine" / "fc_a.json").read_text(encoding="utf-8"))
FAMILY = {
    "fd_a": {**F, "wander_deg": 12.0, "wander_mm": 0.12, "smooth_ways": 0.06, "steer": 8.0, "way_sd_deg": 10.0,
             "steer_patches": 0.3},
    "fd_b": {**F, "wander_deg": 8.0, "wander_mm": 0.12, "smooth_ways": 0.09, "steer": 7.0, "way_sd_deg": 11.0,
             "ways_from_um": 16.0, "lean": 0.0},
}
for name, change in FAMILY.items():
    (HERE / "mine" / f"{name}.json").write_text(json.dumps(change), encoding="utf-8")
    print(name)
