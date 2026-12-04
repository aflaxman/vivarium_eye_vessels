"""The harness's quick tables of several networks side by side, row by row as the harness wrote them
(work/harness_out/NAME.md), with the mean of the eyes of a variant where a cell is a plain number or a list of
numbers separated by " / " or ";".

    py.sh code/octa_table.py OUT.md SEEDS VARIANT [VARIANT ...]     e.g.  tables/octa.md 6001,6002 base ref40_f15_tm1_nt
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
out, seeds, names = sys.argv[1], sys.argv[2].split(","), sys.argv[3:]


def rows_of(path: Path) -> dict:
    rows, section = {}, ""
    for line in path.read_text().splitlines():
        if line.startswith("### "):
            section = line[4:].strip()
        elif line.startswith("|") and not line.startswith("|---") and not line.startswith("| quantity"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) >= 3:
                rows[(section, cells[0])] = (cells[1], cells[2])
    return rows


def mean_cell(cells: list[str]) -> str:
    parts = [re.split(r"( / |; )", c) for c in cells]
    if len({len(p) for p in parts}) != 1:
        return " | ".join(cells)
    merged = []
    for i in range(len(parts[0])):
        piece = [p[i] for p in parts]
        if i % 2 == 1:
            merged.append(piece[0])
            continue
        try:
            values = [float(v) for v in piece]
        except ValueError:
            return " and ".join(cells)
        decimals = max(len(v.split(".")[1]) if "." in v else 0 for v in piece)
        merged.append(f"{sum(values) / len(values):.{max(decimals, 1) if len(values) > 1 else decimals}f}")
    return "".join(merged)


tables = {(n, s): rows_of(HERE / "work" / "harness_out" / f"{n}_{s}.md") for n in names for s in seeds if (HERE / "work" / "harness_out" / f"{n}_{s}.md").exists()}
first = next(iter(tables.values()))
lines, section = [], None
for key, (real, _) in first.items():
    if key[0] != section:
        section = key[0]
        lines += ["", f"### {section}", "", "| quantity | real, or what is published | " + " | ".join(f"`{n}`: mean of eyes {', '.join(s for s in seeds if (n, s) in tables)} (each eye)" for n in names) + " |", "|---|---|" + "---|" * len(names)]
    cells = []
    for n in names:
        per_eye = [tables[(n, s)][key][1] for s in seeds if (n, s) in tables and key in tables[(n, s)]]
        cells.append(f"{mean_cell(per_eye)} ({'; '.join(per_eye)})" if len(per_eye) > 1 else (per_eye[0] if per_eye else ""))
    lines.append(f"| {key[1]} | {real} | " + " | ".join(cells) + " |")
Path(out).write_text("\n".join(lines).lstrip() + "\n")
print(Path(out).read_text())
