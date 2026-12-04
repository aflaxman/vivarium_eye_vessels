"""Rows of the macula harness (quick mode: AngioVue 3 mm, form VL, one acquisition) for before / now / PROBE without the bed,
read from the tables the harness wrote under work/harness (its numbers, its definitions).   python jm_harness_rows.py -> work/harness_rows.json, .md"""
import json, re
from pathlib import Path
H = Path(__file__).resolve().parent.parent / "work" / "harness"
ROWS = ["closed share at the cut that leaves 15 mm/mm2 of line", "rater's closed share", "share of the line in links at 14 mm/mm2", "alignment between strands", "tracer (0.25 W): free ends per mm",
        "largest piece, share of the line, at 15 mm/mm2", "length of line at 0.5 W", "the cut that leaves 15 mm/mm2 of line",
        "spokes among all crossings on circles", "straight radial lines among all crossings on circles", "vessels that stand out from the local bed on circles",
        "bed of the nerve fibre layer", "capillaries of the three beds in the slab"]
out, text = {}, ["| quantity (the harness's words) | real, or what is published | before, eyes 6001 to 6004 | now | PROBE without the bed |", "|---|---|---|---|---|"]
for label in ROWS:
    cells, real = {}, None
    for what in ("before", "now", "nobed"):
        cells[what] = []
        for seed in (6001, 6002, 6003, 6004):
            path = H / f"{what}_{seed}.md"
            value = None
            if path.exists():
                for line in path.read_text().splitlines():
                    if line.startswith("| " + label):
                        parts = [p.strip() for p in line.strip().strip("|").split("|")]
                        real, value = parts[1], parts[2]
                        break
            cells[what].append(value)
    out[label] = {"real": real, **cells}
    text.append(f"| {label} | {real} | {'; '.join(str(v) for v in cells['before'])} | {'; '.join(str(v) for v in cells['now'])} | {'; '.join(str(v) for v in cells['nobed'])} |")
(H.parent / "harness_rows.json").write_text(json.dumps(out, indent=1) + "\n")
(H.parent / "harness_rows.md").write_text("\n".join(text) + "\n")
print("\n".join(text))
