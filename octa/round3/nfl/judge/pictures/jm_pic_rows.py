"""Second judge, third stage of round 3: the picture rows before and after, beside the real scans.

    python jm_pic_rows.py      -> pictures/jm_pic_rows.json, pictures/jm_pic_rows.md

Rendered: measured_rendered.jsonl of this folder (judge B's pic_measure.py, unchanged, on the renders of jrender_queue.py):
  before / beforeloss   the delivered refined prototype, form all / form loss
  now / nowloss         the same prototype with the nerve fibre bed by rule 3.6 (my builds), form all / form loss
  probe                 a PROBE, no model: my build without any bed of the nerve fibre layer, form all
Real: judge B's own measurement files (octa/round3/judging/anatomy_b/pictures/measured_real_<device>.jsonl; OCTAGON healthy
eyes and AROMA scans graded Good, neither in a test part; numbers only). The quantities are those of judge B's pic_table.py,
copied row for row for the superficial slab (the definitions are his; nothing is added up).
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OCTA = HERE.parents[3]
sys.argv = sys.argv[:1]
import pic_measure as pm  # noqa: E402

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
    ("skeleton length by the fixed mask (0.35 V), whole picture (mm/mm2)", lambda m: m.get("fixed_mask_skeleton_mm_per_mm2"), 1, False),
    ("length of crest line at 0.4 W in the ring (mm/mm2)", lambda m: cut(m, "by_cut_length_mm_per_mm2", 0.4), 1, False),
    ("cut that leaves 15 mm/mm2 of line (W)", lambda m: pm.at_length(m, 15.0, "cut"), 3, False),
    ("closed share of the dark ground at the cut that leaves 15 mm/mm2 of line", lambda m: pm.at_length(m, 15.0, "cc_closed"), 3, True),
    ("share of the line in links (pieces between two forks) at 14 mm/mm2", lambda m: pm.at_length_main(m, 14.0, "share_in_links"), 3, True),
    ("alignment between strands in blocks of 300 um at 14 mm/mm2 (1 = all parallel)", lambda m: pm.at_length_main(m, 14.0, "alignment_between_300"), 3, True),
    ("free ends per mm of line at the cut that leaves 15 mm/mm2", lambda m: pm.at_length(m, 15.0, "by_cut_ends_per_mm"), 1, True),
    ("largest connected piece over all line at 15 mm/mm2", lambda m: pm.at_length(m, 15.0, "by_cut_largest_piece_share"), 3, True),
    ("vessels that stand out per circle (0.6 to 1.2 mm about the zone)", lambda m: circles(m, "stand_out"), 2, False),
    ("straight vessels aimed at the fovea per circle, among those that stand out", lambda m: circles(m, "spokes_standing_out"), 2, False),
    ("straight lines aimed at the fovea per circle, all crossings", lambda m: circles(m, "spokes_all_crossings"), 2, False),
    ("bright lines a circle cuts, per mm of circle", lambda m: circles(m, "crossings_per_mm"), 2, False),
    ("density over tiles of 300 um in the ring, SD over mean (fixed mask)", lambda m: m.get("tile_density_cv"), 3, False),
    ("closed share at the cut 0.4 W (NOT at equal length: hangs on how bright a thin vessel is drawn)", lambda m: cut(m, "cc_closed", 0.4), 3, False),
]
DESIGNS = ("before", "now", "probe", "beforeloss", "nowloss")
SEEDS = (6001, 6002, 6003, 6004)


def rows_of(path):
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


rendered = rows_of(HERE / "measured_rendered.jsonl")
out, text = {}, []
for device, real_name in (("triton_3mm", "OCTAGON, healthy"), ("plex_3mm", "AROMA, graded Good")):
    real = rows_of(OCTA / "round3" / "judging" / "anatomy_b" / "pictures" / f"measured_real_{device}.jsonl")
    out[device] = {"real_scans": len(real), "rows": []}
    text += [f"### {device}, superficial slab (real: {real_name}, {len(real)} scans; rendered: render_v1, noise seed 1; eyes 6001 to 6004)", "",
             "| quantity | real: median (10th to 90th percentile) | before (delivered), form all, by eye | now (rule 3.6), form all, by eye | now less before, by eye | PROBE without the bed, by eye | before, form loss | now, form loss |", "|---|---|---|---|---|---|---|---|"]
    for label, fn, digits, equal in QUANTITIES:
        rv = np.array([v for v in (fn(x["slabs"]["superficial"]) for x in real) if v is not None and np.isfinite(v)], float)
        cells = {}
        for design in DESIGNS:
            by = []
            for seed in SEEDS:
                hit = [x for x in rendered if x["design"] == design and x["device"] == device and int(x["seed"]) == seed]
                by.append(fn(hit[0]["slabs"]["superficial"]) if hit else None)
            cells[design] = by
        diff = [None if a is None or b is None else b - a for a, b in zip(cells["before"], cells["now"])]
        fmt = lambda v: ", ".join("-" if x is None else f"{x:.{digits}f}" for x in v)
        fmt_diff = ", ".join("-" if x is None else f"{x:+.{digits}f}" for x in diff)
        real_cell = f"{np.median(rv):.{digits}f} ({np.percentile(rv, 10):.{digits}f} to {np.percentile(rv, 90):.{digits}f}; n {len(rv)})" if len(rv) else "-"
        text.append(f"| {label} | {real_cell} | {fmt(cells['before'])} | {fmt(cells['now'])} | {fmt_diff} | {fmt(cells['probe'])} | {fmt(cells['beforeloss'])} | {fmt(cells['nowloss'])} |")
        out[device]["rows"].append({"quantity": label, "at_equal_length_of_line": equal, "real": {"median": float(np.median(rv)), "p10": float(np.percentile(rv, 10)), "p90": float(np.percentile(rv, 90)), "n": int(len(rv))} if len(rv) else None,
                                    **{d: cells[d] for d in DESIGNS}, "now_less_before": diff})
    text.append("")
(HERE / "jm_pic_rows.json").write_text(json.dumps(out, indent=1) + "\n")
(HERE / "jm_pic_rows.md").write_text("\n".join(text) + "\n")
if __name__ == "__main__":
    print("\n".join(text))
