"""Set the numbers that the renderer holds per device: the loss number, the floor, the display white.

    python -I calibrate.py DEVICE [--steps loss,floor,final] [--eyes 9001,9002,9003,9004]
        -> out/calibration_DEVICE.json   (the numbers, and every statistic real beside rendered)

Networks: round 1's prototype "units" for four eyes that no design of round 2 was built on and no panel
uses (units_ref/networks/SEED_fovea3mm, made by units_ref/make_units.py). Real pictures: the statistics of
out/real_reference.json (development parts only; made by real_reference.py). Nothing here reads a network
of a design under judgement.

Steps, in this order:
  loss    the one number of the stand-in loss (octa_render.LOSS_RULES, the device's rule), so that the skeleton
          length of the superficial picture (measures.py, fixed rule) is the real median; 0 if the renders
          with every capillary lie inside the real interquartile range.
  floor   numbers of the static noise of the two zones, of the residue of tails and, for PLEX Elite, the
          amount of the local background, on statistics that the instrument alone decides: inside the
          avascular zone and in a ring at its edge mean, SD, share of black pixels, 95th percentile,
          autocorrelation, single hot pixels; the share of black pixels of the picture; the grey beside a
          ridge; the copy of wide superficial vessels in the deep slab. Never on density, skeleton length,
          median grey or the size of the zone. Then the display white (AngioVue, PLEX Elite: the plateau V of
          wide vessels at its real grey level). Several numbers at once: Nelder-Mead on the squared misses in
          real SDs, plateau and zone of each picture held; one number: a grid, every picture measured anew, and
          between grid values that are as good (cost within 0.25 or 5 % of the least) the one nearest to where
          the number stood.
          After the floor the skeleton is measured again and the loss number is moved once if it is off.
  final   the judge's whole measurement on both forms with the numbers found.
  refine  (asked for by name: --steps=refine) the loss number once more by the slope of its curve where the
          skeleton behind the fitted floor is more than 0.1 mm/mm2 from the real median, and `final` again.
A step that is in the output file is skipped; delete its entry to run it again.
"""
from __future__ import annotations

import json
import resource
import sys
import time
from dataclasses import asdict, replace
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi
from scipy import optimize

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import instrument_stats as st  # noqa: E402
import octa_render as R  # noqa: E402
from instrument_stats import ms, rd  # noqa: E402

UNITS = HERE / "units_ref" / "networks"
SEEDS = (1, 2)
CANDIDATES = {"graded": (0.2, 0.4, 0.8, 1.6), "threshold": (0.15, 0.30, 0.45, 0.6)}
REAL = json.loads((HERE / "out" / "real_reference.json").read_text())


def real(device: str, slab: str, key: str) -> dict:
    return REAL[device]["slabs"][slab][key]


def with_numbers(dev: R.Device, numbers: dict) -> R.Device:
    """The device with numbers given as {"inner.scale": ..., "outer.cells_min": ..., "removal_residue": ...,
    "local_amount": ..., "white": ..., "loss_number": ...}."""
    inner = replace(dev.noise_inner, **{k[6:]: float(v) for k, v in numbers.items() if k.startswith("inner.")})
    outer = replace(dev.noise_outer, **{k[6:]: float(v) for k, v in numbers.items() if k.startswith("outer.")})
    rest = {k: float(v) for k, v in numbers.items() if "." not in k and k != "local_amount"}
    if "local_amount" in numbers:
        rest["local_background"] = (float(numbers["local_amount"]), dev.local_background[1])
    return replace(dev, noise_inner=inner, noise_outer=outer, **rest)


def numbers_of(dev: R.Device) -> dict:
    out = {f"inner.{k}": v for k, v in asdict(dev.noise_inner).items()}
    out.update({f"outer.{k}": v for k, v in asdict(dev.noise_outer).items()})
    for zone in ("inner", "outer"):
        if out[f"{zone}.corr_slow_px"] is None:
            out[f"{zone}.corr_slow_px"] = out[f"{zone}.corr_px"]
    out.update({"removal_residue": dev.removal_residue, "tail_weight": dev.tail_weight, "local_amount": dev.local_background[0], "white": dev.white, "loss_number": dev.loss_number})
    return out


