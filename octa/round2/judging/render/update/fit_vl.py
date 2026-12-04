"""The numbers of the forms "vl" and "vlb" that are fitted: the white of each export, the floor of the
superficial slab in the ring between the capillaries, and floor, residue and gain of the deep slab.

    python -I -B fit_vl.py DEVICE [steps=baseline,white,inner,deep_gain,outer,residue,gains,final] [eyes=9001,9002,9003,9004]
        -> out/fit_vl_DEVICE.json (a step that is in the file is skipped; delete its entry to run it again)

Networks: round 1 "units", the four eyes 9001 to 9004 of `render/units_ref/networks` (no design of round 2 is
built on them, no panel uses them), WITH THE SWITCHES drawn_cut_um 15 and nerve_fibre_bed False: a slab that
holds what a real one holds (continuity/model, log 15:01). Form "vl", noise seeds 1 and 2: eight pictures.
Real pictures: numbers only, development parts only: `render/out/real_reference.json` (the judge's statistics
of ROSE-1 training, OCTAGON, AROMA Good) and the per-picture measures of the continuity experiment
(`continuity/real/out/measured__real__*.jsonl`: floor level, grain and black share in the ring of 0.5 to
1.4 mm, the 99th percentile W). Nothing here reads a network of a design under judgement.

What each number is set on (never on density, skeleton length, median grey or zone size):
  white      (I5) the 99th percentile of the superficial picture at its real grey level (W: the white that the
             cuts of target 1 are shares of). Triton keeps its white per picture. The export "giarratano": the
             same on regions of 91 px beside the zone against Giarratano's regions 1 to 30.
  inner      (I4) cells_per_um and scale_per_um of the inner noise on: floor level, floor grain and black share
             in the ring between the capillaries (the continuity colleague's target 8), mean, SD and black share
             of the ring at the pit's edge, the black share of the picture, and the pit itself (mean, SD, black
             share, 95th percentile), which holds the numbers that are not moved. PLEX Elite (a pedestal and a
             local background instead of cells): offset of the inner noise and amount of the local background.
  deep_gain  the gain of the deep slab on the brightness of deep capillary ridges over V (the judge's measure).
  outer      as inner, for the outer noise, on the same statistics of the deep slab.
  residue    what removal leaves of a tail, on the copy of wide superficial vessels in the deep slab and the
             grey on them.
  gains      the deep gain once more, and the gain of the slab of both where a real one exists.
Cost of a candidate: sum of squared misses in real SDs (robust SD between real pictures, never under a floor).
"""
from __future__ import annotations

import itertools
import json
import resource
import sys
import time
from dataclasses import asdict, replace
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RENDER = HERE.parent
OCTA = HERE.parents[3]
sys.path.insert(0, str(HERE))
import octa_render as R  # noqa: E402  (the module of version 2 beside this file)

sys.path.append(str(RENDER))
import instrument_stats as st  # noqa: E402
from instrument_stats import ms, rd  # noqa: E402

sys.path.append(str(OCTA / "continuity" / "real" / "code"))
import cont_measures as cm  # noqa: E402
import pictures as pc  # noqa: E402
import run_measure as rm  # noqa: E402
from real_floor_extra import floor_extra  # noqa: E402  (two statistics of the grain that do not sit on whole grey levels)

UNITS = RENDER / "units_ref" / "networks"
SWITCHES = dict(drawn_cut_um=15, nerve_fibre_bed=False)
SEEDS = (1, 2)  # the closing table: eight pictures
GRID_SEEDS = (1,)  # the grids, the gains and the baseline: one acquisition of each eye (the eyes differ more than the seeds)
FORM = "vl"
REAL = json.loads((RENDER / "out" / "real_reference.json").read_text())
EXTRA = json.loads((HERE / "out" / "real_floor_extra.json").read_text())  # real_floor_extra.py: the same development pictures
CONT_SETS = {"angiovue_3mm": "rose1", "triton_3mm": "triton_3mm", "plex_3mm": "plex_3mm"}
CONT_KEYS = ("W", "floor_level", "floor_grain", "black_share", "specks_per_mm2_0.3", "specks_per_mm2_0.4", "specks_per_mm2_0.5", "grey_p25", "grey_p50", "cut_for_15mm", "cut_for_10mm", "bead_cv")


