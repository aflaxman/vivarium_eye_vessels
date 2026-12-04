"""Everything measured in this stage in one file: measured.json (beside design.md), from the result files under work/.

    collect.py            a result that is not there yet is left out and named under "missing"

Each quantity stands by itself, with whose code measured it; there is no sum over quantities."""
import glob
import json
import time
from pathlib import Path

import numpy as np

B = Path(__file__).resolve().parent.parent
W = B / "work"
OCTA = B.parents[2]
JUDGE = OCTA / "round3" / "judging" / "anatomy_b" / "work"
EYES = list(range(6001, 6009))
missing: list[str] = []


def load(path) -> dict | None:
    path = Path(path)
    if not path.exists():
        missing.append(str(path).replace(str(B) + "/", ""))
        return None
    return json.loads(path.read_text())


def get(d, *keys):
    for k in keys:
        if d is None:
            return None
        d = d.get(k) if isinstance(d, dict) else None
    return d


def spread(values, digits=2) -> dict:
    v = [x for x in values if x is not None and np.isfinite(x)]
    if not v:
        return dict(n=0)
    return dict(n=len(v), mean=round(float(np.mean(v)), digits), sd=round(float(np.std(v, ddof=1)) if len(v) > 1 else 0.0, digits), least=round(float(min(v)), digits),
                most=round(float(max(v)), digits), by_eye=[round(float(x), digits) for x in v])


out: dict = dict(what="round 3, third stage: the bed of the nerve fibre layer by rule 3.6; before = the refined combined prototype as delivered (octa/round3/combined/networks)",
                 written=time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime()), eyes=EYES)

# ---- 1. how much bed a macular field holds: by ring and side, beside rule 2.2 by itself (bedprofile.py, mine)
prof: dict = {}
for which in ("before", "now"):
    rows = [load(W / "profile" / f"{which}_{s}_3mm.json") for s in EYES]
    for region in ("field proper", "ring 0.5 to 1.4 mm", "ring 0.5 to 1.4 mm, nasal", "ring 0.5 to 1.4 mm, temporal", "ring 0.5 to 1.4 mm, superior", "ring 0.5 to 1.4 mm, inferior"):
        e = prof.setdefault(region, {})
        e[f"{which}_bed_mm_per_mm2"] = spread([get(r, "whole", region, "bed_mm_per_mm2") for r in rows])
        if which == "now":
            e["now_links_mm_per_mm2"] = spread([get(r, "whole", region, "links_mm_per_mm2") for r in rows])
            e["rule_2_2_by_itself_mm_per_mm2"] = spread([get(r, "whole", region, "expected_by_rule_mm_per_mm2") for r in rows])
            e["nfl_um_mean"] = spread([get(r, "whole", region, "nfl_um_mean") for r in rows], 1)
            e["share_of_the_area_where_the_bed_is_present"] = spread([get(r, "whole", region, "share_of_the_area_where_the_bed_is_present") for r in rows], 3)
    rings = next((r["rings_mm"] for r in rows if r), [])
    for k, ring in enumerate(rings):
        e = prof.setdefault("rings of 0.25 mm about the fovea (3 mm field)", {}).setdefault(f"{ring[0]:.2f}-{ring[1]:.2f}", {})
        e[f"{which}_bed"] = spread([get(r, "all_sides")[k]["bed_mm_per_mm2"] if r else None for r in rows])
        for side in ("nasal", "temporal", "superior", "inferior"):
            e[f"{which}_bed_{side}"] = spread([r["by_side"][side][k]["bed_mm_per_mm2"] if r else None for r in rows])
        if which == "now":
            e["rule_2_2"] = spread([get(r, "all_sides")[k]["expected_by_rule_mm_per_mm2"] if r else None for r in rows])
            e["now_links"] = spread([get(r, "all_sides")[k]["links_mm_per_mm2"] if r else None for r in rows])
    prof.setdefault("superficial slab of the AngioVue and Triton cut, ring 0.5 to 1.4 mm", {})[f"{which}_bed_mm_per_mm2"] = spread([get(r, "slab", "bed_in_the_superficial_slab_ring_mm_per_mm2") for r in rows])
    if which == "now":
        prof["superficial slab of the AngioVue and Triton cut, ring 0.5 to 1.4 mm"]["now_links_mm_per_mm2"] = spread([get(r, "slab", "links_in_the_superficial_slab_ring_mm_per_mm2") for r in rows])
