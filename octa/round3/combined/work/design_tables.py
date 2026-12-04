"""design_tables.py : the tables of section 6 of design.md from measured.json, the delivered prototype beside the variant with longer strands."""
import json
R = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined/"
D = json.load(open(R + "measured.json"))["requirements"]
try:
    V = json.load(open(R + "variant_longer_strands/measured.json"))["requirements"]
except Exception:
    V = None
def m(d, digits=None):
    if not d:
        return "-"
    f = (lambda x: f"{x:,.0f}") if digits == 0 else (lambda x: f"{x:.{digits}f}" if digits is not None else f"{x:g}")
    return f"{f(d['mean'])} +- {f(d['sd'])}"
def rng(d, digits=3):
    return "-" if not d else f"{d['least']:.{digits}f} to {d['most']:.{digits}f}"
def three(lst, digits=None):
    return " / ".join(m(x, digits) for x in lst)
def means(lst, digits=2):
    return " / ".join("-" if not x else f"{x['mean']:.{digits}f}" for x in lst)
rows = []
def row(label, target, fn):
    cells = []
    for Q in (D, V):
        try:
            cells.append(fn(Q) if Q else "-")
        except Exception as e:
            cells.append("-")
    rows.append(f"| {label} | {target} | {cells[0]} | {cells[1]} |")
k = lambda Q, name: next(v for kk, v in Q.items() if kk.startswith(name))
row("B1 superficial bed in its largest part", "at least 0.95", lambda Q: f"**{m(k(Q,'B1')['mine']['eight_eyes'],3)}** ({rng(k(Q,'B1')['mine']['eight_eyes'])}); unseen eyes {k(Q,'B1')['mine']['unseen_eyes']['mean']:.3f} ({rng(k(Q,'B1')['mine']['unseen_eyes'])}); intermediate {k(Q,'B1')['mine']['intermediate']['mean']:.3f}, deep {k(Q,'B1')['mine']['deep']['mean']:.3f}")
row("B2 same-bed crossings at one depth, per field", "at most 10", lambda Q: f"{m(k(Q,'B2')['mine']['per_field_eight_eyes'],1)} (most {k(Q,'B2')['mine']['per_field_eight_eyes']['most']:.0f}); planes of the intermediate bed cross en face {k(Q,'B2')['mine']['intermediate_x_intermediate_en_face_per_mm2']['mean']:.0f} times per mm2")
def b3(Q, cls):
    f = k(Q, 'B3')['mine'][cls]
    return f"{m(f['within_20um_over_plateau'],3)}; {m(f['width_um_by_missing_length'],1)} um (n {f['within_20um_over_plateau']['n']})" if f['within_20um_over_plateau'] else "-"