def networks(eyes: tuple) -> dict:
    return {eye: R.load_network(UNITS / f"{eye}_fovea3mm") for eye in eyes}


def skeleton(image: np.ndarray, um: float, name: str) -> float:
    """Skeleton length of a picture by the judge's fixed rule (as measure_picture computes it)."""
    img = image.astype(np.float32)
    valid = rd.valid_mask(name, img.shape)
    wide = ms.wide_vessels(img, um, valid)
    v = wide["V"] if wide is not None else float(np.percentile(img[valid], 99.5))
    mask = ms.vessel_mask(img, valid, v)
    zone = ms.avascular_zone(mask, um, valid)
    return ms.density_measures(mask, um, valid, zone)["skeleton_mm_per_mm2"]


def step_loss(dev: R.Device, nets: dict, log) -> dict:
    """Skeleton length of the superficial picture against the share of strands that is not shown."""
    target = real(dev.name, "superficial", "skeleton_mm_per_mm2")
    curve: dict[float, list] = {0.0: []}
    for eye, net in nets.items():
        strand = R.strands(net.segments, len(net.nodes))
        u = R.strand_hash(net.nodes, net.segments, strand)
        weights = {f"q{c:g}": R.LOSS_RULES[dev.loss_rule](u, c) for c in CANDIDATES[dev.loss_rule]}
        scene = R.build_scene(net, dev, weights=weights, label_layers=False)
        for seed in SEEDS:
            curve[0.0].append(skeleton(R.render(scene, seed, "all", dev=dev).images["superficial"], dev.pitch_um, dev.name))
            for c in CANDIDATES[dev.loss_rule]:
                curve.setdefault(c, []).append(skeleton(R.render(scene, seed, f"q{c:g}", dev=dev).images["superficial"], dev.pitch_um, dev.name))
        log(f"loss: eye {eye} done, every capillary {np.mean(curve[0.0][-len(SEEDS):]):.2f} mm/mm2")
        del scene
    xs = np.array(sorted(curve))
    ys = np.array([np.mean(curve[x]) for x in xs])
    out = {"rule": dev.loss_rule, "target": target, "numbers_tried": xs.tolist(), "skeleton_mean": ys.tolist(), "skeleton_sd_between_pictures": [float(np.std(curve[x])) for x in xs]}
    if target["q25"] <= ys[0] <= target["q75"]:
        out.update({"loss_number": 0.0, "why": "the renders with every capillary lie inside the real interquartile range"})
    elif ys[0] < target["median"]:
        out.update({"loss_number": 0.0, "why": "the renders with every capillary hold less skeleton than the real median: no loss can mend that"})
    else:
        out.update({"loss_number": float(np.interp(target["median"], ys[::-1], xs[::-1])), "why": "interpolated to the real median between the numbers tried"})
    return out


def build_scenes(dev: R.Device, nets: dict, number: float) -> dict:
    return {eye: R.build_scene(net, dev, loss_number=number, label_layers=False) for eye, net in nets.items()}


def freeze(shot: R.Shot, dev: R.Device) -> dict:
    """Plateau, wide vessels and zone of the superficial picture, by the judge's functions."""
    sup = shot.images["superficial"].astype(np.float32)
    valid = rd.valid_mask(dev.name, sup.shape)
    wide = ms.wide_vessels(sup, dev.pitch_um, valid)
    v = wide["V"]
    zone = ms.avascular_zone(ms.vessel_mask(sup, valid, v), dev.pitch_um, valid)
    return {"valid": valid, "wide": wide, "V": v, "zone": dict(zone, _um=dev.pitch_um)}


