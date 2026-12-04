"""Build one field of one eye with one of the three prototype copies, in this process alone,
and record what it cost.

    python run_field.py DESIGN SEED CX CY SIDE NAME [--params JSON] [--layer-params JSON]
                        [--out DIR] [--no-save] [--profile]

DESIGN is mesh, units or growth; CX may be the word "disc" (then CY is ignored and the field is
centred on the optic disc of the eye). The network goes to <design>/networks/NAME (or DIR/NAME)
in the interchange format, the record of the run to <design>/logs/NAME.run.json.

Every design is called as its own driver calls it, with its own defaults; nothing of the
prototype is changed.
"""

from __future__ import annotations

import argparse
import cProfile
import io
import json
import os
import pstats
import resource
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
UNITS_MARGIN = 0.6  # as make_networks.py of the units prototype


def rss_mb() -> float:
    with open("/proc/self/status") as handle:
        for line in handle:
            if line.startswith("VmRSS:"):
                return float(line.split()[1]) / 1024.0
    return float("nan")


def peak_mb() -> float:
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0


def cpu_s() -> float:
    usage = resource.getrusage(resource.RUSAGE_SELF)
    return usage.ru_utime + usage.ru_stime


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("design")
    parser.add_argument("seed", type=int)
    parser.add_argument("cx")
    parser.add_argument("cy")
    parser.add_argument("side", type=float)
    parser.add_argument("name")
    parser.add_argument("--params", default=None)
    parser.add_argument("--layer-params", default=None)
    parser.add_argument("--out", default=None)
    parser.add_argument("--no-save", action="store_true")
    parser.add_argument("--profile", action="store_true")
    args = parser.parse_args()

    design, seed, side, name = args.design, args.seed, args.side, args.name
    proto = HERE / design / "proto"
    sys.path.insert(0, str(proto))
    out_dir = Path(args.out) if args.out else HERE / design / "networks"
    out_dir.mkdir(parents=True, exist_ok=True)
    (HERE / design / "logs").mkdir(parents=True, exist_ok=True)
    prefix = out_dir / name
    params = json.loads(args.params) if args.params else None
    layer_params = json.loads(args.layer_params) if args.layer_params else None

    record: dict = dict(design=design, seed=seed, side=side, name=name, params=params, layer_params=layer_params)
    record["load_average_start"] = list(os.getloadavg())
    record["threads_env"] = {k: os.environ.get(k) for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "PYTHONHASHSEED", "NPY_DISABLE_CPU_FEATURES")}
    wall0, cpu0 = time.time(), cpu_s()

    import numpy as np  # noqa: F401
    import pandas as pd  # noqa: F401
    import scipy  # noqa: F401

    import interchange as ix

    record["rss_after_imports_mb"] = round(rss_mb(), 1)
    eyes = json.loads((HERE / "eyes" / "eyes.json").read_text())
    if args.cx == "disc":
        centre = tuple(float(v) for v in eyes[str(seed)]["disc"])
    else:
        centre = (float(args.cx), float(args.cy))
    record["centre"] = list(centre)

    profiler = cProfile.Profile() if args.profile else None

    if design == "mesh":
        import build
        import layers as layer_model
        from grow import grown

        if layer_params:
            layer_model.PARAMS.update(layer_params)  # Layers() reads the module dictionary; make_network offers no way in
        state, table = grown(seed)
        record["rss_after_eye_mb"] = round(rss_mb(), 1)
        wall1, cpu1 = time.time(), cpu_s()
        if profiler:
            profiler.enable()
        nodes, segs, meta = build.make_network(seed, centre, side, params=params, eye=(state, table))
        if profiler:
            profiler.disable()
        wall2, cpu2 = time.time(), cpu_s()
        record["peak_after_build_mb"] = round(peak_mb(), 1)
        if not args.no_save:
            ix.save(prefix, nodes, segs, meta)
            build.write_layers(str(prefix), seed, state["anat"], centre, side, build.PARAMS["margin"])
        record["own_timing"] = meta.get("seconds")
        record["margin"] = build.PARAMS["margin"]
        record["built_beyond_field_mm"] = build.PARAMS["margin"] + build.PARAMS["halo"]
    elif design == "units":
        import assemble as A
        from plan import eye_plan

        plan = eye_plan(seed)
        record["rss_after_eye_mb"] = round(rss_mb(), 1)
        wall1, cpu1 = time.time(), cpu_s()
        if profiler:
            profiler.enable()
        res = A.make(seed, centre, side, UNITS_MARGIN, prefix=None if args.no_save else prefix, params=params)
        if profiler:
            profiler.disable()
        wall2, cpu2 = time.time(), cpu_s()
        record["peak_after_build_mb"] = round(peak_mb(), 1)
        nodes, segs, meta = res["nodes"], res["segments"], res["meta"]
        record["own_timing"] = meta.get("seconds")
        record["margin"] = UNITS_MARGIN
        record["built_beyond_field_mm"] = UNITS_MARGIN + 0.08
        record["units"] = len(res["out"]["units"])
        record["unsolved_units"] = len(meta["unsolved_units"])
    elif design == "growth":
        import beds
        from grow_eye import grown

        state, table = grown(seed, HERE / design / "cache")
        record["rss_after_eye_mb"] = round(rss_mb(), 1)
        wall1, cpu1 = time.time(), cpu_s()
        if profiler:
            profiler.enable()
        field = beds.Field(state, table, seed, centre, side, params=params, layer_params=layer_params, verbose=False)
        nodes, segs, meta = field.build()
        if profiler:
            profiler.disable()
        wall2, cpu2 = time.time(), cpu_s()
        record["peak_after_build_mb"] = round(peak_mb(), 1)
        if not args.no_save:
            ix.save(prefix, nodes, segs, meta)
        record["own_timing"] = meta.get("timing_s")
        record["margin"] = field.p["margin"]
        record["built_beyond_field_mm"] = field.pad
        record["notes"] = meta.get("notes")
    else:
        raise SystemExit(f"unknown design {design}")

    wall3, cpu3 = time.time(), cpu_s()
    record.update(
        nodes=int(len(nodes)),
        segments=int(len(segs)),
        wall_s=dict(imports_and_eye=round(wall1 - wall0, 2), build=round(wall2 - wall1, 2), save=round(wall3 - wall2, 2)),
        cpu_s=dict(imports_and_eye=round(cpu1 - cpu0, 2), build=round(cpu2 - cpu1, 2), save=round(cpu3 - cpu2, 2)),
        peak_mb=round(peak_mb(), 1),
        load_average_end=list(os.getloadavg()),
    )
    if profiler:
        stream = io.StringIO()
        stats = pstats.Stats(profiler, stream=stream)
        stats.sort_stats("cumulative").print_stats(45)
        stats.sort_stats("tottime").print_stats(30)
        (HERE / design / "logs" / f"{name}.profile.txt").write_text(stream.getvalue())
    (HERE / design / "logs" / f"{name}.run.json").write_text(json.dumps(record, indent=1, default=float) + "\n")
    brief = {k: record[k] for k in ("design", "name", "nodes", "segments", "wall_s", "cpu_s", "peak_mb", "rss_after_eye_mb", "load_average_start")}
    print(json.dumps(brief), flush=True)


if __name__ == "__main__":
    main()
