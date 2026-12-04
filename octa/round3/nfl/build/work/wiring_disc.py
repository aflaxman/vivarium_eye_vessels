"""The judge's wiring rows on a field about the nerve head, without its "lumens side by side" (that function gathers 14
million pairs at the wide vessels of the disc and needs more than 3 GB; it is not run there).

    wiring_disc.py PREFIX OUT.json      the judge's functions, imported unchanged from judge/code"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "judge" / "code"))
import netlib as nl
import r2graph as rg
import r2wiring
import wiring as wr

prefix, out = sys.argv[1], sys.argv[2]
net = nl.load("nfl", Path(prefix).name, prefix)
st = rg.strand_table(net, wr.read(net))
res = {"ends_and_islands": r2wiring.ends_and_islands(net), "both_sides": r2wiring.both_sides(net, st), "crossings_without_a_junction": r2wiring.crossings_without_junction(net),
       "lumens_side_by_side": "not run: more than 3 GB of address space on this field"}
json.dump(res, open(out, "w"), indent=1, default=float)
e, b, c = res["ends_and_islands"], res["both_sides"], res["crossings_without_a_junction"]
print(Path(prefix).name, "blind ends saved/field", e["blind_ends_of_vessels_not_drawn_in_what_is_saved"], e["blind_ends_of_vessels_not_drawn_in_the_field_proper"], "| drawn tips bare in the field", e["tips_of_drawn_vessels_with_nothing_at_the_tip_in_the_field_proper"],
      "| islands", e["islands (parts without a drawn vessel)"]["certain (no cut end)"], "| on no way", b["on_no_way_from_an_artery_to_a_vein"], b["by_bed_mm"])
print("  at one depth:", {k: v["at_one_depth"] for k, v in c["pairs"].items() if v.get("at_one_depth")})
