"""Both pictures of kept networks by the package's own preset, as it is (OUT) and without the events of motion (OUTn): python pics_pk.py IN OUT EYES WORKER WORKERS"""
import os, sys, pickle, dataclasses, time
os.environ["LOOK2_SRC"] = os.environ.get("LOOK2_SRC", "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/src"); L = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"; sys.path[:0] = [L, os.environ["LOOK2_SRC"]]
from pathlib import Path
import numpy as np
from PIL import Image
from whole_camera import scene_of, acquire, Acquisition
from numbers14 import as_print
from vivarium_eye_vessels.octa import presets
assert presets.__file__.startswith(os.environ["LOOK2_SRC"]), presets.__file__
cam = presets.PRESETS["plex_3mm_matched"]; still = presets.preset("plex_3mm_matched", motion=dataclasses.replace(cam.motion, event_rate=0.0))
src, out, eyes, worker, workers = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3].split(","), int(sys.argv[4]), int(sys.argv[5]); quiet = Path(str(out) + "n"); out.mkdir(exist_ok=True); quiet.mkdir(exist_ok=True)
for i, e in enumerate(eyes):
    if i % workers != worker: continue
    t = time.time(); net = pickle.load(open(src / f"pk_{e}.pkl", "rb"))
    for c, folder in ((cam, out), (still, quiet)):
        shot = acquire.acquire(scene_of(net, c), 7000 + int(e), Acquisition(), slabs=("superficial", "deep"))
        for slab, tail in (("superficial", ""), ("deep", "_deep")):
            Image.fromarray(shot.images[slab]).save(folder / f"pk_{e}{tail}.export.png"); Image.fromarray(as_print(shot.images[slab])).save(folder / f"pk_{e}{tail}.png")
        if c is cam: print(e, "events", [getattr(v, "row", v) for v in getattr(shot.record, "events", [])] if hasattr(shot, "record") else "", flush=True)
    print(e, round(time.time() - t), "s", flush=True)
