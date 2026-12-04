"""The harness's quick tables of the networks of the OCTA step side by side: per eye, the rows that the task
names (bright lines, spokes, closed share) and the network rows beside them, as the harness wrote them
(work/octa/out/NAME_SEED.md), and the mean of the eyes of each variant.

    py.sh code/octa_table.py 6001,6002,2001,101 U S Bm Bs    -> tables/octa.md, results_octa.json
"""
import json
import re
import sys
from pathlib import Path

from common import HERE, LABEL, WORK

seeds, names = sys.argv[1].split(","), sys.argv[2:]
ROWS = [
    ("bright lines at or above 0.50 of the plateau", "bright lines at or above 0.50 of the plateau on the circles of 0.6 / 0.8 / 1.0 / 1.2 mm"),
    ("bright lines at or above 0.60 of the plateau", "bright lines at or above 0.60 of the plateau"),
    ("spokes among all crossings", "spokes among all crossings (straight over 200 um, within 20 degrees of the radius)"),
    ("straight radial lines among all crossings", "straight radial lines (3 um rms from a line over 150 um)"),
    ("vessels that stand out from the local bed", "vessels that stand out from the local bed"),
    ("closed share at the cut that leaves 15 mm/mm2 of line", "closed share at the cut that leaves 15 mm/mm2 of line"),
    ("share of the line in links at 14 mm/mm2", "share of the line in links at 14 mm/mm2"),
    ("alignment between strands", "alignment between strands"),
    ("all", "network: drawn pieces across the four circles, all"),
    ("of 15 um and more", "network: of 15 um and more"),
    ("supplying vessels: all; arterial", "network: supplying vessels; arterial"),
    ("drawn vessels: all; of them under 15 um; under 20 um", "network: drawn length in the ring of 0.5 to 1.4 mm: all; under 15 um; under 20 um (mm/mm2)"),
    ("kept length (mm/mm2)", "labels at 15 um: kept length (mm/mm2)"),
    ("artery-vein crossings among kept vessels", "labels at 15 um: artery-vein crossings"),
    ("crossings of drawn arteries and veins whose lumens overlap in depth", "crossings of drawn arteries and veins whose lumens overlap in depth"),
]


def rows_of(path: Path) -> dict:
    out = {}
    for line in path.read_text().splitlines():
        if line.startswith("|") and not line.startswith("|---") and not line.startswith("| quantity"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) >= 3:
                out[cells[0]] = (cells[1], cells[2])
    return out


def pick(table: dict, start: str):
    for key, value in table.items():
        if key == start or key.startswith(start):
            return value
    return ("", "")


def mean_cell(cells: list[str]) -> str:
    parts = [re.split(r"( / |; )", c) for c in cells]
    if not cells or len({len(p) for p in parts}) != 1:
        return ""
    merged = []
    for i in range(len(parts[0])):
        piece = [p[i] for p in parts]
        if i % 2 == 1:
            merged.append(piece[0])
            continue
        try:
            values = [float(v) for v in piece]
        except ValueError:
            return ""
        decimals = max(len(v.split(".")[1]) if "." in v else 0 for v in piece)
        merged.append(f"{sum(values) / len(values):.{max(decimals, 1)}f}")
    return "".join(merged)


tables = {(n, s): rows_of(WORK / "octa" / "out" / f"{n}_{s}.md") for n in names for s in seeds if (WORK / "octa" / "out" / f"{n}_{s}.md").exists()}
result: dict = {}
lines = ["# The OCTA step: the harness's quick table (AngioVue 3 mm, form VL, one acquisition; network part)", ""]
short = {n: LABEL.get(n, n).split(" ")[0] for n in names}
done = [s for s in seeds if all((n, s) in tables for n in names)]
lines += [f"**Mean of the eyes {', '.join(done)}** (each cell the mean of the eyes; a list is averaged place by place)", "", "| row | real, or what is published | " + " | ".join(short[n] for n in names) + " |", "|---|---|" + "---|" * len(names)]
for start, title in ROWS:
    real = pick(next(iter(tables.values())), start)[0]
    cells = [mean_cell([pick(tables[(n, s)], start)[1] for s in done]) for n in names]
    lines.append(f"| {title} | {real[:110]} | " + " | ".join(cells) + " |")
    result[title] = {n: {s: pick(tables[(n, s)], start)[1] for s in seeds if (n, s) in tables} for n in names}
lines.append("")
for s in seeds:
    have = [n for n in names if (n, s) in tables]
    if not have:
        continue
    lines += [f"**Eye {s}**", "", "| row | " + " | ".join(short[n] for n in have) + " |", "|---|" + "---|" * len(have)]
    for start, title in ROWS:
        lines.append(f"| {title} | " + " | ".join(pick(tables[(n, s)], start)[1] for n in have) + " |")
    lines.append("")
(HERE / "tables" / "octa.md").write_text("\n".join(lines) + "\n")
(HERE / "results_octa.json").write_text(json.dumps(result, indent=1))
print("\n".join(lines))
