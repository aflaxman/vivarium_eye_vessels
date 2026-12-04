"""Stage "dead": the tables of the gaps (gaps/e*.json) for the design.

    python gaps_table.py B

Writes B/design_parts/gaps_by_eye.md, gaps_summary.md and B/work/gaps_summary.json; prints them.
"""
from __future__ import annotations

import glob
import json
import os
import sys

import numpy as np

B = sys.argv[1]
records = {}
for f in sorted(glob.glob(B + "/gaps/e*.json")):
    r = json.load(open(f))
    if "order" not in next(iter(r["views"]["superficial"]["fields"].values())):
        continue
    records[int(os.path.basename(f)[1:5])] = r
eyes = sorted(records)
FIELDS = ["6 mm at the fovea", "4 mm about (0.5, 0)", "3 mm at the fovea"]


def who(a: dict) -> str:
    if not a["holds_a_place_that_the_mend_emptied"]:
        return "the pattern's own"
    return "the bound" if a["holds_a_place_that_the_bound_emptied"] else "the order"


lines = ["| eye | SUPERFICIAL BED, 6 mm field: largest gap before / with the order alone / after (um across) | place after (mm) | what emptied it | loop about it before -> after (mm2) | "
         "largest gap about a place that the bound emptied (um; place) | taken in the field proper by the order / by the bound (mm of the bed, in the plane) | "
         "ALL BEDS, 6 mm: largest gap before -> after (um) | what emptied it | largest gap about an emptied place, all beds (um) |", "|" + "---|" * 10]
summary: dict = {"eyes": eyes, "fields": {}}
for eye in eyes:
    v = records[eye]["views"]
    s = v["superficial"]["fields"][FIELDS[0]]
    al = v["all beds"]["fields"][FIELDS[0]]
    a = s["after"]["largest"][0]
    bound = s["after"].get("largest_about_a_place_that_the_bound_emptied")
    aa = al["after"]["largest"][0]
    em = al["after"].get("largest_about_a_place_that_the_mend_emptied")
    lines.append(f"| {eye} | {s['before']['largest'][0]['diameter_um']:.0f} / {s['order']['largest'][0]['diameter_um']:.0f} / {a['diameter_um']:.0f} | ({a['x']:.2f}, {a['y']:.2f}) | {who(a)} | "
                 f"{a['loop_before_at_this_place_mm2']:.3f} -> {s['after']['loop_about_the_largest_mm2']:.3f} | "
                 + (f"{bound['diameter_um']:.0f}; ({bound['x']:.2f}, {bound['y']:.2f})" if bound else "none") +
                 f" | {s['removed_by_the_order_mm']:.1f} / {s['removed_by_the_bound_mm']:.1f} | {al['before']['largest'][0]['diameter_um']:.0f} -> {aa['diameter_um']:.0f} | {who(aa)} | "
                 + (f"{em['diameter_um']:.0f}" if em else "none") + " |")
open(B + "/design_parts/gaps_by_eye.md", "w").write("\n".join(lines) + "\n")
print("\n".join(lines))


def spread(values: list[float]) -> str:
    return f"{np.median(values):.0f} ({min(values):.0f} to {max(values):.0f})"


out = ["| view | field | eyes | largest gap BEFORE: median (least to most), um across | with the ORDER alone | AFTER | eyes whose largest gap after is the pattern's own / the order's / the bound's | "
       "eyes in which the largest gap grew by more than 20 um | far from every vessel, 99.9th centile of the tissue: before -> after (um, median of the eyes) | "
       "tissue farther than 75 um from every vessel: before -> after (share, median; most) |", "|" + "---|" * 10]
for view in ("superficial", "all beds"):
    for field in FIELDS:
        rows = [records[e]["views"][view]["fields"][field] for e in eyes]
        before = [r["before"]["largest"][0]["diameter_um"] for r in rows]
        order = [r["order"]["largest"][0]["diameter_um"] for r in rows]
        after = [r["after"]["largest"][0]["diameter_um"] for r in rows]
        by = [who(r["after"]["largest"][0]) for r in rows]
        grew = int(sum(a - b > 20 for a, b in zip(after, before)))
        p_b = [r["before"]["far_from_every_vessel"]["p999_um"] for r in rows]
        p_a = [r["after"]["far_from_every_vessel"]["p999_um"] for r in rows]
        f_b = [r["before"]["far_from_every_vessel"]["share_beyond_75um"] for r in rows]
        f_a = [r["after"]["far_from_every_vessel"]["share_beyond_75um"] for r in rows]
        counts = [by.count("the pattern's own"), by.count("the order"), by.count("the bound")]
        out.append(f"| {view} | {field} | {len(eyes)} | {spread(before)} | {spread(order)} | {spread(after)} | {counts[0]} / {counts[1]} / {counts[2]} | {grew} | "
                   f"{np.median(p_b):.0f} -> {np.median(p_a):.0f} | {np.median(f_b):.5f} -> {np.median(f_a):.5f}; {max(f_b):.5f} -> {max(f_a):.5f} |")
        summary["fields"][f"{view} | {field}"] = dict(before=before, order=order, after=after, by=by, grew_by_more_than_20um=grew, p999_before=p_b, p999_after=p_a,
                                                      beyond_75um_before=f_b, beyond_75um_after=f_a,
                                                      removed_by_the_order_mm=[r["removed_by_the_order_mm"] for r in rows], removed_by_the_bound_mm=[r["removed_by_the_bound_mm"] for r in rows],
                                                      loop_before=[r["after"]["largest"][0]["loop_before_at_this_place_mm2"] for r in rows],
                                                      loop_after=[r["after"].get("loop_about_the_largest_mm2") for r in rows])