def ridge_gap(img: np.ndarray, um: float, valid: np.ndarray, v: float) -> float:
    """Grey beside a ridge over V, with the masks that measures.measure_picture builds for a picture."""
    wide = ms.wide_vessels(img, um, valid)
    zone = ms.avascular_zone(ms.vessel_mask(img, valid, v), um, valid)
    exclude = np.zeros(img.shape, dtype=bool)
    exclude[:4] = exclude[-4:] = True
    exclude[:, :4] = exclude[:, -4:] = True
    if wide is not None:
        exclude |= ndi.distance_transform_edt(~wide["mask"]) * um < 30.0
    if zone["ok"]:
        exclude |= ndi.binary_dilation(zone["region"], iterations=max(1, int(round(20.0 / um))))
    return float(ms.thin_vessel_measures(img, um, valid, v, exclude).get("ridge_gap_rel", np.nan))


def cheap(shot: R.Shot, frozen: dict | None, dev: R.Device, slabs: tuple, ridges: bool = False) -> dict:
    """The statistics of the floor. With `frozen`, plateau and zone are held (inner loop of a fit with
    several numbers); without, they are measured on this picture. ridges: also the grey beside a ridge."""
    frozen = frozen or freeze(shot, dev)
    out = {}
    sup = shot.images["superficial"].astype(np.float32)
    v, zone, valid = frozen["V"], frozen["zone"], frozen["valid"]
    for slab in slabs:
        img = shot.images[slab].astype(np.float32)
        entry = {"grey_black_share": float(np.mean(img[valid] <= 0)), "grey_p99": float(np.percentile(img[valid], 99))}
        if zone["ok"]:
            entry.update(ms.zone_levels(img, zone["inner"], v))
            entry.update({f"zone_acf_{k}": value for k, value in ms.autocorrelation(img, zone["inner"], lags=(1,)).items()})
            entry.update(st.hot_pixels(img, zone["inner"], v))
            entry.update(st.zone_ring(img, zone, valid, v))
        if slab != "superficial":
            entry.update({"pair_" + k: value for k, value in ms.slab_relation(sup, img, dev.pitch_um, valid, frozen["wide"], zone).items()})
        if ridges:
            entry["ridge_gap_rel"] = ridge_gap(img, dev.pitch_um, valid, v)
        out[slab] = entry
    return out


def spread_of(key: str, t: dict) -> float:
    """What one real SD between pictures is, for a miss: the robust SD, or where that is nought (a
    statistic that is 0 in most real pictures) the interquartile range over 1.35, and never under a floor."""
    least = 0.5 if "hot_per_1000" in key else (0.003 if "share" in key else 1e-3)
    return max(t["robust_sd"], (t["q75"] - t["q25"]) / 1.35, least)


def misses(dev: R.Device, scenes: dict, frozen: dict | None, targets: list, form: str) -> tuple[np.ndarray, dict]:
    slabs = tuple(sorted({"superficial"} | {slab for slab, _, _ in targets}))
    ridges = any(key == "ridge_gap_rel" for _, key, _ in targets)
    rows = [cheap(R.render(scene, seed, form, dev=dev), None if frozen is None else frozen[(eye, seed)], dev, slabs, ridges) for eye, scene in scenes.items() for seed in SEEDS]
    out, table = [], {}
    for slab, key, weight in targets:
        t = real(dev.name, slab, key)
        sim = float(np.nanmedian([row[slab].get(key, np.nan) for row in rows]))
        spread = spread_of(key, t)
        out.append(weight * (sim - t["median"]) / spread)
        table[f"{slab}.{key}"] = {"real": t["median"], "rendered": sim, "miss_in_real_sd": (sim - t["median"]) / spread}
    return np.array(out), table


