"""Judge B: the tables of the report from the measurement files (nothing is added up over rows).

    python bb_report_tables.py   -> work/report_table.md, work/report_table.json

Rows 0 to 84: the round 2 table as collect.py (unchanged) makes it, with the refined combined prototype (v2) beside
its first version as judge A measured it (anatomy_a/work/table.json), sprouts, lobules, fitted and the target. Rows
G: round 3's rows on the third dimension (r3third.py, r3planes.py of judge A, run here on v2; the other designs'
cells are judge A's, by the same code). Rows H: flow over the eight eyes (flow_solve.py, case A).
"""
import json
from pathlib import Path

import numpy as np

J = Path(__file__).resolve().parent.parent
W, A = J / "work", J.parent / "anatomy_a" / "work"
IN, NEAR, OUT, NONE = "inside the target", "near", "outside", "no target"
READ = {
    1: (IN, "+2 %, +7 %, +10 % of the three targets; nerve fibre bed at its target (v1 14 % over)"),
    2: (IN, ""), 3: (NONE, "the intermediate bed is now longer than the superficial one in the ring (1.03 of it; published 0.88)"),
    4: (NONE, "superficial bed flat from 400 um out (v1's hump is gone); the intermediate bed begins earlier (13.5 at 300 to 400 um; v1 6.1)"),
    5: (IN, ""), 6: (NONE, "superficial bed more uneven over tiles than sprouts' (0.32 against 0.24); the intermediate bed even again (0.089; v1 0.31)"),
    7: (IN, "SD of the deep bed at the upper edge (1.2)"), 10: (NEAR, "superficial 20 % under and deep 21 % over (25 % allowed); intermediate 38 % over: outside"),
    11: (NEAR, "by round 1's rule the intermediate loop is 14 % over, the superficial 8 % under"),
    12: (OUT, "superficial with the drawn vessels 71 per mm2 where sprouts has 35 (left from v1: the bed passes under drawn vessels); intermediate back to 8"),
    15: (NEAR, "the intermediate bed is a closed net again in projection (0.96); each of its two levels alone closes 0.002 of the window"),
    16: (OUT, "all three under 0.85, as in sprouts"), 17: (IN, ""), 18: (IN, ""), 19: (NONE, "193 um: sprouts' 181 within the spread, not lobules' 228"),
    20: (IN, ""), 21: (IN, ""), 26: (NEAR, "below 0.5 as asked"), 27: (IN, "sprouts' direction kept (0.66)"), 28: (NONE, "no capillary along the artery"),
    29: (IN, "weakly positive, sprouts' number"), 31: (IN, "units' outline"), 32: (IN, ""), 33: (NEAR, "1.097 at 10 um against a tolerance from 1.10: the ring is the smooth outline"),
    34: (IN, ""), 35: (IN, "intermediate 590 against 522 +- 120"), 37: (IN, ""), 39: (NONE, "fewer and longer sides than v1 (19 of 119 um; v1 27 of 80 um)"),
    40: (NONE, "5.3 vessels leave the ring per mm (v1 10.4, sprouts 8.3); the ring's lumen is the most even of all designs (SD 0.34 um)"),
    42: (IN, "no spokes and no second ring by these bands (v1 0.65 / 0.52)"), 43: (NONE, "loops behind the ring twice as large as in v1 and in sprouts (11,500 um2)"),
    44: (IN, "v1 38.3"), 45: (NEAR, "0.89 where 0.70 to 0.86 is asked: the edge is still too full"), 46: (IN, "two eyes with large zones have 20"),
    47: (IN, ""), 49: (IN, "at lobules' level from 50 um out (0.64 / 0.63 / 0.62 against 0.65 / 0.62 / 0.62)"), 53: (NONE, ""), 55: (NONE, "1.03 in the ring where 0.88 is published"),
    56: (IN, ""), 57: (NEAR, "the intermediate bed is steeper than in round 2 (17 against 7 to 9 degrees) but not the steepest: the superficial bed has 22"),
    59: (IN, "inside 25 to 45, under the published 36 to 39"), 60: (IN, ""), 61: (IN, ""), 62: (IN, ""), 63: (IN, ""), 64: (IN, ""), 65: (IN, ""),
    66: (NEAR, "0.948 on the eight eyes (v1 0.956); eight other eyes 0.938 (0.902 to 0.976)"), 67: (IN, ""), 68: (IN, "0 to 10 per eye; 12 in the unseen eye 6102"),
    69: (NONE, ""), 72: (OUT, "units', in every design"), 73: (IN, ""), 74: (NEAR, "eye 6001"), 75: (NEAR, "eye 6001"), 76: (OUT, "eye 6001"), 77: (OUT, "eye 6001"),
    78: (IN, "eye 6001"), 79: (NONE, "eye 6001"), 80: (OUT, "eye 6001"),
}


