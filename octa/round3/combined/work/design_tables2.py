"""design_tables2.py : section 6 of design.md from measured.json (every number by the round 3 anatomy judge's code unless a row says otherwise); also
work/summary_rows.json, the same rows as data (id, target, mine, by_whose_code, verdict)."""
import json
R = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined/"
M = json.load(open(R + "measured.json"))
Q = M["requirements"]


def g(d, *keys, default=None):
    for k in keys:
        if isinstance(d, dict):
            hit = [kk for kk in d if kk == k] or [kk for kk in d if kk.startswith(k)]
            d = d[hit[0]] if hit else None
        elif isinstance(d, list) and isinstance(k, int) and k < len(d):
            d = d[k]
        else:
            return default
    return default if d is None else d


def pm(d, digits=3, each=False):
    if not isinstance(d, dict) or d.get("mean") is None:
        return "n/a"
    s = f"{d['mean']:.{digits}f} +- {d['sd']:.{digits}f}"
    if each:
        s += " (" + ", ".join("n/a" if v is None else f"{v:.{digits}f}" for v in d["each"]) + ")"
    else:
        s += f" ({d['least']:.{digits}f} to {d['most']:.{digits}f})"
    return s


def m1(d, digits=3):
    return "n/a" if not isinstance(d, dict) or d.get("mean") is None else f"{d['mean']:.{digits}f}"


rows = []
def row(rid, target, v1, mine, code, verdict):
    rows.append(dict(id=rid, target=target, v1=v1, mine=mine, by_whose_code=code, verdict=verdict))

q = Q["A1 the same tissue in every field"]
row("A1 same tissue in every field", "no piece, lumen or label differs where two fields of one eye overlap, field proper and saved margin: same centre, another centre, an odd centre; eyes 6001 to 6008 and two eyes nobody has built",
    "0 / 0 / 0 in 146 comparisons (judge)",
    f"{q['comparisons_with_any_difference']} of {q['comparisons_made']} comparisons with any difference (fourteen eyes 3 mm against 4 mm about (0.5, 0); eye 6001 3 mm in 6 mm and an odd centre; odd centres of 6101 and 6201; field proper and what is saved); a bed of this pattern differs in {q['comparisons_in_which_a_bed_of_this_pattern_differs']}"
    + ("" if not q["comparisons_in_which_only_the_nerve_fibre_bed_of_round_1_differs"] else f"; only the nerve fibre bed of round 1 differs in: {json.dumps(q['comparisons_in_which_only_the_nerve_fibre_bed_of_round_1_differs'])}"),
    "judge's same_tissue.py on fields built by work/final2.sh", q["verdict"])
q = Q["A2 randomness fixed in the tissue"]
row("A2 randomness fixed in the tissue", "hashes of whole numbers, no generator with state, no order, same bytes from two processes with different PYTHONHASHSEED", "same bytes (judge: ten hash seeds)",
    f"same bytes from two processes (hash seeds 0 and 4242): {q['mine']['same_bytes_from_two_processes_hash_seeds_0_and_4242']}; nothing new draws from a generator with state; the level of a node of the intermediate bed is written symmetric in the two ends of its vessel", "md5 of nodes, segments and layer file; code read", q["verdict"])
q = Q["A3 a bounded reach"]["mine"]
def tests(d):
    by = {}
    for k, v in d.items():
        by.setdefault(k.split('_')[0][4:], []).append(f"{k.split('_')[1]}: {'none' if v is None else format(v, '.2f')}")
    return "; ".join(("no halo" if h == "0.0" else f"halo {h} mm") + " (" + ", ".join(x) + ")" for h, x in by.items())
