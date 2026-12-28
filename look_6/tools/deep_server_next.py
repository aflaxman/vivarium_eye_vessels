"""deep_server.py TREE EYE[,EYE] JOBS OUT : keeps the upper part of every eye's field of 3 mm at the fovea (plan, drawn vessels, side trees, superficial bed) and lays the two deeper beds anew for every JOBS/NAME.json ({parameter: value}, "route": numbers of the trial tree) -> OUT/NAME/pk_EYE.png, pk_EYE_deep.png (prints of 300 pixels), .export.png and pk_EYE.pkl (the network). JOBS/stop ends it."""
import json, os, pickle, sys, time, traceback, warnings
TREE, EYES, JOBS, OUT = sys.argv[1], [int(e) for e in sys.argv[2].split(",")], sys.argv[3], sys.argv[4]
sys.path[:0] = [TREE + "/src", os.path.dirname(os.path.abspath(__file__))]
warnings.filterwarnings("ignore")
import numpy as np
from PIL import Image
from print3 import as_print3
from vivarium_eye_vessels.octa import acquire, presets, scene, surfaces
from vivarium_eye_vessels.octa.randomise import Acquisition
from vivarium_eye_vessels.retina import capillaries as c, lines, network, plexus
assert c.__file__.startswith(TREE), c.__file__
os.makedirs(JOBS, exist_ok=True); os.makedirs(OUT, exist_ok=True)
STATES = os.environ.get("STATES", os.path.dirname(OUT.rstrip("/")) + "/states"); os.makedirs(STATES, exist_ok=True)
kept = {}


def eye(e):
    p = f"{STATES}/eye_{e}.pkl"
    if not os.path.exists(p):
        state = plexus.run(e); pickle.dump(state, open(p + ".tmp", "wb")); os.replace(p + ".tmp", p)
    state = pickle.load(open(p, "rb"))
    return state, network.vessel_network(state, e)


def picture(net, seed, preset="plex_3mm_matched"):
    nd, sg, meta, grid = net
    s = scene.build_scene(nd, sg, meta, surfaces.from_layer_grid(grid), presets.PRESETS[preset], tuple(float(v) for v in meta["field"]["centre"]))
    return acquire.acquire(s, seed, Acquisition(), slabs=("superficial", "deep")).images


for e in EYES:
    t = time.time(); state, nodes = eye(e)
    state = {**state, "params": {**state["params"], "fine_axes": (3.6, 3.6)}}
    fx, fy = np.clip(0.12 * np.random.default_rng([13, e]).normal(size=2), -0.3, 0.3)
    b = c._begin(state, nodes, (float(fx), float(fy)), 3.0, {"side_trees": 1}, None, None, False, None)
    for step in c._STEPS[:5]: b = step(b)
    kept[e] = b; print(e, "kept after", round(time.time() - t), "s", flush=True)


def one(e, name, more):
    import importlib; from vivarium_eye_vessels.retina import cheapest, downhill; importlib.reload(cheapest); importlib.reload(downhill); importlib.reload(lines); lines.cheapest = cheapest; lines.downhill = downhill
    t = time.time(); b = kept[e]; route = more.pop("route", None)
    if route is not None: lines.ROUTE = route
    b.params.update(c._in_force({"side_trees": 1, **more}))
    for step in c._STEPS[5:]: b = step(b)
    laid = time.time() - t; f = f"{OUT}/{name}"; os.makedirs(f, exist_ok=True)
    pickle.dump(b.result, open(f"{f}/pk_{e}.pkl", "wb"))
    im = picture(b.result, 7000 + e)
    for slab, tail in (("superficial", ""), ("deep", "_deep")):
        Image.fromarray(im[slab]).save(f"{f}/pk_{e}{tail}.export.png")
        Image.fromarray(as_print3(im[slab], e * 2)).save(f"{f}/tmp_{e}{tail}.png"); os.replace(f"{f}/tmp_{e}{tail}.png", f"{f}/pk_{e}{tail}.png")
    print(name, e, round(laid), round(time.time() - t), "s", b.result[2]["side_trees"].get("lines_of_the_deep_bed"), flush=True)


while not os.path.exists(JOBS + "/stop"):
    names = sorted((n for n in os.listdir(JOBS) if n.endswith(".json")), key=lambda n: (os.stat(f"{JOBS}/{n}").st_mtime, n))
    todo = [(n[:-5], e) for n in names for e in EYES if not os.path.exists(f"{OUT}/{n[:-5]}/pk_{e}_deep.png") and not os.path.exists(f"{OUT}/{n[:-5]}/failed_{e}")]
    if not todo: time.sleep(2); continue
    name, e = todo[0]; pid = os.fork()
    if pid == 0:
        try: one(e, name, json.load(open(f"{JOBS}/{name}.json")))
        except BaseException:
            os.makedirs(f"{OUT}/{name}", exist_ok=True); open(f"{OUT}/{name}/failed_{e}", "w").write(traceback.format_exc()); print(name, e, "FAILED", traceback.format_exc()[-900:], flush=True)
        os._exit(0)
    os.waitpid(pid, 0)
print("ended", flush=True)
