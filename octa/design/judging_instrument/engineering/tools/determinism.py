"""Determinism of a prototype: digests of pictures and labels of one call.

    python [-I -B] determinism.py PROTOTYPE MODE OUT.json

MODE fresh   one call (seed 7) in a fresh process: SHA-256 of every picture, linear array and label
     order   the same call after other work in the same process (other seeds, another preset,
             a randomised acquisition; for the export prototype also on a Scene that was used before)
     seeds   independence: a field without vessels with seeds 1 and 2 (background only), and the
             speckle on wide vessels of the real network with seeds 7 and 8
Network units_fovea3, AngioVue 3 mm (two merged volumes), the network's own layers.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for extra in (str(HERE), "/home/user/vivarium_eye_vessels/src"):
    if extra not in sys.path:
        sys.path.insert(0, extra)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import eng_lib as el  # noqa: E402

NETWORK, PRESET = "units_fovea3", "angiovue_3mm"


def arrays(prefix: str, value, out: dict) -> None:
    if isinstance(value, np.ndarray):
        out[prefix] = el.digest(value)
    elif isinstance(value, dict):
        for k, v in value.items():
            arrays(f"{prefix}.{k}", v, out)
    elif isinstance(value, (list, tuple)) and value and not isinstance(value[0], (dict, list, tuple)):
        out[prefix] = el.digest(np.asarray(value, dtype=float)) if all(isinstance(v, (int, float, np.integer, np.floating)) for v in value) else str(value)
    elif isinstance(value, (list, tuple)):
        out[prefix] = json.dumps(value, sort_keys=True, default=float)
    elif isinstance(value, (int, float, np.integer, np.floating, str, bool)):
        out[prefix] = repr(float(value)) if not isinstance(value, str) else value


def empty_network() -> tuple[pd.DataFrame, pd.DataFrame]:
    nodes = pd.DataFrame({"x": [90.0, 90.1], "y": [90.0, 90.1], "depth": [0.05, 0.05]})
    segments = pd.DataFrame({"a": [0], "b": [1], "radius": [0.003], "kind": [3], "bed": [1], "flow": [np.nan], "speed": [np.nan]})
    return nodes, segments


def corr(a: np.ndarray, b: np.ndarray) -> float:
    a, b = a.astype(float).ravel(), b.astype(float).ravel()
    if a.std() == 0 or b.std() == 0:
        return float("nan")
    return float(np.corrcoef(a, b)[0, 1])


def physics(mode: str) -> dict:
    oi, lb = el.physics_modules()
    nodes, segments, meta = el.load(NETWORK)
    centre = tuple(meta["field"]["centre"])
    layers = el.design_layers(NETWORK, meta)
    preset = oi.PRESETS[PRESET]
    table = lb.response(preset, cache=el.PHYSICS_PROTO / f"response_{preset.name}.json")

    def fingerprint(seed: int) -> dict:
        out = oi.render(nodes, segments, layers, preset, centre=centre, seed=seed)
        found: dict = {}
        for slab, entry in out["slabs"].items():
            for key in ("picture", "picture_no_removal", "decorrelation", "signal", "replica_above"):
                if key in entry:
                    arrays(f"{slab}.{key}", entry[key], found)
            arrays(f"{slab}.labels", lb.make(out, layers, preset, slab, meta=meta, centre=centre, table=table), found)
        found["events"] = json.dumps(out["events"], sort_keys=True, default=float)
        return found

    if mode == "fresh":
        return fingerprint(7)
    if mode == "order":
        before = (nodes.copy(), segments.copy())
        oi.render(nodes, segments, layers, preset, centre=centre, seed=3, slabs=("superficial",))
        varied, strengths = oi.randomise(oi.PRESETS["triton_3mm"], np.random.default_rng(5))
        oi.render(nodes, segments, layers, varied, centre=centre, seed=9, strengths=strengths, slabs=("superficial",))
        found = fingerprint(7)
        found["network_tables_unchanged"] = str(bool(before[0].equals(nodes) and before[1].equals(segments)))
        # does the picture of one slab depend on which other slabs were asked for, or on `outer`?
        alone = oi.render(nodes, segments, layers, preset, centre=centre, seed=7, slabs=("superficial",))
        found["superficial.picture.alone"] = el.digest(alone["slabs"]["superficial"]["picture"])
        outer = oi.render(nodes, segments, layers, preset, centre=centre, seed=7, slabs=("superficial",), outer=True)
        found["superficial.picture.outer_volume"] = el.digest(outer["slabs"]["superficial"]["picture"])
        return found
    # seeds
    empty_nodes, empty_segments = empty_network()
    flat = oi.LayerModel()
    result = {}
    quiet = oi.Strengths(motion=0.0, blink=0.0)
    a = oi.render(empty_nodes, empty_segments, flat, preset, seed=1, strengths=quiet)
    b = oi.render(empty_nodes, empty_segments, flat, preset, seed=2, strengths=quiet)
    for slab in a["slabs"]:
        result[f"empty_field.{slab}.r_between_seeds"] = corr(a["slabs"][slab]["decorrelation"], b["slabs"][slab]["decorrelation"])
        result[f"empty_field.{slab}.mean_grey"] = float(a["slabs"][slab]["picture"].mean())
    result["empty_field.r_superficial_deep_same_seed"] = corr(a["slabs"]["superficial"]["decorrelation"], a["slabs"]["deep_complex"]["decorrelation"])
    result["empty_field.r_all_with_max_of_parts_same_seed"] = corr(a["slabs"]["all"]["decorrelation"], np.maximum(a["slabs"]["superficial"]["decorrelation"], a["slabs"]["deep_complex"]["decorrelation"]))
    result["empty_field.pixels"] = int(a["slabs"]["all"]["decorrelation"].size)
    still = oi.Strengths(motion=0.0, blink=0.0, noise=0.0, line_noise=0.0)
    c = oi.render(nodes, segments, layers, preset, centre=centre, seed=7, strengths=still, slabs=("superficial",))["slabs"]["superficial"]
    d = oi.render(nodes, segments, layers, preset, centre=centre, seed=8, strengths=still, slabs=("superficial",))["slabs"]["superficial"]
    wide = c["signal"] > 0.8
    result["speckle.wide_vessel_pixels"] = int(wide.sum())
    result["speckle.r_between_seeds"] = corr((c["decorrelation"] / np.maximum(c["signal"], 1e-6))[wide], (d["decorrelation"] / np.maximum(d["signal"], 1e-6))[wide])
    result["speckle.cv"] = float((c["decorrelation"] / np.maximum(c["signal"], 1e-6))[wide].std())
    return result


def export(mode: str) -> dict:
    oi, lb, rz = el.export_modules()
    nodes, segments, meta = el.load(NETWORK)
    layers = el.design_layers(NETWORK, meta)
    used = el.flat_depth_nodes(nodes, layers, "ANGIOVUE")
    preset = oi.PRESETS[PRESET]

    def fingerprint(scene, seed: int) -> dict:
        shot = oi.render(scene, seed=seed)
        found: dict = {}
        arrays("images", shot.images, found)
        arrays("linear", shot.linear, found)
        arrays("clean", shot.clean, found)
        arrays("labels", lb.labels(scene, shot, fine=True), found)
        return found

    if mode == "fresh":
        return fingerprint(oi.Scene(used, segments, meta, preset), 7)
    if mode == "order":
        before = (used.copy(), segments.copy())
        scene = oi.Scene(used, segments, meta, preset)
        oi.render(scene, seed=3)
        oi.render(scene, seed=9, strengths=rz.draw(preset, 9, population="clinic"))
        oi.render(scene, seed=11, strengths={"defocus_um": 12.0, "motion": 3.0, "blinks": 1})
        other = oi.Scene(used, segments, meta, oi.PRESETS["triton_3mm"])
        oi.render(other, seed=4)
        found = fingerprint(scene, 7)
        found["network_tables_unchanged"] = str(bool(before[0].equals(used) and before[1].equals(segments)))
        found["signal_cache_entries_after_4_renders"] = str(len(scene._signal_cache))
        alone = oi.render(scene, seed=7, slabs=("superficial",))
        found["images.superficial.alone"] = el.digest(alone.images["superficial"])
        # the randomiser: is a seed the same scan at every `amount` and for every population?
        full, half = rz.draw(preset, 21, amount=1.0), rz.draw(preset, 21, amount=0.5)
        healthy = rz.draw(preset, 21, amount=1.0, population="healthy")
        found["randomise.motion_amount1"] = repr(full["motion"])
        found["randomise.motion_amount0.5_over_0.5"] = repr(half["motion"] / 0.5)
        found["randomise.motion_healthy"] = repr(healthy["motion"])
        same = sum(1 for s in range(200) if abs(rz.draw(preset, s, 1.0)["motion"] - rz.draw(preset, s, 0.5)["motion"] / 0.5) < 1e-9)
        found["randomise.seeds_of_200_whose_motion_agrees_at_amount_1_and_0.5"] = str(same)
        same = sum(1 for s in range(200) if abs(rz.draw(preset, s, 1.0, "clinic")["motion"] - rz.draw(preset, s, 1.0, "healthy")["motion"]) < 1e-9)
        found["randomise.seeds_of_200_whose_motion_agrees_clinic_and_healthy"] = str(same)
        return found
    empty_nodes, empty_segments = empty_network()
    result = {}
    quiet = {"motion": 0.0}
    scene = oi.Scene(empty_nodes, empty_segments, meta, preset)
    a, b = oi.render(scene, seed=1, strengths=quiet), oi.render(scene, seed=2, strengths=quiet)
    for slab in ("superficial", "deep", "all"):
        result[f"empty_field.{slab}.r_between_seeds"] = corr(a.linear[slab], b.linear[slab])
        result[f"empty_field.{slab}.mean_grey"] = float(a.images[slab].mean())
    result["empty_field.r_superficial_deep_same_seed"] = corr(a.linear["superficial"], a.linear["deep"])
    result["empty_field.r_all_with_max_of_parts_same_seed"] = corr(a.linear["all"], np.maximum(a.linear["superficial"], a.linear["deep"]))
    result["empty_field.pixels"] = int(a.linear["all"].size)
    real = oi.Scene(used, segments, meta, preset)
    still = {"motion": 0.0, "background": 0.0}
    c, d = oi.render(real, seed=7, strengths=still, slabs=("superficial",)), oi.render(real, seed=8, strengths=still, slabs=("superficial",))
    wide = c.clean["superficial"] > 0.8
    result["speckle.wide_vessel_pixels"] = int(wide.sum())
    result["speckle.r_between_seeds"] = corr((c.linear["superficial"] / np.maximum(c.clean["superficial"], 1e-6))[wide], (d.linear["superficial"] / np.maximum(d.clean["superficial"], 1e-6))[wide])
    result["speckle.cv"] = float((c.linear["superficial"] / np.maximum(c.clean["superficial"], 1e-6))[wide].std())
    return result


if __name__ == "__main__":
    prototype, mode, path = sys.argv[1], sys.argv[2], Path(sys.argv[3])
    found = physics(mode) if prototype == "physics" else export(mode)
    found["_peak_mb"] = el.peak_mb()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(found, indent=1, default=float))
    print(prototype, mode, len(found), "entries ->", path)
    if mode == "seeds":
        print(json.dumps(found, indent=1, default=float))
