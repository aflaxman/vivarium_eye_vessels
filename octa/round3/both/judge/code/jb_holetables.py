"""Markdown tables of the holes for the findings, from rec/holes_summary.json (jb_holesum.py), with the published numbers beside."""
import json
from pathlib import Path

J = Path(__file__).resolve().parent.parent
h = json.load(open(J / "rec" / "holes_summary.json"))
t = h["tables"]
ST = ("D", "A", "F")
out = [f"Eyes ({len(h['eyes'])}): {h['eyes']}; fresh (grown for this stage): {h['fresh']}; judging eyes of earlier stages: {h['judged_before']}.", ""]
out.append("**What each view holds** (share of a bed's length in the 6 mm field, order A; mean (least to most) over the eyes):")
out.append("")
out.append("| bed | slab10 (to 10 um above the IPL/INL boundary) | slab (to the boundary) | slab15 (to 15 um below) | mm in the field: D | A | F |")
out.append("|---|---|---|---|---|---|---|")
for bed, v in h["what_each_view_holds (share of a bed's length in slab10, slab, slab15; mm in the 6 mm field by state)"].items():
    out.append(f"| {bed} | {v['share_above_10um_over_it']} | {v['share_above_the_boundary']} | {v['share_above_15um_under_it']} | {v['mm_D']} | {v['mm_A']} | {v['mm_F']} |")
out.append("")
# ---- circles
out.append("**The largest circle that holds no vessel of the view** (um across; centre in the 6 x 6 mm field; the zone and the nerve head barred, the sleeves not):")
out.append("")
out.append("| view | D delivered | A after | F first | where the largest lies (A) |")
out.append("|---|---|---|---|---|")
for view in ("bed1", "slab10", "slab", "slab15", "all"):
    out.append(f"| {view} | " + " | ".join(t[f"{view}|{s}"]["largest_circle_um"] for s in ST) + f" | {t[f'{view}|A']['where_the_largest_lies']} |")
out.append("")
out.append("**A large circle that only one state has** (of the three largest circles of a state per eye, those at whose centre the other state holds a circle less than half as wide):")
out.append("")
out.append("| what | circles | in eyes | of circles | eyes whose LARGEST circle is such | um across | where | examples (eye, um, x, y, where, um in the other state) |")
out.append("|---|---|---|---|---|---|---|---|")
for k, v in h["holes_that_only_one_state_has"].items():
    out.append(f"| {k} | {v['circles']} | {v['eyes']} | {v['of_circles']} | {v['eyes_whose_largest_is_such']} | {v['um']} | {v['where']} | {v['examples'][:3]} |")
out.append("")
# ---- deficits
PUB = {"whole image (6 x 6 mm)": ("9.85", "8.32", "54,827"), "centre (1 mm circle)": ("38.05", "34.83", "24,617"), "ring 0.5 to 1.5 mm": ("3.8 +- 1.1 (Chen, AngioVue 3 mm)", "", ""),
       "inner ring inferior": ("4.41", "19.5", "4,507"), "inner ring superior": ("4.80", "20.8", "4,995"), "inner ring nasal": ("7.08", "23.8", "7,410"), "inner ring temporal": ("10.67", "31.6", "9,948"),
       "outer ring inferior": ("3.83", "18.0", "8,524"), "outer ring superior": ("4.62", "19.8", "9,904"), "outer ring nasal": ("0.68", "6.1", "2,248"), "outer ring temporal": ("18.58", "43.1", "28,235")}
for what, key, col in (("the share of the tissue beyond 30 um of every centre line, %", "share_beyond_30um_pct", 0), ("deficits per mm2", "deficits_per_mm2", 1), ("the mean of the ten largest deficits, um2", "mean_of_the_ten_largest_um2", 2)):
    out.append(f"**Deficits by the rule of 30 um: {what}** (ON THE GRAPH; published: pictures of a device's superficial slab, Jeremic 2025, group 0; Chen 2021: 8.1 +- 1.9 % on 6 x 6 mm):")
    out.append("")
    out.append("| region | published (picture) | bed1: D | A | F | slab10: D | A | F | slab: D | A | F | slab15: D | A | F |")
    out.append("|" + "---|" * 14)
    for rg, pub in PUB.items():
        cells = [t[f"{view}|{s}"][key][rg] for view in ("bed1", "slab10", "slab", "slab15") for s in ST]
        out.append(f"| {rg} | {pub[col]} | " + " | ".join(cells) + " |")
    out.append("")
out.append("**Deficits above 28,000 um2 outside the centre circle** (28,235 um2 is the published mean of the ten largest of the outer temporal ring; per eye, mean (least to most); where they lie, all eyes together):")
out.append("")
out.append("| view | D | A | F | where (A) | where (F) | the largest, um2 (D / A / F) |")
out.append("|---|---|---|---|---|---|---|")
for view in ("bed1", "slab10", "slab", "slab15"):
    out.append(f"| {view} | " + " | ".join(t[f"{view}|{s}"]["deficits_above_28000um2_outside_the_centre_per_eye"] for s in ST) + f" | {t[f'{view}|A']['their_places']} | {t[f'{view}|F']['their_places']} | " + " / ".join(str(t[f"{view}|{s}"]["the_largest_of_them_um2"]) for s in ST) + " |")
