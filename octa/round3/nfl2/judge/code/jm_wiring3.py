"""The judge's wiring rows on any network (a field that does not hold the fovea too): r2wiring.ends_and_islands, both_sides
and crossings_without_junction, called unchanged; lumens_side_by_side only with --side-by-side (it needs gigabytes on a
field about the nerve head).

    python jm_wiring3.py NAME PREFIX OUT.json [--side-by-side]
"""
import json, sys, time
from pathlib import Path
import netlib as nl, r2graph as rg, r2wiring, wiring as wr

name, prefix, out = sys.argv[1:4]
net = nl.load("nfl", name, prefix)
t = time.time()
w = wr.read(net); st = rg.strand_table(net, w)
r = {"network": {"name": name, "prefix": prefix, "field": net.meta.get("field"), "segments": net.n_segments},
     "ends_and_islands": r2wiring.ends_and_islands(net), "both_sides": r2wiring.both_sides(net, st), "crossings_without_a_junction": r2wiring.crossings_without_junction(net)}
if "--side-by-side" in sys.argv:
    r["lumens_side_by_side"] = r2wiring.lumens_side_by_side(net, st)
r["seconds"] = round(time.time() - t, 1)
Path(out).parent.mkdir(parents=True, exist_ok=True)
Path(out).write_text(json.dumps(nl.rounded(r, 5), indent=1) + "\n")
e, b = r["ends_and_islands"], r["both_sides"]
pairs = r["crossings_without_a_junction"]["pairs"]
nf = {k.replace("nerve fibre bed", "nfl"): v["at_one_depth"] for k, v in pairs.items() if "nerve fibre bed" in k and v["at_one_depth"]}
print(name, "| blind ends", e["blind_ends_of_vessels_not_drawn_in_the_field_proper"], "| islands", e["islands (parts without a drawn vessel)"]["certain (no cut end)"],
      "| tips with nothing", e["tips_of_drawn_vessels_with_nothing_at_the_tip_in_the_field_proper"], "| on no way", b["on_no_way_from_an_artery_to_a_vein"], "mm", round(b["their_length_mm"], 3),
      "by bed", {k: round(v, 3) for k, v in b["by_bed_mm"].items() if v}, "| one-sided parts", sum(b["parts_of_the_graph_of_vessels_not_drawn"][k]["parts"] for k in ("arteries only, certain", "veins only, certain", "neither, certain")),
      "| nfl lumens through", nf, "|", r["seconds"], "s")