def ms(values, digits=3):
    v = np.array([x for x in values if x is not None], dtype=float)
    return f"{v.mean():.{digits}g} ± {v.std(ddof=1):.2g} ({v.min():.{digits}g} to {v.max():.{digits}g})"


table = json.loads((W / "table.json").read_text())
v1 = {r["quantity"]: r["cells"].get("combined") for r in json.loads((A / "table.json").read_text())["rows"]}
a3 = {r["number"]: r for r in json.loads((A / "table3.json").read_text())["rows"]}
rows = []
for n, r in enumerate(table["rows"]):
    verdict, reading = READ.get(n, (NONE if r["target_or_real"].lower().startswith(("no ", "not ")) else "", ""))
    rows.append({"number": n, "section": r["section"], "quantity": r["quantity"], "target_or_real": r["target_or_real"], "combined": r["cells"].get("combined"), "combined_v1_by_judge_A": v1.get(r["quantity"]),
                 "sprouts": r["cells"].get("sprouts"), "lobules": r["cells"].get("lobules"), "fitted": r["cells"].get("fitted"), "units": r["cells"].get("units"), "verdict": verdict, "reading": reading})

# ---- G: the third dimension and what else round 3 asks
t3 = json.loads((W / "third3.json").read_text())["combined"]
c1, c2, ins, fill = t3["crossings_of_one_bed"], t3["crossings_of_two_labels"], t3["inside_the_thickness"], t3["fill"]
FAR = [k for k in ins if k.startswith("1.5 mm")][0]
RING = [k for k in ins if k.startswith("parafoveal")][0]
NAS = [k for k in ins if k.startswith("window")][0]
m = lambda d, digits=3: f"{d['mean']:.{digits}g}"
rng = lambda d, digits=3: f"{d['mean']:.{digits}g} ({d['least']:.{digits}g} to {d['most']:.{digits}g})"
planes = [json.loads(p.read_text()) for p in sorted((W / "planes").glob("combined_*_m4.json"))]
pk = "share_of_window_in_closed_loops (between centrelines)"
both = [p["both together (round 2's number)"][pk] for p in planes]
up = [p["above the local middle alone"][pk] for p in planes]
dn = [p["below alone"][pk] for p in planes]
rules = json.loads((W / "rules_b.json").read_text())
rem = rules["removal_record"]["share_taken_out_of_what_is_saved"]
extra = (W / "extra.out").read_text()
G = [
    (86, "Two capillaries of one bed that cross en face without a node in common, per mm2 of the field proper: superficial / intermediate / deep (at any depth)", "allowed at different depths inside the bed's thickness (round 3, B2)",
     f"{m(c1['superficial']['cross_en_face_per_mm2'])} / {m(c1['intermediate']['cross_en_face_per_mm2'])} / {m(c1['deep']['cross_en_face_per_mm2'])}", NONE, "one net again: the intermediate bed no longer crosses itself (v1 77 per mm2)"),
    (87, "Of these, lumens that overlap, per 3 mm field, superficial / intermediate / deep: in depth at the crossing point (round 2's count); in space; walls within 2 um in space", "0; round 3 allows 10 per field in all (B2)",
     " / ".join(m(c1[b]["lumens_overlap_in_depth_per_field (round 2's count)"]) for b in ("superficial", "intermediate", "deep")) + "; " + " / ".join(m(c1[b]["lumens_overlap_in_space_per_field"]) for b in ("superficial", "intermediate", "deep")) + "; " + " / ".join(m(c1[b]["walls_0_to_2um_apart_in_space_per_field"]) for b in ("superficial", "intermediate", "deep")), IN, "4.5 per field on the mean of the eight eyes"),
    (89, "Is the intermediate bed inside the thickness the layer model gives it (z_gcl_ipl + 0.6 ipl to z_ipl_inl + 0.45 inl)? 1.5 mm and more from the centre: thickness allowed (um); share of its length with the centre outside; with the lumen reaching outside; farthest above / below (um)", "inside (specification 2.2; round 3, B2)",
     f"{m(ins[FAR]['intermediate']['thickness_allowed_um'])}; {rng(ins[FAR]['intermediate']['share_of_length_with_the_centre_outside'])}; {rng(ins[FAR]['intermediate']['share_of_length_with_the_lumen_reaching_outside'])}; {ins[FAR]['intermediate']['farthest_a_lumen_reaches_outside_um (above; below)'][0]['most']} / {ins[FAR]['intermediate']['farthest_a_lumen_reaches_outside_um (above; below)'][1]['most']}", IN, "v1: 19 % of the length with its centre outside, 38 % with the lumen"),
    (91, "Share of the intermediate bed's capillary length on the far side of two slab borders (1.5 mm and more from the centre): above z_ipl_inl - 9 um / below z_ipl_inl + 15.6 um; the first in the ring 0.5 to 1.4 mm and at 2 mm nasal", "no target (for the instrument)",
     f"{rng(ins[FAR]['intermediate']['share_above_z_ipl_inl_less_9um (Optovue: superficial slab)'])} / {rng(ins[FAR]['intermediate']['share_below_z_ipl_inl_plus_15.6um (Topcon: deep slab)'])}; ring {m(ins[RING]['intermediate']['share_above_z_ipl_inl_less_9um (Optovue: superficial slab)'])}, 2 mm nasal {m(ins[NAS]['intermediate']['share_above_z_ipl_inl_less_9um (Optovue: superficial slab)'])}", NONE, "its upper level lies above the border of one preset's superficial slab: a seventh of the bed goes into that preset's superficial picture (sprouts 1.5 %)"),
    (92, "Capillaries of two DIFFERENT beds with lumens through each other per 3 mm field: superficial x intermediate / intermediate x deep / superficial x deep; where (rings 0-0.5 / 0.5-0.75 / 0.75-1 / 1-1.5 / beyond, sum of eight fields) for the first", "0",
     f"{rng(c2['superficial x intermediate']['lumens_overlap_in_depth_per_field'])} / {m(c2['intermediate x deep']['lumens_overlap_in_depth_per_field'])} / {m(c2['superficial x deep']['lumens_overlap_in_depth_per_field'])}; {[v for k, v in c2['superficial x intermediate'].items() if k.startswith('in_depth_by_ring')][0]}", OUT, "worse than v1 (3.9) and than every round 2 design (0.9 to 4.8), all within 0.5 mm of the centre; intermediate x deep repaired (v1 10.6)"),
    (93, "A capillary of a bed against a vessel between beds, lumens through each other, per 3 mm field: superficial / intermediate / deep", "0",
     " / ".join(m(c2[f"{b} x vessel between beds"]["lumens_overlap_in_depth_per_field"]) for b in ("superficial", "intermediate", "deep")), OUT, "as in the round 2 designs (sprouts 12 / 29 / 23)"),
    (94, "Inclination of the capillaries in the ring 0.5 to 1.4 mm, superficial / intermediate / deep: mean (degrees); share of the length steeper than 45 degrees; SD of depth about the local sheet (um)", "the intermediate bed the most three-dimensional (Chan 2012, An 2020; no number)",
     " / ".join(f"{fill[RING][b]['inclination_deg']['mean']:.1f} ± {fill[RING][b]['inclination_deg']['sd']:.1f}" for b in ("superficial", "intermediate", "deep")) + "; " + " / ".join(m(fill[RING][b]["share_steeper_than_45deg"]) for b in ("superficial", "intermediate", "deep")) + "; " + " / ".join(m(fill[RING][b]["sd_of_depth_about_the_local_sheet_um"], 2) for b in ("superficial", "intermediate", "deep")), NEAR, "twice sprouts' inclination, not the steepest of the three"),
    (95, "The same at 2 mm nasal (eight 4 mm fields): mean inclination superficial / intermediate / deep (degrees); share steeper than 20 degrees", "as above",
     " / ".join(f"{fill[NAS][b]['inclination_deg']['mean']:.1f}" for b in ("superficial", "intermediate", "deep")) + "; " + " / ".join(m(fill[NAS][b]["share_steeper_than_20deg"]) for b in ("superficial", "intermediate", "deep")), NEAR, "the intermediate bed has the most length steeper than 20 degrees (0.30 against 0.26) and the lower mean"),
    (96, "Loops of the intermediate bed at 2 mm nasal (r3planes.py, round 2's raster): share of the window in closed loops for both levels projected / the part above the local middle alone / the part below alone", "'few closed loops within the plane' (Chan 2012, An 2020; no number)",
     f"{np.mean(both):.2f} ({min(both):.2f} to {max(both):.2f}) / {np.mean(up):.3f} / {np.mean(dn):.3f}", NONE, "closed in projection as sprouts' one net, open level by level"),
    (97, "Length taken out as vessels on no way from an artery to a vein, over the length not drawn, in what is saved (50 fields of this judge and the delivered ones: mean, least to most); pieces left standing on no way because their dead branch is wider than 0.5 mm", "at most 0.5 % (spec H3); 0 left",
     f"{100 * rem['mean']:.2f} % ({100 * rem['least']:.2f} to {100 * rem['most']:.2f}); {rules['removal_record']['left_standing_pieces_total']} pieces (one vessel of 0.22 mm, superficial bed) in what is saved of one field of 50 (eye 6004 at 6 mm) by the prototype's own record; the judge's measure, a lower bound, finds no vessel on no way and no blind end in that field", NEAR, "v1 took 1.07 %; single fields are over 0.5 %"),
]
grows = []
for number, quantity, target, cell, verdict, reading in G:
    a = a3.get(number, {})
    grows.append({"number": number, "section": "G. Round 3: the third dimension, crossings between beds, the removal", "quantity": quantity, "target_or_real": target, "combined": cell, "combined_v1_by_judge_A": a.get("combined"),
                  "sprouts": a.get("sprouts"), "lobules": a.get("lobules"), "fitted": a.get("fitted"), "verdict": verdict, "reading": reading})
