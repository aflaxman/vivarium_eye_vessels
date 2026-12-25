"""Superficial (and deep) pictures of kept networks by the package's preset with settings: python sup_try.py SETTINGS.json(name -> settings) IN_PREFIX OUT EYES WORKER WORKERS [deep]"""
import os, sys, json, pickle, time
os.environ["LOOK2_SRC"] = os.environ.get("LOOK2_SRC", "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/src"); L = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"; sys.path[:0] = [L, os.environ["LOOK2_SRC"]]
from pathlib import Path
from PIL import Image
from whole_camera import scene_of, camera_of, acquire, Acquisition
from numbers14 import as_print
tries, out, eyes, worker, workers = json.load(open(sys.argv[1])), Path(sys.argv[3]), sys.argv[4].split(","), int(sys.argv[5]), int(sys.argv[6]); out.mkdir(exist_ok=True); slabs = ("superficial", "deep") if "deep" in sys.argv else ("superficial",)
for i, e in enumerate(eyes):
    if i % workers != worker: continue
    t = time.time(); net = pickle.load(open(f"{sys.argv[2]}{e}.pkl", "rb"))
    for name, s in tries.items():
        cam = camera_of(s); shot = acquire.acquire(scene_of(net, cam), 7000 + int(e), Acquisition(), slabs=slabs)
        for slab, tail in (("superficial", ""), ("deep", "_deep"))[: len(slabs)]:
            Image.fromarray(shot.images[slab]).save(out / f"{name}_{e}{tail}.export.png"); Image.fromarray(as_print(shot.images[slab])).save(out / f"{name}_{e}{tail}.png")
    print(e, round(time.time() - t), "s", flush=True)