GRID = (0.02, 0.035, 0.05, 0.07, 0.1, 0.14, 0.2, 0.28, 0.4)
RESIDUES = (0.1, 0.18, 0.26, 0.33, 0.4, 0.48, 0.55, 0.65, 0.8)
LAPLACE_STEPS = [
    ("inner zone, core", ("inner.scale", "inner.cells_min", "inner.corr_px"), None,
     [("superficial", "zone_mean_rel", 1), ("superficial", "zone_sd_rel", 1), ("superficial", "zone_black_share", 1), ("superficial", "zone_p95_rel", 1),
      ("superficial", "zone_acf_x1", 1), ("superficial", "zone_bright_share_at_0.15", 0.5), ("superficial", "zone_hot_per_1000_at_0.15", 0.5)]),
    ("inner zone, tissue", ("inner.cells_per_um",), GRID,
     [("superficial", "ring_black_share", 1), ("superficial", "ring_mean_rel", 1), ("superficial", "ring_sd_rel", 1), ("superficial", "grey_black_share", 1), ("superficial", "ridge_gap_rel", 1)]),
    ("outer zone, core", ("outer.scale", "outer.cells_min", "outer.corr_px"), None,
     [("deep", "zone_mean_rel", 1), ("deep", "zone_sd_rel", 1), ("deep", "zone_black_share", 0.5), ("deep", "zone_p95_rel", 1), ("deep", "zone_acf_x1", 1)]),
    ("outer zone, tissue", ("outer.cells_per_um",), (0.0,) + GRID,
     [("deep", "ring_mean_rel", 1), ("deep", "ring_sd_rel", 1), ("deep", "grey_black_share", 1), ("deep", "ridge_gap_rel", 1)]),
    ("residue of tails", ("removal_residue",), RESIDUES, [("deep", "pair_copy_of_wide_vessels", 1), ("deep", "pair_deep_on_wide", 1)]),
]  # fmt: skip
NORMAL_STEPS = [
    ("inner zone and local background", ("inner.scale", "inner.offset", "inner.corr_px", "inner.corr_slow_px", "local_amount"), None,
     [("superficial", "zone_mean_rel", 1), ("superficial", "zone_sd_rel", 1), ("superficial", "zone_black_share", 1), ("superficial", "zone_p95_rel", 1),
      ("superficial", "zone_acf_x1", 1), ("superficial", "zone_acf_y1", 1), ("superficial", "grey_black_share", 2), ("superficial", "ring_mean_rel", 1), ("superficial", "ring_black_share", 1)]),
    ("outer zone", ("outer.scale", "outer.offset", "outer.corr_px", "outer.corr_slow_px"), None,
     [("deep", "zone_mean_rel", 1), ("deep", "zone_sd_rel", 1), ("deep", "zone_black_share", 1), ("deep", "zone_p95_rel", 1), ("deep", "zone_acf_x1", 1), ("deep", "zone_acf_y1", 1), ("deep", "grey_black_share", 1)]),
    ("residue of tails", ("removal_residue",), RESIDUES, [("deep", "pair_copy_of_wide_vessels", 1), ("deep", "pair_deep_on_wide", 1)]),
]  # fmt: skip