# B1 by eye
import re
by_eye = re.search(r"largest part: .*?by eye superficial: (\[.*?\])", extra).group(1)
unseen = re.search(r"largest part, unseen: .*?by eye superficial: (\[.*?\])", extra).group(1)
more = {}
for seed in (6201, 6202, 6301, 6302):
    w = json.loads((W / "m" / "combined" / f"{seed}_fovea3.json").read_text())["wiring"]["ends_and_islands"]
    more[seed] = round(w["share_of_a_bed_in_its_largest_connected_part (the bed's own vessels, field proper)"]["superficial"], 3)
a = a3.get(98, {})
grows.append({"number": 98, "section": G[0][0] and "G. Round 3: the third dimension, crossings between beds, the removal", "quantity": "Superficial bed in its largest connected part, eye by eye: 6001 to 6008; unseen 6101 to 6104; the refiner's 6201, 6202; two eyes nobody had built, 6301, 6302",
              "target_or_real": "at least 0.95 (spec H5)", "combined": f"{by_eye}; {unseen}; {more[6201]}, {more[6202]}; {more[6301]}, {more[6302]}", "combined_v1_by_judge_A": a.get("combined"), "sprouts": a.get("sprouts"), "lobules": a.get("lobules"), "fitted": a.get("fitted"),
              "verdict": NEAR, "reading": "under 0.95 in ten of sixteen eyes; least 0.902 (eye 6302)"})
