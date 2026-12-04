"""What an acquisition of `vlb` costs against one of `vl`, in processor time.

    python -I -B cost_cpu.py [DEVICE ...]    -> out/cost_cpu.json

`cost_update.py` timed by the clock on a machine that other jobs kept busy, and its times of one form vary by
a factor of two. Here: the processor time of this process (time.process_time), which the other jobs do not
enter. Network: fitted 6001 (the largest of the designs' eye 6001), as delivered, one scene with trains per
device. First one acquisition of each form that is not counted (it makes what is made once per scene or
process: the table of the law, the looks seen, the lattice matrices and the share of the beam over lumen of
the trains). Then `all`, `vl` and `vlb`, each on three seeds of its own, each the first form of its seed.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OCTA = HERE.parents[3]
sys.path.insert(0, str(HERE))
import octa_render as R  # noqa: E402

PREFIX = OCTA / "round2" / "fitted" / "networks" / "6001_fovea3mm"


def timed(call) -> tuple[float, float]:
    wall, cpu = time.time(), time.process_time()
    call()
    return round(time.process_time() - cpu, 2), round(time.time() - wall, 2)


def main() -> None:
    names = sys.argv[1:] or ["angiovue_3mm", "triton_3mm", "plex_3mm"]
    path = HERE / "out" / "cost_cpu.json"
    result = json.loads(path.read_text()) if path.exists() else {}
    net = R.load_network(PREFIX)
    for name in names:
        if name in result:
            continue
        wall, cpu = time.time(), time.process_time()
        scene = R.build_scene(net, name, trains=True, label_layers=False)
        scene_time = (round(time.process_time() - cpu, 1), round(time.time() - wall, 1))
        for form, seed in (("all", 10), ("vl", 20), ("vlb", 30)):
            R.render(scene, seed, form)
        entry = {"network": "fitted 6001, 3 mm, as delivered", "scene_with_trains_cpu_and_wall_seconds": scene_time}
        for form, seeds in (("all", (11, 12, 13)), ("vl", (21, 22, 23)), ("vlb", (31, 32, 33))):
            times = [timed(lambda s=s: R.render(scene, s, form)) for s in seeds]
            entry[form] = {"cpu_seconds": [t[0] for t in times], "wall_seconds": [t[1] for t in times], "cpu_median": float(np.median([t[0] for t in times]))}
        entry["vlb_over_vl_cpu"] = round(entry["vlb"]["cpu_median"] / entry["vl"]["cpu_median"], 2)
        entry["vl_over_all_cpu"] = round(entry["vl"]["cpu_median"] / entry["all"]["cpu_median"], 2)
        entry["vlb_over_all_cpu"] = round(entry["vlb"]["cpu_median"] / entry["all"]["cpu_median"], 2)
        result[name] = entry
        path.write_text(json.dumps(result, indent=1) + "\n")
        print(name, json.dumps(entry), flush=True)
        del scene


if __name__ == "__main__":
    main()
