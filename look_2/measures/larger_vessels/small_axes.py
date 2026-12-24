import sys, time, copy
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p")
from search15 import *
design = json.loads(open("design21.json").read()); x = drawn15(design, 1, 0); p, c = split15(design, x); state, nodes = eye("12"); got = []
for axes in (None, (4.6, 4.6)):
    s = state if axes is None else {**state, "params": {**state["params"], "fine_axes": axes}}
    t = time.time(); made = capillaries.network(s, nodes, (0.0, 0.0), 3.0, {"side_trees": 1, **p}); print(axes, "network", round(time.time() - t, 1), len(made[1]), flush=True); got.append(made)
a, b = got; print("same tables", a[0].equals(b[0]), a[1].equals(b[1]))
import numpy as np
q = [m[0][["x", "y"]].to_numpy(float) for m in got]; r = [set(map(tuple, np.round(v[(np.abs(v) < 1.5).all(1)], 6))) for v in q]; print("nodes in the field", len(r[0]), len(r[1]), "in both", len(r[0] & r[1]))
