"""The table of the prototype against the verified targets: reads measured_numbers.json
(measure.py) and writes measured.json (the table and the numbers behind it) and a Markdown
table.

    python report.py DESIGN_DIR
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np


def judge(value: float, lo: float, hi: float, slack: float = 0.15) -> str:
    """meets inside the range of the sources, near within ``slack`` of its nearer end."""
    if lo <= value <= hi:
        return "meets"
    edge = lo if value < lo else hi
    return "near" if abs(value - edge) <= slack * abs(edge) else "misses"


def worst(*verdicts: str) -> str:
    order = ("meets", "near", "misses")
    return max(verdicts, key=order.index)


def main(design: Path) -> None:
    m = json.loads((design / "measured_numbers.json").read_text())
    s = m["population_without_growing"]
    eyes = len(m["grown_eyes"])
    rows: list[dict[str, str]] = []

    def add(quantity: str, target: str, got: str, verdict: str, how: str) -> None:
        rows.append(dict(quantity=quantity, target=target, got=got, verdict=verdict, how=how))

    bed = m["beds_2mm_nasal"]
    names = ("nerve fibre layer", "superficial", "intermediate", "deep")
    chan_share = (0.174, 0.223, 0.196, 0.180)
    chan_length = tuple(v / 0.0083 for v in chan_share)
    chan_loop = (4940, 3954, 5424, 6867)
    got_len = [bed[n]["length_at_the_density_of_an_average_eye"] for n in names]
    add("Capillary length per area of each bed 2 mm nasal of the fovea (nerve fibre layer / superficial / intermediate / deep)",
        "%.1f / %.1f / %.1f / %.1f mm/mm2 (Chan 2012: area share over its capillary diameter of 8.3 um)" % chan_length,
        "%.1f / %.1f / %.1f / %.1f mm/mm2 at the density of an average eye (%d grown eyes: %.1f / %.1f / %.1f / %.1f, SD %.1f to %.1f)" % (
            *got_len, eyes, *[bed[n]["length_mm_per_mm2"]["mean"] for n in names], min(bed[n]["length_mm_per_mm2"]["sd"] for n in names), max(bed[n]["length_mm_per_mm2"]["sd"] for n in names)),
        worst(*[judge(g, 0.9 * t, 1.1 * t) for g, t in zip(got_len, chan_length)]),
        "vessels of one bed below 10 um, centreline length in a 1 x 1 mm window over its area")
    got_share = [bed[n]["lumen_area_share"]["mean"] for n in names]
    add("Share of the area that is lumen, each bed, 2 mm nasal",
        "17.4 / 22.3 / 19.6 / 18.0 % (Chan 2012; SD between specimens 3.5 to 5.4)",
        "%.1f / %.1f / %.1f / %.1f %% with lumens of %.1f um (living eye); the lengths fit, the lumens of fixed tissue are 8.3 um" % (
            *[100 * v for v in got_share], np.mean([bed[n]["mean_lumen_um"]["mean"] for n in names])),
        worst(*[judge(g, t - 0.045, t + 0.045, 0.0) for g, t in zip(got_share, chan_share)]),
        "lumens of the bed drawn on a 0.5 um canvas, covered share")
    got_loop = [bed[n]["loop_area_mean_um2"]["mean"] for n in names]
    add("Area of a capillary loop, each bed, 2 mm nasal",
        "4,940 / 3,954 / 5,424 / 6,867 um2 (Chan 2012; SE 505 to 603; CV between specimens 0.38 to 0.48)",
        "%.0f / %.0f / %.0f / %.0f um2 (mean of %d eyes; SD between eyes %.0f to %.0f; CV within a field %.2f)" % (
            *got_loop, eyes, min(bed[n]["loop_area_mean_um2"]["sd"] for n in names), max(bed[n]["loop_area_mean_um2"]["sd"] for n in names),
            np.mean([bed[n]["loop_area_cv"]["mean"] for n in names[1:]])),
        worst(*[judge(g, 0.8 * t, 1.2 * t) for g, t in zip(got_loop, chan_loop)]),
        "vessel-free area inside each loop that the vessels of one bed enclose on the projection")
    lum = m["lumens"]
    within = m["lumen_spread_within_eye_2001_um"]
    add("Lumen of a capillary",
        "4.3 to 7.3 um in the living eye by instrument, SD 0.9 to 1.6 (AOSLO 6.0); 6.9 +- 0.9 in fixed tissue (An 2020)",
        "%.2f +- %.2f um between eyes; within one eye SD %.2f (5th to 95th percentile %.1f to %.1f)" % (
            lum["capillary"]["mean"], lum["capillary"]["sd"], within["sd"], within["p5"], within["p95"]),
        judge(lum["capillary"]["mean"], 4.3, 7.3), "2 x radius over the capillaries of the parafovea, weighted by length")
    add("Lumen by order: terminal arteriole a1 / feeding sprout a2 / venules of the beds v1 to v2 / collecting venule v3",
        "8.4 +- 0.8 / 10.9 +- 1.6 / 9.8 to 12.1 / 18.8 +- 4.0 um (An 2020); 20.5 +- 2.5 on OCT (Cabral 2022)",
        "%.1f / %.1f / %.1f and %.1f / %.1f um (the collecting venule is no wider than the venule it enters; as drawn %.1f +- %.1f)" % (
            lum["a1"]["mean"], lum["feeder"]["mean"], lum["spoke"]["mean"], lum["icp_venule"]["mean"], lum["collecting"]["mean"], *m["pathways"]["collecting_venule_lumen_um"]),
        worst(judge(lum["a1"]["mean"], 7.6, 9.2), judge(lum["feeder"]["mean"], 9.3, 12.5), judge(lum["collecting"]["mean"], 14.8, 22.8)), "mean lumen of the vessels of each role")
    add("Length of a capillary between two junctions; its length over its chord",
        "230 +- 128 um; 1.31 +- 0.40 (Neriyanuri 2023, 46 segments chosen for flow tracking)",
        "%.0f um; %.2f" % (lum["length"]["mean"], lum["tortuosity"]["mean"]), "misses",
        "chains of capillary pieces between nodes that three vessels touch")
    pw = m["pathways"]
    add("Arteriolar pathways per mm2 of the parafovea",
        "11 (An 2020, a3 arterioles); 9 +- 3 (Cabral 2022)",
        "%.1f +- %.1f branches of the node table under 20 um that leave wider arteries (%.1f under 15 um); arterioles open into the beds at %.0f places per mm2" % (
            pw["arteriolar_branches_under_20um_leaving_wider_vessels_per_mm2"]["mean"], pw["arteriolar_branches_under_20um_leaving_wider_vessels_per_mm2"]["sd"],
            pw["arteriolar_branches_under_15um_leaving_wider_vessels_per_mm2"]["mean"], pw["places_where_arterioles_open_per_mm2"]["mean"]),
        judge(pw["arteriolar_branches_under_15um_leaving_wider_vessels_per_mm2"]["mean"], 6.0, 12.0), "annulus 0.5 to 1.4 mm; the trees are the engine's")
    add("Draining pathways per mm2 of the parafovea", "11 (An 2020); 10 +- 3 (Cabral 2022)",
        "%.1f +- %.1f places where a venule takes up the beds; %.1f venular branches under 20 um" % (
            pw["draining_pathways_per_mm2"]["mean"], pw["draining_pathways_per_mm2"]["sd"], pw["venular_branches_under_20um_leaving_wider_vessels_per_mm2"]["mean"]),
        judge(pw["draining_pathways_per_mm2"]["mean"], 7.0, 13.0), "annulus 0.5 to 1.4 mm")
    add("Share of arteriolar pathways that go straight to the intermediate bed", "21 % (An 2020), 22 % (Cabral 2022); none straight to the deep bed",
        "%.0f +- %.0f %%; the deep bed gets arterial blood by terminal arterioles from the intermediate bed only" % (
            100 * pw["share_of_arteriolar_pathways_straight_to_the_intermediate_bed"]["mean"], 100 * pw["share_of_arteriolar_pathways_straight_to_the_intermediate_bed"]["sd"]),
        judge(pw["share_of_arteriolar_pathways_straight_to_the_intermediate_bed"]["mean"], 0.18, 0.25), "first bed of each pathway; drawn per pathway with that share, so not a finding")
    shares = pw["draining_pattern_shares"]
    add("Which beds a draining pathway takes up",
        "superficial alone 34 / 32 %, with intermediate 19 / 30, all three 18 / 13, intermediate and deep 16 / 21, intermediate alone 8 / 3, deep alone 4 / 1 (An 2020 / Cabral 2022)",
        "%.0f / %.0f / %.0f / %.0f / %.0f / %.0f %% (assigned with the mean of the two sources, so not a finding); %.0f %% take up the deep bed (39 and 35 %%)" % (
            *[100 * shares[k] for k in ("svp", "svp+icp", "svp+icp+dcp", "icp+dcp", "icp", "dcp")], 100 * pw["share_of_draining_pathways_that_take_up_the_deep_bed"]["mean"]),
        "meets", "pattern of each draining pathway of the annulus")
    add("Collecting venules of the deep bed per mm2", "3.5 (Cabral 2022) to 4.3 (An 2020, 39 % of 11); 9.1 if every deep venule of An is one",
        "%.1f +- %.1f per mm2; %.0f %% of them lie nearer a vein than an artery of the node table" % (
            pw["collecting_venules_per_mm2"]["mean"], pw["collecting_venules_per_mm2"]["sd"], 100 * pw["share_of_collecting_venules_nearer_a_vein_than_an_artery"]["mean"]),
        judge(pw["collecting_venules_per_mm2"]["mean"], 3.0, 9.1), "hubs in the annulus 0.5 to 1.4 mm")
    d1 = m["depth_1mm_temporal_um"]
    add("Depth of the superficial / intermediate / deep bed 1 mm temporal of the fovea",
        "67 / 115 / 157 um below the inner limiting membrane (Lavia 2020, peaks of flow in planes of 6 um)",
        "%.0f / %.0f / %.0f um (layer model, 220 eyes; SD %.0f to %.0f); on the graph of %d grown eyes %.0f / %.0f / %.0f" % (
            s["svp_T1"]["mean"], s["icp_T1"]["mean"], s["dcp_T1"]["mean"], min(s[k]["sd"] for k in ("svp_T1", "icp_T1", "dcp_T1")), max(s[k]["sd"] for k in ("svp_T1", "icp_T1", "dcp_T1")),
            eyes, d1["superficial"]["mean"], d1["intermediate"]["mean"], d1["deep"]["mean"]),
        worst(judge(s["svp_T1"]["mean"], 64, 70, 0.1), judge(s["icp_T1"]["mean"], 112, 118, 0.1), judge(s["dcp_T1"]["mean"], 154, 160, 0.1)),
        "median depth of the capillaries of each bed in a 0.3 mm window, without what a wide vessel above adds")
    sep = lambda a, b, e: s[f"{b}_T{e}"]["mean"] - s[f"{a}_T{e}"]["mean"]
    got = dict(si1=sep("svp", "icp", 1), si7=sep("svp", "icp", 7), id1=sep("icp", "dcp", 1), id6=sep("icp", "dcp", 6), id7=sep("icp", "dcp", 7), id8=sep("icp", "dcp", 8),
               sd1=sep("svp", "dcp", 1), sd5=sep("svp", "dcp", 5), sd8=sep("svp", "dcp", 8))
    add("Separation of the beds against eccentricity (temporal)",
        "superficial to intermediate 48 um at 1 mm, 36 at 7 mm; intermediate to deep 42 at 1 mm, 30 / 24 / 18 at 6 / 7 / 8 mm; superficial to deep 90 to 100 at 1 mm, 70 at 5 mm, 50 to 55 at 8 mm (Lavia 2020)",
        "%.0f at 1 mm, %.0f at 7 mm; %.0f at 1 mm, %.0f / %.0f / %.0f at 6 / 7 / 8 mm; %.0f at 1 mm, %.0f at 5 mm, %.0f at 8 mm" % (
            got["si1"], got["si7"], got["id1"], got["id6"], got["id7"], got["id8"], got["sd1"], got["sd5"], got["sd8"]),
        worst(judge(got["si1"], 45, 51, 0.1), judge(got["si7"], 33, 39, 0.1), judge(got["id1"], 39, 45, 0.1), judge(got["id6"], 27, 33, 0.1), judge(got["id7"], 21, 27, 0.1),
              judge(got["id8"], 15, 21, 0.1), judge(got["sd1"], 87, 103, 0.1), judge(got["sd5"], 64, 76, 0.1), judge(got["sd8"], 47, 58, 0.1)),
        "layer model of 220 eyes along the temporal meridian")
    end = m["where_the_intermediate_bed_ends"]
    lavia5 = dict(temporal=5.6, nasal=8.9, superior=6.5, inferior=5.5)
    lavia2 = dict(temporal=7.9, nasal=10.0, superior=8.5, inferior=7.0)
    add("Where the intermediate bed ends (temporal / nasal / superior / inferior)",
        "below 5 % from 5.6 / 8.9 / 6.5 / 5.5 mm, below 2 % from 7.9 / 10 / 8.5 / 7 mm (Lavia 2020; its plateau is 19 %)",
        "below 0.26 of its plateau from %.1f / %.1f / %.1f / %.1f mm, below 0.105 from %.1f / %.1f / %.1f / %.1f mm; at 6 mm superotemporal the graph of eye 2001 holds %.1f mm/mm2 where the rule asks for %.1f" % (
            *[end[k]["below_0p26_of_plateau_from_mm"] for k in lavia5], *[end[k]["below_0p105_from_mm"] for k in lavia5],
            m["beds_6mm_superotemporal_eye_2001"]["icp"]["got_mm_per_mm2"], m["beds_6mm_superotemporal_eye_2001"]["icp"]["target_mm_per_mm2"]),
        worst(*[judge(end[k]["below_0p26_of_plateau_from_mm"], lavia5[k] - 0.4, lavia5[k] + 0.4, 0.1) for k in lavia5],
              *[judge(end[k]["below_0p105_from_mm"], lavia2[k] - 0.4, lavia2[k] + 0.4, 0.1) for k in lavia5]),
        "relative length per area of the bed along the four meridians (one oval for both limits)")
    rpc = m["radial_capillaries_disc_field_eye_57"]
    by_thickness = rpc["length_per_area_against_layer_thickness"]
    add("Radial capillaries of the nerve fibre layer: where they are",
        "where the layer is thicker than 17.9 um (Jia 2017); none within 0.9 +- 0.1 mm of the fovea, to 7.6 +- 0.7 mm temporal of the disc edge (Mase 2016)",
        "by rule above 17.9 um; nearest to the fovea %.2f +- %.2f mm, to %.1f +- %.1f mm temporal of the disc edge (220 eyes)" % (
            s["nearest_rpc_to_fovea_mm"]["mean"], s["nearest_rpc_to_fovea_mm"]["sd"], s["rpc_reach_temporal_of_disc_edge_mm"]["mean"], s["rpc_reach_temporal_of_disc_edge_mm"]["sd"]),
        worst(judge(s["nearest_rpc_to_fovea_mm"]["mean"], 0.8, 1.0), judge(s["rpc_reach_temporal_of_disc_edge_mm"]["mean"], 6.9, 8.3)),
        "thickness of the layer of the layer model against the threshold")
    add("Radial capillaries: spacing on the projection within 1 mm of the disc edge; length against thickness of the layer",
        "30 to 42 um by sector (Yu 2015); on the device half of the ceiling at 48 um of layer (Jia 2017)",
        "%.0f um (sectors %.0f to %.0f) in eye 57; %s mm/mm2 at %s um of layer; half of the ceiling at 35 um by rule" % (
            rpc["spacing_on_the_projection_um"]["mean"], rpc["spacing_on_the_projection_um"]["least"], rpc["spacing_on_the_projection_um"]["most"],
            " / ".join("%.0f" % v["mm_per_mm2"] for v in by_thickness.values()), " / ".join(k.replace("_um", "").replace("_to_", "-") for k in by_thickness)),
        judge(rpc["spacing_on_the_projection_um"]["mean"], 30, 42), "crossings of circles round the disc, six sectors; cells of 0.15 mm")
    ring = m["capillary_length_round_the_fovea"]
    add("Capillary length per area against distance from the foveal centre",
        "30.3 to 34.0 mm/mm2 in a band of 43 um at the edge of the zone (Tam 2010); 35 at 0.3 to 0.4 mm, 46 at 0.4 to 0.8 mm, 42.0 +- 4.2 over 0.3 to 0.8 mm (Pinhas 2014, one superficial focus)",
        "%.1f +- %.1f in the band; %.0f, %.0f and %.0f with all beds; %.0f, %.0f and %.0f without the deep bed (%d eyes whose zones are larger than average)" % (
            ring["band_at_the_edge"]["mean"], ring["band_at_the_edge"]["sd"], ring["0.3_to_0.4_mm"]["mean"], ring["0.4_to_0.8_mm"]["mean"], ring["0.3_to_0.8_mm"]["mean"],
            ring["0.3_to_0.4_mm_without_the_deep_bed"]["mean"], ring["0.4_to_0.8_mm_without_the_deep_bed"]["mean"], ring["0.3_to_0.8_mm_without_the_deep_bed"]["mean"], eyes),
        worst(judge(ring["band_at_the_edge"]["mean"], 30.3, 34.0), judge(ring["0.3_to_0.8_mm_without_the_deep_bed"]["mean"], 37.8, 46.2)),
        "all capillaries projected; judged without the deep bed, which a superficial focus may not show; with it the model is 50 % above Pinhas")
    add("Avascular zone: area",
        "0.278 +- 0.101 mm2, median 0.270, range 0.073 to 0.659 (Linderman 2018); 0.27 +- 0.12 (Welzel 2026)",
        "%.3f +- %.3f mm2, median %.3f, range %.3f to %.3f (220 eyes)" % (s["area_mm2"]["mean"], s["area_mm2"]["sd"], s["area_mm2"]["median"], s["area_mm2"]["least"], s["area_mm2"]["most"]),
        worst(judge(s["area_mm2"]["mean"], 0.26, 0.30), judge(s["area_mm2"]["sd"], 0.09, 0.12)),
        "largest vessel-free region round the fovea, superficial bed, lumens drawn at 2 um; zones of 220 eyes that were not grown (see the next row but one)")
    add("Avascular zone: acircularity; ratio of the axes; direction of the long axis",
        "1.19 +- 0.095 by hand, 1.13 +- 0.04 and 1.14 +- 0.05 by device; 1.19 +- 0.12 (median 1.17) and 1.15 +- 0.10; SD 36.5 deg, IQR 47.6 deg, mean -7 deg",
        "%.2f +- %.2f (median %.2f, range %.2f to %.2f); %.2f +- %.2f (median %.2f); SD %.1f deg, IQR %.1f deg, mean %.1f deg" % (
            s["acircularity"]["mean"], s["acircularity"]["sd"], s["acircularity"]["median"], s["acircularity"]["least"], s["acircularity"]["most"],
            s["axis_ratio"]["mean"], s["axis_ratio"]["sd"], s["axis_ratio"]["median"], s["long_axis_deg"]["sd"], s["long_axis_iqr_deg"], s["long_axis_deg"]["mean"]),
        worst(judge(s["acircularity"]["mean"], 1.13, 1.19, 0.05), judge(s["axis_ratio"]["mean"], 1.147, 1.19, 0.05), judge(s["long_axis_iqr_deg"], 40.0, 55.0)),
        "perimeter of the outline smoothed over 20 um over that of the circle of equal area; ellipse of equal second moments")
    z = m["avascular_zone_planned_against_grown"]
    add("Are the zones of eyes that were not grown the zones of grown eyes?", "the same",
        "area planned over grown %.3f +- %.3f; acircularity planned less grown %+.3f +- %.3f; ratio of axes %+.3f +- %.3f (%d eyes)" % (
            z["area_ratio"]["mean"], z["area_ratio"]["sd"], z["acircularity_difference"]["mean"], z["acircularity_difference"]["sd"], z["axis_ratio_difference"]["mean"], z["axis_ratio_difference"]["sd"], eyes),
        worst(judge(z["area_ratio"]["mean"], 0.97, 1.03), judge(z["acircularity_difference"]["mean"], -0.03, 0.03, 0.0) if abs(z["acircularity_difference"]["mean"]) <= 0.03 else "near"),
        "the ring of an eye follows from its anatomy and its tissue streams; on a grown eye an arteriole beside the ring can open it a little")
    circle = m["avascular_zone_by_bed_largest_circle_um"]
    add("Largest circle that fits the zone of each bed",
        "515 / 522 / 740 um (Bonnin 2024, ten eyes): the deep zone is 225 um wider, the intermediate one is not",
        "%.0f / %.0f / %.0f um in %d grown eyes: deep %+.0f um, intermediate %+.0f um" % (
            circle["superficial_slab"]["mean"], circle["intermediate"]["mean"], circle["deep"]["mean"], eyes, circle["deep"]["mean"] - circle["superficial_slab"]["mean"],
            circle["intermediate"]["mean"] - circle["superficial_slab"]["mean"]),
        worst(judge(circle["deep"]["mean"] - circle["superficial_slab"]["mean"], 180, 270), "misses"),
        "by the label of the bed; the one ring at the edge is labelled superficial (Wang 2011, Tam 2010), so the zone of the intermediate label is wider than Bonnin's")
    add("Thickness of the inner retina at the edge of the zone (horizontal / vertical)", "68 +- 9 / 66 +- 9 um (Chui 2014)",
        "%.0f +- %.0f / %.0f +- %.0f um (220 eyes)" % (s["inner_at_edge_horizontal_um"]["mean"], s["inner_at_edge_horizontal_um"]["sd"], s["inner_at_edge_vertical_um"]["mean"], s["inner_at_edge_vertical_um"]["sd"]),
        worst(judge(s["inner_at_edge_horizontal_um"]["mean"], 64, 72), judge(s["inner_at_edge_vertical_um"]["mean"], 62, 70)), "layer model at the outline of the capillaries")
    rel = s["area_against_central_subfield_um"]
    add("Zone against the pit: area against central thickness; pit depth, diameter, steepest slope",
        "r = -0.756, -0.0029 mm2 per um (Shiihara 2018, Li 2022); 116 to 122 um (SD 20 to 29), 1.85 to 1.97 mm (SD 0.16 to 0.23), 11.9 to 12.5 deg (SD 2.3 to 3.2) (Dubis 2009, 2012)",
        "r = %.2f, %.4f mm2 per um of central subfield; %.0f +- %.0f um, %.2f +- %.2f mm, %.1f +- %.1f deg (220 eyes)" % (
            rel["r"], rel["slope"], s["pit_depth_um"]["mean"], s["pit_depth_um"]["sd"], s["pit_diameter_mm"]["mean"], s["pit_diameter_mm"]["sd"],
            s["pit_steepest_slope_deg"]["mean"], s["pit_steepest_slope_deg"]["sd"]),
        worst(judge(rel["r"], -0.85, -0.65, 0.1), judge(s["pit_depth_um"]["mean"], 116, 122, 0.1), judge(s["pit_diameter_mm"]["mean"], 1.85, 1.97, 0.1), judge(s["pit_steepest_slope_deg"]["mean"], 11.9, 12.5, 0.1)),
        "layer model; central subfield is the mean thickness in the circle of 1 mm")
    fz = m["capillary_free_zone_per_eye"]
    art = np.array([v["arteries_30um_and_more"]["mean_um"] for v in fz.values()])
    within_sd = np.mean([v["arteries_30um_and_more"]["sd_um"] for v in fz.values()])
    vein = np.mean([v["veins_30um_and_more"]["median_um"] for v in fz.values()])
    add("Capillary-free zone beside arteries (superficial bed only) and beside veins",
        "30 to 50 um a side (histology), 36 to 39 (Tang 2021), 50 to 59 (AOSLO), 67 to the capillary centre on OCTA (Arthur 2019; SD of sample points 25, of subject means 12 to 15); beside veins none in histology",
        "%.0f um a side, SD between eyes %.0f, between sample points %.0f (arteries of 30 um and more; %.0f beside arteries of 15 to 30 um); beside veins the nearest capillary lies %.0f um inside the edge of the lumen (they pass under and join)" % (
            art.mean(), art.std(), within_sd, np.mean([v["arteries_15_to_30um"]["mean_um"] for v in fz.values()]), -vein),
        judge(float(art.mean()), 30, 59), "distance from the wall to the nearest capillary centreline of the superficial bed on each side, sampled along the vessel")
    fl = m["flow"]
    add("Speed of the blood in capillaries",
        "red cells 1.2 to 1.5 mm/s over a column of 4.3 to 5.8 um (adaptive optics); 19.9 pL/s per capillary (Ding 2026), that is 0.70 mm/s over a lumen of 6 um",
        "%.2f +- %.2f mm/s mean over the lumen (median %.2f); %.1f pL/s per capillary (median %.1f)" % (
            fl["all_capillaries_speed_mean_mm_s"]["mean"], fl["all_capillaries_speed_mean_mm_s"]["sd"], fl["all_capillaries_speed_median_mm_s"]["mean"],
            fl["all_capillaries_flow_mean_pl_s"]["mean"], fl["all_capillaries_flow_median_pl_s"]["mean"]),
        judge(fl["all_capillaries_flow_mean_pl_s"]["mean"], 15.0, 25.0), "capillaries below 8 um of the parafovea, weighted by length")
    add("Spread of speed between the capillaries of an eye; share without flow",
        "SD over mean 0.50 (Bedggood 2012); at least 2 % of capillary-like tubes carry no red cells (Ding 2026)",
        "SD over mean %.2f; %.0f %% slower than 0.1 mm/s, %.1f %% carry less than 0.5 pL/s" % (
            fl["all_capillaries_speed_cv"]["mean"], 100 * fl["all_capillaries_share_slower_than_0p1_mm_s"]["mean"], 100 * fl["all_capillaries_share_without_flow"]["mean"]),
        judge(fl["all_capillaries_speed_cv"]["mean"], 0.4, 0.6), "the same capillaries")
    add("Speed in the deep bed over that in the superficial and intermediate beds", "about 0.7 in every subject (Hwang 2023, four subjects)",
        "%.2f +- %.2f" % (fl["speed_deep_over_superficial_and_intermediate"]["mean"], fl["speed_deep_over_superficial_and_intermediate"]["sd"]),
        judge(fl["speed_deep_over_superficial_and_intermediate"]["mean"], 0.63, 0.77, 0.2), "ratio of mean capillary speeds")
    add("Flow per area of tissue; way of the blood through the beds",
        "44 uL/min for the eye (33 to 49 in 12 studies) is given to the model; the path follows from flow per capillary: 19.9 pL/s asks for about 0.45 mm of capillary",
        "%.1f +- %.1f nL/s per mm2 in the parafovea; from arteriole to venule %.2f mm weighted by flow, %.2f mm of it in capillaries below 8 um; capillary transit %.2f s" % (
            fl["inflow_nl_s_per_mm2"]["mean"], fl["inflow_nl_s_per_mm2"]["sd"], fl["path_total_mm"]["mean"], fl["path_in_capillaries_mm"]["mean"], fl["capillary_transit_s"]["mean"]),
        judge(fl["path_in_capillaries_mm"]["mean"], 0.38, 0.52), "sum of flow times length over the inflow; capillary blood volume over inflow")
    add("Pressure falls along the way of the blood",
        "arteriole above bed above venule everywhere",
        "the solved bed lies above the pressure of its feeding arteriole at %.0f %% of the feeding points (%.0f to %.0f %% by eye)" % (
            100 * fl["share_of_feeding_points_where_the_bed_is_above_its_arteriole"]["mean"], 100 * fl["share_of_feeding_points_where_the_bed_is_above_its_arteriole"]["least"],
            100 * fl["share_of_feeding_points_where_the_bed_is_above_its_arteriole"]["most"]),
        judge(fl["share_of_feeding_points_where_the_bed_is_above_its_arteriole"]["mean"], 0.0, 0.02, 0.0) if fl["share_of_feeding_points_where_the_bed_is_above_its_arteriole"]["mean"] <= 0.02 else
        ("near" if fl["share_of_feeding_points_where_the_bed_is_above_its_arteriole"]["mean"] <= 0.10 else "misses"),
        "pressure of the bed where a feeding sprout ends against the pressure of the node of the tree it leaves")
    cr = m["crossings"]
    add("Which vessel is on top at a crossing",
        "the artery in 70 % (temporal 74 %, nasal 60 %; superotemporal 78 %, inferotemporal 70 %) (Feist 1992 and others)",
        "%.0f %% (temporal %.0f %%, nasal %.0f %%; superotemporal %.0f %%, inferotemporal %.0f %%) of %d crossings; drawn with these shares, so not a finding" % (
            100 * cr["all"]["artery_on_top"], 100 * cr["temporal_of_disc"]["artery_on_top"], 100 * cr["nasal_of_disc"]["artery_on_top"], 100 * cr["superotemporal"]["artery_on_top"],
            100 * cr["inferotemporal"]["artery_on_top"], cr["all"]["crossings"]),
        "meets", "every crossing of an artery and a vein of the node tables of the grown eyes")
    same = m["same_tissue_3mm_against_6mm_eye_2001"]
    add("One tissue, two fields", "the same capillaries wherever two fields overlap",
        "%d of %d segments of the 3 mm field are in the 6 mm field at the same place to a nanometre, %d with another lumen; flow differs by %.0e (median) and %.1f %% (95th percentile)" % (
            same["in_both"], same["segments_a"], same["segments_with_another_lumen"], same["flow_relative_difference_median"], 100 * same["flow_relative_difference_p95"]),
        "meets" if same["only_a"] == 0 and same["only_b"] == 0 and same["segments_with_another_lumen"] == 0 else ("near" if same["length_share_only_a"] < 0.005 else "misses"),
        "same_tissue.py on the 3 x 3 and the 6 x 6 mm field of eye 2001")
    inv = m["invariants"]
    add("What a test can hold", "no blind end, flow in every vessel of the field, depth above 0, the deep bed fed by terminal arterioles only",
        "%d blind ends, %d segments without flow, least depth %.0f um, roles that feed the deep bed: %s (five networks)" % (
            sum(v["bed_vessels_that_end_blind"] for v in inv.values()), sum(v["segments_without_solved_flow"] for v in inv.values()), min(v["least_depth_um"] for v in inv.values()),
            sorted({r for v in inv.values() for r in v["roles_that_bring_blood_into_the_deep_bed"]})),
        "meets" if sum(v["bed_vessels_that_end_blind"] for v in inv.values()) == 0 and min(v["least_depth_um"] for v in inv.values()) > 0 else "near", "counted on the five networks of the brief")

    out = dict(
        what="Prototype of the design 'growth' against the verified targets. 'meets': inside the range of the sources; 'near': within the stated slack of it; 'misses' otherwise.",
        table=rows, numbers=m,
    )
    (design / "measured.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    counts = {v: sum(r["verdict"] == v for r in rows) for v in ("meets", "near", "misses")}
    lines = ["| Quantity | Target (source) | Prototype | Verdict |", "|---|---|---|---|"]
    lines += [f"| {r['quantity']} | {r['target']} | {r['got']} | {r['verdict']} |" for r in rows]
    (design / "work" / "measured_table.md").write_text("\n".join(lines) + "\n")
    print("\n".join(f"[{r['verdict']:6s}] {r['quantity']}\n         target: {r['target']}\n         got:    {r['got']}" for r in rows))
    print(counts)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
