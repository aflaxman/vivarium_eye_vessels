"""Settings of the family fc: fa with lines far enough apart that the camera parts them."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
F = json.loads((HERE / "mine" / "fa_a.json").read_text(encoding="utf-8"))
F = {**F, "wander_deg": 16.0, "wander_mm": 0.08, "between_spread": 0.16, "thread_um": 6.6}
FAMILY = {
    "fc_a": {**F, "between": 0.040},
    "fc_b": {**F, "between": 0.047},
    "fc_c": {**F, "between": 0.054},
}
for name, change in FAMILY.items():
    (HERE / "mine" / f"{name}.json").write_text(json.dumps(change), encoding="utf-8")
    print(name)
