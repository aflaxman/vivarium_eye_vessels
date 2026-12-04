"""Markdown tables for the findings from rec/summary.json (jb_sum.py) and rec/holes_summary.json (jb_holesum.py)."""
import json
from pathlib import Path

J = Path(__file__).resolve().parent.parent
s = json.load(open(J / "rec" / "summary.json"))
out = []
FN = {"f3": "3 mm at the fovea", "m4": "4 mm about (0.5, 0)", "f6": "6 mm at the fovea", "d45": "4.5 mm about the nerve head", "f6x": "6 mm at the fovea (eye 7118)"}
SN = {"D": "D delivered", "A": "A after", "F": "F first, stays", "G": "G first, may go"}
# ---- rows
out.append("| field | state | fields | on no way, field proper: vessels (mm) [fields] | blind ends | islands (mm) [fields] | bare tips [fields] | what is saved less a rim of 50 um: on no way (mm) [fields]; islands |")
out.append("|---|---|---|---|---|---|---|---|")
for key, r in s["rows"].items():
    fld, st = key.split("|")
    fp, rim = r["field proper"], r["what is saved less a rim of 50 um"]
    out.append(f"| {FN.get(fld, fld)} | {SN[st]} | {r['fields']} | {fp['vessels_on_no_way']} ({fp['on_no_way_mm']}) [{fp['fields_with_vessels_on_no_way']}] | {fp['blind_ends']} | {fp['islands']} ({fp['islands_mm']}) [{fp['fields_with_islands']}] | {fp['bare_tips']} [{fp['fields_with_bare_tips']}] | "
               f"{rim['vessels_on_no_way']} ({rim['on_no_way_mm']}) [{rim['fields_with_vessels_on_no_way']}]; {rim['islands']} ({rim['islands_mm']}) |")
out.append("")
out.append("Eyes: " + "; ".join(f"{FN.get(k.split('|')[0], k)} {k.split('|')[1]}: {v['eyes']}" for k, v in s["rows"].items() if k.split("|")[1] in ("A",)))
out.append("")
which = [(k, v["field proper"]["which"]) for k, v in s["rows"].items() if v["field proper"]["which"]]
out.append("Fields with something in the field proper (record, vessels on no way, mm, islands, mm, blind ends): " + ("; ".join(f"{w}" for _, ws in which for w in ws) if which else "none"))
rows_md = "\n".join(out)
# ---- builds
out = ["| field | state | n | taken out of what is saved, mm | % of the length not drawn that may go | left standing in what is saved | tips bare when the pattern ties / tied / left | the bed's tip ties | bed made (capillaries + joins), mm | links, mm | bed on no ear, % | of the bed on no way after the removal, mm in what is saved [fields] | of the bed taken by the removal, mm | s | MB |", "|" + "---|" * 15]
for key, r in s["builds"].items():
    fld, st = key.split("|")
    b0 = r.get("bed_on_no_way_after_the_removal_in_what_is_saved")
    out.append(f"| {FN.get(fld, fld)} | {SN[st]} | {r['fields']} | {r['taken_out_of_what_is_saved_mm']} | {r['share_of_the_length_not_drawn_in_what_is_saved_pct']} | {r['left_standing_in_what_is_saved']['pieces']} pieces | "
               f"{r['tips_bare_when_the_pattern_ties']} / {r['tips_tied_by_the_pattern']} / {r['tips_left_bare_by_the_pattern']} | {r.get('bed_tips_given_a_tie', '-')} | {r.get('bed_made_mm_capillaries_and_joins', '-')} | {r.get('bed_links_mm', '-')} | "
               f"{r.get('share_of_the_bed_on_no_ear_pct', '-')} | {(b0['mm'] + ' [' + str(b0['fields']) + ']') if b0 else '-'} | {r.get('bed_taken_out_by_the_removal_in_what_is_saved_mm', '-')} | {r['seconds']} | {r['peak_mb']} |")
extra = {k: (v["decided_otherwise_on_the_smaller_box"], v["left_standing_in_the_built_box_mm"], v.get("bed_own_check_pieces_on_no_way"), v.get("other_beds_on_no_way_after_the_removal_mm")) for k, v in s["builds"].items()}
out.append("")
out.append("Decided otherwise on the box 0.3 mm smaller (pieces, all fields); left standing in the built box (mm, all fields); the bed's own check, pieces on no way; other beds on no way after the removal (mm): " + "; ".join(f"{k}: {v}" for k, v in extra.items()))
builds_md = "\n".join(out)
# ---- diffs
out = ["| pair | field | n | which pieces | superficial, mm | of it in the field proper | % of the superficial bed in what is saved | bed 0, mm | between beds, mm | intermediate; deep, mm | pieces with another lumen |", "|" + "---|" * 11]
wide = []
for key, r in s["diffs"].items():
    pair, fld = key.split("|")
    for label in list(r)[1:]:
        it = r[label]
        out.append(f"| {pair.replace('_', ' against ')} | {FN.get(fld, fld)} | {r['fields']} | {label} | {it['superficial mm']} | {it['superficial mm in the field proper']} | {it['superficial, share of the bed in what is saved pct']} | {it['nerve fibre layer mm']} | {it['between beds mm']} | {it['intermediate mm']}; {it['deep mm']} | {it['pieces with another lumen']} |")
        if pair == "F_A" and label.startswith("in F"):
            wide += [w for w in it["parts wider than 0.5 mm"]]
