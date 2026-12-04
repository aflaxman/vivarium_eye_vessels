"""out/presets_fitted.json: per device the fitted numbers of every candidate form with their intervals, from
the fit files, and the notes that belong beside them (on which data, what is open, what must not be claimed).

    run.sh presets.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fitlib as fl  # noqa: E402

DEVICES = {
    "angiovue_3mm": {"exports": ["rose1", "giarratano"], "preset_smooth_px": 0.5, "start_pairs": 1,
                     "fitted_on": "ROSE-1 training folder, 10 of its 20 fit scans, the tracer's layouts with lumens from ridge widths (restricted: numbers only); Giarratano regions 1 to 21, hand tracings with lumens from ridge widths",
                     "checked_on": "Giarratano regions 22 to 30; ROSE-1 training scans 03, 06, ..., 30"},
    "triton_3mm": {"exports": ["octagon"], "preset_smooth_px": 0.55, "start_pairs": 3,
                   "fitted_on": "OCTAGON healthy eyes, 10 of the 24 fit eyes, the tracer's layouts with lumens from ridge widths",
                   "checked_on": "OCTAGON, the 12 check eyes (subject 3 of each age group)"},
    "plex_3mm": {"exports": ["aroma"], "preset_smooth_px": 0.58, "start_pairs": 3,
                 "fitted_on": "AROMA scans graded Good, 6 of the 73 fit scans, the tracer's layouts with lumens from ridge widths (a curve made here for the PLEX preset)",
                 "checked_on": "AROMA, 6 of the 36 check scans"},
}
FITS = {"declared": "real", "limit_held": "real_l8", "variant_edge_out_smoothing_at_preset": "real_noedge"}
NAMES = {"cv": "speckle_cv", "B": "overlap_b", "depth": "speckle_depth_um", "smooth": "smooth_px_added_to_the_preset", "lmax": "looks_max", "wcap": "tail_weight_under_a_capillary", "twide": "factor_on_the_tail_weight_of_wide_vessels", "pairs": "speckle_pairs"}
FORMS = {"W-D17": "law I2 (mean of P Weibull variates), looks D17, limit looks_max", "W-I1": "law I2, looks I1, limit looks_max",
         "W-light": "law I2, looks by the band's stretch law, no limit, tail down the slab", "LN-D17": "log-normal law (D4), looks D17, limit 8: the specification as it stands, for reference"}


def numbers(rep: dict) -> dict:
    out = {}
    for key, value in rep["theta"].items():
        entry = {"value": round(float(value), 4)}
        if key in rep.get("interval", {}):
            entry["interval_95"] = [round(float(v), 4) for v in rep["interval"][key]]
            entry["share_of_bootstrap_minima_on_the_edge_of_the_box"] = round(float(rep.get("at_the_box", {}).get(key, 0.0)), 2)
        out[NAMES.get(key, key)] = entry
    for key, value in rep.get("fixed", {}).items():
        name = NAMES.get("B" if key == "lnb" else key, key)
        if name not in out:
            out[name] = {"held_at": float(value)}
    out["least_cost"] = round(float(rep["cost"]), 3)
    if rep.get("cost_by_pairs"):
        out["least_cost_at_pairs_1_2_3"] = [round(float(rep["cost_by_pairs"][p]), 2) for p in ("1", "2", "3")]
    out["misses_in_sd_between_real_pictures"] = rep["misses_in_sd"]
    return out


def main() -> None:
    notes = json.loads((fl.FIT / "code" / "presets_notes.json").read_text())
    out = {"what": "Stage 2 of the experiment 'real layouts through the instrument': fitted numbers of the candidate forms per device, with 95 % bootstrap intervals over pictures. Read fit_answer.md beside it.",
           "cost": "sum over the statistics of (mean over pictures of rendered - real, over the SD between real fit pictures)^2; scans: ridge_over_V, ridge_beading_cv, wide_grain_cv, wide_edge_um, V_over_W; regions: ridge_over_W, ridge_beading_cv; no weights",
           "fits": {"declared": "every number free, the cost as written down before the fit", "limit_held": "looks_max held at 8 (not returned in planted cases); under the light's form the tail of wide vessels as the raw volume has it",
                    "variant_edge_out_smoothing_at_preset": "decided AFTER the first fit: wide_edge_um out of the cost, smooth_px at the preset's, looks_max 8; to be read beside the declared fit, not in its place"},
           "forms": FORMS, "general": notes["general"], "devices": {}}
    for device, info in DEVICES.items():
        entry = dict(info)
        entry["fits"] = {}
        for label, tag in FITS.items():
            path = fl.OUT / f"fit__{device}__{tag}.json"
            if path.exists():
                fits = json.loads(path.read_text())
                entry["fits"][label] = {form: numbers(rep) for form, rep in fits["forms"].items()}
        entry.update(notes["devices"].get(device, {}))
        out["devices"][device] = entry
    (fl.OUT / "presets_fitted.json").write_text(json.dumps(out, indent=1) + "\n")
    print(fl.OUT / "presets_fitted.json")


if __name__ == "__main__":
    main()
