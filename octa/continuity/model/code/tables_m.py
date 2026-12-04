"""Targets of the colleague's report, real beside rendered, per device, slab and model variant.

    python tables_m.py [DEVICE ...]      -> out/targets.json, out/targets.md (tables of numbers; no picture)

The rows are the colleague's own (continuity/real/code/tables.py: `value`, `at_length`, `at_length_main`,
`matched_cut`, `load`), read from the measured pictures of both sides. A cell: median over eyes (SD between
eyes; n).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent.parent
OCTA = HERE.parents[1]
sys.path.insert(0, str(OCTA / "continuity" / "real" / "code"))
import tables as ct  # noqa: E402  (the colleague's)

OUT = HERE / "out"
TARGETS = [
    # (target, label, key, digits)
    ("1", "cut that leaves 15 mm/mm2 of line (W)", ("at_length", 15.0, "cut"), 3),
    ("1", "length of line at 0.2 W (mm/mm2)", ("by_cut_length_mm_per_mm2", 0.2), 1),
    ("1", "length of line at 0.3 W", ("by_cut_length_mm_per_mm2", 0.3), 1),
    ("1", "length of line at 0.4 W", ("by_cut_length_mm_per_mm2", 0.4), 1),
    ("1", "length of line at 0.5 W", ("by_cut_length_mm_per_mm2", 0.5), 1),
    ("2", "closed share, the rater's rule (enlarged twice, 0.4 W)", "cc_rater_rule", 3),
    ("2", "closed share at the rater's cut with the brightness of the lines matched", "closed_at_matched_cut", 3),
    ("3", "free ends per mm at the cut that leaves 15 mm/mm2", ("at_length", 15.0, "by_cut_ends_per_mm"), 1),
    ("3", "free ends per mm at the cut that leaves 10 mm/mm2", ("at_length", 10.0, "by_cut_ends_per_mm"), 1),
    ("3", "free ends per mm at 0.4 W", ("by_cut_ends_per_mm", 0.4), 1),
    ("4", "closed share at the cut that leaves 15 mm/mm2", ("at_length", 15.0, "cc_closed"), 3),
    ("4", "the same after a 3 x 3 closing", ("at_length", 15.0, "cc_closed_close1"), 3),
    ("5", "length in links at 14 mm/mm2", ("at_length_main", 14.0, "share_in_links"), 3),
    ("5", "length in spurs at 14 mm/mm2", ("at_length_main", 14.0, "share_in_spurs"), 3),
    ("5", "length in islands at 14 mm/mm2", ("at_length_main", 14.0, "share_in_islands"), 3),
    ("5", "largest piece, share of length, at 15 mm/mm2", ("at_length", 15.0, "by_cut_largest_piece_share"), 3),
    ("5", "brightness in a gap over the runs beside it, at 14 mm/mm2", ("at_length_main", 14.0, "gap_depth_median"), 3),
    ("6", "beading: SD over the mean brightness", "bead_cv", 3),
    ("6", "beading: autocorrelation at 1 px", "bead_r1", 3),
    ("6", "beading: autocorrelation at 2 px", "bead_r2", 3),
    ("7", "SD of the mean brightness between lines (W)", "spread_lines_sd_between", 3),
    ("7", "SD along a line, slow, above the leak (W)", "spread_lines_sd_slow_excess", 3),
    ("7", "mean brightness of a strand: 10th percentile over median", ("ratio", "strand_mean_q10", "strand_mean_q50"), 3),
    ("7", "mean brightness of a strand: 90th percentile over median", ("ratio", "strand_mean_q90", "strand_mean_q50"), 3),
    ("8", "floor level (W)", "floor_level", 3),
    ("8", "grain of the floor (W)", "floor_grain", 3),
    ("8", "share of black pixels", "black_share", 3),
    ("8", "specks per mm2 at 0.4 W", "specks_per_mm2_0.4", 0),
    ("9", "tracer (0.25 W): free ends per mm", "tr_ends_per_mm", 2),
    ("9", "tracer: share of the length in links", "tr_share_in_links", 3),
    ("9", "tracer: length (mm/mm2)", "tr_length_mm_per_mm2", 1),
    ("12", "alignment between strands, 300 um blocks, 0.3 W", "alignment_between_300@0.3", 3),
    ("12", "closed cell at 0.3 W: diameter (um)", ("cc_cell_diameter_um", 0.3), 1),
    ("-", "judge: capillary ridges over V", "judge_ridge_brightness_rel", 3),
    ("-", "judge: beading of ridges, CV", "judge_ridge_beading_cv", 3),
    ("-", "judge: grain of wide vessels, CV", "judge_wide_grain_cv", 3),
    ("-", "judge: skeleton (mm/mm2)", "judge_skeleton_mm_per_mm2", 1),
    ("-", "judge: median grey over V", "judge_grey_p50_rel", 3),
]
REAL = {"triton_3mm": [("OCTAGON", "measured__real__triton_3mm.jsonl"), ("Cardiff", "measured__real__cardiff.jsonl")],
        "angiovue_3mm": [("ROSE-1 training folders", "measured__real__rose1.jsonl")],
        "plex_3mm": [("AROMA", "measured__real__plex_3mm.jsonl")]}


def value(row: dict, key):
    if isinstance(key, tuple) and key[0] == "ratio":
        a, b = row.get(key[1]), row.get(key[2])
        return None if a is None or b is None or not b else a / b
    return ct.value(row, key)


def columns(device: str, slab: str, variants: list[str] | None = None, designs: tuple = ("lobules", "sprouts", "units"), eyes: tuple | None = None) -> dict:
    cols: dict = {}
    for label, name in REAL[device]:
        rows = [r for r in ct.load(name) if r.get("tile") is None and r["slab"] == slab]
        if rows:
            cols[f"real: {label}"] = rows
    path = OUT / f"models__{device}.jsonl"
    mine = [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []
    names = variants or sorted({r["variant"] for r in mine})
    for v in names:
        rows = [r for r in mine if r["variant"] == v and r["slab"] == slab and r["design"] in designs and (eyes is None or r["eye"] in eyes)]
        if rows:
            cols[v] = rows
    real_label = next(iter(cols)) if cols and next(iter(cols)).startswith("real") else None
    if real_label:
        ct.matched_cut(cols, real_label)
    return cols


def cell(rows: list[dict], key, digits: int) -> str:
    s = ct.stats([value(r, key) for r in rows])
    if s["n"] == 0:
        return "-"
    few = f"; n {s['n']}" if s["n"] < len(rows) else ""
    return f"{s['median']:.{digits}f}" + (f" ({s['sd']:.{digits}f}{few})" if s["n"] > 1 else few)


def table(device: str, slab: str, **kwargs) -> tuple[list, dict]:
    cols = columns(device, slab, **kwargs)
    lines = ["| target | quantity | " + " | ".join(f"{name} (n {len(rows)})" for name, rows in cols.items()) + " |", "|---|---|" + "---|" * len(cols)]
    data = {}
    for target, label, key, digits in TARGETS:
        cells = [cell(rows, key, digits) for rows in cols.values()]
        if all(c == "-" for c in cells):
            continue
        lines.append(f"| {target} | {label} | " + " | ".join(cells) + " |")
        data[label] = {name: ct.stats([value(r, key) for r in rows]) for name, rows in cols.items()}
    return lines, data


if __name__ == "__main__":
    devices = sys.argv[1:] or ["angiovue_3mm", "triton_3mm"]
    text, allof = [], {}
    for device in devices:
        for slab in ("superficial", "deep", "all"):
            lines, data = table(device, slab)
            if len(lines) > 2:
                text += [f"### {device}, {slab}", ""] + lines + [""]
                allof[f"{device}/{slab}"] = data
    (OUT / "targets.md").write_text("\n".join(text) + "\n")
    (OUT / "targets.json").write_text(json.dumps(allof, indent=1, default=float) + "\n")
    print("\n".join(text))
