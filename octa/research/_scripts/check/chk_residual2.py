"""The residual of the layer-0 experiment with the cup rule switched off as well, and by
where the added rows hang (on terminals of the table or elsewhere)."""
import json
import numpy as np
from chk_tables import stand_in, plain
from vivarium_eye_vessels.vnv import observation

off = {"edge_jitter_px": 0.0, "edge_slow_px": 0.0, "rim_stop_thin": 0.0, "rim_stop_wide": 0.0, "vis_sigma": 0.0, "wander_px": 0.0, "cup_depth": 0.0}
res = {}
tables = {"all_rows": stand_in(), "rows_not_on_terminals": stand_in(only="not_on_terminals"), "rows_on_terminals": stand_in(only="on_terminals")}
for frame in ("07_h", "12_h"):
    a = observation.render(plain, frame, 5, params=off)["all"]
    res[frame] = {"vessel_pixels": int(a.sum())}
    for name, t in tables.items():
        res[frame][name] = int((observation.render(t, frame, 5, params=off)["all"] != a).sum())
print(json.dumps(res, indent=1))
