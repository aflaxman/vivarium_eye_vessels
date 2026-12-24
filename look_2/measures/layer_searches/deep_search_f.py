"""Runs of the search over the deep bed by the package's own code: python deep_search_f.py DESIGN.json FOLDER FIRST LAST WORKER WORKERS (the eyes of the design are dealt out to the workers).
What lies above the deep bed is built once for an eye and kept; a run lays the deep bed anew, goes through every later step, and takes a picture with its own camera."""
import copy, os, sys
SRC = os.environ.get("LOOK2_SRC", "/dev/shm/look2/src_f"); sys.path.insert(0, SRC)
import dataclasses, json, pickle, time, traceback, warnings
from pathlib import Path
warnings.filterwarnings("ignore")
import numpy as np
from PIL import Image
import vivarium_eye_vessels
assert vivarium_eye_vessels.__file__.startswith(SRC), vivarium_eye_vessels.__file__
from vivarium_eye_vessels.retina import capillaries, bed_params
import deep_search as t
from deep_search import d, length_of, numbers, picture, plain
assert capillaries.__file__.startswith(SRC) and d.scene.__file__, capillaries.__file__
C = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look"); BUILT = {}; AT = [s.__name__ for s in capillaries._STEPS].index("_deep_bed")
ABOVE = {"side_trees": 1, "halo": 1.4, "margin": 0.15}


def of_a_state(e):
    from vivarium_eye_vessels.retina import network
    state = pickle.loads(Path(f"/dev/shm/look2/eyes/eye_{e}.pkl").read_bytes()); return {"state": state, "nodes": network.vessel_network(state, int(e))}


def above(e, given=None):
    if e not in BUILT:
        p = C / "look3_my" / "eyes" / f"eye_{e}.pkl"; p = p if p.exists() else C / "slice_b_kit" / "reference" / f"eye_{e}.pkl"; s = pickle.loads(p.read_bytes()) if p.exists() else of_a_state(e); b = capillaries._begin(s["state"], s["nodes"], (0.0, 0.0), 3.0, {**ABOVE, **(given or {})}, None, None, False, None)
        for step in capillaries._STEPS[:AT]:
            b = step(b)
        BUILT[e] = b
    return BUILT[e]


def built(e, params):
    b = above(e); f = copy.copy(b.fields); f._lattices = dict(f._lattices); new = copy.copy(b); new.graph = copy.deepcopy(b.graph); new.beds = dict(b.beds); new.pathways = dict(b.pathways); new.fields = f; new.params = {**b.params, **params}; new.side_trees = dataclasses.replace(b.side_trees, record=dict(b.side_trees.record)); capillaries._with_side_trees(new.params)
    for step in capillaries._STEPS[AT:]:
        new = step(new)
    nd, sg, meta, grid = new.result; return (nd, sg, json.loads(json.dumps(meta, default=lambda o: o.item() if hasattr(o, "item") else o.tolist() if hasattr(o, "tolist") else str(o))), grid), new.side_trees.record


def split(x):
    p, c = {}, dict(t.CAMERA)
    for n, v in x.items():
        kind, name = n.split(":", 1)
        if kind == "c":
            c[name] = v
        elif kind == "s":  # the scale of a pair
            p[name] = tuple(v * q for q in bed_params.PARAMS[name])
        elif name == "crown_arms":
            p[name] = (max(3.0, round(v - 2.5)), float(round(v + 2.5)))
        else:
            p[name] = v
    return p, c


def drawn(design, k):
    names = list(design["vary"]); z = np.clip(np.random.default_rng([18, k]).normal(size=len(names)), -1.8, 1.8) if k >= len(design["eyes"]) else np.zeros(len(names)); return {n: plain(design["vary"][n], v) for n, v in zip(names, z)}


if __name__ == "__main__":
    design = json.loads(Path(sys.argv[1]).read_text()); folder = Path(sys.argv[2]); folder.mkdir(exist_ok=True); first, last, worker, workers = (int(v) for v in sys.argv[3:7]); eyes = design["eyes"]
    for k in range(first, last):
        if (k % len(eyes)) % workers != worker or (folder / f"{k}.json").exists() or (folder / f"{k}.failed.txt").exists():
            continue
        e, x = eyes[k % len(eyes)], drawn(design, k); above(e, design.get("above")); began = time.time()
        try:
            p, c = split(x); d.nets[e], said = built(e, p); laid = time.time() - began; pic = picture(e, c, 300 + k); path = folder / f"{k}.png"; Image.fromarray(pic).save(path); L = length_of(d.nets[e]); (folder / f"{k}.json").write_text(json.dumps({"eye": e, "k": k, "x": x, "said": {"crowns": said["crowns"], "lines": {q: int(v) for q, v in said["deep_lines"].items()}, "deep mm per mm2": L}, "numbers": {**numbers(pic, path), "length": [L]}, "laid": round(laid, 1), "seconds": round(time.time() - began, 1)}))
        except Exception:  # noqa: BLE001
            (folder / f"{k}.failed.txt").write_text(traceback.format_exc()[-1800:])