six = {which: load(W / "profile" / f"{which}_6001_6mm.json") for which in ("before", "now")}
if six["now"] and six["before"]:
    prof["eye 6001, 6 mm field, rings of 0.25 mm to 3 mm: [ring, before, now, links now, rule 2.2, nasal before/now, temporal before/now, superior before/now, inferior before/now]"] = [
        [f"{r[0]:.2f}-{r[1]:.2f}", round(six["before"]["all_sides"][k]["bed_mm_per_mm2"], 2), round(six["now"]["all_sides"][k]["bed_mm_per_mm2"], 2), round(six["now"]["all_sides"][k]["links_mm_per_mm2"], 2),
         round(six["now"]["all_sides"][k]["expected_by_rule_mm_per_mm2"], 2)] + [round(six[w]["by_side"][side][k]["bed_mm_per_mm2"], 2) for side in ("nasal", "temporal", "superior", "inferior") for w in ("before", "now")]
        for k, r in enumerate(six["now"]["rings_mm"])]
expected = load(W / "profile" / "expected_by_rule.json")
out["how_much_bed_a_macular_field_holds (bedprofile.py and expect.py, the builder's)"] = dict(by_region=prof, rule_by_itself_and_what_sets_it=expected)

# ---- 2. the window of 1 x 1 mm at (2, 0): the judge's nasal part on 4 mm fields about (0.5, 0)
win: dict = {}
jb = [load(JUDGE / "m" / "combined" / f"{s}_m4.json") for s in EYES]
jn = [load(W / "m" / f"now_{s}_m4.json") for s in EYES]
mine = [load(W / "profile" / f"now_{s}_m4.json") for s in EYES]
NFL = "nerve fibre layer"
win["target"] = "21.0 mm/mm2 +- 12 % (18.5 to 23.5; Chan 2012, 2 mm nasal of the fovea); loop area 4,940 um2; closedness at least 0.60 (A4)"
for which, rows in (("before", jb), ("now", jn)):
    win[f"{which}_length_by_label_mm_per_mm2 (judge)"] = spread([get(r, "nasal", "1mm", "beds", NFL, "capillaries_by_label_mm_per_mm2") for r in rows])
    win[f"{which}_connecting_by_label_mm_per_mm2 (judge; the links are in it)"] = spread([get(r, "nasal", "1mm", "beds", "connecting", "capillaries_by_label_mm_per_mm2") for r in rows])
    win[f"{which}_lumen_um_mean (judge)"] = spread([get(r, "nasal", "1mm", "beds", NFL, "lumen_um_capillaries_by_calibre", "mean") for r in rows])
    win[f"{which}_lumen_um_sd (judge)"] = spread([get(r, "nasal", "1mm", "beds", NFL, "lumen_um_capillaries_by_calibre", "sd") for r in rows])
    for name in ("loops", "share_of_window_in_closed_loops", "mean_um2", "median_um2"):
        win[f"{which}_loops_between_centrelines_{name} (judge)"] = spread([get(r, "nasal", "loops_1mm", NFL, "between_centrelines", name) for r in rows], 3 if "share" in name else 0)
    win[f"{which}_closedness_round1_rule_between_centrelines (judge)"] = spread([get(r, "nasal", "loops_1mm", NFL, "round1_rule_between_centrelines", "closedness") for r in rows], 3)
    win[f"{which}_loop_area_round1_rule_mean_um2 (judge)"] = spread([get(r, "nasal", "loops_1mm", NFL, "round1_rule_between_centrelines", "mean_um2") for r in rows], 0)
    st = [get(r, "strands", "nasal_window_1mm", "beds", NFL) for r in rows]
    win[f"{which}_vessels_between_junctions (judge)"] = spread([get(r, "vessels_between_junctions") for r in st], 0)
    win[f"{which}_vessel_between_junctions_length_um_mean (judge)"] = spread([get(r, "length_um", "mean") for r in st], 0)
    win[f"{which}_length_over_chord_en_face_mean (judge)"] = spread([get(r, "length_over_chord_en_face", "mean") for r in st], 3)
    win[f"{which}_turn_deg_per_100um (judge)"] = spread([get(r, "turn_deg_per_100um (sum of turns between pieces over length)") for r in st], 1)
    win[f"{which}_through_vessel_length_um_mean (judge)"] = spread([get(r, "through_vessels", "length_um", "mean") for r in st], 0)
