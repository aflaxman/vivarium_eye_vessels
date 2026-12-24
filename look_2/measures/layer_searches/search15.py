"""Runs of the search for the upper layer cut at the border of the layers: python search15.py DESIGN.json FOLDER FIRST LAST WORKER WORKERS.  A run is one net of one eye with several cameras."""
import os
os.environ.setdefault("LOOK2_SRC", "/dev/shm/look2/src_f")
import search14 as old
from search14 import *
from rim_cells import cells
from vivarium_eye_vessels.retina import bed_params as bp
assert capillaries.__file__.startswith(os.environ["LOOK2_SRC"]), capillaries.__file__


def split15(design, x):
    """Parameters of the beds and places of the camera; ``s:`` is the scale of a pair."""
    p = dict(design.get("params", {})); c = dict(design.get("camera", {}))
    for n, v in x.items():
        kind, name = n.split(":", 1)
        if kind == "s":
            p[name] = tuple(v * q for q in bp.PARAMS[name])
    q, m, k = old.split({"params": p, "camera": c}, {n: v for n, v in x.items() if not n.startswith("s:")}); assert not m; return q, k


def about_the_middle(pic):
    v = cells(pic); return [v[0], v[5], v[10], *(float(np.log(max(v[i], 100.0))) for i in (1, 6, 11)), v[2], v[7], v[12], v[3], v[8], v[13], v[4], v[9], v[14]]


def drawn15(design, k, camera_number):
    names = list(design["vary"]); z = np.clip(np.random.default_rng([15, k]).normal(size=len(names)), -1.8, 1.8); w = np.clip(np.random.default_rng([15, k, 7 + camera_number]).normal(size=len(names)), -1.8, 1.8)
    if k < len(design["eyes"]):  # the centre first, once an eye
        z = z * 0.0; w = w * (camera_number > 0)
    return {n: plain(design["vary"][n], w[i] if n.startswith("c:") else z[i]) for i, n in enumerate(names)}


def quick_deep_bed(build):
    """The deep bed as it was grown: the upper slab does not show it, and this takes a third of the time."""
    from vivarium_eye_vessels.retina import places
    dives = build.beds[capillaries._INTERMEDIATE].bed.dives; standing, build.pathways = places.deep_places(build.plan, build.drawn, build.fields, dives, build.pathways, build.params); capillaries._deeper_bed(build, capillaries._DEEP, standing); return build


capillaries._STEPS = tuple(quick_deep_bed if step.__name__ == "_deep_bed" else step for step in capillaries._STEPS)


if __name__ == "__main__":
    from check14 import any_eye
    design = json.loads(Path(sys.argv[1]).read_text()); folder = Path(sys.argv[2]); folder.mkdir(exist_ok=True); first, last, worker, workers = (int(v) for v in sys.argv[3:7]); cameras = design.get("cameras", 3)
    for k in range(first, last):
        if k % workers != worker or (folder / f"{k}_0.json").exists() or (folder / f"{k}.failed.txt").exists():
            continue
        e, began = design["eyes"][k % len(design["eyes"])], time.time()
        try:
            for j in range(cameras):
                x = drawn15(design, k, j); p, c = split15(design, x)
                if j == 0:
                    state, nodes = any_eye(e); state = {**state, "params": {**state["params"], "fine_axes": (4.6, 4.6)}}; made = capillaries.network(state, nodes, (0.0, 0.0), 3.0, {"side_trees": 1, **p}); built = time.time() - began
                pic = as_print(pictured(made, camera(c), 1000 + 10 * k + j)); Image.fromarray(pic).save(folder / f"{k}_{j}.png")
                (folder / f"{k}_{j}.json").write_text(json.dumps({"eye": e, "k": k, "x": x, "numbers": {**numbers14(pic, f"s{worker}"), "cells about": about_the_middle(pic)}, "seconds": round(time.time() - began, 1), "built": round(built, 1)}))
        except Exception:  # noqa: BLE001
            (folder / f"{k}.failed.txt").write_text(traceback.format_exc()[-1500:])
        gc.collect()