def step_floor(dev: R.Device, scenes: dict, log) -> tuple[R.Device, dict]:
    record: dict = {"start": numbers_of(dev), "steps": []}
    steps = NORMAL_STEPS if dev.noise_inner.family == "normal" else LAPLACE_STEPS
    for round_number in (1, 2):
        frozen = {(eye, seed): freeze(R.render(scene, seed, "loss", dev=dev), dev) for eye, scene in scenes.items() for seed in SEEDS}
        if not all(f["zone"]["ok"] for f in frozen.values()):
            log("floor: a picture has no avascular zone by the judge's rule; its zone statistics are left out")
        for title, names, grid, targets in steps:
            start = numbers_of(dev)
            if grid is not None:  # one number: every value of the grid, every picture measured anew
                costs, tables = [], []
                for value in grid:
                    vector, table = misses(with_numbers(dev, {names[0]: value}), scenes, None, targets, "loss")
                    costs.append(float(np.nansum(vector**2)))
                    tables.append(table)
                # the least cost; between values that are as good (within 0.25, or 5 % of it), the one nearest to where the number stood
                near = [i for i, c in enumerate(costs) if c <= min(costs) + max(0.25, 0.05 * min(costs))]
                best_index = min(near, key=lambda i: abs(np.log(max(grid[i], 1e-3) / max(start[names[0]], 1e-3))))
                dev = with_numbers(dev, {names[0]: grid[best_index]})
                record["steps"].append({"round": round_number, "step": title, "numbers": {names[0]: grid[best_index]}, "grid": list(grid), "cost": costs, "targets": tables[best_index], "targets_over_the_grid": {k: [t[k]["rendered"] for t in tables] for k in tables[0]}})
                log(f"floor round {round_number}: {title}: {names[0]} {start[names[0]]:.4g} -> {grid[best_index]:g}; cost over the grid " + " ".join(f"{c:.2f}" for c in costs))
                continue
            x0 = np.log(np.array([max(start[n], 1e-3) for n in names]))
            evaluations = [0]

            def cost(x: np.ndarray) -> float:
                evaluations[0] += 1
                if np.any(np.abs(x - x0) > np.log(8.0)):
                    return 1e6
                candidate = with_numbers(dev, dict(zip(names, np.exp(x))))
                return float(np.nansum(misses(candidate, scenes, frozen, targets, "loss")[0] ** 2))

            before = cost(x0)
            found = optimize.minimize(cost, x0, method="Nelder-Mead", options={"xatol": 0.01, "fatol": 0.005, "maxfev": 40 * len(names) + 20, "initial_simplex": np.vstack([x0] + [x0 + 0.25 * np.eye(len(names))[i] for i in range(len(names))])})
            best = dict(zip(names, np.exp(found.x).tolist())) if found.fun < before else {n: start[n] for n in names}
            dev = with_numbers(dev, best)
            _, table = misses(dev, scenes, frozen, targets, "loss")
            record["steps"].append({"round": round_number, "step": title, "numbers": best, "cost_before": before, "cost_after": float(min(found.fun, before)), "evaluations": evaluations[0], "targets": table})
            log(f"floor round {round_number}: {title}: cost {before:.2f} -> {min(found.fun, before):.2f} in {evaluations[0]} evaluations; " + ", ".join(f"{k} {v:.4g}" for k, v in best.items()))
        if dev.white is not None:  # the display white: the plateau of wide vessels (the judge's V) at its real grey level
            plateau = np.median([freeze(R.render(scene, seed, "loss", dev=dev), dev)["V"] for scene in scenes.values() for seed in SEEDS])
            target = real(dev.name, "superficial", "V")["median"]
            white = dev.white * plateau / target
            record["steps"].append({"round": round_number, "step": "display white", "numbers": {"white": white}, "V_before": float(plateau), "V_real": target})
            log(f"floor round {round_number}: display white {dev.white:.4f} -> {white:.4f} (plateau V {plateau:.1f}, real {target:.1f})")
            dev = replace(dev, white=float(white))
    record["found"] = numbers_of(dev)
    return dev, record


FINAL_KEYS = {
    "superficial": ["V", "grey_p99", "grey_p50_rel", "grey_black_share", "grey_saturated_share", "grey_levels_used", "share_238_to_241", "share_above_241",
                    "ridge_brightness_rel", "ridge_brightness_p10_rel", "ridge_beading_cv", "ridge_beading_r1", "wide_grain_cv", "wide_grain_r1", "ridge_gap_rel", "ridge_fwhm_um", "wide_fwhm_um", "wide_edge_10_90_um",
                    "density", "skeleton_mm_per_mm2", "zone_area_mm2", "zone_mean_rel", "zone_sd_rel", "zone_black_share", "zone_p95_rel", "zone_skewness", "zone_acf_x1", "zone_acf_y1",
                    "ring_mean_rel", "ring_sd_rel", "ring_black_share", "zone_hot_per_1000_at_0.1", "zone_hot_per_1000_at_0.15", "zone_hot_per_1000_at_0.25", "zone_bright_share_at_0.1", "zone_bright_share_at_0.15", "zone_bright_share_at_0.25",
                    "acf_x1", "acf_y1", "rows_variance_share", "cols_variance_share", "lines_rows_events", "lines_cols_events"],
    "deep": ["grey_p99", "grey_p50_rel", "grey_black_share", "ridge_brightness_rel", "ridge_brightness_p10_rel", "ridge_beading_cv", "ridge_gap_rel", "density", "skeleton_mm_per_mm2", "zone_area_mm2",
             "zone_mean_rel", "zone_sd_rel", "zone_black_share", "zone_p95_rel", "zone_skewness", "zone_acf_x1", "ring_mean_rel", "ring_sd_rel", "ring_black_share",
             "zone_hot_per_1000_at_0.15", "zone_bright_share_at_0.15", "pair_copy_of_wide_vessels", "pair_deep_on_wide", "pair_deep_beside_wide", "pair_correlation", "acf_x1"],
    "all": ["grey_p99", "grey_p50_rel", "grey_black_share", "ridge_brightness_rel", "ridge_beading_cv", "ridge_gap_rel", "density", "skeleton_mm_per_mm2", "zone_mean_rel", "zone_sd_rel", "zone_black_share"],
}  # fmt: skip


