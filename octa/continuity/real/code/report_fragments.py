"""Tables of the report that run across devices: one line per set, one column per quantity, every cell
taken from out/tables.md (made by tables.py).

    python report_fragments.py      -> out/equal_length_rows.md, length_rows.md, equal14_rows.md,
                                       bead_rows.md, tracer_rows.md, bed_rows.md
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_report as br

OUT = br.OUT
SUP = [("Triton", "triton_3mm, superficial"), ("PLEX Elite", "plex_3mm, superficial"), ("AngioVue", "angiovue_3mm, superficial")]
DEEP = [("Triton", "triton_3mm, deep"), ("PLEX Elite", "plex_3mm, deep"), ("AngioVue", "angiovue_3mm, deep")]
REGIONS = [("AngioVue regions", "angiovue regions of 0.9 mm, superficial, beside")]


def lines_for(tables: dict, groups: list, slab: str, columns: list[tuple[str, str, str]], units: bool = False) -> list[str]:
    """One line per column of each group's table (a real set or a design of the chain)."""
    out = []
    for device, title in groups:
        key = [t for t in tables if t.startswith(title)][0]
        names, cells = tables[key]
        for name in names:
            if "units" in name and not units:
                continue
            label = f"{device}{', ' + slab if slab else ''}, {br.short(name).replace('real: ', 'real, ')}"
            row = []
            for section, wanted, _ in columns:
                found = br.find(cells, section, wanted)
                row.append(found.get(name, "-") if found else "-")
            out.append(f"| {label} | " + " | ".join(row) + " |")
    return out


def table(tables: dict, groups_slabs: list, columns: list[tuple[str, str, str]], first: str = "set", units: bool = False) -> str:
    head = [f"| {first} | " + " | ".join(c[2] for c in columns) + " |", "|---|" + "---|" * len(columns)]
    body = []
    for groups, slab in groups_slabs:
        body += lines_for(tables, groups, slab, columns, units)
    return "\n".join(head + body) + "\n"


