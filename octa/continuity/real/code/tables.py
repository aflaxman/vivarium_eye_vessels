"""Tables of the measured pictures: real beside rendered, per device and slab, with the spread between eyes.

    python tables.py            -> out/summary.json, out/tables.md

A cell is "median (SD between eyes; n)". Real sets: one eye is one scan. Rendered: per design, the
eight eyes 6001 to 6008 (units: eyes 2001 and 57), acquisition seed 1; the second seed is the same
tissue again and is used by the pair analysis only.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent.parent / "out"
CUTS = [0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.6, 0.7]

# (label, key or (list key, cut), digits)
ROWS = [
    ("CLOSED CELLS", None, 0),
    ("closed share, the rater's rule (enlarged twice, cut 0.4 W)", "cc_rater_rule", 3),
    ("the same after a 3 x 3 closing of the bright phase", "cc_rater_rule_close1", 3),
    ("closed share, native grid, cut 0.25 W", ("cc_closed", 0.25), 3),
    ("closed share, native grid, cut 0.3 W", ("cc_closed", 0.3), 3),
    ("closed share, native grid, cut 0.4 W", ("cc_closed", 0.4), 3),
    ("closed share, native grid, cut 0.5 W", ("cc_closed", 0.5), 3),
    ("closed share when 30 % of the ring is bright, after a 3 x 3 closing", ("cc_closed_at_fraction_close1", 0.3, "cc_fractions"), 3),
    ("after a 3 x 3 closing, cut 0.3 W", ("cc_closed_close1", 0.3), 3),
    ("after a 3 x 3 closing, cut 0.4 W", ("cc_closed_close1", 0.4), 3),
    ("after smoothing with 1 px, cut 0.4 W", ("cc_closed_smooth1", 0.4), 3),
    ("cut below which half of the ground is closed (W)", "cc_cut_of_half_closed", 3),
    ("closed share when 30 % of the ring is bright", ("cc_closed_at_fraction", 0.3, "cc_fractions"), 3),
    ("closed share when 40 % of the ring is bright", ("cc_closed_at_fraction", 0.4, "cc_fractions"), 3),
    ("share of the ring that is bright at 0.4 W", ("cc_bright_share", 0.4), 3),
    ("cell diameter at 0.3 W (um)", ("cc_cell_diameter_um", 0.3), 1),
    ("cell elongation at 0.3 W (median)", "cell_median_elongation@0.3", 2),
    ("THE LINE", None, 0),
    ("length of line at 0.2 W (mm/mm2)", ("by_cut_length_mm_per_mm2", 0.2), 1),
    ("length of line at 0.3 W (mm/mm2)", ("by_cut_length_mm_per_mm2", 0.3), 1),
    ("length of line at 0.4 W (mm/mm2)", ("by_cut_length_mm_per_mm2", 0.4), 1),
    ("length of line at 0.5 W (mm/mm2)", ("by_cut_length_mm_per_mm2", 0.5), 1),
    ("cut at which 10 mm/mm2 are left (W)", "cut_for_10mm", 3),
    ("free ends per mm at 0.3 W", ("by_cut_ends_per_mm", 0.3), 1),
    ("free ends per mm at 0.4 W", ("by_cut_ends_per_mm", 0.4), 1),
    ("free ends per mm2 at 0.4 W", ("by_cut_ends_per_mm2", 0.4), 0),
    ("largest piece, share of length, 0.3 W", ("by_cut_largest_piece_share", 0.3), 3),
    ("largest piece, share of length, 0.4 W", ("by_cut_largest_piece_share", 0.4), 3),
    ("length in pieces under 60 um, 0.4 W", ("by_cut_piece_share_under_60um", 0.4), 3),
    ("unbroken run that holds a point of the line, 0.3 W (um)", ("by_cut_run_weighted_um", 0.3), 0),
    ("unbroken run that holds a point of the line, 0.4 W (um)", ("by_cut_run_weighted_um", 0.4), 0),
    ("median run, 0.4 W (um)", ("by_cut_run_median_um", 0.4), 0),
    ("length in runs under 60 um, 0.4 W", ("by_cut_run_share_under_60um", 0.4), 3),
    ("gaps per run, 0.4 W", ("by_cut_gaps_per_run", 0.4), 2),
    ("median gap along a strand, 0.4 W (um)", ("by_cut_gap_median_um", 0.4), 0),
    ("gaps of one pixel, share, 0.4 W", "gap_share_one_pixel@0.4", 3),
    ("brightness in a gap over the runs beside it, 0.4 W", "gap_depth_median@0.4", 3),
    ("length in links / spurs / islands, 0.3 W", ("triple", "share_in_links@0.3", "share_in_spurs@0.3", "share_in_islands@0.3"), 2),
    ("length in links / spurs / islands, 0.4 W", ("triple", "share_in_links@0.4", "share_in_spurs@0.4", "share_in_islands@0.4"), 2),
    ("ends with line ahead within 60 um, 0.4 W", "ahead_within_60um@0.4", 3),
    ("the same sideways (chance)", "side_within_60um@0.4", 3),
    ("ends with line ahead within 30 um, 0.4 W", "ahead_within_30um@0.4", 3),
    ("the same sideways (chance)", "side_within_30um@0.4", 3),
    ("brightness on the crests kept at 0.3 W (W)", "crest_brightness_median@0.3", 3),
    ("its spread along the lines (CV)", "crest_brightness_cv@0.3", 3),
    ("BEADING ALONG THE LINES (strands of 15 px and more, mean 0.3 W and more; less the running mean of 9 px)", None, 0),
    ("SD of the beading over the mean brightness", "bead_cv", 3),
    ("autocorrelation at 1 px (white along the line: 0.10; beads of SD 1.5 px: 0.73)", "bead_r1", 3),
    ("autocorrelation at 2 px (white: -0.24; beads of SD 1.5 px: 0.12)", "bead_r2", 3),
    ("autocorrelation at 3 px", "bead_r3", 3),
    ("lag at which the autocorrelation is 0.2 (px)", "bead_length_px", 2),
    ("WHERE THE SPREAD OF THE BRIGHTNESS LIES (strands of 15 px and more; W)", None, 0),
    ("strands with a mean of 0.3 W and more: their mean brightness", "spread_lines_mean", 3),
    ("SD between strands", "spread_lines_sd_between", 3),
    ("SD along a strand over 90 um and more, above the leak of the beading", "spread_lines_sd_slow_excess", 3),
    ("SD from pixel to pixel", "spread_lines_sd_fast", 3),
    ("all strands (floor crests too): their mean brightness", "spread_all_mean", 3),
    ("all strands: SD between strands", "spread_all_sd_between", 3),
    ("all strands: SD along a strand, slow, above the leak", "spread_all_sd_slow_excess", 3),
    ("all strands: SD from pixel to pixel", "spread_all_sd_fast", 3),
    ("mean brightness of a strand: 10th percentile of the length", "strand_mean_q10", 3),
    ("mean brightness of a strand: median", "strand_mean_q50", 3),
    ("mean brightness of a strand: 90th percentile", "strand_mean_q90", 3),
    ("strand per area with a mean under 0.2 W (mm/mm2)", "strand_mm_per_mm2_0_0.2", 1),
    ("strand per area with a mean of 0.2 to 0.3 W", "strand_mm_per_mm2_0.2_0.3", 1),
    ("strand per area with a mean of 0.3 to 0.4 W", "strand_mm_per_mm2_0.3_0.4", 1),
    ("strand per area with a mean of 0.4 to 0.5 W", "strand_mm_per_mm2_0.4_0.5", 1),
    ("strand per area with a mean of 0.5 to 0.65 W", "strand_mm_per_mm2_0.5_0.65", 1),
    ("strand per area with a mean above 0.65 W", "strand_mm_per_mm2_0.65_9", 1),
    ("AT EQUAL LENGTH OF LINE (the cut at which 15 mm/mm2 are seen)", None, 0),
    ("that cut (W)", ("at_length", 15.0, "cut"), 3),
    ("free ends per mm there", ("at_length", 15.0, "by_cut_ends_per_mm"), 1),
    ("largest piece, share of length, there", ("at_length", 15.0, "by_cut_largest_piece_share"), 3),
    ("unbroken run that holds a point of the line, there (um)", ("at_length", 15.0, "by_cut_run_weighted_um"), 0),
    ("closed share of the ground there", ("at_length", 15.0, "cc_closed"), 3),
    ("the same after a 3 x 3 closing", ("at_length", 15.0, "cc_closed_close1"), 3),
    ("the same after a closing with radius 2", ("at_length", 15.0, "cc_closed_close2"), 3),
    ("share of the picture that is bright there", ("at_length", 15.0, "cc_bright_share"), 3),
    ("median run there (um)", ("at_length", 15.0, "by_cut_run_median_um"), 0),
    ("length in runs under 60 um there", ("at_length", 15.0, "by_cut_run_share_under_60um"), 3),
    ("gaps per run there", ("at_length", 15.0, "by_cut_gaps_per_run"), 2),
    ("median gap along a strand there (um)", ("at_length", 15.0, "by_cut_gap_median_um"), 0),
    ("length in pieces under 60 um there", ("at_length", 15.0, "by_cut_piece_share_under_60um"), 3),
    ("the cut that is to this picture what 0.4 W is to the real set (0.4 W x its cut for 15 mm/mm2 / the real set's)", "matched_cut", 3),
    ("closed share at that matched cut (native grid)", "closed_at_matched_cut", 3),
    ("closed share at that matched cut after a 3 x 3 closing", "closed_at_matched_cut_close1", 3),
    ("AT EQUAL LENGTH OF LINE (14 mm/mm2), read between the cuts 0.3, 0.4 and 0.5 W", None, 0),
    ("length in links there", ("at_length_main", 14.0, "share_in_links"), 3),
    ("length in spurs there", ("at_length_main", 14.0, "share_in_spurs"), 3),
    ("length in islands there", ("at_length_main", 14.0, "share_in_islands"), 3),
    ("length in links shorter than 60 um there", ("at_length_main", 14.0, "share_in_short_links"), 3),
    ("mean gap along a strand there (um)", ("at_length_main", 14.0, "gap_mean_um"), 1),
    ("gaps of one pixel, share, there", ("at_length_main", 14.0, "gap_share_one_pixel"), 3),
    ("brightness in a gap over the runs beside it, there", ("at_length_main", 14.0, "gap_depth_median"), 3),
    ("ends with line ahead within 30 um there", ("at_length_main", 14.0, "ahead_within_30um"), 3),
    ("the same sideways", ("at_length_main", 14.0, "side_within_30um"), 3),
    ("ends with line ahead within 60 um there", ("at_length_main", 14.0, "ahead_within_60um"), 3),
    ("the same sideways", ("at_length_main", 14.0, "side_within_60um"), 3),
    ("alignment between strands, 300 um blocks, there", ("at_length_main", 14.0, "alignment_between_300"), 3),
    ("distance to the next line across there (um, median)", ("at_length_main", 14.0, "spacing_median_um"), 1),
    ("AT EQUAL LENGTH OF LINE (the cut at which 10 mm/mm2 are seen)", None, 0),
    ("that cut (W)", ("at_length", 10.0, "cut"), 3),
    ("free ends per mm there", ("at_length", 10.0, "by_cut_ends_per_mm"), 1),
    ("largest piece, share of length, there", ("at_length", 10.0, "by_cut_largest_piece_share"), 3),
    ("closed share of the ground there", ("at_length", 10.0, "cc_closed"), 3),
    ("the same after a 3 x 3 closing", ("at_length", 10.0, "cc_closed_close1"), 3),
    ("THE TRACER (cut 0.25 W)", None, 0),
    ("traced length (mm/mm2)", "tr_length_mm_per_mm2", 1),
    ("free ends per mm", "tr_ends_per_mm", 2),
    ("length in links / spurs / islands", ("triple", "tr_share_in_links", "tr_share_in_spurs", "tr_share_in_islands"), 2),
    ("largest piece, share of length", "tr_largest_piece_share", 3),
    ("fork pixels per mm of traced line", "tr_junction_pixels_per_mm", 2),
    ("median link of the traced net (um)", "tr_link_median_um", 0),
    ("traced length in links shorter than 60 um", "tr_share_in_short_links", 3),
    ("median area of a cell of the traced net (um2)", "tr_cell_area_median_um2", 0),
    ("cells per mm2 of the whole picture, redrawn 2 px wide", "tr_cells_per_mm2", 0),
    ("share of the ground of the whole picture inside cells", "tr_share_of_ground_in_cells", 3),
    ("THE BED", None, 0),
    ("alignment in 300 um blocks, 0.3 W", "alignment_300@0.3", 3),
    ("alignment between strands, 300 um blocks, 0.3 W", "alignment_between_300@0.3", 3),
    ("alignment between strands, 150 um blocks, 0.3 W", "alignment_between_150@0.3", 3),
    ("distance to the next line across, 0.3 W (um, median)", "spacing_median_um@0.3", 1),
    ("share of those distances under 30 um", "spacing_share_under_30um@0.3", 3),
    ("THE FLOOR", None, 0),
    ("floor level (W)", "floor_level", 3),
    ("grain of the floor (W)", "floor_grain", 3),
    ("share of black pixels", "black_share", 3),
    ("median grey of the ring (W)", "grey_p50", 3),
    ("specks per mm2 at 0.4 W", "specks_per_mm2_0.4", 0),
    ("THE OTHER SLAB", None, 0),
    ("ends (0.4 W) with a line of the other slab ahead within 30 um", "other_slab_ahead_within_30um", 3),
    ("the same sideways", "other_slab_side_within_30um", 3),
    ("ends with a line of the other slab ahead within 60 um", "other_slab_ahead_within_60um", 3),
    ("the same sideways", "other_slab_side_within_60um", 3),
]


def load(name: str) -> list[dict]:
    """The measured pictures of one file, with the beading of run_beads.py joined by key and slab."""
    path = OUT / name
    rows = [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []
    for prefix, starts in (("beads__", ("bead_",)), ("spread__", ("spread_", "strand_"))):
        more_path = OUT / name.replace("measured__", prefix)
        if more_path.exists() and more_path != path:
            more = {(b["key"], b["slab"]): b for b in map(json.loads, more_path.read_text().splitlines())}
            for r in rows:
                for k, v in more.get((r["key"], r["slab"]), {}).items():
                    if k.startswith(starts):
                        r[k] = v
    return rows


def value(row: dict, key):
    if isinstance(key, str):
        return row.get(key)
    if key[0] == "triple":
        return None
    if key[0] == "at_length":
        return at_length(row, key[1], key[2])
    if key[0] == "at_length_main":
        return at_length_main(row, key[1], key[2])
    name, cut = key[0], key[1]
    axis = row.get(key[2]) if len(key) > 2 else row.get("cuts")
    series = row.get(name)
    if series is None or axis is None:
        return None
    index = [i for i, c in enumerate(axis) if abs(c - cut) < 1e-9]
    return series[index[0]] if index else None


def at_length(row: dict, target: float, name: str):
    """A by-cut curve of a picture read at the cut at which its line set is `target` mm/mm2 long
    (straight line between the two cuts that lie on either side)."""
    cuts, length = row.get("cuts"), row.get("by_cut_length_mm_per_mm2")
    series = cuts if name == "cut" else row.get(name)
    if cuts is None or length is None or series is None:
        return None
    for i in range(len(cuts) - 1):
        a, b = length[i], length[i + 1]
        if a is None or b is None or series[i] is None or series[i + 1] is None:
            continue
        if a >= target > b:
            f = (a - target) / max(a - b, 1e-12)
            if not (np.isfinite(series[i]) and np.isfinite(series[i + 1])):
                return None
            return float(series[i] + f * (series[i + 1] - series[i]))
    return None


def at_length_main(row: dict, target: float, name: str):
    """A quantity that is measured at the cuts 0.3, 0.4 and 0.5 W only, read at the cut at which the
    line set of the picture is `target` mm/mm2 long; None when that cut lies outside 0.3 to 0.5 W."""
    points = [(row.get(f"length_mm_per_mm2@{c}"), row.get(f"{name}@{c}")) for c in ("0.3", "0.4", "0.5")]
    for (a, va), (b, vb) in zip(points[:-1], points[1:]):
        if a is None or b is None or va is None or vb is None or not (np.isfinite(va) and np.isfinite(vb)):
            continue
        if a >= target > b:
            return float(va + (a - target) / max(a - b, 1e-12) * (vb - va))
    return None


def stats(values: list) -> dict:
    v = np.array([x for x in values if x is not None and np.isfinite(x)], dtype=float)
    if v.size == 0:
        return {"n": 0}
    return {"n": int(v.size), "median": float(np.median(v)), "mean": float(v.mean()), "sd": float(v.std(ddof=1)) if v.size > 1 else float("nan"), "q25": float(np.quantile(v, 0.25)), "q75": float(np.quantile(v, 0.75)), "min": float(v.min()), "max": float(v.max())}


def cell(rows: list[dict], key, digits: int) -> str:
    if isinstance(key, tuple) and key[0] == "triple":
        parts = [stats([r.get(k) for r in rows]) for k in key[1:]]
        return " / ".join(f"{p['median']:.{digits}f}" if p["n"] else "-" for p in parts)
    s = stats([value(r, key) for r in rows])
    if key == "cc_cut_of_half_closed" and rows and s["n"] < len(rows):
        # a picture that is not half closed at 0.2 W has its cut below 0.2 W (or none): it counts as "under 0.2"
        every = float(np.median([v if v is not None and np.isfinite(v) else 0.0 for v in (value(r, key) for r in rows)]))
        if every < 0.2:
            return f"under 0.2 (not half closed at 0.2 W in {len(rows) - s['n']} of {len(rows)})"
        return f"{every:.{digits}f} ({s['sd']:.{digits}f}; under 0.2 in {len(rows) - s['n']} of {len(rows)})"
    if s["n"] == 0:
        return "-"
    few = f"; n {s['n']}" if s["n"] < len(rows) else ""
    if s["n"] == 1:
        return f"{s['median']:.{digits}f}{few}"
    return f"{s['median']:.{digits}f} ({s['sd']:.{digits}f}{few})"


def groups() -> dict:
    """title -> {column -> rows}."""
    out: dict = {}
    for device, real_name, real_label in (("triton_3mm", "triton_3mm", "real: OCTAGON"), ("plex_3mm", "plex_3mm", "real: AROMA, Good"), ("angiovue_3mm", "rose1", "real: ROSE-1, training folders")):
        real = [r for r in load(f"measured__real__{real_name}.jsonl") if r.get("tile") is None]
        rendered = [r for r in load(f"measured__rendered__{device}.jsonl") if r.get("tile") is None and r.get("seed") == "s1"]
        for slab in ("superficial", "deep", "retina", "all"):
            columns = {real_label: [r for r in real if r["slab"] == slab]}
            if device == "triton_3mm" and slab == "superficial":
                columns["real: Cardiff"] = [r for r in load("measured__real__cardiff.jsonl")]
            for design in ("lobules", "sprouts", "units"):
                columns[f"rendered: {design}"] = [r for r in rendered if r["slab"] == slab and r["set"] == design]
            if any(columns.values()) and columns[real_label]:
                matched_cut(columns, real_label)
                out[f"{device}, {slab} slab, ring of 0.5 to 1.4 mm"] = columns
    # regions of 91 x 91 px, AngioVue superficial
    for tile in ("beside", "fovea"):
        columns = {
            "real: Giarratano 1 to 30": [r for r in load("measured__real__giarratano.jsonl") if r["tile"] == tile],
            "real: ROSE-1, training folders": [r for r in load("measured__real__rose1.jsonl") if r.get("tile") == tile],
        }
        rendered = [r for r in load("measured__rendered__angiovue_3mm.jsonl") if r.get("tile") == tile and r.get("seed") == "s1"]
        for design in ("lobules", "sprouts", "units"):
            columns[f"rendered: {design}"] = [r for r in rendered if r["set"] == design]
        out[f"angiovue regions of 0.9 mm, superficial, {'beside the fovea' if tile == 'beside' else 'on the fovea'}"] = columns
    return out


FLOOR_LABELS = (
    "closed share, the rater's rule (enlarged twice, cut 0.4 W)",
    "closed share, native grid, cut 0.25 W",
    "closed share, native grid, cut 0.3 W",
    "closed share, native grid, cut 0.4 W",
    "after a 3 x 3 closing, cut 0.4 W",
    "cut below which half of the ground is closed (W)",
    "length of line at 0.3 W (mm/mm2)",
    "length of line at 0.4 W (mm/mm2)",
    "cut at which 10 mm/mm2 are left (W)",
    "free ends per mm at 0.3 W",
    "free ends per mm at 0.4 W",
    "largest piece, share of length, 0.3 W",
    "unbroken run that holds a point of the line, 0.4 W (um)",
    "median gap along a strand, 0.4 W (um)",
    "gaps of one pixel, share, 0.4 W",
    "length in links / spurs / islands, 0.3 W",
    "brightness on the crests kept at 0.3 W (W)",
    "its spread along the lines (CV)",
    "free ends per mm there",
    "closed share of the ground there",
    "free ends per mm",
    "share of the ground of the whole picture inside cells",
    "floor level (W)",
    "grain of the floor (W)",
    "share of black pixels",
    "specks per mm2 at 0.4 W",
)


def matched_cut(columns: dict, real_label: str) -> None:
    """What the rater's cut would show if the lines of a picture were as bright against white as those
    of the real set: the closed share of the picture at the cut 0.4 W x (its own cut that leaves 15
    mm/mm2) / (the median of that cut in the real set), read from its curve over the cuts. For a
    picture of the real set this is its closed share near 0.4 W."""
    own = [at_length(r, 15.0, "cut") for r in columns[real_label]]
    own = [c for c in own if c is not None]
    if not own:
        return
    reference = float(np.median(own))
    for rows in columns.values():
        for r in rows:
            c15, cuts, closed = at_length(r, 15.0, "cut"), r.get("cuts"), r.get("cc_closed")
            if c15 is None or cuts is None or closed is None:
                continue
            cut = 0.4 * c15 / reference
            if cuts[0] <= cut <= cuts[-1]:
                r["closed_at_matched_cut"] = float(np.interp(cut, cuts, closed))
                r["matched_cut"] = float(cut)
                closing = r.get("cc_closed_close1")
                if closing is not None:
                    r["closed_at_matched_cut_close1"] = float(np.interp(cut, cuts, closing))


def floor_groups() -> dict:
    """title -> {column -> rows}: the chain's pictures with a floor like the real one beside the real
    pictures and the chain's own."""
    out: dict = {}
    for device, real_name, real_label in (("triton_3mm", "triton_3mm", "real: OCTAGON"), ("plex_3mm", "plex_3mm", "real: AROMA, Good"), ("angiovue_3mm", "rose1", "real: ROSE-1, training folders")):
        floored = load(f"measured__floored__{device}.jsonl")
        if not floored:
            continue
        real = [r for r in load(f"measured__real__{real_name}.jsonl") if r.get("tile") is None]
        rendered = [r for r in load(f"measured__rendered__{device}.jsonl") if r.get("tile") is None and r.get("seed") == "s1"]
        for slab in ("superficial", "deep"):
            columns = {real_label: [r for r in real if r["slab"] == slab]}
            for design in ("lobules", "sprouts"):
                columns[f"chain: {design}"] = [r for r in rendered if r["slab"] == slab and r["set"] == design]
                for how, text in (("max", "floor raised"), ("add", "floor added")):
                    columns[f"{design}, {text}"] = [r for r in floored if r["slab"] == slab and r["set"] == design and r.get("floor") == how and r.get("tile") is None]
            out[f"floor experiment: {device}, {slab} slab, ring"] = columns
    return out