def step_final(dev: R.Device, scenes: dict, log) -> dict:
    out: dict = {"numbers": numbers_of(dev), "pictures_per_form": len(scenes) * len(SEEDS), "forms": {}}
    seconds = []
    for form in ("all", "loss"):
        rows = []
        for eye, scene in scenes.items():
            for seed in SEEDS:
                shot = R.render(scene, seed, form, dev=dev)
                seconds.append(shot.record["seconds"])
                rows.append(st.scan_statistics({slab: img.astype(np.float32) for slab, img in shot.images.items()}, dev.pitch_um, dev.name))
            log(f"final: {form}, eye {eye} measured")
        table = {}
        for slab, keys in FINAL_KEYS.items():
            for key in keys:
                values = [row[slab].get(key) for row in rows]
                entry = {"rendered": st.summary(values)}
                t = REAL[dev.name]["slabs"].get(slab, {}).get(key)
                if t and t.get("n"):
                    entry["real"] = t
                    if entry["rendered"].get("n"):
                        entry["miss_in_real_sd"] = (entry["rendered"]["median"] - t["median"]) / max(t["robust_sd"], 1e-9)
                table[f"{slab}.{key}"] = entry
        out["forms"][form] = table
    out["acquisition_seconds_mean"] = float(np.mean(seconds))
    return out


