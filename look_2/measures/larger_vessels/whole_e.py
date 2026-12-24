"""Whole fields with trial settings of the larger vessels: python whole_e.py SETTINGS.json EYE,EYE,... FOLDER WORKER WORKERS   (name -> parameters of the beds, "e:" eddies, "c:" places of the camera over those of za)"""
import os, sys, json, time, gc, pickle
os.environ.setdefault("LOOK2_SRC", "/dev/shm/look2/src_e")
sys.path[:0] = ["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p", "/dev/shm/look2"]
from search15 import *
from check14 import any_eye
from outline import outline
import eddies
_quick = quick_deep_bed


def quicker(build):
    build = _quick(build); build.side_trees.of_beds.update({"lines_of_the_deep_bed": {}, "crowns": {}}); return build


capillaries._STEPS = tuple(quicker if step is _quick else step for step in capillaries._STEPS)
NETS = Path("/dev/shm/look2/nets_e"); NETS.mkdir(exist_ok=True); ZA = json.load(open("/dev/shm/look2/za_split.json"))
if __name__ == "__main__":
    settings = json.loads(Path(sys.argv[1]).read_text()); out = Path(sys.argv[3]); out.mkdir(exist_ok=True); worker, workers = (int(v) for v in sys.argv[4:6]); jobs = [(n, x, e) for e in sys.argv[2].split(",") for n, x in settings.items()]
    for i, (n, x, e) in enumerate(jobs):
        if i % workers != worker or (out / f"{n}_{e}.json").exists(): continue
        began = time.time(); eddies.NUMBERS.update(sides=0.0, others=0.0); eddies.KEEP.update(beside=x.get('k:beside', 0.0)); eddies.side_trees._TRIAL_OUTER = x.get('t:outer', 0.0); eddies.NUMBERS.update({k[2:]: v for k, v in x.items() if k[:2] == "e:"}); p = {**ZA["p"], **{k: v for k, v in x.items() if k[:2] not in ("e:", "c:", "k:", "t:")}, "halo": 1.5}; c = {**ZA["c"], **{k[2:]: v for k, v in x.items() if k[:2] == "c:"}}
        state, nodes = any_eye(e); state = {**state, "params": {**state["params"], "fine_axes": (3.4, 3.4)}}; f = NETS / f"{n}_{e}.pkl"
        made = pickle.load(open(f, "rb")) if f.exists() else capillaries.network(state, nodes, (0.0, 0.0), 3.0, {"side_trees": 1, **p}); f.exists() or pickle.dump(made, open(f, "wb"))
        pic = as_print(pictured(made, camera(c), 7000 + int(e))); Image.fromarray(pic).save(out / f"{n}_{e}.png"); v = {**numbers14(pic, f"e{worker}"), "cells about": about_the_middle(pic), "threads about": outline(pic)[4:]}; (out / f"{n}_{e}.json").write_text(json.dumps({"eye": e, "name": n, "numbers": {g: np.asarray(q, float).tolist() for g, q in v.items()}})); print(n, e, round(time.time() - began), "s", flush=True); gc.collect()
