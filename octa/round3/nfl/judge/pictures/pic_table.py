"""Judge B, pictures: real beside rendered, quantity by quantity (no sum over quantities).

    python pic_table.py      -> pictures/pic_table.json, pictures/pic_table.md

For each device and quantity: the real scans (median, 10th and 90th percentile, number), and for each design the
median over its eyes (least to most). Reading of the combined prototype, per quantity:
  inside the real spread   its median over the eyes lies between the 10th and the 90th percentile of the real scans
  near                     outside that, but nearer to it than half its width
  outside                  farther
  all sources miss alike   every design lies outside the real 10-to-90 range on the same side and the designs differ
                           from each other by less than half of what separates the nearest of them from that range:
                           then the quantity says nothing about a pattern (renderer or trees)
"best of round 2" is the round 2 design whose median lies nearest to the real median.
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.argv = sys.argv[:1]
import pic_measure as pm  # noqa: E402

DESIGNS = ("combined", "sprouts", "lobules", "fitted")
CIRCLES = ("0.60", "0.80", "1.00", "1.20")


def circles(m, key):
    v = [m["spokes"][r][key] for r in CIRCLES if r in m.get("spokes", {}) and m["spokes"][r].get("counted", True) and m["spokes"][r].get(key) is not None and np.isfinite(m["spokes"][r][key])]
    return float(np.mean(v)) if v else None


def cut(m, name, c):
    cuts = m.get("cuts")
    if cuts is None or m.get(name) is None:
        return None
    i = [k for k, x in enumerate(cuts) if abs(x - c) < 1e-9]
    return m[name][i[0]] if i else None


QUANTITIES = [
    # (slab, label, function of the slab's measurements, digits)
    ("superficial", "skeleton length by the fixed mask (0.35 V), whole picture (mm/mm2)", lambda m: m.get("fixed_mask_skeleton_mm_per_mm2"), 1),
    ("superficial", "share of the picture in the fixed mask", lambda m: m.get("fixed_mask_density"), 3),
    ("superficial", "length of crest line at 0.3 W / 0.4 W / 0.5 W in the ring (mm/mm2): 0.3 W", lambda m: cut(m, "by_cut_length_mm_per_mm2", 0.3), 1),
    ("superficial", "length of crest line at 0.4 W", lambda m: cut(m, "by_cut_length_mm_per_mm2", 0.4), 1),
    ("superficial", "length of crest line at 0.5 W", lambda m: cut(m, "by_cut_length_mm_per_mm2", 0.5), 1),
    ("superficial", "cut that leaves 15 mm/mm2 of line (W)", lambda m: pm.at_length(m, 15.0, "cut"), 3),
    ("superficial", "closed share of the dark ground at the cut 0.3 W", lambda m: cut(m, "cc_closed", 0.3), 3),
    ("superficial", "closed share at the cut 0.4 W", lambda m: cut(m, "cc_closed", 0.4), 3),
    ("superficial", "closed share at the cut 0.5 W", lambda m: cut(m, "cc_closed", 0.5), 3),
    ("superficial", "closed share by the rater's rule (enlarged twice, 0.4 W)", lambda m: m.get("cc_rater_rule"), 3),
    ("superficial", "closed share at the cut that leaves 15 mm/mm2 of line", lambda m: pm.at_length(m, 15.0, "cc_closed"), 3),
    ("superficial", "free ends per mm of line at the cut that leaves 15 mm/mm2", lambda m: pm.at_length(m, 15.0, "by_cut_ends_per_mm"), 1),
    ("superficial", "free ends per mm of line at 0.4 W", lambda m: cut(m, "by_cut_ends_per_mm", 0.4), 1),
    ("superficial", "share of the line in links (pieces between two forks) at 14 mm/mm2", lambda m: pm.at_length_main(m, 14.0, "share_in_links"), 3),
    ("superficial", "largest connected piece over all line at 15 mm/mm2", lambda m: pm.at_length(m, 15.0, "by_cut_largest_piece_share"), 3),
    ("superficial", "alignment between strands in blocks of 300 um at 14 mm/mm2 (1 = all parallel)", lambda m: pm.at_length_main(m, 14.0, "alignment_between_300"), 3),
    ("superficial", "density over tiles of 300 um in the ring, SD over mean (fixed mask)", lambda m: m.get("tile_density_cv"), 3),
    ("superficial", "vessels that stand out per circle (0.6 to 1.2 mm about the zone)", lambda m: circles(m, "stand_out"), 1),
    ("superficial", "straight vessels aimed at the fovea per circle, among those that stand out", lambda m: circles(m, "spokes_standing_out"), 2),
    ("superficial", "straight lines aimed at the fovea per circle, all crossings", lambda m: circles(m, "spokes_all_crossings"), 2),
    ("superficial", "spread of the bed's brightness between crossings (V)", lambda m: circles(m, "bed_brightness_sd_median"), 3),
    ("superficial", "bright lines a circle cuts, per mm of circle", lambda m: circles(m, "crossings_per_mm"), 2),
    ("superficial", "avascular zone by the fixed rule (mm2)", lambda m: m.get("zone_area_mm2") if m.get("zone_ok") else None, 3),
    ("superficial", "border of the zone: acircularity (perimeter over that of a circle of its area)", lambda m: m.get("zone_acircularity"), 3),
    ("superficial", "border of the zone: roughness (SD of the radius about its running mean over 60 degrees, over the mean radius)", lambda m: m.get("zone_roughness"), 3),
    ("deep", "skeleton length by the fixed mask (0.35 V of the superficial slab), whole picture (mm/mm2)", lambda m: m.get("fixed_mask_skeleton_mm_per_mm2"), 1),
    ("deep", "share of the picture in the fixed mask", lambda m: m.get("fixed_mask_density"), 3),
    ("deep", "length of crest line at 0.4 W in the ring (mm/mm2)", lambda m: cut(m, "by_cut_length_mm_per_mm2", 0.4), 1),
    ("deep", "cut that leaves 15 mm/mm2 of line (W)", lambda m: pm.at_length(m, 15.0, "cut"), 3),
    ("deep", "closed share at the cut 0.3 W", lambda m: cut(m, "cc_closed", 0.3), 3),
    ("deep", "closed share at the cut 0.4 W", lambda m: cut(m, "cc_closed", 0.4), 3),
    ("deep", "closed share at the cut 0.5 W", lambda m: cut(m, "cc_closed", 0.5), 3),
    ("deep", "closed share by the rater's rule (enlarged twice, 0.4 W)", lambda m: m.get("cc_rater_rule"), 3),
    ("deep", "closed share at the cut that leaves 15 mm/mm2 of line", lambda m: pm.at_length(m, 15.0, "cc_closed"), 3),
    ("deep", "free ends per mm of line at the cut that leaves 15 mm/mm2", lambda m: pm.at_length(m, 15.0, "by_cut_ends_per_mm"), 1),
    ("deep", "share of the line in links at 14 mm/mm2", lambda m: pm.at_length_main(m, 14.0, "share_in_links"), 3),
    ("deep", "alignment between strands in blocks of 300 um at 14 mm/mm2", lambda m: pm.at_length_main(m, 14.0, "alignment_between_300"), 3),
    ("deep", "length of crest line at 0.5 W in the ring (mm/mm2)", lambda m: cut(m, "by_cut_length_mm_per_mm2", 0.5), 1),
    ("deep", "share of the line in links at the cut 0.5 W (not at equal length)", lambda m: m.get("share_in_links@0.5"), 3),
    ("deep", "alignment between strands in blocks of 300 um at the cut 0.5 W (not at equal length)", lambda m: m.get("alignment_between_300@0.5"), 3),
    ("deep", "density over tiles of 300 um in the ring, SD over mean (fixed mask)", lambda m: m.get("tile_density_cv"), 3),
    ("deep", "bright centres per mm2 of the ring", lambda m: m.get("deep_centres_per_mm2"), 1),
    ("deep", "convergence of the lines on the bright centres (mean cos 2; +1 a star, 0 none)", lambda m: m.get("deep_convergence_on_centres"), 3),
    ("deep", "the same less what control points give", lambda m: m.get("deep_convergence_excess"), 3),
]


def rows_of(path):
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


def stat(values):
    v = np.array([x for x in values if x is not None and np.isfinite(x)], dtype=float)
    if len(v) == 0:
        return None
    return {"n": int(len(v)), "median": float(np.median(v)), "p10": float(np.percentile(v, 10)), "p90": float(np.percentile(v, 90)), "least": float(v.min()), "most": float(v.max())}


rendered = rows_of(HERE / "measured_rendered.jsonl")
table, text = [], []
for device, real_name in (("triton_3mm", "OCTAGON, healthy"), ("plex_3mm", "AROMA, graded Good")):
    real = rows_of(HERE / f"measured_real_{device}.jsonl")
    text += [f"### {device} (real: {real_name}, {len(real)} scans; rendered: render_v1, form all)", "", "| slab | quantity | real: median (10th to 90th percentile) | combined | sprouts | lobules | fitted | best of round 2 | reading of combined |", "|---|---|---|---|---|---|---|---|---|"]
    for slab, label, fn, digits in QUANTITIES:
        r = stat([fn(x["slabs"][slab]) for x in real])
        cells, st = {}, {}
        for design in DESIGNS:
            s = stat([fn(x["slabs"][slab]) for x in rendered if x["design"] == design and x["device"] == device])
            st[design] = s
            cells[design] = f"{s['median']:.{digits}f} ({s['least']:.{digits}f} to {s['most']:.{digits}f}; n {s['n']})" if s else "-"
        verdict, best = "-", "-"
        if r and all(st[d] for d in DESIGNS):
            lo, hi = r["p10"], r["p90"]
            width = max(hi - lo, 1e-12)

            def gap(x):
                return 0.0 if lo <= x <= hi else (lo - x if x < lo else x - hi)

            best = min(("sprouts", "lobules", "fitted"), key=lambda d: abs(st[d]["median"] - r["median"]))
            c = st["combined"]["median"]
            gaps = {d: gap(st[d]["median"]) for d in DESIGNS}
            sides = {np.sign(st[d]["median"] - r["median"]) for d in DESIGNS}
            meds = [st[d]["median"] for d in DESIGNS]
            if all(g > 0 for g in gaps.values()) and len(sides) == 1 and (max(meds) - min(meds)) < 0.5 * min(gaps.values()):
                verdict = "all sources miss alike"
            elif gaps["combined"] == 0:
                verdict = "inside the real spread"
            elif gaps["combined"] <= 0.5 * width:
                verdict = "near"
            else:
                verdict = "outside"
        real_cell = f"{r['median']:.{digits}f} ({r['p10']:.{digits}f} to {r['p90']:.{digits}f}; n {r['n']})" if r else "-"
        table.append({"device": device, "slab": slab, "quantity": label, "real": real_cell, **cells, "best_of_round2": best, "verdict": verdict, "real_stat": r, "design_stat": st})
        text.append(f"| {slab} | {label} | {real_cell} | {cells['combined']} | {cells['sprouts']} | {cells['lobules']} | {cells['fitted']} | {best} | {verdict} |")
    text.append("")
(HERE / "pic_table.json").write_text(json.dumps(table, indent=1, default=float) + "\n")
(HERE / "pic_table.md").write_text("\n".join(text) + "\n")
for row in table:
    print(f"{row['device'][:6]} {row['slab'][:3]} | {row['quantity'][:62]:62s} | real {row['real']} | comb {row['combined']} | best {row['best_of_round2']} {row[row['best_of_round2']] if row['best_of_round2'] != '-' else ''} | {row['verdict']}")