win["now_bed_mm_per_mm2 (mine)"] = spread([get(r, "whole", "window 1 x 1 mm at (2, 0)", "bed_mm_per_mm2") for r in mine])
win["now_links_mm_per_mm2 (mine)"] = spread([get(r, "whole", "window 1 x 1 mm at (2, 0)", "links_mm_per_mm2") for r in mine])
win["rule_2_2_by_itself_mm_per_mm2 (mine)"] = spread([get(r, "whole", "window 1 x 1 mm at (2, 0)", "expected_by_rule_mm_per_mm2") for r in mine])
mw = [load(W / "bed" / f"now_{s}_m4win.json") for s in EYES]
C = "capillaries (courses along the fibres, both ends in what is saved, middle in the region)"
J = "joins (courses across the fibres)"
win["now_capillary_length_between_ends_um_mean (mine)"] = spread([get(r, C, "length_between_ends_um", "mean") for r in mw], 0)
win["now_capillary_length_between_ends_um_median (mine)"] = spread([get(r, C, "length_between_ends_um", "median") for r in mw], 0)
win["now_joins_per_mm_of_capillary (mine)"] = spread([get(r, J, "per_mm_of_capillary") for r in mw])
win["now_links_per_mm_of_capillary (mine)"] = spread([get(r, "links", "per_mm_of_capillary") for r in mw])
win["now_share_of_the_bed_in_joins (mine)"] = spread([get(r, "length", "share_of_the_bed_in_joins") for r in mw], 3)
out["window_1x1mm_at_2mm_nasal"] = win

