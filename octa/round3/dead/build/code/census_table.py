"""The census of task 1 as tables: python census_table.py CENSUS_DIR [OUT.json] [--md OUT.md]"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

folder = Path(sys.argv[1])
out_json = Path(sys.argv[2]) if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else None
md = Path(sys.argv[sys.argv.index("--md") + 1]) if "--md" in sys.argv else None
FIELDS = (("f3", "3 mm at the fovea"), ("m4", "4 mm about (0.5, 0)"), ("f6", "6 mm at the fovea"), ("d45", "4.5 mm about the nerve head"))
SHORT = {"one node: a junction of a live vessel": "1 node (live junction)", "one node: a place on a drawn artery that live vessels leave too": "1 node (artery place, live)",
         "one node: a place on a drawn vein that live vessels enter too": "1 node (vein place, live)", "one place on a drawn artery (nothing live at it)": "1 artery place",
         "one place on a drawn vein (nothing live at it)": "1 vein place", "places on drawn arteries only": "arteries only", "places on drawn veins only": "veins only",
         "nothing (an island)": "nothing", "a loop on one node": "loop on 1 node", "a ring without a junction": "ring"}
lines: list[str] = []
summary: dict = {}


def say(text: str = "") -> None:
    lines.append(text)
    print(text)


records = {}
for path in sorted(folder.glob("e*_*.json")):
    eye, name = path.stem[1:].split("_", 1)
    records[(int(eye), name)] = json.loads(path.read_text())
eyes = sorted({k[0] for k in records})

for variant, title in (("without_bed0", "WITHOUT the bed of the nerve fibre layer (the graph the removal will see in the package)"), ("with_bed0", "WITH round 1's bed 0 in the graph (the prototype as it is)")):
    say(f"\n### {title}\n")
    for name, label in FIELDS:
        rows = [(eye, records[(eye, name)]) for eye in eyes if (eye, name) in records]
        if not rows:
            continue
        say(f"\n**{label}** ({len(rows)} eyes)\n")
        say("| eye | prototype's record: left in the built box (vessels; mm) | left in what is saved (pieces; mm; by bed) | my count, branches left standing wider than 0.5 mm that reach what is saved: width mm / vessels / mm / bed / hangs on | judge B, field proper: vessels on no way; mm; by bed | judge B: islands certain; blind ends (field) | judge B, saved less 50 um: vessels; mm |")
        say("|---|---|---|---|---|---|---|")
        n_field = n_saved = n_built = 0
        for eye, r in rows:
            w = r[variant]
            pr = w["prototype_record"]
            built, saved = pr["left_standing_on_no_way_in_the_built_box"], pr["left_standing_on_no_way_in_what_is_saved"]
            tops = [t for t in w["top_branches_from_0.1mm"] if t["left_mm"] > 0]
            in_saved = [t for t in tops if t["left_saved_mm"] > 0]
            cell = "; ".join(f"{t['width_mm']:.2f} / {t['left_vessels']} / {t['left_mm']:.2f} ({t['left_saved_mm']:.2f} saved, {t['left_field_mm']:.2f} field) / {'+'.join(str(k) for k in t['left_by_bed_mm'])} / {SHORT.get(t['hangs_on'], t['hangs_on'])}{' x' + str(t['places']) if t['places'] > 1 else ''}" for t in in_saved) or "none"
            j = w.get("judge", {})
            bs, ei = j.get("both_sides", {}), j.get("ends_and_islands", {})
            isl = ei.get("islands (parts without a drawn vessel)", {})
            jb = {k[:5]: round(v, 3) for k, v in bs.get("by_bed_mm", {}).items() if v > 0}
            s50 = j.get("both_sides_saved_less_50um", {})
            say(f"| {eye} | {built['vessels']}; {built['mm']:.2f} | {saved['pieces']}; {saved['mm']:.3f}; {saved.get('by_bed', {})} | {cell} | {bs.get('on_no_way_from_an_artery_to_a_vein')}; {bs.get('their_length_mm', 0):.3f}; {jb} | {isl.get('certain (no cut end)')}; {ei.get('blind_ends_of_vessels_not_drawn_in_the_field_proper')} | {s50.get('on_no_way_from_an_artery_to_a_vein')}; {s50.get('their_length_mm', 0):.3f} |")
            n_built += built["vessels"] > 0
            n_saved += saved["pieces"] > 0
            n_field += (bs.get("on_no_way_from_an_artery_to_a_vein") or 0) > 0
            summary.setdefault(variant, {}).setdefault(name, []).append(dict(eye=eye, built_vessels=built["vessels"], built_mm=built["mm"], saved_pieces=saved["pieces"], saved_mm=saved["mm"],
                                                                              judge_field_vessels=bs.get("on_no_way_from_an_artery_to_a_vein"), judge_field_mm=bs.get("their_length_mm"),
                                                                              judge_saved50_vessels=s50.get("on_no_way_from_an_artery_to_a_vein"), judge_saved50_mm=s50.get("their_length_mm"),
                                                                              wide_left=[dict(width=t["width_mm"], vessels=t["left_vessels"], mm=t["left_mm"], saved_mm=t["left_saved_mm"], field_mm=t["left_field_mm"], beds=t["left_by_bed_mm"], hangs=t["hangs_on"], places=t["places"], box=t["box"], to_edge=t["box_to_the_edge_of_the_built_box_mm"]) for t in tops]))
        say(f"\nfields with something left: in the built box {n_built} of {len(rows)}; in what is saved {n_saved}; on no way in the field proper by judge B's rows {n_field}")

# every branch left standing in a built box, all fields: the distribution of widths
say("\n### Every branch left standing in a built box (without bed 0): width, what it hangs on, bed\n")
all_rows = []
for (eye, name), r in sorted(records.items()):
    for t in r["without_bed0"]["top_branches_from_0.1mm"]:
        if t["left_mm"] > 0:
            all_rows.append(dict(eye=eye, field=name, **t))
say(f"{len(all_rows)} branches in {len(records)} fields (a branch that lies in two fields of an eye is counted in each)")
if all_rows:
    widths = np.array([t["width_mm"] for t in all_rows])
    edges = [0.5, 0.6, 0.75, 1.0, 1.25, 1.5, 2.0, 3.0, 99]
    say("| width mm | " + " | ".join(f"{edges[k]:g} to {edges[k + 1]:g}" for k in range(len(edges) - 1)) + " |")
    say("|---|" + "---|" * (len(edges) - 1))
    for label, pick in (("all", np.ones(len(all_rows), bool)), ("reach what is saved", np.array([t["left_saved_mm"] > 0 for t in all_rows])), ("reach the field proper", np.array([t["left_field_mm"] > 0 for t in all_rows])),
                        ("their box at least 0.1 mm inside the built box", np.array([t["box_to_the_edge_of_the_built_box_mm"] >= 0.1 for t in all_rows]))):
        say(f"| {label} | " + " | ".join(str(int(((widths >= edges[k]) & (widths < edges[k + 1]) & pick).sum())) for k in range(len(edges) - 1)) + " |")
    say("")
    hang = {}
    for t in all_rows:
        key = SHORT.get(t["hangs_on"], t["hangs_on"])
        h = hang.setdefault(key, dict(n=0, saved=0, mm=0.0, beds={}))
        h["n"] += 1
        h["saved"] += t["left_saved_mm"] > 0
        h["mm"] += t["left_mm"]
        for k, v in t["left_by_bed_mm"].items():
            h["beds"][k] = h["beds"].get(k, 0.0) + v
    say("| hangs on | branches | of these reach what is saved | mm left | by bed mm |")
    say("|---|---|---|---|---|")
    for key, h in sorted(hang.items(), key=lambda kv: -kv[1]["n"]):
        say(f"| {key} | {h['n']} | {h['saved']} | {h['mm']:.2f} | {({k: round(v, 2) for k, v in sorted(h['beds'].items())})} |")
summary["left_branches_without_bed0"] = all_rows
if out_json:
    out_json.write_text(json.dumps(summary, indent=1) + "\n")
if md:
    md.write_text("\n".join(lines) + "\n")
