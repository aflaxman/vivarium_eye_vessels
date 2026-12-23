"""Settings of the family wm (comb_v16.py): a ground of short, curled, closely set strokes without a
long order, on the vessels of aax_c."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
A = json.loads((HERE.parent / "sheet1" / "cands" / "aax_c.json").read_text(encoding="utf-8"))
MAZE = {"steer": 1.5, "steer_near": 4.0, "steer_wall": 1.0, "way_sd_deg": 30.0, "period_sd": 0.28,
        "wander_deg": 35.0, "wander_mm": 0.03, "between": 0.034}
FAMILY = {
    "wm_a": {**A, **MAZE},
    "wm_b": {**A, **MAZE, "steer": 0.6, "steer_wall": 0.5, "wander_deg": 50.0, "between": 0.032},
    "wm_c": {**A, **MAZE, "steer": 2.5, "way_sd_deg": 22.0, "wander_deg": 25.0, "between": 0.034, "period_sd": 0.33},
}
for name, change in FAMILY.items():
    (HERE / "mine" / f"{name}.json").write_text(json.dumps(change), encoding="utf-8")
    print(name)