# ---- 3. the bed in the 3 mm field: capillaries, joins, links, depth (bedmeasure.py, mine); the judge's strands and directions
bed: dict = {}
for which in ("before", "now"):
    rows = [load(W / "bed" / f"{which}_{s}_f3.json") for s in EYES]
    bed[f"{which}_capillaries_counted"] = spread([get(r, C, "count") for r in rows], 0)
    for name, keys, digits in (("capillary_length_between_ends_um_mean", (C, "length_between_ends_um", "mean"), 0), ("capillary_length_between_ends_um_median", (C, "length_between_ends_um", "median"), 0),
                               ("capillary_length_between_ends_um_p95", (C, "length_between_ends_um", "p95"), 0), ("capillary_length_over_chord_mean", (C, "length_over_chord", "mean"), 4),
                               ("capillary_length_over_chord_p95", (C, "length_over_chord", "p95"), 4), ("capillary_angle_to_the_fibre_axis_deg_mean", (C, "angle_to_the_fibre_axis_deg_mean_of_a_capillary", "mean"), 2),
                               ("joins_per_mm_of_capillary", (J, "per_mm_of_capillary"), 2), ("join_length_um_mean", (J, "length_um", "mean"), 1), ("join_angle_to_the_fibre_axis_deg_mean", (J, "angle_to_the_fibre_axis_deg", "mean"), 1),
                               ("share_of_the_bed_in_joins", ("length", "share_of_the_bed_in_joins"), 3), ("links_per_mm_of_capillary", ("links", "per_mm_of_capillary"), 2), ("links_per_mm2", ("links", "per_mm2"), 1),
                               ("link_length_um_mean", ("links", "length_um", "mean"), 1), ("share_of_capillaries_without_a_link", ("links", "capillaries_without_a_link", "share"), 3),
                               ("share_of_capillary_length_without_a_link", ("links", "capillaries_without_a_link", "share_of_capillary_length"), 4),
                               ("nodes_where_the_bed_meets_another_vessel_per_mm_of_bed (round 1's bed has no links)", ("links", "per_mm_of_bed"), 2),
                               ("share_of_length_below_the_border_to_the_ganglion_cell_layer", ("depth", "share_of_length_below_the_border_to_the_ganglion_cell_layer"), 4),
                               ("share_of_length_above_the_inner_limiting_membrane", ("depth", "share_of_length_above_the_inner_limiting_membrane"), 4),
                               ("largest_depth_step_over_two_pieces_in_a_row_um", ("depth", "step_over_two_pieces_in_a_row_um", "most"), 2),
                               ("depth_um_mean", ("depth", "depth_um", "mean"), 1), ("depth_as_a_share_of_the_layer_mean", ("depth", "depth_as_a_share_of_the_layer", "mean"), 3),
                               ("lumen_um_mean", ("lumen_um (diameter, pieces of the bed in the region)", "mean"), 2), ("lumen_um_sd", ("lumen_um (diameter, pieces of the bed in the region)", "sd"), 2),
                               ("angle_of_all_pieces_share_within_10_deg_of_the_fibre_axis", ("angle_to_the_fibre_axis_of_all_pieces_of_the_bed_in_the_region", "share_of_length_within_10_deg"), 3),
                               ("angle_of_all_pieces_share_within_10_deg_of_the_perpendicular", ("angle_to_the_fibre_axis_of_all_pieces_of_the_bed_in_the_region", "share_of_length_within_10_deg_of_the_perpendicular"), 3)):
        bed[f"{which}_{name}"] = spread([get(r, *keys) for r in rows], digits)
    jr = [load((JUDGE / "m" / "combined" / f"{s}_fovea3.json") if which == "before" else (W / "m" / f"now_{s}_fovea3.json")) for s in EYES]
    bed[f"{which}_ring_by_label_mm_per_mm2 (judge)"] = spread([get(r, "basic", "parafoveal_ring_0.5_to_1.4mm", "beds", NFL, "capillaries_by_label_mm_per_mm2") for r in jr])
    bed[f"{which}_ring_connecting_by_label_mm_per_mm2 (judge)"] = spread([get(r, "basic", "parafoveal_ring_0.5_to_1.4mm", "beds", "connecting", "capillaries_by_label_mm_per_mm2") for r in jr])
    bed[f"{which}_ring_superficial_by_label_mm_per_mm2 (judge)"] = spread([get(r, "basic", "parafoveal_ring_0.5_to_1.4mm", "beds", "superficial", "capillaries_by_label_mm_per_mm2") for r in jr])
    st = [get(r, "strands", "parafoveal_ring_0.5_to_1.4mm", "beds", NFL) for r in jr]
    bed[f"{which}_ring_vessels_between_junctions (judge)"] = spread([get(r, "vessels_between_junctions") for r in st], 0)
    bed[f"{which}_ring_vessel_length_um_mean (judge)"] = spread([get(r, "length_um", "mean") for r in st], 0)
    bed[f"{which}_ring_length_over_chord_en_face_mean (judge)"] = spread([get(r, "length_over_chord_en_face", "mean") for r in st], 3)
    bed[f"{which}_alignment_in_blocks_of_150um (judge)"] = spread([get(r, "directions", "local_order", NFL, "alignment_in_blocks_of_150um") for r in jr], 3)
    # wiring
    w = [get(r, "wiring") for r in jr]
    bed[f"{which}_blind_ends_in_what_is_saved (judge)"] = spread([get(r, "ends_and_islands", "blind_ends_of_vessels_not_drawn_in_what_is_saved") for r in w], 0)
    bed[f"{which}_drawn_tips_with_nothing_at_the_tip_in_the_field (judge)"] = spread([get(r, "ends_and_islands", "tips_of_drawn_vessels_with_nothing_at_the_tip_in_the_field_proper") for r in w], 0)
    bed[f"{which}_islands_certain (judge)"] = spread([get(r, "ends_and_islands", "islands (parts without a drawn vessel)", "certain (no cut end)") for r in w], 0)
    bed[f"{which}_vessels_on_no_way_from_an_artery_to_a_vein (judge)"] = spread([get(r, "both_sides", "on_no_way_from_an_artery_to_a_vein") for r in w], 0)
    pairs = [get(r, "crossings_without_a_junction", "pairs") or {} for r in w]
    bed[f"{which}_lumens_through_each_other_with_the_nerve_fibre_bed_in_the_pair (judge; per 3 mm field)"] = spread([sum(v.get("at_one_depth", 0) for k, v in p.items() if "nerve fibre" in k) if p else None for p in pairs], 0)
    bed[f"{which}_lumens_through_each_other_all_pairs_without_it (judge; per 3 mm field)"] = spread([sum(v.get("at_one_depth", 0) for k, v in p.items() if "nerve fibre" not in k) if p else None for p in pairs], 0)
    bed[f"{which}_lumens_side_by_side_same_bed_mm_per_mm2 (judge)"] = spread([get(r, "lumens_side_by_side", "same_bed_by_bed_mm_per_mm2", NFL) for r in w], 3)
    bed[f"{which}_lumens_side_by_side_with_a_drawn_vessel_mm_per_mm2, all beds (judge)"] = spread([get(r, "lumens_side_by_side", "with_a_drawn_vessel_mm_per_mm2") for r in w], 3)
