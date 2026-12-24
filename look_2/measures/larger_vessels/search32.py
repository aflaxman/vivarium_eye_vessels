"""Runs of the search with the new larger vessels, the upper layer alone in a small surround: python search32.py DESIGN.json FOLDER FIRST LAST WORKER WORKERS."""
import os, sys
os.environ.setdefault("LOOK2_SRC", "/dev/shm/look2/src_p")
sys.path[:0] = ["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p", "/dev/shm/look2"]
import dataclasses
from search15 import *
from check14 import any_eye
from vivarium_eye_vessels.retina import places as _places
BEYOND = 0.35


def grown_deeper(build):
    """Both deeper beds as they were grown without side trees: the upper slab shows neither."""
    dives = build.beds[capillaries._SUPERFICIAL].bed.dives; standing, build.pathways = _places.intermediate_places(build.plan, build.drawn, build.fields, dives, build.pathways, build.params); capillaries._deeper_bed(build, capillaries._INTERMEDIATE, standing, can_dive=capillaries._stands(build, capillaries._DEEP), node_depth=build.fields.intermediate_depth)
    dives = build.beds[capillaries._INTERMEDIATE].bed.dives; standing, build.pathways = _places.deep_places(build.plan, build.drawn, build.fields, dives, build.pathways, build.params); capillaries._deeper_bed(build, capillaries._DEEP, standing); build.side_trees.of_beds.update({"lines_of_the_intermediate_bed": {}, "lines_of_the_deep_bed": {}, "crowns": {}}); return build


_named = {s.__name__: s for s in capillaries._STEPS}
STEPS = [grown_deeper if n == "_intermediate_bed" else s for n, s in _named.items() if n not in ("quick_deep_bed", "_deep_bed", "quicker", "_flow")]


def upper_net(state, nodes, p, beyond=BEYOND):
    b = capillaries._begin(state, nodes, (0.0, 0.0), 3.0, {"side_trees": 1, **p}, None, None, False, None); half = 1.5 + b.params["margin"] + beyond; b = dataclasses.replace(b, box=(-half, half, -half, half))
    for s in STEPS: b = s(b)
    return b.result


def drawn_of(design, k):
    names = list(design["vary"]); z = np.clip(np.random.default_rng([design["draws"], k]).normal(size=len(names)), -1.8, 1.8) * (k >= len(design["eyes"])); return {n: plain(design["vary"][n], z[i]) for i, n in enumerate(names)}


def built_and_seen(design, x, e, seed):
    p, c = split15(design, x); state, nodes = any_eye(e); state = {**state, "params": {**state["params"], "fine_axes": (3.0, 3.0)}}; made = upper_net(state, nodes, p); return made, as_print(pictured(made, camera(c), seed))


if __name__ == "__main__":
    design = json.loads(Path(sys.argv[1]).read_text()); folder = Path(sys.argv[2]); folder.mkdir(exist_ok=True); first, last, worker, workers = (int(v) for v in sys.argv[3:7])
    for k in range(first, last):
        if k % workers != worker or (folder / f"{k}_0.json").exists() or (folder / f"{k}.failed.txt").exists(): continue
        e, began = design["eyes"][k % len(design["eyes"])], time.time()
        try:
            x = drawn_of(design, k); made, pic = built_and_seen(design, x, e, 1000 + 10 * k); Image.fromarray(pic).save(folder / f"{k}_0.png")
            (folder / f"{k}_0.json").write_text(json.dumps({"eye": e, "k": k, "x": x, "numbers": {**numbers14(pic, f"r{worker}"), "cells about": about_the_middle(pic)}, "seconds": round(time.time() - began, 1)}))
        except Exception:  # noqa: BLE001
            (folder / f"{k}.failed.txt").write_text(traceback.format_exc()[-1500:])
        gc.collect()
