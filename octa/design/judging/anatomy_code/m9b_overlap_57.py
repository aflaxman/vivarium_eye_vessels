"""Measurement 9, a second pair: the 3 mm field at the fovea of eye 57 (as the designer delivered
it) against a 4 x 4 mm field at (0.5, 0) of the same eye (delivered by 'growth'; built by the
judge with unchanged copies of the prototypes for 'mesh' and 'units'). The 3 mm field lies inside
the other. Same code as m9_overlap.py. Writes anatomy_work/m9b.json."""

from __future__ import annotations

import json
import sys

import numpy as np

import m9_overlap as m9
import netlib as nl
from paths import DESIGNS, WORK


def main() -> None:
    result: dict = {}
    for design in [a for a in sys.argv[1:] if a in DESIGNS] or DESIGNS:
        small, large = nl.load(design, "fovea3_57"), nl.load(design, "macula4_57")
        result[design] = m9.compare(small, large)
        row = result[design]["ends_within_1nm"]
        print(design, "segments", row["segments_in_field"], "with a counterpart", row["with_a_counterpart"], "same lumen", row["of_those_with_a_counterpart"]["share_with_the_same_lumen (to 1e-9)"], "flow", json.dumps(nl.rounded(row["flow_of_vessels_not_drawn"]["whole_3mm_field"])))
    # the pair of eye 2001 once more, counted in pieces: how many have another lumen, another flow
    counts = {}
    for design in [a for a in sys.argv[1:] if a in DESIGNS] or DESIGNS:
        small, large = nl.load(design, "fovea3_2001"), nl.load(design, "fovea6_2001")
        ia, cp, same_way = m9.match(small, large, 1e-6)
        found = cp >= 0
        s_, l_ = ia[found], cp[found]
        rel = np.abs(small.radius[s_] - large.radius[l_]) / small.radius[s_]
        fs, fl = small.flow[s_], np.where(same_way[found], 1.0, -1.0) * large.flow[l_]
        ok = np.isfinite(fs) & np.isfinite(fl) & ~small.tree[s_]
        scale = np.maximum(np.abs(fs), np.abs(fl))
        frel = np.where(scale > 0, np.abs(fs - fl) / np.maximum(scale, 1e-300), 0.0)
        counts[design] = {
            "pieces_in_the_3mm_field": int(len(ia)),
            "with_the_same_piece_in_the_6mm_network": int(found.sum()),
            "with_another_lumen (more than 1e-9)": int((rel > 1e-9).sum()),
            "with_a_lumen_more_than_1_percent_off": int((rel > 0.01).sum()),
            "with_a_lumen_more_than_10_percent_off": int((rel > 0.10).sum()),
            "not_drawn_with_a_flow_more_than_1_percent_off": int((ok & (frel > 0.01)).sum()),
            "not_drawn_with_a_flow_more_than_10_percent_off": int((ok & (frel > 0.10)).sum()),
            "not_drawn_running_the_other_way": int((ok & (np.sign(fs) * np.sign(fl) < 0)).sum()),
            "flow_relative_difference_p95": float(np.quantile(frel[ok], 0.95)),
        }
        print(design, "eye 2001 in pieces:", counts[design])
    result["eye_2001_3mm_against_6mm_counted_in_pieces"] = counts
    # is the judge's rebuild of the 3 mm field of eye 2001 the delivered network, number for number
    rebuilt = {}
    for design in DESIGNS:
        a, b = nl.load(design, "fovea3_2001"), nl.load(design, "rebuilt_fovea3_2001")
        same = a.n_segments == b.n_segments and a.n_nodes == b.n_nodes
        if same:
            same = bool(np.array_equal(a.x, b.x) and np.array_equal(a.depth, b.depth) and np.array_equal(a.a, b.a) and np.array_equal(a.radius, b.radius) and np.array_equal(np.nan_to_num(a.flow), np.nan_to_num(b.flow)))
        rebuilt[design] = same
    result["rebuild_of_the_3mm_field_of_eye_2001_equals_the_delivered_network"] = rebuilt
    print("rebuild equals delivered:", rebuilt)
    (WORK / "m9b.json").write_text(json.dumps(nl.rounded(result), indent=1) + "\n")


if __name__ == "__main__":
    main()
