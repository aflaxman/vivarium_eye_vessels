"""Candidate (a), a larger reach, from the census (the prototype's rule with another bound, on the graph without bed 0):
what is left on no way, what is taken out of what is saved, and how many pieces of what is saved the rule decides
otherwise when the graph is cut 0.3 and 0.5 mm inside the built box (halo 1.0 mm). python cand_a_table.py CENSUS_DIR [OUT.json]"""
import json, sys, glob
import numpy as np
folder = sys.argv[1]
out = {}
for name, label in (("f3", "3 mm at the fovea"), ("m4", "4 mm about (0.5, 0)"), ("f6", "6 mm at the fovea"), ("d45", "4.5 mm about the nerve head")):
    recs = [json.load(open(p)) for p in sorted(glob.glob(f"{folder}/e*_{name}.json"))]
    if not recs:
        continue
    print(f"\n**{label}** ({len(recs)} fields; sums over the fields unless said)\n")
    print("| reach mm | fields with something left in what is saved | left in what is saved: vessels; mm | left in the field proper: vessels; mm | taken out of what is saved mm (share of the length not drawn there) | of it more than with 0.5 mm, by bed | pieces of what is saved decided otherwise with the graph cut 0.3 mm inside (fields; pieces; deepest mm inside what is saved) | cut 0.5 mm inside |")
    print("|---|---|---|---|---|---|---|---|")
    rows = {}
    for reach in ("0.35", "0.5", "0.75", "1", "1.5", "2", "inf"):
        rs = [r["without_bed0"]["by_reach"][reach] for r in recs]
        base = [r["without_bed0"]["by_reach"]["0.5"] for r in recs]
        total = sum(r["without_bed0"]["length_not_drawn_saved_mm"] for r in recs)
        more = {}
        for q, b0 in zip(rs, base):
            for k in set(q["taken_saved_by_bed_mm"]) | set(b0["taken_saved_by_bed_mm"]):
                more[k] = more.get(k, 0.0) + q["taken_saved_by_bed_mm"].get(k, 0.0) - b0["taken_saved_by_bed_mm"].get(k, 0.0)
        cut = {}
        for c in ("0.3", "0.5"):
            pieces = [q[f"saved_pieces_decided_otherwise_cut_{c}"] for q in rs]
            deep = [q.get(f"deepest_inside_what_is_saved_mm_cut_{c}", 0.0) for q in rs]
            cut[c] = (sum(1 for v in pieces if v), sum(pieces), max(deep))
        row = dict(fields_left=sum(1 for q in rs if q["left_saved_pieces"]), left_saved_vessels=sum(q["left_saved_vessels"] for q in rs), left_saved_mm=round(sum(q["left_saved_mm"] for q in rs), 2),
                   left_field_vessels=sum(q["left_field_vessels"] for q in rs), left_field_mm=round(sum(q["left_field_mm"] for q in rs), 2), taken_saved_mm=round(sum(q["taken_saved_mm"] for q in rs), 1),
                   taken_share=round(sum(q["taken_saved_mm"] for q in rs) / total, 5), more_than_0p5_by_bed={k: round(v, 2) for k, v in sorted(more.items()) if abs(v) > 1e-9}, cut_0p3=cut["0.3"], cut_0p5=cut["0.5"])
        rows[reach] = row
        print(f"| {reach} | {row['fields_left']} | {row['left_saved_vessels']}; {row['left_saved_mm']} | {row['left_field_vessels']}; {row['left_field_mm']} | {row['taken_saved_mm']} ({100 * row['taken_share']:.3f} %) | {row['more_than_0p5_by_bed']} | {cut['0.3'][0]}; {cut['0.3'][1]}; {cut['0.3'][2]} | {cut['0.5'][0]}; {cut['0.5'][1]}; {cut['0.5'][2]} |")
    out[name] = rows
if len(sys.argv) > 2:
    json.dump(out, open(sys.argv[2], "w"), indent=1)