fp = q["field_proper_against_the_default_build"]
fp_same = [k for k, v in fp.items() if v and max(v["pieces"]) == 0 and not v["lumens"]]
fp_other = [k for k, v in fp.items() if v and not (max(v["pieces"]) == 0 and not v["lumens"])]
row("A3 bounded reach", "stated, measured with a smaller halo, built with room to spare", "0.80 mm grown beds, 0.93 mm nerve fibre bed, 1.0 mm built (judge, 30 builds of 13 eyes)",
    f"1.0 mm built. Farthest piece or lumen that differs from the default build, from the edge of the built box: grown beds {q['largest_dependence_of_the_grown_beds_mm']} mm ({tests(q['dependence_of_the_grown_beds_by_test'])}); nerve fibre bed {q['largest_dependence_of_the_nerve_fibre_bed_mm']} mm ({tests(q['dependence_of_the_nerve_fibre_bed_by_test'])}). "
    f"{len(fp)} builds of {len(set(k.split('_')[1] for k in fp))} eyes. The field proper is unchanged in the {len(fp_same)} builds with a halo of 0.3 mm or more and changes in the {len(fp_other)} without a halo (0.4 mm of margin is less than the reach). Built with MORE tissue (halo 1.2 mm; all eight delivered 3 mm fields; work/reach2.sh), the field proper and what is saved are the delivered build's piece for piece: {sum(max(v['pieces']) + (v['lumens'] or 0) for v in q['built_with_more_tissue_halo_1p2_mm_against_the_delivered_build'].values() if v)} differences in {len(q['built_with_more_tissue_halo_1p2_mm_against_the_delivered_build'])} comparisons. Stated bounds of single rules: ways 0.30 mm, removal 0.5 mm, a nerve fibre capillary 0.35 mm from its seed and a join within 0.09 mm; no strict bound of growth below what is built",
    "judge's same_tissue.py on builds with a halo of 0.8, 0.6, 0.3 mm and none against the default of 1.0 mm (work/final2.sh, work/reach0.sh, work/reach1.sh)", Q["A3 a bounded reach"]["verdict"])
q = Q["A4 joined to both sides"]["mine"]
row("A4 joined to both sides", "no blind end, island or one-sided part; at most 1 vessel per field on no way; no bare twig tip; by a rule with a bounded reach",
    "0 / 0 / 0 / 0; the removal unbounded (reach 0.5 to 0.6 mm by its check), 1.07 % of the length not drawn taken out of what is saved",
    f"vessels on no way per field: eight eyes {m1(q['vessels_on_no_way_per_field_eight_eyes'], 2)} (most {g(q, 'vessels_on_no_way_per_field_eight_eyes', 'most')}), unseen {m1(q['the_same_in_eyes_6101_to_6104_6201_6202'], 2)} (most {g(q, 'the_same_in_eyes_6101_to_6104_6201_6202', 'most')}); blind ends {g(q, 'blind_ends_fourteen_eyes', 'most')} at most; islands {g(q, 'islands_fourteen_eyes', 'most')}; parts joined to one side only {g(q, 'parts_joined_to_one_side_only_eight_eyes', 'most')} / {g(q, 'the_same_unseen', 'most')} at most (eight eyes / unseen); bare tips {g(q, 'tips_with_nothing_eight_eyes', 'most')} / {g(q, 'tips_with_nothing_unseen', 'most')}. "
    f"The removal is bounded at 0.5 mm by its rule: left standing in what is saved {g(q, 'the_bound', 'left_standing_on_no_way_in_what_is_saved', 'pieces_sum')} pieces in {g(q, 'the_bound', 'left_standing_on_no_way_in_what_is_saved', 'fields')} fields; taken out of what is saved {100 * g(q, 'the_bound', 'share_of_the_length_not_drawn_taken_out_of_what_is_saved', 'mean'):.2f} % of the length not drawn ({100 * g(q, 'the_bound', 'share_of_the_length_not_drawn_taken_out_of_what_is_saved', 'least'):.2f} to {100 * g(q, 'the_bound', 'share_of_the_length_not_drawn_taken_out_of_what_is_saved', 'most'):.2f}); the check against a box 0.3 mm smaller: {g(q, 'the_removal_run_again_in_a_box_0p3_mm_smaller', 'pieces_of_what_is_saved_decided_otherwise_sum')} pieces in {g(q, 'the_removal_run_again_in_a_box_0p3_mm_smaller', 'fields')} fields",
    "judge's r2wiring; the counts of the removal are the prototype's own (wire.prune_dead)", Q["A4 joined to both sides"]["verdict"])
q = Q["A5 cost"]["mine"]
row("A5 cost", "3 mm at most 20 s and 1 GB; 6 mm at most 60 s and 2 GB", "9.5 to 12.4 s, 0.43 GB; 6 mm 19.4 to 26.0 s, 0.64 GB (judge)",
    f"3 mm: {min(q['seconds_3mm_delivered'])} to {max(q['seconds_3mm_delivered'])} s (delivered eight), unseen eyes {min(q['seconds_3mm_unseen_eyes_one_process_each'] or [0])} to {max(q['seconds_3mm_unseen_eyes_one_process_each'] or [0])} s, {max(q['peak_mb_single_3mm_builds'] or [0])} MB at most in a process of its own; 4 mm {min(q['seconds_4mm_fields'] or [0])} to {max(q['seconds_4mm_fields'] or [0])} s; 6 mm {max(q['seconds_6mm'])} s, {max(q['peak_mb_6mm'])} MB (in the process that had built the eight 3 mm fields). Load of the other jobs 4 to 8 throughout",
    "wall time of assemble.make and ru_maxrss", Q["A5 cost"]["verdict"])