def main() -> None:
    t = br.parse(OUT / "tables.md")
    e15 = "AT EQUAL LENGTH OF LINE (the cut at which 15"
    e14 = "AT EQUAL LENGTH OF LINE (14"
    everything = [(SUP, "superficial"), (DEEP, "deep"), (REGIONS, "")]
    (OUT / "equal_length_rows.md").write_text(table(t, everything, [
        (e15, "that cut (W)", "cut (W)"), (e15, "free ends per mm there", "free ends per mm"), (e15, "largest piece, share of length, there", "largest piece"),
        (e15, "share of the picture that is bright there", "bright pixels, share"), (e15, "closed share of the ground there", "closed share"), (e15, "the same after a 3 x 3 closing", "after a 3 x 3 closing"),
    ], first="at the cut that leaves 15 mm/mm2 of line"))  # fmt: skip
    (OUT / "matched_rows.md").write_text(table(t, [(SUP, "superficial"), (DEEP, "deep")], [
        ("CLOSED CELLS", "closed share, the rater's rule (enlarged twice, cut 0.4 W)", "closed share, the rater's rule (0.4 W)"), ("CLOSED CELLS", "closed share, native grid, cut 0.4 W", "native grid, 0.4 W"),
        (e15, "the cut that is to this picture what 0.4 W is to the real set (0.4 W x its cut for 15 mm/mm2 / the real set's)", "matched cut (W)"), (e15, "closed share at that matched cut (native grid)", "closed share at the matched cut"),
        (e15, "closed share at that matched cut after a 3 x 3 closing", "after a 3 x 3 closing"),
    ], units=True))  # fmt: skip
    (OUT / "length_rows.md").write_text(table(t, [(SUP, "superficial"), (REGIONS, ""), (DEEP, "deep")], [
        ("THE LINE", "length of line at 0.2 W (mm/mm2)", "length of line at 0.2 W (mm/mm2)"), ("THE LINE", "length of line at 0.3 W (mm/mm2)", "0.3 W"), ("THE LINE", "length of line at 0.4 W (mm/mm2)", "0.4 W"),
        ("THE LINE", "length of line at 0.5 W (mm/mm2)", "0.5 W"), (e15, "that cut (W)", "cut that leaves 15 mm/mm2 (W)"), ("THE LINE", "cut at which 10 mm/mm2 are left (W)", "cut that leaves 10 mm/mm2 (W)"),
    ], units=True))  # fmt: skip
    (OUT / "equal14_rows.md").write_text(table(t, [(SUP, "superficial"), (REGIONS, "")], [
        (e14, "length in links there", "length in links"), (e14, "length in spurs there", "in spurs"), (e14, "length in islands there", "in islands"),
        (e15, "largest piece, share of length, there", "largest piece (at 15 mm/mm2)"), (e14, "brightness in a gap over the runs beside it, there", "brightness in a gap over the runs beside it"),
        (e14, "mean gap along a strand there (um)", "mean gap (um)"), (e14, "ends with line ahead within 30 um there", "free ends with line ahead within 30 um"), (e14, "the same sideways", "the same sideways"),
    ]))  # fmt: skip
    bead = "BEADING"
    (OUT / "bead_rows.md").write_text(table(t, everything, [
        (bead, "SD of the beading over the mean brightness", "SD from pixel to pixel over the mean"), (bead, "autocorrelation at 1 px (white along the line: 0.10; beads of SD 1.5 px: 0.73)", "autocorrelation at 1 px (white 0.10; beads of 35 um 0.73)"),
        (bead, "autocorrelation at 2 px (white: -0.24; beads of SD 1.5 px: 0.12)", "at 2 px (white -0.24; beads of 35 um 0.12)"),
    ]))  # fmt: skip
    tr = "THE TRACER"
    (OUT / "tracer_rows.md").write_text(table(t, everything, [
        (tr, "traced length (mm/mm2)", "traced length (mm/mm2)"), (tr, "free ends per mm", "free ends per mm"), (tr, "length in links / spurs / islands", "links / spurs / islands"),
        (tr, "largest piece, share of length", "largest piece"), (tr, "fork pixels per mm of traced line", "fork pixels per mm"), (tr, "traced length in links shorter than 60 um", "length in links under 60 um"),
        (tr, "cells per mm2 of the whole picture, redrawn 2 px wide", "cells per mm2"), (tr, "share of the ground of the whole picture inside cells", "ground inside cells"),
    ], units=True))  # fmt: skip
    (OUT / "bed_rows.md").write_text(table(t, [(SUP, "superficial"), (DEEP, "deep")], [
        ("THE BED", "distance to the next line across, 0.3 W (um, median)", "next line across (um)"), ("CLOSED CELLS", "cell diameter at 0.3 W (um)", "closed cell at 0.3 W (um)"),
        ("THE BED", "alignment between strands, 300 um blocks, 0.3 W", "alignment between strands"), ("THE FLOOR", "floor level (W)", "floor level (W)"), ("THE FLOOR", "grain of the floor (W)", "grain (W)"),
        ("THE FLOOR", "share of black pixels", "black pixels"), ("THE FLOOR", "specks per mm2 at 0.4 W", "specks per mm2 at 0.4 W"),
        ("THE OTHER SLAB", "ends (0.4 W) with a line of the other slab ahead within 30 um", "free ends with a line of the other slab ahead within 30 um"), ("THE OTHER SLAB", "the same sideways", "sideways"),
    ], units=True))  # fmt: skip
    spread = "WHERE"
    if br.find(t[[k for k in t if k.startswith("triton_3mm, superficial")][0]][1], spread, "SD between strands"):
        (OUT / "spread_rows.md").write_text(table(t, everything, [
            (spread, "strands with a mean of 0.3 W and more: their mean brightness", "mean brightness of the lines (W)"), (spread, "SD between strands", "SD between lines (W)"),
            (spread, "SD along a strand over 90 um and more, above the leak of the beading", "SD along a line, slow (W)"), (spread, "SD from pixel to pixel", "SD from pixel to pixel (W)"),
            (spread, "mean brightness of a strand: 10th percentile of the length", "strand means: 10th percentile"), (spread, "mean brightness of a strand: median", "median"), (spread, "mean brightness of a strand: 90th percentile", "90th percentile"),
        ]))  # fmt: skip
    print("fragments written")


if __name__ == "__main__":
    main()