th = [load(W / "through" / f"now_{s}.json") for s in EYES]
bed["now_lumens_through_each_other_of_the_bed_or_a_link (through.py, mine, the judge's definition; per 3 mm field)"] = dict(
    by_eye=[get(r, "at_one_depth") for r in th], count=spread([sum((get(r, "at_one_depth") or {}).values()) if r else None for r in th], 0))
bed["now_link_pieces_nearer_in_space_than_the_two_radii_to_another_lumen (through.py, mine, a stricter count)"] = [get(r, "lumens_in_one_place") for r in th]
out["the_bed_in_the_3mm_field"] = bed

# ---- 4. what the build itself records (growth.nfl of every delivered network)
rec: dict = {}
for name in sorted(glob.glob(str(B / "networks" / "*.json")) + glob.glob(str(W / "not_delivered" / "*.json"))):
    if name.endswith(".build.json") or name.endswith("built.json"):
        continue
    meta = json.loads(Path(name).read_text())
    n = meta.get("growth", {}).get("nfl", {})
    build = load(name.replace(".json", ".build.json")) or {}
    rec[Path(name).stem] = dict(delivered="not_delivered" not in name, field=meta["field"], seconds_make=build.get("seconds_make"), peak_memory_mb=build.get("peak_memory_mb"), stages=build.get("stages"), load_note="built while about four other jobs ran",
                                bed_seconds=n.get("seconds"), bed_processor_seconds=n.get("processor_seconds"), segments=build.get("segments"),
                                starting_places=n.get("starting_places"), capillaries=n.get("capillaries"), length_step_by_step=n.get("length_in_what_is_saved_step_by_step"),
                                joins=n.get("joins"), links=n.get("links"), nerve_head=n.get("nerve_head"), removal=n.get("removal"), tips=meta.get("growth", {}).get("wiring", {}))