q = Q["B1 (H5) superficial bed in its largest connected part"]["mine"]
row("B1 (H5) superficial bed in its largest part", "at least 0.95", "0.956 +- 0.019 (eight), 0.929 to 0.942 (four unseen)",
    f"eight eyes {pm(q['eight_eyes'], 3, each=True)}; six unseen eyes {pm(q['unseen_eyes'], 3, each=True)}; intermediate {m1(q['intermediate'])}, deep {m1(q['deep'])}", "judge's r2wiring", Q["B1 (H5) superficial bed in its largest connected part"]["verdict"])
q = Q["B2 same-bed crossings at one depth without a junction"]["mine"]
t3 = Q["B10 intermediate bed"]["mine"]["third_dimension_by_the_judges_r3third_and_r3planes"]
lt = t3["lumens_through_each_other_per_field"]
row("B2 same-bed crossings; lumens of different beds", "at most 10 same-bed crossings at one depth per 3 mm field; lumens inside the bed's thickness and not through each other", "4.4 per field (13 in one eye); intermediate x deep lumens through each other 10.6 per field, superficial x intermediate 3.9",
    f"same-bed crossings at one depth {pm(q['per_field_eight_eyes'], 1, each=True)} per field; two capillaries of the intermediate bed cross en face {m1(t3['crossings_en_face_of_two_capillaries_of_the_bed_without_a_node_in_common_per_mm2'], 2)} times per mm2 (v1: 77). Lumens through each other per field: superficial x intermediate {m1(lt['superficial_x_intermediate'], 1)}, intermediate x deep {m1(lt['intermediate_x_deep'], 1)}; a capillary of a bed against a vessel between beds: {m1(lt['superficial_x_vessel_between_beds'], 1)} / {m1(lt['intermediate_x_vessel_between_beds'], 1)} / {m1(lt['deep_x_vessel_between_beds'], 1)} (v1: 15.9 / 46.8 / 25.5; sprouts 12.1 / 28.5 / 23.1). The lumens of the superficial and the intermediate bed that pass through each other all lie within 0.5 mm of the foveal centre, where the intermediate bed now begins nearer to the zone (v1: 3.9 per field)",
    "judge's r2wiring and r3third.py", Q["B2 same-bed crossings at one depth without a junction"]["verdict"])
q = Q["B3 capillary-free zone"]["mine"]
def fz(c):
    return f"{m1(q[c]['within_20um_over_plateau'])} within 20 um, {m1(q[c]['width_um_by_missing_length'], 1)} um a side"
row("B3 capillary-free zone", "arteries 20 to 70 um: at most 0.10 of plateau within 20 um, 25 to 45 um a side, no fence; veins and pathway vessels none", "arteries 20-30 um 0.048 and 29.6 um; 30-45 um 0.057 and 26.0; veins 0.82 to 1.0",
    f"arteries 20-30 um: {fz('arteries_20-30um')}; 30-45 um: {fz('arteries_30-45um')}; veins 20-30 um {m1(q['veins_20-30um']['within_20um_over_plateau'])} of plateau within 20 um, 15-20 um {m1(q['veins_15-20um']['within_20um_over_plateau'])}; arteries under 12 um {m1(q['arteries_0-12um']['within_20um_over_plateau'])}, 12-15 um {m1(q['arteries_12-15um']['within_20um_over_plateau'])}, 15-20 um {m1(q['arteries_15-20um']['within_20um_over_plateau'])}",
    "judge's r2free, eight eyes", Q["B3 capillary-free zone"]["verdict"])