GRID_LABELS = (
    "closed share, the rater's rule (enlarged twice, cut 0.4 W)",
    "closed share, native grid, cut 0.3 W",
    "closed share, native grid, cut 0.4 W",
    "after a 3 x 3 closing, cut 0.4 W",
    "cut below which half of the ground is closed (W)",
    "length of line at 0.2 W (mm/mm2)",
    "length of line at 0.3 W (mm/mm2)",
    "length of line at 0.4 W (mm/mm2)",
    "free ends per mm at 0.3 W",
    "free ends per mm at 0.4 W",
    "median gap along a strand, 0.4 W (um)",
    "length in links / spurs / islands, 0.3 W",
    "SD of the beading over the mean brightness",
    "autocorrelation at 1 px (white along the line: 0.10; beads of SD 1.5 px: 0.73)",
    "that cut (W)",
    "free ends per mm there",
    "largest piece, share of length, there",
    "closed share of the ground there",
    "the same after a 3 x 3 closing",
    "closed share at that matched cut (native grid)",
    "closed share at that matched cut after a 3 x 3 closing",
    "length in links there",
    "length in islands there",
    "brightness in a gap over the runs beside it, there",
    "free ends per mm",
    "share of the ground of the whole picture inside cells",
    "floor level (W)",
    "grain of the floor (W)",
    "share of black pixels",
    "specks per mm2 at 0.4 W",
)
GRID_NAMES = {
    "add_0.08": "floor of 0.08 added", "add_0.14": "floor of 0.14 added", "max_0.14": "floor raised to 0.14", "speckle_0.2": "speckle of CV 0.2 more",
    "speckle_0.35": "speckle of CV 0.35 more", "add_0.08_speckle_0.2": "floor of 0.08 and speckle of 0.2",
}  # fmt: skip


