"""How long the fine trees of an eye are along their course (the halo has to hold the longest)."""
import json, sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import numpy as np
import chain
from vivarium_eye_vessels.retina import capillaries
s = json.load(open(sys.argv[1]))
kept = capillaries._STEPS
def whole(build):
    held["trees"] = chain.GROWN_TREES(build)
    raise StopIteration
for eye in sys.argv[2:]:
    held = {}
    capillaries._grown_fine_trees = whole
    try:
        chain.built(eye, s, whole=True)
    except StopIteration:
        pass
    t = held["trees"]
    f = t.forest
    per = np.zeros(int(f.tree.max()) + 1); np.maximum.at(per, f.tree, f.along)
    away = np.hypot(f.x - f.port_x[f.tree], f.y - f.port_y[f.tree])
    ext = np.zeros_like(per); np.maximum.at(ext, f.tree, away)
    print(eye, "farthest from the port", np.round(np.sort(ext)[-8:], 2))
    print(eye, "trees", len(per), "longest", np.round(np.sort(per)[-6:], 2), "nodes", len(f.x), "record", f.record, flush=True)
