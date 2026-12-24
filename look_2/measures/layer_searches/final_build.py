"""Whole fields with all beds in lines, and both pictures of one scan, as printed and as exported: python final_build.py SETTINGS.json EYE,EYE FOLDER WORKER WORKERS
SETTINGS: {"params": {parameter of the beds: value}, "camera": {place in the preset: value}} or {} for what the package itself has.  NAME_EYE_superficial.png, _deep.png (printed form), .export.png (1024), nets in FOLDER/nets."""
import os, sys
os.environ.setdefault("LOOK2_SRC", "/dev/shm/look2/src_h")
import gc, json, pickle, time
from pathlib import Path
import numpy as np
from PIL import Image
from whole_camera import acquire, camera_of, presets, scene_of
from vivarium_eye_vessels.octa.randomise import Acquisition
from vivarium_eye_vessels.retina import capillaries, network, plexus
from numbers14 import as_print
C = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look"); KEPT = Path("/dev/shm/look2/eyes")


def eye_of(e):
    p = C / "look3_my" / "eyes" / f"eye_{e}.pkl"; p = p if p.exists() else C / "slice_b_kit" / "reference" / f"eye_{e}.pkl"
    if p.exists():
        s = pickle.loads(p.read_bytes()); s = s["state"] if isinstance(s, dict) and "state" in s else s
    else:
        q = KEPT / f"eye_{e}.pkl"; q.exists() or q.write_bytes(pickle.dumps(plexus.run(int(e)))); s = pickle.loads(q.read_bytes())
    return s, network.vessel_network(s, int(s["seed"]))


if __name__ == "__main__":
    given = json.loads(Path(sys.argv[1]).read_text()); out = Path(sys.argv[3]); (out / "nets").mkdir(parents=True, exist_ok=True); worker, workers = (int(v) for v in sys.argv[4:6]); name = Path(sys.argv[1]).stem
    cam = camera_of(given["camera"]) if given.get("camera") else presets.preset("plex_3mm_matched", motion=__import__("dataclasses").replace(presets.preset("plex_3mm_matched").motion, event_rate=0.0))
    for i, e in enumerate(sys.argv[2].split(",")):
        if i % workers != worker or (out / f"{name}_{e}_deep.png").exists():
            continue
        began = time.time(); f = out / "nets" / f"{name}_{e}.pkl"
        if not f.exists():
            s, nodes = eye_of(e); made = capillaries.network(s, nodes, (0.0, 0.0), 3.0, {"side_trees": 1, **{k: tuple(v) if isinstance(v, list) else v for k, v in given.get("params", {}).items()}}); pickle.dump(made, open(f, "wb"))
        made = pickle.load(open(f, "rb")); built = time.time() - began; shot = acquire.acquire(scene_of(made, cam), 7000 + int(e), Acquisition(), slabs=("superficial", "deep"))
        for slab, pic in shot.images.items():
            Image.fromarray(pic).save(out / f"{name}_{e}_{slab}.export.png"); Image.fromarray(as_print(pic)).save(out / f"{name}_{e}_{slab}.png")
        print(name, e, f"built {built:.0f} s, all {time.time() - began:.0f} s", flush=True); gc.collect()
