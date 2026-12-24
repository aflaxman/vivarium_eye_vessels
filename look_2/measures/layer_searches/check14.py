"""Named settings of the upper layer on given eyes, by the package's code of LOOK2_SRC: python check14.py SETTINGS.json EYE,EYE,... FOLDER [WORKER WORKERS]   (SETTINGS: name -> {"p:...": , "c:...": }; a list has "x.0", "x.1")"""
import os, sys
os.environ.setdefault("LOOK2_SRC", "/dev/shm/look2/src_f")
import search14 as s
from search14 import *
from vivarium_eye_vessels.retina import plexus
assert capillaries.__file__.startswith(os.environ["LOOK2_SRC"]), capillaries.__file__
KEPT = Path("/dev/shm/look2/eyes"); KEPT.mkdir(exist_ok=True); NETS = Path("/dev/shm/look2/nets_f"); NETS.mkdir(exist_ok=True)


def any_eye(e):
    try:
        return eye(e)
    except FileNotFoundError:
        p = KEPT / f"eye_{e}.pkl"
        if not p.exists():
            state = plexus.run(int(e)); p.write_bytes(pickle.dumps(state))
        state = pickle.loads(p.read_bytes()); return state, network.vessel_network(state, int(e))


if __name__ == "__main__":
    out = Path(sys.argv[3]); out.mkdir(exist_ok=True); worker, workers = (int(v) for v in sys.argv[4:6]) if len(sys.argv) > 4 else (0, 1); jobs = [(n, x, e) for n, x in json.loads(Path(sys.argv[1]).read_text()).items() for e in sys.argv[2].split(",")]
    for i, (n, x, e) in enumerate(jobs):
        if i % workers != worker or (out / f"{n}_{e}.json").exists():
            continue
        began = time.time(); p, m, c = split({"params": {"halo": 1.4, "margin": 0.2}}, x); assert not m
        state, nodes = any_eye(e); made = capillaries.network(state, nodes, (0.0, 0.0), 3.0, {"side_trees": 1, **p}); built = time.time() - began; pickle.dump(made, open(NETS / f"{n}_{e}.pkl", "wb"))
        pic = as_print(pictured(made, camera(c), 7000 + int(e))); Image.fromarray(pic).save(out / f"{n}_{e}.png"); (out / f"{n}_{e}.json").write_text(json.dumps({"eye": e, "name": n, "numbers": numbers14(pic, f"c{worker}"), "built": round(built, 1)})); print(n, e, round(built), "s", flush=True); gc.collect()
