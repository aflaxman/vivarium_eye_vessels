"""Markdown tables for the report from the collectors' JSON files (work/rules_all.json): the other beds without the bed, the same
tissue by kind of pair, the reach by halo.      python jc_tables.py"""
import json, re
from pathlib import Path
W = Path(__file__).resolve().parent.parent / "work"
d = json.loads((W / "rules_all.json").read_text())
FIELD = {"fovea3": "3 mm at the fovea", "fovea6": "6 mm at the fovea", "m4": "4 mm about (0.5, 0)", "disc45": "4.5 mm about the nerve head"}
BETWEEN = "between beds without the links (the ties of the bed among them)"
# ---- the other beds: the network with the bed against the PROBE without it
lines = ["| eye, field | pieces of the drawn vessels and the beds 1 to 3 held against each other | of these not the same | superficial bed: only with the bed | intermediate; deep; drawn | between beds, the bed's links apart: only with the bed |", "|---|---|---|---|---|---|"]
tot = fields = same = 0
for name, r in sorted(d["other_beds"].items()):
    m = re.match(r"^(\d{4})_(\w+?)_now_vs_no_bed0$", name)
    if not m:
        continue
    core = ("drawn", "superficial", "intermediate", "deep")
    pieces = sum(r[k]["pieces in either"] for k in core)
    diff = sum(r[k]["only in the first"] + r[k]["only in the second"] + r[k]["another lumen"] + r[k]["another label"] for k in core)
    s, b = r["superficial"], r[BETWEEN]
    other = sum(r[k]["only in the first"] + r[k]["only in the second"] + r[k]["another lumen"] + r[k]["another label"] for k in ("intermediate", "deep", "drawn"))
    tot += pieces; fields += 1; same += diff == 0 and (b["only in the first"] == 0 or "disc45" in name)
    lines.append(f"| {m.group(1)}, {FIELD.get(m.group(2), m.group(2))} | {pieces:,} | {diff} | {s['only in the first']} ({s['mm only in the first']:.3f} mm) | {other} | {b['only in the first']} ({b['mm only in the first']:.3f} mm){' : the ties' if 'disc45' in name else ''} |")
lines.append(f"| all {fields} fields | {tot:,} | | | | |")
(W / "other_beds.md").write_text("\n".join(lines) + "\n")
print("other beds:", fields, "fields,", tot, "pieces; fields the same but for the ties:", same)
# ---- the same tissue, by kind of pair
st = d["same_tissue"]
lines = ["| the smaller field in the larger | comparisons (both ways, what is saved and the field proper) | pieces held against each other | not the same | eyes |", "|---|---|---|---|---|"]
for kind, r in st["by_kind"].items():
    lines.append(f"| {kind} | {r['comparisons']} | {r['pieces']:,} | {r['not_the_same']} | {', '.join(str(e) for e in r['eyes'])} |")
lines.append(f"| all | {st['comparisons']} | {st['pieces_held_against_each_other']:,} | {len(st['not_the_same']) // 2 if isinstance(st['not_the_same'], list) else st['not_the_same']} pair | {len(st['eyes'])} eyes |")
(W / "same_tissue.md").write_text("\n".join(lines) + "\n")
print("same tissue:", st["comparisons"], st["pieces_held_against_each_other"])
# ---- the reach by halo: a build with a smaller (or larger) halo against the build with the default halo of 1.0 mm
def differs(part):
    return part["in NOW and not in REF"] + part["in REF and not in NOW"] + part["another lumen"] + part["another kind, bed or role"]
INSIDE = "farthest inside the edge of what both save, of a piece that differs (um)"
by = {}
for name, r in d["reach"].items():
    m = re.match(r"^(\d{4})_(\w+?)_halo([\d.]+)$", name)
    if m and "patch3" not in name:
        by.setdefault(m.group(3), []).append((m.group(1), m.group(2), r))
lines = ["| halo (mm) | builds | the bed the same | its links the same | every piece of every bed the same | where the bed or its links differ: eye, field: pieces of the bed; of links; farthest inside what is saved |", "|---|---|---|---|---|---|"]
for h in sorted(by, key=float):
    rows = by[h]
    bed_same = sum(differs(r["the_bed"]) == 0 for _, _, r in rows); link_same = sum(differs(r["links"]) == 0 for _, _, r in rows)
    all_same = sum(differs(r["the_bed"]) + differs(r["links"]) + differs(r["other_beds"]) + differs(r["between_beds_without_links"]) == 0 for _, _, r in rows)
    bad = [f"{e}, {f}: {differs(r['the_bed'])}; {differs(r['links'])}; {max(r['the_bed'][INSIDE] or 0, r['links'][INSIDE] or 0):.0f} um" for e, f, r in rows if differs(r["the_bed"]) + differs(r["links"])]
    lines.append(f"| {h} | {len(rows)} | {bed_same} | {link_same} | {all_same} | {'; '.join(bad) or 'none'} |")
(W / "reach.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
