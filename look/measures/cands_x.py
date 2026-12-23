"""Settings of the family wx (comb_v17.py): simple twigs that thin into the ground, the eye's own
thin vessels thinning into it too, and a labyrinth of short pieces."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
A = json.loads((HERE.parent / "sheet1" / "cands" / "aax_c.json").read_text(encoding="utf-8"))
BASE = {
    **A, "steer": 1.5, "steer_near": 4.0, "steer_wall": 0.5, "way_sd_deg": 28.0, "period_sd": 0.28,
    "wander_deg": 35.0, "wander_mm": 0.03, "between": 0.033, "twigs_from": "simple", "lean": 0.5,
    "beside_twig": 0.15, "lumen_spread": 0.10, "steep_knee_um": 26.0, "steep_power": 1.55,
    "steep_floor_um": 5.8, "end_taper_mm": 0.2, "end_taper_to": 0.8, "kink_um": 12.0, "bend_um": 10.0,
    "twig_least_um": 5.8, "thread_um": 5.7,
}
FAMILY = {
    "wx_a": BASE,
    "wx_b": {**BASE, "steer": 0.8, "wander_deg": 50.0, "between": 0.031, "way_sd_deg": 32.0},
    "wx_c": {**BASE, "simple_every": 0.10, "simple_um": [8.5, 12.0], "steep_knee_um": 30.0},
}
for name, change in FAMILY.items():
    (HERE / "mine" / f"{name}.json").write_text(json.dumps(change), encoding="utf-8")
    print(name)
