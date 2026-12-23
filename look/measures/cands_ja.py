"""Settings of the family ja (comb_v23.py): strands that stray on their own, gaps, few feet, long twigs."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
A = json.loads((HERE / "mine" / "ib_a.json").read_text(encoding="utf-8"))
OWN_AS_IS = {"kink_um": 0.0, "bend_um": 0.0, "steep_knee_um": 0.0}
BASE = {
    **A, **OWN_AS_IS, "end_taper_mm": 0.3, "end_taper_to": 0.65, "tip_mm": [0.30, 0.65],
    "second_rounds": 1, "second_every": 0.11, "second_mm": [0.07, 0.24], "simple_every": 0.20,
    "simple_mm": [0.18, 0.50], "simple_um": [10.5, 15.0], "simple_end_um": 7.2, "simple_fork": 0.45,
    "foot_apart": 0.085, "sleeve_artery": 0.030, "sleeve_vein": 0.022, "sleeve_by_lumen": 1.2,
    "drop_share": 0.13, "stray_um": 6.0, "lumen_spread": 0.22, "lumen_held": [0.62, 1.45],
    "dash_signal": [0.85, 1.0], "gap_signal": 0.5, "signal_patch": 0.08, "between": 0.036, "thread_um": 7.6,
    "stroke_widest_um": 12.0,
}
FAMILY = {
    "ja_a": BASE,
    "ja_b": {**BASE, "stray_um": 9.0, "drop_share": 0.20, "between": 0.033},
    "ja_c": {**BASE, "steer": 4.5, "way_sd_deg": 15.0, "stray_um": 7.0},
}
for name, change in FAMILY.items():
    (HERE / "mine" / f"{name}.json").write_text(json.dumps(change), encoding="utf-8")
