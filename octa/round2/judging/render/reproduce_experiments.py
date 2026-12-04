"""The tables of E3 and E6 beside this renderer on the same networks.

    python -B reproduce_experiments.py [DEVICE ...]            -> out/reproduce_experiments.json

Networks: the judge's bed-coded copies of round 1 (mesh, units, growth of eye 2001, 3 mm), on which E3 and E6
ran. For each device and network:
  stored       the numbers that E3 (AngioVue, "c45_ind": saturated flow) and E6 (Triton "2beds ... ceil96 ...
               c45_flow", PLEX Elite "B0.32 ... local0.35-6 ... c45_flow": flow response on the designs' speeds)
               wrote, mean of their seeds 1 and 2;
  experiment   this module in mode "experiment" with the same seeds, measured by the judge's measure_scan as
               the experiments did, and the number of pixels in which its pictures differ from the stored ones;
  seeds        the same with seeds 1 to 4: mean, and SD between noise seeds;
  judging      mode "judging" on the same vessels with every capillary, seeds 1 to 4: the final chain of the
               specification with this renderer's floor, tails and display, saturated flow. For the units
               network also from the network as its design wrote it (design/units/networks/2001_fovea3mm: the
               same vessels with their graph and layer file), with every capillary and after the loss.
A (device, network) that is in the output file is skipped.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import instrument_stats as st  # noqa: E402
import octa_render as R  # noqa: E402

sys.path.insert(0, str(st.MEASURE_CODE))
import measure_run as mr  # noqa: E402

OCTA = HERE.parents[2]
SPEC = OCTA / "design" / "judging_instrument" / "spec_work"
NETS = OCTA / "design" / "judging_instrument" / "work" / "nets"
STORED = {
    "angiovue_3mm": ("e3/e3_{net}.json", "c45_ind", "e3/{net}__c45_ind__s{seed}__{slab}.png", "all"),
    "triton_3mm": ("e6/e6_triton_3mm_2beds_B0.32_ceil96_gain1.25_localnone_black0_{net}.json", "c45_flow", "e6/triton_3mm_2beds_B0.32_ceil96_gain1.25_localnone_black0__{net}__c45_flow__s{seed}__{slab}.png", "flow"),
    "plex_3mm": ("e6/e6_plex_3mm_B0.32_ceil0_gain1_local0.35-6_black0_{net}.json", "c45_flow", "e6/plex_3mm_B0.32_ceil0_gain1_local0.35-6_black0__{net}__c45_flow__s{seed}__{slab}.png", "flow"),
}
KEYS = {
    "superficial": ["V", "grey_p99", "ridge_brightness_rel", "ridge_brightness_p10_rel", "ridge_beading_cv", "wide_grain_cv", "grey_p50_rel", "density", "skeleton_mm_per_mm2", "ridge_gap_rel", "wide_fwhm_um", "wide_edge_10_90_um", "ridge_fwhm_um", "grey_black_share", "zone_mean_rel", "zone_sd_rel", "zone_black_share", "zone_area_mm2"],
    "deep": ["grey_p99", "ridge_brightness_rel", "ridge_beading_cv", "grey_p50_rel", "density", "skeleton_mm_per_mm2", "ridge_gap_rel", "zone_area_mm2", "grey_black_share", "zone_mean_rel", "pair_copy_of_wide_vessels", "pair_deep_on_wide", "pair_deep_beside_wide", "pair_correlation"],
    "all": ["ridge_brightness_rel", "grey_p50_rel", "density", "skeleton_mm_per_mm2"],
}  # fmt: skip
SEEDS = (1, 2, 3, 4)


def measure(shot: R.Shot) -> dict:
    return mr.measure_scan({k: v.astype(np.float32) for k, v in shot.images.items()}, shot.device.pitch_um, shot.device.name)


def table(rows: list[dict]) -> dict:
    out = {}
    for slab, keys in KEYS.items():
        for key in keys:
            values = np.array([row[slab].get(key, np.nan) if row[slab].get(key) is not None else np.nan for row in rows], dtype=float)
            if not np.isfinite(values).any():
                continue
            out[f"{slab}.{key}"] = {"mean": float(np.nanmean(values)), "sd": float(np.nanstd(values, ddof=1)) if np.isfinite(values).sum() > 1 else None, "n": int(np.isfinite(values).sum())}
    return out


def main() -> None:
    path = HERE / "out" / "reproduce_experiments.json"
    result = json.loads(path.read_text()) if path.exists() else {}
    start = time.time()
    for name in sys.argv[1:] or ("angiovue_3mm", "triton_3mm", "plex_3mm"):
        json_name, label, png_name, form = STORED[name]
        for design in ("units", "mesh", "growth"):
            net_name = f"{design}_2001_3"
            key = f"{name}/{net_name}"
            if key in result:
                continue
            stored = json.loads((SPEC / json_name.format(net=net_name)).read_text())[label]
            entry: dict = {"stored": {f"{slab}.{k}": stored[slab].get(k) for slab, keys in KEYS.items() for k in keys if stored.get(slab, {}).get(k) is not None}, "stored_label": label}
            net = R.load_network(NETS / net_name)
            scene = R.build_scene(net, name, flow=form == "flow", label_layers=False, mode="experiment")
            rows, differ, pixels = [], 0, 0
            for seed in SEEDS:
                shot = R.render(scene, seed, form)
                if seed in (1, 2):
                    for slab in R.SLABS:
                        reference = np.asarray(Image.open(SPEC / png_name.format(net=net_name, seed=seed, slab=slab)))
                        differ += int((reference != shot.images[slab]).sum())
                        pixels += reference.size
                rows.append(measure(shot))
            entry["experiment"] = table(rows[:2])
            entry["experiment_pixels_that_differ_from_the_stored_pictures"] = differ
            entry["experiment_pixels_compared"] = pixels
            entry["seeds"] = table(rows)
            del scene
            scene = R.build_scene(net, name, loss_number=0.0, label_layers=False)
            entry["judging_all"] = table([measure(R.render(scene, seed, "all")) for seed in SEEDS])
            entry["judging_noise_thickness_from"] = scene.counts["noise_thickness_from"]
            del scene
            if design == "units":  # the same vessels as their design wrote them: graph (for the loss) and layer file
                raw = R.load_network(OCTA / "design" / "units" / "networks" / "2001_fovea3mm")
                scene = R.build_scene(raw, name, label_layers=False)
                entry["judging_raw_all"] = table([measure(R.render(scene, seed, "all")) for seed in SEEDS])
                entry["judging_raw_loss"] = table([measure(R.render(scene, seed, "loss")) for seed in SEEDS])
                entry["judging_raw_loss_number"] = scene.counts["loss_number"]
                entry["judging_raw_noise_thickness_from"] = scene.counts["noise_thickness_from"]
                del scene
            result[key] = entry
            path.write_text(json.dumps(result, indent=1, default=float) + "\n")
            k = "superficial.ridge_brightness_rel"
            print(f"[{time.time() - start:5.0f} s] {key}: pixels that differ from the stored pictures {differ} of {pixels}; ridges stored {entry['stored'][k]:.3f}, experiment {entry['experiment'][k]['mean']:.3f} (SD between seeds {entry['seeds'][k]['sd']:.3f}), judging {entry['judging_all'][k]['mean']:.3f}", flush=True)


if __name__ == "__main__":
    main()
