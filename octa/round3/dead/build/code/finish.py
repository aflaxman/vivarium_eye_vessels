"""Stage "dead": the numbers of the design from the records, and the design assembled from its parts.

    python finish.py B

Reads B/work/summ.json (code/summ.py, run before), B/full, B/rules, B/census, B/work/gaps_tokens.json (code/gaps_table.py);
writes B/work/tokens.json and B/design.md (design_parts/NN_*.md in order, every @@name@@ replaced by the token of that
name or by design_parts/name.md).
"""
from __future__ import annotations

import glob
import json
import os
import re
import sys
from pathlib import Path

import numpy as np

B = Path(sys.argv[1])
summ = json.loads((B / "work" / "summ.json").read_text())
tok: dict[str, str] = {}
LABEL = {"f3": "3 mm at the fovea", "m4": "4 mm about (0.5, 0)", "f6": "6 mm at the fovea", "odd3": "3 mm about (0.137, -0.291)", "disc": "4.5 mm about the nerve head"}


def load(path):
    try:
        return json.loads(Path(path).read_text())
    except Exception:
        return None


records: dict[str, dict[int, dict]] = {}
for name in LABEL:
    paths = sorted(glob.glob(str(B / "full" / f"e*_{name}.json"))) if name != "disc" else sorted(glob.glob(str(B / "rules" / "disc_e*.json")))
    records[name] = {}
    for p in paths:
        r = load(p)
        if r:
            records[name][int(r["seed"])] = r

# ---- what was built
solved = sorted(e for e, r in records["f6"].items() if "flow" in r)
light = sorted(e for e, r in records["f6"].items() if "flow" not in r)
three = sorted(set(records["f3"]) & set(records["m4"]) & set(records["f6"]))
tok["BUILT"] = (f"The three fields with the second judge's wiring rows and solve and the same tissue on the pairs: {len(three)} eyes ({', '.join(map(str, three))}); the odd field for "
                f"{len(records['odd3'])} of them. " + (f"For {len(light)} more eyes ({', '.join(map(str, light))}) only the 6 mm field was built with the frozen copy, with the judge's wiring rows and "
                                                       "without the solve: the queue was cut for time. " if light else "") +
                f"Fields at the nerve head with the frozen copy: {len(records['disc'])} eyes ({', '.join(map(str, sorted(records['disc'])))}). "
                "For the fields that were not built with the frozen copy, what the rule leaves and takes is known from the census (all 24 eyes, four fields each, every bound), "
                "whose decision is the copy's: held equal, every column of both tables, on three fields (section 4).")
tok["N_FIELDS"] = str(sum(len(v) for v in records.values()))
tok["N_EYES_F6"] = str(len(records["f6"]))

# ---- A4
lines = ["| field | fields built (eyes) | left standing on no way: in what is saved / in the built box (fields) | judge B, field proper: vessels on no way / blind ends / islands / bare tips of drawn vessels | "
         "taken on a branch wider than 0.5 mm, of what is saved: fields; mm | taken out of what is saved, % of the length not drawn: mean (least to most) | "
         "pieces of what is saved decided otherwise on the smaller box |", "|" + "---|" * 7]
tot = dict(fields=0, left_saved=0, left_box=0, no_way=0, blind=0, islands=0)
for name in LABEL:
    s = summ.get(name)
    if not s:
        continue
    pct = s["taken_out_of_what_is_saved_percent"]
    j = s["judge_on_no_way_field_proper"]
    lines.append(f"| {LABEL[name]} | {s['fields']} | {s['left_in_what_is_saved_fields']} / {s['left_in_the_built_box_fields']} | {j['vessels']} / {s['judge_blind_ends_field']} / "
                 f"{s['judge_islands_certain']} / {s['judge_bare_tips_field']} | {s['wide_taken_saved']['fields']}; {s['wide_taken_saved']['mm']:.2f} | {pct['mean']:.2f} ({pct['least']:.2f} to {pct['most']:.2f}) | "
                 f"{s['check_cut_0p3']['pieces']} |")
    tot["fields"] += s["fields"]
    tot["left_saved"] += s["left_in_what_is_saved_fields"]
    tot["left_box"] += s["left_in_the_built_box_fields"]
    tot["no_way"] += j["vessels"]
    tot["blind"] += s["judge_blind_ends_field"]
    tot["islands"] += s["judge_islands_certain"]
