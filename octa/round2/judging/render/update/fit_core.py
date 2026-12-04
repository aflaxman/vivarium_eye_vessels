"""The two core numbers of the forms "vl" and "vlb" that the verification of the continuity experiment
calls fitted numbers (continuity/verify/verify_answer.md, faults 1, 3 and 4; section 6, steps 2 and 3): the
coefficient of variation of one look (`speckle_cv`) and the overlap constant (`overlap_b`), fitted together.

    python -I -B fit_core.py DEVICE [eyes=9001,9002,9003] [b=0.32,0.25,...] [cv=0.46,0.53,...] [pairs=1]
        -> out/fit_core_DEVICE.json (a cell (b, eye) that is in the file is skipped; the choice is made again at every run)

Networks: round 1 "units", eyes 9001 to 9003 of `render/units_ref/networks` (no design of round 2 is built on
them, no panel uses them), with the switches drawn_cut_um 15 and nerve_fibre_bed False: a slab that holds
what a real one holds, as the floor is fitted (fit_vl.py). Form "vl", noise seed 1. The floor, the white and
the deep slab are those of vl_numbers.json at the time of the run; fit_vl.py fits them again afterwards
("do not fit the white first").

What the two numbers are set on, all three the measuring judge's statistics of the superficial picture, real
values from the development pictures only (`render/out/real_reference.json`: ROSE-1 training folders, numbers
only; OCTAGON; AROMA graded Good):
  wide_grain_cv          grain along the plateau of wide vessels: the look alone decides it
  ridge_beading_cv       beading along capillary ridges: the look at one to two looks
  ridge_brightness_rel   brightness of capillary ridges over the plateau V: the overlap constant and the look
Never on density, skeleton length, median grey or zone size. Cost of a cell (b, cv): the sum over the three of
the squared miss of the median of the eyes, in real SDs between pictures (robust SD or interquartile range
over 1.35, never under a twentieth of the real median). The cell of least cost is taken; the grid is the
resolution of the fit. Other statistics of the same pictures are written beside them and are not fitted.

pairs: the number of Weibull variates behind one look (the shape of its law; the experiment's start values:
1 for the AngioVue, 3 for Triton and PLEX Elite, which its verification found underived for those two). At a
given CV the capillary beads alike, but the plateau of a wide vessel (the largest of 8 looks) is the less
grainy the lighter the upper end of the law, and one Weibull variate has a lighter upper end than the mean of
three of a larger spread. Cells of another number of pairs than the start value are kept beside the others
(key "b|eye|pN"). The start value stays unless another number lowers the least cost by more than 1.
(Outcome, 3 December: it does not. At equal grain of the plateau a capillary beads alike with one variate
and with three; the hypothesis that the pairs decide how the two stand to each other is refuted.)
"""
from __future__ import annotations

import json
import resource
import sys
import time
from dataclasses import asdict, is_dataclass, replace
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RENDER = HERE.parent
sys.path.insert(0, str(HERE))
import octa_render as R  # noqa: E402

sys.path.append(str(RENDER))
import instrument_stats as st  # noqa: E402

UNITS = RENDER / "units_ref" / "networks"
SWITCHES = dict(drawn_cut_um=15, nerve_fibre_bed=False)
SEED = 1
REAL = json.loads((RENDER / "out" / "real_reference.json").read_text())
TARGETS = ("wide_grain_cv", "ridge_beading_cv", "ridge_brightness_rel")
BESIDE = ("ridge_fwhm_um", "ridge_brightness_p10_rel", "ridge_brightness_p90_rel", "ridge_beading_r1", "wide_fwhm_um", "grey_p50_rel", "skeleton_mm_per_mm2", "V", "ridge_gap_rel")
START_PAIRS = {"angiovue_3mm": 1, "triton_3mm": 3, "plex_3mm": 3}  # continuity/model, I2
GRIDS = {
    "angiovue_3mm": {"b": (0.32, 0.25, 0.19, 0.14), "cv": (0.46, 0.53, 0.60, 0.67)},
    "triton_3mm": {"b": (0.50, 0.40, 0.31, 0.24), "cv": (0.24, 0.29, 0.35, 0.41)},
    "plex_3mm": {"b": (0.55, 0.44, 0.34, 0.26), "cv": (0.14, 0.19, 0.24, 0.30, 0.35)},
}