def summary(values: list) -> dict:
    v = np.array([x for x in values if x is not None and np.isfinite(x)], dtype=float)
    if len(v) == 0:
        return {"n": 0}
    return {"n": int(len(v)), "median": float(np.median(v)), "q25": float(np.percentile(v, 25)), "q75": float(np.percentile(v, 75)), "robust_sd": float(ms.robust_sd(v)), "mean": float(v.mean()), "sd": float(v.std(ddof=1)) if len(v) > 1 else 0.0}


def continuity_reference(device: str) -> dict:
    """slab -> key -> summary over the real pictures of the device's development set; for AngioVue also the
    regions beside the zone of both real sets ("regions_rose1", "regions_giarratano")."""
    rows = [json.loads(line) for line in (OCTA / "continuity" / "real" / "out" / f"measured__real__{CONT_SETS[device]}.jsonl").read_text().splitlines()]
    out: dict = {}
    for slab in ("superficial", "deep"):
        pick = [r for r in rows if r["slab"] == slab and r.get("tile") is None]
        out[slab] = {key: summary([r.get(key) for r in pick]) for key in CONT_KEYS}
        if pick:
            out[slab]["length_by_cut"] = {"cuts": pick[0]["cuts"], "median": np.median(np.array([r["by_cut_length_mm_per_mm2"] for r in pick], dtype=float), axis=0).tolist()}
    if device == "angiovue_3mm":
        out["regions_rose1"] = {key: summary([r.get(key) for r in rows if r.get("tile") == "beside"]) for key in CONT_KEYS}
        g = [json.loads(line) for line in (OCTA / "continuity" / "real" / "out" / "measured__real__giarratano.jsonl").read_text().splitlines()]
        out["regions_giarratano"] = {key: summary([r.get(key) for r in g if r.get("tile") == "beside"]) for key in CONT_KEYS}
    return out


def real(device: str, slab: str, key: str, cont: dict) -> dict | None:
    if key.startswith("cont_"):
        t = cont.get(slab, {}).get(key[5:])
    elif key.startswith("extra_"):
        t = EXTRA[device].get(slab, {}).get(key[6:])
    else:
        t = REAL[device]["slabs"].get(slab, {}).get(key)
    return t if t and t.get("n") else None


def spread_of(key: str, t: dict) -> float:
    """What one real SD between pictures is, for a miss: the robust SD or the interquartile range over 1.35,
    never under a floor; for the continuity measures also the plain SD (the grain of the floor is a robust SD
    of whole grey levels: on the AngioVue's lattice of three grey levels it takes two or three values, and
    nearly every real picture has the same one, so its robust SD between pictures is 0.001 where its SD is 0.006)."""
    least = 0.5 if "hot_per_1000" in key else (0.003 if "share" in key else 1e-3)
    return max(t["robust_sd"], (t["q75"] - t["q25"]) / 1.35, t.get("sd", 0.0) if key.startswith(("cont_", "extra_")) else 0.0, least)


def with_numbers(dev: R.Device, numbers: dict) -> R.Device:
    """The device with numbers given as {"inner.cells_per_um": ..., "outer.scale_per_um": ...,
    "removal_residue": ..., "local_amount": ..., "white": ..., "gain.deep": ..., "gain.all": ...}."""
    inner = replace(dev.noise_inner, **{k[6:]: float(v) for k, v in numbers.items() if k.startswith("inner.")})
    outer = replace(dev.noise_outer, **{k[6:]: float(v) for k, v in numbers.items() if k.startswith("outer.")})
    gain = dict(dev.gain, **{k[5:]: float(v) for k, v in numbers.items() if k.startswith("gain.")})
    rest = {k: float(v) for k, v in numbers.items() if "." not in k and k != "local_amount"}
    if "local_amount" in numbers:
        rest["local_background"] = (float(numbers["local_amount"]), dev.local_background[1])
    return replace(dev, noise_inner=inner, noise_outer=outer, gain=gain, **rest)


