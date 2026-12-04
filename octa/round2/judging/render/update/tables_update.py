"""The tables of the update: real beside the renderer before and after, per device and slab.

    python -I -B tables_update.py [DEVICE ...] [tag=_start_values]   -> out/table_update_DEVICE[tag].md, out/table_update[tag].json (and printed)

Read from out/measured__DEVICE.jsonl (measure_update.py). Real values: the continuity colleague's measured
pictures (continuity/real/out/measured__real__*.jsonl: ROSE-1 training folders, OCTAGON, AROMA graded Good) and,
for the judge's measures, render/out/real_reference.json; development parts only, numbers only.
A cell of a rendered column: the median of the networks of the group (units: the eyes 6001 to 6004; each
design of round 2: its eye 6001), one acquisition each. A cell of the real column: median (SD between eyes).
No number is a score and none is summed. The rows "computed at the cut itself" are read from
out/direct_closed.json (direct_closed.py; the verification of the continuity experiment, fault 8); tag: the rows of
another run of the measures (out/measured__DEVICE<tag>.jsonl), whose pictures are no longer in renders/, so without
those rows.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RENDER = HERE.parent
OCTA = HERE.parents[3]
sys.path.insert(0, str(OCTA / "continuity" / "real" / "code"))
import tables as ct  # noqa: E402  (the colleague's: value, at_length, load, stats)

REAL_FILES = {"angiovue_3mm": ("ROSE-1 training", "measured__real__rose1.jsonl"), "triton_3mm": ("OCTAGON", "measured__real__triton_3mm.jsonl"), "plex_3mm": ("AROMA Good", "measured__real__plex_3mm.jsonl")}
JUDGE_REAL = json.loads((RENDER / "out" / "real_reference.json").read_text())
VARIANTS = (("all", "before: all"), ("loss", "before: loss"), ("vl", "vl"), ("vlb", "vlb"), ("vl_fd15", "vl, switches"), ("vlb_fd15", "vlb, switches"))
DEEP_PROBE = (("vl_td75", "probe: vl, 3/4 of the deep strands"), ("vlb_td75", "probe: vlb, 3/4 of the deep strands"))  # measure_update.deep_probe; deep slab only
GROUPS = (("units, 4 eyes", ("units_6001", "units_6002", "units_6003", "units_6004")), ("lobules 6001", ("lobules_6001",)), ("sprouts 6001", ("sprouts_6001",)), ("fitted 6001", ("fitted_6001",)))
ROWS = {
    "superficial": [
        ("1", "cut that leaves 15 mm/mm2 of line (W)", ("at_length", 15.0, "cut"), 3),
        ("1", "length of line at 0.2 W (mm/mm2)", ("by_cut_length_mm_per_mm2", 0.2), 1),
        ("1", "length of line at 0.3 W", ("by_cut_length_mm_per_mm2", 0.3), 1),
        ("1", "length of line at 0.4 W", ("by_cut_length_mm_per_mm2", 0.4), 1),
        ("1", "length of line at 0.5 W", ("by_cut_length_mm_per_mm2", 0.5), 1),
        ("2", "rater's closed share (enlarged twice, 0.4 W)", "cc_rater_rule", 3),
        ("3", "free ends per mm at the cut that leaves 15 mm/mm2", ("at_length", 15.0, "by_cut_ends_per_mm"), 1),
        ("4", "closed share at the cut that leaves 15 mm/mm2 (read off the line between two cuts)", ("at_length", 15.0, "cc_closed"), 3),
        ("4", "the same, computed at the cut itself", "direct", 3),
        ("5", "length in links at 14 mm/mm2", ("at_length_main", 14.0, "share_in_links"), 3),
        ("5", "largest piece at 15 mm/mm2", ("at_length", 15.0, "by_cut_largest_piece_share"), 3),
        ("6", "beading (SD over mean along the lines)", "bead_cv", 3),
        ("8", "floor level in the ring (W)", "floor_level", 3),
        ("8", "grain of the floor in the ring (W)", "floor_grain", 3),
        ("8", "black pixels in the ring", "black_share", 3),
        ("9", "tracer: free ends per mm", "tr_ends_per_mm", 1),
        ("9", "tracer: share of the length in links", "tr_share_in_links", 3),
        ("12", "alignment between strands (300 um, 0.3 W)", "alignment_between_300@0.3", 3),
        ("-", "99th percentile W (grey)", "W", 0),
        ("j", "plateau of wide vessels V (grey)", "judge_V", 0),
        ("j", "capillary ridges over V", "judge_ridge_brightness_rel", 3),
        ("j", "grain of wide vessels, CV", "judge_wide_grain_cv", 3),
        ("j", "beading of ridges, CV", "judge_ridge_beading_cv", 3),
        ("j", "grey beside a ridge over V", "judge_ridge_gap_rel", 3),
        ("j", "width of capillary ridges (um)", "judge_ridge_fwhm_um", 1),
        ("j", "width of wide vessels (um)", "judge_wide_fwhm_um", 1),
        ("j", "dimmest tenth of ridges over V", "judge_ridge_brightness_p10_rel", 3),
        ("j", "brightest tenth of ridges over V", "judge_ridge_brightness_p90_rel", 3),
        ("j", "lag-one correlation of the beading of ridges", "judge_ridge_beading_r1", 3),
        ("j", "pit: mean over V", "judge_zone_mean_rel", 3),
        ("j", "pit: SD over V", "judge_zone_sd_rel", 3),
        ("j", "pit: black share", "judge_zone_black_share", 3),
        ("j", "ring at the pit's edge: mean over V", "judge_ring_mean_rel", 3),
        ("j", "ring at the pit's edge: black share", "judge_ring_black_share", 3),
        ("j", "black pixels of the picture", "judge_grey_black_share", 4),
        ("n", "median grey over V (not fitted)", "judge_grey_p50_rel", 3),
        ("n", "skeleton, mm/mm2 (not fitted)", "judge_skeleton_mm_per_mm2", 1),
        ("n", "zone area, mm2 (not fitted)", "judge_zone_area_mm2", 3),
    ],
    "deep": [
        ("1", "cut that leaves 15 mm/mm2 of line (W)", ("at_length", 15.0, "cut"), 3),
        ("1", "length of line at 0.2 W (mm/mm2)", ("by_cut_length_mm_per_mm2", 0.2), 1),
        ("1", "length of line at 0.4 W", ("by_cut_length_mm_per_mm2", 0.4), 1),
        ("2", "rater's closed share (enlarged twice, 0.4 W)", "cc_rater_rule", 3),
        ("3", "free ends per mm at the cut that leaves 15 mm/mm2", ("at_length", 15.0, "by_cut_ends_per_mm"), 1),
        ("4", "closed share at the cut that leaves 15 mm/mm2 (read off the line between two cuts)", ("at_length", 15.0, "cc_closed"), 3),
        ("4", "the same, computed at the cut itself", "direct", 3),
        ("6", "beading (SD over mean along the lines)", "bead_cv", 3),
        ("8", "floor level in the ring (W of the deep slab)", "floor_level", 3),
        ("8", "grain of the floor in the ring (W)", "floor_grain", 3),
        ("8", "black pixels in the ring", "black_share", 3),
        ("9", "tracer: free ends per mm", "tr_ends_per_mm", 1),
        ("9", "tracer: share of the length in links", "tr_share_in_links", 3),
        ("12", "alignment between strands (300 um, 0.3 W)", "alignment_between_300@0.3", 3),
        ("-", "99th percentile W (grey)", "W", 0),
        ("j", "capillary ridges over V", "judge_ridge_brightness_rel", 3),
        ("j", "beading of ridges, CV", "judge_ridge_beading_cv", 3),
        ("j", "grey beside a ridge over V", "judge_ridge_gap_rel", 3),
        ("j", "width of capillary ridges (um)", "judge_ridge_fwhm_um", 1),
        ("j", "pit: mean over V", "judge_zone_mean_rel", 3),
        ("j", "pit: SD over V", "judge_zone_sd_rel", 3),
        ("j", "ring at the pit's edge: mean over V", "judge_ring_mean_rel", 3),
        ("j", "copy of wide superficial vessels", "judge_pair_copy_of_wide_vessels", 3),
        ("j", "grey on wide superficial vessels", "judge_pair_deep_on_wide", 1),
        ("j", "correlation with the superficial slab", "judge_pair_correlation", 3),
        ("j", "black pixels of the picture", "judge_grey_black_share", 4),
        ("n", "median grey over V (not fitted)", "judge_grey_p50_rel", 3),
        ("n", "skeleton, mm/mm2 (not fitted)", "judge_skeleton_mm_per_mm2", 1),
    ],
}


def real_cell(device: str, slab: str, key, digits: int, real_rows: list) -> tuple[str, float | None, float | None]:
    if isinstance(key, str) and key.startswith("judge_"):
        t = JUDGE_REAL[device]["slabs"].get(slab, {}).get(key[6:])
        if not t or not t.get("n"):
            return "-", None, None
        return f"{t['median']:.{digits}f} ({t['robust_sd']:.{digits}f})", t["median"], t["robust_sd"]
    s = ct.stats([ct.value(r, key) for r in real_rows])
    if s["n"] == 0:
        return "-", None, None
    return f"{s['median']:.{digits}f} ({s['sd']:.{digits}f})", s["median"], s["sd"]


def main() -> None:
    names = [a for a in sys.argv[1:] if "=" not in a] or ["angiovue_3mm", "triton_3mm", "plex_3mm"]
    tag = dict(a.split("=") for a in sys.argv[1:] if "=" in a).get("tag", "")
    direct_path = HERE / "out" / "direct_closed.json"
    direct = json.loads(direct_path.read_text()) if direct_path.exists() and not tag else {"real": {}, "rendered": {}}
    store: dict = {}
    for device in names:
        path = HERE / "out" / f"measured__{device}{tag}.jsonl"
        if not path.exists():
            continue
        mine = [json.loads(line) for line in path.read_text().splitlines()]
        label, file = REAL_FILES[device]
        real_all = ct.load(file)
        text = [f"# {device}: real ({label}) beside the renderer before and after the update", ""]
        for slab in ("superficial", "deep"):
            real_rows = [r for r in real_all if r.get("tile") is None and r["slab"] == slab]
            for group, nets in GROUPS:
                cols = [(title, [r for r in mine if r["variant"] == variant and r["slab"] == slab and r["net"] in nets]) for variant, title in VARIANTS + (DEEP_PROBE if slab == "deep" else ())]
                cols = [(title, rows) for title, rows in cols if rows]
                if not cols:
                    continue
                text += [f"## {device}, {slab}, {group}", "", f"| target | quantity | real: {label} (n {len(real_rows)}) | " + " | ".join(f"{title} (n {len(rows)})" for title, rows in cols) + " |", "|---|---|---|" + "---|" * len(cols)]
                for target, name, key, digits in ROWS[slab]:
                    if key == "direct":
                        d = direct["real"].get(device, {}).get(slab)
                        cell, median, sd = (f"{d['median']:.{digits}f} ({d['sd']:.{digits}f})", d["median"], d["sd"]) if d else ("-", None, None)
                    else:
                        cell, median, sd = real_cell(device, slab, key, digits, real_rows)
                    cells = []
                    for title, rows in cols:
                        if key == "direct":
                            found = [direct["rendered"].get(device, {}).get(f"{r['variant']}|{r['net']}|{slab}", {}).get("direct") for r in rows]
                            s = ct.stats(found)
                        else:
                            s = ct.stats([ct.value(r, key) for r in rows])
                        cells.append("-" if s["n"] == 0 else f"{s['median']:.{digits}f}")
                        store.setdefault(device, {}).setdefault(slab, {}).setdefault(group, {}).setdefault(name, {"real": median, "real_sd": sd})[title] = s.get("median")
                    text.append(f"| {target} | {name} | {cell} | " + " | ".join(cells) + " |")
                text.append("")
        (HERE / "out" / f"table_update_{device}{tag}.md").write_text("\n".join(text) + "\n")
        print("\n".join(text))
    (HERE / "out" / f"table_update{tag}.json").write_text(json.dumps(store, indent=1, default=float) + "\n")


if __name__ == "__main__":
    main()
