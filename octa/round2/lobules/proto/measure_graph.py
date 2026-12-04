"""Numbers of a network against the targets of the specification (its section 7), by the code of the
anatomy judge of round 1 (design/judging/anatomy_code: netlib, m1_beds_2mm_nasal, m24_fovea), so
that a network of this round and one of round 1 are measured by one definition.

    python measure_graph.py PREFIX OUT.json [label]

The network must hold the window of 1 x 1 mm at (2, 0) for the measures at 2 mm nasal (a field of
4 mm at (0.5, 0) does); the measures about the fovea need the fovea in the field.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
JUDGE = HERE.parents[2] / "design" / "judging" / "anatomy_code"
sys.path.insert(0, str(JUDGE))

import m1_beds_2mm_nasal as m1  # noqa: E402
import m24_fovea as m24  # noqa: E402
import netlib as nl  # noqa: E402

BED_NAMES = ("nerve fibre layer", "superficial", "intermediate", "deep")
TARGET_LENGTH = (21.0, 26.9, 23.6, 21.7)
TARGET_LOOP = (4940, 3954, 5424, 6867)


def between_junctions(net: nl.Net, window=None) -> dict:
    """Vessels of the capillary model between two junctions: length, length over chord, and how many
    vessels meet at a junction (definitions of the judge's m57: a vessel between junctions is a run
    of pieces through nodes at which exactly two pieces of the model meet)."""
    tree = net.tree
    strand = nl.strands(net, ~tree)
    degree = net.degree()
    tree_degree = np.bincount(np.concatenate([net.a[tree], net.b[tree]]), minlength=net.n_nodes)
    idx = np.flatnonzero(~tree)
    len3 = net.length3
    count = strand.max() + 1
    whole = np.bincount(strand[idx], weights=len3[idx], minlength=count)
    # the two ends of every vessel: nodes of it at which the model's degree is not 2
    own_degree = np.bincount(np.concatenate([net.a[idx], net.b[idx]]), minlength=net.n_nodes)
    ends = np.full((count, 2), -1)
    for node_of in (net.a[idx], net.b[idx]):
        is_end = own_degree[node_of] != 2
        for s, node in zip(strand[idx][is_end], node_of[is_end]):
            if ends[s, 0] < 0:
                ends[s, 0] = node
            elif ends[s, 1] < 0 and node != ends[s, 0]:
                ends[s, 1] = node
    both = (ends[:, 0] >= 0) & (ends[:, 1] >= 0)
    e0, e1 = ends[both, 0], ends[both, 1]
    cx, cy = net.centre
    half = net.side / 2
    mid_in = (np.abs((net.x[e0] + net.x[e1]) / 2 - cx) <= half) & (np.abs((net.y[e0] + net.y[e1]) / 2 - cy) <= half)
    if window is not None:
        (wx, wy), side = window
        mid_in = (np.abs((net.x[e0] + net.x[e1]) / 2 - wx) <= side / 2) & (np.abs((net.y[e0] + net.y[e1]) / 2 - wy) <= side / 2)
    whole_b = whole[both][mid_in]
    chord = np.sqrt((net.x[e0] - net.x[e1]) ** 2 + (net.y[e0] - net.y[e1]) ** 2 + (net.depth[e0] - net.depth[e1]) ** 2)[mid_in]
    ok = chord > 0.005
    node_field = (np.abs(net.x - cx) <= half) & (np.abs(net.y - cy) <= half)
    junction = node_field & (degree >= 3) & (tree_degree == 0)
    return {
        "vessels": int(len(whole_b)),
        "length_um_mean": float(1000 * whole_b.mean()),
        "length_um_median": float(1000 * np.median(whole_b)),
        "length_um_p5_p95": (1000 * np.quantile(whole_b, [0.05, 0.95])).tolist(),
        "length_over_chord_mean": float((whole_b[ok] / chord[ok]).mean()),
        "length_over_chord_median": float(np.median(whole_b[ok] / chord[ok])),
        "junctions_per_mm2": float(junction.sum() / net.side**2),
        "share_of_junctions_with_four_or_more_vessels": float((node_field & (degree >= 4) & (tree_degree == 0)).sum() / max(junction.sum(), 1)),
        "blind_ends_of_the_model_in_the_field": int((node_field & (degree == 1) & (tree_degree == 0)).sum()),
    }


def measure(prefix: str, label: str = "network") -> dict:
    net = nl.load(label, Path(prefix).name, Path(prefix))
    out: dict = {"prefix": str(prefix), "field": net.meta["field"], "segments": int(net.n_segments)}
    cx, cy = net.centre
    half = net.side / 2 + net.margin
    has_window = (cx - half <= 1.45) and (cx + half >= 2.55) and (abs(cy) + 0.55 <= half)
    if has_window:
        row = m1.measure(net, 1.0)
        beds = {}
        for name, target_length, target_loop in zip(BED_NAMES, TARGET_LENGTH, TARGET_LOOP):
            b = row["beds"][name]
            wall = b.get("loops_wall_to_wall_model_lumens", {})
            lines = b.get("loops", {})
            share, area = lines.get("share_of_window_in_closed_loops"), lines.get("mean_um2")
            closed = None
            if share is not None and area:
                closed = share / max(1.0 - 2.0 * 2e-3 * np.sqrt(area / np.pi), 1e-6)
            beds[name] = {
                "length_per_area_capillaries_under_10um_mm_per_mm2": b["capillaries_by_calibre_mm_per_mm2"],
                "length_per_area_all_vessels_of_the_model": b["all_vessels_not_drawn_mm_per_mm2"],
                "target_length": target_length,
                "loop_area_wall_to_wall_mean_um2": wall.get("mean_um2"),
                "loop_area_wall_to_wall_median_um2": wall.get("median_um2"),
                "loop_area_between_centrelines_mean_um2": area,
                "loop_area_cv": wall.get("cv"),
                "loops_counted": wall.get("loops_counted"),
                "target_loop": target_loop,
                "share_of_window_in_closed_loops": share,
                "closedness": closed,
                "closedness_with_drawn_vessels": None,
                "lumen_um_mean": b["lumen_um_capillaries_by_calibre"]["mean"],
                "lumen_um_sd": b["lumen_um_capillaries_by_calibre"]["sd"],
                "area_fraction_drawn_8p3um": b.get("lumen_area_fraction_drawn_8p3um"),
            }
        with_trees = row["beds"]["superficial"].get("loops_with_drawn_vessels", {})
        if with_trees.get("mean_um2"):
            beds["superficial"]["closedness_with_drawn_vessels"] = with_trees["share_of_window_in_closed_loops"] / max(1.0 - 2.0 * 2e-3 * np.sqrt(with_trees["mean_um2"] / np.pi), 1e-6)
            beds["superficial"]["loop_area_with_drawn_vessels_wall_to_wall_mean_um2"] = row["beds"]["superficial"].get("loops_with_drawn_vessels_wall_to_wall_model_lumens", {}).get("mean_um2")
        out["at_2mm_nasal_1mm_window"] = beds
        out["between_junctions_at_2mm_nasal"] = between_junctions(net, ((2.0, 0.0), 1.0))
    out["between_junctions_field"] = between_junctions(net)
    if abs(cx) - half < -0.9 and abs(cy) - half < -0.9:
        f = m24.measure(net)
        bands = f.get("bands_from_the_outline", {})
        rings = f.get("rings_about_the_centre", {})
        out["fovea"] = {
            "zone": {k: v for k, v in f.get("zone_all_vessels", {}).items() if not isinstance(v, (dict, list))},
            "zones_by_bed_largest_circle_um": {k: v.get("largest_inscribed_circle_um") for k, v in f.get("zones_by_bed", {}).items()},
            "bands_from_the_outline": bands,
            "rings_about_the_centre": rings,
            "declared_outline": f.get("declared_outline"),
            "terminal_ring": f.get("terminal_ring"),
        }
    # the capillary-free zone beside arteries, by the judge's measurement 6 (profile of superficial capillary length against the distance from the wall)
    try:
        import m6_free_zone as m6

        keep = {"length_of_these_vessels_mm": "vessel_mm", "plateau_90_to_150um_mm_per_mm2": "plateau_mm_per_mm2",
                "zone_width_um (profile first reaches half of the plateau)": "zone_width_um_half_plateau",
                "density_within_20um_of_the_wall_over_plateau": "within_20um_of_the_wall_over_plateau",
                "density_under_the_lumen_over_plateau": "under_the_lumen_over_plateau"}
        profiles = m6.measure(net, None)["profiles"]
        out["free_zone"] = {name: {short: row.get(long) for long, short in keep.items()} for name, row in profiles.items() if name.startswith("arteries") and "plateau_90_to_150um_mm_per_mm2" in row}
    except Exception as error:  # the measurement is the judge's; say what failed instead of hiding it
        out["free_zone"] = {"failed": repr(error)}
    return nl.rounded(out)


if __name__ == "__main__":
    result = measure(sys.argv[1], sys.argv[3] if len(sys.argv) > 3 else "network")
    Path(sys.argv[2]).write_text(json.dumps(result, indent=1) + "\n")
    if "at_2mm_nasal_1mm_window" in result:
        for name, row in result["at_2mm_nasal_1mm_window"].items():
            print(f"{name:18s} length {row['length_per_area_capillaries_under_10um_mm_per_mm2']:6.2f} (target {row['target_length']}) all {row['length_per_area_all_vessels_of_the_model']:6.2f}"
                  f" | loop wall-to-wall {row['loop_area_wall_to_wall_mean_um2']} median {row['loop_area_wall_to_wall_median_um2']} (target {row['target_loop']}) n {row['loops_counted']}"
                  f" | closed {row['closedness']} (with drawn vessels {row['closedness_with_drawn_vessels']}) | lumen {row['lumen_um_mean']} +- {row['lumen_um_sd']}")
        print("between junctions at 2 mm nasal:", json.dumps(result["between_junctions_at_2mm_nasal"]))
    print("between junctions, field:", json.dumps(result["between_junctions_field"]))
    if "fovea" in result:
        print("fovea zone:", json.dumps(result["fovea"]["zone"]))
        print("largest circle by bed:", json.dumps(result["fovea"]["zones_by_bed_largest_circle_um"]))
