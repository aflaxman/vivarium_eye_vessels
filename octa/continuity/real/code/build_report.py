"""Put the report together: the text of code/report_text.md with its tables filled in from the files
of out/ (so that no number of a table is copied by hand).

    python build_report.py        -> ../report.md, and out/report_tables.json (the cells, for other uses)

Placeholders of the text: [[main:TITLE]] a short table of the device and slab TITLE of out/tables.md;
[[rows:TITLE|label; label; ...]] chosen rows of that table; [[pairs]] the pairs table;
[[pairs:label; ...]] chosen rows of it; [[file:NAME]] a fragment kept in out/.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
OUT = HERE / "out"

# (section, label of out/tables.md, label in the report)
MAIN_ROWS = [
    ("CLOSED CELLS", "closed share, the rater's rule (enlarged twice, cut 0.4 W)", "share of the dark ground in closed cells, the rater's rule (enlarged twice, cut 0.4 W)"),
    ("CLOSED CELLS", "closed share, native grid, cut 0.25 W", "closed share on the native grid, cut 0.25 W"),
    ("CLOSED CELLS", "closed share, native grid, cut 0.3 W", "closed share, cut 0.3 W"),
    ("CLOSED CELLS", "closed share, native grid, cut 0.4 W", "closed share, cut 0.4 W"),
    ("CLOSED CELLS", "after a 3 x 3 closing, cut 0.4 W", "closed share, cut 0.4 W, after a 3 x 3 closing"),
    ("CLOSED CELLS", "cut below which half of the ground is closed (W)", "cut below which half of the ground is closed (W)"),
    ("THE LINE", "length of line at 0.2 W (mm/mm2)", "length of line at 0.2 W (mm/mm2)"),
    ("THE LINE", "length of line at 0.3 W (mm/mm2)", "length of line at 0.3 W"),
    ("THE LINE", "length of line at 0.4 W (mm/mm2)", "length of line at 0.4 W"),
    ("THE LINE", "length of line at 0.5 W (mm/mm2)", "length of line at 0.5 W"),
    ("THE LINE", "free ends per mm at 0.3 W", "free ends per mm of line at 0.3 W"),
    ("THE LINE", "free ends per mm at 0.4 W", "free ends per mm of line at 0.4 W"),
    ("THE LINE", "largest piece, share of length, 0.3 W", "largest piece, share of the length, 0.3 W"),
    ("THE LINE", "unbroken run that holds a point of the line, 0.4 W (um)", "unbroken run that holds a point of the line, 0.4 W (um)"),
    ("THE LINE", "median run, 0.4 W (um)", "median run, 0.4 W (um)"),
    ("THE LINE", "median gap along a strand, 0.4 W (um)", "median gap along a strand, 0.4 W (um)"),
    ("THE LINE", "length in links / spurs / islands, 0.3 W", "length in links / spurs / islands, 0.3 W"),
    ("THE LINE", "length in links / spurs / islands, 0.4 W", "length in links / spurs / islands, 0.4 W"),
    ("BEADING", "SD of the beading over the mean brightness", "beading: SD from pixel to pixel over the mean"),
    ("BEADING", "autocorrelation at 1 px (white along the line: 0.10; beads of SD 1.5 px: 0.73)", "beading: autocorrelation at 1 px"),
    ("WHERE", "strands with a mean of 0.3 W and more: their mean brightness", "brightness of the lines (strands of 0.3 W and more; W)"),
    ("WHERE", "SD between strands", "its SD between lines (W)"),
    ("WHERE", "SD along a strand over 90 um and more, above the leak of the beading", "its SD along a line over 90 um and more (W)"),
    ("WHERE", "SD from pixel to pixel", "its SD from pixel to pixel (W)"),
    ("AT EQUAL LENGTH OF LINE (the cut at which 15", "that cut (W)", "cut at which 15 mm/mm2 of line are seen (W)"),
    ("AT EQUAL LENGTH OF LINE (the cut at which 15", "free ends per mm there", "free ends per mm at that cut"),
    ("AT EQUAL LENGTH OF LINE (the cut at which 15", "largest piece, share of length, there", "largest piece at that cut"),
    ("AT EQUAL LENGTH OF LINE (the cut at which 15", "closed share of the ground there", "closed share at that cut"),
    ("AT EQUAL LENGTH OF LINE (the cut at which 15", "the same after a 3 x 3 closing", "closed share at that cut after a 3 x 3 closing"),
    ("AT EQUAL LENGTH OF LINE (the cut at which 15", "closed share at that matched cut (native grid)", "closed share at the rater's cut when the lines are as bright against white as the real set's (cut 0.4 W x own cut for 15 mm/mm2 / the real set's)"),
    ("AT EQUAL LENGTH OF LINE (the cut at which 15", "closed share at that matched cut after a 3 x 3 closing", "the same after a 3 x 3 closing"),
    ("AT EQUAL LENGTH OF LINE (14", "length in links there", "length in links where 14 mm/mm2 are seen"),
    ("AT EQUAL LENGTH OF LINE (14", "length in islands there", "length in islands where 14 mm/mm2 are seen"),
    ("AT EQUAL LENGTH OF LINE (14", "brightness in a gap over the runs beside it, there", "brightness in a gap over the runs beside it, where 14 mm/mm2 are seen"),
    ("THE TRACER", "traced length (mm/mm2)", "tracer (0.25 W): length (mm/mm2)"),
    ("THE TRACER", "free ends per mm", "tracer: free ends per mm"),
    ("THE TRACER", "length in links / spurs / islands", "tracer: links / spurs / islands"),
    ("THE TRACER", "fork pixels per mm of traced line", "tracer: fork pixels per mm"),
    ("THE TRACER", "share of the ground of the whole picture inside cells", "tracer: ground inside cells of the redrawn net"),
    ("THE BED", "alignment between strands, 300 um blocks, 0.3 W", "alignment between strands in 300 um blocks, 0.3 W"),
    ("THE BED", "distance to the next line across, 0.3 W (um, median)", "distance to the next line across, 0.3 W (um)"),
    ("CLOSED CELLS", "cell diameter at 0.3 W (um)", "diameter of a closed cell at 0.3 W (um)"),
    ("THE FLOOR", "floor level (W)", "floor level (W)"),
    ("THE FLOOR", "grain of the floor (W)", "grain of the floor (W)"),
    ("THE FLOOR", "share of black pixels", "black pixels, share"),
    ("THE FLOOR", "specks per mm2 at 0.4 W", "specks per mm2 at 0.4 W"),
    ("THE OTHER SLAB", "ends (0.4 W) with a line of the other slab ahead within 30 um", "free ends (0.4 W) with a line of the other slab ahead within 30 um"),
    ("THE OTHER SLAB", "the same sideways", "free ends with a line of the other slab within 30 um sideways"),
]


def parse(path: Path) -> dict:
    """title -> (columns, {(section, label): {column: cell}}, order of the keys)."""
    out: dict = {}
    for block in path.read_text().split("\n### ")[1:]:
        lines = block.splitlines()
        table = [l for l in lines[1:] if l.startswith("|")]
        if len(table) < 3:
            continue
        head = [h.strip() for h in table[0].strip().strip("|").split("|")]
        cells: dict = {}
        section = ""
        for l in table[2:]:
            parts = [c.strip() for c in l.strip().strip("|").split("|")]
            if parts[0].startswith("**"):
                section = parts[0].strip("*")
                continue
            cells.setdefault((section, parts[0]), dict(zip(head[1:], parts[1:])))
        out[lines[0].strip()] = (head[1:], cells)
    return out


def find(cells: dict, section: str, label: str):
    for (sec, lab), row in cells.items():
        if sec.startswith(section) and lab == label:
            return row
    return None


def short(column: str) -> str:
    return column.replace("rendered: ", "chain, ").replace(", training folders", "").replace(", Good", "")


def main_table(tables: dict, title: str, drop: tuple = ()) -> str:
    key = [t for t in tables if t.startswith(title)][0]
    columns, cells = tables[key]
    columns = [c for c in columns if not any(d in c for d in drop)]
    lines = ["| quantity | " + " | ".join(short(c) for c in columns) + " |", "|---|" + "---|" * len(columns)]
    for section, label, text in MAIN_ROWS:
        row = find(cells, section, label)
        if row is None or all(row.get(c, "-") in ("-", "") for c in columns):
            continue
        lines.append(f"| {text} | " + " | ".join(row.get(c, "-") for c in columns) + " |")
    return "\n".join(lines)


def chosen_rows(tables: dict, title: str, labels: list[str], drop: tuple = ()) -> str:
    key = [t for t in tables if t.startswith(title)][0]
    columns, cells = tables[key]
    columns = [c for c in columns if not any(d in c for d in drop)]
    lines = ["| quantity | " + " | ".join(short(c) for c in columns) + " |", "|---|" + "---|" * len(columns)]
    for wanted in labels:
        section, _, label = wanted.rpartition("::")
        hits = [(k, row) for k, row in cells.items() if k[1] == label.strip() and k[0].startswith(section.strip())]
        if not hits:
            raise SystemExit(f"no row '{wanted}' in '{key}'")
        (sec, lab), row = hits[0]
        lines.append(f"| {lab} | " + " | ".join(row.get(c, "-") for c in columns) + " |")
    return "\n".join(lines)


def build() -> None:
    tables = parse(OUT / "tables.md")
    pair_tables = parse(OUT / "pairs_tables.md") if (OUT / "pairs_tables.md").exists() else {}
    text = (Path(__file__).resolve().parent / "report_text.md").read_text()

    def fill(match: re.Match) -> str:
        kind, _, arg = match.group(1).partition(":")
        if kind == "main":
            title, _, drop = arg.partition("|")
            return main_table(tables, title.strip(), tuple(d.strip() for d in drop.split(";") if d.strip()))
        if kind == "rows":
            title, _, rest = arg.partition("|")
            labels, _, drop = rest.partition("||")
            return chosen_rows(tables, title.strip(), [l.strip() for l in labels.split(";") if l.strip()], tuple(d.strip() for d in drop.split(";") if d.strip()))
        if kind == "pairs":
            title, _, rest = arg.partition("|")
            labels, _, drop = rest.partition("||")
            return chosen_rows(pair_tables, title.strip(), [l.strip() for l in labels.split(";") if l.strip()], tuple(d.strip() for d in drop.split(";") if d.strip()))
        if kind == "file":
            return (OUT / arg.strip()).read_text().strip()
        raise SystemExit(f"unknown placeholder {match.group(0)}")

    report = text
    for _ in range(4):  # a fragment may hold placeholders of its own
        if "[[" not in report:
            break
        report = re.sub(r"\[\[(.+?)\]\]", fill, report, flags=re.S)
    (HERE / "report.md").write_text(report)
    cells_out = {title: {f"{sec} :: {lab}": row for (sec, lab), row in cells.items()} for title, (_, cells) in {**tables, **pair_tables}.items()}
    (OUT / "report_tables.json").write_text(json.dumps(cells_out, indent=1) + "\n")
    print(HERE / "report.md", len(report.splitlines()), "lines")


if __name__ == "__main__":
    build()
