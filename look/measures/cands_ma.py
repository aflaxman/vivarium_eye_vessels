"""ma_*: the trees of kb_e on a ground with straighter lines, more holes and no signals."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
A = json.loads((HERE / "mine" / "kb_e.json").read_text(encoding="utf-8"))
G = {"dash_signal": [1.0, 1.0], "gap_signal": 1.0, "signal_patch": 0.0, "drop_share": 0.10, "lumen_held": [0.62, 1.45],
     "lumen_spread": 0.18, "steer": 8.0, "smooth_ways": 0.10, "ways_from_um": 16.0, "wander_deg": 7.0, "wander_mm": 0.16,
     "wiggle_deg": 14.0, "stray_um": 4.0, "thread_um": 8.0}
FAMILY = {
    "ma_a": {**A, **G, "ways_twigs_um": 999.0},
    "ma_b": {**A, **G, "ways_twigs_um": 11.0},
    "ma_c": {**A, **G, "ways_twigs_um": 999.0, "dash_signal": [0.8, 1.0], "gap_signal": 0.35, "signal_patch": 0.12},
}
for name, change in FAMILY.items():
    (HERE / "mine" / f"{name}.json").write_text(json.dumps(change), encoding="utf-8")
