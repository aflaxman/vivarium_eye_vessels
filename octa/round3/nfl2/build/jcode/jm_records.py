"""The build's OWN record of the nerve fibre bed in every network of a folder (the description's growth.nfl): what the builder's
code says it made, took out and left standing. Not a measurement of the judge: the builder's numbers, collected.
    python jm_records.py FOLDER OUT.json"""
import json, sys
from pathlib import Path
folder, out = Path(sys.argv[1]), Path(sys.argv[2])
rows = {}
for path in sorted(folder.glob("*.json")):
    if path.name.endswith(".build.json"):
        continue
    try:
        meta = json.loads(path.read_text())
    except Exception as error:
        print("cannot read", path.name, error); continue
    nf = meta.get("growth", {}).get("nfl")
    if not nf or "removal" not in nf:
        continue
    rem, st, made = nf["removal"], nf.get("length_in_what_is_saved_step_by_step", {}), nf.get("made", {})
    w = meta.get("growth", {}).get("wiring", {})
    rows[path.stem] = {
        "seed": meta["seed"], "centre": meta["field"]["centre"], "side": meta["field"]["side"],
        "asked_mm": st.get("asked_by_rule_2_2_mm"), "made_over_asked": st.get("bed_made_over_asked"),
        "capillaries_traced": nf["capillaries"]["traced"], "parts": nf["capillaries"]["parts"], "without_any_length": nf["capillaries"]["without_any_length"],
        "joins": nf["joins"]["joins"], "links": nf["links"]["links"], "link_points": nf["links"]["points"], "link_points_every_edge_behind_a_lumen": nf["links"]["every_edge_in_reach_behind_a_lumen"], "link_points_no_edge_in_reach": nf["links"]["no_edge_in_reach"],
        "share_of_the_bed_taken_out_in_what_is_saved": rem["share_of_the_bed_taken_out_in_what_is_saved"], "widest_branch_taken_out_mm": rem["widest_branch_taken_out_mm"],
        "blind_ends_beyond_the_bound_taken_out_mm (built box)": rem["blind_ends_beyond_the_bound_taken_out_mm"],
        "left_standing_in_the_built_box": rem["left_standing_on_no_way_in_the_built_box"], "left_standing_in_what_is_saved": {k: v for k, v in rem["left_standing_on_no_way_in_what_is_saved"].items()},
        "on_the_nerve_head": rem.get("on_the_nerve_head"), "nerve_head": nf.get("nerve_head"),
        "prototype_left_standing_in_what_is_saved": w.get("left_standing_on_no_way_in_what_is_saved"),
        "seconds_of_the_bed": nf.get("seconds"), "processor_seconds_of_the_bed": nf.get("processor_seconds"),
    }
out.write_text(json.dumps(rows, indent=1) + "\n")
print(f"{'network':28s} made/asked  taken out  widest  peel mm  left(built) left(saved)  proto left  head")
for name, r in rows.items():
    ls, lb = r["left_standing_in_what_is_saved"], r["left_standing_in_the_built_box"]
    head = r["on_the_nerve_head"] or {}
    pl = r["prototype_left_standing_in_what_is_saved"]
    print(f"{name:28s} {r['made_over_asked']!s:9s}  {r['share_of_the_bed_taken_out_in_what_is_saved']:.3f}     {r['widest_branch_taken_out_mm']:.3f}  {r['blind_ends_beyond_the_bound_taken_out_mm (built box)']:.2f}    {lb['pieces']:4d} {lb['mm']:.2f}   {ls['pieces']:4d} {ls['mm']:.2f}   {json.dumps(pl)[:40] if pl is not None else '-':40s} {('%.3f of %.1f mm; left %.2f' % (head.get('share_taken_out', 0), head.get('length_of_the_bed_before_mm', 0), head.get('left_standing_on_no_way_mm', 0))) if head.get('length_of_the_bed_before_mm') else ''}")
