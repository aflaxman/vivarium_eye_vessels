"""wtab.py TAG [--json OUT]: one line per network of work/m/TAG for judge B's wiring rows (field proper; what is saved less a rim
of 50 um), the second judge's lumens in space and the nerve head. Reads the result files of the judges' code; measures nothing."""
import glob
import json
import os
import sys

B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tag = sys.argv[1]
M = f"{B}/work/m/{tag}"
out = {}


def load(path):
    try:
        return json.load(open(path))
    except Exception:  # noqa: BLE001
        return None


only = [a for a in sys.argv[2:] if not a.startswith('--') and not a.endswith('.json')]
names = sorted({os.path.basename(p)[len("wiring_"):-5] for p in glob.glob(f"{M}/wiring_*.json")})
print("WIRING (judge B, field proper): blind ends | bare drawn tips | islands certain | on no way: vessels, mm, by bed | one-sided parts certain | bed x bed at one depth, bed x other at one depth")
for name in names:
    d = load(f"{M}/wiring_{name}.json")
    if d is None:
        continue
    e, b, c = d["ends_and_islands"], d["both_sides"], d["crossings_without_a_junction"]["pairs"]
    parts = b["parts_of_the_graph_of_vessels_not_drawn"]
    one_sided = sum(parts[k]["parts"] for k in parts if "certain" in k)
    by_bed = {k: round(v, 3) for k, v in b["by_bed_mm"].items() if v}
    own = c.get("nerve fibre bed x nerve fibre bed", {}).get("at_one_depth", 0)
    other = sum(v.get("at_one_depth", 0) for k, v in c.items() if k.startswith("nerve fibre bed x") and k != "nerve fibre bed x nerve fibre bed")
    row = dict(blind_ends=e["blind_ends_of_vessels_not_drawn_in_the_field_proper"], bare_tips=e["tips_of_drawn_vessels_with_nothing_at_the_tip_in_the_field_proper"],
               islands=e["islands (parts without a drawn vessel)"]["certain (no cut end)"], on_no_way=b["on_no_way_from_an_artery_to_a_vein"],
               on_no_way_mm=round(b["their_length_mm"], 3), by_bed=by_bed, one_sided_parts=one_sided, bed_x_bed_at_one_depth=own, bed_x_other_at_one_depth=other)
    out.setdefault(name, {})["wiring"] = row
    print(f"  {name:24s} {row['blind_ends']:3d} | {row['bare_tips']:3d} | {row['islands']:2d} | {row['on_no_way']:3d} {row['on_no_way_mm']:6.3f} {by_bed} | {one_sided} | {own} {other}")
    s = load(f"{M}/saved_{name}.json")
    if s is not None:
        for region in ("what is saved", "what is saved less a rim of 50 um"):
            r = s[region]
            e, b = r["ends_and_islands"], r["both_sides"]
            row = dict(blind_ends=e["blind_ends_of_vessels_not_drawn_in_what_is_saved"], islands=e["islands (parts without a drawn vessel)"]["certain (no cut end)"],
                       on_no_way=b["on_no_way_from_an_artery_to_a_vein"], on_no_way_mm=round(b["their_length_mm"], 3), by_bed={k: round(v, 3) for k, v in b["by_bed_mm"].items() if v})
            out[name][region] = row
        print(f"  {'':24s} saved less 50 um: blind ends {row['blind_ends']}, islands {row['islands']}, on no way {row['on_no_way']} ({row['on_no_way_mm']} mm) {row['by_bed']}")
print("LUMENS IN SPACE (second judge, jm_through.py): by pair (pieces whose lumens overlap, that run through; the same beyond 20 um of a shared junction)")
for path in sorted(glob.glob(f"{M}/through_*.json")):
    name = os.path.basename(path)[len("through_"):-5]
    d = load(path)
    if d is None:
        continue
    cells = {}
    for first, v in d["what"].items():
        for other, w in v.get("against", {}).items():
            if w["pieces"] or w["pieces of the first kind"]:
                cells[f"{first} x {other}"] = (w["pieces"], w["pieces of the first kind"], w["beyond 20 um: lumens overlap, pieces"], w["beyond 20 um: one runs through the other, pieces"])
    out.setdefault(name, {})["through"] = cells
    short = {k.replace("the nerve fibre bed", "bed").replace("a vessel between beds that is no link", "between-beds").replace("the superficial bed", "superficial").replace("a link", "link")
             .replace("a drawn artery", "artery").replace("a drawn vein", "vein").replace("the intermediate or the deep bed", "icp/dcp"): v for k, v in cells.items()}
    print(f"  {name:24s} {short}")
print("NERVE HEAD (second judge, jm_head.py): bed on the head mm/mm2 (rule 2.2) | bands beyond | ties mm | bare tips on the head, in what is saved")
for path in sorted(glob.glob(f"{M}/head_*.json")):
    name = os.path.basename(path)[len("head_"):-5]
    d = load(path)
    if d is None:
        continue
    bands = {k: (round(v["bed_mm_per_mm2"], 1), round(v["rule_2_2_mm_per_mm2"], 1)) for k, v in d["bands"].items()}
    tips = d["tips of drawn vessels with nothing at them: on the head; in what is saved"]
    ties = round(d["ties"]["their length (mm)"], 1)
    out.setdefault(name, {})["head"] = dict(bands=bands, ties_mm=ties, bare_tips_on_the_head_and_saved=tips, spacing_um={k: round(v["all round"], 1) for k, v in d["spacing_um"].items()})
    print(f"  {name:24s} {list(bands.values())} | ties {ties} | {tips} | spacing {[round(v['all round'], 1) for v in d['spacing_um'].values()]}")
if "--json" in sys.argv:
    json.dump(out, open(sys.argv[sys.argv.index("--json") + 1], "w"), indent=1)
