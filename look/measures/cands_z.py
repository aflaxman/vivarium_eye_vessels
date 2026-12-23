"""Settings of the family wz (comb_v19.py): twigs upon twigs; the ground stands on them at a slant."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
C = json.loads((HERE / "mine" / "wy_c.json").read_text(encoding="utf-8"))
TREES = {
    **C, "second_rounds": 2, "simple_every": 0.13, "simple_um": [11.0, 18.0], "simple_mm": [0.12, 0.50],
    "simple_fork": 0.7, "simple_clear": 0.05, "simple_of_wall": 0.8, "simple_deg": [45.0, 80.0],
    "beside_twig": 0.12,
}
FAMILY = {
    # the ways by the larger vessels alone
    "wz_a": TREES,
    # the ways by every vessel and twig, side by side beyond a tip, leaning to the tips
    "wz_b": {**TREES, "ways_from_um": 0.0, "lean": 0.8, "lean_mm": 0.10},
    # the same with less order
    "wz_c": {**TREES, "ways_from_um": 0.0, "lean": 0.8, "lean_mm": 0.10, "steer": 3.0, "way_sd_deg": 18.0,
             "wander_deg": 26.0, "wander_mm": 0.035},
}
for name, change in FAMILY.items():
    (HERE / "mine" / f"{name}.json").write_text(json.dumps(change), encoding="utf-8")
    print(name)
