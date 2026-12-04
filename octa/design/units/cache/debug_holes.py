import numpy as np
import assemble as A
from scipy import ndimage
import interchange as ix
res = A.make(2001, (0.0, 0.0), 3.0, 0.5)
nodes, seg, out = res["nodes"], res["segments"], res["out"]
lm = ix.lumen_map(nodes, seg, (0, 0), 3.0, (2,), include_connecting=False)
free = ndimage.distance_transform_edt(lm < 0.5) * 2e-3  # mm
lab, n = ndimage.label(free > 0.05)
objs = ndimage.find_objects(lab)
cent = ndimage.center_of_mass(free > 0.05, lab, range(1, n + 1))
size = ndimage.sum(free > 0.05, lab, range(1, n + 1))
order = np.argsort(-size)[:8]
units = out["units"]
for k in order:
    cy_, cx_ = cent[k]
    x = -1.5 + cx_ * 2e-3; y = 1.5 - cy_ * 2e-3
    near = [(round(np.hypot(u["x"] - x, u["y"] - y), 3), u["vtype"], u["pattern"], None if u.get("hub") is None else np.round(u["hub"], 3).tolist(), None if u.get("icp_drain") is None else np.round(u["icp_drain"], 3).tolist()) for u in units if np.hypot(u["x"] - x, u["y"] - y) < 0.15]
    print("hole at", round(x, 3), round(y, 3), "pixels", int(size[k]), "r", np.hypot(x, y).round(2), near)
b = out["bed_nodes"]["icp"]
print("icp mesh nodes", len(b["xy"]), "arterial share", b["arterial"].mean())
links = out["net"].links
m = links["bed"] == 2
print("icp radii um pct", np.percentile(2e3 * links["radius"][m], [50, 90, 99, 100]))
for name in ("svp", "icp", "dcp"):
    m = links["bed"] == {"svp": 1, "icp": 2, "dcp": 3}[name]
    print(name, "radius pct", np.percentile(2e3 * links["radius"][m & (links["role"] != 0)], [5, 50, 90, 99, 100]).round(1))
