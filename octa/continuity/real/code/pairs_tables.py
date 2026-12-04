"""Tables of the pairs (two acquisitions of the same tissue).

    python pairs_tables.py        -> out/pairs_tables.md, out/pairs_summary.json

A cell is "median (SD between eyes)". Columns: the real sets and, beside them, the chain's two
acquisitions (seeds 1 and 2) of one simulated tissue. Pairs whose registration is poor are left
out and counted (correlation of the smoothed pictures under 0.6, or less than 0.8 mm2 of ring
that both scans cover).

"Over another tissue" = u / u0, u the unmatched share and u0 the same for B moved by 150 um (B as
a picture of another piece of tissue of the same eye): 0 when B shows all of A's lines, 1 when B
shows no more of A's lines than a moved B does.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent.parent / "out"
NCC_LEAST = 0.6
RING_LEAST_MM2 = 0.8

# (label, entry, key, digits)
ROWS = [
    ("REGISTRATION", None, None, 0),
    ("correlation of the pictures smoothed with 20 um", "registration", "ncc_final", 3),
    ("distance between the centre lines of the wide vessels (um)", "registration", "wide_centre_line_distance_um", 1),
    ("block shifts left after the warp (px of B, rms)", "registration", "block_shift_left_rms_px_of_b", 2),
    ("ring that both cover (mm2)", None, "ring_mm2", 2),
    ("PIXELS", None, None, 0),
    ("correlation of the grey, as it is", "pair", "correlation_smooth0", 3),
    ("correlation of the grey, both smoothed with 1 px", "pair", "correlation_smooth1", 3),
    ("correlation of the grey, both smoothed with 2 px", "pair", "correlation_smooth2", 3),
    ("LENGTH OF A (0.4 W) THAT B DOES NOT SHOW (at 0.25 W)", None, None, 0),
    ("length of line of A at 0.4 W (mm/mm2)", "pair", "a_length_mm_per_mm2@0.4", 1),
    ("A not in B", "pair", "a_not_in_b@0.4_in_0.25", 3),
    ("the same for B moved by 150 um (what is unmatched when B is another tissue)", "pair", "a_not_in_b_chance@0.4_in_0.25", 3),
    ("B not in A", "pair", "b_not_in_a@0.4_in_0.25", 3),
    ("A not in A sampled as B is (sampling alone)", "twin_point", "a_not_in_b@0.4_in_0.25", 3),
    ("A not in A averaged over the coarser pixel", "twin_mean", "a_not_in_b@0.4_in_0.25", 3),
    ("A sampled as B is, not in B (the same sampling, another acquisition)", "twin_vs_b", "a_not_in_b@0.4_in_0.25", 3),
    ("B not in A sampled as B is", "twin_vs_b", "b_not_in_a@0.4_in_0.25", 3),
    ("OTHER CUTS: A not in B", None, None, 0),
    ("A at 0.3 W, B at 0.3 W", "pair", "a_not_in_b@0.3_in_0.3", 3),
    ("A at 0.4 W, B at 0.4 W", "pair", "a_not_in_b@0.4_in_0.4", 3),
    ("A at 0.5 W, B at 0.3 W", "pair", "a_not_in_b@0.5_in_0.3", 3),
    ("the same, B moved", "pair", "a_not_in_b_chance@0.5_in_0.3", 3),
    ("OF WHAT KIND (A at 0.4 W, B at 0.25 W)", None, None, 0),
    ("unmatched length in pieces under 30 um", "pair", "unmatched_share_in_pieces_under_30um@0.4_in_0.25", 3),
    ("the same, B moved", "pair", "unmatched_share_in_pieces_under_30um_chance@0.4_in_0.25", 3),
    ("unmatched length in pieces over 80 um", "pair", "unmatched_share_in_pieces_over_80um@0.4_in_0.25", 3),
    ("the same, B moved", "pair", "unmatched_share_in_pieces_over_80um_chance@0.4_in_0.25", 3),
    ("stretches of 60 um and more: length in stretches missing as wholes", "pair", "stretches_missing_whole@0.4_in_0.25", 3),
    ("the same, B moved", "pair", "stretches_missing_whole_chance@0.4_in_0.25", 3),
    ("length in stretches present as wholes", "pair", "stretches_present_whole@0.4_in_0.25", 3),
    ("length in stretches matched in part", "pair", "stretches_between@0.4_in_0.25", 3),
    ("of the unmatched length in such stretches: in stretches missing as wholes", "pair", "unmatched_in_missing_stretches@0.4_in_0.25", 3),
    ("the same, B moved", "pair", "unmatched_in_missing_stretches_chance@0.4_in_0.25", 3),
    ("in stretches matched in part", "pair", "unmatched_in_partly_matched_stretches@0.4_in_0.25", 3),
    ("WHERE (A at 0.4 W not in B at 0.25 W)", None, None, 0),
    ("30 to 60 um from a wide vessel", "pair", "a_not_in_b_to_wide_30_60@0.4_in_0.25", 3),
    ("60 to 120 um from a wide vessel", "pair", "a_not_in_b_to_wide_60_120@0.4_in_0.25", 3),
    ("over 120 um from a wide vessel", "pair", "a_not_in_b_to_wide_120_1e+09@0.4_in_0.25", 3),
    ("20 to 150 um from the zone", "pair", "a_not_in_b_to_zone_20_150@0.4_in_0.25", 3),
    ("150 to 400 um from the zone", "pair", "a_not_in_b_to_zone_150_400@0.4_in_0.25", 3),
    ("over 400 um from the zone", "pair", "a_not_in_b_to_zone_400_1e+09@0.4_in_0.25", 3),
    ("lines of 0.4 to 0.5 W in A", "pair", "a_not_in_b_brightness_0.4_0.5@0.4_in_0.25", 3),
    ("lines of 0.5 to 0.65 W in A", "pair", "a_not_in_b_brightness_0.5_0.65@0.4_in_0.25", 3),
    ("lines above 0.65 W in A", "pair", "a_not_in_b_brightness_0.65_9@0.4_in_0.25", 3),
    ("THE SAME FOR SAMPLING ALONE (A not in A sampled as B is)", None, None, 0),
    ("lines of 0.4 to 0.5 W in A", "twin_point", "a_not_in_b_brightness_0.4_0.5@0.4_in_0.25", 3),
    ("lines of 0.5 to 0.65 W in A", "twin_point", "a_not_in_b_brightness_0.5_0.65@0.4_in_0.25", 3),
    ("lines above 0.65 W in A", "twin_point", "a_not_in_b_brightness_0.65_9@0.4_in_0.25", 3),
    ("unmatched length in pieces under 30 um", "twin_point", "unmatched_share_in_pieces_under_30um@0.4_in_0.25", 3),
    ("of the unmatched length in stretches of 60 um and more: in stretches missing as wholes", "twin_point", "unmatched_in_missing_stretches@0.4_in_0.25", 3),
    ("BEADING ALONG THE LINES THAT BOTH SHOW", None, None, 0),
    ("correlation of the beading of A and B", "pair", "beading_correlation", 3),
    ("control: B read 5 px further along", "pair", "beading_correlation_control", 3),
    ("A and A sampled as B is", "twin_point", "beading_correlation", 3),
    ("SD of the beading of A (W)", "pair", "beading_sd_a_over_w", 3),
    ("SD of the beading of B (W)", "pair", "beading_sd_b_over_w", 3),
]

# the mean of the two registered acquisitions against one of them (same sampling only)
AVERAGE_ROWS = [
    ("length of line at 0.3 W (mm/mm2)", "by_cut_length_mm_per_mm2", 0.3, 1),
    ("length of line at 0.4 W (mm/mm2)", "by_cut_length_mm_per_mm2", 0.4, 1),
    ("free ends per mm at 0.3 W", "by_cut_ends_per_mm", 0.3, 1),
    ("free ends per mm at 0.4 W", "by_cut_ends_per_mm", 0.4, 1),
    ("free ends per mm2 at 0.4 W", "by_cut_ends_per_mm2", 0.4, 0),
    ("largest piece, share of length, 0.4 W", "by_cut_largest_piece_share", 0.4, 3),
    ("unbroken run that holds a point of the line, 0.4 W (um)", "by_cut_run_weighted_um", 0.4, 0),
    ("closed share, native grid, 0.3 W", "cc_closed", 0.3, 3),
    ("closed share, native grid, 0.4 W", "cc_closed", 0.4, 3),
    ("closed share, the rater's rule", "cc_rater_rule", None, 3),
    ("floor level (W)", "floor_level", None, 3),
    ("grain of the floor (W)", "floor_grain", None, 3),
    ("spread of the brightness along the lines (CV), 0.3 W", "crest_brightness_cv@0.3", None, 3),
]

SETS = [
    ("OCTAGON, Triton 3 and 6 mm", "octagon"),
    ("AROMA, PLEX Elite 3 and 6 mm", "aroma"),
    ("Cardiff, Triton 3 mm, sessions weeks apart", "cardiff"),
    ("chain, Triton, two seeds", "rendered_triton_3mm"),
    ("chain, PLEX Elite, two seeds", "rendered_plex_3mm"),
    ("chain, AngioVue, two seeds", "rendered_angiovue_3mm"),
]


def load(name: str) -> list[dict]:
    path = OUT / f"pairs__{name}.jsonl"
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


def stats(values: list) -> dict:
    v = np.array([x for x in values if x is not None and np.isfinite(x)], dtype=float)
    if v.size == 0:
        return {"n": 0}
    return {"n": int(v.size), "median": float(np.median(v)), "mean": float(v.mean()), "sd": float(v.std(ddof=1)) if v.size > 1 else float("nan"), "q25": float(np.quantile(v, 0.25)), "q75": float(np.quantile(v, 0.75))}


def cell(s: dict, digits: int) -> str:
    if s["n"] == 0:
        return "-"
    return f"{s['median']:.{digits}f} ({s['sd']:.{digits}f})" if s["n"] > 1 else f"{s['median']:.{digits}f}"


def get(row: dict, entry: str | None, key: str):
    source = row if entry is None else row.get(entry)
    return None if source is None else source.get(key)


def usable(rows: list[dict]) -> tuple[list[dict], dict]:
    """The pairs that registered: per key the superficial line decides for all slabs of the pair."""
    by_key: dict = {}
    for r in rows:
        by_key.setdefault(r["key"], {})[r["slab"]] = r
    kept, dropped = [], {"failed": 0, "poor_correlation": 0, "small_overlap": 0}
    for key, slabs in by_key.items():
        first = slabs.get("superficial")
        if first is None or "failed" in first:
            dropped["failed"] += 1
        elif first["registration"].get("ncc_final", 0.0) < NCC_LEAST:
            dropped["poor_correlation"] += 1
        elif first.get("ring_mm2", 0.0) < RING_LEAST_MM2:
            dropped["small_overlap"] += 1
        else:
            kept.extend(slabs.values())
    return kept, dropped


def by_eye(rows: list[dict]) -> list[dict]:
    """Cardiff has up to three pairs per eye: one line per eye (the mean of its pairs), so that the
    spread is between eyes."""
    if not rows or "eye" not in rows[0]:
        return rows
    groups: dict = {}
    for r in rows:
        groups.setdefault((r["eye"], r["slab"]), []).append(r)
    out = []
    for (eye, slab), members in groups.items():
        merged: dict = {"key": eye, "slab": slab, "eye": eye}
        for entry in ("registration", "pair", "twin_point", "twin_mean", "twin_vs_b", "bed_a", "bed_b", "bed_mean", "bed_twin"):
            keys = {k for m in members if m.get(entry) for k in m[entry]}
            if not keys:
                continue
            merged[entry] = {}
            for k in keys:
                vals = [m[entry][k] for m in members if m.get(entry) and m[entry].get(k) is not None]
                if not vals:
                    continue
                if isinstance(vals[0], list):
                    merged[entry][k] = np.nanmean(np.array(vals, dtype=float), axis=0).tolist()
                elif isinstance(vals[0], (int, float)):
                    merged[entry][k] = float(np.mean(vals))
                else:
                    merged[entry][k] = vals[0]
        merged["ring_mm2"] = float(np.mean([m["ring_mm2"] for m in members]))
        out.append(merged)
    return out


def bed_value(bed: dict | None, name: str, cut: float | None):
    if bed is None:
        return None
    if cut is None:
        return bed.get(name)
    series, cuts = bed.get(name), bed.get("cuts")
    if series is None or cuts is None:
        return None
    index = [i for i, c in enumerate(cuts) if abs(c - cut) < 1e-9]
    return series[index[0]] if index else None


LOCAL_SETS = [
    ("OCTAGON, Triton 3 and 6 mm", "octagon"),
    ("Cardiff, Triton, weeks apart", "cardiff"),
    ("AROMA, PLEX Elite 3 and 6 mm", "aroma"),
    ("chain, Triton, two seeds", "rendered_triton_3mm"),
    ("chain, PLEX Elite, two seeds", "rendered_plex_3mm"),
]
LOCAL_ROWS = [
    ("stretches of 60 um and more of the line set of A at 0.4 W: share of its length", "local", "stretch_length_share_of_set", 3),
    ("missing as wholes as B lies (less than 0.34 matched at 0.25 W)", "local", "missing_whole", 3),
    ("the same for another tissue (B moved by 150 um)", "local", "missing_whole_chance", 3),
    ("missing as wholes after the best move of B within 19 um", "local", "missing_whole_after_move", 3),
    ("the same for another tissue", "local", "missing_whole_after_move_chance", 3),
    ("absent: missing after the best move over the same for another tissue", "local", "absent", 3),
    ("displaced: missing as B lies, found after a move", "local", "displaced", 3),
    ("present as wholes as B lies (more than 0.8 matched)", "local", "present_whole", 3),
    ("present as wholes after the best move", "local", "present_whole_after_move", 3),
    ("unmatched share of those stretches as B lies", "local", "unmatched", 3),
    ("unmatched share after the best move", "local", "unmatched_after_move", 3),
    ("absent, stretches of 0.4 to 0.5 W in A", "local", "absent_brightness_0.4_0.5", 3),
    ("absent, stretches of 0.5 to 0.65 W", "local", "absent_brightness_0.5_0.65", 3),
    ("absent, stretches above 0.65 W", "local", "absent_brightness_0.65_9", 3),
    ("share of the length of those stretches at 0.4 to 0.5 W", "local", "stretch_length_share_brightness_0.4_0.5", 3),
    ("share above 0.65 W", "local", "stretch_length_share_brightness_0.65_9", 3),
    ("missing after the best move, stretches of 60 to 100 um", "local", "missing_whole_after_move_length_60_100", 3),
    ("the same for another tissue", "local", "missing_whole_after_move_length_60_100_chance", 3),
    ("missing after the best move, stretches of 100 to 200 um", "local", "missing_whole_after_move_length_100_200", 3),
    ("the same for another tissue", "local", "missing_whole_after_move_length_100_200_chance", 3),
    ("SAMPLING ALONE (A against A sampled as B is)", None, None, 0),
    ("missing as wholes", "local_twin", "missing_whole", 3),
    ("absent", "local_twin", "absent", 3),
]


def local_table(lines: list[str], summary: dict) -> None:
    """Whole stretches with the error of registration taken out (run_pairs_local.py)."""
    columns: dict = {}
    for label, name in LOCAL_SETS:
        path = OUT / f"pairs_local__{name}.jsonl"
        if not path.exists():
            continue
        rows = [json.loads(line) for line in path.read_text().splitlines()]
        good = {r["key"] for r in rows if r["slab"] == "superficial" and "failed" not in r and (r.get("ncc_final") is None or r["ncc_final"] >= NCC_LEAST) and r.get("ring_mm2", 0.0) >= RING_LEAST_MM2}
        for slab in ("superficial", "deep"):
            pick = [r for r in rows if r["slab"] == slab and r["key"] in good and r.get("local")]
            if pick:
                columns[f"{label}, {slab}"] = pick
            # the pairs in which the brightest stretches, which cannot be absent, are all found: well registered
            sure = {r["key"] for r in rows if r["slab"] == "superficial" and r.get("local") and r["local"].get("absent_brightness_0.65_9", 1.0) < 0.05}
            well = [r for r in pick if r["key"] in sure]
            if well and not label.startswith("chain") and len(well) < len(pick):
                columns[f"{label}, {slab}, bright stretches all found"] = well
    if not columns:
        return
    names = list(columns)
    lines.append("\n### Whole stretches, with the error of registration taken out\n")
    lines.append("| quantity | " + " | ".join(f"{n} (n {len(columns[n])})" for n in names) + " |")
    lines.append("|---|" + "---|" * len(names))
    for label, entry, key, digits in LOCAL_ROWS:
        if key is None:
            lines.append(f"| **{label}** |" + " |" * len(names))
            continue
        found = {n: stats([get(r, entry, key) for r in columns[n]]) for n in names}
        if all(st["n"] == 0 for st in found.values()):
            continue
        lines.append(f"| {label} | " + " | ".join(cell(found[n], digits) for n in names) + " |")
        summary[f"local/{entry}/{key}"] = found


def extra_table(lines: list[str], summary: dict) -> None:
    """The chain's counterparts of the real pairs and what an error of registration adds (run_pairs_extra.py)."""
    columns: dict = {}
    for label, name in (("chain, Triton", "triton_3mm"), ("chain, PLEX Elite", "plex_3mm")):
        path = OUT / f"pairs_extra__{name}.jsonl"
        if not path.exists():
            continue
        rows = [json.loads(line) for line in path.read_text().splitlines()]
        for slab in ("superficial", "deep"):
            pick = [r for r in rows if r["slab"] == slab]
            if pick:
                columns[f"{label}, {slab}"] = pick
    if not columns:
        return
    names = list(columns)
    lines.append("\n### The chain: two seeds sampled coarsely, and two seeds with an error of registration\n")
    lines.append("| quantity (A at 0.4 W not in B at 0.25 W) | " + " | ".join(f"{n} (n {len(columns[n])})" for n in names) + " |")
    lines.append("|---|" + "---|" * len(names))
    for label, entry, key, digits in (
        ("seed 1 as it is, seed 2 sampled as the 6 mm scan is", "fine_in_coarse", "a_not_in_b@0.4_in_0.25", 3),
        ("both seeds sampled as the 6 mm scan is", "both_coarse", "a_not_in_b@0.4_in_0.25", 3),
        ("both coarse: unmatched length in pieces under 30 um", "both_coarse", "unmatched_share_in_pieces_under_30um@0.4_in_0.25", 3),
        ("both coarse: stretches of 60 um and more missing as wholes", "both_coarse", "stretches_missing_whole@0.4_in_0.25", 3),
        ("both coarse: correlation of the beading", "both_coarse", "beading_correlation", 3),
        ("seed 2 moved by one pixel", "shifted_1px", "a_not_in_b@0.4_in_0.25", 3),
        ("seed 2 moved by two pixels", "shifted_2px", "a_not_in_b@0.4_in_0.25", 3),
        ("another tissue (seed 2 moved by 150 um)", "shifted_1px", "a_not_in_b_chance@0.4_in_0.25", 3),
    ):
        found = {n: stats([get(r, entry, key) for r in columns[n]]) for n in names}
        if all(st["n"] == 0 for st in found.values()):
            continue
        lines.append(f"| {label} | " + " | ".join(cell(found[n], digits) for n in names) + " |")
        summary[f"extra/{entry}/{key}"] = found


