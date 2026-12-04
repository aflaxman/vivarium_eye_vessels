"""Randomised acquisitions for training data: N draws on each of two networks with one preset,
superficial slab, each prototype's own randomiser at full strength.

    python [-I -B] randomise_run.py PROTOTYPE PRESET N OUT_DIR [POPULATION]

thin volume: octa_instrument.randomise(preset, default_rng([seed, 777])) -> (preset, strengths)
export:      randomise.draw(preset, seed, amount=1.0, population=POPULATION or "clinic")
Writes OUT_DIR/PROTOTYPE_PRESET[_POPULATION].json (statistics of tools/spread_stats.py per picture,
what was drawn, time and memory after every acquisition) and the pictures as PNG.
"""
from __future__ import annotations

import json
import sys
from dataclasses import asdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
for extra in (str(HERE), "/home/user/vivarium_eye_vessels/src"):
    if extra not in sys.path:
        sys.path.insert(0, extra)

import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

import eng_lib as el  # noqa: E402
import spread_stats as ss  # noqa: E402

NETWORKS = ("units_fovea3", "mesh_fovea3b")
BOUND_CACHE = True


def main() -> None:
    prototype, preset_name, count, out_dir = sys.argv[1], sys.argv[2], int(sys.argv[3]), Path(sys.argv[4])
    population = sys.argv[5] if len(sys.argv) > 5 else "clinic"
    tag = f"{prototype}_{preset_name}" + (f"_{population}" if prototype == "export" and population != "clinic" else "")
    pictures = out_dir / "pictures" / tag
    pictures.mkdir(parents=True, exist_ok=True)
    device = el.DEVICE[preset_name.split("_")[0]]
    records = []
    for network in NETWORKS:
        nodes, segments, meta = el.load(network)
        centre = tuple(meta["field"]["centre"])
        layers = el.design_layers(network, meta)
        if prototype == "physics":
            oi, lb = el.physics_modules()
            preset = oi.PRESETS[el.PHYSICS_PRESET.get(preset_name, preset_name)]
        else:
            oi, lb, rz = el.export_modules()
            preset = oi.PRESETS[el.EXPORT_PRESET.get(preset_name, preset_name)]
            scene = oi.Scene(el.flat_depth_nodes(nodes, layers, device), segments, meta, preset)
        for seed in range(count):
            clock = el.Clock()
            if prototype == "physics":
                varied, strengths = oi.randomise(preset, np.random.default_rng([seed, 777]))
                out = oi.render(nodes, segments, layers, varied, centre=centre, seed=seed, strengths=strengths, slabs=("superficial",))
                picture = out["slabs"]["superficial"]["picture"]
                drawn = {**asdict(strengths), **{k: getattr(varied, k) for k in ("beam_fwhm_um", "export_smooth_px", "display_hi", "display_gamma", "display_lo", "removal", "removal_residual")}}
                events = sum(len(e) for e in out["events"])
                um = 1000.0 * preset.field_mm / preset.export_px
            else:
                strengths = rz.draw(preset, seed, amount=1.0, population=population)
                shot = oi.render(scene, seed=seed, strengths=strengths, slabs=("superficial",))
                picture = shot.images["superficial"]
                drawn = {k: (float(v) if not isinstance(v, (int, bool)) else v) for k, v in strengths.items()}
                first = shot.parts["volumes"][0][0]
                events = int((first["line"] > 0).sum() + (np.diff(first["dx"]) != 0).sum() + first["blink"].any())
                um = 1000.0 * preset.field_mm / preset.export_pixels
                drawn["signal_cache_entries"] = len(scene._signal_cache)
                # The cache of a Scene never drops an entry (574 -> 2,180 MB over 30 acquisitions in the
                # first run of this script, AngioVue 3 mm). The growth is on record; from the second run
                # on the cache is emptied from outside above 1.5 GB, which changes no picture.
                drawn["signal_cache_cleared"] = bool(BOUND_CACHE and el.now_mb() > 1500.0)
                if drawn["signal_cache_cleared"]:
                    scene._signal_cache.clear()
            wall, cpu = clock.lap()
            Image.fromarray(picture).save(pictures / f"{network}_s{seed:02d}.png")
            records.append({"network": network, "seed": seed, "seconds": wall, "cpu_seconds": cpu, "rss_mb": el.now_mb(), "events": events, "drawn": drawn, "stats": ss.picture_statistics(picture, um)})
            print(tag, network, seed, f"{wall:.1f} s", f"{el.now_mb():.0f} MB", flush=True)
        if prototype == "export":
            del scene
    summary = {
        "prototype": prototype, "preset": preset_name, "population": population if prototype == "export" else None, "count_per_network": count, "networks": list(NETWORKS),
        "all": ss.spread([r["stats"] for r in records]),
        "per_network": {n: ss.spread([r["stats"] for r in records if r["network"] == n]) for n in NETWORKS},
        "cpu_seconds_per_acquisition_median": float(np.median([r["cpu_seconds"] for r in records])),
        "rss_mb_first_and_last": [records[0]["rss_mb"], records[-1]["rss_mb"]],
        "peak_mb": el.peak_mb(),
        "records": records,
    }  # fmt: skip
    (out_dir / f"{tag}.json").write_text(json.dumps(summary, indent=1, default=float))
    for key, value in summary["all"].items():
        if isinstance(value, dict):
            print(f"{tag} {key}: median {value['median']:.3f} quartiles {value['q1']:.3f} to {value['q3']:.3f} sd {value['sd']:.3f}")


if __name__ == "__main__":
    main()
