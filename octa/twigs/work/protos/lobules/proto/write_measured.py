"""Gather the results of the measurement tools into measured.json and print the table of the design.

    python write_measured.py WORK_DIR NETWORKS_DIR UNITS_NETWORKS_DIR OUT.json

WORK_DIR holds what ../work/run_measures.sh wrote: m_SEED_m4.json (measure_graph.py on the 4 mm fields
of the eyes 6001 to 6008), m_units_6001_m4.json (the same on the unchanged prototype units of round 1),
trace_*.json (measure_trace.py), deep_*.json (measure_deep.py), same_6001.json (same_place.py).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

SEEDS = list(range(6001, 6009))
BEDS = ("superficial", "intermediate", "deep")
TARGET_LENGTH = {"superficial": 26.9, "intermediate": 23.6, "deep": 21.7}
TARGET_LOOP = {"superficial": 3954, "intermediate": 5424, "deep": 6867}


def load(path: Path) -> dict | None:
    return json.loads(path.read_text()) if path.exists() else None


def spread(values: list[float]) -> dict:
    v = np.array([x for x in values if x is not None], float)
    return {"mean": round(float(v.mean()), 4), "sd": round(float(v.std(ddof=1)), 4) if len(v) > 1 else None, "least": round(float(v.min()), 4), "most": round(float(v.max()), 4), "eyes": int(len(v))}


def graph_numbers(m: dict) -> dict:
    """The numbers of one network that the table uses, from a result of measure_graph.py."""
    w = m["at_2mm_nasal_1mm_window"]
    out: dict = {}
    for bed in BEDS:
        b = w[bed]
        out[f"length_{bed}"] = b["length_per_area_capillaries_under_10um_mm_per_mm2"]
        out[f"loop_{bed}"] = b["loop_area_wall_to_wall_mean_um2"]
        out[f"closedness_{bed}"] = b["closedness"]
        out[f"lumen_{bed}"] = b["lumen_um_mean"]
        out[f"lumen_sd_{bed}"] = b["lumen_um_sd"]
    out["closedness_superficial_with_drawn_vessels"] = w["superficial"]["closedness_with_drawn_vessels"]
    out["length_nerve_fibre_layer_bed"] = w["nerve fibre layer"]["length_per_area_capillaries_under_10um_mm_per_mm2"]
    j = m["between_junctions_at_2mm_nasal"]
    out["between_junctions_um_mean"] = j["length_um_mean"]
    out["between_junctions_um_median"] = j["length_um_median"]
    out["length_over_chord"] = j["length_over_chord_mean"]
    out["length_over_chord_field"] = m["between_junctions_field"]["length_over_chord_mean"]
    out["junctions_of_four_or_more"] = m["between_junctions_field"]["share_of_junctions_with_four_or_more_vessels"]
    out["blind_ends"] = m["between_junctions_field"]["blind_ends_of_the_model_in_the_field"]
    f = m.get("fovea")
    if f:
        out["zone_area_mm2"] = f["zone"].get("area_mm2")
        out["zone_measured_over_declared"] = f["declared_outline"].get("measured_over_declared_area")
        out["deepest_vessel_inside_outline_um"] = f["declared_outline"].get("deepest_vessel_inside_um")
        circles = f["zones_by_bed_largest_circle_um"]
        out["circle_superficial_um"] = circles.get("superficial (beds 0 and 1 with the drawn vessels)")
        out["circle_intermediate_um"] = circles.get("intermediate")
        out["circle_deep_um"] = circles.get("deep")
        bands = f["bands_from_the_outline"]
        out["band_45um_superficial"] = bands["0-45um"]["capillaries_superficial"]
        plateau = np.mean([bands[k]["capillaries_superficial"] + bands[k]["capillaries_intermediate"] for k in ("400-600um", "600-800um", "800-1000um")])
        out["first_200um_over_plateau_beds_1_and_2"] = float((bands["0-200um"]["capillaries_superficial"] + bands["0-200um"]["capillaries_intermediate"]) / plateau)
        out["ring_share_superficial"] = f["terminal_ring"]["share_by_bed"].get("superficial")
    fz = m.get("free_zone", {})
    wide = [row for name, row in fz.items() if name in ("arteries_20-30um", "arteries_30-45um", "arteries_45-70um") and isinstance(row, dict) and row.get("vessel_mm")]
    if wide:
        weight = np.array([row["vessel_mm"] for row in wide])
        out["free_zone_within_20um_over_plateau_arteries_20um_and_more"] = float(np.average([row["within_20um_of_the_wall_over_plateau"] for row in wide], weights=weight))
        out["free_zone_under_the_lumen_over_plateau_arteries_20um_and_more"] = float(np.average([row["under_the_lumen_over_plateau"] for row in wide], weights=weight))
        out["free_zone_width_um_half_plateau_arteries_20um_and_more"] = float(np.average([row["zone_width_um_half_plateau"] for row in wide], weights=weight))
    return out


def collecting_venules(prefix: Path) -> dict:
    """Collecting venules of the deep bed (role 5) per mm2 of the ring of 0.5 to 1.4 mm about the fovea, and their lumen."""
    nodes = pd.read_parquet(f"{prefix}_nodes.parquet")
    seg = pd.read_parquet(f"{prefix}_segments.parquet")
    meta = json.loads(Path(f"{prefix}.json").read_text())
    s = seg[seg["role"] == 5]
    x = 0.5 * (nodes["x"].reindex(s["a"]).to_numpy() + nodes["x"].reindex(s["b"]).to_numpy())
    y = 0.5 * (nodes["y"].reindex(s["a"]).to_numpy() + nodes["y"].reindex(s["b"]).to_numpy())
    r = np.hypot(x, y)
    ring = (r >= 0.5) & (r <= 1.4)
    units = s["unit"].to_numpy() if "unit" in s else np.arange(len(s))
    taken_out = meta.get("taken_out_mm", {})
    inside = taken_out.get("in_the_field_proper")
    out = {"per_mm2_of_the_ring_0p5_to_1p4_mm": float(len(np.unique(units[ring])) / (np.pi * (1.4**2 - 0.5**2))), "lumen_um_mean": float(2e3 * s["radius"][ring].mean()) if ring.any() else None,
           "taken_out_mm": taken_out}
    if inside:  # this round's prototype says what was taken out within the field proper, by what it was
        out["taken_out_share"] = float(inside["capillaries_of_the_three_beds"] / max(inside["kept"], 1e-9))
        out["arms_and_stems_cut_back_share"] = float(inside["ends_of_arms_and_stems"] / max(inside["kept"], 1e-9))
    elif taken_out:  # round 1 says it for the whole region that it built
        total = sum(v for k, v in taken_out.items() if k != "kept" and isinstance(v, (int, float)))
        out["taken_out_share"] = float(total / max(taken_out.get("kept", 0.0), 1e-9)) if taken_out.get("kept") else None
    return out


def verdict(value: float | None, low: float | None, high: float | None, slack: float = 0.5) -> str:
    """meets inside [low, high]; near within ``slack`` of the width of the band (or of the bound) outside it."""
    if value is None:
        return "not measured"
    low_ = -np.inf if low is None else low
    high_ = np.inf if high is None else high
    if low_ <= value <= high_:
        return "meets"
    width = (high_ - low_) if np.isfinite(high_ - low_) else abs(low_ if np.isfinite(low_) else high_) * 0.2
    return "near" if (low_ - slack * width <= value <= high_ + slack * width) else "misses"


if __name__ == "__main__":
    work, networks, units_dir, out_path = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
    per_eye = {}
    for seed in SEEDS:
        m = load(work / f"m_{seed}_m4.json")
        if m and "at_2mm_nasal_1mm_window" in m:
            per_eye[seed] = graph_numbers(m) | collecting_venules(networks / f"{seed}_fovea3mm")
    units_graph = load(work / "m_units_6001_m4.json")
    units = (graph_numbers(units_graph) if units_graph and "at_2mm_nasal_1mm_window" in units_graph else {})
    if (units_dir / "6001_fovea3mm.json").exists():
        units |= collecting_venules(units_dir / "6001_fovea3mm")
    keys = [k for k in next(iter(per_eye.values())) if isinstance(next(iter(per_eye.values()))[k], (int, float))]
    mine = {k: spread([per_eye[s].get(k) for s in per_eye]) for k in keys}
    eye1 = per_eye.get(6001, {})

    # quantity, target text, low, high, key
    rows = []
    for bed in BEDS:
        t = TARGET_LENGTH[bed]
        rows.append((f"capillary length per area, {bed} bed, 1 mm window at 2 mm nasal (mm/mm2)", f"{t} +- 12 % (Chan 2012)", 0.88 * t, 1.12 * t, f"length_{bed}"))
    for bed in BEDS:
        t = TARGET_LOOP[bed]
        rows.append((f"mean loop area wall to wall, {bed} bed (um2)", f"{t} +- 25 % (Chan 2012)", 0.75 * t, 1.25 * t, f"loop_{bed}"))
    rows.append(("closedness of the superficial bed with the drawn vessels", "at least 0.85", 0.85, None, "closedness_superficial_with_drawn_vessels"))
    rows.append(("closedness, intermediate bed", "at least 0.85", 0.85, None, "closedness_intermediate"))
    rows.append(("closedness, deep bed", "at least 0.85", 0.85, None, "closedness_deep"))
    rows.append(("capillary lumen, superficial bed, length-weighted mean (um)", "6.5 +- 0.4", 6.1, 6.9, "lumen_superficial"))
    rows.append(("capillary lumen, SD within the window, superficial bed (um)", "0.9 +- 0.3", 0.6, 1.2, "lumen_sd_superficial"))
    rows.append(("share of junctions with four or more vessels", "at most 0.10", None, 0.10, "junctions_of_four_or_more"))
    rows.append(("capillary length over chord between junctions (window)", "at least 1.10 (1.31 +- 0.40 on chosen segments)", 1.10, None, "length_over_chord"))
    rows.append(("capillary length between junctions, mean (um)", "40 to 230 (reported)", 40.0, 230.0, "between_junctions_um_mean"))
    rows.append(("blind ends of the model in the field", "0", None, 0.0, "blind_ends"))
    rows.append(("superficial capillary length in the 45 um band outside the outline (mm/mm2)", "28 to 37 (Tam 2010)", 28.0, 37.0, "band_45um_superficial"))
    rows.append(("beds 1 and 2: first 200 um outside the outline over the plateau", "0.78 +- 0.08 (Rosen 2019)", 0.70, 0.86, "first_200um_over_plateau_beds_1_and_2"))
    rows.append(("zone of the graph over the declared outline (area)", "about 1 (units: 0.995)", 0.9, 1.1, "zone_measured_over_declared"))
    rows.append(("deepest point of a vessel inside the declared outline (um)", "at most 3", None, 3.0, "deepest_vessel_inside_outline_um"))
    rows.append(("largest circle in the zone, superficial slab (um)", "515 +- 120 (Bonnin 2024)", 395.0, 635.0, "circle_superficial_um"))
    rows.append(("largest circle in the zone, intermediate bed (um)", "522 +- 120", 402.0, 642.0, "circle_intermediate_um"))
    rows.append(("largest circle in the zone, deep bed (um)", "740 +- 120", 620.0, 860.0, "circle_deep_um"))
    rows.append(("superficial capillaries within 20 um of the wall of arteries of 20 um and more, over the plateau", "about 0 (units 0.02 to 0.04)", None, 0.10, "free_zone_within_20um_over_plateau_arteries_20um_and_more"))
    rows.append(("superficial capillaries under the lumen of arteries of 20 um and more, over the plateau", "0", None, 0.03, "free_zone_under_the_lumen_over_plateau_arteries_20um_and_more"))
    rows.append(("collecting venules per mm2 of the ring 0.5 to 1.4 mm", "3 to 5 (3.5 to 4.3)", 3.0, 5.0, "per_mm2_of_the_ring_0p5_to_1p4_mm"))
    rows.append(("lumen of the collecting venules (um)", "15 to 21 (18.8 +- 4.0)", 15.0, 21.0, "lumen_um_mean"))
    rows.append(("capillary length taken out as blind or without a way to both trees, over the length kept (field proper)", "at most 0.005", None, 0.005, "taken_out_share"))
    rows.append(("ends of arms and stems beyond their last junction, cut back, over the length kept (field proper)", "reported", None, None, "arms_and_stems_cut_back_share"))

    table = []
    for quantity, target, low, high, key in rows:
        m_ = mine.get(key)
        table.append({"quantity": quantity, "target": target, "mine_mean_of_8_eyes": None if m_ is None else m_["mean"], "mine_sd": None if m_ is None else m_["sd"],
                      "mine_least_most": None if m_ is None else [m_["least"], m_["most"]], "mine_eye_6001": eye1.get(key), "units_round1_eye_6001": units.get(key),
                      "verdict": verdict(None if m_ is None else m_["mean"], low, high)})

    trace = {name: load(work / f"trace_{name}.json") for name in ("real", "mine", "units")}
    deep = {name: load(work / f"deep_{name}.json") for name in ("real", "mine", "units")}

    def beside(block: dict | None) -> dict | None:
        return None if block is None else {k: {"median": v["median"], "q25": v["q25"], "q75": v["q75"]} for k, v in block["beside_the_fovea"].items()} | {
            "regions": block["regions"] - block["regions_on_the_fovea"], "vessel_fraction_between_regions_sd_over_mean": block["vessel_fraction_between_regions_sd_over_mean"]}

    def deep_block(block: dict | None) -> dict | None:
        return None if block is None else {k: {"median": v["median"], "q25": v["q25"], "q75": v["q75"]} for k, v in block["summary"].items()}

    result = {
        "what": "Round 2, stance lobules: numbers of the prototype against targets, real tracings and real pictures, and the same numbers for the unchanged prototype units of round 1.",
        "eyes": list(per_eye),
        "how": {
            "anatomy_targets": "proto/measure_graph.py: the code of the anatomy judge of round 1 (design/judging/anatomy_code: netlib, m1_beds_2mm_nasal, m24_fovea, m6_free_zone) on 4 mm fields at (0.5, 0); mean over the eyes; units: its unchanged prototype, eye 6001",
            "verdict": "meets: the mean of the eyes is inside the tolerance; near: outside by less than half its width; misses: further",
            "tracings": "proto/measure_trace.py: the development part (regions 1 to 30 of 55; regions 31 to 55 are the project's test part and are not read) of the hand-traced regions of Giarratano et al. (Optovue superficial slab, 0.9 mm, 9.9 um/px, doi:10.7488/ds/2729) and drawings of the networks (drawn vessels, bed of the nerve fibre layer, superficial bed) on the same grid at the tracings' stroke width, five windows per eye; regions beside the fovea",
            "deep_slabs": "proto/measure_deep.py: 36 OCTAGON deep slabs (Topcon Triton, 3 mm) and the intermediate and deep bed of the networks (the cut that fits OCTAGON, coordinator's note of 07:30) through the copy of the instrument prototype export (preset triton_3mm, no motion lines)",
            "loss": "proto/see.py, LOSS and lose(): what was taken out of a copy of a network before a comparison with real pictures",
        },
        "table": table,
        "mine_by_eye": {str(seed): row for seed, row in per_eye.items()},
        "mine_spread_over_eyes": mine,
        "units_round1_eye_6001": units,
        "superficial_tracings_beside_the_fovea": {"real_giarratano": beside(trace["real"]),
                                                  "mine_every_capillary": beside(trace["mine"]["every_capillary"]) if trace["mine"] else None,
                                                  "mine_after_the_crude_loss": beside(trace["mine"]["after_the_crude_loss"]) if trace["mine"] else None,
                                                  "units_every_capillary": beside(trace["units"]["every_capillary"]) if trace["units"] else None,
                                                  "units_after_the_crude_loss": beside(trace["units"]["after_the_crude_loss"]) if trace["units"] else None},
        "deep_slab_pictures": {"real_octagon": deep_block(deep["real"]),
                               "mine_every_capillary": deep_block(deep["mine"]["every_capillary"]) if deep["mine"] else None,
                               "mine_after_the_crude_loss": deep_block(deep["mine"]["after_the_crude_loss"]) if deep["mine"] else None,
                               "units_every_capillary": deep_block(deep["units"]["every_capillary"]) if deep["units"] else None,
                               "units_after_the_crude_loss": deep_block(deep["units"]["after_the_crude_loss"]) if deep["units"] else None},
        "data_that_shaped_the_pattern": {
            "calibrated": "literature targets through the anatomy judge's code on the eyes 6001 to 6008 (Chan 2012, An 2020, Tam 2010, Rosen 2019, Bonnin 2024)",
            "set_by_looking": "OCTAGON, AROMA and An 2020 Fig 5 (in no test); Giarratano regions 1, 12, 23 (development part) and, once at 05:31, region 37 (test part); looked at again on regions 1, 12, 23, 28 at 08:14 with the same reading; no number was fitted to a tracing",
            "first_measured_on_all_55_regions": "the comparison of measure_trace.py at 07:12; no parameter and no choice between variants was set from it; measured again on regions 1 to 30 only at 08:09, and only those numbers are given here",
            "never_read": "ROSE (restricted), OCTA-500",
        },
        "same_place_in_two_fields": load(work / "same_6001.json"),
        "tissue_needed_round_the_field": load(work / "reach_6001.json"),
        "builds": load(networks / "builds.json"),
    }
    out_path.write_text(json.dumps(result, indent=1) + "\n")
    print(f"{'quantity':98s} {'target':34s} {'mine (8 eyes)':>22s} {'units r1':>9s}  verdict")
    for row in table:
        mean, sd = row["mine_mean_of_8_eyes"], row["mine_sd"]
        mine_text = "-" if mean is None else (f"{mean:.4g} +- {sd:.2g}" if sd is not None else f"{mean:.4g}")
        u = row["units_round1_eye_6001"]
        print(f"{row['quantity'][:98]:98s} {row['target'][:34]:34s} {mine_text:>22s} {('-' if u is None else format(u, '.4g')):>9s}  {row['verdict']}")
