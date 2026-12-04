"""Version 2 of the renderer against version 1: the old forms pixel for pixel, the new forms against the patch
of the continuity experiment.

    python -I -B test_update.py [CASE ...]      -> out/test_update.json (a case that is in the file is skipped)

For every case (mode, network, device) a scene is built with the snapshot of version 1
(octa/round3/render_v1/octa_render.py) and with the module under test (octa_render.py beside this file, or
the path in the environment variable RENDER_UNDER_TEST), and compared:
  - every picture of the forms of version 1 (three slabs, uint8), the linear arrays (float32) and, for the
    first seed, every label array: equal or not, and in how many pixels they differ; the new module renders
    the form "vl" between the old forms, so that what the new forms keep in the scene cannot leak into them;
  - with switches off (floor, tails, removal, speckle) and a weighted form, once per judging case;
  - the form "vl" with the numbers of floor and display of version 1 against the form "all" of the
    colleague's patched copy (continuity/model/code/render_vl/octa_render.py, built without loss): pixel for
    pixel; and "vl" twice with one seed.
One process, one scene of each module alive at a time.
"""
from __future__ import annotations

import importlib.util
import json
import os
import resource
import sys
import time
from dataclasses import replace
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OCTA = HERE.parents[3]
OUT = HERE / "out" / "test_update.json"
PATHS = {
    "old": OCTA / "round3" / "render_v1" / "octa_render.py",
    "new": Path(os.environ.get("RENDER_UNDER_TEST", HERE / "octa_render.py")),
    "patch": OCTA / "continuity" / "model" / "code" / "render_vl" / "octa_render.py",
}
UNITS = OCTA / "round2" / "judging" / "render" / "units_ref" / "networks"
JUDGE_NETS = OCTA / "design" / "judging_instrument" / "work" / "nets"
CASES = {
    "judging/units9001/angiovue_3mm": ("judging", UNITS / "9001_fovea3mm", "angiovue_3mm", (1, 2)),
    "judging/units9001/triton_3mm": ("judging", UNITS / "9001_fovea3mm", "triton_3mm", (1, 2)),
    "judging/units9001/plex_3mm": ("judging", UNITS / "9001_fovea3mm", "plex_3mm", (1, 2)),
    "judging/fitted6001/angiovue_3mm": ("judging", OCTA / "round2/fitted/networks/6001_fovea3mm", "angiovue_3mm", (1,)),
    "judging/lobules6001/triton_3mm": ("judging", OCTA / "round2/lobules/networks/6001_fovea3mm", "triton_3mm", (1,)),
    "judging/sprouts6001/plex_3mm": ("judging", OCTA / "round2/sprouts/networks/eye6001_3mm_fovea", "plex_3mm", (1,)),
    "experiment/units2001/angiovue_3mm": ("experiment", JUDGE_NETS / "units_2001_3", "angiovue_3mm", (1, 2)),
    "experiment/units2001/triton_3mm": ("experiment", JUDGE_NETS / "units_2001_3", "triton_3mm", (1, 2)),
    "experiment/units2001/plex_3mm": ("experiment", JUDGE_NETS / "units_2001_3", "plex_3mm", (1, 2)),
}


def load(which: str):
    spec = importlib.util.spec_from_file_location(f"octa_render_{which}", PATHS[which])
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def differing(a: np.ndarray, b: np.ndarray) -> int:
    a, b = np.asarray(a), np.asarray(b)
    if a.shape != b.shape or a.dtype != b.dtype:
        return -1
    return int((a != b).sum())


def compare_shots(old, new) -> dict:
    out = {"pictures": {slab: differing(old.images[slab], new.images[slab]) for slab in old.images}, "linear": {slab: differing(old.linear[slab], new.linear[slab]) for slab in old.linear}}
    out["clean"] = {slab: differing(old.clean[slab], new.clean[slab]) for slab in old.clean}
    out["expected"] = {slab: differing(old.expected[slab], new.expected[slab]) for slab in old.expected}
    out["threshold"] = {slab: differing(old.threshold[slab], new.threshold[slab]) for slab in old.threshold}
    out["same"] = all(v == 0 for part in out.values() for v in part.values())
    return out


START_VALUES = {"angiovue_3mm": (0.60, 1), "triton_3mm": (0.35, 3), "plex_3mm": (0.35, 3)}  # CV of a look and pairs: continuity/model, I2 (what the patched copy holds)