q = Q["B4 length per area"]["mine"]
row("B4 length per area", "2 mm nasal 26.9 / 23.6 / 21.7 mm/mm2 +- 12 %; beds 1+2 at 300-400 um 35 +- 20 %; (400-800 um 46 +- 20 %; first 200 um over plateau 0.78 +- 0.08)", "27.6 / 20.6 / 22.4 (intermediate 12.6 and 15.1 in the sparse eyes); 30.1; 55.1; 0.88",
    f"{pm(q['nasal_superficial'], 1)} / {pm(q['nasal_intermediate'], 1, each=True)} / {pm(q['nasal_deep'], 1)}; 300-400 um {pm(q['beds_1_and_2_at_300_to_400um'], 1)}; 400-800 um {pm(q['at_400_to_800um'], 1)}; first 200 um over plateau, beds 1 and 2 {pm(q['first_200um_over_plateau'], 2)}",
    "judge's measure_net parts nasal (4 mm fields about (0.5, 0)), basic, zone", Q["B4 length per area"]["verdict"])
q = Q["B5 loop areas wall to wall"]["mine"]
row("B5 loop areas wall to wall", "3,954 / 5,424 / 6,867 um2 +- 25 %", "3,183 / 5,557 (two planes projected) / 8,895",
    f"{pm(q['superficial_with_drawn'], 0)} / {pm(q['intermediate'], 0, each=True)} / {pm(q['deep'], 0, each=True)}", "judge's padded raster, eight 4 mm fields", Q["B5 loop areas wall to wall"]["verdict"])
q = Q["B6 lumen, junctions, course"]["mine"]
row("B6 lumen, junctions, course", "lumen 6.5 +- 0.4, SD 0.9 +- 0.3; at most 0.10 junctions of four or more; length over chord at least 1.10; vessel between junctions 40 to 230 um", "6.48 / 6.71 / 6.74; SD 0.95 / 1.1 / 1.2; 0.049; 1.17 / 1.13 / 1.12; 67 / 56 / 73 um",
    f"lumen {' / '.join(m1(v, 2) for v in q['lumen_um'])} um, SD {' / '.join(m1(v, 2) for v in q['lumen_sd_um'])}; junctions of four or more {m1(q['junctions_of_four_or_more'])}; length over chord {' / '.join(m1(v, 2) for v in q['length_over_chord'])}; between junctions {' / '.join(m1(v, 0) for v in q['vessel_between_junctions_um'])} um",
    "judge's measure_net parts basic, strands", Q["B6 lumen, junctions, course"]["verdict"])
q = Q["B7 avascular zone"]["mine"]
rd = q.get("cos2_of_thin_vessels_to_the_direction_away_from_the_zone_by_the_one_code") or {}
jb = M.get("round_the_zone_by_the_judges_bands", {})
row("B7 avascular zone and behind the ring", "nothing deeper than 3 um inside the declared outline; zone within 5 %; ring one closed chain; behind the ring neither a band nor spokes (judge's bands: about 0.4)", "1.008; 1.0 um; closed; cos^2 to the radius 0.65 / 0.52 / 0.43 / 0.42 at 10-30 / 30-60 / 60-100 / 100-150 um; band of 45 um 38.3 mm/mm2",
    f"zone of graph over declared {pm(q['zone_of_the_graph_over_declared_eight_eyes'], 3)}, unseen {pm(q['unseen_eyes_6101_6102_6103_6104_6201_6202'], 3)}; deepest vessel inside {m1(q['deepest_vessel_inside_um_eight_eyes'], 2)} um (most {g(q, 'deepest_vessel_inside_um_eight_eyes', 'most')}; unseen most {g(q, 'unseen', 'most')}); ring closed in {g(q, 'ring_closed_by_junctions', 'closed')} of {g(q, 'ring_closed_by_junctions', 'eyes')}. "
    + (f"Judge's bands, eight eyes: cos^2 to the radius {jb.get('cos2_10_30')} / {jb.get('cos2_30_60')} / {jb.get('cos2_60_100')} / {jb.get('cos2_100_150')}; vessels that leave the ring {jb.get('spokes_per_mm')} per mm; superficial length in the band of 45 um {jb.get('band_0_45')} mm/mm2 (28 to 37 asked); beds 1+2 in the first 200 um over the plateau {jb.get('first200_12')} (0.78 +- 0.08). " if jb else "")
    + (f"By the one code for tracings and networks (measure/ringdir.py): within 100 um {g(rd, 'combined_eight_eyes', 'cos2_0_100um', 'mean')} (tracings {g(rd, 'tracings_regions_1_to_30_with_a_zone', 'cos2_0_100um', 'mean')} +- {g(rd, 'tracings_regions_1_to_30_with_a_zone', 'cos2_0_100um', 'sd')}), within 300 um {g(rd, 'combined_eight_eyes', 'cos2_0_300um', 'mean')} (tracings {g(rd, 'tracings_regions_1_to_30_with_a_zone', 'cos2_0_300um', 'mean')} +- {g(rd, 'tracings_regions_1_to_30_with_a_zone', 'cos2_0_300um', 'sd')}; v1 0.277 and 0.403); by band 15-60 / 60-100 / 100-200 / 200-300 um {g(rd, 'combined_eight_eyes', 'cos2_15_60um', 'mean')} / {g(rd, 'combined_eight_eyes', 'cos2_60_100um', 'mean')} / {g(rd, 'combined_eight_eyes', 'cos2_100_200um', 'mean')} / {g(rd, 'combined_eight_eyes', 'cos2_200_300um', 'mean')} (tracings 0.335 / 0.345 / 0.385 / 0.408; v1 0.304 / 0.434 / 0.396 / 0.489): nearer to the tracings than v1 from 60 um on, farther in the first 60 um, where the network runs round more than the tracings although the judge's band says 0.43; the two codes do not agree there" if rd else ""),
    "judge's r2zone; the comparison with tracings by measure/ringdir.py (the first builder's code, one code for both; no judge's)", Q["B7 avascular zone"]["verdict"])