tok["A4_TABLE"] = "\n".join(lines)
tok["A4_TOTAL"] = json.dumps(tot)

# ---- the count less a rim, and the bare tips: mended against delivered and against the order alone, the same fields
rim = {}
tips = {}
for name in ("f3", "m4", "f6"):
    r_m = r_d = r_n = 0
    l_m = l_d = 0.0
    f_m = f_d = 0
    t_m = t_d = t_n = 0
    n = 0
    for eye, r in records[name].items():
        c = load(B / "census" / f"e{eye}_{name}.json")
        if not c or "judge" not in r:
            continue
        n += 1
        jm = r["judge"]["both_sides_saved_less_50um"]
        jd = c["with_bed0"]["judge"]["both_sides_saved_less_50um"]
        jn = c["without_bed0"]["judge"]["both_sides_saved_less_50um"]
        r_m += jm["on_no_way_from_an_artery_to_a_vein"]
        r_d += jd["on_no_way_from_an_artery_to_a_vein"]
        r_n += jn["on_no_way_from_an_artery_to_a_vein"]
        l_m += jm["their_length_mm"]
        l_d += jd["their_length_mm"]
        f_m += jm["on_no_way_from_an_artery_to_a_vein"] > 0
        f_d += jd["on_no_way_from_an_artery_to_a_vein"] > 0
        t_m += r["wiring"]["tips_left_bare"]
        t_d += c["with_bed0"]["prototype_record"].get("tips_left_bare", 0)
        t_n += c["without_bed0"]["prototype_record"].get("tips_left_bare", 0)
    rim[name] = dict(n=n, mended=r_m, delivered=r_d, order=r_n, mended_mm=l_m, delivered_mm=l_d, fields_m=f_m, fields_d=f_d)
    tips[name] = dict(n=n, mended=t_m, delivered=t_d, order=t_n)
tok["RIM"] = "; ".join(f"{LABEL[k]}: {v['mended']} vessels ({v['mended_mm']:.1f} mm) in {v['fields_m']} of {v['n']} fields, where the delivered networks of the same fields have {v['delivered']} "
                       f"({v['delivered_mm']:.1f} mm) in {v['fields_d']}" for k, v in rim.items()) + "."
tok["TIPS"] = ("mended " + " / ".join(str(v["mended"]) for v in tips.values()) + " in " + " / ".join(str(v["n"]) for v in tips.values()) + " fields of 3 / 4 / 6 mm; delivered "
               + " / ".join(str(v["delivered"]) for v in tips.values()) + "; with the order alone " + " / ".join(str(v["order"]) for v in tips.values())
               + ". Nearly all of the increase is the order: a tip that only round 1's bed 0 touched is bare when the ties are made, and is tied to a node of the three beds within 0.08 mm or left "
                 "bare. None is in a field proper of the macula by the judge's row.")

# ---- A1
lines = ["| pair (the smaller field in the larger, and the reverse) | region | eyes | pieces held against each other | without the same piece | another lumen | another kind, bed or role |", "|" + "---|" * 7]
NAMES = {"f3_in_m4": "3 mm at the fovea in 4 mm about (0.5, 0): shifted", "f3_in_f6": "3 mm in 6 mm at the fovea: concentric", "m4_in_f6": "4 mm about (0.5, 0) in 6 mm: shifted",
         "odd3_in_f6": "3 mm about (0.137, -0.291) in 6 mm: odd"}