def numbers_of(dev: R.Device) -> dict:
    out = {f"inner.{k}": v for k, v in asdict(dev.noise_inner).items()}
    out.update({f"outer.{k}": v for k, v in asdict(dev.noise_outer).items()})
    out.update({f"gain.{k}": v for k, v in dev.gain.items()})
    out.update({"removal_residue": dev.removal_residue, "tail_weight": dev.tail_weight, "local_amount": dev.local_background[0], "white": dev.white, "speckle_cv": dev.speckle_cv, "speckle_pairs": dev.speckle_pairs})
    return out


def freeze(shot: R.Shot, dev: R.Device) -> dict:
    """Plateau, wide vessels and zone of the superficial picture by the judge's functions, and the ring of
    the continuity measures (0.5 to 1.4 mm from the zone's centre, wide vessels and their margin left out)."""
    sup = shot.images["superficial"].astype(np.float32)
    um = dev.pitch_um
    valid = rd.valid_mask(dev.name, sup.shape)
    wide = ms.wide_vessels(sup, um, valid)
    v = wide["V"]
    zone = ms.avascular_zone(ms.vessel_mask(sup, valid, v), um, valid)
    reg = pc.regions(sup, um, dev.name)
    return {"valid": valid, "wide": wide, "V": v, "zone": dict(zone, _um=um), "ring": reg["ring"], "zone_row": reg["zone_row"], "zone_col": reg["zone_col"]}


def cheap(shot: R.Shot, frozen: dict, dev: R.Device, slabs: tuple) -> dict:
    """The statistics of the floor with plateau, zone and ring held."""
    out = {}
    sup = shot.images["superficial"].astype(np.float32)
    v, zone, valid, ring = frozen["V"], frozen["zone"], frozen["valid"], frozen["ring"]
    um = dev.pitch_um
    for slab in slabs:
        img = shot.images[slab].astype(np.float32)
        entry = {"grey_black_share": float(np.mean(img[valid] <= 0)), "grey_p99": float(np.percentile(img[valid], 99))}
        if zone["ok"]:
            entry.update(ms.zone_levels(img, zone["inner"], v))
            entry.update({f"zone_acf_{k}": value for k, value in ms.autocorrelation(img, zone["inner"], lags=(1,)).items()})
            entry.update(st.zone_ring(img, zone, valid, v))
        w = cm.white(img)
        entry["cont_W"] = w
        entry.update({"cont_" + k: value for k, value in cm.floor(img, ring, w, um).items()})
        entry.update({"extra_" + k: value for k, value in floor_extra(img, ring, w).items()})
        if slab != "superficial":
            entry.update({"pair_" + k: value for k, value in ms.slab_relation(sup, img, um, valid, frozen["wide"], zone).items()})
        out[slab] = entry
    return out


def full(shot: R.Shot, dev: R.Device) -> dict:
    """The judge's whole measurement of a scan (as the real reference was measured) and the floor of the
    continuity measures in the ring of this picture."""
    pictures = {slab: img.astype(np.float32) for slab, img in shot.images.items()}
    out = st.scan_statistics(pictures, dev.pitch_um, dev.name)
    reg = pc.regions(pictures["superficial"], dev.pitch_um, dev.name)
    for slab, img in pictures.items():
        w = cm.white(img)
        out[slab]["cont_W"] = w
        out[slab].update({"cont_" + k: value for k, value in cm.floor(img, reg["ring"], w, dev.pitch_um).items()})
        out[slab].update({"extra_" + k: value for k, value in floor_extra(img, reg["ring"], w).items()})
    return out


def table_of(rows: list, device: str, cont: dict, keys: dict) -> dict:
    out = {}
    for slab, names in keys.items():
        for key in names:
            sim = summary([row.get(slab, {}).get(key) for row in rows])
            entry = {"rendered": sim}
            t = real(device, slab, key, cont)
            if t:
                entry["real"] = {k: t[k] for k in ("median", "q25", "q75", "robust_sd", "n")}
                if sim.get("n"):
                    entry["miss_in_real_sd"] = (sim["median"] - t["median"]) / spread_of(key, t)
            out[f"{slab}.{key}"] = entry
    return out