out.append("")
# ---- spaces
out.append("**Closed spaces between vessels within 1 mm of the fovea, the space of the zone left out** (Terada 2022, PLEX Elite 3 x 3 mm, superficial slab, picture: 542 spaces (473 to 623), mean area 1,790 um2 (1,280 to 2,160), smallest diameter 34 um; the largest of one eye 0.017 mm2; above 0.03 mm2: none in at least half of the eyes, 3 or 4 in about a quarter):")
out.append("")
out.append("| view | mask | state | spaces | mean area, um2 | mean minor axis, um | the largest, mm2 | above 0.03 mm2 per eye | eyes with one or more / with three or more | in the whole 6 mm field: above 0.03 mm2 per eye; above 0.05 | where the spaces above 0.03 mm2 lie |")
out.append("|" + "---|" * 11)
for view in ("bed1", "slab10", "slab", "slab15", "all"):
    for mask in ("picture", "graph"):
        for s in ST:
            p = t[f"{view}|{s}"][mask]
            w = p["within_1mm"]
            out.append(f"| {view} | {'drawn mask (lumen + 15 um)' if mask == 'picture' else 'graph'} | {s} | {w['spaces']} | {w['mean_area_um2']} | {w['mean_minor_axis_um']} | {w['largest_mm2']} | {w['above_003']} | {w['eyes_with_one_above_003']} / {w['eyes_with_three_or_more']} of {len(h['eyes'])} | {p['field']['above_003']}; {p['field']['above_005']} | {p['field']['where_above_003']} |")
out.append("")
out.append("**The ten and the twenty largest spaces within 0.75 mm of the fovea, mm2** (Schottenhamml 2016, one projection through all beds, 5 normal eyes: 0.027 (SD 0.007) and 0.019 (SD 0.005)):")
out.append("")
out.append("| view | mask | D: ten; twenty | A | F |")
out.append("|---|---|---|---|---|")
for view in ("all", "slab15", "slab", "bed1"):
    for mask in ("picture", "graph"):
        out.append(f"| {view} | {'drawn mask' if mask == 'picture' else 'graph'} | " + " | ".join(f"{t[f'{view}|{s}'][mask]['within_075']['ten_largest_mm2']}; {t[f'{view}|{s}'][mask]['within_075']['twenty_largest_mm2']}" for s in ST) + " |")
out.append("")
out.append("**Mean area (um2) and mean width (minor axis, um) of a space by the distance of its centre from the margin of the space of the zone** (Krawitz 2018, AngioVue 3 x 3 mm, ten frames averaged, slab to 15 um below the IPL: 5,879 / 56.0 at 100 um; 3,460 / 43; 2,630 / 38; 2,360 / 38; 2,070 / 36; from 600 um on about 1,830 to 1,950 / 35):")
out.append("")
out.append("| view | mask | state | 0-100 um | 100-200 | 200-300 | 300-400 | 400-500 | 600-700 | 800-900 |")
out.append("|" + "---|" * 10)
for view in ("slab15", "slab", "bed1"):
    for mask in ("picture", "graph"):
        for s in ST:
            bd = t[f"{view}|{s}"][mask]["by_distance"]
            out.append(f"| {view} | {'drawn mask' if mask == 'picture' else 'graph'} | {s} | " + " | ".join((f"{bd[r][0]:.0f} / {bd[r][1]}" if r in bd else "-") for r in ("0-100um", "100-200um", "200-300um", "300-400um", "400-500um", "600-700um", "800-900um")) + " |")
out.append("")
out.append("**The rule of two standard deviations** (Krawitz: a space is nonperfused when its area AND its width are 2 SD or more above the mean of its ring of 100 um; by it the paper's 19 control eyes have a median of 2.09 % of the area within 300 um and 3.10 % within 1000 um). Here: the share of the area OF THE SPACES that lies in flagged spaces (the paper: of the area of the ring), median over the eyes, mean (least to most); the limits are taken from the pooled spaces of the eyes named:")
out.append("")
out.append("| view | mask | state | limits of | within 300 um, % (median; mean (range)) | within 1000 um, % | flagged spaces within 1000 um per eye |")
out.append("|" + "---|" * 7)
for k, v in h["rule_of_two_standard_deviations (share of the area of the spaces that lies in flagged spaces)"].items():
    view, mask, s, ref = k.split("|")
    if view == "bed1" and mask == "graph":
        continue
    out.append(f"| {view} | {'drawn mask' if mask == 'picture' else 'graph'} | {s} | {ref.replace('limits of ', '')} | {v['within_300um_pct_median']}; {v['within_300um_pct']} | {v['within_1000um_pct_median']}; {v['within_1000um_pct']} | {v['spaces_flagged_within_1000um_per_eye']} |")
(J / "work" / "tables_holes.md").write_text("\n".join(out) + "\n")
print("hole tables written for", len(h["eyes"]), "eyes")