a1_total = dict(pieces=0, without=0, lumen=0, label=0)
for key, v in summ["same_tissue"].items():
    pair, region = key.split(" ")
    region = region.strip("()")
    lines.append(f"| {NAMES.get(pair, pair)} | {'what the smaller field saves' if region == 'saved' else 'its field proper'} | {v['eyes']} | {v['pieces']:,} | {v['without']} | {v['other_lumen']} | {v['other_label']} |")
    for k, kk in (("pieces", "pieces"), ("without", "without"), ("lumen", "other_lumen"), ("label", "other_label")):
        a1_total[k] += v[kk]
tok["A1_TABLE"] = "\n".join(lines)
tok["A1_TOTAL"] = f"{a1_total['pieces']:,} pieces held against each other in {len(summ['same_tissue'])} rows of pairs: {a1_total['without']} without the same piece, {a1_total['lumen']} with another lumen, {a1_total['label']} with another label"

# ---- A3
lines = ["| eye and field | halo 0.6 mm: pieces of what is saved without the same piece (each way); another lumen; in the field proper; how far inside what is saved | halo 0.8 mm | halo 1.5 mm |", "|" + "---|" * 4]
FIELD_NAMES = {"f3": "3 mm at the fovea", "m4": "4 mm about (0.5, 0)", "c3": "3 mm about its case"}
for key, v in summ["halos"].items():
    eye, fld = key[1:].split("_")
    cells = []
    for h in ("0.6", "0.8", "1.5"):
        d = v.get(h)
        if not d:
            cells.append("not built")
            continue
        deep = [x for x in d["deepest_um_inside"] if x]
        text = f"{d['without'][0]} and {d['without'][1]}; {max(d['other_lumen'])}; {max(d['field_without'])}"
        if deep:
            text += f"; {max(deep) / 1000:.2f} mm" + (f" ({', '.join(f'{k} {n}' for k, n in d['by_bed'].items())})" if d["by_bed"] else "")
        cells.append(text if (max(d["without"]) or max(d["other_lumen"])) else "0 and 0; 0; 0")
    lines.append(f"| {eye}, {FIELD_NAMES.get(fld, fld)} | " + " | ".join(cells) + " |")
tok["A3_TABLE"] = "\n".join("  " + line for line in lines)

# ---- cost over all fields built
tok["COST"] = "; ".join(f"{LABEL[k]}: build {summ[k]['seconds_build']['median']:.0f} s in the median and {summ[k]['seconds_build']['max']:.0f} s at most, peak {summ[k]['peak_mb_after_build']['median']:.0f} MB "
                        f"and {summ[k]['peak_mb_after_build']['max']:.0f} MB at most ({summ[k]['fields']} fields)" for k in ("f3", "m4", "f6") if k in summ) + \
    " (with two to five queues of this stage and other work on the machine)."

# ---- the measured line of the amended text
f3, m4, f6 = summ["f3"], summ["m4"], summ["f6"]
tok["MEASURED"] = (f"nothing left standing on no way in what is saved in {tot['fields']} fields of {len(set().union(*[set(v) for v in records.values()]))} eyes built with the copy "
                   f"({f3['fields']} of 3 mm, {m4['fields']} of 4 mm, {f6['fields']} of 6 mm, {summ.get('odd3', {}).get('fields', 0)} odd, {summ.get('disc', {}).get('fields', 0)} at the nerve head), and by the "
                   "census scan in none of the 96 fields of the 24 eyes (in the built box, outside what is saved, one field of the 96 holds a dead part wider than the bound: eye 6916 at 6 mm, 1.9 mm, "
                   "cut by the box in the corner of the halo); by the second judge's rows 0 vessels on no way, 0 blind ends and 0 islands in every field proper. Taken out of what is saved: "
                   f"{f3['taken_out_of_what_is_saved_percent']['mean']:.2f} % of the length not drawn in a 3 mm field ({f3['taken_out_of_what_is_saved_percent']['least']:.2f} to "
                   f"{f3['taken_out_of_what_is_saved_percent']['most']:.2f}), {m4['taken_out_of_what_is_saved_percent']['mean']:.2f} % in a 4 mm field, "
                   f"{f6['taken_out_of_what_is_saved_percent']['mean']:.2f} % in a 6 mm field; of it on a branch wider than 0.5 mm: {f3['wide_taken_saved']['mm']:.1f} mm in {f3['wide_taken_saved']['fields']} "
                   f"of {f3['fields']} fields of 3 mm, {m4['wide_taken_saved']['mm']:.1f} mm in {m4['wide_taken_saved']['fields']} of {m4['fields']} of 4 mm, {f6['wide_taken_saved']['mm']:.1f} mm in "
                   f"{f6['wide_taken_saved']['fields']} of {f6['fields']} of 6 mm, all but 0.1 mm of it superficial bed. No piece of what is saved is decided otherwise on the smaller box in any field.")
