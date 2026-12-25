"""Whole fields as the trial code builds them, both pictures of one scan, with the veil: python final3.py PARAMS.json X.json NAME OUT EYE,EYE WORKER WORKERS [nets]"""
import json, os, sys, time, pickle, gc
os.environ["LOOK2_SRC"] = "/dev/shm/look2/src_x"; sys.path[:0] = ["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p", "/dev/shm/look2"]
from pathlib import Path
import numpy as np
from PIL import Image
from vs_runs import BASE, places, camera_of, pictures, as_print, _a
from check14 import any_eye
from vivarium_eye_vessels.retina import capillaries
assert capillaries.__file__.startswith("/dev/shm/look2/src_x"), capillaries.__file__
p, x = json.loads(Path(sys.argv[1]).read_text()), json.loads(Path(sys.argv[2]).read_text()); p = {k: tuple(v) if isinstance(v, list) else v for k, v in p.items()}; name, out, eyes, worker, workers = sys.argv[3], Path(sys.argv[4]), sys.argv[5].split(","), int(sys.argv[6]), int(sys.argv[7]); out.mkdir(exist_ok=True, parents=True); cam = camera_of({**BASE, **places(x)})
_a.LOSS = x["loss"]; _a.VEIL = (x["veil"], x["veil_px"], x["veil_c"], x.get("veil_pow", 1.0)); _a.LOSS_POW = x.get("loss_pow", 1.0)
for i, e in enumerate(eyes):
    if i % workers != worker or (out / f"{name}_{e}_deep.png").exists(): continue
    began = time.time(); fx, fy = np.clip(0.12 * np.random.default_rng([13, int(e)]).normal(size=2), -0.3, 0.3); state, nodes = any_eye(e); state = {**state, "params": {**state["params"], "fine_axes": (3.6, 3.6)}}
    net = capillaries.network(state, nodes, (float(fx), float(fy)), 3.0, {"side_trees": 1, "halo": 1.5, **p}); laid = time.time() - began; pics = pictures(net, cam, 7000 + int(e))
    for slab, tail in (("superficial", ""), ("deep", "_deep")): Image.fromarray(pics[slab]).save(out / f"{name}_{e}{tail}.export.png"); Image.fromarray(as_print(pics[slab])).save(out / f"{name}_{e}{tail}.png")
    if "nets" in sys.argv: pickle.dump(net, open(out / f"{name}_{e}.pkl", "wb"))
    b = net[1]["bed"].to_numpy(); print(e, round(laid), round(time.time() - began), "s; pieces by bed", np.bincount(b[b >= 0]), flush=True); gc.collect()