def main() -> None:
    name = sys.argv[1]
    options = dict(a.lstrip("-").split("=") for a in sys.argv[2:] if "=" in a)
    steps = options.get("steps", "loss,floor,final").split(",")
    eyes = tuple(int(e) for e in options.get("eyes", "9001,9002,9003,9004").split(","))
    path = HERE / "out" / f"calibration_{name}.json"
    result = json.loads(path.read_text()) if path.exists() else {"device": name, "eyes": list(eyes), "seeds": list(SEEDS)}
    start = time.time()

    def log(text: str) -> None:
        print(f"[{time.time() - start:6.0f} s] {name}: {text}", flush=True)

    def write() -> None:
        result["peak_memory_mb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0)
        path.write_text(json.dumps(result, indent=1, default=float) + "\n")

    dev = R.device(name)
    if "floor" in result:
        dev = with_numbers(dev, {k: v for k, v in result["floor"]["found"].items() if v is not None and not k.endswith("family") and k != "tail_weight"})
    nets = networks(eyes)
    if "loss" in steps and "loss" not in result:
        result["loss"] = step_loss(dev, nets, log)
        log(f"loss number {result['loss']['loss_number']:.3f} ({result['loss']['why']}); skeleton {result['loss']['skeleton_mean']} at {result['loss']['numbers_tried']}, real median {result['loss']['target']['median']:.2f}")
        write()
    number = result.get("loss", {}).get("loss_number", dev.loss_number)
    dev = replace(dev, loss_number=float(number))
    scenes = None
    if "floor" in steps and "floor" not in result:
        scenes = build_scenes(dev, nets, number)
        log("scenes built")
        dev, result["floor"] = step_floor(dev, scenes, log)
        write()
        if number > 0:  # with the floor that was found: is a loss still called for?
            t = result["loss"]["target"]
            every = float(np.mean([skeleton(R.render(scene, seed, "all", dev=dev).images["superficial"], dev.pitch_um, dev.name) for scene in scenes.values() for seed in SEEDS]))
            result["loss"]["every_capillary_after_floor"] = every
            if t["q25"] <= every <= t["q75"]:
                result["loss"]["number_before_the_floor"] = number
                number = 0.0
                dev = replace(dev, loss_number=0.0)
                scenes = build_scenes(dev, nets, 0.0)
                result["loss"].update({"loss_number": 0.0, "why": "behind the fitted floor the renders with every capillary lie inside the real interquartile range"})
                result["floor"]["found"]["loss_number"] = 0.0
                log(f"no loss: with every capillary the skeleton behind the fitted floor is {every:.2f} mm/mm2, inside the real interquartile range {t['q25']:.2f} to {t['q75']:.2f}")
                write()
        if number > 0:  # the skeleton again, with the floor that was found
            target = result["loss"]["target"]["median"]
            now = float(np.mean([skeleton(R.render(scene, seed, "loss", dev=dev).images["superficial"], dev.pitch_um, dev.name) for scene in scenes.values() for seed in SEEDS]))
            xs, ys = np.array(result["loss"]["numbers_tried"]), np.array(result["loss"]["skeleton_mean"])
            k = int(np.clip(np.searchsorted(xs, number), 1, len(xs) - 1))
            slope = (ys[k] - ys[k - 1]) / (xs[k] - xs[k - 1])
            result["loss"]["check_after_floor"] = {"skeleton": now, "number": number}
            log(f"skeleton after the floor {now:.2f} mm/mm2 at loss number {number:.3f} (real median {target:.2f})")
            if abs(now - target) > 0.3:
                number = float(max(number + (target - now) / slope, 0.0))
                dev = replace(dev, loss_number=number)
                scenes = build_scenes(dev, nets, number)
                again = float(np.mean([skeleton(R.render(scene, seed, "loss", dev=dev).images["superficial"], dev.pitch_um, dev.name) for scene in scenes.values() for seed in SEEDS]))
                result["loss"]["moved_after_floor"] = {"skeleton": again, "number": number}
                result["loss"]["loss_number"] = number
                result["floor"]["found"]["loss_number"] = number
                log(f"loss number moved to {number:.3f}: skeleton {again:.2f} mm/mm2")
            write()
    if "refine" in steps and number > 0 and "loss" in result and "refined" not in result["loss"]:
        # the loss number once more, by the slope of the curve, where the skeleton behind the fitted floor is
        # more than 0.1 mm/mm2 from the real median; then the final tables again
        target = result["loss"]["target"]["median"]
        last = result["loss"].get("moved_after_floor") or result["loss"].get("check_after_floor")
        if last is not None and abs(last["skeleton"] - target) > 0.1:
            xs, ys = np.array(result["loss"]["numbers_tried"]), np.array(result["loss"]["skeleton_mean"])
            k = int(np.clip(np.searchsorted(xs, number), 1, len(xs) - 1))
            slope = (ys[k] - ys[k - 1]) / (xs[k] - xs[k - 1])
            number = float(max(number + (target - last["skeleton"]) / slope, 0.0))
            dev = replace(dev, loss_number=number)
            scenes = build_scenes(dev, nets, number)
            again = float(np.mean([skeleton(R.render(scene, seed, "loss", dev=dev).images["superficial"], dev.pitch_um, dev.name) for scene in scenes.values() for seed in SEEDS]))
            result["loss"]["refined"] = {"skeleton": again, "number": number, "from": last}
            result["loss"]["loss_number"] = number
            result["floor"]["found"]["loss_number"] = number
            log(f"loss number refined to {number:.3f}: skeleton {again:.2f} mm/mm2 (real median {target:.2f})")
            result.pop("final", None)
            steps = steps + ["final"]
            write()
    if "final" in steps and "final" not in result:
        scenes = scenes or build_scenes(dev, nets, number)
        result["final"] = step_final(dev, scenes, log)
        result["final"]["scene_seconds"] = {eye: scene.seconds for eye, scene in scenes.items()}
        write()
    log("done")


if __name__ == "__main__":
    main()
