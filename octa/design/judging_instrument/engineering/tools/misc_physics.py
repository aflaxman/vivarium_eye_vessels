"""Three small trials of the thin-volume prototype.

    python misc_physics.py OUT.json

1. Time of the response table that the labels of a preset need (15 straight vessels), for a
   randomised AngioVue 3 mm preset (nothing cached), and how far its width and peak columns move
   from the nominal table: what a label made with the nominal table would get wrong.
2. A field away from the fovea (units_temporal3): labels.make with the centre passed, and with the
   default centre (0, 0): does the second fail, or give labels of another place without a word?
3. The same field: what the label of the avascular zone holds when the fovea is not in the field.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
for extra in (str(HERE), "/home/user/vivarium_eye_vessels/src"):
    if extra not in sys.path:
        sys.path.insert(0, extra)

import numpy as np  # noqa: E402

import eng_lib as el  # noqa: E402


def main() -> None:
    oi, lb = el.physics_modules()
    result: dict = {}
    base = oi.PRESETS["angiovue_3mm"]
    nominal = lb.response(base, cache=el.PHYSICS_PROTO / f"response_{base.name}.json")
    rows = []
    for seed in (1, 2, 3):
        varied, strengths = oi.randomise(base, np.random.default_rng([seed, 777]))
        if varied is base:  # the clean draw keeps the preset
            varied = oi.replace(base, beam_fwhm_um=base.beam_fwhm_um * 1.3, export_smooth_px=0.75)
        start, cpu = time.perf_counter(), time.process_time()
        table = lb.response(varied)
        rows.append({
            "seed": seed, "seconds": time.perf_counter() - start, "cpu_seconds": time.process_time() - cpu,
            "beam_fwhm_um": varied.beam_fwhm_um, "export_smooth_px": varied.export_smooth_px,
            "width_minus_nominal_um_at_6um_lumen": float(np.interp(6.0, table["lumen_um"], table["width_um"]) - np.interp(6.0, nominal["lumen_um"], nominal["width_um"])),
            "width_minus_nominal_um_at_30um_lumen": float(np.interp(30.0, table["lumen_um"], table["width_um"]) - np.interp(30.0, nominal["lumen_um"], nominal["width_um"])),
            "peak_over_nominal_at_6um_lumen": float(np.interp(6.0, table["lumen_um"], table["peak"]) / np.interp(6.0, nominal["lumen_um"], nominal["peak"])),
        })  # fmt: skip
        print(rows[-1], flush=True)
    result["response_table_of_a_randomised_preset"] = rows

    network = "units_temporal3"
    nodes, segments, meta = el.load(network)
    centre = tuple(meta["field"]["centre"])
    layers = el.design_layers(network, meta)
    out = oi.render(nodes, segments, layers, base, centre=centre, seed=1, strengths=oi.Strengths.clean(), slabs=("superficial",))
    picture = out["slabs"]["superficial"]["decorrelation"]
    right = lb.make(out, layers, base, "superficial", meta=meta, centre=centre, table=nominal)
    try:
        wrong = lb.make(out, layers, base, "superficial", meta=meta, table=nominal)
        result["labels_without_centre"] = {
            "raised": False,
            "field_centre_mm": list(centre),
            "r_lumen_with_picture_centre_given": float(np.corrcoef(right["lumen"].ravel().astype(float), picture.ravel())[0, 1]),
            "r_lumen_with_picture_centre_left_out": float(np.corrcoef(wrong["lumen"].ravel().astype(float), picture.ravel())[0, 1]) if wrong["lumen"].std() > 0 else None,
            "lumen_fraction_centre_given": float((right["lumen"] > 127).mean()),
            "lumen_fraction_centre_left_out": float((wrong["lumen"] > 127).mean()),
            "visible_fraction_centre_left_out": float(wrong["visible"].mean()),
        }
    except Exception as error:
        result["labels_without_centre"] = {"raised": True, "error": f"{type(error).__name__}: {error}"}
    # wide vessels whose axis lies below the superficial slab but whose lumen reaches into it: the picture
    # shows them (the volume holds their lumen), the labels sort a segment by the middle of its axis
    signal = out["slabs"]["superficial"]["signal"]
    bright = signal > 0.6
    result["wide_vessels_across_the_slab_boundary"] = {
        "pixels_with_noise_free_signal_over_0.6": int(bright.sum()),
        "of_those_without_lumen_label": float((bright & (right["lumen"] == 0)).sum() / max(bright.sum(), 1)),
        "of_those_not_in_visible_label": float((bright & ~right["visible"]).sum() / max(bright.sum(), 1)),
        "of_those_not_in_rose_thick_label": float((bright & ~right["rose_thick"]).sum() / max(bright.sum(), 1)),
    }
    result["zone_without_fovea_in_field"] = {
        "zone_network_pixels": int(right["zone_network"].sum()) if "zone_network" in right else None,
        "zone_graded_pixels": int(right["zone_graded"].sum()),
        "zone_graded_area_mm2": float(right["zone_graded"].sum() * (3.0 / 304) ** 2),
        "zone_graded_touches_the_corner_nearest_the_fovea": bool(right["zone_graded"][-1, -1] or right["zone_graded"][-3:, -3:].any()),
    }
    result["_peak_mb"] = el.peak_mb()
    Path(sys.argv[1]).write_text(json.dumps(result, indent=1, default=float))
    print(json.dumps(result, indent=1, default=float))


if __name__ == "__main__":
    main()