open(B + "/design_parts/gaps_summary.md", "w").write("\n".join(out) + "\n")
print()
print("\n".join(out))
# the worst gaps that the mend made, for the drawings
worst = []
for eye in eyes:
    s = records[eye]["views"]["superficial"]["fields"][FIELDS[0]]["after"]
    for key, tag in (("largest_about_a_place_that_the_bound_emptied", "bound"), ("largest_about_a_place_that_the_order_emptied", "order")):
        g = s.get(key)
        if g:
            worst.append(dict(eye=eye, by=tag, diameter_um=g["diameter_um"], x=g["x"], y=g["y"], before_um=2 * g["radius_before_at_this_place_um"], loop_after_mm2=g["loop_after_mm2"]))
worst.sort(key=lambda g: -g["diameter_um"])
summary["worst_gaps_that_the_mend_made"] = worst[:12]
print()
for g in worst[:12]:
    print(g)
json.dump(summary, open(B + "/work/gaps_summary.json", "w"), indent=1)

# ---- the numbers of the text of section 6.3 (work/gaps_tokens.json)
tok: dict = {"G_N": str(len(eyes))}
for view, field, key in (("superficial", FIELDS[0], "S6"), ("superficial", FIELDS[1], "S4"), ("superficial", FIELDS[2], "S3"),
                         ("all beds", FIELDS[0], "A6"), ("all beds", FIELDS[1], "A4"), ("all beds", FIELDS[2], "A3")):
    d = summary["fields"][f"{view} | {field}"]
    tok[key + "_BEFORE"], tok[key + "_ORDER"], tok[key + "_AFTER"] = spread(d["before"]), spread(d["order"]), spread(d["after"])
    tok[key + "_OWN"], tok[key + "_BYORDER"], tok[key + "_BYBOUND"] = (str(d["by"].count(k)) for k in ("the pattern's own", "the order", "the bound"))
    tok[key + "_MADE"] = str(len(d["by"]) - d["by"].count("the pattern's own"))
    tok[key + "_GREW"] = str(d["grew_by_more_than_20um"])
d = summary["fields"][f"superficial | {FIELDS[0]}"]
tok["S6_LOOP_BEFORE"] = f"{np.median(d['loop_before']):.3f} ({min(d['loop_before']):.3f} to {max(d['loop_before']):.3f})"
tok["S6_LOOP_AFTER"] = f"{np.median(d['loop_after']):.3f} ({min(d['loop_after']):.3f} to {max(d['loop_after']):.3f})"
tok["S6_FAR"] = (f"{100 * np.median(d['beyond_75um_before']):.2f} % before and {100 * np.median(d['beyond_75um_after']):.2f} % after; "
                 f"{100 * max(d['beyond_75um_before']):.2f} % and {100 * max(d['beyond_75um_after']):.2f} %")
emptied_all = [records[e]["views"]["all beds"]["fields"][FIELDS[0]]["after"].get("largest_about_a_place_that_the_mend_emptied") for e in eyes]
emptied_all = [g["diameter_um"] for g in emptied_all if g]
tok["A6_EMPTIED"] = f"{np.median(emptied_all):.0f} ({min(emptied_all):.0f} to {max(emptied_all):.0f})"
bound_gaps = []
made = []
for eye in eyes:
    s = records[eye]["views"]["superficial"]["fields"][FIELDS[0]]["after"]
    g = s.get("largest_about_a_place_that_the_bound_emptied")
    if g:
        bound_gaps.append(f"eye {eye} {g['diameter_um']:.0f} um at ({g['x']:.2f}, {g['y']:.2f})")
    top = s["largest"][0]
    if top["holds_a_place_that_the_mend_emptied"]:
        made.append(dict(eye=eye, by=who(top), diameter_um=top["diameter_um"], x=top["x"], y=top["y"], before_um=2 * top["radius_before_at_this_place_um"], file=f"gaps/e{eye}_largest.png"))
    for key, tag in (("largest_about_a_place_that_the_bound_emptied", "bound"), ("largest_about_a_place_that_the_order_emptied", "order")):
        g = s.get(key)
        if g and os.path.exists(B + f"/gaps/e{eye}_{tag}.png"):
            made.append(dict(eye=eye, by="the " + tag, diameter_um=g["diameter_um"], x=g["x"], y=g["y"], before_um=2 * g["radius_before_at_this_place_um"], file=f"gaps/e{eye}_{tag}.png"))
made.sort(key=lambda g: -g["diameter_um"])
tok["BOUND_GAPS"] = "; ".join(bound_gaps) if bound_gaps else "none in these fields"
tok["WORST"] = "; ".join(f"eye {g['eye']}, {g['diameter_um']:.0f} um across at ({g['x']:.2f}, {g['y']:.2f}) mm, made by {g['by']}, {g['before_um']:.0f} um there before (`{g['file']}`)" for g in made[:3])
summary["made_gaps_with_a_drawing"] = made
json.dump(summary, open(B + "/work/gaps_summary.json", "w"), indent=1)
json.dump(tok, open(B + "/work/gaps_tokens.json", "w"), indent=1)
print()
print(json.dumps(tok, indent=1))
