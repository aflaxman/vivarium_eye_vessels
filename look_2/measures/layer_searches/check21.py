"""Named settings of the upper layer on eyes that the search did not see: python check21.py SETTINGS.json EYE,EYE,... FOLDER WORKER WORKERS   (SETTINGS: name -> the settings of a design, by the names of its "vary"; "looks": looks_max)"""
import os
os.environ.setdefault("LOOK2_SRC", "/dev/shm/look2/src_f")
from search15 import *
from check14 import any_eye
from outline import outline
NETS = Path("/dev/shm/look2/nets_u"); NETS.mkdir(exist_ok=True)
if __name__ == "__main__":
    design = json.loads(Path(os.environ.get("DESIGN", "design21.json")).read_text()); out = Path(sys.argv[3]); out.mkdir(exist_ok=True); worker, workers = (int(v) for v in sys.argv[4:6]); jobs = [(n, x, e) for e in sys.argv[2].split(",") for n, x in json.loads(Path(sys.argv[1]).read_text()).items()]
    for i, (n, x, e) in enumerate(jobs):
        if i % workers != worker or (out / f"{n}_{e}.json").exists():
            continue
        began = time.time(); x = dict(x); looks = x.pop("looks", None); p, c = split15(design, x); c = {**c, **({"looks_max": looks} if looks else {})}
        state, nodes = any_eye(e); state = {**state, "params": {**state["params"], "fine_axes": (4.6, 4.6)}}; f = NETS / f"{n}_{e}.pkl"
        made = pickle.load(open(f, "rb")) if f.exists() else capillaries.network(state, nodes, (0.0, 0.0), 3.0, {"side_trees": 1, **p}); f.exists() or pickle.dump(made, open(f, "wb"))
        pic = as_print(pictured(made, camera(c), 7000 + int(e))); Image.fromarray(pic).save(out / f"{n}_{e}.png"); v = {**numbers14(pic, f"u{worker}"), "cells about": about_the_middle(pic), "threads about": outline(pic)[4:]}; (out / f"{n}_{e}.json").write_text(json.dumps({"eye": e, "name": n, "numbers": {g: np.asarray(q, float).tolist() for g, q in v.items()}})); print(n, e, round(time.time() - began), "s", flush=True); gc.collect()
