"""The camera alone on fixed nets: python cam33.py DESIGN.json NETS_NAME EYES FOLDER FIRST LAST WORKER WORKERS"""
import sys
sys.path[:0] = ["/dev/shm/look2"]
from search32 import *
if __name__ == "__main__":
    design = json.loads(Path(sys.argv[1]).read_text()); name, eyes = sys.argv[2], sys.argv[3].split(","); folder = Path(sys.argv[4]); folder.mkdir(exist_ok=True); first, last, worker, workers = (int(v) for v in sys.argv[5:9]); names = [n for n in design["vary"] if n.startswith("c:")]; centre = {n: v[1] for n, v in design["vary"].items()}; nets = {}
    for k in range(first, last):
        if k % workers != worker or (folder / f"{k}_0.json").exists(): continue
        e = eyes[(k // workers) % len(eyes)]; began = time.time()
        if e not in nets: nets.clear(); nets[e] = pickle.load(open(f"/dev/shm/look2/nets_32/{name}_{e}.pkl", "rb"))
        z = np.clip(np.random.default_rng([design["draws"], 7, k]).normal(size=len(names)), -2, 2) * (k >= workers * len(eyes) // workers); x = {**centre, **{n: plain(design["vary"][n], 1.3 * z[i]) for i, n in enumerate(names)}}
        try:
            _, c = split15(design, x); pic = as_print(pictured(nets[e], camera(c), 1000 + 10 * k)); Image.fromarray(pic).save(folder / f"{k}_0.png"); (folder / f"{k}_0.json").write_text(json.dumps({"eye": e, "k": k, "x": x, "numbers": {**numbers14(pic, f"q{worker}"), "cells about": about_the_middle(pic)}, "seconds": round(time.time() - began, 1)}))
        except Exception:  # noqa: BLE001
            (folder / f"{k}.failed.txt").write_text(traceback.format_exc()[-1500:])
