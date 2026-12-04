"""Tests of pairs_local.py on the synthetic tissue of test_pairs.py (a net of polygons, speckle, a
noisy floor, two wide vessels).

    python test_pairs_local.py [OUT.json]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pairs_local as pl
import test_pairs as tp
from test_cont_measures import UM, length_inside, line, voronoi_net

check, note = tp.check, tp.note


def main() -> None:
    shape = (240, 240)
    net, segs = voronoi_net(shape, 260, 1)
    ring = tp.bed_region(shape, tp.wide_vessels(shape))
    a = tp.acquisition(net, 1)
    again = tp.acquisition(net, 2)

    same = pl.local(a, again, UM, ring)
    check("local: the same tissue twice, stretches missing as wholes", same["missing_whole"], 0.0, 0.02)
    check("local: the same tissue twice, missing after the best move", same["missing_whole_after_move"], 0.0, 0.01)
    note("local: the same tissue twice, unmatched share of the long stretches", same["unmatched"])
    note("local: another tissue (B moved by 150 um): stretches missing as wholes as B lies", same["missing_whole_chance"])
    note("local: another tissue: missing after the best of 25 places", same["missing_whole_after_move_chance"])

    # B displaced by 2 pixels along the rows and 1 along the columns (22 um): an error of registration
    moved = pl.local(a, np.roll(again, (2, 1), axis=(0, 1)), UM, ring)
    note("local: B displaced by 22 um, stretches missing as wholes as B lies", moved["missing_whole"])
    check("local: B displaced by 22 um, a large part of the stretches is missing as B lies", float(moved["missing_whole"] > 0.2), 1.0, 0.0)
    check("local: B displaced by 22 um, missing after the best move", moved["missing_whole_after_move"], 0.0, 0.02)
    check("local: B displaced by 22 um, the stretches that were missing are found displaced", moved["displaced"], moved["missing_whole"], 0.02)

    # a quarter of the segments missing in B, and B displaced as well
    rng = np.random.default_rng(4)
    keep = rng.random(len(segs)) >= 0.25
    part = np.zeros(shape)
    for (p, q), k in zip(segs, keep):
        if k:
            part = np.maximum(part, line(shape, p, q))
    long_segs = [s for s in segs if float(np.hypot(*(s[1] - s[0]))) * UM >= 80.0]
    long_lost = [s for s, k in zip(segs, keep) if not k and float(np.hypot(*(s[1] - s[0]))) * UM >= 80.0]
    built_in = length_inside(long_lost, 18, shape[0] - 19) / length_inside(long_segs, 18, shape[0] - 19)
    lost = pl.local(a, np.roll(tp.acquisition(part, 3), (2, 1), axis=(0, 1)), UM, ring)
    note("local: a quarter of the segments missing and B displaced by 22 um, missing as B lies", lost["missing_whole"])
    note("local: a quarter of the segments missing and B displaced: missing after the best move (lower than what is built in: the best of 25 places finds some of them by chance)", lost["missing_whole_after_move"])
    note("local: the same, chance (another tissue, best of 25 places)", lost["missing_whole_after_move_chance"])
    check("local: a quarter of the segments missing and B displaced: absent = missing after the best move over its chance value (built in: the share of the length of the segments of 80 um and more that is lost)", lost["absent"], built_in, 0.08)
    check("local: the same tissue twice: absent", same["absent"], 0.0, 0.02)
    check("local: B displaced by 22 um and nothing missing: absent", moved["absent"], 0.0, 0.03)

    # another tissue as B: every stretch is absent
    other, _ = voronoi_net(shape, 260, 9)
    unrelated = pl.local(a, tp.acquisition(other, 6), UM, ring)
    check("local: another tissue as B: missing after the best move is that of the chance control", unrelated["missing_whole_after_move"], unrelated["missing_whole_after_move_chance"], 0.1)
    check("local: another tissue as B: absent", unrelated["absent"], 1.0, 0.15)

    passed = sum(1 for r in tp.RESULTS if r.get("pass"))
    total = sum(1 for r in tp.RESULTS if "pass" in r)
    print(f"{passed} of {total} checks pass; {sum(1 for r in tp.RESULTS if r.get('note'))} notes")
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(json.dumps(tp.RESULTS, indent=1) + "\n")
    if passed != total:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
