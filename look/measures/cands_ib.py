"""Settings of the family ib (comb_v22.py): ia_a with ways that hold farther."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
A = json.loads((HERE / "mine" / "ia_a.json").read_text(encoding="utf-8"))
BASE = {
    **A, "steer": 7.0, "way_sd_deg": 11.0, "wiggle_deg": 17.0, "wander_deg": 8.0, "wander_mm": 0.13, "smooth_ways": 0.09,
    "ways_from_um": 16.0, "lean": 0.9, "between_spread": 0.22, "simple_every": 0.15, "second_every": 0.085,
}
FAMILY = {"ib_a": BASE, "ib_b": {**BASE, "wiggle_deg": 24.0, "wiggle_mm": 0.020, "steer": 9.0, "way_sd_deg": 10.0}}
for name, change in FAMILY.items():
    (HERE / "mine" / f"{name}.json").write_text(json.dumps(change), encoding="utf-8")
