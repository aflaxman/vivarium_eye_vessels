"""Tables over the eyes from the records of check_numbers (rec/take, rec/holes, rec/blood)."""
import glob
import json
import os
import re

import numpy as np

M = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def ml(values, fmt="{:.2f}"):
    v = [x for x in values if x is not None]
    if not v:
        return "-"
    return f"{fmt.format(float(np.mean(v)))} ({fmt.format(min(v))} to {fmt.format(max(v))})"


out = []
for fld, label in (("f6", "6 mm at the fovea"), ("f3", "3 mm at the fovea")):
    files = sorted(glob.glob(f"{M}/rec/take/e*_{fld}.json"))
    if not files:
        continue
    recs = {int(re.search(r"e(\d+)_", os.path.basename(f)).group(1)): json.load(open(f)) for f in files}
    out.append(f"\n### What is taken, {label}; eyes {sorted(recs)}\n")
    out.append("| eye | pair | superficial mm | field proper | % of that bed | parts | widest (box diagonal) mm | widest across mm | parts > 0.5 / > 0.3 mm | nearest to the fovea mm | mm within 1 mm / 1.5 mm | mm at 1.5 to 3 mm | bed 0 mm | between beds mm |")
    out.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    agg = {}
    for eye, r in recs.items():
        for pair, v in r["pairs"].items():
            sp = v.get("superficial parts", {})
            row = [v["superficial"]["mm"], v["superficial"]["mm_field_proper"], v["superficial"]["share_of_the_bed_in_what_is_saved_%"], sp.get("parts"), sp.get("widest_box_diagonal_mm (the stage's width)"), sp.get("widest_across_mm"),
                   sp.get("parts_wider_than_0.5mm (box diagonal)"), sp.get("parts_wider_than_0.3mm (box diagonal)"), sp.get("nearest_to_the_fovea_mm"), sp.get("mm_within_1mm_of_the_fovea (middle of the piece)"), sp.get("mm_within_1.5mm"), sp.get("mm_1.5_to_3mm"),
                   v["nerve fibre layer"]["mm"], v["between beds"]["mm"]]
            agg.setdefault(pair, []).append(row)
            out.append(f"| {eye} | {pair} | {row[0]:.2f} | {row[1]:.2f} | {row[2]:.3f} | {row[3]} | {row[4]} | {row[5]} | {row[6]} / {row[7]} | {row[8]} | {row[9]} / {row[10]} | {row[11]} | {row[12]:.2f} | {row[13]:.2f} |")
    for pair, rows in agg.items():
        c = list(zip(*rows))
        out.append(f"| mean (least to most), {len(rows)} eyes | {pair} | {ml(c[0])} | {ml(c[1])} | {ml(c[2], '{:.3f}')} | {ml(c[3], '{:.1f}')} | {ml(c[4])} | {ml(c[5])} | {ml(c[6], '{:.2f}')} / {ml(c[7], '{:.2f}')} | least {min(x for x in c[8] if x is not None):.3f} | {ml(c[9])} / {ml(c[10])} | {ml(c[11])} | {ml(c[12])} | {ml(c[13])} |")
    out.append("\nlengths in what is saved, mm (superficial; nerve fibre layer; links):")
    for eye, r in recs.items():
        out.append(f"- eye {eye}: " + "; ".join(f"{k}: {v['superficial']:.1f}, {v['nerve fibre layer']:.1f}, {v['links (role 11)']:.1f}" for k, v in r["length_mm_in_what_is_saved"].items()))