row("B3 arteries 20 to 30 um: within 20 um over plateau; width a side", "at most 0.10; 25 to 45 um", lambda Q: b3(Q, "arteries_20-30um"))
row("B3 arteries 30 to 45 um", "the same", lambda Q: b3(Q, "arteries_30-45um"))
row("B3 veins 20 to 30 um; 15 to 20 um; arteries under 12 um; 12 to 15 um; 15 to 20 um (within 20 um over plateau)", "no zone (at least 0.5)", lambda Q: " ; ".join(f"{k(Q,'B3')['mine'][c]['within_20um_over_plateau']['mean']:.2f}" for c in ("veins_20-30um", "veins_15-20um", "arteries_0-12um", "arteries_12-15um", "arteries_15-20um")))
row("B4 length at 2 mm nasal (mm/mm2)", "26.9 / 23.6 / 21.7 +- 12 %", lambda Q: f"{m(k(Q,'B4')['mine']['nasal_superficial'],1)} / {m(k(Q,'B4')['mine']['nasal_intermediate'],1)} / {m(k(Q,'B4')['mine']['nasal_deep'],1)}; intermediate by eye {', '.join(f'{x:.1f}' for x in k(Q,'B4')['mine']['nasal_intermediate']['each'])}")
row("B4 ring 0.5 to 1.4 mm", "-", lambda Q: three(k(Q,'B4')['mine']['ring_0p5_to_1p4_mm'], 1))
row("B4 beds 1 + 2 at 300 to 400 um; 400 to 800 um; first 200 um over plateau", "35 +- 20 %; 46 +- 20 %; 0.78 +- 0.08", lambda Q: f"{m(k(Q,'B4')['mine']['beds_1_and_2_at_300_to_400um'],1)}; {m(k(Q,'B4')['mine']['at_400_to_800um'],1)}; {m(k(Q,'B4')['mine']['first_200um_over_plateau'],2)}")
row("B5 loops wall to wall (um2)", "3,954 / 5,424 / 6,867 +- 25 %", lambda Q: f"{m(k(Q,'B5')['mine']['superficial_with_drawn'],0)} / {m(k(Q,'B5')['mine']['intermediate'],0)} / {m(k(Q,'B5')['mine']['deep'],0)}")
row("B6 lumen (um); SD", "6.5 +- 0.4; 0.9 +- 0.3", lambda Q: f"{means(k(Q,'B6')['mine']['lumen_um'])}; {means(k(Q,'B6')['mine']['lumen_sd_um'])}")
row("B6 junctions of four or more; length over chord; vessel between junctions (um); share of vessels under 25 um", "at most 0.10; at least 1.10; 40 to 230", lambda Q: f"{k(Q,'B6')['mine']['junctions_of_four_or_more']['mean']:.3f}; {means(k(Q,'B6')['mine']['length_over_chord'],3)}; {means(k(Q,'B6')['mine']['vessel_between_junctions_um'],0)}; {means(k(Q,'B6')['mine']['share_of_vessels_shorter_than_25um'])}")
def b7(Q):
    z = k(Q, 'B7')['mine']
    return f"{m(z['zone_of_the_graph_over_declared_eight_eyes'],3)}; unseen {rng(z['unseen_eyes_6101_6102_6103_6104_6201_6202'])}; deepest inside {z['deepest_vessel_inside_um_eight_eyes']['mean']:.1f} um (most {max(z['deepest_vessel_inside_um_eight_eyes']['most'], z['unseen']['most']):.2f}); ring closed in {z['ring_closed_by_junctions']['closed']} of {z['ring_closed_by_junctions']['eyes']}"
row("B7 zone of the graph over declared; deepest vessel inside; ring", "within 5 %; at most 3 um; one closed chain", b7)
def b7r(Q):
    c = k(Q, 'B7')['mine']['cos2_of_thin_vessels_to_the_direction_away_from_the_zone_by_the_one_code']['combined_eight_eyes']
    return f"{c['cos2_0_100um']['mean']:.3f} +- {c['cos2_0_100um']['sd']:.3f}; {c['cos2_0_300um']['mean']:.3f} +- {c['cos2_0_300um']['sd']:.3f}; by band 15-60 / 60-100 / 100-200 / 200-300 um: {c['cos2_15_60um']['mean']:.2f} / {c['cos2_60_100um']['mean']:.2f} / {c['cos2_100_200um']['mean']:.2f} / {c['cos2_200_300um']['mean']:.2f}"
row("B7 behind the ring by the one code: within 100 um; within 300 um", "tracings 0.255 +- 0.037; 0.323 +- 0.053; bands 0.34 / 0.35 / 0.39 / 0.41", b7r)
row("B8 direction from artery to vein; through vessel a random place lies on (um); share of length in through vessels over 200 um; neighbours side by side", "keep 0.63; lobules 228, sprouts 181; -; sprouts 0.087", lambda Q: f"{k(Q,'B8')['mine']['cos2_to_the_way_from_artery_to_vein']['mean']:.3f}; {three(k(Q,'B8')['mine']['through_vessel_a_random_place_lies_on_um'],0)}; {means(k(Q,'B8')['mine']['share_of_length_in_through_vessels_over_200um'])}; {m(k(Q,'B8')['mine']['neighbours_side_by_side'],3)}")
row("B9 collecting venules per mm2; lumen (um)", "3 to 5; 15 to 21", lambda Q: f"{m(k(Q,'B9')['mine']['collecting_venules_per_mm2'],2)}; {m(k(Q,'B9')['mine']['lumen_um'],1)}")
row("B9 order to the foot at 15-50 / 50-100 / 100-150 / 150-250 um; segments at a foot; vessels across circles of 50 and 100 um", "lobules 0.69 / 0.65 / 0.62 / 0.62 (sprouts 0.57 / 0.59 / 0.60 / 0.61); lobules 2.8; 6.6 and 10.1", lambda Q: f"{means(k(Q,'B9')['mine']['cos2_to_the_foot_by_distance'],3)}; {k(Q,'B9')['mine']['segments_at_the_foot']['mean']:.1f}; {k(Q,'B9')['mine']['vessels_across_a_circle_of_50um']['mean']:.1f} and {k(Q,'B9')['mine']['of_100um']['mean']:.1f}")
def b9c(Q):
    c = k(Q, 'B9')['mine']['bright_centres_of_a_deep_slab_per_mm2']
    r = c['rendered']
    return "; ".join(f"{kk.replace('_3mm_fovea','').replace(' form all','')}: {vv['bright_node_per_mm2']:.1f}" for kk, vv in r.items())
