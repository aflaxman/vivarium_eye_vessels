import os, sys, time
os.environ["LOOK2_SRC"] = "/dev/shm/look2/src_r"; sys.path[:0] = ["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p", "/dev/shm/look2"]
from search32 import *
from vivarium_eye_vessels.retina import interchange
design = json.loads(Path(sys.argv[1]).read_text()); x = {n: v[1] for n, v in design["vary"].items()}; p, c = split15(design, x); e = "2001"
state, nodes = any_eye(e); state = {**state, "params": {**state["params"], "fine_axes": (3.0, 3.0)}}
from vivarium_eye_vessels.retina import capillaries as cap
got = {}
for name, more in (("0", {"side_tree_pull_um": 0.0}), ("16", {"side_tree_pull_um": 16.0})):
    began = time.time(); b = cap._begin(state, nodes, (0.0, 0.0), 1.0, {"side_trees": 1, **p, **more}, None, None, False, None)
    for s in STEPS: b = s(b)
    got[name] = b.result; f = cap._feet_of_branches(b) if name == "16" else None; print(name, round(time.time() - began), "s", len(b.result[0]), "nodes", None if f is None else f"{len(f)} feet, ratio median {np.median(f[:, 4]):.2f}")
a, q = got["0"][0], got["16"][0]
if len(a) == len(q): d = np.hypot(a.x - q.x, a.y - q.y) * 1000; print("moved um: median", round(float(d.median()), 2), "p95", round(float(d.quantile(.95)), 2), "most", round(float(d.max()), 2))
interchange.validate(*got["16"]); print("valid")
b2 = cap._begin(state, nodes, (0.0, 0.0), 1.0, {"side_trees": 1, **p, "side_tree_pull_um": 16.0, "halo": 1.8}, None, None, False, None)
for s in STEPS: b2 = s(b2)
n1, n2 = got["16"][0], b2.result[0]; print("two halos:", len(n1), len(n2), "nodes;", "same places" if len(n1) == len(n2) and np.array_equal(np.sort(n1.x.to_numpy()), np.sort(n2.x.to_numpy())) else "other places")
