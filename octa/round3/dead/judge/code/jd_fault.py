"""The fault before and after, by field size and by group of eyes, from work/summary.json: work/fault_tables.md.
python jd_fault.py   (after jd_sum.py)"""
import json
from pathlib import Path

J = Path(__file__).resolve().parents[1]
s = json.loads((J / "work" / "summary.json").read_text())
FIELDS = {"f3": "3 mm at the fovea", "m4": "4 mm about (0.5, 0)", "f6": "6 mm at the fovea", "d45": "4.5 mm about the nerve head", "o3": "3 mm about (0.137, -0.291)"}
GROUPS = {"6701": [6701], "6801": [6801], "6803": [6803], "6702, 6802, 6804": [6702, 6802, 6804], "fresh (6921 to 6936)": list(range(6921, 6937))}
lines = ["# The fault before and after the mend, without the bed of the nerve fibre layer (code/jd_fault.py)\n",
         "BEFORE: the prototype as it is, bound 0.5 mm. AFTER: the builder's frozen copy, bound 1.0 mm. Second judge's rows: field proper. My count: on the graph of the built box.\n"]
out = {}
for field, label in FIELDS.items():
    rows = [r for r in s["rows"] if r["field"] == field and "after" in r]
    if not rows:
        continue
    lines.append(f"\n## {label}\n")
    lines.append("| eyes (fields built) | BEFORE: fields with a vessel on no way (second judge) ; vessels ; mm | BEFORE, my count: fields with a piece on no way in what is saved ; pieces ; mm (of it in the field proper) | BEFORE: islands (certain) ; blind ends ; one-sided parts with length in the field proper ; vessels without flow by the solve | the widest dead part that reaches what is saved, mm | AFTER: second judge: vessels ; mm | AFTER, my count: field proper / what is saved / built box (pieces) | AFTER: islands ; blind ends ; one-sided parts ; vessels without flow | AFTER, what is saved less a rim of 50 um (second judge's rows): vessels ; mm | bare tips of drawn vessels in the field proper: before -> after |")
    lines.append("|---|---|---|---|---|---|---|---|---|---|")
    for name, eyes in list(GROUPS.items()) + [("ALL", [e for g in GROUPS.values() for e in g])]:
        mine = [r for r in rows if r["eye"] in eyes]
        if not mine:
            continue
        has_before = [r for r in mine if "before" in r]

        def tot(variant, key, sub, index):
            return sum(r[variant].get(key, {}).get(sub, [0, 0, 0])[index] if isinstance(r[variant].get(key, {}).get(sub), list) else 0 for r in mine if variant in r)

        def val(variant, key, sub):
            return sum(r[variant].get(key, {}).get(sub, 0) or 0 for r in mine if variant in r)

        def one_sided_len(variant):
            n = 0
            for r in mine:
                q = r.get(variant, {}).get("B_field", {}).get("one_sided", {})
                n += sum(1 for k in ("arteries only, certain", "veins only, certain", "neither, certain") if q.get(k, [0, 0])[0] and q.get(k, [0, 0])[1] > 0)
            return n

        def islands_len(variant):
            return sum(1 for r in mine if r.get(variant, {}).get("B_field", {}).get("islands", [0, 0, 0])[2] > 0)

        widest = max([p[0] for r in has_before for p in r["diff"]["taken_wide"]] + [max([p[0] for p in r["before"]["parts_saved"]], default=0) for r in has_before], default=0) if has_before and all("diff" in r for r in has_before) else None
        b_fields = sum(1 for r in has_before if r["before"].get("B_field", {}).get("on_no_way", [0])[0] > 0)
        o_fields = sum(1 for r in has_before if r["before"]["own_saved"][0] > 0)
        block = {
            "fields": len(mine),
            "before_B": [b_fields, tot("before", "B_field", "on_no_way", 0), round(tot("before", "B_field", "on_no_way", 1), 3)] if has_before else None,
            "before_own_saved": [o_fields, sum(r["before"]["own_saved"][0] for r in has_before), round(sum(r["before"]["own_saved"][1] for r in has_before), 3), round(sum(r["before"]["own_field"][1] for r in has_before), 3)] if has_before else None,
            "before_islands_blind_onesided_noflow": [islands_len("before"), val("before", "B_field", "blind"), one_sided_len("before"), sum((r["before"].get("flow_none") or [0])[0] for r in has_before)] if has_before else None,
            "widest": widest,
            "after_B": [tot("after", "B_field", "on_no_way", 0), round(tot("after", "B_field", "on_no_way", 1), 3)],
            "after_own": [sum(r["after"]["own_field"][0] for r in mine), sum(r["after"]["own_saved"][0] for r in mine), sum(r["after"]["own_built"][0] for r in mine)],
            "after_islands_blind_onesided_noflow": [islands_len("after"), val("after", "B_field", "blind"), one_sided_len("after"), sum((r["after"].get("flow_none") or [0])[0] for r in mine)],
            "after_rim": [tot("after", "B_rim", "on_no_way", 0), round(tot("after", "B_rim", "on_no_way", 1), 3)],
            "bare_tips": [val("before", "B_field", "bare_tips") if has_before else None, val("after", "B_field", "bare_tips")],
        }
        out.setdefault(label, {})[name] = block
        b = block
        lines.append(f"| {name} ({b['fields']}) | " + ("-" if not has_before else f"{b['before_B'][0]} ; {b['before_B'][1]} ; {b['before_B'][2]}") + " | " + ("-" if not has_before else f"{b['before_own_saved'][0]} ; {b['before_own_saved'][1]} ; {b['before_own_saved'][2]} ({b['before_own_saved'][3]})")
                     + " | " + ("-" if not has_before else " ; ".join(str(v) for v in b["before_islands_blind_onesided_noflow"])) + f" | {'-' if b['widest'] is None else b['widest']} | {b['after_B'][0]} ; {b['after_B'][1]} | {b['after_own'][0]} / {b['after_own'][1]} / {b['after_own'][2]} | "
                     + " ; ".join(str(v) for v in b["after_islands_blind_onesided_noflow"]) + f" | {b['after_rim'][0]} ; {b['after_rim'][1]} | {b['bare_tips'][0]} -> {b['bare_tips'][1]} |")
    # the eyes with something before
    lines.append("")
    for r in rows:
        if "before" in r and (r["before"]["own_saved"][0] > 0 or r["before"].get("B_field", {}).get("on_no_way", [0])[0] > 0):
            b = r["before"]
            parts = "; ".join(f"{p[0]:.2f} mm across, {p[1]:.2f} mm in what is saved ({p[2]:.2f} in the field proper), on {p[3]}" for p in b["parts_saved"][:4])
            taken = r.get("diff", {})
            lines.append(f"- eye {r['eye']}: BEFORE second judge {b.get('B_field', {}).get('on_no_way')}, mine in what is saved {b['own_saved']}; parts (as my count splits them at drawn nodes): {parts}. "
                         f"The mend took {taken.get('taken')} (pieces, mm, mm in the field proper), parts wider than 0.5 mm {[(p[0], p[1]) for p in taken.get('taken_wide', [])]}, and added {taken.get('added')} {taken.get('added_by_bed')}. AFTER: second judge {r['after'].get('B_field', {}).get('on_no_way')}, mine {r['after']['own_saved']}.")
(J / "work" / "fault_tables.md").write_text("\n".join(lines) + "\n")
(J / "work" / "fault_summary.json").write_text(json.dumps(out, indent=1) + "\n")
print("\n".join(lines))