def grid_groups() -> dict:
    """The chain's slabs with floors and speckles of stated size (floor_experiment.py grid), lobules and
    sprouts together, beside the real pictures and the chain's own."""
    out: dict = {}
    for device, real_name, real_label in (("triton_3mm", "triton_3mm", "real: OCTAGON"), ("angiovue_3mm", "rose1", "real: ROSE-1, training folders")):
        rows = load(f"measured__floorgrid__{device}.jsonl")
        if not rows:
            continue
        real = [r for r in load(f"measured__real__{real_name}.jsonl") if r.get("tile") is None]
        rendered = [r for r in load(f"measured__rendered__{device}.jsonl") if r.get("tile") is None and r.get("seed") == "s1" and r["set"] in ("lobules", "sprouts")]
        for slab in ("superficial", "deep"):
            columns = {real_label: [r for r in real if r["slab"] == slab], "chain as it is": [r for r in rendered if r["slab"] == slab]}
            for name, text in GRID_NAMES.items():
                columns[text] = [r for r in rows if r["slab"] == slab and r.get("setting") == name]
            matched_cut(columns, real_label)
            out[f"floor grid: {device}, {slab} slab, ring"] = columns
    return out


def table(title: str, columns: dict, rows: list, summary: dict, lines: list[str]) -> None:
    names = [n for n, members in columns.items() if members]
    lines.append(f"\n### {title}\n")
    lines.append("| quantity | " + " | ".join(f"{n} (n {len(columns[n])})" for n in names) + " |")
    lines.append("|---|" + "---|" * len(names))
    summary[title] = {}
    for label, key, digits in rows:
        if key is None:
            lines.append(f"| **{label}** |" + " |" * len(names))
            continue
        cells = [cell(columns[n], key, digits) for n in names]
        if all(c == "-" or c.replace("- / ", "").replace("-", "") == "" for c in cells):
            continue
        lines.append(f"| {label} | " + " | ".join(cells) + " |")
        if not (isinstance(key, tuple) and key[0] == "triple"):
            summary[title][label] = {n: stats([value(r, key) for r in columns[n]]) for n in names}
        else:
            for k in key[1:]:
                summary[title][k] = {n: stats([r.get(k) for r in columns[n]]) for n in names}
    # the curves, for the charts
    summary[title]["_curves"] = {n: {name: np.nanmedian(np.array([r[name] for r in columns[n] if r.get(name) is not None], dtype=float), axis=0).tolist() for name in CURVES if any(r.get(name) is not None for r in columns[n])} for n in names}
    summary[title]["_curve_quartiles"] = {n: {name: np.nanquantile(np.array([r[name] for r in columns[n] if r.get(name) is not None], dtype=float), [0.25, 0.75], axis=0).tolist() for name in CURVES if any(r.get(name) is not None for r in columns[n])} for n in names}


CURVES = ("cc_closed", "cc_closed_close1", "cc_closed_close2", "cc_closed_smooth1", "cc_bright_share", "by_cut_length_mm_per_mm2", "by_cut_ends_per_mm", "by_cut_largest_piece_share", "by_cut_run_weighted_um")


def main() -> None:
    summary: dict = {}
    lines: list[str] = []
    for title, columns in groups().items():
        table(title, columns, ROWS, summary, lines)
    seen: set = set()
    floor_rows = []
    for row in ROWS:  # the first row of each label only ("free ends per mm there" stands twice)
        if row[0] in FLOOR_LABELS and row[0] not in seen:
            floor_rows.append(row)
            seen.add(row[0])
    for title, columns in floor_groups().items():
        table(title, columns, floor_rows, summary, lines)
    seen = set()
    grid_rows = []
    for row in ROWS:
        if row[0] in GRID_LABELS and row[0] not in seen:
            grid_rows.append(row)
            seen.add(row[0])
    for title, columns in grid_groups().items():
        table(title, columns, grid_rows, summary, lines)
    (OUT / "tables.md").write_text("\n".join(lines) + "\n")
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1, default=float) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
