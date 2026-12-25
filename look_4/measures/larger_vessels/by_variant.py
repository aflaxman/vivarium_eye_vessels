"""Pictures of whole fields by the package with other numbers of its parameters: python by_variant.py VARIANTS.json OUT EYE,EYE WORKER WORKERS   (VARIANTS: name -> {parameter: value}; the plan of an eye is shared by its variants)"""
import os, sys, time, json, gc
os.environ["LOOK2_SRC"] = os.environ.get("LOOK2_SRC", "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/src"); L = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"; sys.path[:0] = [L, os.environ["LOOK2_SRC"]]
from pathlib import Path
import numpy as np
from PIL import Image
from whole_camera import pictures
from numbers14 import as_print
from check14 import any_eye
import vivarium_eye_vessels
from vivarium_eye_vessels.retina import capillaries, wiring
from vivarium_eye_vessels.octa import presets
assert vivarium_eye_vessels.__file__.startswith(os.environ["LOOK2_SRC"]), vivarium_eye_vessels.__file__
variants, out, eyes, worker, workers = json.load(open(sys.argv[1])), Path(sys.argv[2]), sys.argv[3].split(","), int(sys.argv[4]), int(sys.argv[5]); out.mkdir(exist_ok=True, parents=True)
cam = presets.PRESETS["plex_3mm_matched"]
for i, e in enumerate(eyes):
    if i % workers != worker: continue
    todo = [v for v in variants if not (out / f"{v}_{e}_deep.png").exists()]
    if not todo: continue
    fx, fy = np.clip(0.12 * np.random.default_rng([13, int(e)]).normal(size=2), -0.3, 0.3); state, nodes = any_eye(e); state = {**state, "params": {**state["params"], "fine_axes": (3.6, 3.6)}}; base = {"side_trees": 1, "halo": 1.5}; plan = wiring.eye_plan(state, nodes, base); own = dict(plan.params)
    for v in todo:
        began = time.time(); given = {k: tuple(x) if isinstance(x, list) else x for k, x in variants[v].items()}
        full = {**own, **given}; plan.params = full; net = capillaries.network(state, nodes, (float(fx), float(fy)), 3.0, full, plan=plan, flow=False); laid = time.time() - began; pics = pictures(net, cam, 7000 + int(e)); p = as_print(pics["deep"]); Image.fromarray(p).save(out / f"{v}_{e}_deep.part.png"); os.replace(out / f"{v}_{e}_deep.part.png", out / f"{v}_{e}_deep.png"); Image.fromarray(pics["deep"]).save(out / f"{v}_{e}_deep.export.png")
        print(v, e, round(laid), round(time.time() - began), "s", flush=True); del net, pics; gc.collect()