out["records_of_the_builds"] = rec
made = [get(rec.get(f"eye{s}_3mm_fovea"), "length_step_by_step") for s in EYES]
steps = {}
for k in (made[0] or {}):
    steps[k] = spread([m.get(k) if m else None for m in made], 3 if "over" in k else 1)
out["length_in_what_is_saved_step_by_step, eight 3 mm fields"] = steps
out["removal, eight 3 mm fields"] = {k: spread([get(rec.get(f"eye{s}_3mm_fovea"), "removal", k) for s in EYES], 3) for k in ("share_of_the_bed_taken_out_in_what_is_saved", "widest_branch_taken_out_mm", "blind_ends_beyond_the_bound_taken_out_mm")}
out["removal, eight 3 mm fields"]["left_standing_on_no_way_in_what_is_saved_pieces"] = [get(rec.get(f"eye{s}_3mm_fovea"), "removal", "left_standing_on_no_way_in_what_is_saved", "pieces") for s in EYES]

# ---- 5. the rules
rules: dict = {}
rules["A2 same bytes"] = (W / "same" / "bytes.txt").read_text().splitlines() if (W / "same" / "bytes.txt").exists() else None


def pairs_of(pattern: str) -> dict:
    res = {}
    for path in sorted(glob.glob(str(W / "same" / pattern))):
        r = json.loads(Path(path).read_text())
        res[Path(path).stem] = dict(pieces=[r["a_in_b"]["pieces"], r["b_in_a"]["pieces"]], without_the_same_piece=[r["a_in_b"].get("without_the_same_piece"), r["b_in_a"].get("without_the_same_piece")],
                                    another_lumen=[r["a_in_b"].get("with_another_lumen"), r["b_in_a"].get("with_another_lumen")], another_label=[r["a_in_b"].get("with_another_kind_bed_or_role"), r["b_in_a"].get("with_another_kind_bed_or_role")],
                                    nerve_fibre_bed=[get(r, w, "by_bed (pieces that are not drawn)", NFL) and [get(r, w, "by_bed (pieces that are not drawn)", NFL, k) for k in ("pieces", "without", "another_lumen")] for w in ("a_in_b", "b_in_a")],
                                    connecting=[get(r, w, "by_bed (pieces that are not drawn)", "connecting") and [get(r, w, "by_bed (pieces that are not drawn)", "connecting", k) for k in ("pieces", "without", "another_lumen")] for w in ("a_in_b", "b_in_a")])
    return res


rules["A1 same tissue: 3 mm at the fovea in the 4 mm field about (0.5, 0)"] = pairs_of("shift_*.json")
rules["A1 same tissue: 3 mm at the fovea in the 6 mm field"] = pairs_of("six_*.json")
rules["A1 same tissue: 3 mm about (0.137, -0.291) in the 6 mm field"] = pairs_of("odd_*.json")
rules["A1 same tissue on the nerve head: 3 mm about the disc centre + (0.2, 0.1) in the 4.5 mm disc field (eye 6001)"] = pairs_of("disc_*.json")
halo = {}
for path in sorted(glob.glob(str(W / "same" / "halo*_reach.json"))):
    halo[Path(path).stem] = json.loads(Path(path).read_text())
rules["A3 reach: halo against default (r3reach_depth.py of judge A)"] = halo
rules["A3 reach: halo against default, piece by piece (same_tissue.py)"] = pairs_of("halo*_saved.json") | pairs_of("halo*_field.json")
rules["against the delivered networks (requirement 4)"] = pairs_of("delivered_*.json")
rules["against the delivered networks: the pieces of the other beds that differ, by role (held.py, mine)"] = {Path(p).stem: json.loads(Path(p).read_text()) for p in sorted(glob.glob(str(W / "same" / "held_*.json")))}
cost = {}
for path in sorted(glob.glob(str(W / "q" / "*.build.json")) + glob.glob(str(B / "networks" / "*.build.json"))):
    b = json.loads(Path(path).read_text())
    cost[Path(path).name.replace(".build.json", "")] = dict(side=b.get("side"), centre=b.get("centre"), halo=b.get("halo"), seconds_make=b.get("seconds_make"), peak_memory_mb=b.get("peak_memory_mb"), stages=b.get("stages"))
