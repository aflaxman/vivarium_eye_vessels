import numpy as np
import field as F, layers as L
from plan import eye_plan
plan = eye_plan(57); eye = plan["traits"]
c = tuple(eye["disc"])
out = F.build(57, c, 4.5, 0.6)
b = out["bed_nodes"]
for name in b:
    xy = b[name]["xy"]
    m = (xy[:, 0] > 6.2) & (xy[:, 0] < 7.0) & (xy[:, 1] > -1.6) & (xy[:, 1] < -0.9)
    print(name, "mesh nodes in the corner", m.sum(), "per mm2", m.sum() / (0.8 * 0.7))
us = [u for u in out["units"] if 6.2 < u["x"] < 7.0 and -1.6 < u["y"] < -0.9]
print("units in corner", [(u["vtype"], u["pattern"], round(u["x"], 2), round(u["y"], 2), len(u["svp_places"])) for u in us])
x = np.linspace(6.2, 7.0, 5); y = np.full(5, -1.3)
print("nfl um", (1e3 * L.nfl_thickness(x, y, eye)).round(1), "inner", (1e3 * L.layers(x, y, eye)["inner"]).round(1))
import beds
print("svp fall factor at corner", beds._piecewise(np.hypot(x, y), beds.PARAMS["svp_fall"]))
