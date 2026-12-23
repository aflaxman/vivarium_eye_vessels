"""Settings of the family hb (comb_v21.py): ha with a brighter ground."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
A = json.loads((HERE / "mine" / "ha_a.json").read_text(encoding="utf-8"))
BASE = {
    **A, "dash_signal": [0.72, 1.0], "gap_signal": 0.35, "signal_patch": 0.14, "thread_um": 7.6,
    "between": 0.040, "simple_end_um": 7.2, "simple_um": [11.0, 17.0], "second_from_um": 7.8,
    "simple_mm": [0.14, 0.50], "sleeve_artery": 0.022, "sleeve_vein": 0.015,
}
FAMILY = {
    "hb_a": BASE,
    "hb_b": {**BASE, "steer": 6.0, "way_sd_deg": 13.0, "wiggle_deg": 20.0, "between_spread": 0.18},
    "hb_c": {**BASE, "dash_signal": [0.85, 1.0], "gap_signal": 0.5, "signal_patch": 0.08, "thread_um": 7.2},
}
for name, change in FAMILY.items():
    (HERE / "mine" / f"{name}.json").write_text(json.dumps(change), encoding="utf-8")
