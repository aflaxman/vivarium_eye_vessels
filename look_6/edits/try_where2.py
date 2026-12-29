import sys, json, os, pickle, warnings
S = "SCRATCH"; warnings.filterwarnings("ignore")
sys.path[:0] = [S + "/next/src"]
import numpy as np
from vivarium_eye_vessels.retina import capillaries as c, lines, network, tissue
e = 203
state = pickle.load(open(f"/dev/shm/d/states/eye_{e}.pkl", "rb")); nodes = network.vessel_network(state, e)
state = {**state, "params": {**state["params"], "fine_axes": (3.6, 3.6)}}
fx, fy = np.clip(0.12 * np.random.default_rng([13, e]).normal(size=2), -0.3, 0.3)
b = c._begin(state, nodes, (float(fx), float(fy)), 3.0, {"side_trees": 1}, None, None, False, None)
for step in c._STEPS[:5]: b = step(b)
more = json.load(open("/dev/shm/d/jobs_v/LP.json")); lines.ROUTE = more.pop("route"); b.params.update(c._in_force({"side_trees": 1, **more}))
old = lines._woven
def look(ls, key, banks, links, n, outside=None):
    print("outside given:", outside is not None, "keys", sorted(n)); off = outside(ls.x, ls.y); print("outside", np.percentile(off, [0, 5, 25, 50, 75, 95, 100]).round(3))
    f = tissue.waves(key, tissue.STREAMS["line_left_out"], (0.4, 1.0), 48, component=31); v = tissue.noise(np.c_[ls.x, ls.y], f); print("noise", np.percentile(v, [5, 25, 50, 75, 95]).round(2))
    r = old(ls, key, banks, links, n, outside); print("result", r); os._exit(0)
lines._woven = look
for step in c._STEPS[5:]: b = step(b)