q = Q["B8 superficial bed: direction, vessels that run on, rows"]["mine"]
row("B8 superficial bed: direction, run on, rows", "keep sprouts' 0.63 artery to vein; through vessel 181 um in sprouts, 228 in lobules; neighbours parallel (sprouts 0.087)", "0.66; 190 um; 0.092",
    f"{m1(q['cos2_to_the_way_from_artery_to_vein'])}; a random place lies on a through vessel of {m1(q['through_vessel_a_random_place_lies_on_um'][0], 0)} um; neighbours side by side {m1(q['neighbours_side_by_side'])}. Through a picture (section 7; not the judge's code): alignment between strands at equal length of line -0.15 with the thin drawn vessels and the nerve fibre bed taken away, +0.09 in real Triton scans: the strands lie across each other", "judge's measure_net parts directions, strands; the picture measure is the continuity experiment's", Q["B8 superficial bed: direction, vessels that run on, rows"]["verdict"])
q = Q["B9 deep bed"]["mine"]
pc = q.get("bright_centres_of_a_deep_slab_per_mm2") or {}
def cen(label, dev):
    v = g(pc, label, f"{dev} deep form all", "bright_centres_per_mm2", default="n/a")
    return format(v, ".1f") if isinstance(v, (int, float)) else v
row("B9 deep bed", "collecting venules 3 to 5 per mm2, lumen 15 to 21 um; order to the foot as far out as lobules' (0.69 / 0.65 / 0.62 / 0.62); bright centres of a deep slab nearer the real count", "4.33 per mm2, 19.1 um; 0.66 / 0.62 / 0.60 / 0.60; centres 25 (Triton), 39 to 40 (PLEX) against 39 and 53 real (builder's count)",
    f"{m1(q['collecting_venules_per_mm2'], 2)} per mm2, {m1(q['lumen_um'], 1)} um; order {' / '.join(m1(v) for v in q['cos2_to_the_foot_by_distance'])}; {m1(q['segments_at_the_foot'], 1)} segments at a foot. Bright centres per mm2 (the sprouts designer's counter, no judge's): real Triton {cen('real', 'triton_3mm')}, real PLEX {cen('real', 'plex_3mm')}; now {cen('final', 'triton_3mm')} and {cen('final', 'plex_3mm')}; v1 {cen('v1', 'triton_3mm')} and {cen('v1', 'plex_3mm')}; sprouts {cen('sprouts', 'triton_3mm')} and {cen('sprouts', 'plex_3mm')}",
    "judge's r2deep; the centres by round2/sprouts/work/deep_pictures.py on real and render_v1 slabs", Q["B9 deep bed"]["verdict"])
