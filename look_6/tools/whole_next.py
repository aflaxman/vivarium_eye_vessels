"""whole_next.py TREE OUT NAME JSON EYE[,EYE] : builds the field of 3 mm at the fovea of every eye from its growth state with the parameters of JSON ({parameter: value}, "route": numbers of the trial tree), as deep_server_next.py does but from the plan on, so that numbers of the plan can be changed too -> OUT/NAME/pk_EYE.png, pk_EYE_deep.png, .export.png, pk_EYE.pkl."""
import json, os, pickle, sys, time, traceback, warnings
TREE, OUT, NAME, MORE, EYES = sys.argv[1], sys.argv[2], sys.argv[3], json.loads(sys.argv[4]), [int(e) for e in sys.argv[5].split(",")]
sys.path[:0] = [TREE + "/src", os.path.dirname(os.path.abspath(__file__))]
warnings.filterwarnings("ignore")
import numpy as np
from PIL import Image
from print3 import as_print3
from vivarium_eye_vessels.octa import acquire, presets, scene, surfaces
from vivarium_eye_vessels.octa.randomise import Acquisition
from vivarium_eye_vessels.retina import capillaries as c, lines, network, plexus
assert c.__file__.startswith(TREE), c.__file__
STATES = os.environ.get("STATES", os.path.dirname(OUT.rstrip("/")) + "/states"); f = f"{OUT}/{NAME}"; os.makedirs(f, exist_ok=True)
more = dict(MORE); route = more.pop("route", None)
json.dump(MORE, open(f"{f}/params.json", "w"))
if route is not None and hasattr(lines, "ROUTE"): lines.ROUTE = route
for e in EYES:
    if os.path.exists(f"{f}/pk_{e}_deep.png"): continue
    t = time.time(); p = f"{STATES}/eye_{e}.pkl"
    if not os.path.exists(p):
        state = plexus.run(e); pickle.dump(state, open(p + ".tmp", "wb")); os.replace(p + ".tmp", p)
    state = pickle.load(open(p, "rb")); nodes = network.vessel_network(state, e)
    state = {**state, "params": {**state["params"], "fine_axes": (3.6, 3.6)}}
    fx, fy = np.clip(0.12 * np.random.default_rng([13, e]).normal(size=2), -0.3, 0.3)
    try:
        b = c._begin(state, nodes, (float(fx), float(fy)), 3.0, {"side_trees": 1, **more}, None, None, False, None)
        for step in c._STEPS: b = step(b)
        laid = time.time() - t; net = b.result; pickle.dump(net, open(f"{f}/pk_{e}.pkl", "wb")); nd, sg, meta, grid = net
        s = scene.build_scene(nd, sg, meta, surfaces.from_layer_grid(grid), presets.PRESETS["plex_3mm_matched"], tuple(float(v) for v in meta["field"]["centre"]))
        im = acquire.acquire(s, 7000 + e, Acquisition(), slabs=("superficial", "deep")).images
        for slab, tail in (("superficial", ""), ("deep", "_deep")):
            Image.fromarray(im[slab]).save(f"{f}/pk_{e}{tail}.export.png")
            Image.fromarray(as_print3(im[slab], e * 2)).save(f"{f}/tmp_{e}{tail}.png"); os.replace(f"{f}/tmp_{e}{tail}.png", f"{f}/pk_{e}{tail}.png")
        print(NAME, e, round(laid), round(time.time() - t), "s", meta["side_trees"].get("lines_of_the_deep_bed"), flush=True)
    except Exception:
        open(f"{f}/failed_{e}", "w").write(traceback.format_exc()); print(NAME, e, "FAILED", traceback.format_exc()[-900:], flush=True)
