"""LOOK2_SRC=... python same_threads.py OUT.npz EYE SIDE SETTINGS NAME: the lines of a little field, their radii"""
import sys
sys.path[:0] = ["/dev/shm/look2"]
from search32 import *
import search32
design = json.loads(Path("/dev/shm/look2/design37.json").read_text()); out, e, side = sys.argv[1], sys.argv[2], float(sys.argv[3]); x = {n: v[1] for n, v in design["vary"].items()}
for q in sys.argv[4:]: n, v = q.split("="); x[n] = float(v)
p, c = split15(design, x); state, nodes = any_eye(e); state = {**state, "params": {**state["params"], "fine_axes": (3.0, 3.0)}}; began = time.time()
b = capillaries._begin(state, nodes, (0.0, 0.0), side, {"side_trees": 1, **p}, None, None, False, None); half = side / 2 + b.params["margin"] + search32.BEYOND; b = dataclasses.replace(b, box=(-half, half, -half, half))
for s in STEPS: b = s(b)
n, g = b.result[0], b.result[1]; r = g["radius"].to_numpy(); xm = 0.5 * (n["x"].to_numpy()[g["a"]] + n["x"].to_numpy()[g["b"]]); ym = 0.5 * (n["y"].to_numpy()[g["a"]] + n["y"].to_numpy()[g["b"]]); np.savez(out, x=xm, y=ym, r=r, role=g["role"].to_numpy()); print(out, len(g), round(time.time() - began, 1), "s; median radius um", np.median(r) * 1000)
