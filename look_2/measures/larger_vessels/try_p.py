import sys, time, pickle
sys.path[:0] = ["/dev/shm/look2/src_p", "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from vivarium_eye_vessels.retina import wiring, bed_params, tissue, layers
from vivarium_eye_vessels.retina.layers import Layers
import os
os.environ["LOOK2_SRC"] = "/dev/shm/look2/src_p"
from check14 import any_eye
state, nodes = any_eye("12")
p = bed_params.parameters({"side_trees": 1})
from vivarium_eye_vessels.retina import capillaries
b = capillaries._begin(state, nodes, (0.0, 0.0), 3.0, {"side_trees": 1}, None, None, False, None)
b = capillaries._plan_of_the_eye(b); m = wiring._meander(nodes, b.plan.layers, b.params)
print("eddies", m.eddies.shape, np.round(m.eddies[:5], 2).tolist(), "turn sd", m.eddies[:, 2].std(), "width", np.percentile(m.eddies[:, 3], (0, 50, 100)))
# one-to-one: the sign of the area of small triangles
r = np.random.default_rng(0); q = r.uniform(-3.2, 3.2, (200000, 2)); h = 1e-5
x0, y0 = m.eddied(q[:, 0].copy(), q[:, 1].copy()); x1, y1 = m.eddied(q[:, 0] + h, q[:, 1].copy()); x2, y2 = m.eddied(q[:, 0].copy(), q[:, 1] + h)
det = ((x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)) / h**2; print("area kept: least, mean, greatest", det.min(), det.mean(), det.max())
f = b.plan.layers; a = np.linspace(-np.pi, np.pi, 360); 
z = np.column_stack([np.cos(a), np.sin(a)]) * f.zone_radius(a)[:, None] if hasattr(f, "zone_radius") else None
if z is not None:
    zx, zy = m.eddied(z[:, 0].copy(), z[:, 1].copy()); print("moved at the edge of the zone, um", 1000 * np.percentile(np.hypot(zx - z[:, 0], zy - z[:, 1]), (50, 90, 100)))
