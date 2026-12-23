"""Settings of the family ff (comb_v20.py): fe_a with more and brighter small trees."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
F = json.loads((HERE / "mine" / "fe_a.json").read_text(encoding="utf-8"))
TREES = {
    **F, "simple_um": [13.0, 20.0], "simple_mm": [0.15, 0.55], "simple_end_um": 8.0, "simple_fork": 0.75,
    "simple_every": 0.13, "simple_of_wall": 0.85, "second_rounds": 2, "second_every": 0.075,
    "second_mm": [0.06, 0.22], "second_from_um": 8.4, "second_share": 0.92, "simple_clear": 0.055,
    "second_clear": 0.034, "end_taper_mm": 0.45, "end_taper_to": 0.45, "smooth_ways": 0.06,
    "wander_deg": 9.0,
}
FAMILY = {
    "ff_a": TREES,
    "ff_b": {**TREES, "between": 0.038, "thread_um": 6.2, "lumen_spread": 0.16},
    "ff_c": {**TREES, "simple_from_um": 12.0, "simple_every": 0.17, "simple_mm": [0.2, 0.7]},
}
for name, change in FAMILY.items():
    (HERE / "mine" / f"{name}.json").write_text(json.dumps(change), encoding="utf-8")