def cost_of(table: dict, targets: list) -> float:
    total = 0.0
    for slab, key, weight in targets:
        miss = table.get(f"{slab}.{key}", {}).get("miss_in_real_sd")
        if miss is not None and np.isfinite(miss):
            total += (weight * miss) ** 2
    return float(total)


def set_white(dev: R.Device, scenes: dict, target_v: float) -> tuple[R.Device, float]:
    """The white at which the plateau of wide vessels (the judge's V, median of the pictures) has its real
    grey level `target_v`. V is the instrument's: the 99th percentile W, to which the cuts of target 1 refer,
    also depends on how much bright line the slab holds, and the curve of target 1 itself does not move with
    the white as long as an export does not clip its 99th percentile (step white_check)."""
    if dev.white is None:
        return dev, float("nan")
    for _ in range(2):
        v = []
        for scene in scenes.values():
            for seed in GRID_SEEDS:
                sup = R.render(scene, seed, FORM, dev=dev).images["superficial"].astype(np.float32)
                v.append(ms.wide_vessels(sup, dev.pitch_um, rd.valid_mask(dev.name, sup.shape))["V"])
        dev = replace(dev, white=float(dev.white * np.median(v) / target_v))
    return dev, dev.white


def evaluate(dev: R.Device, scenes: dict, frozen: dict, slabs: tuple) -> list:
    return [cheap(R.render(scene, seed, FORM, dev=dev), frozen[(eye, seed)], dev, slabs) for eye, scene in scenes.items() for seed in GRID_SEEDS]


KEYS_FULL = {
    "superficial": ["V", "grey_p99", "cont_W", "grey_black_share", "share_above_241", "ridge_gap_rel", "zone_mean_rel", "zone_sd_rel", "zone_black_share", "zone_p95_rel", "zone_acf_x1", "zone_acf_y1", "ring_mean_rel", "ring_sd_rel", "ring_black_share",
                    "cont_floor_level", "cont_floor_grain", "cont_black_share", "extra_absres_mean", "extra_absres_p90", "cont_specks_per_mm2_0.3", "cont_specks_per_mm2_0.4", "cont_specks_per_mm2_0.5", "cont_grey_p25", "cont_grey_p50", "wide_grain_cv", "ridge_beading_cv", "ridge_brightness_rel", "ridge_brightness_p10_rel", "grey_p50_rel", "density", "skeleton_mm_per_mm2", "zone_area_mm2"],
    "deep": ["grey_p99", "cont_W", "grey_black_share", "ridge_gap_rel", "zone_mean_rel", "zone_sd_rel", "zone_black_share", "zone_p95_rel", "zone_acf_x1", "ring_mean_rel", "ring_sd_rel", "ring_black_share", "cont_floor_level", "cont_floor_grain", "cont_black_share", "extra_absres_mean", "extra_absres_p90", "cont_specks_per_mm2_0.3", "cont_specks_per_mm2_0.4", "cont_specks_per_mm2_0.5",
             "cont_grey_p25", "cont_grey_p50", "pair_copy_of_wide_vessels", "pair_deep_on_wide", "pair_deep_beside_wide", "pair_correlation", "ridge_brightness_rel", "ridge_beading_cv", "grey_p50_rel", "density", "skeleton_mm_per_mm2"],
    "all": ["grey_p99", "ridge_brightness_rel", "ridge_gap_rel", "zone_mean_rel", "zone_sd_rel", "grey_p50_rel", "density", "skeleton_mm_per_mm2"],
}  # fmt: skip
KEYS_CHEAP = {
    "superficial": ["grey_p99", "cont_W", "grey_black_share", "zone_mean_rel", "zone_sd_rel", "zone_black_share", "zone_p95_rel", "zone_acf_x1", "ring_mean_rel", "ring_sd_rel", "ring_black_share", "cont_floor_level", "cont_floor_grain", "cont_black_share", "extra_absres_mean", "extra_absres_p90", "cont_specks_per_mm2_0.3", "cont_specks_per_mm2_0.4", "cont_specks_per_mm2_0.5", "cont_grey_p25", "cont_grey_p50"],
    "deep": ["grey_p99", "cont_W", "grey_black_share", "zone_mean_rel", "zone_sd_rel", "zone_black_share", "zone_p95_rel", "zone_acf_x1", "ring_mean_rel", "ring_sd_rel", "ring_black_share", "cont_floor_level", "cont_floor_grain", "cont_black_share", "extra_absres_mean", "extra_absres_p90", "cont_specks_per_mm2_0.3", "cont_specks_per_mm2_0.4", "cont_specks_per_mm2_0.5", "cont_grey_p25", "cont_grey_p50",
             "pair_copy_of_wide_vessels", "pair_deep_on_wide", "pair_deep_beside_wide", "pair_correlation"],
}  # fmt: skip
PIT = [("zone_mean_rel", 1), ("zone_sd_rel", 1), ("zone_black_share", 1), ("zone_p95_rel", 1)]
# Target 8 of the continuity report (level, grain, black) with the grain at half weight (it sits on whole grey
# levels) beside its two unquantised companions; then the ring at the pit's edge and the black of the picture.
# The speck count of target 8 is recorded and not a target: it does not answer to the floor (144 to 178 per mm2
# over the whole grid of the AngioVue against 103 real: the specks are pieces of lines, not noise; LOG.md 16:13).
RING = [("cont_floor_level", 1), ("cont_floor_grain", 0.5), ("extra_absres_mean", 1), ("extra_absres_p90", 1), ("cont_black_share", 1),
        ("ring_mean_rel", 0.5), ("ring_sd_rel", 0.5), ("ring_black_share", 0.5), ("grey_black_share", 0.5)]  # fmt: skip
