"""Settings of the family fa (comb_v19.py): strands side by side, across from vessel to vessel,
turning slowly; vessels and twigs that run out like a fern."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
A = json.loads((HERE.parent / "sheet1" / "cands" / "aax_c.json").read_text(encoding="utf-8"))
BASE = {
    **A, "ways_from_um": 13.0, "tip_fan": 0.0, "lean": 0.15, "steer": 7.0, "steer_near": 7.0,
    "steer_wall": 1.0, "way_sd_deg": 11.0, "wander_deg": 16.0, "wander_mm": 0.075, "period_sd": 0.20,
    "between": 0.033, "thread_um": 6.3, "lumen_spread": 0.10, "beside_twig": 0.10,
    "twigs_from": "simple", "simple_every": 0.12, "simple_um": [11.0, 17.0], "simple_mm": [0.12, 0.36],
    "simple_fork": 0.55, "simple_clear": 0.05, "simple_of_wall": 0.8, "simple_deg": [50.0, 80.0],
    "simple_end_um": 6.6, "second_rounds": 1, "second_every": 0.07, "second_mm": [0.05, 0.16],
    "steep_knee_um": 28.0, "steep_power": 1.5, "steep_floor_um": 6.6, "end_taper_mm": 0.35,
    "end_taper_to": 0.55, "kink_um": 14.0, "bend_um": 11.0, "twig_least_um": 6.6,
    "join_reach": 0.03,
}
FAMILY = {
    "fa_a": BASE,
    "fa_b": {**BASE, "steer": 4.5, "way_sd_deg": 14.0, "wander_deg": 20.0, "wander_mm": 0.06},
    "fa_c": {**BASE, "ways_from_um": 9.0, "rounds": 2, "steer": 5.0, "way_sd_deg": 13.0},
}
for name, change in FAMILY.items():
    (HERE / "mine" / f"{name}.json").write_text(json.dumps(change), encoding="utf-8")
    print(name)
