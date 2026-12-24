"""Single changes of the camera on saved nets: python cam_tests.py DESIGN.json SETTINGS.json NAME NET,NET FOLDER WORKER WORKERS   (writes pictures with numbers as check32.py does, named VARIANT_EYE)"""
import sys
sys.path[:0] = ["/dev/shm/look2"]
from search32 import *
V = {"as": {}, "gaps45": {"gaps.looks": 0.45}, "gaps20": {"gaps.looks": 0.2}, "speck28": {"speckle_cv": 0.28}, "drift8": {"motion.drift_um": 0.8}, "gaps45sp30": {"gaps.looks": 0.45, "speckle_cv": 0.3}, "gaps20sp30": {"gaps.looks": 0.2, "speckle_cv": 0.3}, "beam13": {"beam_fwhm_um": 13.0}, "left0": {"gaps.left": 0.0}, "pow1": {"gaps.power": 1.0}}
design = json.loads(Path(sys.argv[1]).read_text()); x = json.loads(Path(sys.argv[2]).read_text())[sys.argv[3]]; folder = Path(sys.argv[5]); folder.mkdir(exist_ok=True); worker, workers = int(sys.argv[6]), int(sys.argv[7]); y = {**{n: v[1] for n, v in design["vary"].items()}, **{k: v for k, v in x.items() if k[:2] != "P:"}}; _, base = split15(design, y); jobs = [(n, v) for n in sys.argv[4].split(",") for v in V]
for i, (net, v) in enumerate(jobs):
    e = net.rsplit("_", 1)[1]
    if i % workers != worker or (folder / f"{v}_{e}.json").exists(): continue
    made = pickle.load(open(f"/dev/shm/look2/nets_32/{net}.pkl", "rb")); pic = as_print(pictured(made, camera({**base, **V[v]}), 7000 + int(e))); Image.fromarray(pic).save(folder / f"{v}_{e}.png"); (folder / f"{v}_{e}.json").write_text(json.dumps({"eye": e, "name": v, "x": {}, "numbers": {**numbers14(pic, f"ct{worker}"), "cells about": about_the_middle(pic)}})); print(v, e, flush=True)