def run_case(name: str, modules: dict) -> dict:
    mode, prefix, device, seeds = CASES[name]
    old, new = modules["old"], modules["new"]
    start = time.time()
    result: dict = {"mode": mode, "network": str(prefix), "device": device, "seeds": list(seeds), "comparisons": {}}
    kwargs = dict(mode=mode, flow=True) if mode == "experiment" else {}
    net_old, net_new = old.load_network(prefix), new.load_network(prefix)
    scene_old = old.build_scene(net_old, device, **kwargs)
    result["scene_seconds_old"] = scene_old.seconds
    scene_new = new.build_scene(net_new, device, **kwargs)
    result["scene_seconds_new"] = scene_new.seconds
    result["forms_new"] = new.forms_of(scene_new)
    forms = ("all", "flow") if mode == "experiment" else ("all", "loss")
    with_new = mode == "judging"
    for seed in seeds:
        for form in forms:
            if with_new:  # a new form between the old ones
                new.render(scene_new, seed, "vl")
            a, b = old.render(scene_old, seed, form), new.render(scene_new, seed, form)
            entry = compare_shots(a, b)
            if seed == seeds[0]:
                la, lb = old.labels(scene_old, a), new.labels(scene_new, b)
                entry["labels"] = {"names_equal": sorted(la) == sorted(lb), "arrays": len(la), "differing": {k: differing(la[k], lb[k]) for k in la if k in lb and differing(la[k], lb[k]) != 0}}
                entry["same"] = entry["same"] and entry["labels"]["names_equal"] and not entry["labels"]["differing"]
            result["comparisons"][f"{form}/s{seed}"] = entry
    if mode == "judging":
        for label, switches in (("no floor", dict(floor=False)), ("no tails", dict(tails=False)), ("no removal", dict(removal=False)), ("no speckle", dict(speckle=False))):
            result["comparisons"][f"all/s{seeds[0]}/{label}"] = compare_shots(old.render(scene_old, seeds[0], "all", **switches), new.render(scene_new, seeds[0], "all", **switches))
        # a device with other floor numbers through dev=
        other_old = old.device(device, removal_residue=0.3, tail_weight=0.5)
        other_new = new.device(device, removal_residue=0.3, tail_weight=0.5)
        result["comparisons"][f"loss/s{seeds[0]}/dev="] = compare_shots(old.render(scene_old, seeds[0], "loss", dev=other_old), new.render(scene_new, seeds[0], "loss", dev=other_new))
        # the new form: twice the same; against the colleague's patch with the floor and display of version 1
        one, two = new.render(scene_new, seeds[0], "vl"), new.render(scene_new, seeds[0], "vl")
        result["vl_twice_same"] = all(np.array_equal(one.images[s], two.images[s]) for s in one.images)
        # the colleague's patch has the start values of the continuity experiment, the overlap constant, the floor
        # and the display of version 1: a scene of a device whose new forms have exactly that
        base = new.DEVICES[device]
        start_numbers = dict(zip(("speckle_cv", "speckle_pairs"), START_VALUES[device]))
        result["vl_numbers_of_the_module"] = {k: v for k, v in base.vl.items() if k in ("speckle_cv", "speckle_pairs", "overlap_b")}
        del scene_old, scene_new
        scene_start = new.build_scene(net_new, replace(base, vl=dict(start_numbers)), **kwargs)
        mine = new.render(scene_start, seeds[0], "vl")
        result["vl_record"] = {k: mine.record[k] for k in ("plateau_gain", "white_v", "instrument", "switches")}
        del scene_start
        if PATHS["patch"].exists():
            patch = modules.get("patch") or load("patch")
            modules["patch"] = patch
            if (patch.DEVICES[device].speckle_cv, patch.DEVICES[device].speckle_pairs) == (start_numbers["speckle_cv"], start_numbers["speckle_pairs"]):
                scene_patch = patch.build_scene(patch.load_network(prefix), device, loss_number=0)
                theirs = patch.render(scene_patch, seeds[0], "all")
                result["vl_against_patch"] = {"pictures": {slab: differing(theirs.images[slab], mine.images[slab]) for slab in theirs.images}, "linear_max_difference": {slab: float(np.abs(theirs.linear[slab].astype(float) - mine.linear[slab].astype(float)).max()) for slab in theirs.linear},
                                              "plateau_gain": [theirs.record["plateau_gain"], mine.record["plateau_gain"]]}  # fmt: skip
                result["vl_against_patch"]["same"] = all(v == 0 for v in result["vl_against_patch"]["pictures"].values())
                del scene_patch
            else:
                result["vl_against_patch"] = {"skipped": "the patched copy has other start values than this module"}
    result["all_old_forms_same"] = all(entry["same"] for entry in result["comparisons"].values())
    result["seconds"] = round(time.time() - start, 1)
    result["peak_memory_mb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0)
    return result


def main() -> None:
    names = sys.argv[1:] or list(CASES)
    results = json.loads(OUT.read_text()) if OUT.exists() else {}
    modules = {"old": load("old"), "new": load("new")}
    stamp = {"old": str(PATHS["old"]), "new": str(PATHS["new"])}
    import hashlib

    stamp["new_md5"] = hashlib.md5(PATHS["new"].read_bytes()).hexdigest()
    for name in names:
        key = f"{name}@{stamp['new_md5'][:8]}"
        if key in results:
            print(f"{name}: in the file (module {stamp['new_md5'][:8]})", flush=True)
            continue
        result = run_case(name, modules)
        result["modules"] = stamp
        results[key] = result
        OUT.write_text(json.dumps(results, indent=1, default=float) + "\n")
        bad = [k for k, v in result["comparisons"].items() if not v["same"]]
        line = f"{name}: old forms {'SAME' if result['all_old_forms_same'] else 'DIFFER in ' + ', '.join(bad)} ({len(result['comparisons'])} comparisons)"
        if "vl_against_patch" in result:
            line += f"; vl against the patch: {result['vl_against_patch']}"
        if "vl_twice_same" in result:
            line += f"; vl twice the same: {result['vl_twice_same']}"
        print(line + f"; {result['seconds']} s, {result['peak_memory_mb']} MB", flush=True)


if __name__ == "__main__":
    main()
