import pickle, sys
import numpy as np
sys.path.insert(0, sys.argv[1])
from vivarium_eye_vessels.retina import capillaries, wiring, bed_params
eye = pickle.load(open(sys.argv[2], "rb"))
state, nodes = eye["state"], eye["nodes"]
if not nodes.attrs: nodes.attrs.update(eye["attrs"])
for keep in ((15.0, 23.5), (18.0, 18.0), (18.0, 23.5)):
    p = bed_params.parameters({"keep_um": keep})
    plan = wiring.eye_plan(state, nodes, p, capillaries.eye_layers(state), wiring.drawn_table)
    t = plan.table
    names = list(t) if isinstance(t, dict) else list(t.columns)
    x, y, par, r = (np.asarray(t[k]) for k in ("x", "y", "parent", "radius"))
    seg = np.asarray(t["segment"]) if "segment" in names else None
    kids = np.bincount(par[par >= 0], minlength=len(x))
    ends = (kids == 0) & (par >= 0)
    box = (np.abs(x) < 1.5) & (np.abs(y) < 1.5)
    stem = np.asarray(t["stem"]) if "stem" in names else np.zeros(len(x), bool)
    long = np.where(par >= 0, np.hypot(x - x[par], y - y[par]), 0)
    print(keep, names, "rows in field", int(box.sum()), "ends", int((ends & box).sum()), "stem rows", int((stem.astype(bool) & box).sum()),
          "stem mm", round(float(long[stem.astype(bool) & box].sum()), 2), "kept mm", round(float(long[~stem.astype(bool) & box].sum()), 2),
          "lumen of ends", np.round(2000 * np.quantile(r[ends & box], (0.1, 0.5, 0.9)), 1))
