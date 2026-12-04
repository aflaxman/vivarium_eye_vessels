"""Is the label of visible vessels what is in fact above the noise?

    python [-I -B] visible_check.py PROTOTYPE SEEDS OUT.json

One scene (units_fovea3, AngioVue 3 mm, nominal noise, no motion and no blink), SEEDS noise
seeds. A simple detector, the same for both prototypes: a pixel is found in one acquisition when
its grey level is above T, the 97.5th percentile of the same slab rendered without any vessel
(same preset and layers), taken more than 0.6 mm from the fovea. A pixel is "above the noise"
when it is found in at least half of the acquisitions. The label is compared with that set, over
all pixels and on the centre lines of the vessels of the slab.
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

import eng_lib as el  # noqa: E402
from determinism import empty_network  # noqa: E402

NETWORK, PRESET = "units_fovea3", "angiovue_3mm"


def compare(found: np.ndarray, visible: np.ndarray, lumen: np.ndarray, lines: np.ndarray, frequency: np.ndarray) -> dict:
    both = (found & visible).sum()
    out = {
        "share_of_pixels_above_noise": float(found.mean()),
        "share_of_pixels_labelled_visible": float(visible.mean()),
        "share_of_pixels_with_lumen_over_half": float((lumen > 0.5).mean()),
        "dice": float(2 * both / max(found.sum() + visible.sum(), 1)),
        "labelled_pixels_above_noise": float(both / max(visible.sum(), 1)),
        "pixels_above_noise_that_are_labelled": float(both / max(found.sum(), 1)),
        "centre_line_pixels": int(lines.sum()),
        "centre_line_labelled_visible": float(visible[lines].mean()) if lines.any() else float("nan"),
        "centre_line_above_noise": float(found[lines].mean()) if lines.any() else float("nan"),
        "centre_line_visible_and_found": float((visible & found)[lines].mean()) if lines.any() else float("nan"),
        "centre_line_visible_not_found": float((visible & ~found)[lines].mean()) if lines.any() else float("nan"),
        "centre_line_found_not_visible": float((~visible & found)[lines].mean()) if lines.any() else float("nan"),
        "centre_line_neither": float((~visible & ~found)[lines].mean()) if lines.any() else float("nan"),
        "detection_frequency_on_labelled_pixels_median": float(np.median(frequency[visible])) if visible.any() else float("nan"),
        "detection_frequency_off_label_median": float(np.median(frequency[~visible])),
        "labelled_pixels_found_in_under_a_tenth_of_scans": float((frequency[visible] < 0.1).mean()) if visible.any() else float("nan"),
        "unlabelled_pixels_found_in_over_nine_tenths_of_scans": float((frequency[~visible] > 0.9).mean()),
    }
    return out


def far_from_fovea(shape: tuple[int, int], field_mm: float, centre, fovea=(0.0, 0.0), radius_mm: float = 0.6) -> np.ndarray:
    n = shape[0]
    yy, xx = np.mgrid[:n, :n]
    x = centre[0] - field_mm / 2 + (xx + 0.5) * field_mm / n
    y = centre[1] + field_mm / 2 - (yy + 0.5) * field_mm / n
    return np.hypot(x - fovea[0], y - fovea[1]) > radius_mm


def main() -> None:
    prototype, seeds, path = sys.argv[1], int(sys.argv[2]), Path(sys.argv[3])
    nodes, segments, meta = el.load(NETWORK)
    centre = tuple(meta["field"]["centre"])
    layers = el.design_layers(NETWORK, meta)
    empty_nodes, empty_segments = empty_network()
    result: dict = {"prototype": prototype, "seeds": seeds, "network": NETWORK, "preset": PRESET}
    if prototype == "physics":
        oi, lb = el.physics_modules()
        preset = oi.PRESETS[PRESET]
        table = lb.response(preset, cache=el.PHYSICS_PROTO / f"response_{preset.name}.json")
        strengths = oi.Strengths(motion=0.0, blink=0.0)
        slabs = ("superficial", "deep_complex")
        empty = oi.render(empty_nodes, empty_segments, layers, preset, centre=centre, seed=100, strengths=strengths, slabs=slabs)
        far = far_from_fovea(empty["slabs"]["superficial"]["picture"].shape, preset.field_mm, centre)
        threshold = {slab: float(np.percentile(empty["slabs"][slab]["picture"][far], 97.5)) for slab in slabs}
        count = {slab: 0 for slab in slabs}
        labels = {}
        for seed in range(seeds):
            out = oi.render(nodes, segments, layers, preset, centre=centre, seed=seed, strengths=strengths, slabs=slabs)
            for slab in slabs:
                count[slab] = count[slab] + (out["slabs"][slab]["picture"] > threshold[slab])
            if seed == 0:
                for slab in slabs:
                    lab = lb.make(out, layers, preset, slab, meta=meta, centre=centre, table=table)
                    labels[slab] = (lab["visible"], lab["lumen"] / 255.0, lab["centreline"]["line"], lab["perfused_not_seen"])
        for slab in slabs:
            frequency = count[slab] / seeds
            visible, lumen, lines, unseen = labels[slab]
            result[slab] = {"threshold_grey": threshold[slab], "segments_perfused_not_seen": int(unseen), **compare(frequency >= 0.5, visible, lumen, lines, frequency)}
    else:
        oi, lb, rz = el.export_modules()
        preset = oi.PRESETS[PRESET]
        used = el.flat_depth_nodes(nodes, layers, "ANGIOVUE")
        strengths = {"motion": 0.0}
        slabs = ("superficial", "deep")
        empty = oi.render(oi.Scene(empty_nodes, empty_segments, meta, preset), seed=100, strengths=strengths)
        far = far_from_fovea(empty.images["superficial"].shape, preset.field_mm, centre)
        threshold = {slab: float(np.percentile(empty.images[slab][far], 97.5)) for slab in slabs}
        scene = oi.Scene(used, segments, meta, preset)
        count = {slab: 0 for slab in slabs}
        labels = {}
        for seed in range(seeds):
            shot = oi.render(scene, seed=seed, strengths=strengths)
            for slab in slabs:
                count[slab] = count[slab] + (shot.images[slab] > threshold[slab])
            if seed == 0:
                lab = lb.labels(scene, shot, fine=False)
                for slab in slabs:
                    labels[slab] = (lab[f"visible_{slab}"], lab[f"lumen_{slab}"], lab[f"centreline_{slab}"] > 0, lab[f"visible_threshold_{slab}"])
        for slab in slabs:
            frequency = count[slab] / seeds
            visible, lumen, lines, label_threshold = labels[slab]
            display = preset.display[slab]
            result[slab] = {"threshold_grey": threshold[slab], "label_threshold_linear": float(label_threshold), "label_threshold_as_grey": float(255.0 * (label_threshold - display.black) / (display.white - display.black)), **compare(frequency >= 0.5, visible, lumen, lines, frequency)}
    result["_peak_mb"] = el.peak_mb()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, indent=1, default=float))
    print(json.dumps(result, indent=1, default=float))


if __name__ == "__main__":
    main()