still = {k: summ[k].get("still_share_by_bed (share of length below a tenth of the bed's mean speed, field proper; mean of the fields, least, most)", {}) for k in ("f3", "m4", "f6")}
tok["STILL"] = "; ".join(f"{LABEL[k]}: " + ", ".join(f"{b} {v[b][0]:.3f} ({v[b][1]:.3f} to {v[b][2]:.3f})" for b in ("superficial", "intermediate", "deep") if b in v) for k, v in still.items() if v)
tok["N_SOLVED"] = str(len(solved))
gt = load(B / "work" / "gaps_tokens.json") or {}
tok.update(gt)
for extra in ("tokens_by_hand.json", "far30_tokens.json"):
    more = load(B / "work" / extra) or {}
    tok.update(more)
(B / "work" / "tokens.json").write_text(json.dumps(tok, indent=1))

# ---- assemble
parts = sorted(glob.glob(str(B / "design_parts" / "[0-9][0-9]_*.md")))
text = "\n".join(Path(p).read_text().rstrip() + "\n" for p in parts)
missing = set()


def fill(match: re.Match) -> str:
    name = match.group(1)
    if name in tok:
        return tok[name]
    p = B / "design_parts" / f"{name}.md"
    if p.exists():
        return p.read_text().rstrip()
    missing.add(name)
    return match.group(0)


for _ in range(3):
    text = re.sub(r"@@([A-Za-z0-9_]+)@@", fill, text)
(B / "design.md").write_text(text)
print("design.md", len(text.splitlines()), "lines; not filled:", sorted(missing))
for k in ("BUILT", "RIM", "TIPS", "COST", "MEASURED", "STILL", "A1_TOTAL", "A4_TOTAL"):
    print(k, ":", tok[k][:600])
print(tok["A4_TABLE"])
print(tok["A3_TABLE"])

# ---- the amended text of the specification from its template
template = B / "spec_step11_template.md"
if template.exists():
    spec = template.read_text()
    missing_spec = set()

    def fill_spec(match: re.Match) -> str:
        if match.group(1) in tok:
            return tok[match.group(1)]
        missing_spec.add(match.group(1))
        return match.group(0)

    spec = re.sub(r"@@([A-Za-z0-9_]+)@@", fill_spec, spec)
    (B / "spec_step11_amended.md").write_text(spec)
    print("spec_step11_amended.md", len(spec.splitlines()), "lines; not filled:", sorted(missing_spec))

# ---- the short findings from their template
template = B / "findings_template.md"
if template.exists():
    text_f = re.sub(r"@@([A-Za-z0-9_]+)@@", lambda m: tok.get(m.group(1), m.group(0)), template.read_text())
    (B / "findings.md").write_text(text_f)
    print("findings.md", len(text_f.splitlines()), "lines; not filled:", sorted(set(re.findall(r"@@([A-Za-z0-9_]+)@@", text_f))))