def main() -> None:
    summary: dict = {}
    lines: list[str] = []
    columns: dict = {}
    notes = []
    for label, name in SETS:
        rows, dropped = usable(load(name))
        rows = by_eye(rows)
        for slab in ("superficial", "deep"):
            pick = [r for r in rows if r["slab"] == slab]
            if pick:
                columns[f"{label}, {slab}"] = pick
        if rows:
            notes.append(f"{label}: {len({r['key'] for r in rows})} eyes used; left out: {dropped}")
    names = list(columns)
    lines.append("\n### Two acquisitions of the same tissue\n")
    lines.extend(f"- {n}" for n in notes)
    lines.append("")
    lines.append("| quantity | " + " | ".join(f"{n} (n {len(columns[n])})" for n in names) + " |")
    lines.append("|---|" + "---|" * len(names))
    for label, entry, key, digits in ROWS:
        if key is None:
            lines.append(f"| **{label}** |" + " |" * len(names))
            continue
        found = {n: stats([get(r, entry, key) for r in columns[n]]) for n in names}
        if all(s["n"] == 0 for s in found.values()):
            continue
        lines.append(f"| {label} | " + " | ".join(cell(found[n], digits) for n in names) + " |")
        summary[f"{entry or 'row'}/{key}"] = found
    # corrected shares: per eye, then the median
    lines.append("| **OVER ANOTHER TISSUE** (unmatched share over that of the moved B, per eye) |" + " |" * len(names))
    for label, entry, tag in (("A (0.4 W) not in B (0.25 W)", "pair", "0.4_in_0.25"), ("sampling alone", "twin_point", "0.4_in_0.25"), ("the same sampling, another acquisition", "twin_vs_b", "0.4_in_0.25")):
        found = {}
        for n in names:
            vals = []
            for r in columns[n]:
                u, u0 = get(r, entry, f"a_not_in_b@{tag}"), get(r, entry, f"a_not_in_b_chance@{tag}")
                if u is not None and u0 is not None and u0 > 0.05:
                    vals.append(u / u0)
            found[n] = stats(vals)
        if any(s["n"] for s in found.values()):
            lines.append(f"| {label} | " + " | ".join(cell(found[n], 3) for n in names) + " |")
            summary[f"ratio/{entry}/{tag}"] = found

    # averaging two acquisitions of the same sampling
    lines.append("\n### The mean of two registered acquisitions against one of them\n")
    lines.append("Only where the two have the same sampling. Each cell: one acquisition -> the mean of the two; the ratio per eye, median (SD).\n")
    names2 = [n for n in names if any(r.get("bed_mean") for r in columns[n])]
    if not names2:
        lines.append("(no pair of equal sampling yet)")
    lines.append("| quantity | " + " | ".join(names2) + " |")
    lines.append("|---|" + "---|" * len(names2))
    for label, name, cut, digits in AVERAGE_ROWS:
        cells = []
        for n in names2:
            one = [bed_value(r.get("bed_a"), name, cut) for r in columns[n]]
            two = [bed_value(r.get("bed_mean"), name, cut) for r in columns[n]]
            ratio = [b / a for a, b in zip(one, two) if a is not None and b is not None and a > 0]
            s1, s2, sr = stats(one), stats(two), stats(ratio)
            summary[f"average/{name}@{cut}/{n}"] = {"one": s1, "mean_of_two": s2, "ratio": sr}
            cells.append("-" if s1["n"] == 0 else f"{s1['median']:.{digits}f} -> {s2['median']:.{digits}f}; x {sr['median']:.2f} ({sr['sd']:.2f})" if sr["n"] > 1 else f"{s1['median']:.{digits}f} -> {s2['median']:.{digits}f}")
        lines.append(f"| {label} | " + " | ".join(cells) + " |")
    # what sampling alone does to the measures of a picture
    lines.append("\n## The measures of the finer scan, of the same scan sampled as the coarser one, and of the coarser scan\n")
    lines.append("A: the 3 mm scan (for the chain: seed 1); twin: A sampled as the 6 mm scan is (every second pixel on the Triton, a pitch 1.2 times larger on the PLEX Elite) and enlarged again; B: the 6 mm scan of the same eye on the grid of A (for the chain: seed 2 on the same grid, not coarser). Ring of 0.5 to 1.4 mm of A; closed shares of the whole picture. Median (SD between eyes).\n")
    for label, name, measured in (("OCTAGON, Triton", "octagon", "measured__real__triton_3mm.jsonl"), ("AROMA, PLEX Elite", "aroma", "measured__real__plex_3mm.jsonl"), ("chain, Triton", "rendered_triton_3mm", None), ("chain, PLEX Elite", "rendered_plex_3mm", None)):
        rows, _ = usable(load(name))
        if not rows:
            continue
        own = {}
        if measured is not None and (OUT / measured).exists():
            own = {(r["key"], r["slab"]): r for r in map(json.loads, (OUT / measured).read_text().splitlines()) if r.get("tile") is None}
        for slab in ("superficial", "deep"):
            pick = [r for r in rows if r["slab"] == slab]
            if not pick:
                continue
            lines.append(f"\n### Sampling: {label}, {slab} (n {len(pick)})\n")
            lines.append("| quantity | A | twin | B |")
            lines.append("|---|---|---|---|")
            for text, key, cut, digits in AVERAGE_ROWS + [("length in links, 0.3 W", "share_in_links@0.3", None, 3), ("brightness on the crests kept at 0.3 W (W)", "crest_brightness_median@0.3", None, 3)]:
                cells = []
                for which in ("bed_a", "bed_twin", "bed_b"):
                    if which == "bed_a":
                        source = [r.get("bed_a") or own.get((r["key"], slab)) for r in pick]
                        if name == "aroma":  # the pairs carry other keys than the measured scans: the set's own scans stand in
                            source = [r for r in own.values() if r["slab"] == slab]
                    else:
                        source = [r.get(which) for r in pick]
                    st = stats([bed_value(b, key, cut) for b in source])
                    summary[f"sampling/{label}/{slab}/{text}/{which}"] = st
                    cells.append(cell(st, digits))
                lines.append(f"| {text} | " + " | ".join(cells) + " |")
    local_table(lines, summary)
    extra_table(lines, summary)
    (OUT / "pairs_tables.md").write_text("\n".join(lines) + "\n")
    (OUT / "pairs_summary.json").write_text(json.dumps(summary, indent=1, default=float) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
