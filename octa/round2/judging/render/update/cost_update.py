"""What the new forms cost: scenes with and without trains, an acquisition of every form as the first of its
seed, labels, memory.

    python -I -B cost_update.py [DEVICE ...]    -> out/cost_forms.json

Network: fitted 6001 (the largest of the designs' eye 6001: 149 thousand segments near the field), as delivered.
Per device two scenes, one after the other: without trains (as every caller of version 1 builds it) and with.
Acquisitions: seeds 11 to 13 for `all`, 21 to 23 for `vl`, 31 to 33 for `vlb`, each the first form of its seed
(nothing of a seed is in the scene's cache); the first `vl` of a process also makes the table of the law of a
look (once per device), which is timed apart. Then a second form of a seed that is already there.
"""
from __future__ import annotations

import json
import resource
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OCTA = HERE.parents[3]
sys.path.insert(0, str(HERE))
import octa_render as R  # noqa: E402

PREFIX = OCTA / "round2" / "fitted" / "networks" / "6001_fovea3mm"


def peak() -> int:
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0)


def timed(call) -> float:
    start = time.time()
    call()
    return round(time.time() - start, 2)


def main() -> None:
    names = sys.argv[1:] or ["angiovue_3mm", "triton_3mm", "plex_3mm"]
    path = HERE / "out" / "cost_forms.json"
    result = json.loads(path.read_text()) if path.exists() else {}
    net = R.load_network(PREFIX)
    for name in names:
        if name in result:
            continue
        entry: dict = {"network": "fitted 6001, 3 mm", "segments": int(len(net.segments))}
        vd = R.form_device(R.device(name), "vl")
        entry["law_table_seconds"] = timed(lambda: R.look_law(vd.speckle_cv, vd.speckle_pairs))
        entry["gain_table_seconds"] = timed(lambda: R.looks_gain(vd.speckle_cv, np.array([1.0, 2.0]), vd.speckle_pairs))
        start = time.time()
        scene = R.build_scene(net, name)
        entry["scene_without_trains"] = {"wall_seconds": round(time.time() - start, 1), **scene.seconds, "peak_memory_mb": peak()}
        entry["all_first_of_a_seed"] = [timed(lambda s=s: R.render(scene, s, "all")) for s in (11, 12, 13)]
        entry["vl_first_of_a_seed"] = [timed(lambda s=s: R.render(scene, s, "vl")) for s in (21, 22, 23)]
        entry["loss_after_all"] = timed(lambda: R.render(scene, 13, "loss"))
        entry["vl_after_all_of_the_seed"] = timed(lambda: R.render(scene, 13, "vl"))
        shot = R.render(scene, 23, "vl")
        entry["labels_vl"] = timed(lambda: R.labels(scene, shot))
        entry["peak_memory_mb_one_scene_labels"] = peak()
        del scene, shot
        start = time.time()
        scene = R.build_scene(net, name, trains=True)
        entry["scene_with_trains"] = {"wall_seconds": round(time.time() - start, 1), **scene.seconds, "trains": scene.counts["trains"], "peak_memory_mb": peak()}
        entry["vlb_first_of_a_seed"] = [timed(lambda s=s: R.render(scene, s, "vlb")) for s in (31, 32, 33)]
        entry["vl_first_of_a_seed_scene_with_trains"] = [timed(lambda s=s: R.render(scene, s, "vl")) for s in (41, 42)]
        entry["vlb_after_vl_of_the_seed"] = timed(lambda: R.render(scene, 42, "vlb"))
        shot = R.render(scene, 33, "vlb")
        entry["labels_vlb"] = timed(lambda: R.labels(scene, shot))
        entry["peak_memory_mb_scene_with_trains_labels"] = peak()
        a, v, b = (float(np.median(entry[k])) for k in ("all_first_of_a_seed", "vl_first_of_a_seed", "vlb_first_of_a_seed"))
        entry["medians"] = {"all": a, "vl": v, "vlb": b, "vlb_over_vl": round(b / v, 2), "vlb_over_all": round(b / a, 2), "vl_over_all": round(v / a, 2)}
        del scene, shot
        result[name] = entry
        path.write_text(json.dumps(result, indent=1, default=float) + "\n")
        print(name, json.dumps(entry["medians"]), "scene", entry["scene_without_trains"]["wall_seconds"], "->", entry["scene_with_trains"]["wall_seconds"], "s; peak", entry["peak_memory_mb_one_scene_labels"], "->", entry["peak_memory_mb_scene_with_trains_labels"], "MB", flush=True)


if __name__ == "__main__":
    main()
