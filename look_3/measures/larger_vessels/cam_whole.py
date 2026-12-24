"""Changes of the camera on saved whole fields: python cam_whole.py VARIANTS.json NETS_FOLDER PREFIX EYE,EYE OUT WORKER WORKERS   -> OUT/VARIANT_EYE.png, .export.png and _deep.png, _deep.export.png"""
import json, os, sys, pickle, gc, time
os.environ.setdefault("LOOK2_SRC", "/dev/shm/look2/src_u"); L = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"; sys.path[:0] = [L]
from pathlib import Path
from PIL import Image
from whole_camera import camera_of, pictures
from numbers14 import as_print
V = json.loads(Path(sys.argv[1]).read_text()); nets, prefix, eyes, out, worker, workers = Path(sys.argv[2]), sys.argv[3], sys.argv[4].split(","), Path(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7]); out.mkdir(exist_ok=True, parents=True)
base = json.loads((Path(L).parent / "package_v2/instrument_3/trial/settings_2.json").read_text()); base.update(json.loads(Path(os.environ.get("CAMERA", "/dev/shm/look2/final1_camera.json")).read_text()))
for i, e in enumerate(eyes):
    if i % workers != worker: continue
    net = pickle.load(open(nets / f"{prefix}_{e}.pkl", "rb"))
    for v, d in V.items():
        if (out / f"{v}_{e}_deep.png").exists(): continue
        t = time.time(); pics = pictures(net, camera_of({**base, **d}), 7000 + int(e))
        for slab, tail in (("superficial", ""), ("deep", "_deep")):
            Image.fromarray(pics[slab]).save(out / f"{v}_{e}{tail}.export.png"); Image.fromarray(as_print(pics[slab])).save(out / f"{v}_{e}{tail}.png")
        print(v, e, round(time.time() - t), "s", flush=True); gc.collect()