row("B9 bright centres of a deep slab per mm2 (the sprouts designer's counter)", "real OCTAGON 39.1 (37.6 to 40.7), real AROMA 52.7", b9c)
row("B10 inclination (degrees): superficial / intermediate / deep; share of the intermediate bed steeper than 20 degrees", "the intermediate the largest (was 7 to 9)", lambda Q: f"{three(k(Q,'B10')['mine']['inclination_deg_superficial_intermediate_deep'],1)}; {k(Q,'B10')['mine']['share_of_length_steeper_than_20deg'][1]['mean']:.2f}")
row("B10 closed share: superficial own / intermediate / deep", "the intermediate the smallest (was 0.96 to 1.00)", lambda Q: three(k(Q,'B10')['mine']['closed_share_superficial_own_intermediate_deep'],2))
row("B10 draining places per collecting venule; share of collecting venules that drain it too; order round them", "1.53; 0.85 to 0.97; none (0.5)", lambda Q: f"{k(Q,'B10')['mine']['draining_places_over_collecting_venules']['mean']:.2f}; {k(Q,'B10')['mine']['share_of_collecting_venules_with_one_within_60um']['mean']:.2f}; {k(Q,'B10')['mine']['cos2_to_the_foot_of_the_deep_venules_15_to_150um']['mean']:.2f}")
c = lambda Q: k(Q, 'C1')['mine']
row("F3 speed within 0.75 mm (mm/s); flow per capillary (pL/s)", "1.0 to 1.6; 19.9 +- 25 %", lambda Q: f"{m(c(Q)['F3_speed_mm_s'],2)}; {m(c(Q)['F3_flow_pl_s'],1)}")
row("F4 SD over mean of the speed per vessel", "at most 0.90 / 0.90 / 0.95", lambda Q: means(c(Q)['F4_sd_over_mean_superficial_intermediate_deep']))
row("F5 length below a tenth of the mean speed", "at most 0.06", lambda Q: means(c(Q)['F5_share_below_a_tenth'], 3))
row("F6 deep over upper beds", "0.7 +- 0.15", lambda Q: m(c(Q)['F6_deep_over_upper'],2))
row("F8 venous places that give blood", "at most 0.01", lambda Q: m(c(Q)['F8_venous_places_that_give_blood'],3))
row("F7 pressure needed at the arterial roots (mmHg); the tree has; highest root", "reported (sprouts 58, lobules 63)", lambda Q: f"{m(k(Q,'C2')['mine']['needed_mmhg_weighted_by_inflow'],0)}; {k(Q,'C2')['mine']['tree_there_mmhg']['mean']:.0f}; {k(Q,'C2')['mine']['highest_mmhg']['least']:.0f} to {k(Q,'C2')['mine']['highest_mmhg']['most']:.0f}")
print("| | Target or real | Delivered | Variant with longer strands |")
print("|---|---|---|---|")
print("\n".join(rows))
print()
for name, Q in (("delivered", D), ("variant", V)):
    if Q:
        print(name, {kk.split(" ")[0]: v.get("verdict") for kk, v in Q.items()}, k(Q, 'C1').get('verdicts'))
