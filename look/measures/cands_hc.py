"""Settings of the family hc (comb_v21.py): hb with a ground nearly as bright as the small twigs."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
A = json.loads((HERE / "mine" / "hb_b.json").read_text(encoding="utf-8"))
BASE = {
    **A, "dash_signal": [0.8, 1.0], "gap_signal": 0.35, "signal_patch": 0.12, "thread_um": 8.4,
    "stroke_widest_um": 11.0, "between": 0.038, "simple_um": [10.5, 16.0], "simple_end_um": 7.8,
    "second_from_um": 8.2, "signal_until_um": 12.0,
}
FAMILY = {
    "hc_a": BASE,
    "hc_b": {**BASE, "thread_um": 7.8, "between": 0.036, "wiggle_deg": 24.0, "steer": 5.0},
    "hc_c": {**BASE, "wander_deg": 14.0, "wander_mm": 0.09, "steer_near": 9.0, "near_mm": 0.35, "stroke_near": 5.0,
             "gap_signal": 0.25, "stroke_mm": 0.09},
}
for name, change in FAMILY.items():
    (HERE / "mine" / f"{name}.json").write_text(json.dumps(change), encoding="utf-8")
