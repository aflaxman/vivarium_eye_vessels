"""Single changes of the camera on saved nets: python cam_tests.py DESIGN.json SETTINGS.json NAME NET,NET FOLDER WORKER WORKERS   (writes pictures with numbers as check32.py does, named VARIANT_EYE)"""
import sys
sys.path[:0] = ["/dev/shm/look2"]
from search32 import *
V = json.loads(Path(sys.argv[8]).read_text())
design = json.loads(Path(sys.argv[1]).read_text()); x = json.loads(Path(sys.argv[2]).read_text())[sys.argv[3]]; folder = Path(sys.argv[5]); folder.mkdir(exist_ok=True); worker, workers = int(sys.argv[6]), int(sys.argv[7]); y = {**{n: v[1] for n, v in design["vary"].items()}, **{k: v for k, v in x.items() if k[:2] != "P:"}}; _, base = split15(design, y); jobs = [(n, v) for n in sys.argv[4].split(",") for v in V]
for i, (net, v) in enumerate(jobs):
    e = net.rsplit("_", 1)[1]
    if i % workers != worker or (folder / f"{v}_{e}.json").exists(): continue
    made = pickle.load(open(f"/dev/shm/look2/nets_32/{net}.pkl", "rb")); pic = as_print(pictured(made, camera(split15(design, {**y, **{'c:' + n: q for n, q in V[v].items()}})[1]), 7000 + int(e))); Image.fromarray(pic).save(folder / f"{v}_{e}.png"); (folder / f"{v}_{e}.json").write_text(json.dumps({"eye": e, "name": v, "x": {}, "numbers": {**numbers14(pic, f"ct{worker}"), "cells about": about_the_middle(pic)}})); print(v, e, flush=True)
