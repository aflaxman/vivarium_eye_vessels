"""Collect the measurements of measure.py into measured.json: one row per quantity with its
target, what the prototype gives and a verdict, and the raw numbers below them."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CACHE = ROOT / "cache"


def load(name: str) -> dict:
    return json.loads((CACHE / f"measure_{name}.json").read_text())


def f(v, n: int = 1) -> str:
    return "none" if v is None else f"{float(v):.{n}f}"


def pair(values, n: int = 1) -> str:
    return " / ".join(f(v, n) for v in values)


chan, units, depthpop, depth, fall, rpc, fovea, flow, free, zone, cross = (load(k) for k in
    ("chan", "units", "depthpop", "depth", "fall", "rpc", "fovea", "flow", "free", "zone", "cross"))
overlap = json.loads((CACHE / "overlap.json").read_text())
seeds = list(chan)
rows: list[dict] = []


def row(group: str, quantity: str, target: str, got: str, verdict: str, how: str) -> None:
    rows.append(dict(group=group, quantity=quantity, target=target, got=got, verdict=verdict, how=how))


# ------------------------------------------------------------------ densities at 2 mm nasal
layer_names = (("nfl", "nerve fibre layer", 21.0, 17.4, 4940), ("rgcl_sipl", "ganglion cell layer and superficial inner plexiform layer", 26.9, 22.3, 3954),
               ("dipl_sinl", "deep inner plexiform and superficial inner nuclear layer", 23.6, 19.6, 5424), ("dinl", "deep inner nuclear layer", 21.7, 18.0, 6867))
how_chan = ("1 x 1 mm field at 2 mm nasal of the fovea, seeds 2001 / 57; a piece belongs to the layer in which its depth lies (layer model of the eye); "
            "capillary: lumen under 10 um, as in the source")
for key, name, length, area, loop in layer_names:
    d = [chan[s]["field_1mm"]["by_depth"][key] for s in seeds]
    got_l = [x["length_per_area"] for x in d]
    mean_l = float(np.mean(got_l))
    row("capillary beds at 2 mm nasal (Chan 2012)", f"capillary length per area, {name}", f"{length} mm/mm2 (area fraction over diameter, a derived anchor)",
        f"{pair(got_l)} mm/mm2 (mean {f(mean_l)})", "meets" if abs(mean_l / length - 1) <= 0.1 else "near", how_chan + "; the three bed densities were calibrated on this number")
    got_a = [100 * x["area_fraction_at_8p3_um"] for x in d]
    own = [100 * x["lumen_area_fraction"] for x in d]
    mean_a = float(np.mean(got_a))
    row("capillary beds at 2 mm nasal (Chan 2012)", f"projected area fraction, {name}", f"{area} % (capillaries of 8.3 um mean diameter)",
        f"{pair(got_a)} % with every capillary drawn 8.3 um wide; {pair(own)} % at the model's own lumens ({pair([x['mean_lumen_um'] for x in d], 2)} um)",
        "meets" if abs(mean_a / area - 1) <= 0.1 else ("near" if abs(mean_a / area - 1) <= 0.25 else "misses"), how_chan + "; union of the projected capillaries over the field")
    loops_mean = [x["loop_area_mean_um2"] for x in d]
    loops_n = [x["loops"] for x in d]
    if key == "nfl":
        row("capillary beds at 2 mm nasal (Chan 2012)", f"loop area, {name}", f"{loop} um2 (84 loops)", f"{loops_n[0]} and {loops_n[1]} closed loops in 1 mm2: the radial capillaries of the model are not joined to each other",
            "misses", how_chan + "; regions of background enclosed by the vessels of the layer")
    else:
        m = float(np.mean(loops_mean))
        row("capillary beds at 2 mm nasal (Chan 2012)", f"loop area, {name}", f"{loop} um2",
            f"mean {pair(loops_mean, 0)} um2 ({loops_n[0]} / {loops_n[1]} loops; median {pair([x['loop_area_median_um2'] for x in d], 0)})",
            "meets" if max(abs(v / loop - 1) for v in loops_mean) <= 0.25 else ("near" if abs(m / loop - 1) <= 0.4 else "misses"),
            how_chan + "; all vessels of the layer, regions of background that vessels enclose, 30 um2 and more. The loops hold only a third to a half of the field: by layer the model is less closed than a real bed")

# ------------------------------------------------------------------ units
u = [units[s]["parafovea_0p5_1p4"] for s in seeds]
peri = units["2001_6mm_perifovea_1p5_3p0"]
how_units = "units of the graph whose tip lies 0.5 to 1.4 mm from the foveal centre (5.4 mm2), seeds 2001 / 57; what each reaches is read from its vessels in the graph"
row("pathways (An 2020, Cabral 2022)", "feeding pathways per area", "9 +- 3 per mm2 (OCT), 11 (histology)", f"{pair([x['feeding_per_mm2'] for x in u])} per mm2; {f(peri['feeding_per_mm2'])} at 1.5 to 3 mm (seed 2001)", "meets", how_units)
row("pathways (An 2020, Cabral 2022)", "draining pathways per area", "10 +- 3 per mm2 (OCT), 11 (histology)", f"{pair([x['draining_per_mm2'] for x in u])} per mm2; {f(peri['draining_per_mm2'])} at 1.5 to 3 mm", "meets", how_units)
row("pathways (An 2020, Cabral 2022)", "feeding pathways that reach the superficial bed first", "79 % (119 of 150); 78 %", pair([100 * x["feeding_superficial_first_share"] for x in u], 0) + " %", "meets", how_units + "; the share is a parameter")
order = ("S", "SI", "SID", "ID", "I", "D", "SD")
shares = [[100 * x["draining_realized"].get(k, 0.0) for k in order] for x in u]
row("pathways (An 2020, Cabral 2022)", "draining pathways by the beds they drain (S, S+I, S+I+D, I+D, I, D, S+D)", "34 / 19 / 18 / 16 / 8 / 4 / 2 % (An); 32 / 30 / 13 / 21 / 3 / 1 / 0 % (Cabral)",
    "; ".join(" / ".join(f(v, 0) for v in s) for s in shares) + " % (48 pathways per eye)", "near", how_units + "; drawn from shares between the two sources, then a venule far from any deep venule takes the deep bed too")
row("pathways (An 2020, Cabral 2022)", "collecting venules of the deep bed per area", "3 to 9 per mm2 (OCT 3.5; histology 9.1)",
    f"{pair([x['deep_collecting_venules_per_mm2'] for x in u])} per mm2; {f(peri['deep_collecting_venules_per_mm2'])} at 1.5 to 3 mm", "meets", how_units)
fl = [flow[s] for s in seeds]
skips = [x["descending_arterioles_that_skip_the_intermediate_bed"] for x in fl]
row("pathways (An 2020, Cabral 2022)", "arterioles that reach the deep bed without a stop in the intermediate bed", "0 of 150",
    " ; ".join(f"{x['without_a_stop_in_the_intermediate_bed']} of {x['pathways_with_a_deep_arteriole']}" for x in skips), "meets", "3 x 3 mm field on the fovea, all feeding units")
inflow = [x["deep_bed_inflow"] for x in fl]
row("pathways (An 2020, Cabral 2022)", "blood of the deep bed: by arterioles from the intermediate bed / by capillaries from it", "no number; the deep bed is supplied only from the intermediate bed",
    " ; ".join(f"{100 * x['share_by_descending_arterioles']:.0f} / {100 * x['share_by_capillaries_from_the_intermediate_bed']:.0f} %" for x in inflow), "not measured", "flow into the deep bed through connecting vessels within 1.4 mm")

# ------------------------------------------------------------------ lumens
lum = [units[s]["lumen"] for s in seeds]


def lumen_text(key: str) -> str:
    return " ; ".join(f"{x[key]['mean_um']:.1f} +- {x[key]['sd_um']:.1f}" for x in lum) + " um"


how_lumen = "length-weighted over the vessels 0.5 to 1.4 mm from the centre, seeds 2001 / 57; classes are the roles of the graph, not Strahler orders"
row("lumens (An 2020; adaptive optics)", "capillary lumen", "6.9 +- 0.9 um (histology); 4.3 to 7.3 um in vivo, the red-cell column 4.3 to 5.8", lumen_text("capillary"), "meets", how_lumen)
row("lumens (An 2020; adaptive optics)", "precapillary arteriole", "a1 8.4 +- 0.8 um", lumen_text("precapillary arteriole (in a bed)"), "near", how_lumen + "; the spread is twice the measured one")
row("lumens (An 2020; adaptive optics)", "postcapillary venule", "v1 9.8 +- 0.9 um", lumen_text("postcapillary venule (in a bed)"), "meets", how_lumen)
row("lumens (An 2020; adaptive optics)", "descending arteriole", "a2 10.9 +- 1.6, a3 17.9 +- 4.2 um", lumen_text("descending arteriole"), "meets", how_lumen)
row("lumens (An 2020; adaptive optics)", "ascending venule", "v2 12.1 +- 1.4, v3 18.8 +- 4.0 um; 20.5 +- 2.5 on OCT (Cabral 2022)", lumen_text("ascending venule"), "near", how_lumen)
row("lumens (An 2020; adaptive optics)", "collecting venule of the deep bed", "v2 to v3: 12 to 19 um", lumen_text("collecting venule"), "near", how_lumen)

# ------------------------------------------------------------------ depth
d1 = depthpop["1"]
row("depth (Lavia 2020)", "depth of the superficial / intermediate / deep bed at 1 mm temporal", "67 / 115 / 157 um below the inner limiting membrane (10 eyes; steps of 6 um)",
    f"{f(d1['superficial']['mean'])} +- {f(d1['superficial']['sd'])} / {f(d1['intermediate']['mean'])} +- {f(d1['intermediate']['sd'])} / {f(d1['deep']['mean'])} +- {f(d1['deep']['sd'])} um over 300 eyes; "
    + " ; ".join("graph of seed %s: %s" % (s, " / ".join(f(depth[s]["1"][k]["mean_um"]) for k in ("superficial", "intermediate", "deep"))) for s in seeds),
    "meets", "over 300 eyes: the rule of depth of each bed applied to the layers of each eye (no growth needed); graph: length-weighted mean depth of each bed in a 0.3 x 0.3 mm sample. Both grown eyes have thinner layers than the mean eye")
row("depth (Lavia 2020)", "superficial to intermediate bed", "48 um at 1 mm, 36 um at 7 mm", f"{f(d1['superficial_to_intermediate'])} um at 1 mm, {f(depthpop['7']['superficial_to_intermediate'])} um at 7 mm", "meets", "300 eyes, as above")
row("depth (Lavia 2020)", "intermediate to deep bed", "42 um at 1 mm; 30, 24, 18 um at 6, 7, 8 mm",
    f"{f(d1['intermediate_to_deep'])} um at 1 mm; {f(depthpop['6']['intermediate_to_deep'])}, {f(depthpop['7']['intermediate_to_deep'])}, {f(depthpop['8']['intermediate_to_deep'])} um at 6, 7, 8 mm", "meets", "300 eyes, as above")
row("depth (Lavia 2020)", "superficial to deep bed", "90 to 100 um at 1 mm; 70 um at 5 mm; about 50 um at 8 to 11 mm",
    f"{f(d1['superficial_to_deep'])} um at 1 mm; {f(depthpop['5']['superficial_to_deep'])} um at 5 mm; {f(depthpop['8']['superficial_to_deep'])} and {f(depthpop['10']['superficial_to_deep'])} um at 8 and 10 mm", "near", "300 eyes, as above")
drawn = [x["drawn_vessels_centre_in"] for x in fl]
row("depth (An 2020)", "arterioles and venules lie at the level of the superficial bed", "always; infrequently at the intermediate bed, never at the deep bed",
    " ; ".join(f"{100 * x['nfl_or_gcl']:.1f} % of their length in the fibre or ganglion cell layer, {100 * x['deeper']:.1f} % below the inner plexiform layer" for x in drawn), "meets", "drawn vessels within 1.5 mm of the fovea, by the depth of their centre")
row("depth at crossings (Feist 1992 and others)", "artery on top where an artery crosses a vein", "74 % temporal, 60 % nasal of the disc; about 70 % of all",
    f"{100 * cross['temporal']['artery_on_top']:.1f} % temporal (n {cross['temporal']['n']}), {100 * cross['nasal']['artery_on_top']:.1f} % nasal (n {cross['nasal']['n']}), {100 * cross['artery_on_top']:.1f} % of all",
    "meets", "12 fields of 6 x 6 mm in two eyes; depth of the two vessels in the graph at each crossing; crossings on the nerve head left out. The two shares are parameters")
row("depth at crossings (Feist 1992 and others)", "lumens of the two vessels apart at a crossing", "always (the lumen stays round)", f"{100 * cross['lumens_apart']:.1f} % of {cross['crossings']} crossings; smallest gap {cross['smallest_gap_um']:.1f} um; "
    f"in {100 * cross['lower_vessel_below_the_inner_retina']:.0f} % the lower vessel reaches below the inner retina of the layer model", "near", "as above; the narrowing of the vein at a crossing (13 to 22 %) is not modelled")

# ------------------------------------------------------------------ fall with eccentricity
def at(rows_, ecc, key):
    ref = np.mean([x[key] for x in rows_ if x["ecc"] <= 2.0])
    best = min(rows_, key=lambda x: abs(x["ecc"] - ecc))
    return best[key] / ref


temporal = [fall[s]["temporal"] for s in seeds]
row("where the intermediate bed ends (Lavia 2020)", "intermediate bed along the temporal meridian, relative to 1 to 2 mm", "0.63 at 4 mm; 0.26 (below 5 %) at 5.6 mm; 0.10 (below 2 %) from 7.9 mm; 0.02 at 10 mm",
    " ; ".join("%.2f at 4 mm, %.2f at 5.6 mm, %.2f at 7.2 mm, %.2f at 7.9 mm" % tuple(at(t, e, "intermediate") for e in (4.0, 5.6, 7.2, 7.9)) for t in temporal), "near",
    "length per area of the bed in 0.8 x 0.8 mm fields along the meridian, seeds 2001 / 57; the bed is laid out to 0.93 of the limits and falls a little late")
other = fall[seeds[0]]
row("where the intermediate bed ends (Lavia 2020)", "intermediate bed gone at", "7.9 mm temporal, 10 mm nasal, 8.5 mm superior, 7 mm inferior",
    "none at 7.9 mm temporal, 10 mm nasal, 8.5 mm superior, 7.0 mm inferior; relative length %.2f at 7.2 mm temporal, %.2f at 8.9 mm nasal, %.2f at 7.5 mm superior, %.2f at 6.2 mm inferior"
    % (at(other["temporal"], 7.2, "intermediate"), at(other["nasal"], 8.9, "intermediate"), at(other["superior"], 7.5, "intermediate"), at(other["inferior"], 6.2, "intermediate")), "meets", "as above, seed 2001")
row("fall with eccentricity (Lavia 2020, Torres-Villaros 2026)", "superficial bed along the temporal meridian, relative to 1 to 2 mm", "0.77 (0.64) at 4 mm; 0.48 (0.54) at 8 mm; 0.35 at 10 mm",
    " ; ".join("%.2f at 4 mm, %.2f at 7.9 mm, %.2f at 10 mm" % tuple(at(t, e, "superficial") for e in (4.0, 7.9, 10.0)) for t in temporal), "near", "as above; vessels of the bed that are not drawn by the engine")
row("fall with eccentricity (Lavia 2020, Torres-Villaros 2026)", "deep bed along the temporal meridian, relative to 1 to 2 mm", "0.95 (0.73) at 4 mm; 0.81 (0.74) at 8 mm; 0.63 at 10 mm",
    " ; ".join("%.2f at 4 mm, %.2f at 7.9 mm, %.2f at 10 mm" % tuple(at(t, e, "deep") for e in (4.0, 7.9, 10.0)) for t in temporal), "near", "as above")

# ------------------------------------------------------------------ radial peripapillary capillaries
spacing = rpc["spacing_within_1mm_of_disc_edge_um"]
row("capillaries of the nerve fibre layer (Yu 2015, Jia 2017, Mase 2016)", "spacing on the projection within 1 mm of the disc edge", "30 to 42 um in six sectors",
    f"{min(spacing.values()):.1f} to {max(spacing.values()):.1f} um in six sectors of 60 degrees", "meets", "4.5 x 4.5 mm field on the disc of seed 57; 1 / (length per area) in each sector, for capillaries that run side by side")
by_nfl = rpc["length_per_area_by_nfl_thickness"]
row("capillaries of the nerve fibre layer (Yu 2015, Jia 2017, Mase 2016)", "bed against the thickness of the fibre layer", "none below 17.9 um; device density rises from 0.30 at 36 um to 0.81 at 158 um",
    "none below 17.9 um (by rule); length per area " + ", ".join(f"{x['rpc_mm_per_mm2']:.0f} at {x['mean_nfl_um']:.0f} um" for x in by_nfl) + " mm/mm2", "near",
    "same field, cells of 0.15 mm outside the disc; the device density of the source saturates and can only be compared through the instrument")
ridge = rpc["along_superior_ridge"]
row("capillaries of the nerve fibre layer (Yu 2015, Jia 2017, Mase 2016)", "how far the bed reaches along the arcade", "7.6 +- 0.7 mm from the disc edge; skeleton density 13.6, 11.9, 10.4 per mm at 0.5, 2.5, 5 mm (1 : 0.88 : 0.76)",
    "length per area " + ", ".join(f"{x['rpc_mm_per_mm2']:.0f} at {x['from_disc_edge_mm']:.1f} mm" for x in ridge) + f" from the disc edge; mean {rpc['mean_within_1mm_of_disc_edge_mm_per_mm2']:.0f} within 1 mm of the edge",
    "meets", "0.8 x 0.8 mm fields along the ridge of the superior arcuate bundle of seed 57")
near = rpc["nearest_to_fovea_mm"]
row("capillaries of the nerve fibre layer (Yu 2015, Jia 2017, Mase 2016)", "nearest to the fovea", "none within 0.9 +- 0.1 mm", " / ".join(f"{near[s]:.2f}" for s in seeds) + " mm", "meets", "6 x 6 mm fields on the fovea")

# ------------------------------------------------------------------ fovea
fo = [fovea[s] for s in seeds]
row("capillaries about the foveal centre (adaptive optics)", "length per area in the first 44 um outside the avascular zone", "30.3 to 34.0 per mm (one layer of capillaries; Tam 2010)",
    f"{pair([x['superficial_label']['band_44um_at_zone_edge'] for x in fo])} per mm for the superficial bed with the terminal ring; {pair([x['all_beds']['band_44um_at_zone_edge'] for x in fo])} with all beds",
    "near", "3 x 3 mm fields, seeds 2001 / 57; centreline length in a band from the ring outward over the area of the band")
row("capillaries about the foveal centre (adaptive optics)", "length per area 300 to 800 um from the centre", "42.0 +- 4.2 per mm (35 at 300 to 400 um, 46 at 400 to 800 um; Pinhas 2014, one superficial focus)",
    f"superficial bed {pair([x['superficial_label']['0.3-0.8mm'] for x in fo])}; superficial and intermediate {pair([x['superficial_and_intermediate']['0.3-0.8mm'] for x in fo])}; all beds {pair([x['all_beds']['0.3-0.8mm'] for x in fo])} per mm",
    "misses", "as above, all vessels in the ring. Which beds the instrument of the source holds is not known: the superficial bed alone is a third below the target, all beds are 0.7 above it")
row("capillaries about the foveal centre (adaptive optics)", "length per area from the edge of the zone to 500 and 750 um from the centre", "38.0 and 36.4 per mm (Popovic 2011)",
    f"superficial bed {pair([x['superficial_label']['zone_edge_to_0.5mm'] for x in fo])} and {pair([x['superficial_label']['zone_edge_to_0.75mm'] for x in fo])}; all beds {pair([x['all_beds']['zone_edge_to_0.5mm'] for x in fo])} and {pair([x['all_beds']['zone_edge_to_0.75mm'] for x in fo])} per mm",
    "misses", "as above")
ratio = [x["superficial_and_intermediate_rings_of_200um_from_zone_edge"][0] / float(np.mean(x["superficial_and_intermediate_rings_of_200um_from_zone_edge"][2:])) for x in fo]
row("capillaries about the foveal centre (Rosen 2019)", "first 200 um outside the zone against the plateau", "0.78 (device density of a slab that holds the superficial and the intermediate bed)", pair(ratio, 2), "near",
    "length per area of the superficial and intermediate bed in rings of 200 um from the ring, first ring over the mean of rings 3 to 7")
pop = zone["population"]
how_zone = (f"{pop['eyes']} eyes (seeds 1 to {pop['eyes']}): the polygon through the points of the terminal ring, which follows from the traits of an eye and its tissue-fixed noise without growing it; "
            "in six grown eyes the zone measured on the graph (largest region about the fovea free of vessels, all beds) has the same area within 1 %")
row("avascular zone (Linderman 2018 and others)", "area", "0.278 +- 0.101 mm2, median 0.270, range 0.073 to 0.659 (350 eyes); 5th to 95th percentile 0.08 to 0.47 (1004 eyes)",
    f"{pop['area']['mean']:.3f} +- {pop['area']['sd']:.3f} mm2, median {pop['area']['median']:.3f}, range {pop['area']['min']:.3f} to {pop['area']['max']:.3f}, 5th to 95th percentile {pop['area']['p5']:.2f} to {pop['area']['p95']:.2f}",
    "meets", how_zone)
grown = zone["grown"]
course = [g["graph_superficial"]["acircularity"] for g in grown.values()]
poly = [g["ring_polygon"]["acircularity"] for g in grown.values()]
row("avascular zone (Linderman 2018 and others)", "acircularity", "1.19 +- 0.095 (manual outline; range 1.02 to 1.54); 1.13 to 1.14 +- 0.04 (device)",
    f"{pop['acircularity']['mean']:.3f} +- {pop['acircularity']['sd']:.3f} (range {pop['acircularity']['min']:.2f} to {pop['acircularity']['max']:.2f}) for the polygon through the points of the ring; "
    f"the full course of the innermost capillaries in six grown eyes: {min(course):.2f} to {max(course):.2f}, mean {np.mean(course):.2f} (their ring polygons: mean {np.mean(poly):.2f})",
    "meets", how_zone + "; perimeter over that of the circle of equal area. The value depends on how finely the outline follows the capillaries")
row("avascular zone (Linderman 2018 and others)", "axis ratio", "1.19 +- 0.119, median 1.17; 1.147 +- 0.103", f"{pop['axis_ratio']['mean']:.3f} +- {pop['axis_ratio']['sd']:.3f}, median {pop['axis_ratio']['median']:.3f}", "meets",
    how_zone + "; ellipse with the same second moments")
row("avascular zone (Linderman 2018 and others)", "direction of the long axis", "mean -7 degrees from horizontal, SD 36.5, interquartile range 47.6",
    f"mean {pop['axis_angle_deg']['mean']:.1f}, SD {pop['axis_angle_deg']['sd']:.1f}, interquartile range {pop['axis_angle_deg']['iqr']:.1f} degrees", "meets", how_zone)
row("avascular zone (Linderman 2018 and others)", "effective diameter", "614 to 633 um, SD 103 to 203 (adaptive optics)", f"{pop['effective_diameter_um']['mean']:.0f} +- {pop['effective_diameter_um']['sd']:.0f} um", "near", how_zone)
row("avascular zone and the pit (Chui 2014, Shiihara 2018, Dubis 2012)", "inner retina at the innermost capillaries", "68 and 66 um, SD 9; no relation to the size of the zone (r 0.26, n 32)",
    f"{pop['inner_at_ring_um']['mean']:.1f} +- {pop['inner_at_ring_um']['sd']:.1f} um; r with area {pop['inner_at_ring_um']['r_with_area']:.2f}", "near", how_zone + "; the thickness is a trait, and a thicker critical layer gives a larger zone")
row("avascular zone and the pit (Chui 2014, Shiihara 2018, Dubis 2012)", "area against central thickness", "r -0.756; diameter against central thickness r -0.8; -0.0029 mm2 per um",
    f"r {pop['r_area_central_foveal_thickness']:.2f} (central foveal thickness), r {pop['r_diameter_central_foveal_thickness']:.2f} for the diameter; {pop['slope_mm2_per_um_central_subfield']:.4f} mm2 per um of central subfield thickness",
    "near", how_zone)
pit = pop["pit_300_eyes"]
row("avascular zone and the pit (Chui 2014, Shiihara 2018, Dubis 2012)", "area against the volume of the pit", "rho2 0.46", f"rho2 {pit['rho2_area_pit_volume']:.2f} (300 eyes)", "near", "pit of the total thickness of the layer model in 24 directions")
row("the pit (Dubis 2009, Wagner-Schuman 2011, Dubis 2012)", "depth, diameter and slope of the foveal pit", "116 to 122 um (SD 20 to 29); 1.85 to 1.97 mm (SD 0.16 to 0.23); 11.9 to 12.5 degrees (SD 2.3 to 3.2)",
    f"{pit['depth_um']['mean']:.0f} +- {pit['depth_um']['sd']:.0f} um; {pit['diameter_mm']['mean']:.2f} +- {pit['diameter_mm']['sd']:.2f} mm; {pit['slope_deg']['mean']:.1f} +- {pit['slope_deg']['sd']:.1f} degrees",
    "meets", "300 eyes; the slope varies less between eyes than measured")
row("avascular zone against the zone that growth keeps free", "area of the capillary zone over the area of the engine's zone", "about 0.5 (0.28 against 0.57 mm2), never outside it",
    f"mean {pop['area_over_engine_area']['mean']:.2f}, largest {pop['area_over_engine_area']['max']:.2f}", "meets", how_zone)
sv = [2e3 * np.sqrt(g["graph_superficial"]["area"] / np.pi) for g in grown.values()]
ic = [g["intermediate_alone"]["effective_diameter_um"] - a for g, a in zip(grown.values(), sv)]
dc = [g["deep_alone"]["effective_diameter_um"] - a for g, a in zip(grown.values(), sv)]
row("avascular zone by bed (Bonnin 2024, Wang 2011)", "zone of the intermediate and of the deep bed against the superficial one", "diameters 515, 522 and 740 um: +7 and +225 um; one layer of capillaries for about 70 um outside the rim",
    f"intermediate bed +{min(ic):.0f} to +{max(ic):.0f} um, deep bed +{min(dc):.0f} to +{max(dc):.0f} um in diameter (six grown eyes)", "near",
    "zone of each bed alone on the graph. The ring carries the label of the superficial bed; with the ring counted to the intermediate bed too its zone is the same")

# ------------------------------------------------------------------ free zone
row("capillary-free zone (Balaratnasingam 2018, Arthur 2019)", "beside arteries of 20 um and more", "about 30 to 50 um each side (histology); 50 to 59 um (adaptive optics); 67 +- 25 um (OCTA)",
    f"mean {free['artery_20_to_40um']['mean_um']:.0f}, median {free['artery_20_to_40um']['median_um']:.0f} um (lumen 20 to 40 um); mean {free['artery_40_to_200um']['mean_um']:.0f}, median {free['artery_40_to_200um']['median_um']:.0f} um (wider); "
    f"trait of this eye {free['free_zone_trait_um']:.0f} um", "meets", "6 x 6 mm field of seed 2001: from the wall of the artery to the nearest centreline of a superficial capillary on each side, sampled along the arteries")
row("capillary-free zone (Balaratnasingam 2018, Arthur 2019)", "beside veins", "none prominent (histology); 43 +- 14 um (OCTA)",
    f"median {free['vein_10_to_20um']['median_um']:.0f}, {free['vein_20_to_40um']['median_um']:.0f}, {free['vein_40_to_200um']['median_um']:.0f} um beside veins of 10 to 20, 20 to 40 and over 40 um", "meets", "as above")

# ------------------------------------------------------------------ flow
w = [x["within_0p75mm"] for x in fl]
how_flow = "capillaries (vessels that the graph calls capillaries) within 0.75 mm of the foveal centre, length-weighted, seeds 2001 / 57; speed of the column of red cells"
row("flow in capillaries (adaptive optics)", "speed of red cells, mean", "1.18 to 1.49 mm/s", f"{pair([x['red_cell_speed_mean'] for x in w], 2)} mm/s (median {pair([x['red_cell_speed_median'] for x in w], 2)})", "misses", how_flow)
row("flow in capillaries (adaptive optics)", "speed of red cells, spread over a network", "SD / mean 0.50 +- 0.06", pair([x["red_cell_speed_cv"] for x in w], 2), "misses", how_flow)
row("flow in capillaries (adaptive optics)", "capillaries without flow", "about 2 % of tubes never pass a red cell (a lower bound)",
    f"{pair([100 * x['share_slower_than_0p05'] for x in w])} % of the length slower than 0.05 mm/s; {pair([100 * x['share_slower_than_0p1'] for x in w])} % slower than 0.1 mm/s; none removed", "near", how_flow)
row("flow in capillaries (adaptive optics)", "blood flow of one capillary", "19.9 pL/s", f"{pair([x['flow_pl_s_mean'] for x in w])} pL/s (median {pair([x['flow_pl_s_median'] for x in w])})", "misses", how_flow)
row("flow in capillaries (Hwang 2023)", "speed in the deep bed over that in the superficial and intermediate bed", "about 0.7",
    f"{pair([x['deep_over_superficial_and_intermediate'] for x in w], 2)} within 0.75 mm; {pair([x['within_1p5mm']['deep_over_superficial_and_intermediate'] for x in fl], 2)} within 1.5 mm", "near", how_flow)
segs = [x["capillary_segments_within_0p75mm"] for x in fl]
row("flow in capillaries (adaptive optics)", "length of a capillary from junction to junction", "230 +- 128 um (46 segments chosen for tracking)",
    " ; ".join(f"{x['length_um']['mean']:.0f} +- {x['length_um']['sd']:.0f} um (median {x['length_um']['median']:.0f})" for x in segs), "misses",
    "all capillary segments within 0.75 mm, joined between junctions: 2.5 times shorter than the tracked ones, which were picked for being long and unbranched")
row("flow in capillaries (adaptive optics)", "tortuosity of a capillary segment; time of passage through it", "1.31 +- 0.40; 147.5 ms",
    " ; ".join(f"{x['tortuosity']['mean']:.2f} +- {x['tortuosity']['sd']:.2f}, {x['transit_ms_median']:.0f} ms" for x in segs), "near", "as above; length over chord, and the median of length over red-cell speed")
div = [x["diverging_junctions_within_0p75mm"] for x in fl]
row("flow in capillaries (adaptive optics)", "division of the flow where a capillary divides in two", "larger over smaller branch 2.13 +- 1.13", " ; ".join(f"median {x['flow_ratio_median']:.1f}, mean {x['flow_ratio_mean']:.1f}" for x in div), "misses",
    "junctions with one capillary in and two out within 0.75 mm")
paths = [x["path_from_arteriole_wider_than_8um_within_0p6mm"] for x in fl]
row("flow in capillaries (adaptive optics)", "way from the feeding arteriole (first vessel wider than 8 um) to a capillary", "447 um (178 to 817); 6 junctions (1 to 9)",
    " ; ".join(f"{x['length_um']['mean']:.0f} um (5th to 95th percentile {x['length_um']['p5']:.0f} to {x['length_um']['p95']:.0f}), {x['junctions']['median']:.0f} junctions" for x in paths), "misses",
    "capillaries within 0.6 mm of the centre, back against the flow through the vessel that brings most blood: vessels wider than 8 um reach too far into the beds")
row("flow", "blood flow of the eye", "33 to 49 uL/min in 12 studies; 49.3 +- 10.1 in the largest", pair([x["eye_blood_flow_ul_min"] for x in fl]) + " uL/min (trait: 46 uL/min times a log-normal factor of 0.18 and caliber^2.8)", "near", "a trait of the eye; both grown eyes lie above its median")
row("flow", "flow per area of tissue in the macula", "no measurement in humans", f"{pair([x['tissue_flow_ul_min_per_mm2'] for x in w], 2)} uL/min per mm2 within 0.75 mm; {pair([x['within_1p5mm']['tissue_flow_ul_min_per_mm2'] for x in fl], 2)} within 1.5 mm",
    "not measured", "sum of the flows of the feeding units over the vascular area: the demand of the growth engine times the blood flow of the eye")
row("flow", "pressure from the base of a feeding twig to the venules", "no measurement in humans", " ; ".join(f"median {x['pressure_feeding_twig_above_venules_mmhg']['median']:.0f} mmHg (5th to 95th percentile {x['pressure_feeding_twig_above_venules_mmhg']['p5']:.0f} to {x['pressure_feeding_twig_above_venules_mmhg']['p95']:.0f})" for x in fl),
    "not measured", "solved pressures of the feeding units of the 3 x 3 mm field")
row("flow", "time of passage through the beds", "1.4 to 2.5 s from artery to vein (dye; includes the large vessels)", f"{pair([x['transit_time_s'] for x in w], 2)} s (blood volume of the beds over their flow)", "not measured", "within 0.75 mm; not the same quantity as the source's")
row("graph as a system of pipes", "blind ends; balance of flow at the nodes", "none; exact", " ; ".join(f"{x['blind_ends_of_capillaries']} blind ends, largest imbalance {x['largest_imbalance_at_a_capillary_node_pl_s']:.0e} pL/s" for x in fl), "meets", "3 x 3 mm fields")

# ------------------------------------------------------------------ engine facts that the pictures show
cut = [x["drawn_vessels_crossing_circle_1p2mm"] for x in fl]
row("drawn vessels (the growth engine, not this design)", "arterioles and venules that cross the circle of 1.2 mm about the fovea", "about 9 pairs (histology), 7 pairs (OCTA)",
    " ; ".join(f"{x['arteries']} arteries and {x['veins']} veins" for x in cut), "misses", "drawn vessels of the node table; many are 10 to 15 um wide and would count as vessels of the pathways in the sources")

# ------------------------------------------------------------------ fields of one eye
row("two fields of one eye", "same course of the vessels where the fields overlap", "the same capillaries (at least their geometry)",
    f"{100 * overlap['inner_3mm']['share_same_course']:.2f} % of the pieces in the whole 3 x 3 mm field, {100 * overlap['inner_2mm']['share_same_course']:.2f} % in its inner 2 x 2 mm; "
    f"{100 * overlap['shifted']['share_same_course']:.2f} % in the overlap with a field shifted by (1.1, 0.7) mm", "meets", "3 x 3 against 6 x 6 mm on the fovea of seed 2001 and against a shifted 3 x 3 mm field, margin 0.5 mm")
row("two fields of one eye", "same lumen and flow where the fields overlap", "not required",
    f"lumen within 2 % in {100 * overlap['inner_2mm']['share_same_lumen_within_2_percent']:.1f} % of the pieces of the inner 2 x 2 mm and in {100 * overlap['inner_3mm']['share_same_lumen_within_2_percent']:.1f} % of the whole field; "
    f"flow within 10 % in {100 * overlap['inner_2mm']['share_flow_within_10_percent']:.1f} % and {100 * overlap['inner_3mm']['share_flow_within_10_percent']:.1f} %", "near",
    "as above: the flow is solved in the field with its margin, and the lumens follow the flow")

builds = {p.name[: -len(".build.json")]: json.loads(p.read_text()) for p in sorted((ROOT / "networks").glob("*.build.json"))}
out = dict(
    what="Prototype of the design 'units' against the verified targets. Verdicts: meets, near, misses, not measured.",
    grown_eyes="seeds 2001 and 57 for every measurement on a graph; seeds 11 to 14 were grown too, to check the avascular zone; statistics over 300 or 1000 eyes use traits and layer model only",
    rows=rows,
    count={v: sum(r["verdict"] == v for r in rows) for v in ("meets", "near", "misses", "not measured")},
    cost=dict(networks=builds, note="seconds_plan: reading the grown eye from the cache and making its plan; growing an eye takes 7 to 10 s once. Times were taken on a shared machine under load (load average 7 on 4 cores at the last build)."),
    overlap=overlap,
    raw={name: json.loads((CACHE / f"measure_{name}.json").read_text()) for name in ("chan", "units", "depthpop", "depth", "fall", "rpc", "fovea", "flow", "free", "zone", "cross")},
)
(ROOT / "measured.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
print(len(rows), "rows;", out["count"])
for r in rows:
    print(f"[{r['verdict']:12s}] {r['quantity']} | target: {r['target']} | got: {r['got']}")
