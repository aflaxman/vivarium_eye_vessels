"""Count of the numbers of each prototype by where they come from.

    python [-I -B] parameters.py PROTOTYPE OUT.json

The classes are mine, read from the code and from the parameter tables of each design (the AngioVue
3 mm preset; where a device differs it is said in the note):
  P  a published value used unchanged          D  arithmetic of the designer on published values
  F  fitted on real exported pictures (the set is named; R = ROSE-1, restricted; U = UT-FSOCTA,
     research-only agreement; N = OCTAGON, CC BY-NC; open sets: Edmond, AROMA, Giarratano)
  A  assumed, set by eye or without a source   C  a numerical setting, not a property of a device
The script checks the list against the fields of the prototype's preset classes, so that no field
of a preset is left out, and counts.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from dataclasses import fields, is_dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import eng_lib as el  # noqa: E402

# name: (class, count of numbers, note)
PHYSICS = {
    # ---- the preset
    "field_mm": ("P", 1, "scan pattern"), "a_scans": ("P", 1, "Li 2018 Table 1; Yao 2021"), "b_scans": ("P", 1, ""), "repeats": ("P", 1, "PLEX 6 mm = 2: not sourced"),
    "interscan_ms": ("P", 1, "Su 2016 measured (AngioVue); Triton, PLEX: D from the A-scan rate"), "volumes": ("P", 1, "Gao 2015; Li 2018"),
    "beam_fwhm_um": ("P", 1, "Su 2016 bench, AngioVue; Triton, PLEX 11.8: A (nominal 20 um read as 1/e2)"),
    "axial_fwhm_um": ("P", 1, "Gao 2015; Li 2018; De Pretto 2019"), "scan_duty": ("A", 1, ""),
    "overlap_b": ("D", 1, "Su 2016 0.32 corrected for axial fill; Triton F (OCTAGON, N), PLEX F against Yao 2021"),
    "alpha_per_ms": ("P", 1, "Hwang 2023"), "reference_speed_mm_s": ("P", 1, "depth_flow_verified row 33"),
    "tail_length_um": ("F", 1, "Edmond controls: copy 0.50 of contrast; one number shared with blood_attenuation"),
    "blood_attenuation": ("A", 1, ""), "penetration_um": ("F", 1, "ROSE-1 (R), Edmond: plateau flat from 45 um"),
    "looks": ("F", 1, "grain SD of wide vessels: ROSE-1 (R), OCTAGON (N), AROMA"), "speckle_beam": ("F", 1, "grain autocorrelation: ROSE-1 (R), OCTAGON (N), AROMA"),
    "noise_static": ("F", 1, "zone background mean and SD in 2 or 3 slabs: ROSE-1 (R), OCTAGON (N), AROMA"),
    "noise_density": ("F", 1, "same numbers: ROSE-1 (R), OCTAGON (N), AROMA"), "noise_exponent": ("F", 1, "same numbers: ROSE-1 (R), OCTAGON (N), AROMA; 3 / 0.5 / 0 without physical account"),
    "noise_zero_s": ("P", 1, "Gao 2016 (AngioVue); A for Triton, PLEX"), "noise_line": ("F", 1, "row share of background variance: ROSE-1 (R), OCTAGON (N), AROMA; shared with line_gain_sd"),
    "line_gain_sd": ("F", 1, "same number: ROSE-1 (R), OCTAGON (N), AROMA"), "mask_level": ("F", 1, "the zone backgrounds again: ROSE-1 (R), OCTAGON (N), AROMA"), "mask_width": ("A", 1, ""),
    "flow_mask_level": ("A", 1, "from SSI limits 45 against 73"), "signal_coupling": ("P", 1, "Hormel 2021 (principle of the algorithm)"),
    "removal_residual": ("F", 1, "copy measure with removal: ROSE-1 (R), OCTAGON (N), AROMA"), "removal_gain": ("A", 1, "not used by the presets"),
    "export_px": ("P", 1, "file size"), "export_smooth_px": ("F", 1, "background autocorrelation at 1 px: ROSE-1 (R), OCTAGON (N), AROMA"),
    "local_background": ("F", 2, "PLEX only: AROMA, 20 % black pixels; kernel 60 um"), "display_lo": ("F", 1, "black share of the zone: ROSE-1 (R), OCTAGON (N), AROMA"), "display_hi": ("F", 1, "grey of wide vessels: ROSE-1 (R), OCTAGON (N), AROMA"),
    "display_gamma": ("A", 1, "1 in every preset"), "lines_per_volume": ("F", 1, "line events per picture: ROSE-1 (R), OCTAGON (N), AROMA; Li 2018"), "line_strength": ("F", 2, "excess of bright lines: ROSE-1 (R), OCTAGON (N), AROMA"),
    "displacement_um": ("A", 1, "half the tracker threshold (Camino 2016); Triton F"), "blink_rate": ("P", 1, "Kamalipour 2021; Abu-Yaghi 2022"),
    "signal_sd": ("D", 1, "Gao 2016: S 912 to 1216"),
    # categorical fields of the preset (no number)
    "name": ("C", 0, ""), "projection": ("C", 0, "maximum: P for Optovue, A for Triton and PLEX"), "removal": ("C", 0, ""), "slabs": ("P", 2, "the two offsets of the device's slab rule (Lavia 2019; Li 2018; Zeiss); other slabs carry 2 more A offsets"),
    # ---- module constants and constants inside functions
    "S_REFERENCE": ("P", 1, "Gao 2016"), "LAYER_DB": ("A", 10, "from the look of B-scans"), "VITREOUS_REFLECTANCE": ("A", 1, ""),
    "REFERENCE_REFLECTANCE": ("F", 1, "set so that widening meets Mo 2016"),
    "scan_plan: one or two lines 5:1": ("F", 1, "real line events"), "scan_plan: hold 2 to 11 lines": ("A", 2, ""), "scan_plan: blink 3 to 8 lines": ("A", 2, ""),
    "shadows: radius and depth ranges": ("A", 4, ""), "flow mask: width of the penetration cut (d_p / 4)": ("A", 1, ""),
    "volume: BIN_UM, TOP_UM, INNER_BOTTOM_UM, fine grid 2 or 3 um, margin 90 um, wide from 4.5 or 6 um": ("C", 8, ""),
    # ---- randomise()
    "randomise: clean share 0.1": ("A", 1, ""), "randomise: S offset N(0, signal_sd) cut -350, 250": ("D", 2, "Gao 2016"),
    "randomise: noise x U(0.5, 1.6); speckle x U(0.6, 1.4); line noise x U(0, 3)": ("F", 6, "quartiles over real pictures: ROSE-1 (R), OCTAGON (N), AROMA"),
    "randomise: replica x U(0, 1.5); removal 2/3; residual U(0, 0.8)": ("F", 5, "copy measure over devices"),
    "randomise: motion off 0.3, lognormal(0, 0.8)": ("D", 2, "Li 2018 lines per scan"), "randomise: blink x U(0, 2)": ("D", 2, ""),
    "randomise: vignetting U(0, 80 or 250); tilt N(0, 40 or 120)": ("A", 4, "sizes assumed"), "randomise: shadows 0.15, mean 1": ("D", 2, "Abu-Yaghi 2022; Holmen 2020"),
    "randomise: defocus 0.2, U(0, 15) um": ("A", 3, ""), "randomise: doubling 0.1, 10 to 40 um": ("A", 3, "2 % published for healthy eyes"),
    "randomise: beam x U(0.9, 1.4)": ("A", 2, ""), "randomise: smoothing +- 0.12; hi x U(0.8, 1.25); lo + U(0, 0.03)": ("F", 4, "quartiles over real pictures: ROSE-1 (R), OCTAGON (N), AROMA"), "randomise: gamma U(0.8, 1.2)": ("P", 2, "Kreitner 2024"),
    # ---- labels
    "labels: visibility threshold 0.08": ("A", 1, ""), "labels: OCTA-500 cut 19.8 um": ("P", 1, "Kreitner 2024"),
    "labels: strokes 2.25, 1.6, 2.0 px": ("F", 3, "measured on the public labels (ROSE-1: R)"), "labels: ROSE thick cut 15 um; thin peak 0.35": ("F", 2, "ROSE-1 labels (R)"),
    "labels: zone closing 15 um; SUPER 8; 15 calibration lumens": ("C", 3, ""),
}

EXPORT = {
    "field_mm": ("P", 1, ""), "pixels": ("P", 1, "Li 2018 Table 1; Yao 2021; file sizes"), "export_pixels": ("P", 1, ""),
    "beam_fwhm_um": ("P", 1, "Su 2016 bench (AngioVue); A for Triton and PLEX"), "overlap_b": ("P", 1, "Su 2016 Table 2; Triton 0.6: F (OCTAGON, N)"),
    "repeats": ("P", 1, ""), "interscan_ms": ("P", 1, ""), "axial_fwhm_um": ("A", 1, "0 in every fitted preset: the gate is switched off"), "volumes": ("P", 1, ""),
    "scan_duty": ("A", 1, ""), "speckle_cv": ("F", 1, "CV on large vessels: ROSE-1 (R), OCTAGON (N), AROMA"), "speckle_corr": ("F", 1, "autocorrelation on large vessels: ROSE-1 (R), OCTAGON (N), AROMA"),
    "smooth_px": ("F", 1, "width of thin vessels, edge of wide vessels: ROSE-1 (R), OCTAGON (N), AROMA"), "row_gain_sd": ("F", 1, "0 in every fitted preset"),
    "row_offset_removal": ("F", 1, "AROMA: slope of row means"), "unsharp_amount": ("A", 1, "experiment only"), "unsharp_px": ("A", 1, ""),
    "tail_weight": ("F", 1, "Edmond, 80 pairs (AngioVue HD); A for Triton and PLEX"), "tail_speckle_cv": ("A", 1, "set equal to speckle_cv"),
    "removal_residue": ("F", 1, "ROSE-1 (R): 67 against 122 grey; OCTAGON (N); AROMA"), "removal_alpha": ("A", 1, "set equal to the residue"), "shadow": ("A", 1, ""),
    "flow_amplitude_coupling": ("A", 1, "principle of the algorithms"), "alpha0_per_ms": ("P", 1, "Hwang 2023: saturated"), "speed0_mm_s": ("P", 1, ""),
    "name": ("C", 0, ""), "device": ("C", 0, ""), "axial_profile": ("C", 0, ""), "removal": ("C", 0, ""), "slab_rule": ("C", 0, "a text; no code reads it"),
    "background": ("F", 24, "8 numbers for each of 3 slabs: zone statistics of ROSE-1 (R), UT-FSOCTA (U), OCTAGON (N), AROMA, Edmond"),
    "display": ("F", 5, "white: brightness of large vessels; 84 levels: histogram comb of ROSE-1 (R) and UT-FSOCTA (U); JPEG 75: files of OCTAGON (N); gamma 1 assumed"),
    "motion": ("A", 16, "of the 16: line_rate, break_rate P (Camino 2016, AngioVue); raise_share, raise_mean, Triton line_rate and strong share F (OCTAGON, N); the other 10 assumed"),
    "PIT_FLAT, PIT_EDGE, PIT_RIM": ("F", 3, "zeros against distance from the zone edge: ROSE-1 (R), UT-FSOCTA (U)"),
    "background_gain 2.16 per decade": ("P", 1, "Gao 2016 Eq. 1"), "flow lost between log10 R -0.5 and -1": ("A", 2, ""),
    "depth cells of a thick vessel: 50 um, 1 to 12": ("A", 3, ""), "blood above: radius from 7.5 um, scale 25 um": ("A", 2, ""),
    "lines: texture CV 0.35, two-line share 0.2": ("A", 2, ""), "band: 8 to n/3 B-scans": ("A", 2, ""), "row-offset trend 15 rows": ("A", 1, ""),
    "floaters: place, length, width, depth ranges": ("A", 8, ""), "vignette and tilt shapes": ("A", 2, ""),
    "grid: 4 fine pixels per A-scan, margin 8, StandinLayers 91 / 136 / 200 um, raster corrections": ("C", 8, ""),
    "randomise: RATES healthy": ("P", 4, "Abu-Yaghi 2022 Table 1"), "randomise: RATES clinic": ("D", 8, "counted on the AROMA grades"),
    "randomise: signal SD 0.10, cuts": ("D", 3, "Gao 2016"), "randomise: display_gain SD 0.05; speckle SD 0.10": ("F", 2, "spread between pictures: ROSE-1 (R), UT-FSOCTA (U), AROMA, OCTAGON (N)"),
    "randomise: defocus sizes; tilt size; vignette": ("A", 10, "sizes assumed"), "randomise: motion gamma shape 1.5": ("F", 1, "OCTAGON (N) line counts"),
    "randomise: tails SD 0.11": ("F", 1, "Edmond"),
    "labels: OCTA-500 cut 9.9 um, stroke 2.25 px": ("P", 2, "Kreitner 2024; prior_work_verified"), "labels: ROSE thick 4.5 um, 2.6 px; thin 10.0, deep 1.07 mm/mm2": ("F", 4, "ROSE-1 labels (R)"),
    "labels: visibility quantile 0.975": ("P", 1, "Gao 2016 noise threshold"), "labels: zone gaps 30 and 60 um, cover 0.25, removed flow 0.2": ("A", 4, ""),
}


def main() -> None:
    prototype, path = sys.argv[1], Path(sys.argv[2])
    if prototype == "physics":
        oi, lb = el.physics_modules()
        table, preset_class = PHYSICS, oi.Preset
        preset_fields = [f.name for f in fields(preset_class)]
        presets = {name: p.__dict__ for name, p in oi.PRESETS.items()}
    else:
        oi, lb, rz = el.export_modules()
        table, preset_class = EXPORT, oi.Preset
        preset_fields = [f.name for f in fields(preset_class)]
        presets = {name: p.__dict__ for name, p in oi.PRESETS.items()}
    missing = [f for f in preset_fields if f not in table]
    counts: Counter = Counter()
    for name, (kind, count, note) in table.items():
        counts[kind] += count
    restricted = sum(c for _, (k, c, n) in table.items() if k == "F" and "(R)" in n)
    noncommercial = sum(c for _, (k, c, n) in table.items() if k == "F" and ("(N)" in n or "(U)" in n))
    # numbers that differ between the presets of a prototype
    reference = presets["angiovue_3mm"]

    def numbers(value) -> list:
        if isinstance(value, bool) or value is None or isinstance(value, str):
            return [value]
        if isinstance(value, (int, float)):
            return [float(value)]
        if isinstance(value, (tuple, list)):
            return [n for v in value for n in numbers(v)]
        if isinstance(value, dict):
            return [n for k in sorted(value) for n in numbers(value[k])]
        if is_dataclass(value):
            return [n for f in fields(value) for n in numbers(getattr(value, f.name))]
        return [repr(value)]

    differing = {}
    for name, values in presets.items():
        differing[name] = sum(1 for f in preset_fields if f != "name" for a, b in zip(numbers(reference[f]), numbers(values[f])) if a != b)
    numbers_per_preset = sum(len([n for n in numbers(reference[f]) if isinstance(n, float)]) for f in preset_fields)
    out = {
        "prototype": prototype,
        "preset_fields": len(preset_fields),
        "preset_fields_not_in_my_table": missing,
        "numbers_in_one_preset_by_introspection": numbers_per_preset,
        "numbers_by_class": dict(counts),
        "total_without_numerical_settings": sum(v for k, v in counts.items() if k != "C"),
        "fitted_on_sets_that_include_ROSE": restricted,
        "fitted_on_sets_that_include_OCTAGON_or_UT_FSOCTA": noncommercial,
        "numbers_that_differ_from_angiovue_3mm": differing,
        "table": {k: list(v) for k, v in table.items()},
    }
    path.write_text(json.dumps(out, indent=1, default=str))
    print(json.dumps({k: v for k, v in out.items() if k != "table"}, indent=1, default=str))


if __name__ == "__main__":
    main()