q = Q["B10 intermediate bed"]["mine"]
ins = t3["inside_the_thickness_of_the_layer_model_beyond_1p5mm"]
lv = t3["loops_level_by_level_at_2mm_nasal"]
row("B10 intermediate bed", "density and venules kept; third dimension: (1) mean inclination the largest of the three beds, (2) few closed loops within a plane; inside the thickness of the layer model", "17.1 degrees (superficial 21.9); 0.62 closed in projection, each plane alone 0.01; 19 % of the length with the centre outside the thickness",
    f"(1) inclination {' / '.join(m1(v, 1) for v in q['inclination_deg_superficial_intermediate_deep_r2deep'])} degrees in the ring (superficial / intermediate / deep), at 2 mm nasal {' / '.join(m1(v, 1) for v in t3['inclination_at_2mm_nasal_superficial_intermediate_deep'])}: the superficial sheet is the steepest in both; {m1(t3['ring']['share_steeper_than_45deg_intermediate'])} of its length steeper than 45 degrees. (2) share of the window at 2 mm nasal in loops closed by one level alone: {m1(lv['above_the_local_middle_alone'], 4)} above, {m1(lv['below_alone'], 4)} below the local middle; both levels projected {m1(lv['both_levels_projected'])}. "
    f"Inside the thickness beyond 1.5 mm: centre outside {m1(ins['share_of_length_with_the_centre_outside'], 4)} of the length, lumen reaching outside {m1(ins['share_with_the_lumen_reaching_outside'], 4)}; above z_ipl_inl - 9 um {m1(ins['share_above_z_ipl_inl_less_9um'])}, below z_ipl_inl + 15.6 um {m1(ins['share_below_z_ipl_inl_plus_15p6um'])}. Draining places per collecting venule {m1(q['draining_places_over_collecting_venules'], 2)} (published 1.53); order round the deep venules {m1(q['cos2_to_the_foot_of_the_deep_venules_15_to_150um'])}",
    "judge's r2deep, r3third.py, r3planes.py", Q["B10 intermediate bed"]["verdict"])
q = Q["C1 flow by the specification's solver and boundary conditions"]
if "mine" in q:
    c = q["mine"]
    f5 = " / ".join(format(100 * v["mean"], ".1f") for v in c["F5_share_below_a_tenth"])
    row("C1 flow (F3, F4, F5, F6, F8)", "speed within 0.75 mm 1.0 to 1.6 mm/s and 19.9 pL/s +- 25 %; SD over mean at most 0.90 / 0.90 / 0.95; at most 6 % of length below a tenth of mean speed; deep over upper 0.7 +- 0.15; at most 1 % of venous places give blood",
        "0.85 mm/s, 15.9 pL/s; 1.34 / 1.15 / 1.07; 12.9 / 10.9 / 9.8 %; 0.64; 3.9 %",
        f"F3 {pm(c['F3_speed_mm_s'], 2)} mm/s, {pm(c['F3_flow_pl_s'], 1)} pL/s; F4 {' / '.join(m1(v, 2) for v in c['F4_sd_over_mean_superficial_intermediate_deep'])}; F5 {f5} %; F6 {m1(c['F6_deep_over_upper'], 2)}; F8 {100 * c['F8_venous_places_that_give_blood']['mean']:.1f} %. By requirement: {json.dumps(q['verdicts'])}",
        "judge's flow_solve.py, case A, eight delivered 3 mm fields", q["verdict"])
    c2 = Q["C2 (F7) pressure the solve needs at the arterial roots"]["mine"]
    row("C2 (F7) pressure needed at the arterial roots", "reported beside what the tree has", "67.5 +- 16 mmHg where the tree has 46.8; highest root 108 to 840",
        f"{pm(c2['needed_mmhg_weighted_by_inflow'], 1)} mmHg where the tree has {m1(c2['tree_there_mmhg'], 1)}; the highest single root {g(c2, 'highest_mmhg', 'least')} to {g(c2, 'highest_mmhg', 'most')} mmHg", "judge's flow_solve.py, case A", "reported (the solve needs more than the tree has)")
q = Q["C3 a lumen is a function of the tissue"]
row("C3 lumen a function of the tissue", "no lumen, place or vessel from a solve of one field", "kept", f"no flow is solved in a build; lumens that differ between two fields: {g(q, 'mine', 'lumens_that_differ_between_two_fields', 'sum')} in {g(q, 'mine', 'lumens_that_differ_between_two_fields', 'fields_compared')} comparisons of field and margin at another centre. The spacing of places was varied once while looking at solves (log 17:22) and left as it was", "judge's same_tissue.py; code read", q["verdict"])

json.dump(rows, open(R + "work/summary_rows.json", "w"), indent=1)
print("| Requirement | Target | v1 (the judge's numbers, or the builder's where said) | Now | By whose code | For this one quantity |")
print("|---|---|---|---|---|---|")
for r in rows:
    print(f"| {r['id']} | {r['target']} | {r['v1']} | {r['mine']} | {r['by_whose_code']} | {r['verdict']} |")
