"""Rows of the judge's table for the refined prototype before and with the nerve fibre bed by rule 3.6.

    python jm_rows.py OUT.json

before: the measurement files of anatomy judge B of round 3 (octa/round3/judging/anatomy_b/work/m/combined; his numbers,
by the same code); now: the same parts of measure_net.py, unchanged, on the judge's builds (work/m/nfl). A cell is the
mean and SD over the eyes that both columns have; each quantity by itself.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

J = Path(__file__).resolve().parent.parent
BEFORE = J.parents[1] / "judging" / "anatomy_b" / "work" / "m" / "combined"
NOW = J / "work" / "m" / "nfl"
EIGHT = range(6001, 6009)


def g(d, *keys):
    for k in keys:
        if not isinstance(d, dict):
            return None
        d = d.get(k)
    return d


def cell(values):
    v = [float(x) for x in values if x is not None]
    if not v:
        return None
    return {"mean": round(float(np.mean(v)), 4), "sd": round(float(np.std(v, ddof=1)), 4) if len(v) > 1 else 0.0, "n": len(v), "by_eye": [round(x, 4) for x in v]}


def pair_sum(m, first, what="at_one_depth", others=None):
    pairs = g(m, "wiring", "crossings_without_a_junction", "pairs")
    if pairs is None:
        return None
    total = 0.0
    for key, v in pairs.items():
        a, b = key.split(" x ")
        if first in (a, b):
            other = b if a == first else a
            if others is None or other in others:
                total += v[what]
    return total


ROWS3 = {
    "nerve fibre bed, length in the ring 0.5 to 1.4 mm by calibre (mm/mm2)": lambda m: g(m, "basic", "parafoveal_ring_0.5_to_1.4mm", "beds", "nerve fibre layer", "capillaries_by_calibre_mm_per_mm2"),
    "superficial bed, the same": lambda m: g(m, "basic", "parafoveal_ring_0.5_to_1.4mm", "beds", "superficial", "capillaries_by_calibre_mm_per_mm2"),
    "intermediate bed, the same": lambda m: g(m, "basic", "parafoveal_ring_0.5_to_1.4mm", "beds", "intermediate", "capillaries_by_calibre_mm_per_mm2"),
    "deep bed, the same": lambda m: g(m, "basic", "parafoveal_ring_0.5_to_1.4mm", "beds", "deep", "capillaries_by_calibre_mm_per_mm2"),
    "vessels between beds (label 4), not drawn, in the ring (mm/mm2)": lambda m: g(m, "basic", "parafoveal_ring_0.5_to_1.4mm", "beds", "connecting", "all_vessels_not_drawn_mm_per_mm2"),
    "blind ends of vessels not drawn, field proper": lambda m: g(m, "wiring", "ends_and_islands", "blind_ends_of_vessels_not_drawn_in_the_field_proper"),
    "islands, certain": lambda m: g(m, "wiring", "ends_and_islands", "islands (parts without a drawn vessel)", "certain (no cut end)"),
    "tips of drawn vessels with nothing at the tip, field proper": lambda m: g(m, "wiring", "ends_and_islands", "tips_of_drawn_vessels_with_nothing_at_the_tip_in_the_field_proper"),
    "vessels on no way from an artery to a vein": lambda m: g(m, "wiring", "both_sides", "on_no_way_from_an_artery_to_a_vein"),
    "their length (mm)": lambda m: g(m, "wiring", "both_sides", "their_length_mm"),
    "of it in the nerve fibre bed (mm)": lambda m: g(m, "wiring", "both_sides", "by_bed_mm", "nerve fibre layer"),
    "parts that touch only arteries or only veins or neither, certain": lambda m: sum(g(m, "wiring", "both_sides", "parts_of_the_graph_of_vessels_not_drawn", k, "parts") or 0 for k in ("arteries only, certain", "veins only, certain", "neither, certain")) if g(m, "wiring", "both_sides") else None,
    "superficial bed in its largest connected part": lambda m: g(m, "wiring", "ends_and_islands", "share_of_a_bed_in_its_largest_connected_part (the bed's own vessels, field proper)", "superficial"),
    "lumens through each other with the nerve fibre bed in the pair, per 3 mm field (crossings at one depth)": lambda m: pair_sum(m, "nerve fibre bed"),
    "  of these with a drawn artery or vein": lambda m: pair_sum(m, "nerve fibre bed", others=("drawn artery", "drawn vein")),
    "  with itself": lambda m: pair_sum(m, "nerve fibre bed", others=("nerve fibre bed",)),
    "  with the superficial bed": lambda m: pair_sum(m, "nerve fibre bed", others=("superficial bed",)),
    "  with the intermediate or the deep bed": lambda m: pair_sum(m, "nerve fibre bed", others=("intermediate bed", "deep bed")),
    "  with a vessel between beds (label 4; now the links are among them)": lambda m: pair_sum(m, "nerve fibre bed", others=("vessel between beds",)),
    "nerve fibre bed against superficial bed: crossings en face per mm2": lambda m: g(m, "wiring", "crossings_without_a_junction", "pairs", "nerve fibre bed x superficial bed", "cross_en_face_per_mm2"),
    "  of these at one depth, per mm2": lambda m: g(m, "wiring", "crossings_without_a_junction", "pairs", "nerve fibre bed x superficial bed", "at_one_depth_per_mm2"),
    "vessels between beds (label 4) against anything, lumens through each other per field": lambda m: pair_sum(m, "vessel between beds"),
    "  against the superficial bed": lambda m: pair_sum(m, "vessel between beds", others=("superficial bed",)),
    "  against the intermediate or the deep bed": lambda m: pair_sum(m, "vessel between beds", others=("intermediate bed", "deep bed")),
    "  against a drawn artery or vein": lambda m: pair_sum(m, "vessel between beds", others=("drawn artery", "drawn vein")),
    "vessels not drawn through the lumen of a drawn vessel, crossings at one depth per mm2 (row 72)": lambda m: g(m, "wiring", "crossings_without_a_junction", "not_drawn_against_drawn_at_one_depth_per_mm2"),
    "same-bed crossings at one depth per field, beds 1 to 3 (row 68)": lambda m: g(m, "wiring", "crossings_without_a_junction", "same_bed_at_one_depth"),
    "lumens side by side: the nerve fibre bed with itself (mm/mm2)": lambda m: g(m, "wiring", "lumens_side_by_side", "same_bed_by_bed_mm_per_mm2", "nerve fibre layer"),
    "lumens side by side: any vessel not drawn with a drawn vessel (mm/mm2)": lambda m: g(m, "wiring", "lumens_side_by_side", "with_a_drawn_vessel_mm_per_mm2"),
    "lumens side by side: with a vessel of another label (mm/mm2)": lambda m: g(m, "wiring", "lumens_side_by_side", "with_a_vessel_of_another_label_mm_per_mm2"),
    "lumens side by side: the superficial bed with itself (mm/mm2)": lambda m: g(m, "wiring", "lumens_side_by_side", "same_bed_by_bed_mm_per_mm2", "superficial"),
    "superficial bed, vessel between junctions in the ring: mean length (um)": lambda m: g(m, "strands", "parafoveal_ring_0.5_to_1.4mm", "beds", "superficial", "length_um", "mean"),
    "superficial bed, vessels between junctions in the ring (number)": lambda m: g(m, "strands", "parafoveal_ring_0.5_to_1.4mm", "beds", "superficial", "vessels_between_junctions"),
    "nerve fibre bed, vessel between junctions in the ring: mean length (um)": lambda m: g(m, "strands", "parafoveal_ring_0.5_to_1.4mm", "beds", "nerve fibre layer", "length_um", "mean"),
    "nerve fibre bed, the same: length over chord en face": lambda m: g(m, "strands", "parafoveal_ring_0.5_to_1.4mm", "beds", "nerve fibre layer", "length_over_chord_en_face", "mean"),
    "junctions off the drawn vessels per mm2 of the ring (all)": lambda m: g(m, "strands", "parafoveal_ring_0.5_to_1.4mm", "junctions_off_the_drawn_vessels", "all", "per_mm2"),
    "share of junctions with four or more vessels (all, ring)": lambda m: g(m, "strands", "parafoveal_ring_0.5_to_1.4mm", "junctions_off_the_drawn_vessels", "all", "share_with_four_or_more_vessels"),
}
NFL = ("nasal", "loops_1mm", "nerve fibre layer")
ROWS4 = {
    "nerve fibre bed at 2 mm nasal, window 1 x 1 mm: length by calibre (mm/mm2)": lambda m: g(m, "nasal", "1mm", "beds", "nerve fibre layer", "capillaries_by_calibre_mm_per_mm2"),
    "the same by label": lambda m: g(m, "nasal", "1mm", "beds", "nerve fibre layer", "capillaries_by_label_mm_per_mm2"),
    "superficial bed in that window (mm/mm2)": lambda m: g(m, "nasal", "1mm", "beds", "superficial", "capillaries_by_calibre_mm_per_mm2"),
    "vessels between beds (label 4), not drawn, in that window (mm/mm2)": lambda m: g(m, "nasal", "1mm", "beds", "connecting", "all_vessels_not_drawn_mm_per_mm2"),
    "nerve fibre bed: share of the window in closed loops, between centrelines, padded raster": lambda m: g(m, *NFL, "between_centrelines", "share_of_window_in_closed_loops"),
    "nerve fibre bed: loop area between centrelines, mean (um2)": lambda m: g(m, *NFL, "between_centrelines", "mean_um2"),
    "nerve fibre bed: loop area wall to wall, mean (um2)": lambda m: g(m, *NFL, "wall_to_wall", "mean_um2"),
    "nerve fibre bed: loop area wall to wall, median (um2)": lambda m: g(m, *NFL, "wall_to_wall", "median_um2"),
    "nerve fibre bed: slivers under 100 um2 between centrelines (per mm2)": lambda m: g(m, *NFL, "between_centrelines", "slivers_under_100um2"),
    "nerve fibre bed: loops, length over width, median": lambda m: g(m, *NFL, "between_centrelines", "length_over_width_median"),
    "nerve fibre bed: closedness by round 1's rule, wall to wall (spec A4)": lambda m: g(m, *NFL, "round1_rule_wall_to_wall", "closedness"),
    "nerve fibre bed: closedness by round 1's rule, between centrelines": lambda m: g(m, *NFL, "round1_rule_between_centrelines", "closedness"),
    "nerve fibre bed: loop area by round 1's rule, wall to wall, mean (um2)": lambda m: g(m, *NFL, "round1_rule_wall_to_wall", "mean_um2"),
    "nerve fibre bed, vessel between junctions in the window: mean length (um)": lambda m: g(m, "strands", "nasal_window_1mm", "beds", "nerve fibre layer", "length_um", "mean"),
    "nerve fibre bed, the same: length over chord en face, mean": lambda m: g(m, "strands", "nasal_window_1mm", "beds", "nerve fibre layer", "length_over_chord_en_face", "mean"),
    "nerve fibre bed, the same: turn per 100 um (degrees)": lambda m: g(m, "strands", "nasal_window_1mm", "beds", "nerve fibre layer", "turn_deg_per_100um (sum of turns between pieces over length)"),
    "superficial bed, vessel between junctions in the window: mean length (um)": lambda m: g(m, "strands", "nasal_window_1mm", "beds", "superficial", "length_um", "mean"),
    "junctions off the drawn vessels per mm2 of the window (all)": lambda m: g(m, "strands", "nasal_window_1mm", "junctions_off_the_drawn_vessels", "all", "per_mm2"),
    "share of junctions with four or more vessels (all, window)": lambda m: g(m, "strands", "nasal_window_1mm", "junctions_off_the_drawn_vessels", "all", "share_with_four_or_more_vessels"),
}


def main() -> None:
    out = {"3 mm fields at the fovea, eyes 6001 to 6008": {}, "4 mm fields about (0.5, 0), eyes 6001 to 6008": {}}
    for title, rows, suffix in ((list(out)[0], ROWS3, "fovea3"), (list(out)[1], ROWS4, "m4")):
        before, now = {}, {}
        for s in EIGHT:
            for store, folder in ((before, BEFORE), (now, NOW)):
                path = folder / f"{s}_{suffix}.json"
                if path.exists():
                    store[s] = json.loads(path.read_text())
        both = [s for s in EIGHT if s in before and s in now]
        out[title]["eyes"] = both
        for name, f in rows.items():
            out[title][name] = {"before": cell([f(before[s]) for s in both]), "now": cell([f(now[s]) for s in both])}
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + "\n")
    for title, rows in out.items():
        print("##", title, rows.get("eyes"))
        for name, v in rows.items():
            if name == "eyes":
                continue
            b, n = v["before"], v["now"]
            fmt = lambda c: "-" if c is None else f"{c['mean']:.4g} +- {c['sd']:.3g}"
            print(f"{name} | {fmt(b)} | {fmt(n)}")


if __name__ == "__main__":
    main()
