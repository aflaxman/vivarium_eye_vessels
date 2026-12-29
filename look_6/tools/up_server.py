"""up_server.py TREE EYE[,EYE] JOBS OUT : keeps the plan, the drawn vessels, the fields and the side trees of every eye's field of 3 mm at the fovea and lays all beds anew for every JOBS/NAME.json ({parameter: value}) -> OUT/NAME/pk_EYE.pkl (the network; pictures by pack_render.py). JOBS/stop ends it."""
import json, os, pickle, sys, time, traceback, warnings
TREE, EYES, JOBS, OUT = sys.argv[1], [int(e) for e in sys.argv[2].split(",")], sys.argv[3], sys.argv[4]
sys.path[:0] = [TREE + "/src"]
warnings.filterwarnings("ignore")
import numpy as np
from vivarium_eye_vessels.retina import capillaries as c, network, plexus
assert c.__file__.startswith(TREE), c.__file__
os.makedirs(JOBS, exist_ok=True); os.makedirs(OUT, exist_ok=True)
STATES = "/dev/shm/d/states"; kept = {}
FIRST = 4
for e in EYES:
    t = time.time(); p = f"{STATES}/eye_{e}.pkl"
    if not os.path.exists(p):
        state = plexus.run(e); pickle.dump(state, open(p + ".tmp", "wb")); os.replace(p + ".tmp", p)
    state = pickle.load(open(p, "rb")); nodes = network.vessel_network(state, e)
    state = {**state, "params": {**state["params"], "fine_axes": (3.6, 3.6)}}
    fx, fy = np.clip(0.12 * np.random.default_rng([13, e]).normal(size=2), -0.3, 0.3)
    b = c._begin(state, nodes, (float(fx), float(fy)), 3.0, {"side_trees": 1}, None, None, False, None)
    for step in c._STEPS[:FIRST]: b = step(b)
    kept[e] = b; print(e, "kept after", round(time.time() - t), "s", flush=True)


def one(e, name, more):
    t = time.time(); b = kept[e]; b.params.update(c._in_force({"side_trees": 1, **more}))
    for step in c._STEPS[FIRST:]: b = step(b)
    f = f"{OUT}/{name}"; os.makedirs(f, exist_ok=True); pickle.dump(b.result, open(f"{f}/tmp_{e}.pkl", "wb")); os.replace(f"{f}/tmp_{e}.pkl", f"{f}/pk_{e}.pkl")
    print(name, e, round(time.time() - t), "s", len(b.result[1]), "pieces", flush=True)


while not os.path.exists(JOBS + "/stop"):
    names = sorted((n for n in os.listdir(JOBS) if n.endswith(".json")), key=lambda n: (os.stat(f"{JOBS}/{n}").st_mtime, n))
    todo = [(n[:-5], e) for n in names for e in EYES if not os.path.exists(f"{OUT}/{n[:-5]}/pk_{e}.pkl") and not os.path.exists(f"{OUT}/{n[:-5]}/failed_{e}")]
    if not todo: time.sleep(2); continue
    name, e = todo[0]; pid = os.fork()
    if pid == 0:
        try: one(e, name, json.load(open(f"{JOBS}/{name}.json")))
        except BaseException:
            os.makedirs(f"{OUT}/{name}", exist_ok=True); open(f"{OUT}/{name}/failed_{e}", "w").write(traceback.format_exc()); print(name, e, "FAILED", traceback.format_exc()[-900:], flush=True)
        os._exit(0)
    os.waitpid(pid, 0)
print("ended", flush=True)
