"""Settings of the family wy (comb_v18.py): ways across, by the larger vessels alone, no fans."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
A = json.loads((HERE.parent / "sheet1" / "cands" / "aax_c.json").read_text(encoding="utf-8"))
X = json.loads((HERE / "mine" / "wx_a.json").read_text(encoding="utf-8"))
WAYS = {
    "ways_from_um": 13.0, "tip_fan": 0.0, "lean": 0.35, "steer": 3.2, "steer_near": 4.0,
    "steer_wall": 0.6, "way_sd_deg": 18.0, "wander_deg": 24.0, "wander_mm": 0.035, "period_sd": 0.25,
    "between": 0.034,
}
SIMPLE = {
    **X, **WAYS, "simple_um": [10.0, 16.0], "simple_mm": [0.12, 0.42], "simple_every": 0.16,
    "simple_fork": 0.65,
}
FAMILY = {
    "wy_a": {**A, **WAYS, "beside_twig": 0.2, "steep_knee_um": 30.0, "steep_power": 1.5, "steep_floor_um": 6.0,
             "lumen_spread": 0.10, "twig_forks_apart": 0.05},
    "wy_b": SIMPLE,
    "wy_c": {**SIMPLE, "steer": 5.0, "way_sd_deg": 14.0, "wander_deg": 20.0, "wander_mm": 0.045},
}
for name, change in FAMILY.items():
    (HERE / "mine" / f"{name}.json").write_text(json.dumps(change), encoding="utf-8")
    print(name)
