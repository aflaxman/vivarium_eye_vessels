"""A narrower design about the settings that the third search gave."""
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
before = json.loads((HERE / "p3.json").read_text())
best = json.loads((HERE / "best_p3a.json").read_text())
best["fine_tree_even"] = 12
PLACE = {"local_share": lambda s: s["cam.display.local_background"][0], "local_um": lambda s: s["cam.display.local_background"][1],
         "sleeve": lambda s: s["line_beyond_artery"] / 0.018, "run": lambda s: s["fine_tree_run_low"] / 0.28,
         "clear": lambda s: s["fine_tree_clear_short"] / 0.026, "rim_wide": lambda s: s["fine_tree_rim_lumen"] / 1.15,
         "rise": lambda s: s["layer.rise_svp"][0]}
vary = {}
for name, (how, centre, sd, least, most) in before["vary"].items():
    at = float(PLACE[name](best) if name in PLACE else best[name])
    # room to go on where the search stopped at its limit
    span = (most - least) if how == "lin" else 0.0
    vary[name] = [how, at, 0.7 * sd, least if how == "log" else max(least, at - 3 * sd), most * (1.2 if how == "log" else 1.0)]
vary["fine_tree_wind"][1] = 8.0
design = {"base": best, "eyes": before["eyes"], "seed": 64, "spread": 1.0, "vary": vary}
(HERE / "p4.json").write_text(json.dumps(design, indent=1), encoding="utf-8")
print(len(vary), "settings vary")
