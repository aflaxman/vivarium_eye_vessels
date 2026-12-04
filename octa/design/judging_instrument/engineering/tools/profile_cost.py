"""Where does the time of one scan go? cProfile of one prototype on units_fovea3, AngioVue 3 mm.

    python [-I -B] profile_cost.py PROTOTYPE OUT.json

thin volume: render (three slabs) and labels.make for the three slabs (response table from the cache).
export: Scene, a first render, a second render (layer signals cached), labels with the fine grid.
Writes, per stage, the CPU seconds and the 25 functions with the largest own time (tottime) and
the 25 with the largest cumulative time. The profiler adds overhead to Python-level calls; the
models spend their time in numpy and scipy, so the shares are near those of a plain run.
"""
from __future__ import annotations

import cProfile
import json
import pstats
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
for extra in (str(HERE), "/home/user/vivarium_eye_vessels/src"):
    if extra not in sys.path:
        sys.path.insert(0, extra)

import eng_lib as el  # noqa: E402


def profiled(call) -> tuple[object, dict]:
    profile = cProfile.Profile()
    cpu = time.process_time()
    profile.enable()
    result = call()
    profile.disable()
    cpu = time.process_time() - cpu
    stats = pstats.Stats(profile)
    rows = []
    for (filename, line, name), (cc, nc, tt, ct, callers) in stats.stats.items():
        rows.append({"function": f"{Path(filename).name}:{line}:{name}" if filename != "~" else name, "calls": nc, "own_s": tt, "cumulative_s": ct})
    own = sorted(rows, key=lambda r: -r["own_s"])[:25]
    cumulative = sorted(rows, key=lambda r: -r["cumulative_s"])[:25]
    return result, {"cpu_s": cpu, "own": own, "cumulative": cumulative}


def main() -> None:
    prototype, out_path = sys.argv[1], Path(sys.argv[2])
    network = "units_fovea3"
    nodes, segments, meta = el.load(network)
    centre = tuple(meta["field"]["centre"])
    layers = el.design_layers(network, meta)
    result: dict = {"prototype": prototype, "network": network, "preset": "angiovue_3mm", "load_start": el.load_average()}
    if prototype == "physics":
        oi, lb = el.physics_modules()
        preset = oi.PRESETS["angiovue_3mm"]
        table, computed = el.safe_response(oi, lb, preset, el.PHYSICS_PROTO / f"response_{preset.name}.json")
        result["table_computed"] = computed
        out, result["render"] = profiled(lambda: oi.render(nodes, segments, layers, preset, centre=centre, seed=1))
        _, result["labels"] = profiled(lambda: [lb.make(out, layers, preset, slab, meta=meta, centre=centre, table=table) for slab in out["slabs"]])
    else:
        oi, lb, rz = el.export_modules()
        preset = oi.PRESETS["angiovue_3mm"]
        used = el.flat_depth_nodes(nodes, layers, "ANGIOVUE")
        scene, result["scene"] = profiled(lambda: oi.Scene(used, segments, meta, preset))
        shot, result["render_first"] = profiled(lambda: oi.render(scene, seed=1))
        shot, result["render_second"] = profiled(lambda: oi.render(scene, seed=2))
        _, result["labels"] = profiled(lambda: lb.labels(scene, shot, fine=True))
    result["peak_mb"] = el.peak_mb()
    out_path.write_text(json.dumps(result, indent=1, default=float))
    for stage, value in result.items():
        if isinstance(value, dict):
            print(f"\n== {stage}: {value['cpu_s']:.1f} CPU s; largest own times")
            for row in value["own"][:14]:
                print(f"   {row['own_s']:6.2f} s  {row['calls']:6d} calls  {row['function'][:90]}")


if __name__ == "__main__":
    main()