rules["A5 cost (the judge's build_one.py; four cores shared with other jobs, load 4 to 5)"] = cost
out["rules"] = rules

# ---- 6. the nerve head
out["nerve_head (discmeasure.py, mine)"] = {Path(p).stem: json.loads(Path(p).read_text()) for p in sorted(glob.glob(str(W / "disc" / "*.json")))}
out["nerve_head: the judge's wiring rows without its lumens side by side (wiring_disc.py)"] = {Path(p).stem: {k: v for k, v in json.loads(Path(p).read_text()).items() if k in ("ends_and_islands", "both_sides")} for p in sorted(glob.glob(str(W / "m" / "now_*_wiring.json")))}
out["nerve_head, published"] = dict(yu_2015="spacing after projection through the whole layer 30 to 42 um within 1 mm of the disc edge, six sectors",
                                    mase_2016="device skeleton density 13.6 / 11.9 / 10.4 mm-1 at 0.5 / 2.5 / 5 mm from the disc edge (abstract only; a device's number, not a network's)",
                                    jia_2017="present where the layer is thicker than 17.9 um; device density 0.84 x (1 - 0.81^k), k = (thickness - 17.9) / 9 um")

# ---- 7. flow (the judge's flow_solve.py)
flow = {}
for which, path in [(f"before_{s}", JUDGE / "flow" / f"combined_{s}_fovea3.json") for s in (6001, 6005)] + [(f"now_{s}", W / "flow" / f"now_{s}.json") for s in (6001, 6005)]:
    d = load(path)
    if d:
        flow[which] = {case: {region: rows.get(NFL) for region, rows in get(d, "cases", case, "capillaries").items() if isinstance(rows, dict) and NFL in rows} for case in d.get("cases", {})}
        flow[which]["not_solved"] = {case: get(d, "cases", case, "not_solved") for case in d.get("cases", {})}
out["flow (flow_solve.py of the judge)"] = flow
own = {s: load(W / "flow" / f"own_{s}.json") for s in (6001, 6005)}
out["flow of the bed by the prototype's own solve (bedflow.py, mine)"] = own

# ---- 8. pictures
har = {}
for path in sorted(glob.glob(str(W / "harness" / "*.json"))):
    d = json.loads(Path(path).read_text())
    rows = get(d, "pictures", "devices", "angiovue_3mm", "VL")
    har[Path(path).stem] = dict(probe=d.get("probe"), rows=rows[0]["rows"] if rows else None, nerve_fibre_bed_in_the_slab_ring_mm_per_mm2=get(d, "network", "slab", "nerve_fibre_bed_mm_per_mm2"),
                                capillaries_of_the_three_beds_in_the_slab=get(d, "network", "slab", "capillaries_mm_per_mm2"), all_in_the_slab=get(d, "network", "slab", "all_mm_per_mm2"))
out["pictures: harness of the macula study, AngioVue 3 mm, quick (one acquisition; three SD of one acquisition is 0.06 for the closed share at equal length)"] = har
out["pictures: renderer of round 3 and judge B's measures (Triton, PLEX Elite)"] = load(W / "pictures" / "table.json")
out["probes (networks changed for a test; never delivered)"] = {Path(p).stem: json.loads(Path(p).read_text()) for p in sorted(glob.glob(str(W / "probes" / "*.record.json")))}
out["missing"] = missing
(B / "measured.json").write_text(json.dumps(out, indent=1, default=str) + "\n")
print("measured.json written;", len(missing), "results missing:", missing[:12])
