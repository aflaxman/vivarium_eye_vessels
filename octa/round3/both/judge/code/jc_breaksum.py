"""(second agent) The records of the tries to break it (rec/break): one block per try.  python jc_breaksum.py"""
import glob, json, os
from pathlib import Path
J = Path(__file__).resolve().parent.parent
B = J / "rec" / "break"
def rows(p):
    r = json.load(open(p)); out = []
    for key in ("field proper", "what is saved"):
        q = r[key]
        out.append(f"{key}: on no way {q['on_no_way']} ({q['on_no_way_mm']:.3f} mm), blind ends {q['blind_ends']}, bare tips {q['bare_tips_of_drawn_vessels']}, islands {q['islands_certain']} ({q['islands_certain_mm']:.3f} mm)")
    return "; ".join(out)
def build(p):
    b = json.load(open(p)); w = b["wiring"]; g = w.get("bed0_in_the_graph") or {}
    left_box = w.get("left_standing_on_no_way_in_the_built_box", {}); left_saved = w.get("left_standing_on_no_way_in_what_is_saved", {})
    s = f"taken out of what is saved {w.get('taken_out_of_what_is_saved_mm', 0):.2f} mm; left standing on no way: built box {left_box.get('vessels')} vessels, {left_box.get('mm', 0):.2f} mm; what is saved {left_saved.get('pieces')} pieces, {left_saved.get('mm', 0):.2f} mm"
    if g.get("pieces_of_the_mended_bed"):
        s += f"; of the bed taken by the removal {g['of_these_taken_out']['mm']:.2f} mm ({g['of_these_taken_out']['in_what_is_saved']['mm']:.2f} in what is saved); of the bed on no way after it {g['of_the_bed_on_no_way_after_the_removal']['mm']:.2f} mm, widest branch {g['of_the_bed_on_no_way_after_the_removal']['widest_branch_mm']:.2f} mm; of the other beds on no way after it {g['of_the_other_beds_on_no_way_after_the_removal']['mm']:.2f} mm"
    chk = w.get("what_is_saved_decided_otherwise_with_a_box_smaller_by_mm", {})
    s += f"; decided otherwise on the smaller box {sum(v['pieces'] for v in chk.values())} pieces; {b['seconds_make']} s, {b['peak_memory_mb']} MB, md5 of the segments {b['md5']['_segments.parquet'][:8]}"
    return s
for st in ("A", "G", "R"):
    p = B / f"{st}_e6916_f6.build.json"
    if p.exists():
        print(f"- eye 6916, 6 mm, {st}: {build(p)}.")
    q = B / f"{st}_e6916_f6.rows.json"
    if q.exists():
        print(f"  rows: {rows(q)}.")
for st in ("G", "A"):
    p = B / f"{st}_e6803_f6c.build.json"
    if p.exists():
        print(f"- eye 6803, 6 mm, {st} (the large field of the cuts): {build(p)}.")
    for k, c in ((1, "(1.5, -0.7)"), (2, "(1.5, -0.4)"), (3, "(-0.6, 1.5)")):
        s = B / f"{st}_e6803_c{k}_in_f6c.json"
        if s.exists():
            r = json.load(open(s)); a, b = r["a_in_b"], r["b_in_a"]
            bad = a["without_the_same_piece"] + b["without_the_same_piece"] + a["with_another_lumen"] + a["with_another_kind_bed_or_role"]
            print(f"  - {st}, 3 mm about {c} in the 6 mm field: {a['pieces']} + {b['pieces']} pieces, without the same piece {a['without_the_same_piece']} + {b['without_the_same_piece']}, another lumen {a['with_another_lumen']}, another label {a['with_another_kind_bed_or_role']}: " + ("THE SAME" if not bad else "NOT THE SAME " + json.dumps({k_: v for k_, v in a.items() if k_ not in ('pieces',)})[:500]))
        q = B / f"{st}_e6803_c{k}.rows.json"
        if q.exists():
            print(f"    rows of the small field: {rows(q)}.")
        bb = B / f"{st}_e6803_c{k}.build.json"
        if bb.exists():
            print(f"    its build: {build(bb)}.")
for name in ("R_e6803_m4", "R_e6916_f6"):
    p = B / f"{name}.build.json"
    if p.exists():
        r = json.load(open(p))
        other = {"R_e6803_m4": J / "rec" / "mnet" / "A_e6803_m4.build.json", "R_e6916_f6": B / "A_e6916_f6.build.json"}[name]
        if other.exists():
            o = json.load(open(other))
            print(f"- 'revive' on, {name[2:]}: " + ("the same md5 of the node table, the segment table and the layer file as with 'revive' off" if o["md5"] == r["md5"] else "NOT the bytes of 'revive' off: " + build(p)) + f" (hash seeds {r.get('pythonhashseed')} and {o.get('pythonhashseed')}).")
