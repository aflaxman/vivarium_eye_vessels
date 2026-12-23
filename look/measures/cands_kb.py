"""kb_*: calmer branches: slimmer, flatter, fewer hooks."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
A = json.loads((HERE / "mine" / "ka_b.json").read_text(encoding="utf-8"))
A = {**A, "self_law": 3.0, "self_beyond_mm": 0.045, "self_deg": [32.0, 66.0], "self_wind_deg": 6.0, "self_back": 0.07,
     "self_every": 0.12, "self_every_twig": 0.065}
FAMILY = {
    "kb_a": A,
    "kb_b": {**A, "own_from_um": 18.0, "self_mm": [0.06, 0.80], "self_power": 1.6, "self_per_um": 0.028},
    "kb_c": {**A, "ways_twigs_um": 999.0},
    "kb_d": {**A, "lean": 1.6, "lean_mm": 0.08, "steer": 5.0, "wander_deg": 14.0, "wander_mm": 0.09},
}
for name, change in FAMILY.items():
    (HERE / "mine" / f"{name}.json").write_text(json.dumps(change), encoding="utf-8")
