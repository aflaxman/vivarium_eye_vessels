"""The tracer beside the hand tracings as tables for the report (from out/tracer_giarratano.json).

    python tracer_table.py      -> out/tracer_table.md, out/tracer_by_cut.md

Medians with the quartiles of the 24 regions of the development part that lie beside the fovea
(regions 1, 6, 13, 17, 22 and 27 lie on it and are left out here).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent.parent / "out"


def cell(values: list, digits: int) -> str:
    v = np.array([x for x in values if x is not None and np.isfinite(x)], dtype=float)
    return f"{np.median(v):.{digits}f} ({np.quantile(v, 0.25):.{digits}f} to {np.quantile(v, 0.75):.{digits}f})" if v.size else "-"


def main() -> None:
    data = json.loads((OUT / "tracer_giarratano.json").read_text())
    regions = [r for r in data["regions"] if not r["on_fovea"]]
    rows = [
        ("length of line (mm/mm2)", "length_mm_per_mm2", 1),
        ("free ends per mm", "ends_per_mm", 2),
        ("length in links", "share_in_links", 3),
        ("length in spurs", "share_in_spurs", 3),
        ("length in islands", "share_in_islands", 3),
        ("largest piece, share of the length", "largest_piece_share", 3),
        ("fork pixels per mm", "junction_pixels_per_mm", 2),
        ("cells per mm2 (redrawn 2 px wide)", "cells_per_mm2", 0),
        ("median area of a cell (um2)", "cell_area_median_um2", 0),
        ("share of the ground inside cells", "share_of_ground_in_cells", 3),
    ]
    lines = [f"| {len(regions)} regions beside the fovea | hand tracing | tracer (crests at 0.25 W) | harness filter, thinned |", "|---|---|---|---|"]
    for text, key, digits in rows:
        lines.append(f"| {text} | " + " | ".join(cell([r[who].get(key) for r in regions], digits) for who in ("hand", "tracer", "filter")) + " |")
    lines.append("| stroke of the drawing (um) | " + cell([r["hand"].get("stroke_width_um") for r in regions], 1) + " | 2 px by rule | " + cell([r["filter"].get("stroke_width_um") for r in regions], 1) + " |")
    for tol in ("1px", "2px"):
        lines.append(f"| centre lines against the hand's within {tol[0]} px: precision, recall | | " + " | ".join(cell([r[f"{who}_vs_hand_{tol}"]["precision"] for r in regions], 3) + ", " + cell([r[f"{who}_vs_hand_{tol}"]["recall"] for r in regions], 3) for who in ("tracer", "filter")) + " |")
    diff = [
        ("share of the hand's length with no tracer line within 15 um", "hand_only_share", 3),
        ("of that, in pieces under 40 um", "hand_only_share_in_stretches_under_40um", 3),
        ("median length of such a piece (um)", "hand_only_stretch_median_um", 0),
        ("brightness of the picture under those strokes (W)", "brightness_under_hand_only", 3),
        ("brightness under the strokes that the tracer has too (W)", "brightness_under_matched_hand", 3),
        ("brightness where neither draws a line (W)", "floor_under_no_line", 3),
        ("share of the tracer's length that the hand does not have", "tracer_only_share", 3),
        ("brightness on those tracer lines (W)", "brightness_on_tracer_only", 3),
    ]
    lines.append("")
    lines.append("| how the two differ | median (quartiles) |")
    lines.append("|---|---|")
    for text, key, digits in diff:
        lines.append(f"| {text} | {cell([r['difference'].get(key) for r in regions], digits)} |")
    (OUT / "tracer_table.md").write_text("\n".join(lines) + "\n")

    cuts = ["0.2", "0.25", "0.3", "0.35", "0.4", "0.5"]
    by = [f"| the same {len(regions)} regions traced at | " + " | ".join(f"{c} W" for c in cuts) + " | hand tracing |", "|---|" + "---|" * (len(cuts) + 1)]
    for text, key, digits in (("length of line (mm/mm2)", "length_mm_per_mm2", 1), ("free ends per mm", "ends_per_mm", 1), ("length in links", "share_in_links", 2), ("share of the picture inside cells", "share_of_picture_in_cells", 3)):
        by.append(f"| {text} | " + " | ".join(f"{np.median([r['tracer_by_cut'][c][key] for r in regions]):.{digits}f}" for c in cuts) + f" | {np.median([r['hand'][key] for r in regions]):.{digits}f} |")
    (OUT / "tracer_by_cut.md").write_text("\n".join(by) + "\n")
    print("\n".join(lines))
    print("\n".join(by))


if __name__ == "__main__":
    main()