out.append("")
out.append("Parts wider than 0.5 mm that F holds and A does not (record, width mm, length mm, by bed): " + ("; ".join(str(w) for w in wide) if wide else "none"))
diffs_md = "\n".join(out)
# ---- blood
out = ["| field | state | n | bed 0: mean speed mm/s; share below a tenth of its mean | superficial | intermediate | deep | links of bed 0 | vessels without flow [fields] (mm; by bed) |", "|" + "---|" * 9]
only = ["| field | network | held against | n | superficial pieces that only this network holds, mm per field | their speed over the bed's mean | of their length below a tenth of the bed's mean | below 0.1 mm/s | without flow | parts; with a link of bed 0 | share of the blood that passes through links | bed 0 pieces only here, mm; over the bed's mean; below a tenth |", "|" + "---|" * 12]
widest = []
for key, r in s["blood"].items():
    fld, st = key.split("|")
    cell = lambda b: f"{r[b]['mean_speed']}; {r[b]['below_a_tenth_of_the_mean']}" if b in r else "-"
    nf = r["no_flow_vessels (below 1e-9 of the median)"]
    out.append(f"| {FN.get(fld, fld)} | {SN[st]} | {r['fields']} | {cell('nerve fibre layer')} | {cell('superficial')} | {cell('intermediate')} | {cell('deep')} | {cell('links of bed 0')} | {nf['vessels']} [{nf['fields']}] ({nf['mm']}; {nf['by_bed']}) |")
    o = r.get("only here: superficial")
    if o:
        p = r.get("only here: superficial parts", {})
        n0 = r.get("only here: nerve fibre layer")
        other = {"F": "A", "A": "F", "G": "A", "D": "A"}[st]
        only.append(f"| {FN.get(fld, fld)} | {SN[st]} | {other} | {o['fields']} | {o['mm']} | {o['over_the_bed_mean']} | {o['below_a_tenth_of_the_bed_mean_by_length']} | {o['below_01_mm_s_by_length']} | {o['no_flow_by_length']} | "
                    f"{p.get('parts', '-')}; {p.get('with_a_link_of_bed_0', '-')} | {p.get('share_of_the_blood_through_links', '-')} | " + (f"{n0['mm']}; {n0['over_the_bed_mean']}; {n0['below_a_tenth_of_the_bed_mean_by_length']}" if n0 else "-") + " |")
        if st == "F" and p:
            widest += [(fld,) + tuple(w) for w in p["the_largest_listed"]["wider_than_03mm"]]
blood_md = "\n".join(out) + "\n\n" + "\n".join(only) + "\n\nParts wider than 0.3 mm that only F holds (field, mm, width mm, speed over the bed's mean, share below a tenth, links of bed 0, pieces of its own bed that both hold): " + "; ".join(str(w) for w in widest[:24])
# ---- same tissue
out = ["| pair (state_eye_small in large) | pieces a in b + b in a | result |", "|---|---|---|"]
for k, r in s["same"].items():
    bad = any(r[w]["without"] or r[w]["another_lumen"] or r[w]["another_label"] for w in r)
    detail = "the same" if not bad else "NOT the same: " + "; ".join(f"{w}: without {r[w]['without']}, another lumen {r[w]['another_lumen']} (largest {r[w]['largest_lumen_difference_um']} um), another label {r[w]['another_label']}, by bed (without, lumen) {r[w]['by_bed']}" for w in r)
    out.append(f"| {k} | {r['a_in_b']['pieces']} + {r['b_in_a']['pieces']} | {detail} |")
same_md = "\n".join(out)
n_same = len(s["same"]); n_bad = sum(1 for r in s["same"].values() if any(r[w]["without"] or r[w]["another_lumen"] or r[w]["another_label"] for w in r))
pieces = sum(r["a_in_b"]["pieces"] + r["b_in_a"]["pieces"] for r in s["same"].values())
(J / "work" / "tables_rows.md").write_text(rows_md + "\n")
(J / "work" / "tables_builds.md").write_text(builds_md + "\n")
(J / "work" / "tables_diffs.md").write_text(diffs_md + "\n")
(J / "work" / "tables_blood.md").write_text(blood_md + "\n")
(J / "work" / "tables_same.md").write_text(same_md + f"\n\n{n_same} comparisons, {pieces} pieces held against each other, {n_bad} not the same.\n")
print("tables written:", n_same, "same-tissue comparisons,", n_bad, "not the same;", len(s["rows"]), "row groups")