# ---- H: flow
fb = json.loads((W / "flow_b.json").read_text())
e8, u4 = fb["eight eyes 6001-6008"], fb["unseen 6101-6104"]
H = [
    (100, "F3: red-cell speed within 0.75 mm of the fovea, mean per vessel (mm/s): eight eyes; unseen 6101 to 6104", "1.0 to 1.6 (spec F3)", f"{e8['F3 speed mean mm/s']}; {u4['F3 speed mean mm/s']}", NEAR, "under the range in the mean; 0.59 in the slowest eye"),
    (101, "F3: flow per capillary within 0.75 mm (pL/s)", "19.9 ± 25 %", f"{e8['F3 pL/s']}; {u4['F3 pL/s']}", IN, "three of eight eyes under 14.9"),
    (102, "F4: SD over mean of the speed per vessel, superficial / intermediate / deep", "at most 0.90 / 0.90 / 0.95", f"{e8['F4 svp']} / {e8['F4 icp']} / {e8['F4 dcp']}; unseen {u4['F4 svp']} / {u4['F4 icp']} / {u4['F4 dcp']}", OUT, "as v1 and as every round 2 design"),
    (103, "F5: share of the length of a bed below a tenth of its mean speed, superficial / intermediate / deep", "at most 0.06", f"{e8['F5 svp']} / {e8['F5 icp']} / {e8['F5 dcp']}; unseen {u4['F5 svp']} / {u4['F5 icp']} / {u4['F5 dcp']}", OUT, ""),
    (104, "F6: speed in the deep bed over that in the two beds above", "0.7 ± 0.15", f"{e8['F6']}; unseen {u4['F6']}", IN, "one eye at 0.52"),
    (105, "F7: pressure the solve needs at the arterial roots, weighted by inflow (mmHg); the pressure of the tree there; the highest single root", "reported", f"{e8['F7 needed']}; {e8['F7 tree']}; {e8['F7 highest']}; unseen {u4['F7 needed']} beside {u4['F7 tree']}", NONE, "21 mmHg more than the tree has, as v1"),
    (106, "F8: share of the venous roots that give blood to the beds", "at most 0.01", f"{e8['F8']}; unseen {u4['F8']}", OUT, ""),
    (107, "The pattern alone, case C (every vessel not drawn 6.5 um): SD over mean of the speed, three beds; the judge's other reading of the roots, case B: SD over mean; pressure needed", "as F4; reported", f"{e8['case C sd/mean']}; {e8['case B sd/mean, below tenth, pressure']}", OUT, "the spread is the pattern's and the places', not the lumens'"),
]
hrows = []
for number, quantity, target, cell, verdict, reading in H:
    a = a3.get(number, {})
    hrows.append({"number": number, "section": "H. Flow by the judge's solve (case A, specification 5.4): eight eyes of combined and four unseen eyes; eye 6001 of the round 2 designs", "quantity": quantity, "target_or_real": target, "combined": cell,
                  "combined_v1_by_judge_A": a.get("combined"), "sprouts": a.get("sprouts"), "lobules": a.get("lobules"), "fitted": a.get("fitted"), "verdict": verdict, "reading": reading})
allrows = rows + grows + hrows
(W / "report_table.json").write_text(json.dumps(allrows, indent=1, default=float) + "\n")
lines, section = [], None
for r in allrows:
    if r["section"] != section:
        section = r["section"]
        lines += ["", f"### {section}", "", "| # | Quantity | Target or real value | combined (v2, this judge) | combined v1 (judge A) | sprouts | lobules | fitted | Reading of v2 |", "|---|---|---|---|---|---|---|---|---|"]
    reading = (r["verdict"] + (": " + r["reading"] if r["reading"] else "")) if r["verdict"] else ""
    lines.append(f"| {r['number']} | {r['quantity']} | {r['target_or_real']} | {r['combined']} | {r['combined_v1_by_judge_A'] or '-'} | {r['sprouts'] or '-'} | {r['lobules'] or '-'} | {r['fitted'] or '-'} | {reading} |")
(W / "report_table.md").write_text("\n".join(lines) + "\n")
print(len(allrows), "rows;", sum(1 for r in allrows if r["verdict"]), "with a reading")
for r in grows + hrows:
    print(r["number"], "|", r["combined"][:200])
