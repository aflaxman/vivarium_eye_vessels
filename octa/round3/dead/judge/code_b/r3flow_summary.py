"""Round 3, judge A: the rows F3 to F8 of the specification for every eye of "combined" that was solved
(flow_solve.py, the round 2 judge's, unchanged), by the keys that collect.py reads for the table.

    python r3flow_summary.py        -> work/flow3.json, and a table on the screen
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

J = Path(__file__).resolve().parent.parent
A = "A: the specification (inflow given at every arterial root; lumens as saved)"
B = "B: as A, but the roots of one thin part of the arterial tree (under 20 um) share one pressure"
C = "C: as A, every vessel that is not drawn 6.5 um wide (the pattern alone)"
R, F, T3 = "ring 0.5 to 1.4 mm", "within 0.75 mm of the fovea", "three beds of the inner retina"
BEDS3 = ("superficial", "intermediate", "deep")


def g(x, *keys):
    for k in keys:
        if not isinstance(x, dict):
            return None
        x = x.get(k)
    return x


def one(flow: dict) -> dict:
    a = flow["cases"][A]
    cap = a["capillaries"]
    out = {
        "not_solved_share_of_length": g(a, "not_solved", "share_of_the_length_not_drawn_in_the_field_proper"),
        "arterial_roots_in_parts_without_a_venous_root": g(a, "not_solved", "arterial_roots_in_such_parts"),
        "F3_speed_within_0.75mm_mean_mm_s": g(cap, F, T3, "red_cell_speed_mm_s (per vessel)", "mean"),
        "F3_speed_within_0.75mm_median_mm_s": g(cap, F, T3, "red_cell_speed_mm_s (per vessel)", "median"),
        "F3_flow_per_capillary_pl_s": g(cap, F, T3, "flow_pl_s (per vessel)", "mean"),
        "ring_speed_mean_mm_s": g(cap, R, T3, "red_cell_speed_mm_s (per vessel)", "mean"),
        "ring_speed_median_mm_s": g(cap, R, T3, "red_cell_speed_mm_s (per vessel)", "median"),
        "F4_sd_over_mean_by_bed": [g(cap, R, b, "sd_over_mean_of_speed_per_vessel") for b in BEDS3],
        "F5_share_below_a_tenth_by_bed": [g(cap, R, b, "share_of_length_below_a_tenth_of_the_mean_speed") for b in BEDS3],
        "share_of_length_below_0.1_mm_s": g(cap, R, T3, "share_of_length_with_red_cells_below_0.1_mm_s"),
        "F6_deep_over_upper": g(cap, R, "speed_in_the_deep_bed_over_that_in_the_two_beds_above (means by length)"),
        "F7_pressure_needed_mmhg_mean": g(a, "arterial_roots", "solved_pressure_mmhg (weighted by inflow)", "mean"),
        "F7_pressure_needed_mmhg_median": g(a, "arterial_roots", "solved_pressure_mmhg (weighted by inflow)", "median"),
        "F7_pressure_needed_mmhg_p95": g(a, "arterial_roots", "solved_pressure_mmhg (weighted by inflow)", "p95"),
        "F7_highest_root_mmhg": g(a, "arterial_roots", "highest_solved_pressure_mmhg"),
        "F7_tree_pressure_there_mmhg": g(a, "arterial_roots", "tree_pressure_there_mmhg (weighted by inflow)", "mean"),
        "F7_share_of_roots_below_the_solved_pressure": g(a, "arterial_roots", "share_of_roots_whose_tree_pressure_lies_below_the_solved_one"),
        "F7_from_arterial_to_venous_roots_mmhg (solved above the nearest venous root, mean)": g(a, "arterial_roots", "solved_pressure_above_the_nearest_venous_root_mmhg (weighted by inflow)", "mean"),
        "what_the_trees_leave_there_mmhg": g(a, "arterial_roots", "what_the_trees_leave_there_mmhg: tree pressure less the nearest venous root (weighted by inflow)", "mean"),
        "F8_venous_roots_that_give_blood": g(a, "venous_roots", "share_that_give_blood_to_the_bed"),
        "roots_per_mm2 (arterial, venous)": [g(flow, "roots", "arterial_per_mm2_of_what_is_saved"), g(flow, "roots", "venous_per_mm2_of_what_is_saved")],
        "E3_deep_bed_inflow_shares (capillary, artery, vein between beds; straight from a drawn artery)": [g(a, "deep_bed", k) for k in ("inflow_share_through_vessels_between_beds_labelled_capillary", "inflow_share_through_vessels_between_beds_labelled_artery", "inflow_share_through_vessels_between_beds_labelled_vein", "inflow_share_straight_from_a_drawn_artery")],
        "case_B (ring, three beds): mean speed, SD over mean, share below a tenth; pressure needed": [g(flow["cases"].get(B), "capillaries", R, T3, "red_cell_speed_mm_s (per vessel)", "mean"), g(flow["cases"].get(B), "capillaries", R, T3, "sd_over_mean_of_speed_per_vessel"), g(flow["cases"].get(B), "capillaries", R, T3, "share_of_length_below_a_tenth_of_the_mean_speed"), g(flow["cases"].get(B), "arterial_roots", "solved_pressure_mmhg (weighted by inflow)", "mean")],
        "case_C (ring, three beds): mean speed, SD over mean, share below a tenth": [g(flow["cases"].get(C), "capillaries", R, T3, "red_cell_speed_mm_s (per vessel)", "mean"), g(flow["cases"].get(C), "capillaries", R, T3, "sd_over_mean_of_speed_per_vessel"), g(flow["cases"].get(C), "capillaries", R, T3, "share_of_length_below_a_tenth_of_the_mean_speed")],
    }
    return out


def main() -> None:
    out: dict = {}
    for path in sorted((J / "work" / "flow").glob("combined_*_fovea3.json")):
        seed = path.name.split("_")[1]
        out[seed] = one(json.loads(path.read_text()))
    for design in ("sprouts", "lobules", "fitted", "units"):
        path = J / "work" / "flow" / f"{design}_6001_fovea3.json"
        if path.exists():
            out[f"{design} 6001 (round 2)"] = one(json.loads(path.read_text()))
    (J / "work" / "flow3.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    f = lambda v, d=2: "n/a" if v is None else f"{v:.{d}f}"  # noqa: E731
    print("eye | F3 speed mean (median) mm/s; pL/s | ring mean | F4 SD/mean | F5 below a tenth | F6 | F7 needed (median, p95; highest) beside tree; share below | F8 | roots/mm2")
    for k, v in out.items():
        print(k, "|", f(v["F3_speed_within_0.75mm_mean_mm_s"]), f"({f(v['F3_speed_within_0.75mm_median_mm_s'])});", f(v["F3_flow_per_capillary_pl_s"], 1), "|", f(v["ring_speed_mean_mm_s"]), "|", " / ".join(f(x) for x in v["F4_sd_over_mean_by_bed"]), "|",
              " / ".join(f(x, 3) for x in v["F5_share_below_a_tenth_by_bed"]), "|", f(v["F6_deep_over_upper"]), "|", f(v["F7_pressure_needed_mmhg_mean"], 1), f"({f(v['F7_pressure_needed_mmhg_median'], 1)}, {f(v['F7_pressure_needed_mmhg_p95'], 1)}; {f(v['F7_highest_root_mmhg'], 0)})", "beside", f(v["F7_tree_pressure_there_mmhg"], 1), ";", f(v["F7_share_of_roots_below_the_solved_pressure"]), "|", f(v["F8_venous_roots_that_give_blood"], 3), "|", v["roots_per_mm2 (arterial, venous)"])
    eyes = [v for k, v in out.items() if k.isdigit()]
    if len(eyes) > 1:
        def ms(key, i=None):
            vals = [e[key] if i is None else e[key][i] for e in eyes]
            vals = [x for x in vals if x is not None]
            return f"{np.mean(vals):.3g} +- {np.std(vals, ddof=1):.2g} ({min(vals):.3g} to {max(vals):.3g})"
        print(f"combined, {len(eyes)} eyes:", "F3 speed", ms("F3_speed_within_0.75mm_mean_mm_s"), "| pL/s", ms("F3_flow_per_capillary_pl_s"), "| F4", " / ".join(ms("F4_sd_over_mean_by_bed", i) for i in range(3)), "| F5", " / ".join(ms("F5_share_below_a_tenth_by_bed", i) for i in range(3)), "| F6", ms("F6_deep_over_upper"), "| F7", ms("F7_pressure_needed_mmhg_mean"), "tree", ms("F7_tree_pressure_there_mmhg"), "highest", ms("F7_highest_root_mmhg"), "| F8", ms("F8_venous_roots_that_give_blood"))


if __name__ == "__main__":
    main()
