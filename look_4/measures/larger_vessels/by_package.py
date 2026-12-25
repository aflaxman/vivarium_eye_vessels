"""Pictures of whole fields by the package with its own numbers: python by_package.py NAME OUT EYE,EYE WORKER WORKERS [nets]  (LOOK2_SRC: the tree)"""
import os, sys, time, pickle, gc
os.environ["LOOK2_SRC"] = os.environ.get("LOOK2_SRC", "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/src"); L = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"; sys.path[:0] = [L, os.environ["LOOK2_SRC"]]
from pathlib import Path
import numpy as np
from PIL import Image
from whole_camera import pictures
from numbers14 import as_print
from check14 import any_eye
import vivarium_eye_vessels
from vivarium_eye_vessels.retina import capillaries, bed_params
from vivarium_eye_vessels.octa import presets
assert vivarium_eye_vessels.__file__.startswith(os.environ["LOOK2_SRC"]), vivarium_eye_vessels.__file__
cam = presets.PRESETS["plex_3mm_matched"]; name, out, eyes, worker, workers = sys.argv[1], Path(sys.argv[2]), sys.argv[3].split(","), int(sys.argv[4]), int(sys.argv[5]); out.mkdir(exist_ok=True, parents=True); print("halo", bed_params.PARAMS["halo"], "loss", cam.removal_loss, cam.removal_loss_power, "arms", bed_params.PARAMS["crown_arms"], flush=True)
for i, e in enumerate(eyes):
    if i % workers != worker or (out / f"{name}_{e}_deep.png").exists(): continue
    began = time.time(); fx, fy = np.clip(0.12 * np.random.default_rng([13, int(e)]).normal(size=2), -0.3, 0.3); state, nodes = any_eye(e); state = {**state, "params": {**state["params"], "fine_axes": (3.6, 3.6)}}
    net = capillaries.network(state, nodes, (float(fx), float(fy)), 3.0, {"side_trees": 1, "halo": 1.5}); laid = time.time() - began; pics = pictures(net, cam, 7000 + int(e))
    for slab, tail in (("superficial", ""), ("deep", "_deep")): Image.fromarray(pics[slab]).save(out / f"{name}_{e}{tail}.export.png"); Image.fromarray(as_print(pics[slab])).save(out / f"{name}_{e}{tail}.png")
    if "nets" in sys.argv: pickle.dump(net, open(out / f"{name}_{e}.pkl", "wb"))
    print(e, round(laid), round(time.time() - began), "s", flush=True); gc.collect()
