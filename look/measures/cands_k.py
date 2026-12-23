"""ka_a, ka_b, ka_c: the ground of hc_a with branches of every size by one rule."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
A = json.loads((HERE / "mine" / "hc_a.json").read_text(encoding="utf-8"))
A = {**A, "twigs_from": "self", "own_from_um": 20.0, "end_taper_mm": 0.25, "end_taper_to": 0.8, "tip_mm": [0.0, 0.0],
     "second_rounds": 0}
FAMILY = {
    "ka_a": A,
    "ka_b": {**A, "ways_twigs_um": 11.0},
    "ka_c": {**A, "own_from_um": 0.0},
}
for name, change in FAMILY.items():
    (HERE / "mine" / f"{name}.json").write_text(json.dumps(change), encoding="utf-8")
