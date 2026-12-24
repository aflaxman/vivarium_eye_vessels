"""Runs of the search with the new larger vessels: python search30.py DESIGN.json FOLDER FIRST LAST WORKER WORKERS.  A run is one net of one eye with one camera; "e:" eddies, "t:" branches at bends, "p:" "s:" beds, "c:" camera."""
import os, sys
os.environ.setdefault("LOOK2_SRC", "/dev/shm/look2/src_e")
sys.path[:0] = ["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p", "/dev/shm/look2"]
from search15 import *
from check14 import any_eye
import eddies
_quick = quick_deep_bed


def quicker(build):
    build = _quick(build); build.side_trees.of_beds.update({"lines_of_the_deep_bed": {}, "crowns": {}}); return build


capillaries._STEPS = tuple(quicker if step is _quick else step for step in capillaries._STEPS)


def drawn30(design, k):
    names = list(design["vary"]); z = np.clip(np.random.default_rng([design.get("draws", 30), k]).normal(size=len(names)), -1.8, 1.8) * (k >= len(design["eyes"])); return {n: plain(design["vary"][n], z[i]) for i, n in enumerate(names)}


def parted(design, x):
    """Parameters of the beds, places of the camera; and what the trial rules take is set."""
    eddies.NUMBERS.update(sides=0.0, others=0.0); eddies.KEEP.update(beside=0.0); eddies.side_trees._TRIAL_OUTER = 0.0; trial = {**design.get("trial", {}), **{n: v for n, v in x.items() if n[:2] in ("e:", "t:")}}
    for n, v in trial.items():
        if n[:2] == "e:": eddies.NUMBERS[n[2:]] = v
        elif n == "t:outer": eddies.side_trees._TRIAL_OUTER = v
    return split15(design, {n: v for n, v in x.items() if n[:2] in ("p:", "s:", "c:")})


def built_and_seen(design, x, e, seed):
    p, c = parted(design, x); state, nodes = any_eye(e); state = {**state, "params": {**state["params"], "fine_axes": (3.4, 3.4)}}; made = capillaries.network(state, nodes, (0.0, 0.0), 3.0, {"side_trees": 1, **p}); return made, as_print(pictured(made, camera(c), seed))


if __name__ == "__main__":
    design = json.loads(Path(sys.argv[1]).read_text()); folder = Path(sys.argv[2]); folder.mkdir(exist_ok=True); first, last, worker, workers = (int(v) for v in sys.argv[3:7])
    for k in range(first, last):
        if k % workers != worker or (folder / f"{k}_0.json").exists() or (folder / f"{k}.failed.txt").exists(): continue
        e, began = design["eyes"][k % len(design["eyes"])], time.time()
        try:
            x = drawn30(design, k); made, pic = built_and_seen(design, x, e, 1000 + 10 * k); Image.fromarray(pic).save(folder / f"{k}_0.png")
            (folder / f"{k}_0.json").write_text(json.dumps({"eye": e, "k": k, "x": x, "numbers": {**numbers14(pic, f"q{worker}"), "cells about": about_the_middle(pic)}, "seconds": round(time.time() - began, 1)}))
        except Exception:  # noqa: BLE001
            (folder / f"{k}.failed.txt").write_text(traceback.format_exc()[-1500:])
        gc.collect()
