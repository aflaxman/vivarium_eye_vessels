"""Settings of the family fg (comb_v20.py): ff_a with ways that hold farther and fuller lines."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
F = json.loads((HERE / "mine" / "ff_a.json").read_text(encoding="utf-8"))
BASE = {**F, "smooth_ways": 0.09, "wander_deg": 8.0, "wiggle_deg": 15.0, "thread_um": 7.4, "between": 0.041,
        "ways_from_um": 15.0, "lumen_spread": 0.08}
FAMILY = {
    "fg_a": BASE,
    "fg_b": {**BASE, "steer": 9.0, "way_sd_deg": 10.0, "wiggle_deg": 18.0, "simple_every": 0.16, "second_every": 0.09},
}
for name, change in FAMILY.items():
    (HERE / "mine" / f"{name}.json").write_text(json.dumps(change), encoding="utf-8")
