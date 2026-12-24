import os, sys, json, time
os.environ["LOOK2_SRC"] = "/dev/shm/look2/src_p"
sys.path[:0] = ["/dev/shm/look2"]
from search31 import *
design = json.load(open("/dev/shm/look2/design31t.json")); x = {n: v[1] for n, v in design["vary"].items()}; p, c = parted(design, x); more = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}; quick = "quick" in sys.argv
if not quick:
    import importlib
    capillaries._STEPS = tuple(capillaries._deep_bed if s.__name__ == "quicker" else s for s in capillaries._STEPS)
state, nodes = any_eye("105"); state = {**state, "params": {**state["params"], "fine_axes": (3.4, 3.4)}}
b = capillaries._begin(state, nodes, (0.0, 0.0), 3.0, {"side_trees": 1, **p, **more}, None, None, False, None); t0 = time.time()
for s in capillaries._STEPS:
    t = time.time(); b = s(b); print(f"{s.__name__:28s} {time.time() - t:6.1f}")
print("all", round(time.time() - t0, 1)); t = time.time(); pic = as_print(pictured(b.result, camera(c), 5)); print("camera", round(time.time() - t, 1)); t = time.time(); numbers14(pic, "zz"); about_the_middle(pic); print("numbers", round(time.time() - t, 1)); Image.fromarray(pic).save(f"/dev/shm/look2/steps_{'q' if quick else 'l'}{len(more)}.png")
