"""ib_a with groups of its rules switched off: which are worth their code?"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
A = json.loads((HERE / "mine" / "ib_a.json").read_text(encoding="utf-8"))
SIGNALS_OFF = {"dash_signal": [1.0, 1.0], "gap_signal": 1.0, "signal_patch": 0.0}
OWN_AS_IS = {"kink_um": 0.0, "bend_um": 0.0, "steep_knee_um": 0.0, "end_taper_mm": 0.0}
FAMILY = {
    "ab_1": {**A, **SIGNALS_OFF},
    "ab_2": {**A, **OWN_AS_IS},
    "ab_3": {**A, **SIGNALS_OFF, **OWN_AS_IS, "second_rounds": 1, "lumen_spread": 0.10},
}
for name, change in FAMILY.items():
    (HERE / "mine" / f"{name}.json").write_text(json.dumps(change), encoding="utf-8")
