"""My hole counter held against the stage's (jb_holes.py run on MY networks of one eye) and against the removal judge's record."""
import json, os, sys
M = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
eye = sys.argv[1]
mine = json.load(open(f"{M}/rec/holes/e{eye}_f6.json"))
theirs = json.load(open(f"{M}/rec/hold/jb_holes_e{eye}.json"))
print("| state | largest circle of the superficial bed, square: mine (x, y) | the stage's counter (x, y) | slab, spaces > 0.03 mm2, mask 21 um: mine | the stage's counter | within 1 mm: mine / the stage's | slab10: mine (own mask) / the stage's (21 um) | superficial alone: mine (own mask) / the stage's (21 um) |")
print("|---|---|---|---|---|---|---|---|")
for st in mine["states"]:
    c = mine["largest_circle"][st]["the 6 x 6 mm square"]
    t = theirs["views"]["bed1"][st]["three_largest_circles (um across, x, y, where)"][0]
    s = mine["slab"][st]
    tp = theirs["views"]["slab"][st]["picture"]
    print(f"| {st} | {c['um_across']} ({c['x']}, {c['y']}) | {t[0]} ({t[1]}, {t[2]}) | {s['slab | mask 21um']['above_0.03mm2']} | {tp['in_the_6mm_field']['above_0.03mm2']} | {s['slab | mask 21um']['above_0.03mm2_within_1mm']} / {tp['within_1mm_of_the_fovea']['above_0.03mm2']} | {s['slab10 | mask own']['above_0.03mm2']} / {theirs['views']['slab10'][st]['picture']['in_the_6mm_field']['above_0.03mm2']} | {s['superficial bed alone | mask own']['above_0.03mm2']} / {theirs['views']['bed1'][st]['picture']['in_the_6mm_field']['above_0.03mm2']} |")
print("own mask (lumen + 15 um), slab:", {st: mine["slab"][st]["slab | mask own"]["above_0.03mm2"] for st in mine["states"]})
print("share above the boundary, mine A:", mine["slab"]["A"]["share_of_each_bed_above_the_boundary (length, what is saved)"])
print("the stage's counter, share above the boundary, A:", {k: v["share_above_the_boundary"] for k, v in theirs["length_mm_in_the_6mm_field"]["A"].items()})
print("spaces above 0.03 mm2 in the slab, mask 21 um, mine A:", mine["slab"]["A"]["slab | mask 21um"]["the_spaces_above_0.03mm2 (mm2, x, y)"][:8])
print("the stage's counter A:", [v[:3] for v in theirs["views"]["slab"]["A"]["picture"]["in_the_6mm_field"]["above_0.03mm2 (mm2, x, y, where, minor axis um)"][:8]])
