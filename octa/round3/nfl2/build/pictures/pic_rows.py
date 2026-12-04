"""The picture rows of this stage beside the real scans, the mean of TWO acquisitions (noise seeds 1 and 2 of render_v1, form all).

    python pic_rows.py DESIGN [DESIGN ...] [--json OUT.json] [--all-rows]

A DESIGN is a tag of pictures/render_queue.py (renders named DESIGN_seed__device and DESIGNs2_seed__device, measured by judge B's
pic_measure.py, unchanged, into pictures/measured_rendered.jsonl). Beside them, from the second judge's own file
(octa/round3/nfl/judge/pictures/measured_rendered.jsonl, read and never written): ``round1`` (the delivered refined prototype with
round 1's bed; the judge's "before"), ``first`` (the first rebuild; the judge's "now") and ``nobed`` (a PROBE, no model: no bed of
the nerve fibre layer). Real: judge B's measurement files (OCTAGON healthy eyes on the Triton, AROMA scans graded Good on the PLEX
Elite; neither in a test part; numbers only). The quantities and their definitions are judge B's, copied row for row from the
second judge's jm_pic_rows.py; nothing is added up. Rows at equal length of line are marked [=]; the others hang on how bright a
thin vessel is drawn and are printed only with --all-rows."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OCTA = HERE.parents[3]
argv = sys.argv[1:]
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
SEEDS = (6001, 6002, 6003, 6004)
JUDGE = {"round1": "before", "first": "now", "nobed": "probe"}


def rows_of(path):
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


out_json = argv[argv.index("--json") + 1] if "--json" in argv else None
all_rows = "--all-rows" in argv
designs = ["round1", "first", "nobed"] + [a for a in argv if not a.startswith("--") and a != out_json]
mine = rows_of(HERE / "measured_rendered.jsonl")
theirs = rows_of(OCTA / "round3" / "nfl" / "judge" / "pictures" / "measured_rendered.jsonl")
out = {}
for device, real_name in (("triton_3mm", "OCTAGON, healthy"), ("plex_3mm", "AROMA, graded Good")):
    real = rows_of(OCTA / "round3" / "judging" / "anatomy_b" / "pictures" / f"measured_real_{device}.jsonl")
    print(f"### {device}, superficial slab; real: {real_name}, {len(real)} scans; rendered: mean of two acquisitions, eyes {SEEDS}")
    out[device] = []
    for label, fn, digits, equal in QUANTITIES:
        if not (equal or all_rows):
            continue
        rv = np.array([v for v in (fn(x["slabs"]["superficial"]) for x in real) if v is not None and np.isfinite(v)], float)
        cell, noise = {}, {}
        for design in designs:
            pool, name = (theirs, JUDGE[design]) if design in JUDGE else (mine, design)
            by, differ = [], []
            for seed in SEEDS:
                v = []
                for d in (name, name + "s2"):
                    hit = [x for x in pool if x["design"] == d and x["device"] == device and int(x["seed"]) == seed]
                    v.append(fn(hit[0]["slabs"]["superficial"]) if hit else None)
                if None not in v:
                    differ.append(abs(v[0] - v[1]))
                by.append(float(np.mean(v)) if None not in v else None)
            cell[design], noise[design] = by, (float(np.mean(differ)) if differ else None)
        print(f"{'[=] ' if equal else '    '}{label}")
        if len(rv):
            print(f"      real: median {np.median(rv):.{digits}f} (10th to 90th percentile {np.percentile(rv, 10):.{digits}f} to {np.percentile(rv, 90):.{digits}f}; n {len(rv)})")
        for design in designs:
            by = cell[design]
            good = [x for x in by if x is not None]
            text = ", ".join("-" if x is None else f"{x:.{digits}f}" for x in by)
            extra = ""
            if good and design not in ("round1",):
                for ref in ("round1", "first"):
                    if ref == design:
                        continue
                    d = [b - a for a, b in zip(cell[ref], by) if a is not None and b is not None]
                    if d:
                        extra += f" | less {ref}: {np.mean(d):+.{digits}f}"
            nz = noise[design]
            print(f"      {design:10s} {text}{'; mean ' + format(np.mean(good), f'.{digits}f') if good else ''}{extra}{'' if nz is None else f' | two acquisitions differ by {nz:.{digits}f}'}{'  (PROBE)' if design == 'nobed' or design.startswith('x_') or design.startswith('p_') else ''}")
        out[device].append({"quantity": label, "at_equal_length_of_line": equal, "real": {"median": float(np.median(rv)), "p10": float(np.percentile(rv, 10)), "p90": float(np.percentile(rv, 90)), "n": int(len(rv))} if len(rv) else None,
                            "by_eye_mean_of_two_acquisitions": cell, "mean_absolute_difference_of_two_acquisitions": noise, "eyes": list(SEEDS)})
if out_json:
    Path(out_json).write_text(json.dumps(out, indent=1) + "\n")
