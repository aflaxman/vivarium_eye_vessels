"""Round 3, judge A: the table of the report.

    python r3table.py        -> work/table3.json, work/table3.md

The 85 rows of the round 2 table as `collect.py` (unchanged) makes them from the measurements, with a column
for "combined" (work/table.json), each with this judge's reading of where combined stands against the target
of the row (inside the target / near / outside / no target; a reading per row, never added up), and the rows
of round 3 that the round 2 table does not have (section G: the third dimension, crossings between beds, the
removal), from work/third3.json, work/extra3.json, work/planes/, work/removal_share.json.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

J = Path(__file__).resolve().parent.parent
W = J / "work"
IN, NEAR, OUT, NONE = "inside the target", "near", "outside", "no target"

# row number of work/table.json -> (verdict for combined, the reading in a few words)
READ: dict[int, tuple[str, str]] = {
    0: (NONE, "one dense eye, not held against the target of the mean"),
    1: (NEAR, "superficial and deep inside; intermediate 12.7 % under (12 % allowed), 12.6 and 15.1 in the two sparse eyes; nerve fibre bed 14 % over (round 1's bed)"),
    2: (OUT, "by label of kind the intermediate bed is 20 % under"),
    3: (NONE, ""),
    4: (NONE, "no tolerance; the superficial bed has a hump at 500 to 600 um (31.4 against 25.7 at 1.0 to 1.4 mm), the intermediate one at 600 to 800 um"),
    5: (IN, "under the upper bounds; the intermediate bed follows the density of the eye twice as strongly as in sprouts"),
    6: (NONE, "the intermediate bed is three times as uneven over tiles of 0.3 mm as in sprouts (0.31 against 0.10)"),
    7: (IN, "SD of the deep bed at the upper edge"),
    8: (NONE, ""),
    9: (NONE, ""),
    10: (NEAR, "superficial and intermediate inside; deep 30 % over (25 % allowed)"),
    11: (NEAR, "by round 1's rule the intermediate loop is 28 % under"),
    12: (OUT, "for the intermediate bed these are its two planes and the steep capillaries between them seen in projection, not two vessels in one place; superficial with the drawn vessels 71 against 35 in sprouts (the bed now passes under drawn vessels; the cause was not looked at)"),
    13: (NONE, ""),
    14: (NONE, ""),
    15: (NEAR, "superficial with the drawn vessels and deep about 0.9; the intermediate bed 0.62 (0.23 to 0.94 by eye), which round 3 asked to be the least closed"),
    16: (OUT, "all three beds under 0.85, as in sprouts; the intermediate bed 0.44"),
    17: (IN, "means inside; the median of the intermediate bed is 36.5 um (pairs of junctions at the steep capillaries)"),
    18: (IN, ""),
    19: (NONE, "superficial 190 um: sprouts' 181 within the spread, not lobules' 228"),
    20: (IN, ""),
    21: (IN, ""),
    22: (NONE, ""),
    23: (NONE, ""),
    24: (NONE, ""),
    25: (NONE, "sprouts' radial order of the superficial bed (0.55) is gone"),
    26: (NEAR, "below 0.5 as asked, above what the designers read from tracings (0.30; 0.39 to 0.46)"),
    27: (IN, "sprouts' direction kept"),
    28: (NONE, "no capillary along the artery any more (sprouts 0.63 within 30 um)"),
    29: (IN, "weakly positive, as sprouts"),
    30: (NONE, ""),
    31: (IN, "units' outline, as in every design"),
    32: (IN, ""),
    33: (NEAR, "acircularity 1.097 at 10 um, 5 of 8 eyes under the tolerance of 1.10: the ring is the smooth outline itself"),
    34: (IN, ""),
    35: (NEAR, "intermediate 657 against 522 +- 120 (weigh lightly)"),
    36: (NONE, ""),
    37: (IN, ""),
    38: (IN, ""),
    39: (NONE, ""),
    40: (NONE, "the most even ring of all designs (SD of the lumen over its sides 0.43 um)"),
    41: (NONE, ""),
    42: (OUT, "0.65 and 0.52 in the first 60 um: vessels stand on the ring like spokes (lobules' fault; the task names it); 0.43 and 0.42 beyond"),
    43: (NONE, ""),
    44: (NEAR, "1.3 over the tolerance; 57 % of that length is the ring itself"),
    45: (NEAR, "0.02 over the tolerance, on the full side (sprouts 0.76)"),
    46: (IN, "the second number at the very top of its tolerance (55.1 of 55.2)"),
    47: (IN, ""),
    48: (NONE, ""),
    49: (IN, "above 0.5; lobules' level at the foot only (B9 asked for lobules' 0.69 / 0.65 / 0.62 / 0.62)"),
    50: (NONE, ""),
    51: (NONE, ""),
    52: (NONE, ""),
    53: (NEAR, "1.3 % of the inlets do not come from the intermediate bed (1 % allowed; sprouts 1.4 %)"),
    54: (NONE, ""),
    55: (IN, ""),
    56: (IN, ""),
    57: (NONE, "the intermediate bed 17 degrees (sprouts 9), below the superficial sheet's 22 in this ring"),
    58: (IN, ""),
    59: (IN, "inside the tolerance of 25 to 45, below the published 36 to 39; 28.5 / 31.8 / 33 in the 6 mm field"),
    60: (IN, ""),
    61: (IN, ""),
    62: (IN, ""),
    63: (IN, ""),
    64: (IN, ""),
    65: (IN, ""),
    66: (NEAR, "0.956 on the eight eyes (two under 0.95); 0.935 on the four unseen eyes (all under)"),
    67: (IN, ""),
    68: (IN, "inside round 3's allowance of 10 per field on the mean (eye 6002 has 13; unseen eyes 7, 8, 6, 9)"),
    69: (OUT, "as every design (round 1's nerve fibre bed and the drawn trees have most of it)"),
    70: (NEAR, ""),
    71: (NONE, ""),
    72: (OUT, "inherited from units in every design"),
    73: (IN, ""),
    74: (NEAR, "eye 6001; eight eyes in section 5"),
    75: (NEAR, "speed under the range, flow per capillary inside"),
    76: (OUT, ""),
    77: (OUT, ""),
    78: (IN, ""),
    79: (NONE, "reported: 64 mmHg needed where the tree has 46 (sprouts 58)"),
    80: (OUT, ""),
    81: (OUT, "the other reading of the roots does not make the flow even"),
    82: (OUT, "with one lumen everywhere the spread stays: it is the pattern and its places"),
    83: (NONE, ""),
    84: (NONE, ""),
}


def f(x, digits=3):
    if x is None:
        return "n/a"
    return f"{x:.{digits}g}"


def pm(d, digits=3):
    if not d:
        return "n/a"
    return f"{d['mean']:.{digits}g} ± {d['sd']:.2g}"


def rng(d, digits=3):
    if not d:
        return "n/a"
    return f"{d['mean']:.{digits}g} ({d['least']:.{digits}g} to {d['most']:.{digits}g})"


def main() -> None:
    table = json.loads((W / "table.json").read_text())
    third = json.loads((W / "third3.json").read_text())
    extra = json.loads((W / "extra3.json").read_text())
    removal = json.loads((W / "removal_share.json").read_text())
    rows: list[dict] = []
    for i, r in enumerate(table["rows"]):
        verdict, reading = READ[i]
        rows.append(dict(number=i + 1, section=r["section"], quantity=r["quantity"], target_or_real=r["target_or_real"], combined=r["cells"]["combined"], sprouts=r["cells"]["sprouts"], lobules=r["cells"]["lobules"],
                         fitted=r["cells"]["fitted"], units=r["cells"]["units"], verdict=verdict, reading=reading))
    G = "G. Round 3: the third dimension of each bed, crossings between beds, the removal (judge A's measures r3third.py and r3planes.py on the eight 3 mm fields of each design; units not run)"
    D = ("combined", "sprouts", "lobules", "fitted")
    far = "1.5 mm and more from the foveal centre (the slope no longer acts)"
    ring = "parafoveal ring 0.5 to 1.4 mm"
    nasal = "window of 1 x 1 mm at (2, 0)"

    def cells(make) -> dict:
        out = {}
        for d in D:
            try:
                out[d] = make(third[d], d)
            except Exception as error:
                out[d] = f"n/a ({type(error).__name__})"
        out["units"] = "not run"
        return out

    def add(quantity, target, make, verdict, reading=""):
        c = cells(make) if callable(make) else make
        rows.append(dict(number=len(rows) + 1, section=G, quantity=quantity, target_or_real=target, verdict=verdict, reading=reading, **c))

    c1 = "crossings_of_one_bed"
    add("Two capillaries of one bed that cross en face without a node in common, per mm2 of the field proper: superficial / intermediate / deep (at any depth)",
        "round 3 allows them for capillaries at different depths inside the thickness the layer model gives the bed (B2); a planar bed has none",
        lambda t, d: " / ".join(pm(t[c1][b]["cross_en_face_per_mm2"]) for b in ("superficial", "intermediate", "deep")), NONE,
        "the two planes of the intermediate bed cross about 690 times per 3 mm field")
    add("Of these, lumens that overlap, per 3 mm field, superficial / intermediate / deep: in depth at the crossing point (round 2's count); in space (least distance of the two pieces less the radii); walls nearer than 2 um in space without overlapping",
        "0: 'their lumens must then not overlap in depth' (round 3, B2); at most 10 per field for one bed at one depth",
        lambda t, d: " / ".join(f(t[c1][b]["lumens_overlap_in_depth_per_field (round 2's count)"]["mean"]) for b in ("superficial", "intermediate", "deep")) + "; " + " / ".join(f(t[c1][b]["lumens_overlap_in_space_per_field"]["mean"]) for b in ("superficial", "intermediate", "deep")) + "; " + " / ".join(f(t[c1][b]["walls_0_to_2um_apart_in_space_per_field"]["mean"]) for b in ("superficial", "intermediate", "deep")),
        NEAR, "of about 690 crossings of the two planes per field 1.4 overlap in depth, 2.1 in space, 8.1 more pass within 2 um")
    add("Intermediate bed: gap between the two walls in depth at a crossing of two of its capillaries, 5 % point and median (um); distance of the centres, median (um)",
        "above 0 (no overlap); the prototype states at least 13 um between the centres of its two planes",
        lambda t, d: f"{pm(t[c1]['intermediate']['gap_in_depth_um_5_percent_point'])}; {pm(t[c1]['intermediate']['gap_in_depth_um_median'])}; {pm(t[c1]['intermediate']['distance_of_centres_in_depth_um_median'])}",
        IN, "for the round 2 designs the few crossings of this bed are at one depth (negative gaps)")
    th = "inside_the_thickness"
    add("Is the intermediate bed inside the thickness the layer model gives it (z_gcl_ipl + 0.6 ipl to z_ipl_inl + 0.45 inl; specification 2.2)? 1.5 mm and more from the foveal centre: thickness allowed (um); share of its capillary length with the centre outside; with the lumen reaching outside; farthest a lumen reaches outside, above / below (um)",
        "inside (round 3, B2: 'inside the thickness the layer model gives the bed'); about 30 um",
        lambda t, d: f"{pm(t[th][far]['intermediate']['thickness_allowed_um'])}; {rng(t[th][far]['intermediate']['share_of_length_with_the_centre_outside'])}; {pm(t[th][far]['intermediate']['share_of_length_with_the_lumen_reaching_outside'])}; {f(t[th][far]['intermediate']['farthest_a_lumen_reaches_outside_um (above; below)'][0]['mean'])} / {f(t[th][far]['intermediate']['farthest_a_lumen_reaches_outside_um (above; below)'][1]['mean'])}",
        OUT, "the planes stand 6.5 to 14.5 um to either side of a sheet that is itself held inside the limits; they are not held inside again (field.depth_icp_plane)")
    t = third["combined"][th][nasal]["intermediate"]
    add("The same in the window at 2 mm nasal (eight 4 mm fields; combined only): share with the centre outside; with the lumen reaching outside; depth about z_ipl_inl at 1 / 5 / 25 / 50 / 75 / 95 / 99 % of the length (um)",
        "inside; units' sheet lies at z_ipl_inl + 1.5 +- 5 um",
        dict(combined=f"{rng(t['share_of_length_with_the_centre_outside'])}; {pm(t['share_of_length_with_the_lumen_reaching_outside'])}; " + " / ".join(f(v) for v in t["depth_quantiles_um (1, 5, 25, 50, 75, 95, 99 % of length; mean of the eyes)"]),
             sprouts="not built here (in its 3 mm fields beyond 1.5 mm: -9.8 / -6.5 / -1.9 / 1.5 / 4.9 / 9.5 / 12.8)", lobules="not built here", fitted="not built here", units="not run"), OUT, "")
    add("Share of the intermediate bed's capillary length on the far side of two slab borders of the specification's table for K1, 1.5 mm and more from the centre: above z_ipl_inl - 9 um (Optovue: in the superficial slab) / below z_ipl_inl + 15.6 um (Topcon: in the deep slab)",
        "no target (the specification reports the slab of the intermediate bed: deep complex of Optovue, superficial slab of Topcon)",
        lambda t, d: f"{rng(t[th][far]['intermediate']['share_above_z_ipl_inl_less_9um (Optovue: superficial slab)'])} / {rng(t[th][far]['intermediate']['share_below_z_ipl_inl_plus_15.6um (Topcon: deep slab)'])}",
        NONE, "a quarter of the bed now lies in the other slab of one preset and an eighth in the other slab of the second: for the instrument judge")
    c2 = "crossings_of_two_labels"
    add("Capillaries of two DIFFERENT beds that cross with their lumens through each other (round 2's rule), per 3 mm field: superficial against intermediate / intermediate against deep / superficial against deep; where the first two lie (sum of eight fields in rings 0-0.5 / 0.5-0.75 / 0.75-1 / 1-1.5 / beyond 1.5 mm from the centre)",
        "0 (two lumens in one place without a junction)",
        lambda t, d: " / ".join(rng(t[c2][p]["lumens_overlap_in_depth_per_field"]) for p in ("superficial x intermediate", "intermediate x deep", "superficial x deep")) + "; " + str(t[c2]["superficial x intermediate"]["in_depth_by_ring (0-0.5, 0.5-0.75, 0.75-1, 1-1.5, beyond; sum of the fields)"]) + " and " + str(t[c2]["intermediate x deep"]["in_depth_by_ring (0-0.5, 0.5-0.75, 0.75-1, 1-1.5, beyond; sum of the fields)"]),
        OUT, "new with the two planes: the lower plane meets the deep bed, 10.6 times per field, near the fovea and beyond 1 mm")
    add("A capillary of a bed against a vessel between beds, lumens through each other, per 3 mm field: superficial / intermediate / deep",
        "0 (specification H1 speaks of drawn vessels; the same holds here)",
        lambda t, d: " / ".join(f(t[c2][p]["lumens_overlap_in_depth_per_field"]["mean"]) for p in ("superficial x vessel between beds", "intermediate x vessel between beds", "deep x vessel between beds")),
        OUT, "88 per field against 64 in sprouts; the rise is in the intermediate bed (47 against 28.5)")
    fl = "fill"
    add("Inclination of the capillaries in the ring 0.5 to 1.4 mm, superficial / intermediate / deep: mean (degrees, round 2's number); share of the length steeper than 45 degrees; SD of depth about the local sheet (um)",
        "the intermediate bed the most three-dimensional (Chan 2012, An 2020; no number); the builder's first number for B10: the largest inclination of the three",
        lambda t, d: " / ".join(pm(t[fl][ring][b]["inclination_deg"]) for b in ("superficial", "intermediate", "deep")) + "; " + " / ".join(f(t[fl][ring][b]["share_steeper_than_45deg"]["mean"]) for b in ("superficial", "intermediate", "deep")) + "; " + " / ".join(f(t[fl][ring][b]["sd_of_depth_about_the_local_sheet_um"]["mean"]) for b in ("superficial", "intermediate", "deep")),
        NEAR, "17 degrees where it had 9; the superficial sheet has 22 in this ring because it dives along the foveal slope")
    t = third["combined"][fl][nasal]
    add("The same at 2 mm nasal, where the foveal slope no longer acts (eight 4 mm fields; combined only): mean inclination superficial / intermediate / deep (degrees)",
        "as above",
        dict(combined=" / ".join(pm(t[b]["inclination_deg"]) for b in ("superficial", "intermediate", "deep")), sprouts="not built here", lobules="not built here", fitted="not built here", units="not run"),
        NEAR, "there the intermediate bed is as inclined as the superficial one (16.6 against 16.0, inside the spread of 1.9)")
    planes = [json.loads(p.read_text()) for p in sorted((W / "planes").glob("combined_*_m4.json"))]
    key = "share_of_window_in_closed_loops (between centrelines)"
    both = [p["both together (round 2's number)"][key] for p in planes]
    above = [p["above the local middle alone"][key] for p in planes]
    below = [p["below alone"][key] for p in planes]
    add("Loops of the intermediate bed plane by plane at 2 mm nasal (combined only; r3planes.py with round 2's raster): share of the window in closed loops for both planes projected together (round 2's number) / the part above the local middle alone / the part below alone",
        "'few closed loops within the plane' (Chan 2012, An 2020, as the round 2 judge quotes them; no number); the builder's second number for B10: the smallest closed share of the three beds",
        dict(combined=f"{np.mean(both):.2f} ± {np.std(both, ddof=1):.2f} ({min(both):.2f} to {max(both):.2f}) / {np.mean(above):.3f} / {np.mean(below):.3f}", sprouts="one plane: 0.96 ± 0.04", lobules="one plane: 0.99 ± 0.01", fitted="one plane: 1.00", units="one plane: 0.97"),
        NONE, "each plane alone closes 1 % of the window; what the projection shows as loops is closed by vessels that pass over each other; the number swings with the density of the eye")
    shares = [100 * v["share"] for v in removal.values()]
    box = [100 * v["box_share"] for v in removal.values()]
    add("Length taken out as vessels on no way from an artery to a vein, over the length that is not drawn (combined: twelve 3 mm fields; the others: what the judge still finds in the field proper): of what is saved / of the built box",
        "0; at most 0.5 % (specification H3, for small parts and parts without a way together)",
        dict(combined=f"{np.mean(shares):.2f} % ({min(shares):.2f} to {max(shares):.2f}) / {np.mean(box):.1f} % ({min(box):.1f} to {max(box):.1f})", sprouts="not removed: 0.38 % of the length still there", lobules="not removed: 0.02 % still there",
             fitted="removed by its own rule (share not recorded): 0.004 % still there", units="not removed: 0.19 % still there"),
        OUT, "the growth makes twice as much dead length as the specification allows to be taken out; the intermediate bed loses most (5 to 7 % of its length in the built box)")
    e = extra["combined"]
    add("Superficial bed in its largest connected part, eye by eye: 6001 to 6008; unseen 6101 to 6104",
        "at least 0.95 (specification H5)",
        dict(combined=" / ".join(f"{v:.3f}" for v in e["largest_part"]["superficial"]["by_eye"]) + "; " + " / ".join(f"{v:.3f}" for v in e["largest_part_unseen"]["superficial"]["by_eye"]),
             sprouts=" / ".join(f"{v:.2f}" for v in extra["sprouts"]["largest_part"]["superficial"]["by_eye"]) + "; " + " / ".join(f"{v:.2f}" for v in extra["sprouts"]["largest_part_unseen"]["superficial"]["by_eye"]),
             lobules=" / ".join(f"{v:.2f}" for v in extra["lobules"]["largest_part"]["superficial"]["by_eye"]) + "; " + " / ".join(f"{v:.2f}" for v in extra["lobules"]["largest_part_unseen"]["superficial"]["by_eye"]),
             fitted=" / ".join(f"{v:.2f}" for v in extra["fitted"]["largest_part"]["superficial"]["by_eye"]) + "; " + " / ".join(f"{v:.2f}" for v in extra["fitted"]["largest_part_unseen"]["superficial"]["by_eye"]),
             units=" / ".join(f"{v:.2f}" for v in extra["units"]["largest_part"]["superficial"]["by_eye"])),
        NEAR, "6 of 12 eyes under 0.95, none under 0.92")
    add("Intermediate bed at 2 mm nasal, eye by eye (mm/mm2, eyes 6001 to 6008; the density trait of the eyes is 1.16, 1.08, 1.05, 0.97, 0.97, 0.85, 0.90, 1.05)",
        "23.6 ± 12 % for the mean of eight eyes",
        {d: " / ".join(f"{v:.1f}" for v in extra[d]["nasal_length_by_calibre"]["intermediate"]["by_eye"]) for d in ("combined", "sprouts", "lobules", "fitted", "units")},
        NEAR, "from 27.3 down to 12.6 where sprouts runs from 26.8 to 21.1: two half-dense planes do not fill in sparse eyes")
    # ---- flow over the eight eyes of combined (the round 2 designs were solved for eye 6001 only)
    flow = json.loads((W / "flow3.json").read_text())
    eyes = [v for k, v in flow.items() if k.isdigit()]
    H = "H. Flow over the eight eyes of combined (the judge's solve, case A), beside eye 6001 of the round 2 designs"

    def stat(key, i=None, digits=3):
        v = [e[key] if i is None else e[key][i] for e in eyes]
        return f"{np.mean(v):.{digits}g} ± {np.std(v, ddof=1):.2g} ({min(v):.{digits}g} to {max(v):.{digits}g})"

    def r2(key, i=None, digits=3):
        return {d: "eye 6001: " + f"{(flow[f'{d} 6001 (round 2)'][key] if i is None else flow[f'{d} 6001 (round 2)'][key][i]):.{digits}g}" for d in ("sprouts", "lobules", "fitted", "units")}

    def three(key, digits=3):
        return {d: "eye 6001: " + " / ".join(f"{x:.{digits}g}" for x in flow[f"{d} 6001 (round 2)"][key]) for d in ("sprouts", "lobules", "fitted", "units")}

    def addh(quantity, target, combined, others, verdict, reading=""):
        rows.append(dict(number=len(rows) + 1, section=H, quantity=quantity, target_or_real=target, combined=combined, verdict=verdict, reading=reading, **others))

    addh("F3: red-cell speed within 0.75 mm of the fovea, mean per vessel (mm/s), mean ± SD of eight eyes (least to most)", "1.0 to 1.6 (specification F3)", stat("F3_speed_within_0.75mm_mean_mm_s"), r2("F3_speed_within_0.75mm_mean_mm_s"), NEAR, "two of eight eyes inside (1.28, 1.01), three just under (0.88 to 0.96), three under 0.7")
    addh("F3: flow per capillary within 0.75 mm (pL/s)", "19.9 ± 25 % (14.9 to 24.9)", stat("F3_flow_per_capillary_pl_s"), r2("F3_flow_per_capillary_pl_s"), IN, "inside on the mean; three eyes at 10.6 to 11.3")
    addh("F4: SD over mean of the speed per vessel, superficial / intermediate / deep", "at most 0.90 / 0.90 / 0.95", " / ".join(stat("F4_sd_over_mean_by_bed", i) for i in range(3)), three("F4_sd_over_mean_by_bed"), OUT, "in no eye and no bed")
    addh("F5: share of the length of a bed below a tenth of its mean speed, superficial / intermediate / deep", "at most 0.06", " / ".join(stat("F5_share_below_a_tenth_by_bed", i) for i in range(3)), three("F5_share_below_a_tenth_by_bed"), OUT, "in no eye and no bed")
    addh("F6: speed in the deep bed over that in the two beds above", "0.7 ± 0.15", stat("F6_deep_over_upper"), r2("F6_deep_over_upper"), IN, "one eye at 0.50")
    addh("F7: pressure the solve needs at the arterial roots, weighted by inflow (mmHg); the pressure of the tree there; the highest single root", "reported (order of 5 to 15 mmHg from arteriole to venule; no measurement in man)",
         f"{stat('F7_pressure_needed_mmhg_mean')}; {stat('F7_tree_pressure_there_mmhg')}; {stat('F7_highest_root_mmhg')}",
         {d: f"eye 6001: {flow[f'{d} 6001 (round 2)']['F7_pressure_needed_mmhg_mean']:.3g}; {flow[f'{d} 6001 (round 2)']['F7_tree_pressure_there_mmhg']:.3g}; {flow[f'{d} 6001 (round 2)']['F7_highest_root_mmhg']:.3g}" for d in ("sprouts", "lobules", "fitted", "units")},
         NONE, "eye 6001 of combined: 64 where sprouts needs 58.4")
    addh("F8: share of the venous roots that give blood to the beds", "at most 0.01", stat("F8_venous_roots_that_give_blood"), r2("F8_venous_roots_that_give_blood"), OUT, "")
    out = dict(designs=["combined", "sprouts", "lobules", "fitted", "units"], rows=rows, what="rows 1 to 85: collect.py (round 2 judge, unchanged) with a column for combined; rows from 86: judge A's own measures; verdict and reading are for combined")
    (W / "table3.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    lines: list[str] = []
    section = None
    for r in rows:
        if r["section"] != section:
            section = r["section"]
            lines += ["", f"### {section}", "", "| # | Quantity | Target or real value (source) | combined | sprouts | lobules | fitted | combined against the target |", "|---|---|---|---|---|---|---|---|"]
        reading = r["verdict"] + (f": {r['reading']}" if r["reading"] else "")
        lines.append("| " + " | ".join([str(r["number"]), r["quantity"], r["target_or_real"], str(r["combined"]), str(r["sprouts"]), str(r["lobules"]), str(r["fitted"]), reading]) + " |")
    (W / "table3.md").write_text("\n".join(lines) + "\n")
    print(len(rows), "rows written (no count of readings is made: the rows are not of one weight)")


if __name__ == "__main__":
    main()