def spread(t: dict) -> float:
    return max(t["robust_sd"], (t["q75"] - t["q25"]) / 1.35, 0.05 * abs(t["median"]))


def cell_key(b: float, eye: int, pairs: int, start_pairs: int) -> str:
    return f"{b}|{eye}" if pairs == start_pairs else f"{b}|{eye}|p{pairs}"


def choose(result: dict, device: str, eyes: list) -> dict:
    real = REAL[device]["slabs"]["superficial"]
    start_pairs = int(result["start_pairs"])
    all_pairs = sorted({start_pairs} | {int(key.split("|p")[1]) for key in result["cells"] if "|p" in key})
    # The grain of wide vessels does not depend on the overlap constant (a plateau is all lumen) and the
    # judge's rule finds a piece of 240 um of wide vessel in few of these pictures (none in some eyes): it is
    # pooled over the overlap constants, per number of pairs and CV: the median of every picture that gave one.
    grain: dict = {}
    for key, cell in result["cells"].items():
        pairs = int(key.split("|p")[1]) if "|p" in key else start_pairs
        for cv, row in cell.items():
            v = row.get("superficial", {}).get("wide_grain_cv")
            if v is not None and np.isfinite(v):
                grain.setdefault((pairs, cv), []).append(v)
    table = []
    for pairs, b, cv in ((pairs, b, cv) for pairs in all_pairs for b in result["grid"]["b"] for cv in result["grid"]["cv"]):
        if True:
            rows = [result["cells"].get(cell_key(b, eye, pairs, start_pairs), {}).get(str(cv)) for eye in eyes]
            rows = [r for r in rows if r]
            if len(rows) < len(eyes):
                continue
            entry = {"pairs": pairs, "b": b, "cv": cv, "n": len(rows)}
            cost = 0.0
            for key in TARGETS + BESIDE:
                values = [r["superficial"].get(key) for r in rows]
                values = [v for v in values if v is not None and np.isfinite(v)]
                if not values:
                    continue
                entry[key] = float(np.median(values))
                if key == "wide_grain_cv":
                    continue
                if key in TARGETS:
                    miss = (entry[key] - real[key]["median"]) / spread(real[key])
                    entry[f"miss_{key}"] = float(miss)
                    cost += miss * miss
            pooled = grain.get((pairs, str(cv)), [])
            entry["wide_grain_pictures"] = len(pooled)
            if pooled:
                entry["wide_grain_cv"] = float(np.median(pooled))
                miss = (entry["wide_grain_cv"] - real["wide_grain_cv"]["median"]) / spread(real["wide_grain_cv"])
                entry["miss_wide_grain_cv"] = float(miss)
                cost += miss * miss
            else:
                entry.pop("wide_grain_cv", None)
            deep = [r["deep"].get("ridge_brightness_rel") for r in rows if r.get("deep")]
            deep = [v for v in deep if v is not None and np.isfinite(v)]
            if deep:
                entry["deep_ridge_brightness_rel"] = float(np.median(deep))
            entry["cost"] = float(cost)
            table.append(entry)
    if not table:
        return {}
    # The start value of the pairs stays unless another number lowers the least cost by more than 1 (one
    # squared real SD): three eyes and one acquisition do not tell cells apart that differ by less.
    best = min((e for e in table if e["pairs"] == start_pairs), key=lambda e: e["cost"], default=None)
    other = min((e for e in table if e["pairs"] != start_pairs), key=lambda e: e["cost"], default=None)
    if best is None or (other is not None and other["cost"] < best["cost"] - 1.0):
        best = other
    return {"table": table, "rule_for_the_pairs": "the start value stays unless another number of pairs lowers the least cost by more than 1",
            "least_cost_with_other_pairs": None if other is None else {"overlap_b": other["b"], "speckle_cv": other["cv"], "speckle_pairs": other["pairs"], "cost": other["cost"]},
            "chosen": {"overlap_b": best["b"], "speckle_cv": best["cv"], "speckle_pairs": best["pairs"], "cost": best["cost"]}, "real": {key: {"median": real[key]["median"], "sd": spread(real[key]), "n": real[key]["n"]} for key in TARGETS},
            "real_beside": {key: {"median": real[key]["median"], "sd": spread(real[key])} for key in BESIDE if real.get(key) and real[key].get("n")}}  # fmt: skip