GRIDS = {
    "laplace": {"cells_per_um": (0.0, 0.015, 0.03, 0.05, 0.07, 0.1, 0.15, 0.3, 0.6), "scale_per_um": (0.0, 0.004, 0.008, 0.012, 0.016, 0.02, 0.024, 0.032)},
    "normal_inner": {"inner.offset": (0.12, 0.15, 0.184, 0.21, 0.24), "local_amount": (0.25, 0.4, 0.5, 0.5825, 0.68)},
    "normal_outer": {"outer.offset": (0.06, 0.08, 0.1026, 0.13, 0.16), "outer.scale": (0.02, 0.03087, 0.045, 0.065)},
}
RESIDUES = (0.1, 0.18, 0.26, 0.33, 0.4, 0.48, 0.55, 0.65, 0.8)


def grid_step(dev: R.Device, scenes: dict, frozen: dict, cont: dict, names: tuple, grids: tuple, targets: list, slabs: tuple, log, white_target: float | None = None, family_only: str | None = None) -> tuple[R.Device, dict]:
    """Every combination of the grids: the cheap statistics of the eight pictures, the cost. With
    white_target the white is set anew for every candidate (the local background changes the 99th
    percentile). Returns the device with the best numbers and the record; `family_only` names a number that
    is 0 in the family of the specification: the best candidate with it at 0 is recorded too."""
    rows = []
    for values in itertools.product(*grids):
        numbers = dict(zip(names, values))
        candidate = with_numbers(dev, numbers)
        if white_target is not None:
            candidate, white = set_white(candidate, scenes, white_target)
            numbers = dict(numbers, white=white)
        table = table_of(evaluate(candidate, scenes, frozen, slabs), dev.name, cont, {slab: KEYS_CHEAP[slab] for slab in slabs})
        rows.append({"numbers": numbers, "cost": cost_of(table, targets), "rendered": {k: v["rendered"].get("median") for k, v in table.items()}, "miss": {k: v.get("miss_in_real_sd") for k, v in table.items() if "miss_in_real_sd" in v}})
        log("   " + ", ".join(f"{k} {v:g}" for k, v in numbers.items()) + f": cost {rows[-1]['cost']:.2f}")
    best = min(rows, key=lambda r: r["cost"])
    record = {"numbers": best["numbers"], "cost": best["cost"], "targets": [f"{slab}.{key} x{weight:g}" for slab, key, weight in targets], "candidates": rows}
    if family_only is not None:
        inside = [r for r in rows if r["numbers"][family_only] == 0]
        if inside:
            spec = min(inside, key=lambda r: r["cost"])
            record["best_in_the_family_of_the_specification"] = {"numbers": spec["numbers"], "cost": spec["cost"], "rendered": spec["rendered"], "miss": spec["miss"]}
    return with_numbers(dev, best["numbers"]), record


