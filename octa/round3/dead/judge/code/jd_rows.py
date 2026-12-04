"""The second judge's wiring rows (r2wiring.ends_and_islands, r2wiring.both_sides, called unchanged from judge/code_b)
on a saved network, in three regions: the field proper (the round's rule), what is saved, and what is saved less a rim
of 50 um (the way of jm_saved_wiring.py of the judge of the mended bed: the description is given another field in this
process only; a cut end at the edge of what is saved counts as joined to both sides in all three).

    python jd_rows.py NAME PREFIX OUT.json
"""
import json, sys, time
from pathlib import Path
import netlib as nl, r2graph as rg, r2wiring, wiring as wr

name, prefix, out = sys.argv[1:4]
net = nl.load("dead", name, prefix)
field = dict(net.meta["field"])
margin = float(field.get("margin", 0.0))
t = time.time()
r = {"network": {"name": name, "prefix": prefix, "field": field, "segments": net.n_segments}}
for key, rim in (("field proper", None), ("what is saved", 0.0), ("what is saved less a rim of 50 um", 0.05)):
    if rim is None:
        net.meta["field"] = dict(field)
    else:
        net.meta["field"] = {**field, "side": float(field["side"]) + 2 * (margin - rim), "margin": rim}
    w = wr.read(net); st = rg.strand_table(net, w)
    e, b = r2wiring.ends_and_islands(net), r2wiring.both_sides(net, st)
    parts = b["parts_of_the_graph_of_vessels_not_drawn"]
    isl = e["islands (parts without a drawn vessel)"]
    r[key] = {
        "vessels_between_junctions": b["vessels_between_junctions_in_the_field_proper"],
        "on_no_way": b["on_no_way_from_an_artery_to_a_vein"], "on_no_way_mm": b["their_length_mm"], "on_no_way_by_bed_mm": {k: v for k, v in b["by_bed_mm"].items() if v},
        "loops_on_one_node": b["of_these_loops_on_one_node"], "examples": b.get("examples_xy_mm_bed_um", [])[:4],
        "blind_ends": e["blind_ends_of_vessels_not_drawn_in_the_field_proper"], "bare_tips_of_drawn_vessels": e["tips_of_drawn_vessels_with_nothing_at_the_tip_in_the_field_proper"],
        "drawn_beyond_last_junction_mm": e["drawn_vessel_beyond_its_last_junction_mm (sum over those tips)"], "longest_stub_um": e["longest_such_stub_um"],
        "islands_certain": isl["certain (no cut end)"], "islands_certain_mm": isl["length_mm_certain"], "islands_certain_mm_in_region": isl["length_mm_certain_in_the_field_proper"],
        "islands_that_run_out": isl["that_run_out_of_what_is_saved"],
        "one_sided": {k: parts[k] for k in ("arteries only, certain", "veins only, certain", "neither, certain", "one side or none, but runs out of what is saved")},
        "largest_part_share_by_bed": e["share_of_a_bed_in_its_largest_connected_part (the bed's own vessels, field proper)"],
    }
net.meta["field"] = field
r["seconds"] = round(time.time() - t, 1)
Path(out).parent.mkdir(parents=True, exist_ok=True)
Path(out).write_text(json.dumps(nl.rounded(r, 5), indent=1) + "\n")
for key in ("field proper", "what is saved", "what is saved less a rim of 50 um"):
    q = r[key]
    one = {k[:12]: (v["parts"], round(v["length_mm_in_the_field_proper"], 3)) for k, v in q["one_sided"].items() if v["parts"]}
    print(name, "|", key, "| on no way", q["on_no_way"], round(q["on_no_way_mm"], 3), "mm", q["on_no_way_by_bed_mm"], "| blind", q["blind_ends"], "| bare tips", q["bare_tips_of_drawn_vessels"],
          "| islands", q["islands_certain"], round(q["islands_certain_mm"], 3), "| one-sided", one)
print(name, "seconds", r["seconds"])