files = sorted(glob.glob(f"{M}/rec/holes/e*_f6.json"))
if files:
    recs = {int(re.search(r"e(\d+)_", os.path.basename(f)).group(1)): json.load(open(f)) for f in files}
    out.append(f"\n### Holes, 6 mm at the fovea; eyes {sorted(recs)}\n")
    out.append("| eye | state | largest circle, square, um (x, y) | ring 1.5 to 3 mm | within 1.5 mm | corners | A's ring circle: the others about the same centre, um; mm of their bed in it | slab, own mask: spaces > 0.03 mm2 (within 1 mm; ring; corners) | slab, 21 um mask | slab10, own mask | superficial alone, own mask |")
    out.append("|---|---|---|---|---|---|---|---|---|---|---|")
    agg = {}
    for eye, r in recs.items():
        for st in r["states"]:
            c, s = r["largest_circle"][st], r["slab"][st]
            sq, ring = c["the 6 x 6 mm square"], c["ring 1.5 to 3 mm"]
            same = "; ".join(f"{o}: {v['um_across_about_the_same_centre']}, {v['mm_of_its_superficial_bed_inside_this_circle (about)']}" for o, v in ring["the_same_place_in"].items()) if st == "A" else ""
            so, s21, s10, sb = s["slab | mask own"], s["slab | mask 21um"], s["slab10 | mask own"], s["superficial bed alone | mask own"]
            agg.setdefault(st, []).append([sq["um_across"], ring["um_across"], c["within 1.5 mm"]["um_across"], c["corners (beyond 3 mm)"]["um_across"], so["above_0.03mm2"], so["above_0.03mm2_within_1mm"], so["above_0.03mm2_ring_1.5_to_3mm"], so["above_0.03mm2_corners"],
                                           s21["above_0.03mm2"], s10["above_0.03mm2"], sb["above_0.03mm2"], s21["above_0.03mm2_within_1mm"], s21["above_0.03mm2_ring_1.5_to_3mm"], so["above_0.03mm2_within_1.5mm"]])
            out.append(f"| {eye} | {st} | {sq['um_across']} ({sq['x']}, {sq['y']}) | {ring['um_across']} ({ring['x']}, {ring['y']}) | {c['within 1.5 mm']['um_across']} | {c['corners (beyond 3 mm)']['um_across']} | {same} | {so['above_0.03mm2']} ({so['above_0.03mm2_within_1mm']}; {so['above_0.03mm2_ring_1.5_to_3mm']}; {so['above_0.03mm2_corners']}) | {s21['above_0.03mm2']} ({s21['above_0.03mm2_within_1mm']}; {s21['above_0.03mm2_ring_1.5_to_3mm']}; {s21['above_0.03mm2_corners']}) | {s10['above_0.03mm2']} | {sb['above_0.03mm2']} |")
    for st, rows in agg.items():
        c = list(zip(*rows))
        out.append(f"| mean (least to most), {len(rows)} eyes | {st} | {ml(c[0], '{:.1f}')} | {ml(c[1], '{:.1f}')} | {ml(c[2], '{:.1f}')} | {ml(c[3], '{:.1f}')} | | {ml(c[4], '{:.1f}')} ({ml(c[5], '{:.2f}')}; {ml(c[6], '{:.1f}')}; {ml(c[7], '{:.1f}')}) | {ml(c[8], '{:.1f}')} ({ml(c[11], '{:.2f}')}; {ml(c[12], '{:.1f}')}) | {ml(c[9], '{:.1f}')} | {ml(c[10], '{:.1f}')} |")
    out.append("\nshare of each bed above the IPL/INL boundary (slab) and above 10 um over it (slab10), state A:")
    for eye, r in recs.items():
        s = r["slab"]["A"]
        out.append(f"- eye {eye}: slab {s['share_of_each_bed_above_the_boundary (length, what is saved)']}; slab10 {s['share_of_each_bed_above_10um_over_it']}")
files = sorted(glob.glob(f"{M}/rec/blood/e*.json"))
if files:
    out.append("\n### Blood under G (what only order first keeps, superficial), my solve\n")
    out.append("| eye | field | treatment | bed mean mm/s | bed: share below a tenth | bed, ring 1.5 to 3 mm | kept mm (not solved) | kept: mean over bed mean | kept: below a tenth, piece by piece | below a quarter | below a hundredth | parts | with a link | on links and nothing else: parts (share of length) | length in parts with mean below a tenth | 0.1 to 0.5 | above 0.5 | blood through links |")
    out.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for f in files:
        r = json.load(open(f))
        eye = r["seed"]
        blocks = [(f"{r['field']['side']:g} mm at {tuple(r['field']['centre'])}", t, r["treatments"][t]["pieces"].get("superficial", {}), r["treatments"][t]["superficial_parts"]) for t in ("T1", "T2")]
        if "small_field" in r:
            sm = r["small_field"]
            for t in ("T1", "T2"):
                blocks.append((f"{sm['field']['side']:g} mm, its own solve", t, sm["its own solve"][t]["pieces"].get("superficial", {}), sm["its own solve"][t]["superficial_parts"]))
            for t in ("T1", "T2"):
                blocks.append((f"{sm['field']['side']:g} mm, read from the large solve (T3)", t, sm["read from the solve of the large field"][t]["pieces"].get("superficial", {}), None))
        for fld, t, s, p in blocks:
            if not s:
                continue
            pp = (f"{p['parts']} | {p['parts_with_a_link']} | {p['parts_on_links_and_nothing_else']} ({p['share_of_length_in_parts_on_links_and_nothing_else']}) | {p['share_of_length_in_parts_whose_mean_speed_is_below_a_tenth_of_the_bed_mean']} | {p['share_of_length_in_parts_at_0.1_to_0.5']} | {p['share_of_length_in_parts_above_0.5']} | {p['share_of_the_blood_through_links']}" if p else " | | | | | | ")
            out.append(f"| {eye} | {fld} | {t} | {s['bed_mean_speed_mm_s (capillaries, field proper)']} | {s['bed: share_of_length_below_a_tenth_of_its_mean']} | {s['bed in the ring 1.5 to 3 mm: share_below_a_tenth_of_the_bed_mean']} | {s['only order first keeps: mm (solved)']} ({s['only order first keeps: mm not solved']}) | {s['only order first keeps: mean_speed_over_the_bed_mean']} | {s['only order first keeps: share_of_length_below_a_tenth_of_the_bed_mean (piece by piece)']} | {s['only order first keeps: share_below_a_quarter']} | {s['only order first keeps: share_below_a_hundredth']} | {pp} |")
open(f"{M}/work/tables.md", "w").write("\n".join(out) + "\n")
print("\n".join(out))
