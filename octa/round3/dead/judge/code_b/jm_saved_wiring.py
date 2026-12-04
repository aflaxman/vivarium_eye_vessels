"""The judge's wiring rows counted over WHAT IS SAVED (field and margin), not over the field proper alone.

    python jm_saved_wiring.py NAME PREFIX OUT.json

Judge B's rules (r2wiring.ends_and_islands, r2wiring.both_sides) are called unchanged; the one thing that differs is the
region in which a blind end, an island or a vessel on no way is counted. The description of the network is given, in this
process only, another field: (a) as wide as what is saved, no margin; (b) what is saved less a rim of 50 um, with that rim as
its margin (what lies in the last 50 um is a matter of where the pieces are cut). The edge of what is saved stays where it
is in both, and a cut end there still counts as joined to both sides (the rule stays a lower bound at the edge).
Second judge of round 3's third stage; an extension, kept beside the judge's rows for the field proper.
"""
import json, sys, time
from pathlib import Path
import netlib as nl, r2graph as rg, r2wiring, wiring as wr

name, prefix, out = sys.argv[1:4]
net = nl.load("nfl", name, prefix)
field = dict(net.meta["field"])
margin = float(field.get("margin", 0.0))
t = time.time()
r = {"network": {"name": name, "prefix": prefix, "field as written": field}}
for key, rim in (("what is saved", 0.0), ("what is saved less a rim of 50 um", 0.05)):
    net.meta["field"] = {**field, "side": float(field["side"]) + 2 * (margin - rim), "margin": rim}
    w = wr.read(net); st = rg.strand_table(net, w)
    r[key] = {"ends_and_islands": r2wiring.ends_and_islands(net), "both_sides": r2wiring.both_sides(net, st)}
r["seconds"] = round(time.time() - t, 1)
Path(out).parent.mkdir(parents=True, exist_ok=True)
Path(out).write_text(json.dumps(nl.rounded(r, 5), indent=1) + "\n")
for key in ("what is saved", "what is saved less a rim of 50 um"):
    e, b = r[key]["ends_and_islands"], r[key]["both_sides"]
    print(name, "|", key, "| blind ends", e["blind_ends_of_vessels_not_drawn_in_the_field_proper"], "| islands", e["islands (parts without a drawn vessel)"]["certain (no cut end)"],
          "| tips with nothing", e["tips_of_drawn_vessels_with_nothing_at_the_tip_in_the_field_proper"], "| on no way", b["on_no_way_from_an_artery_to_a_vein"], "mm", round(b["their_length_mm"], 3),
          "by bed", {k: round(v, 3) for k, v in b["by_bed_mm"].items() if v}, "| examples", b.get("examples_xy_mm_bed_um", [])[:3],
          "| one-sided parts", sum(b["parts_of_the_graph_of_vessels_not_drawn"][k]["parts"] for k in ("arteries only, certain", "veins only, certain", "neither, certain")))
