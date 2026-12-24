"""Named settings about the centre of a design, the upper layer alone: python check32.py DESIGN.json SETTINGS.json EYE,EYE,... FOLDER WORKER WORKERS [nets]   (name -> values that differ from the centre; "P:" sets a parameter of the beds that the design does not vary)"""
import sys
sys.path[:0] = ["/dev/shm/look2"]
from search32 import *
NETS = Path("/dev/shm/look2/nets_32"); NETS.mkdir(exist_ok=True)
if __name__ == "__main__":
    design = json.loads(Path(sys.argv[1]).read_text()); settings = json.loads(Path(sys.argv[2]).read_text()); out = Path(sys.argv[4]); out.mkdir(exist_ok=True); worker, workers = (int(v) for v in sys.argv[5:7]); keep = "nets" in sys.argv; jobs = [(n, x, e) for e in sys.argv[3].split(",") for n, x in settings.items()]; centre = {n: v[1] for n, v in design["vary"].items()}
    for i, (n, x, e) in enumerate(jobs):
        if i % workers != worker or (out / f"{n}_{e}.json").exists(): continue
        began = time.time(); d = {**design, "params": {**design["params"], **{k[2:]: v for k, v in x.items() if k[:2] == "P:"}}}; y = {**centre, **{k: v for k, v in x.items() if k[:2] != "P:"}}; made, pic = built_and_seen(d, y, e, 7000 + int(e)); keep and pickle.dump(made, open(NETS / f"{n}_{e}.pkl", "wb")); Image.fromarray(pic).save(out / f"{n}_{e}.png"); (out / f"{n}_{e}.json").write_text(json.dumps({"eye": e, "name": n, "x": y, "numbers": {**numbers14(pic, f"m{worker}"), "cells about": about_the_middle(pic)}})); print(n, e, round(time.time() - began), "s", flush=True); gc.collect()
