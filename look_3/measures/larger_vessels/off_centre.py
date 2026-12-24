"""Pictures of settings with the fovea a little off the centre, as a data set has them (0.12 mm a side, cut at 0.3): python off_centre.py DESIGN.json SETTINGS.json NAME EYES OUT WORKER WORKERS"""
import sys
sys.path[:0] = ["/dev/shm/look2"]
from search32 import *
import dataclasses
if __name__ == "__main__":
    design = json.loads(Path(sys.argv[1]).read_text()); x = json.loads(Path(sys.argv[2]).read_text())[sys.argv[3]]; out = Path(sys.argv[5]); out.mkdir(exist_ok=True, parents=True); worker, workers = int(sys.argv[6]), int(sys.argv[7]); centre = {n: v[1] for n, v in design["vary"].items()}; d = {**design, "params": {**design["params"], **{k[2:]: v for k, v in x.items() if k[:2] == "P:"}}}; y = {**centre, **{k: v for k, v in x.items() if k[:2] != "P:"}}; p, c = split15(d, y)
    for i, e in enumerate(sys.argv[4].split(",")):
        if i % workers != worker or (out / f"{sys.argv[3]}_{e}.png").exists(): continue
        fx, fy = np.clip(0.12 * np.random.default_rng([13, int(e)]).normal(size=2), -0.3, 0.3); state, nodes = any_eye(e); state = {**state, "params": {**state["params"], "fine_axes": (3.4, 3.4)}}; b = capillaries._begin(state, nodes, (float(fx), float(fy)), 3.0, {"side_trees": 1, **p}, None, None, False, None); half = 1.5 + b.params["margin"] + BEYOND; b = dataclasses.replace(b, box=(fx - half, fx + half, fy - half, fy + half))
        for s in STEPS: b = s(b)
        nd, sg, meta, grid = b.result; cam = camera(c); one = scene.build_scene(nd, sg, meta, surfaces.from_layer_grid(grid), cam, (float(fx), float(fy))); pic = acquire.acquire(one, 9000 * 0 + 7000 + int(e), Acquisition(), slabs=("superficial",)).images["superficial"]; Image.fromarray(pic).save(out / f"{sys.argv[3]}_{e}.export.png"); Image.fromarray(as_print(pic)).save(out / f"{sys.argv[3]}_{e}.png"); print(e, round(float(fx), 3), round(float(fy), 3), flush=True); gc.collect()
