"""Saved nets with wider larger vessels, one camera: python widen.py DESIGN.json NETS_NAME EYES FOLDER F,F,F"""
import sys
sys.path[:0] = ["/dev/shm/look2"]
from search32 import *
if __name__ == "__main__":
    design = json.loads(Path(sys.argv[1]).read_text()); name, eyes = sys.argv[2], sys.argv[3].split(","); folder = Path(sys.argv[4]); folder.mkdir(exist_ok=True); x = {n: v[1] for n, v in design["vary"].items()}; _, c = split15(design, x)
    for e in eyes:
        nd, sg, meta, grid = pickle.load(open(f"/dev/shm/look2/nets_32/{name}_{e}.pkl", "rb")); role, r = sg.role.to_numpy(), sg.radius.to_numpy()
        for f in (float(v) for v in sys.argv[5].split(",")):
            stem = f"f{round(100 * f)}_{e}_0"
            if (folder / f"{stem}.json").exists(): continue
            w = np.where(np.isin(role, (0, 1)), f, np.where(np.isin(role, (2, 3)), 1 + (f - 1) * np.clip((2000 * r - 8) / 12, 0, 1), 1.0)); s = sg.copy(); s["radius"] = r * w; pic = as_print(pictured((nd, s, meta, grid), camera(c), 5)); Image.fromarray(pic).save(folder / f"{stem}.png")
            (folder / f"{stem}.json").write_text(json.dumps({"eye": e, "k": stem, "x": {}, "numbers": {**numbers14(pic, "wd"), "cells about": about_the_middle(pic)}})); print(stem, flush=True)