def main() -> None:
    name = sys.argv[1]
    options = dict(a.split("=") for a in sys.argv[2:] if "=" in a)
    steps = options.get("steps", "baseline,white,inner,deep_gain,outer,residue,gains,final,white_check").split(",")
    eyes = tuple(int(e) for e in options.get("eyes", "9001,9002,9003,9004").split(","))
    path = HERE / "out" / f"fit_vl_{name}{options.get('tag', '')}.json"  # tag=_trial: a trial beside the fit
    result = json.loads(path.read_text()) if path.exists() else {"device": name, "eyes": list(eyes), "seeds": list(SEEDS), "form": FORM, "switches": R.switch_record(**SWITCHES)}
    start = time.time()

    def log(text: str) -> None:
        print(f"[{time.time() - start:6.0f} s] {name}: {text}", flush=True)

    def write() -> None:
        result["peak_memory_mb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0)
        path.write_text(json.dumps(result, indent=1, default=float) + "\n")

    cont = continuity_reference(name)
    result["continuity_reference"] = cont
    dev = R.form_device(R.device(name), FORM)
    for step in ("white", "inner", "deep_gain", "outer", "residue", "gains"):  # numbers already found
        if step in result:
            dev = with_numbers(dev, result[step]["numbers"])
    scenes = {}
    for eye in eyes:
        scenes[eye] = R.build_scene(R.load_network(UNITS / f"{eye}_fovea3mm"), name, label_layers=False, **SWITCHES)
        log(f"scene of eye {eye}: {scenes[eye].seconds}, left out {scenes[eye].switches['left_out']}")
    result["left_out"] = {str(eye): scene.switches["left_out"] for eye, scene in scenes.items()}

    def full_table(device: R.Device, seeds: tuple = SEEDS) -> dict:
        rows = [full(R.render(scene, seed, FORM, dev=device), device) for scene in scenes.values() for seed in seeds]
        return table_of(rows, name, cont, KEYS_FULL)

    def show(table: dict, keys: list) -> str:
        return "; ".join(f"{k} {table[k]['rendered'].get('median', float('nan')):.3g}" + (f" (real {table[k]['real']['median']:.3g}, {table[k]['miss_in_real_sd']:+.1f} SD)" if "real" in table[k] else "") for k in keys if k in table)

    if "baseline" in steps and "baseline" not in result:
        table = full_table(dev, GRID_SEEDS)
        result["baseline"] = {"numbers": numbers_of(dev), "table": table}
        log("baseline: " + show(table, ["superficial.V", "superficial.cont_W", "superficial.cont_floor_level", "superficial.cont_floor_grain", "superficial.cont_black_share", "superficial.zone_mean_rel", "superficial.ring_mean_rel", "superficial.ridge_gap_rel", "superficial.ridge_brightness_rel",
                                        "deep.cont_W", "deep.cont_floor_level", "deep.cont_floor_grain", "deep.cont_black_share", "deep.ridge_brightness_rel", "deep.ridge_gap_rel", "deep.pair_copy_of_wide_vessels", "deep.pair_correlation", "all.ridge_brightness_rel"]))  # fmt: skip
        write()
    target_w = REAL[name]["slabs"]["superficial"]["V"]["median"]
    if "white" in steps and "white" not in result:
        before = dev.white
        dev, white = set_white(dev, scenes, target_w)
        result["white"] = {"numbers": {"white": white} if dev.white is not None else {}, "set_on": f"plateau of wide vessels (the judge's V) at grey {target_w:g}, the real median of {CONT_SETS[name]}", "before": before}
        log(f"white: {before} -> {dev.white}")
        write()
    frozen = {(eye, seed): freeze(R.render(scene, seed, FORM, dev=dev), dev) for eye, scene in scenes.items() for seed in SEEDS}
    laplace = dev.noise_inner.family == "laplace"
    if "inner" in steps and "inner" not in result:
        targets = [("superficial", key, weight) for key, weight in RING + PIT]
        if laplace:
            g = GRIDS["laplace"]
            dev, record = grid_step(dev, scenes, frozen, cont, ("inner.cells_per_um", "inner.scale_per_um"), (g["cells_per_um"], g["scale_per_um"]), targets, ("superficial",), log, family_only="inner.scale_per_um")
        else:
            g = GRIDS["normal_inner"]
            dev, record = grid_step(dev, scenes, frozen, cont, tuple(g), tuple(g.values()), targets, ("superficial",), log, white_target=target_w)
        result["inner"] = record
        log(f"inner: {record['numbers']}, cost {record['cost']:.2f}" + (f"; in the family of the specification: {record['best_in_the_family_of_the_specification']['numbers']}, cost {record['best_in_the_family_of_the_specification']['cost']:.2f}" if "best_in_the_family_of_the_specification" in record else ""))
        write()
        frozen = {(eye, seed): freeze(R.render(scene, seed, FORM, dev=dev), dev) for eye, scene in scenes.items() for seed in SEEDS}

    def gain_step(slab: str, rounds: int = 2) -> dict | None:
        nonlocal dev
        t = real(name, slab, "ridge_brightness_rel", cont)
        if t is None:
            return None
        trail = []
        for _ in range(rounds):
            rows = [full(R.render(scene, seed, FORM, dev=dev), dev) for scene in scenes.values() for seed in GRID_SEEDS]
            now = float(np.median([row[slab]["ridge_brightness_rel"] for row in rows]))
            trail.append({"gain": dev.gain[slab], "ridges_over_V": now})
            dev = with_numbers(dev, {f"gain.{slab}": dev.gain[slab] * t["median"] / now})
        return {"numbers": {f"gain.{slab}": dev.gain[slab]}, "set_on": f"capillary ridges of the {slab} slab over V at the real median {t['median']:.4f}", "trail": trail}

    if "deep_gain" in steps and "deep_gain" not in result:
        record = gain_step("deep")
        if record:
            result["deep_gain"] = record
            log(f"deep gain: {record['trail']} -> {record['numbers']}")
            write()
    if "outer" in steps and "outer" not in result:
        targets = [("deep", key, weight) for key, weight in RING + PIT]
        if laplace:
            g = GRIDS["laplace"]
            dev, record = grid_step(dev, scenes, frozen, cont, ("outer.cells_per_um", "outer.scale_per_um"), (g["cells_per_um"], g["scale_per_um"]), targets, ("superficial", "deep"), log, family_only="outer.scale_per_um")
        else:
            g = GRIDS["normal_outer"]
            dev, record = grid_step(dev, scenes, frozen, cont, tuple(g), tuple(g.values()), targets, ("superficial", "deep"), log)
        result["outer"] = record
        log(f"outer: {record['numbers']}, cost {record['cost']:.2f}")
        write()
    if "residue" in steps and "residue" not in result:
        targets = [("deep", "pair_copy_of_wide_vessels", 1), ("deep", "pair_deep_on_wide", 1), ("deep", "pair_correlation", 0.5)]
        dev, record = grid_step(dev, scenes, frozen, cont, ("removal_residue",), (RESIDUES,), targets, ("superficial", "deep"), log)
        result["residue"] = record
        log(f"residue: {record['numbers']}, cost {record['cost']:.2f}")
        write()
    if "gains" in steps and "gains" not in result:
        numbers, parts = {}, {}
        for slab in ("deep", "all"):
            record = gain_step(slab, rounds=1)
            if record:
                numbers.update(record["numbers"])
                parts[slab] = record
        result["gains"] = {"numbers": numbers, "parts": parts}
        log(f"gains: {numbers}")
        write()
    if "final" in steps and "final" not in result:
        table = full_table(dev)
        result["final"] = {"numbers": numbers_of(dev), "table": table}
        log("final: " + show(table, ["superficial.V", "superficial.cont_W", "superficial.cont_floor_level", "superficial.cont_floor_grain", "superficial.cont_black_share", "superficial.zone_mean_rel", "superficial.ring_mean_rel", "superficial.ridge_gap_rel", "superficial.ridge_brightness_rel",
                                     "deep.cont_W", "deep.cont_floor_level", "deep.cont_floor_grain", "deep.cont_black_share", "deep.ridge_brightness_rel", "deep.ridge_gap_rel", "deep.pair_copy_of_wide_vessels", "deep.pair_correlation", "all.ridge_brightness_rel"]))  # fmt: skip
        if name == "angiovue_3mm":  # the second export: regions of 91 px beside the zone, as Giarratano's
            w_regions = []
            for (eye, seed), fr in frozen.items():
                sup = R.render(scenes[eye], seed, FORM, dev=dev).images["superficial"].astype(float)
                w_regions += [cm.white(cut) for tile, cut in rm.region_tiles(sup, fr["zone_row"], fr["zone_col"]).items() if tile != "fovea"]
            rendered = float(np.median(w_regions))
            real_r, real_g = cont["regions_rose1"]["W"]["median"], cont["regions_giarratano"]["W"]["median"]
            result["export_giarratano"] = {"W_of_rendered_regions_beside_the_zone": rendered, "n": len(w_regions), "W_real_rose1_regions": real_r, "W_real_giarratano_regions": real_g, "white_rose1": dev.white, "white_giarratano": dev.white * real_r / real_g,
                                           "set_on": "the white of ROSE-1 times the ratio of the 99th percentiles of the two real sets in regions of 91 px beside the zone (ROSE-1 training cut the same way over Giarratano 1 to 30)"}  # fmt: skip
            log(f"export giarratano: W of rendered regions {rendered:.1f}; real ROSE-1 regions {real_r:.1f}, Giarratano {real_g:.1f}; white {dev.white:.4f} -> {dev.white * real_r / real_g:.4f}")
        write()
    if "white_check" in steps and "white_check" not in result:
        # target 1 under other whites: the curve of length against the cut of one picture (eye and seed first in the list)
        eye = eyes[0]
        base = R.render(scenes[eye], SEEDS[0], FORM, dev=dev)
        white_now = base.record["white_v"]
        ring = frozen[(eye, SEEDS[0])]["ring"]
        rows = []
        for factor in (0.7, 0.85, 1.0, 1.15, 1.3):
            other = replace(dev, white=white_now * factor) if dev.white is not None else replace(dev, white_at=(dev.white_at[0], min(255.0, dev.white_at[1] / factor)))
            img = R.render(scenes[eye], SEEDS[0], FORM, dev=other).images["superficial"].astype(float)
            m = cm.measure_bed(img, dev.pitch_um, ring)
            rows.append({"white_factor": factor, "W": m["W"], "share_at_255": float((img >= 255).mean()), "cut_for_15mm": m.get("cut_for_15mm"), "length_by_cut": m["by_cut_length_mm_per_mm2"], "floor_level": m["floor_level"], "floor_grain": m["floor_grain"]})
            log(f"white x {factor}: W {m['W']:.0f}, share at 255 {rows[-1]['share_at_255']:.4f}, cut for 15 mm/mm2 {m.get('cut_for_15mm')}, floor {m['floor_level']:.3f} / {m['floor_grain']:.4f}")
        result["white_check"] = {"eye": eye, "seed": SEEDS[0], "rows": rows, "what": "the curve of target 1 of one picture under other whites of the display"}
        write()
    log(f"done; peak memory {result.get('peak_memory_mb')} MB")


if __name__ == "__main__":
    main()
