"""Named settings about the centre of a design on given eyes: python check30.py DESIGN.json SETTINGS.json EYE,EYE,... FOLDER WORKER WORKERS   (name -> values that differ from the centre)"""
import os, sys
sys.path[:0] = ["/dev/shm/look2"]
from search30 import *
NETS = Path("/dev/shm/look2/nets_30"); NETS.mkdir(exist_ok=True)
if __name__ == "__main__":
    design = json.loads(Path(sys.argv[1]).read_text()); settings = json.loads(Path(sys.argv[2]).read_text()); out = Path(sys.argv[4]); out.mkdir(exist_ok=True); worker, workers = (int(v) for v in sys.argv[5:7]); jobs = [(n, x, e) for e in sys.argv[3].split(",") for n, x in settings.items()]; centre = {n: v[1] for n, v in design["vary"].items()}
    for i, (n, x, e) in enumerate(jobs):
        if i % workers != worker or (out / f"{n}_{e}.json").exists(): continue
        began = time.time(); f = NETS / f"{n}_{e}.pkl"; made, pic = built_and_seen(design, {**centre, **x}, e, 7000 + int(e)); pickle.dump(made, open(f, "wb")); Image.fromarray(pic).save(out / f"{n}_{e}.png"); (out / f"{n}_{e}.json").write_text(json.dumps({"eye": e, "name": n, "x": {**centre, **x}, "numbers": {**numbers14(pic, f"k{worker}"), "cells about": about_the_middle(pic)}})); print(n, e, round(time.time() - began), "s", flush=True); gc.collect()