def main() -> None:
    args = [a for a in sys.argv[1:] if "=" not in a]
    options = dict(a.split("=") for a in sys.argv[1:] if "=" in a)
    device = args[0]
    eyes = [int(e) for e in options.get("eyes", "9001,9002,9003").split(",")]
    grid = {name: tuple(float(v) for v in options[name].split(",")) if name in options else GRIDS[device][name] for name in ("b", "cv")}
    path = HERE / "out" / f"fit_core_{device}.json"
    result = json.loads(path.read_text()) if path.exists() else {"device": device, "cells": {}}
    result["grid"] = {name: sorted(set(result.get("grid", {}).get(name, [])) | set(grid[name])) for name in ("b", "cv")}
    result["switches"], result["form"], result["seed"] = SWITCHES, "vl", SEED
    base = R.DEVICES[device]
    result.setdefault("start_pairs", START_PAIRS[device])
    pairs = int(options.get("pairs", result["start_pairs"]))
    result["numbers_at_the_run"] = {k: (asdict(v) if is_dataclass(v) else v) for k, v in base.vl.items() if k not in ("exports",)}
    um = base.pitch_um
    start = time.time()
    for b in grid["b"]:
        for eye in eyes:
            cell = result["cells"].setdefault(cell_key(b, eye, pairs, int(result["start_pairs"])), {})
            todo = [cv for cv in grid["cv"] if str(cv) not in cell]
            if not todo:
                continue
            net = R.load_network(UNITS / f"{eye}_fovea3mm")
            scene = R.build_scene(net, replace(base, vl=dict(base.vl, overlap_b=b)), label_layers=False, **SWITCHES)
            for cv in todo:
                shot_scene = replace(scene, device=replace(scene.device, vl=dict(scene.device.vl, speckle_cv=cv, speckle_pairs=pairs)), cache={})
                shot = R.render(shot_scene, SEED, "vl")
                assert shot.record["instrument"]["overlap_b"] == b and shot.record["instrument"]["speckle_cv"] == cv and shot.record["instrument"]["speckle_pairs"] == pairs
                try:
                    judged = st.scan_statistics({slab: img.astype(np.float32) for slab, img in shot.images.items()}, um, device)
                except Exception as error:
                    judged = {"superficial": {"failed": repr(error)}}
                keep = {slab: {k: float(v) for k, v in judged.get(slab, {}).items() if isinstance(v, (int, float, np.floating, np.integer)) and (k in TARGETS or k in BESIDE)} for slab in ("superficial", "deep")}
                cell[str(cv)] = keep
                s = keep["superficial"]
                print(f"{device} pairs {pairs} b {b} eye {eye} cv {cv}: wide grain {s.get('wide_grain_cv', float('nan')):.4f}, beading {s.get('ridge_beading_cv', float('nan')):.4f}, ridges over V {s.get('ridge_brightness_rel', float('nan')):.4f}, "
                      f"ridge width {s.get('ridge_fwhm_um', float('nan')):.1f} um | {time.time() - start:.0f} s", flush=True)  # fmt: skip
                del shot, shot_scene
            path.write_text(json.dumps(result, indent=1, default=float) + "\n")
            del scene, net
    result.update(choose(result, device, eyes))
    result["peak_memory_mb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0)
    path.write_text(json.dumps(result, indent=1, default=float) + "\n")
    real = result.get("real", {})
    print(f"{device}: real " + ", ".join(f"{key} {real[key]['median']:.4f} (SD {real[key]['sd']:.4f})" for key in real))
    for e in result.get("table", []):
        print(f"  pairs {e['pairs']} b {e['b']:.2f} cv {e['cv']:.2f}: grain {e.get('wide_grain_cv', float('nan')):.4f} ({e.get('wide_grain_pictures', 0)}) beading {e.get('ridge_beading_cv', float('nan')):.4f} ridges {e.get('ridge_brightness_rel', float('nan')):.4f} width {e.get('ridge_fwhm_um', float('nan')):.1f} | cost {e['cost']:.2f}")
    print(f"{device}: chosen {result.get('chosen')}, {time.time() - start:.0f} s, peak {result['peak_memory_mb']} MB", flush=True)


if __name__ == "__main__":
    main()
