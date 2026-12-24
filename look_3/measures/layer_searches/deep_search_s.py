"""Runs of the search over the deep bed by the package's code, under the camera as the package is to have it: python deep_search_r.py DESIGN.json FOLDER FIRST LAST WORKER WORKERS
As deep_search_h.py with the vessels of design34 and later ("above" of the design), the outer zone of the grain from the top of the deep slab on; as deep_search_f.py (what lies above the deep bed is built once for an eye), with whole_camera.py; the places of the camera stand in the design as c:PLACE (c:slabs.deep.top is so many um above the published rule)."""
import os, sys
os.environ.setdefault("LOOK2_SRC", "/dev/shm/look2/src_v"); sys.path.insert(0, "/dev/shm/look2")
import copy, dataclasses, json, pickle, time, traceback
from pathlib import Path
import numpy as np
from PIL import Image
from whole_camera import camera_of, pictures
from numbers14 import as_print
from vivarium_eye_vessels.retina import bed_params, capillaries, network
from deep_search import length_of, numbers, plain
from deep_more import more
from cs_fit2 import rings
from vivarium_eye_vessels.octa import acquire as _acquire
assert capillaries.__file__.startswith(os.environ["LOOK2_SRC"]), capillaries.__file__
C = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look"); AT = [s.__name__ for s in capillaries._STEPS].index("_deep_bed"); KEPT = {}
ABOVE = {"side_trees": 1, "halo": 1.5, "margin": 0.15}; BASE = json.loads((C / "package_v2/instrument_3/trial/settings_2.json").read_text())


def state_of(e):
    p = C / "look3_my" / "eyes" / f"eye_{e}.pkl"; p = p if p.exists() else C / "slice_b_kit" / "reference" / f"eye_{e}.pkl"
    if p.exists():
        s = pickle.loads(p.read_bytes()); s = s["state"]
    else:
        s = pickle.loads(Path(f"/dev/shm/look2/eyes/eye_{e}.pkl").read_bytes())
    s = {**s, "params": {**s["params"], "fine_axes": (3.6, 3.6)}}; return s, network.vessel_network(s, int(s["seed"]))


def above(e, given=None):
    if e not in KEPT:
        KEPT.clear(); s, nodes = state_of(e); b = capillaries._begin(s, nodes, (0.0, 0.0), 3.0, {**ABOVE, **(given or {})}, None, None, False, None)
        for step in capillaries._STEPS[:AT]:
            b = step(b)
        KEPT[e] = b
    return KEPT[e]


def built(e, params, given=None):
    b = above(e, given); f = copy.copy(b.fields); f._lattices = dict(f._lattices); new = copy.copy(b); new.graph = copy.deepcopy(b.graph); new.beds = dict(b.beds); new.pathways = dict(b.pathways); new.fields = f; new.params = {**b.params, **params}; new.side_trees = dataclasses.replace(b.side_trees, record=dict(b.side_trees.record)); capillaries._with_side_trees(new.params)
    for step in capillaries._STEPS[AT:]:
        new = step(new)
    nd, sg, meta, grid = new.result; return (nd, sg, json.loads(json.dumps(meta, default=lambda o: o.item() if hasattr(o, "item") else o.tolist() if hasattr(o, "tolist") else str(o))), grid), new.side_trees.record


def split(x):
    p, c = {}, {}
    for n, v in x.items():
        kind, name = n.split(":", 1); name = "crown_fork_again" if name == "crown_second" else name
        if kind == "c":
            c[name] = ("ZEISS_IPL", -v) if name == "slabs.deep.top" else v
            if name == "slabs.deep.top": c["noise.1.top"] = c[name]
        elif kind == "s":
            p[name] = tuple(v * q for q in bed_params.PARAMS[name])
        elif name == "crown_arms":
            p[name] = (max(3.0, float(round(v - 2.5))), float(round(v + 2.5)))
        else:
            p[name] = v
    return p, {**BASE, **c}


def drawn(design, k):
    names = list(design["vary"]); z = np.clip(np.random.default_rng([21, k]).normal(size=len(names)), -1.8, 1.8) if k >= len(design["eyes"]) else np.zeros(len(names)); return {n: plain(design["vary"][n], v) for n, v in zip(names, z)}


if __name__ == "__main__":
    design = json.loads(Path(sys.argv[1]).read_text()); BASE.update(design.get('base', {})); _acquire.LOSS = design["loss"]; folder = Path(sys.argv[2]); folder.mkdir(exist_ok=True); first, last, worker, workers = (int(v) for v in sys.argv[3:7]); eyes = design["eyes"]; of_worker = eyes[worker::workers]
    for turn in range(first, last):  # a worker keeps an eye for some runs: what lies above is built anew when it changes
        e = of_worker[(turn // design.get("runs_an_eye", 8)) % len(of_worker)]; k = turn * workers + worker if turn % design.get("runs_an_eye", 8) or turn // design.get("runs_an_eye", 8) >= len(of_worker) else eyes.index(e)
        if (folder / f"{k}.json").exists() or (folder / f"{k}.failed.txt").exists():
            continue
        x = drawn(design, k); above(e, design.get("above")); began = time.time()
        try:
            p, c = split(x); net, said = built(e, p); laid = time.time() - began; two = pictures(net, camera_of(c), 300 + k); pic = as_print(two["deep"]); path = folder / f"{k}.png"; up = folder / f"{k}_up.png"; Image.fromarray(pic).save(path); Image.fromarray(as_print(two["superficial"])).save(up); L = length_of(net); extra = {**more(str(up), str(path)), "rings": rings(path, "deep").tolist()}
            (folder / f"{k}.json").write_text(json.dumps({"eye": e, "k": k, "x": x, "numbers": {g: np.asarray(v, float).tolist() for g, v in {**numbers(pic, path), **extra, "length": [L]}.items()}, "laid": round(laid, 1), "seconds": round(time.time() - began, 1), "said": {"deep mm per mm2": L}}))
        except Exception:  # noqa: BLE001
            (folder / f"{k}.failed.txt").write_text(traceback.format_exc()[-1800:])
