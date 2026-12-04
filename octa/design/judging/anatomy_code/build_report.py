"""Build the table of the report from the result files: anatomy_work/anatomy_table.md and the
rows as JSON (anatomy_work/anatomy_rows.json). The prose of the report is written by hand
(anatomy_code/report_text/*.md) and joined by join_report.py."""

from __future__ import annotations

import json

import numpy as np

import rep
from paths import DESIGNS, EIGHT_EYES, WORK
from rep import eight, eight_values, mean_of, num, one, pick, pm

T = rep.Table()
BEDS4 = ("nerve fibre layer", "superficial", "intermediate", "deep")
LAYERS4 = ("nerve fibre layer", "ganglion cell and superficial inner plexiform", "deep inner plexiform and superficial inner nuclear", "deep inner nuclear (to the outer border of the outer plexiform)")
N2 = "beds_2mm_nasal_1mm"


def cells4(get, fmt=lambda s: pm(s, 3)) -> dict[str, str]:
    return {d: " / ".join(fmt(get(d, b)) for b in BEDS4) for d in DESIGNS}


def vals4(get) -> dict[str, list]:
    return {d: [mean_of(get(d, b)) for b in BEDS4] for d in DESIGNS}


def both(design: str, name: str, *path) -> str:
    """seed 2001 and seed 57 of a result file with the 3 mm networks."""
    return f"{num(one(name, design, 'fovea3_2001', *path))} ; {num(one(name, design, 'fovea3_57', *path))}"


def scaled(stat, factor):
    return None if stat is None else (stat[0] * factor, stat[1] * factor, stat[2])


# ============================================================================== 1
T.head("1. The beds 2 mm nasal of the fovea (window 1.0 x 1.0 mm at (2, 0); mean ± SD of 8 eyes, then eye 2001 alone in brackets)")
g = lambda d, b: eight(d, N2, "beds", b, "capillaries_by_calibre_mm_per_mm2")  # noqa: E731
T.auto(
    "Capillary length per area by bed label, nerve fibre / superficial / intermediate / deep (mm/mm2; vessels under 10 um that are not drawn)",
    "21.0 / 26.9 / 23.6 / 21.7 (Chan 2012 Table 2: area fraction over the mean diameter 8.3 um; a derived anchor)",
    [21.0, 26.9, 23.6, 21.7],
    vals4(g),
    {d: " / ".join(pm(g(d, b)) for b in BEDS4) + " (" + " / ".join(num(one("m1", d, "1mm", "beds", b, "capillaries_by_calibre_mm_per_mm2")) for b in BEDS4) + ")" for d in DESIGNS},
)
g = lambda d, b: eight(d, N2, "by_depth_layer_of_the_design", LAYERS4[BEDS4.index(b)], "capillaries_by_calibre_mm_per_mm2")  # noqa: E731
T.auto(
    "Same by depth, in the layers of the design's own layer model (Chan's networks are slabs in depth)",
    "21.0 / 26.9 / 23.6 / 21.7",
    [21.0, 26.9, 23.6, 21.7],
    vals4(g),
    {d: " / ".join(pm(g(d, b)) for b in BEDS4) for d in DESIGNS},
)
g = lambda d: eight(d, N2, "all_beds_capillaries_by_calibre_mm_per_mm2")  # noqa: E731
T.auto("All four beds together (mm/mm2)", "93.2 (sum of the four)", [93.2], {d: [mean_of(g(d))] for d in DESIGNS}, {d: pm(g(d)) + f" ({num(one('m1', d, '1mm', 'all_beds_capillaries_by_calibre_mm_per_mm2'))})" for d in DESIGNS})
# CV between eyes
cv_cells, cv_vals = {}, {}
for d in DESIGNS:
    per_bed = []
    for b in ("superficial", "intermediate", "deep"):
        v = np.array(eight_values(d, N2, "beds", b, "capillaries_by_calibre_mm_per_mm2"))
        per_bed.append(float(v.std(ddof=1) / v.mean()) if len(v) > 1 else None)
    tot = np.array(eight_values(d, N2, "all_beds_capillaries_by_calibre_mm_per_mm2"))
    cv_tot = float(tot.std(ddof=1) / tot.mean()) if len(tot) > 1 else None
    cv_cells[d] = ", ".join(num(v, 2) for v in per_bed) + "; " + num(cv_tot, 2)
    cv_vals[d] = [cv_tot]
T.auto("CV between 8 eyes of that length: superficial, intermediate, deep; sum of the beds", "0.19 to 0.24 per network; 0.16 for the sum (Chan 2012: upper bounds, one field per eye); 0.10 in vivo (Pinhas 2014)", [(0.10, 0.16)], cv_vals, cv_cells)
g = lambda d, b: scaled(eight(d, N2, "beds", b, "lumen_area_fraction_model_lumens"), 100)  # noqa: E731
T.auto("Lumen area fraction at the model's lumens (%; union of the projected lumens)", "17.4 / 22.3 / 19.6 / 18.0 (Chan 2012; SE 0.99, SD between specimens 3.5 to 5.4)", [17.4, 22.3, 19.6, 18.0], vals4(g), cells4(g))
g = lambda d, b: scaled(eight(d, N2, "beds", b, "lumen_area_fraction_drawn_8p3um"), 100)  # noqa: E731
T.auto("Lumen area fraction with every capillary drawn 8.3 um wide (%)", "17.4 / 22.3 / 19.6 / 18.0", [17.4, 22.3, 19.6, 18.0], vals4(g), cells4(g))


def loop_get(kind: str, field: str):
    def get(d, b):
        key = kind
        if b == "superficial" and kind == "loops":
            key = "loops_with_drawn_vessels"
        if b == "superficial" and kind == "loops_wall_to_wall_model_lumens":
            key = "loops_with_drawn_vessels_wall_to_wall_model_lumens"
        return eight(d, N2, "beds", b, key, field)

    return get


TL = [4940, 3954, 5424, 6867]
g = loop_get("loops", "mean_um2")
T.auto("Loop area between centrelines, mean (um2; every enclosed loop of the vessels of one label; superficial with the drawn vessels)", "4940 / 3954 / 5424 / 6867 (Chan 2012; SE 505 to 603; 63 to 102 loops, 6 to 9 per specimen chosen by eye)", TL, vals4(g), cells4(g, lambda s: pm(s, 4)))
g = loop_get("loops_wall_to_wall_model_lumens", "mean_um2")
T.auto("Loop area from wall to wall, mean (um2; the area inside the loop, which is what Chan traced)", "4940 / 3954 / 5424 / 6867", TL, vals4(g), cells4(g, lambda s: pm(s, 4)))
g = loop_get("loops_wall_to_wall_model_lumens", "median_um2")
T.add("Same, median (um2)", "not given by the source", cells4(g, lambda s: pm(s, 4)))
g = lambda d, b: eight(d, N2, "by_depth_layer_of_the_design", LAYERS4[BEDS4.index(b)], "loops_wall_to_wall_model_lumens", "mean_um2")  # noqa: E731
T.auto("Loop area from wall to wall of all vessels of a depth layer, mean (um2)", "4940 / 3954 / 5424 / 6867", TL, vals4(g), cells4(g, lambda s: pm(s, 4)))
g = loop_get("loops", "loops_counted")
T.add("Enclosed loops counted in 1 mm2, by label", "none (84 / 102 / 63 / 66 loops in 11 specimens)", cells4(g, lambda s: pm(s, 3)))
g = loop_get("loops", "share_of_window_in_closed_loops")
ga = loop_get("loops", "mean_um2")


def closedness(d: str, b: str) -> float | None:
    """Share of the window in enclosed loops over what a closed mesh of the same mean loop gives
    in a window of 1 mm: 1 - 2 w, w the diameter (mm) of a circle of the mean loop area."""
    share, area = mean_of(g(d, b)), mean_of(ga(d, b))
    if share is None or area is None:
        return None
    w = 2e-3 * np.sqrt(area / np.pi)
    return share / max(1.0 - 2.0 * w, 1e-6)


T.auto(
    "How closed the mesh of one label is: share of the window that lies inside enclosed loops; in brackets that share over what a fully closed mesh of the same loop size gives in this window",
    "1 in brackets (the source shows and measures closed loops; no number)",
    [1.0, 1.0, 1.0],
    {d: [closedness(d, b) for b in BEDS4[1:]] for d in DESIGNS},
    {d: " / ".join(f"{pm(g(d, b), 2)} ({num(closedness(d, b), 2)})" for b in BEDS4) for d in DESIGNS},
    note="nearest judged on the superficial, intermediate and deep beds",
)
g = lambda d, b: eight(d, N2, "beds", b, "lumen_um_capillaries_by_calibre", "mean")  # noqa: E731
gs = lambda d, b: eight(d, N2, "beds", b, "lumen_um_capillaries_by_calibre", "sd")  # noqa: E731
T.auto(
    "Lumen of the capillaries, length-weighted mean (SD within the window), um",
    "8.3 in every network (Chan 2012, fixed tissue, vessels under 10 um); 6.9 ± 0.9 (An 2020); 4.3 to 7.3 in vivo by instrument",
    [(6.0, 8.3)] * 4,
    vals4(g),
    {d: " / ".join(f"{num(mean_of(g(d, b)))} ({num(mean_of(gs(d, b)), 2)})" for b in BEDS4) for d in DESIGNS},
)

# ============================================================================== 2
T.head("2. Capillary length per area against distance from the foveal centre (mm/mm2; mean ± SD of 8 eyes)")


def ring_cells(kind: str, key: str):
    def cell(d):
        a = eight(d, "fovea", kind, key, "capillaries_all_beds")
        s = eight(d, "fovea", kind, key, "capillaries_superficial")
        i = eight(d, "fovea", kind, key, "capillaries_intermediate")
        si = None
        vs, vi = eight_values(d, "fovea", kind, key, "capillaries_superficial"), eight_values(d, "fovea", kind, key, "capillaries_intermediate")
        if vs and len(vs) == len(vi):
            x = np.array(vs) + np.array(vi)
            si = (float(x.mean()), float(x.std(ddof=1)), len(x))
        return f"all beds {pm(a)}; superficial {pm(s)}; superficial and intermediate {pm(si)}", [mean_of(a), mean_of(s), mean_of(si)]

    return cell


for kind, key, quantity, target, tnum in (
    ("bands_from_the_outline", "0-45um", "Band of 45 um outside the outline of the zone (the terminal ring counts)", "30.3 to 34.0 (Tam 2010, n 7, a band chosen because it holds one layer; a ring alone gives about 22)", (30.3, 34.0)),
    ("rings_about_the_centre", "300-400um", "Ring 300 to 400 um from the centre", "35 (Pinhas 2014, n 16, one superficial focus)", 35.0),
    ("rings_about_the_centre", "400-800um", "Ring 400 to 800 um from the centre", "46 (Pinhas 2014)", 46.0),
    ("rings_about_the_centre", "300-800um", "Ring 300 to 800 um from the centre", "42.0 ± 4.2 (Pinhas 2014; CV between eyes 0.10)", 42.0),
    ("from_the_outline_to_a_radius", "edge_to_500um", "From the outline to 500 um from the centre", "38.0 (Popovic 2011, n 5)", 38.0),
    ("from_the_outline_to_a_radius", "edge_to_750um", "From the outline to 750 um from the centre", "36.4 (Popovic 2011)", 36.4),
):
    res = {d: ring_cells(kind, key)(d) for d in DESIGNS}
    # which beds the instruments saw is not known: nearest is judged on the superficial and intermediate beds together, and stated
    T.add(quantity, target, {d: res[d][0] for d in DESIGNS}, "by all beds: " + rep.nearest({d: [res[d][1][0]] for d in DESIGNS}, [tnum]) + "; by superficial and intermediate: " + rep.nearest({d: [res[d][1][2]] for d in DESIGNS}, [tnum]), numbers={d: res[d][1] for d in DESIGNS}, target_numbers=[tnum])
# first 200 um over the plateau (superficial and intermediate beds, the slab of Rosen 2019)
ratio_cells, ratio_vals = {}, {}
for d in DESIGNS:
    vals = []
    for seed in EIGHT_EYES:
        f = pick(rep.data("many").get(d, {}).get(str(seed), {}), "fovea", "bands_from_the_outline")
        if not f:
            continue
        si = lambda k: f[k]["capillaries_superficial"] + f[k]["capillaries_intermediate"]  # noqa: E731
        plateau = np.mean([si("400-600um"), si("600-800um"), si("800-1000um")])
        vals.append(si("0-200um") / plateau)
    ratio_vals[d] = [float(np.mean(vals))] if vals else [None]
    ratio_cells[d] = f"{num(np.mean(vals), 2)} ± {num(np.std(vals, ddof=1), 2)}" if vals else "n/a"
T.auto("First 200 um outside the outline over the plateau at 400 to 1000 um (superficial and intermediate beds)", "0.78 (Rosen 2019, device density of a slab from the ILM to 70 um below the IPL)", [0.78], ratio_vals, ratio_cells)
cvc, cvv = {}, {}
for d in DESIGNS:
    v = np.array(eight_values(d, "fovea", "rings_about_the_centre", "300-800um", "capillaries_all_beds"))
    cvv[d] = [float(v.std(ddof=1) / v.mean())] if len(v) > 1 else [None]
    cvc[d] = num(cvv[d][0], 2)
T.auto("CV between 8 eyes of the length at 300 to 800 um (all beds)", "0.10 (Pinhas 2014, 16 healthy eyes)", [0.10], cvv, cvc)

# ============================================================================== 3
T.head("3. Depth of the beds (um below the inner limiting membrane)")
D1 = "depth_1mm_temporal"
g3 = lambda d, b: eight(d, D1, b, "depth_um")  # noqa: E731
T.auto(
    "Depth at 1 mm temporal by label, superficial / intermediate / deep (length-weighted mean of the capillaries in 0.3 x 0.3 mm; 8 eyes)",
    "67 / 115 / 157 (Lavia 2020, flow peaks of 10 eyes in planes of 6 um; absolute depths carry 10 to 20 um of error)",
    [67, 115, 157],
    {d: [mean_of(g3(d, b)) for b in BEDS4[1:]] for d in DESIGNS},
    {d: " / ".join(pm(g3(d, b)) for b in BEDS4[1:]) for d in DESIGNS},
)


def three_peaks(peaks) -> list[float] | None:
    if not peaks or len(peaks) < 3:
        return None
    top = sorted(sorted(peaks, key=lambda p: -p["height_over_highest"])[:3], key=lambda p: p["depth_um"])
    return [p["depth_um"] for p in top]


pk_cells, pk_vals = {}, {}
for d in DESIGNS:
    rows = [three_peaks(pick(rep.data("many").get(d, {}).get(str(seed), {}), D1, "profile_peaks_without_labels")) for seed in EIGHT_EYES]
    counts = [len(pick(rep.data("many").get(d, {}).get(str(seed), {}), D1, "profile_peaks_without_labels") or []) for seed in EIGHT_EYES]
    rows = [r for r in rows if r]
    if rows:
        a = np.array(rows)
        pk_vals[d] = a.mean(0).tolist()
        pk_cells[d] = " / ".join(f"{num(m)} ± {num(s, 2)}" for m, s in zip(a.mean(0), a.std(0, ddof=1))) + f" (maxima found per eye: {min(counts)} to {max(counts)})"
    else:
        pk_vals[d], pk_cells[d] = [None] * 3, "n/a"
T.auto("Same without labels: the three highest maxima of the depth profile of all vessels that are not drawn, blurred to 6.3 um; maxima nearer than 9 um are one (the rule of the source)", "67 / 115 / 157", [67, 115, 157], pk_vals, pk_cells)
gs3 = lambda d, k: eight(d, D1, "separation_um", k)  # noqa: E731
keys = ("superficial_to_intermediate", "intermediate_to_deep", "superficial_to_deep")
T.auto("Separations at 1 mm temporal: superficial to intermediate / intermediate to deep / superficial to deep (8 eyes)", "48 / 42 / 90 to 100 (Lavia 2020)", [48, 42, (90, 100)], {d: [mean_of(gs3(d, k)) for k in keys] for d in DESIGNS}, {d: " / ".join(pm(gs3(d, k)) for k in keys) for d in DESIGNS})
for ecc in ("2mm", "3mm"):
    g = lambda d, k: one("m3", d, "depth", "fovea6_2001_temporal_meridian", ecc, "separation_um", k)  # noqa: E731
    T.add(f"Separations at {ecc[0]} mm temporal, eye 2001 (same three)", "no number at this place (the intermediate bed runs from 109 to 91 and the deep from 157 to 121 um between 2 and 4 mm)", {d: " / ".join(num(g(d, k)) for k in keys) for d in DESIGNS})
for ecc, target, tn in (("5mm", "superficial to deep 70 at 5 mm temporal", [None, None, 70]), ("6mm", "intermediate to deep 30 at 6 mm temporal", [None, 30, None]), ("7mm", "superficial to intermediate 36, intermediate to deep 24 at 7 mm temporal", [36, 24, None])):
    g = lambda d, k: one("m3", d, "depth", "temporal_superior_diagonal", ecc, "away_from_wide_vessels", "separation_um", k)  # noqa: E731
    vals = {d: [g(d, k) for k, t in zip(keys, tn) if t is not None] for d in DESIGNS}
    T.auto(f"Separations at {ecc[0]} mm on the temporal-superior diagonal, eye 2001, away from wide vessels (same three)", target + " (Lavia 2020)", [t for t in tn if t is not None], vals, {d: " / ".join(num(g(d, k)) for k in keys) for d in DESIGNS})
g = lambda d, lev: one("m3", d, "depth", "density_against_eccentricity_temporal_superior", "intermediate_bed", f"falls_below_{lev}_of_plateau_at_mm")  # noqa: E731
note = lambda d: one("m3", d, "depth", "density_against_eccentricity_temporal_superior", "intermediate_bed", "note_0.1")  # noqa: E731
T.auto(
    "Where the intermediate bed ends on the temporal-superior diagonal: eccentricity at which its length per area falls below 26 % and below 10 % of its plateau (plateau: 1.0 to 2.5 mm, same quadrant)",
    "26 % (device density 5 %) at 5.6 mm temporal and 6.5 mm superior, so about 6.0 on the diagonal; 10 % (2 %) from 7.9 and 8.5 mm, about 8.2 (Lavia 2020; ratios are my arithmetic)",
    [6.05, 8.2],
    {d: [g(d, "0.26"), g(d, "0.1") if g(d, "0.1") is not None else 8.2] for d in DESIGNS},
    {d: f"{num(g(d, '0.26'))} mm; {num(g(d, '0.1')) + ' mm' if g(d, '0.1') is not None else 'not within the field: ' + str(note(d))}" for d in DESIGNS},
)


def profile_at(d: str, lo: float, bed: str):
    prof = one("m3", d, "depth", "density_against_eccentricity_temporal_superior", "profile") or []
    for r in prof:
        if abs(r["from_mm"] - lo) < 1e-6:
            return r[bed]["of_plateau"]
    return None


T.auto("Superficial bed at 4 to 4.5 mm and at 7.5 to 8 mm over its plateau (temporal-superior field)", "0.78 and 0.49 at 4 and 8 mm temporal (Lavia 2020 Table 1, ratios to 2 mm); second sample 0.64 and 0.54", [(0.64, 0.78), (0.49, 0.54)], {d: [profile_at(d, 4.0, "superficial"), profile_at(d, 7.5, "superficial")] for d in DESIGNS}, digits=2)
T.auto("Deep bed at 4 to 4.5 mm and at 7.5 to 8 mm over its plateau", "0.96 and 0.83 (Lavia 2020); second sample 0.73 and 0.74", [(0.73, 0.96), (0.74, 0.83)], {d: [profile_at(d, 4.0, "deep"), profile_at(d, 7.5, "deep")] for d in DESIGNS}, digits=2)

T.head("3b. The bed of the nerve fibre layer against the thickness of the layer (4.5 mm field at the disc, eye 57; layer thickness from the design's own model)")
NF = ("nerve_fibre_layer_bed",)


def nfl_row(d: str, k: int, key: str):
    rows = one("m3", d, *NF, "bed_against_layer_thickness") or []
    return rows[k].get(key) if k < len(rows) else None


labels = ["under 17.9", "17.9 to 27", "27 to 40", "40 to 60", "60 to 90", "90 to 130", "over 130"]
T.add(
    "Tissue of the field by layer thickness (mm2 in the classes under 17.9 / 17.9 to 27 / 27 to 40 / 40 to 60 / 60 to 90 / 90 to 130 / over 130 um)",
    "the bed begins at 17.9 um (Jia 2017)",
    {d: " / ".join(num(nfl_row(d, k, "area_mm2"), 2) for k in range(7)) for d in DESIGNS},
    note="no design has tissue under 27 um in this field: the threshold cannot be tested here",
)
T.add("Bed length per area in those classes (mm/mm2)", "device density rises to half of its ceiling at 48 um (Jia 2017); 13.6 to 10.4 mm-1 skeleton density on a device (Mase 2016)", {d: " / ".join(num(nfl_row(d, k, "bed_mm_per_mm2")) for k in range(7)) for d in DESIGNS})
T.add("Share of the tissue of each class with a capillary of the bed within 50 um", "all of it where the layer is thicker than 17.9 um", {d: " / ".join(num(nfl_row(d, k, "share_of_area_with_a_capillary_within_50um"), 2) for k in range(7)) for d in DESIGNS})
g = lambda d, k: one("m3", d, *NF, "spacing_across_the_fibres", k, "mean_spacing_um")  # noqa: E731
ks = ("0.25mm_beyond_the_disc_edge", "0.5mm_beyond_the_disc_edge", "0.75mm_beyond_the_disc_edge", "1mm_beyond_the_disc_edge")
T.auto("Spacing across the fibres on circles 0.25 / 0.5 / 0.75 / 1.0 mm beyond the disc edge (circumference over the capillaries of the bed that cross, um)", "30 to 42 um in six sectors within 1 mm of the disc edge (Yu 2015)", [(30, 42)] * 4, {d: [g(d, k) for k in ks] for d in DESIGNS})
g = lambda d, k: one("m3", d, *NF, "spacing_across_the_fibres", k, "spacing_per_um_of_layer")  # noqa: E731
T.auto("Slope of that spacing against layer thickness over six sectors (um per um), same four circles", "-0.065 (Yu 2015, P 0.006)", [-0.065] * 4, {d: [g(d, k) for k in ks] for d in DESIGNS}, digits=2)
g = lambda d: one("m3", d, *NF, "position_in_layer", "share_of_bed_length_below_the_layer")  # noqa: E731
T.auto("Share of the bed's length that lies below the layer it is named after", "0", [0.0], {d: [g(d)] for d in DESIGNS}, digits=2)
g = lambda d: one("m3", d, *NF, "all_capillaries_on_the_disc_mm_per_mm2")  # noqa: E731
T.add("Capillaries of any bed on the nerve head (mm/mm2)", "present in real slabs (no number in the tables)", {d: num(g(d)) for d in DESIGNS}, "units")

# ============================================================================== 4
T.head("4. The avascular zone of the capillaries")
Z = ("fovea", "zone_all_vessels")
g = lambda d: eight(d, *Z, "area_mm2")  # noqa: E731
T.add("Area, all vessels projected (mm2): eye 2001 ; eye 57 ; mean ± SD of 8 eyes", "0.278 ± 0.101, median 0.270, 0.073 to 0.659 (Linderman 2018, 350 eyes)", {d: both(d, "m24", "zone_all_vessels", "area_mm2") + " ; " + pm(g(d)) for d in DESIGNS}, note="8 eyes cannot test a distribution; see the many-eye row")
g = lambda d: eight(d, *Z, "outline_2um", "acircularity")  # noqa: E731
g10 = lambda d: eight(d, *Z, "outline_10um", "acircularity")  # noqa: E731
T.auto("Acircularity of the outline followed at 2 um (and at 10 um), 8 eyes", "1.19 ± 0.095 by hand (1.02 to 1.54); 1.13 ± 0.04 and 1.14 ± 0.05 by device", [(1.13, 1.19)], {d: [mean_of(g10(d))] for d in DESIGNS}, {d: f"{pm(g(d))} ({pm(g10(d))})" for d in DESIGNS}, note="nearest judged at 10 um, the scale of an image")
g = lambda d: eight(d, *Z, "axis_ratio")  # noqa: E731
T.auto("Axis ratio, 8 eyes", "1.19 ± 0.12, median 1.17 (Linderman 2018); 1.147 ± 0.103 (Shiihara 2018)", [(1.147, 1.19)], {d: [mean_of(g(d))] for d in DESIGNS}, {d: pm(g(d)) for d in DESIGNS})
g = lambda d: eight(d, *Z, "effective_diameter_um")  # noqa: E731
T.auto("Effective diameter (um), 8 eyes", "614 to 633 (adaptive optics, SD 103 to 203)", [(614, 633)], {d: [mean_of(g(d))] for d in DESIGNS}, {d: pm(g(d)) for d in DESIGNS})
g = lambda d: eight(d, "fovea", "declared_outline", "measured_over_declared_area")  # noqa: E731
T.auto("Zone of the graph over the outline that the network declares (area ratio), 8 eyes", "1", [1.0], {d: [mean_of(g(d))] for d in DESIGNS}, {d: pm(g(d)) for d in DESIGNS})
g = lambda d: eight(d, "fovea", "declared_outline", "deepest_vessel_inside_um")  # noqa: E731
gl = lambda d: eight(d, "fovea", "declared_outline", "vessel_length_more_than_3um_inside_mm")  # noqa: E731
T.add("Does a capillary lie inside the declared outline: deepest point of a vessel inside it (um) and vessel length more than 3 um inside (mm), 8 eyes", "none inside the zone", {d: f"{pm(g(d))} um; {pm(gl(d))} mm" for d in DESIGNS}, note="in every network the zone measured on the graph is one vessel-free face: no capillary crosses it; the ring wanders about the declared outline")
bz = ("superficial (beds 0 and 1 with the drawn vessels)", "intermediate", "deep")
g = lambda d, b: eight(d, "fovea", "zones_by_bed", b, "largest_inscribed_circle_um")  # noqa: E731
T.auto("Largest circle that fits the zone of each bed, superficial / intermediate / deep (um), 8 eyes", "515 / 522 / 740 (Bonnin 2024, 10 eyes, SD 184 to 240); histology and the projection-resolved group describe one ring", [515, 522, 740], {d: [mean_of(g(d, b)) for b in bz] for d in DESIGNS}, {d: " / ".join(pm(g(d, b)) for b in bz) for d in DESIGNS})
g = lambda d: eight(d, "fovea", "terminal_ring", "share_by_bed", "superficial")  # noqa: E731
gl = lambda d: eight(d, "fovea", "terminal_ring", "lumen_um", "mean")  # noqa: E731
gd = lambda d: eight(d, "fovea", "terminal_ring", "depth_um", "mean")  # noqa: E731
T.add("The ring itself: share of its length labelled superficial; lumen (um); depth (um), 8 eyes", "one layer of capillaries at the edge; inner retina 68 ± 9 um thick there, the ring assumed in its middle (Chui 2014)", {d: f"{pm(g(d), 2)}; {pm(gl(d))}; {pm(gd(d))}" for d in DESIGNS})
# many eyes with the designers' generators
zm_cells = {}
zm_vals = {}
for d in DESIGNS:
    s = rep.data(f"zones_many_{d}").get("summary")
    if not s:
        zm_cells[d], zm_vals[d] = "not run", [None] * 4
        continue
    a, ac, ax = s["area_mm2"], s["acircularity"], s["axis_ratio"]
    ang = s["long_axis_deg"]
    zm_cells[d] = f"{s['with_a_closed_zone']} eyes: area {num(a['mean'])} ± {num(a['sd'], 2)}, median {num(a['median'])}, {num(a['min'], 2)} to {num(a['max'], 2)}; acircularity {num(ac['mean'])} ± {num(ac['sd'], 2)}; axis ratio {num(ax['mean'])} ± {num(ax['sd'], 2)}; long axis SD {num(ang['sd'])} deg, IQR {num(ang['iqr'])} deg"
    zm_vals[d] = [a["mean"], a["sd"], ax["mean"], ang["iqr"]]
T.auto(
    "Many eyes, made with the design's own generator without growing the eye, measured by the judge (mesh: designed outline; units: points of the terminal ring; growth: superficial plexus about the fovea)",
    "area 0.278 ± 0.101, median 0.270, 0.073 to 0.659; acircularity 1.13 to 1.19; axis ratio 1.19 ± 0.12; long axis SD 36.5 deg, IQR 47.6 deg (Linderman 2018)",
    [0.278, 0.101, 1.19, 47.6],
    zm_vals,
    zm_cells,
    note="nearest judged on area mean and SD, axis ratio and the IQR of the direction",
)

T.add(
    "What each designer reports for many eyes (claims, copied from the designs; not measured here)",
    "as above",
    {
        "mesh": "208 grown eyes: area 0.288 ± 0.103, median 0.276, 0.10 to 0.62; acircularity 1.18 ± 0.09 on an outline at 15 um (1.27 at 3 um); axis ratio 1.20 ± 0.12; long axis SD 38.2 deg, IQR 42.9 deg. Designed outline of 4,000 eyes: area 0.282 ± 0.100",
        "units": "1,000 eyes, terminal ring: area 0.267 ± 0.103, median 0.256, 0.046 to 0.648; acircularity 1.125 ± 0.039; axis ratio 1.161 ± 0.096; long axis SD 38.6 deg, IQR 46.0 deg",
        "growth": "220 eyes, not grown: area 0.277 ± 0.094, median 0.266, 0.100 to 0.637; acircularity 1.13 ± 0.10; axis ratio 1.17 ± 0.10; long axis SD 36.0 deg, IQR 39.5 deg",
    },
    note="the judge's row above reproduces the designed outline of 'mesh', the ring of 'units' and the plexus of 'growth'; the 208 grown eyes of 'mesh' were not repeated",
)

# ============================================================================== 5
T.head("5. Wiring (parafoveal ring 0.5 to 1.4 mm unless said; mean ± SD of 8 eyes)")
WF = "wiring_and_flow"
C = (WF, "connections_to_the_drawn_trees")
for kind, word in (("arteries", "leave the drawn arteries (feeding connections)"), ("veins", "join the drawn veins (draining connections)")):
    g = lambda d: eight(d, *C, kind, "parafoveal_ring", "connections_per_mm2")  # noqa: E731
    gp = lambda d: eight(d, *C, kind, "parafoveal_ring", "places_per_mm2 (distinct nodes of drawn vessels)")  # noqa: E731
    T.add(f"Vessels that {word}, per mm2 (and distinct places on the drawn vessels)", "no direct count; 11 pathways per mm2 (An 2020), 9 ± 3 in and 10 ± 3 out (Cabral 2022) are thin arterioles and venules with what hangs on them", {d: f"{pm(g(d))} ({pm(gp(d))})" for d in DESIGNS})
P = (WF, "pathways", "thinner_than_20um")
key_all = "pathways_per_mm2 (thin parts of the drawn trees, counted where they leave)"
for kind, target, tn in (("feeding", "11.6 (An 2020: 150 arterioles of the third order in 12.9 mm2); 9 ± 3 (Cabral 2022)", (9, 11.6)), ("draining", "11 (An 2020); 10 ± 3 (Cabral 2022)", (10, 11))):
    g = lambda d: eight(d, *P, kind, "parafoveal_ring", key_all)  # noqa: E731
    gc = lambda d: eight(d, *P, kind, "parafoveal_ring", "with_a_connection_per_mm2")  # noqa: E731
    T.auto(f"{kind.capitalize()} pathways per mm2: parts of the drawn trees thinner than 20 um where they leave a vessel of 20 um or more; of these, with at least one vessel of the design attached", target, [tn], {d: [mean_of(gc(d))] for d in DESIGNS}, {d: f"{pm(g(d))} (the node table, the same for all); attached {pm(gc(d))}" for d in DESIGNS}, note="nearest judged on those with something attached")
g = lambda d, k: eight(d, *C, "arteries", "parafoveal_ring", "share_first_bed_met", k)  # noqa: E731
gcount = lambda d: mean_of(eight(d, *C, "arteries", "parafoveal_ring", "connections_per_mm2")) or 0.0  # noqa: E731
T.auto(
    "First bed that a feeding connection meets: superficial : intermediate : deep (shares of the connections; then the same as connections per mm2)",
    "79 : 21 : 0 (An 2020, 150 arterioles; 78 : 22 in Cabral 2022)",
    [0.79, 0.21, 0.0],
    {d: [mean_of(g(d, k)) or 0.0 for k in ("superficial", "intermediate", "deep")] for d in DESIGNS},
    {d: " : ".join(num((mean_of(g(d, k)) or 0.0), 2) for k in ("superficial", "intermediate", "deep")) + "; " + " / ".join(num((mean_of(g(d, k)) or 0.0) * gcount(d), 3) for k in ("superficial", "intermediate", "deep")) + " per mm2" for d in DESIGNS},
)
sh = "share_of_those_with_a_connection"
g = lambda d, k: eight(d, *P, "feeding", "parafoveal_ring", sh, k)  # noqa: E731
kk = ("superficial (alone or with others)", "intermediate without superficial")
T.auto("The same per feeding pathway: reaches the superficial bed : only the intermediate bed", "79 : 21", [0.79, 0.21], {d: [mean_of(g(d, k)) or 0.0 for k in kk] for d in DESIGNS}, {d: " : ".join(num(mean_of(g(d, k)) or 0.0, 2) for k in kk) for d in DESIGNS})
S = (WF, "supply_of_the_deep_bed")
g1 = lambda d: eight(d, *S, "share_of_its_blood_that_appears_in_the_deep_bed_itself")  # noqa: E731
g2 = lambda d: eight(d, *S, "share_straight_from_a_drawn_vessel")  # noqa: E731
g3_ = lambda d: eight(d, *S, "share_from_the_superficial_bed_without_touching_the_intermediate")  # noqa: E731
T.auto(
    "Does anything feed the deep bed directly: share of its blood that appears in it at nodes no vessel feeds; of the blood that vessels bring, share straight from a drawn vessel; share from the superficial bed without touching the intermediate (3 mm and 4 mm macular fields)",
    "0; 0; 0: the deep bed is fed only from the intermediate bed (An 2020, Cabral 2022, Bonnin 2024; disputed by Nesper 2018)",
    [0.0, 0.0, 0.0],
    {d: [mean_of(g1(d)), mean_of(g2(d)), mean_of(g3_(d))] for d in DESIGNS},
    {d: f"{num(mean_of(g1(d)), 2)}; {num(mean_of(g2(d)), 2)}; {num(mean_of(g3_(d)), 2)}" for d in DESIGNS},
)
g1 = lambda d: eight(d, *S, "share_through_vessels_of_the_intermediate_bed")  # noqa: E731
g2 = lambda d: eight(d, *S, "share_past_a_branch_point_at_the_level_of_the_intermediate_bed_only")  # noqa: E731
T.add("How the blood that vessels bring reaches the deep bed: through vessels of the intermediate bed; through an arteriole that only branches at the level of that bed", "from the intermediate bed (the sources do not split the two)", {d: f"{num(mean_of(g1(d)), 2)}; {num(mean_of(g2(d)), 2)}" for d in DESIGNS})
for d_ in DESIGNS:
    pass
g = lambda d, f: one("m57", d, f, "supply_of_the_deep_bed", "share_straight_from_a_drawn_vessel")  # noqa: E731
gs_ = lambda d, f: one("m57", d, f, "supply_of_the_deep_bed", "share_from_the_superficial_bed_without_touching_the_intermediate")  # noqa: E731
T.add("The same where the intermediate bed ends (temporal-superior field, eye 2001): straight from a drawn vessel; from the superficial bed", "not known (beyond the intermediate bed the deep bed must be fed from above)", {d: f"{num(g(d, 'temporal_2001'), 2)}; {num(gs_(d, 'temporal_2001'), 2)}" for d in DESIGNS})
CV = (WF, "collecting_venules_of_the_deep_bed")
kcv = "collecting_venules_per_mm2 (leaves through a vessel labelled vein of 10 um or more)"
g = lambda d: eight(d, *CV, kcv, "parafoveal_ring")  # noqa: E731
T.auto("Collecting venules of the deep bed per mm2: places where blood of the deep bed leaves it through a vessel labelled vein of 10 um or more", "3 to 9 (3.5 in vivo: Cabral 2022; 9.1 by one reading of An 2020; 4.3 by another)", [(3.5, 4.3)], {d: [mean_of(g(d))] for d in DESIGNS}, {d: pm(g(d)) for d in DESIGNS})
g = lambda d: eight(d, *CV, "lumen_um_of_collecting_venules", "mean")  # noqa: E731
T.auto("Their lumen (um)", "18.8 ± 4.0 (An 2020, venules of the third order); 20.5 ± 2.5 on OCT (Cabral 2022)", [(18.8, 20.5)], {d: [mean_of(g(d))] for d in DESIGNS}, {d: pm(g(d)) for d in DESIGNS})
g1 = lambda d: eight(d, *CV, "vessels_of_the_deep_bed_that_meet_at_the_foot", "mean")  # noqa: E731
g2 = lambda d: eight(d, *CV, "deep_vessels_crossing_a_circle_of_50um_about_the_foot", "mean")  # noqa: E731
g3_ = lambda d: eight(d, *CV, "capillaries_gathered_by_the_venules_labelled_vein_that_run_to_the_foot", "mean")  # noqa: E731
T.add("How many capillaries converge on one: vessels of the deep bed that meet at its foot; that cross a circle of 50 um about it; capillaries gathered by the venules that run to it", "not measured in humans (vortices are described, not counted)", {d: f"{pm(g1(d))}; {pm(g2(d))}; {pm(g3_(d))}" for d in DESIGNS})
g = lambda d: eight(d, *CV, "share_leaving_through_vessels_under_10um")  # noqa: E731
T.add("Share of the blood of the deep bed that leaves it through vessels under 10 um (capillaries upward)", "no number", {d: pm(g(d), 2) for d in DESIGNS})
g = lambda d: eight(d, *P, "draining", "parafoveal_ring", "share_that_carries_blood_of_the_deep_bed")  # noqa: E731
T.auto("Draining pathways that carry blood of the deep bed (share of those with something attached)", "39 % (An 2020), 35 % (Cabral 2022)", [(0.35, 0.39)], {d: [mean_of(g(d))] for d in DESIGNS}, {d: pm(g(d), 2) for d in DESIGNS})
pat = ("S", "S+I", "S+I+D", "I+D", "I", "D", "S+D")
g = lambda d, k: eight(d, *P, "draining", "parafoveal_ring", "by_class", k)  # noqa: E731


def pattern_shares(d: str) -> list[float]:
    tot = {k: 0.0 for k in pat}
    for seed in EIGHT_EYES:
        cls = pick(rep.data("many").get(d, {}).get(str(seed), {}), *P, "draining", "parafoveal_ring", "by_class") or {}
        for k in pat:
            tot[k] += cls.get(k, 0)
    s = sum(tot.values())
    return [tot[k] / s if s else None for k in pat]


T.auto("Patterns of drainage, superficial alone / with intermediate / all three / intermediate and deep / intermediate alone / deep alone / superficial and deep (% of the pathways of 8 eyes pooled, by the bed the arriving blood ran through last)", "34 / 19 / 18 / 16 / 8 / 4 / 2 (An 2020); 32 / 30 / 13 / 21 / 3 / 1 / 0 (Cabral 2022)", [(32, 34), (19, 30), (13, 18), (16, 21), (3, 8), (1, 4), (0, 2)], {d: [None if v is None else 100 * v for v in pattern_shares(d)] for d in DESIGNS}, digits=2, note="a pathway counts for a bed if at least 5 % of the blood that arrives ran through that bed last; the sources count which beds' vessels join the venule, so the two are not the same thing")
DE = (WF, "dead_ends_and_components")
g1 = lambda d: eight(d, *DE, "blind_ends_of_vessels_not_drawn")  # noqa: E731
g2 = lambda d: eight(d, *DE, "share_of_tips_with_nothing_attached")  # noqa: E731
g3_ = lambda d: eight(d, *DE, "length_in_components_without_an_artery_or_without_a_vein_mm")  # noqa: E731
g4 = lambda d: eight(d, *DE, "isolated_nodes_in_table")  # noqa: E731
tot = lambda d, k: sum(eight_values(d, *DE, k))  # noqa: E731
T.auto(
    "Dead ends, 8 eyes: blind ends of vessels of the design (sum over the eyes); vessel length in parts of the network not joined to both an artery and a vein (mm, sum); share of the end nodes of drawn vessels at which nothing is attached (mean ± SD); nodes of the table that no vessel uses (mean)",
    "0; 0; 0; 0",
    [0.0, 0.0, 0.0],
    {d: [tot(d, "blind_ends_of_vessels_not_drawn"), tot(d, "length_in_components_without_an_artery_or_without_a_vein_mm"), mean_of(g2(d))] for d in DESIGNS},
    {d: f"{num(float(tot(d, 'blind_ends_of_vessels_not_drawn')))}; {num(tot(d, 'length_in_components_without_an_artery_or_without_a_vein_mm'), 2)}; {pm(g2(d), 2)}; {num(mean_of(g4(d)))}" for d in DESIGNS},
    note="the blind end of 'growth' is in eye 3, its island in eye 5; a vessel can hang on a twig before its end node, see the next row",
)
g = lambda d, f, k: one("bare_twigs", d, f, k, "share_bare")  # noqa: E731
fields3 = ("fovea3_2001", "fovea3_57", "fovea6_2001")
T.auto(
    "End twigs of the drawn trees (from the last branch point to the tip) on which nothing hangs anywhere: share of the arterial twigs, of the venous twigs (3 mm of eye 2001 ; 3 mm of eye 57 ; 6 mm of eye 2001)",
    "0: a venule that collects nothing and an arteriole that feeds nothing do not exist",
    [0.0] * 6,
    {d: [g(d, f, k) for k in ("arteries", "veins") for f in fields3] for d in DESIGNS},
    {d: "arteries " + " ; ".join(num(g(d, f, "arteries"), 2) for f in fields3) + "; veins " + " ; ".join(num(g(d, f, "veins"), 2) for f in fields3) for d in DESIGNS},
    note="every bare twig but two carries the flow that the network gives it",
)
BJ = (WF, "capillaries_between_junctions")
kj = "junctions_per_mm2_of_field (nodes where three or more vessels meet, not on drawn vessels)"
g1 = lambda d: eight(d, *BJ, kj)  # noqa: E731
g2 = lambda d: eight(d, *BJ, "share_of_junctions_with_four_or_more_vessels")  # noqa: E731
T.add("Junctions of the design's vessels per mm2 of field; share of them at which four or more vessels meet", "not measured (capillary junctions are drawn as three-way in the sources)", {d: f"{pm(g1(d))}; {pm(g2(d), 2)}" for d in DESIGNS}, "mesh (fewest four-way junctions)")
g1 = lambda d: eight(d, *BJ, "length_um_mean")  # noqa: E731
g2 = lambda d: eight(d, *BJ, "length_over_chord_mean")  # noqa: E731
T.auto("Capillary between two junctions: length (um); length over chord", "230 ± 128 um, 1.31 ± 0.40 (Neriyanuri 2023, 46 segments chosen for tracking: an upper guide); 35 to 50 um if every projected loop is closed by junctions", [(100, 230), 1.31], {d: [mean_of(g1(d)), mean_of(g2(d))] for d in DESIGNS}, {d: f"{pm(g1(d))}; {pm(g2(d))}" for d in DESIGNS})
WY = (WF, "way_from_the_last_vessel_wider_than_8um", "capillaries_of_8um_or_less_within_0.75mm_of_the_fovea")
g1 = lambda d: eight(d, *WY, "way_um_mean")  # noqa: E731
g2 = lambda d: eight(d, *WY, "junctions_passed_mean")  # noqa: E731
T.auto("Way of the blood from the last vessel wider than 8 um to a capillary within 0.75 mm of the fovea (um, mean by mixing along the flow); junctions passed", "447 um (178 to 817); 6 (1 to 9) (Neriyanuri 2023, 31 and 35 vessels of 3 subjects)", [447, 6], {d: [mean_of(g1(d)), mean_of(g2(d))] for d in DESIGNS}, {d: f"{pm(g1(d))}; {pm(g2(d))}" for d in DESIGNS})

# ============================================================================== 6
T.head("6. The capillary-free zone (superficial bed; fields outside 0.7 mm of the fovea; um from the wall)")
classes = ("15-20um", "20-30um", "30-45um", "45-70um", "70-400um")
kz = "zone_width_um (profile first reaches half of the plateau)"
for name, label in (("fovea6_2001", "eye 2001, 6 mm field"), ("fovea3_57", "eye 57, 3 mm field"), ("disc_57", "eye 57, disc field")):
    g = lambda d, c: one("m6", d, name, "profiles", f"arteries_{c}", kz)  # noqa: E731
    T.auto(f"Beside arteries of 15-20 / 20-30 / 30-45 / 45-70 / 70 um and more: distance from the wall at which the superficial capillary length per area reaches half of its plateau ({label})", "about 30 to 50 a side (histology, Balaratnasingam 2018); 36 to 39 (Tang 2021, by area); the same beside arteries of 60 to 130 um; 'not as pronounced' beside arterioles", [(30, 50)] * 5, {d: [g(d, c) for c in classes] for d in DESIGNS}, {d: " / ".join(num(g(d, c)) for c in classes) for d in DESIGNS})
    g = lambda d, c: one("m6", d, name, "summary", f"arteries_{c}", "wall_to_nearest_superficial_capillary_um_median")  # noqa: E731
    T.auto(f"Same vessels: median distance from the wall to the nearest superficial capillary, sampled every piece along the vessel on both sides ({label})", "50 to 59 lumen to nearest loop (AOSLO, 3 subjects); 67 ± 25 from flow edge to capillary centre (Arthur 2019)", [(50, 67)] * 5, {d: [g(d, c) for c in classes] for d in DESIGNS}, {d: " / ".join(num(g(d, c)) for c in classes) for d in DESIGNS})
# five eyes together: 2001 (6 mm), 57 (3 mm), 1 to 3 (4 mm)
FIVE = [("m6", "fovea6_2001"), ("m6", "fovea3_57"), ("m6b", "macula4_1"), ("m6b", "macula4_2"), ("m6b", "macula4_3")]


def five(d: str, c: str, *path) -> tuple[float, float, int] | None:
    v = [one(f, d, n, *[x.replace("CLASS", c) for x in path]) for f, n in FIVE]
    v = [float(x) for x in v if isinstance(x, (int, float))]
    return (float(np.mean(v)), float(np.std(v, ddof=1)) if len(v) > 1 else 0.0, len(v)) if v else None


if rep.data("m6b"):
    g = lambda d, c: five(d, c, "profiles", "arteries_CLASS", kz)  # noqa: E731
    T.auto("Five eyes together (2001, 57, 1, 2, 3): distance from the wall to half of the plateau beside arteries of 15-20 / 20-30 / 30-45 / 45-70 um, mean ± SD of the eyes that have such arteries", "about 30 to 50; 36 to 39", [(30, 50)] * 3, {d: [mean_of(g(d, c)) for c in classes[1:4]] for d in DESIGNS}, {d: " / ".join(pm(g(d, c)) + (f" (n {g(d, c)[2]})" if g(d, c) else "") for c in classes[:4]) for d in DESIGNS}, note="nearest judged on arteries of 20 um and more")
    g = lambda d, c: five(d, c, "summary", "arteries_CLASS", "mean")  # noqa: E731
    gsd = lambda d, c: five(d, c, "summary", "arteries_CLASS", "sd")  # noqa: E731
    T.auto("Five eyes together: mean distance from the wall to the nearest superficial capillary, sampled along the vessel on both sides, same classes; in brackets the SD over the sample points", "67.2, SD 25.3 over sample points, from the flow edge to the capillary centre on OCTA (Arthur 2019); 50 to 59 from lumen to nearest loop (AOSLO, 3 subjects)", [(50, 67)] * 3, {d: [mean_of(g(d, c)) for c in classes[1:4]] for d in DESIGNS}, {d: " / ".join(f"{pm(g(d, c))} ({num(mean_of(gsd(d, c)))})" for c in classes[:4]) for d in DESIGNS}, note="nearest judged on arteries of 20 um and more")
    g = lambda d, c: five(d, c, "profiles", "arteries_CLASS", "zone_width_um (missing length below the plateau out to 90 um, per side)")  # noqa: E731
    T.auto("Five eyes together: width of the zone by what is missing, the capillary length that lacks below the plateau out to 90 um, as a width a side, same classes", "36 to 39 a side from zone area over artery area (Tang 2021, 35 eyes), the same beside wider and narrower arteries", [(36, 39)] * 3, {d: [mean_of(g(d, c)) for c in classes[1:4]] for d in DESIGNS}, {d: " / ".join(pm(g(d, c)) for c in classes[:4]) for d in DESIGNS}, note="nearest judged on arteries of 20 um and more")
    g = lambda d, c: five(d, c, "profiles", "arteries_CLASS", "density_within_20um_of_the_wall_over_plateau")  # noqa: E731
    T.auto("Five eyes together: how empty the zone is, superficial capillary length per area within 20 um of the wall over the plateau, same classes", "a zone free of capillaries: near 0 beside arteries; 'not as pronounced' beside arterioles", [0.0] * 3, {d: [mean_of(g(d, c)) for c in classes[1:4]] for d in DESIGNS}, {d: " / ".join(pm(g(d, c), 2) for c in classes[:4]) for d in DESIGNS}, note="nearest judged on arteries of 20 um and more")
    g = lambda d, c: five(d, c, "profiles", "veins_CLASS", kz)  # noqa: E731
    T.auto("Five eyes together: distance to half of the plateau beside veins of 15-20 / 20-30 / 30-45 / 45-70 um", "none prominent (histology)", [0.0] * 4, {d: [mean_of(g(d, c)) for c in classes[:4]] for d in DESIGNS}, {d: " / ".join(pm(g(d, c)) for c in classes[:4]) for d in DESIGNS})
vclasses = ("12-15um", "20-30um", "30-45um", "45-70um", "70-400um")
g = lambda d, c: one("m6", d, "fovea6_2001", "profiles", f"veins_{c}", kz)  # noqa: E731
gm = lambda d, c: one("m6", d, "fovea6_2001", "summary", f"veins_{c}", "wall_to_nearest_superficial_capillary_um_median")  # noqa: E731
T.auto("Beside veins of 12-15 / 20-30 / 30-45 / 45-70 / 70 um and more (eye 2001): distance to half of the plateau; in brackets the median distance to the nearest capillary", "none prominent (histology); 42.7 ± 14.4 by the measure of Arthur 2019", [0.0] * 5, {d: [g(d, c) for c in vclasses] for d in DESIGNS}, {d: " / ".join(f"{num(g(d, c))} ({num(gm(d, c))})" for c in vclasses) for d in DESIGNS})
gi = lambda d, c: one("m6", d, "fovea6_2001", "profiles", f"arteries_{c}", "intermediate_bed_under_and_within_15um_over_its_plateau")  # noqa: E731
gd_ = lambda d, c: one("m6", d, "fovea6_2001", "profiles", f"arteries_{c}", "deep_bed_under_and_within_15um_over_its_plateau")  # noqa: E731
T.auto("Intermediate and deep beds under arteries of 30-45 um and of 45-70 um: their length per area under the vessel and within 15 um of it over their plateau (eye 2001)", "present under arteries in all cases (Balaratnasingam 2018): about 1", [1.0, 1.0, 1.0, 1.0], {d: [gi(d, "30-45um"), gd_(d, "30-45um"), gi(d, "45-70um"), gd_(d, "45-70um")] for d in DESIGNS}, {d: f"intermediate {num(gi(d, '30-45um'), 2)}, deep {num(gd_(d, '30-45um'), 2)}; intermediate {num(gi(d, '45-70um'), 2)}, deep {num(gd_(d, '45-70um'), 2)}" for d in DESIGNS})

# ============================================================================== 7
T.head("7. Flow (all three designs solve it; capillaries by calibre, one value per vessel between junctions; mean ± SD of 8 eyes)")
CN = (WF, "conservation_at_nodes")
g1 = lambda d: eight(d, *CN, "junctions_and_bends_off_the_drawn_vessels", "share_out_of_balance_by_more_than_1_percent")  # noqa: E731
g2 = lambda d: eight(d, WF, "where_blood_enters_and_leaves_the_vessels_that_are_not_drawn", "share_appearing_at_nodes_off_the_drawn_vessels")  # noqa: E731
g3_ = lambda d: eight(d, WF, "where_blood_enters_and_leaves_the_vessels_that_are_not_drawn", "such_places_per_mm2")  # noqa: E731
T.auto("Conservation inside the beds: share of the nodes off the drawn vessels out of balance by more than 1 %; share of the blood of the beds that appears at such nodes; such places per mm2", "0; 0; 0", [0.0, 0.0, 0.0], {d: [mean_of(g1(d)), mean_of(g2(d)), mean_of(g3_(d))] for d in DESIGNS}, {d: f"{num(mean_of(g1(d)), 2)}; {pm(g2(d), 2)}; {pm(g3_(d))}" for d in DESIGNS})
g1 = lambda d: eight(d, *CN, "nodes_where_a_vessel_leaves_a_drawn_vessel", "share_out_of_balance_by_more_than_1_percent")  # noqa: E731
g2 = lambda d: eight(d, *CN, "nodes_of_drawn_vessels_alone", "share_out_of_balance_by_more_than_1_percent")  # noqa: E731
T.auto("Conservation where the beds meet the trees: share of the nodes at which a vessel leaves a drawn vessel that are out of balance by more than 1 %; the same for nodes of drawn vessels with nothing attached", "0; 0 (the node table itself loses flow to the tissue along its vessels)", [0.0, 0.0], {d: [mean_of(g1(d)), mean_of(g2(d))] for d in DESIGNS}, {d: f"{pm(g1(d), 2)}; {pm(g2(d), 2)}" for d in DESIGNS})
CF = (WF, "capillary_flow", "capillaries_all_beds")
CN75 = (WF, "capillary_flow", "capillaries_within_0.75mm_of_the_fovea")
g1 = lambda d: eight(d, *CN75, "flow_pl_s_mean")  # noqa: E731
g2 = lambda d: eight(d, *CN75, "flow_pl_s_median")  # noqa: E731
g3_ = lambda d: eight(d, *CF, "flow_pl_s_mean")  # noqa: E731
T.auto("Flow per capillary within 0.75 mm of the fovea, mean (median), pL/s; in the whole field, mean", "19.9 (Ding 2026, 238 segments within 2.5 deg; red-cell speed times the area of the cell column)", [19.9], {d: [mean_of(g1(d))] for d in DESIGNS}, {d: f"{pm(g1(d))} ({pm(g2(d))}); {pm(g3_(d))}" for d in DESIGNS})
g1 = lambda d: eight(d, *CN75, "speed_mm_s_mean_over_vessels")  # noqa: E731
g2 = lambda d: eight(d, *CN75, "red_cell_speed_with_a_cell_free_layer_of_0p9um_mm_s_mean")  # noqa: E731
T.auto("Speed within 0.75 mm of the fovea: mean over the lumen; of the red cells if they fill the lumen less a cell-free layer of 0.9 um (mm/s)", "red cells 1.18 to 1.49 (four adaptive-optics studies); over a lumen of 6.5 um that is about 0.6 to 0.75", [(0.6, 0.75), (1.18, 1.49)], {d: [mean_of(g1(d)), mean_of(g2(d))] for d in DESIGNS}, {d: f"{pm(g1(d))}; {pm(g2(d))}" for d in DESIGNS})
g1 = lambda d: eight(d, *CN75, "sd_over_mean_of_speed")  # noqa: E731
g2 = lambda d: eight(d, *CF, "sd_over_mean_of_speed")  # noqa: E731
T.auto("Spread of speed over a network, SD over mean: within 0.75 mm; whole field", "0.50 ± 0.056 (Bedggood and Metha 2012)", [0.50, 0.50], {d: [mean_of(g1(d)), mean_of(g2(d))] for d in DESIGNS}, {d: f"{pm(g1(d))}; {pm(g2(d))}" for d in DESIGNS})
g1 = lambda d: eight(d, *CF, "share_of_length_with_that_red_cell_speed_under_0p05_mm_s")  # noqa: E731
g2 = lambda d: eight(d, *CF, "share_of_length_slower_than_mm_s", "0.1")  # noqa: E731
T.auto("Capillaries nearly without flow: share of capillary length with a red-cell speed under 0.05 mm/s; with a mean speed under 0.1 mm/s", "about 2 % of capillary-like tubes pass no red cell (Ding 2026, a lower bound)", [0.02], {d: [mean_of(g1(d))] for d in DESIGNS}, {d: f"{pm(g1(d), 2)}; {pm(g2(d), 2)}" for d in DESIGNS})
g = lambda d: eight(d, WF, "capillary_flow", "speed_deep_over_superficial_and_intermediate", "mean_over_vessels")  # noqa: E731
sr = lambda d, k: one("speed_ratio", d, k, "mean")  # noqa: E731
T.auto(
    "Speed in the deep bed over that in the superficial and intermediate beds: mean over vessels between junctions (capillaries by calibre); in brackets by length with capillaries by label, by calibre under 10 um, under 8 um",
    "about 0.7 in each of 4 subjects (Hwang 2023)",
    [0.7, 0.7],
    {d: [mean_of(g(d)), sr(d, "by_label_kind_3")] for d in DESIGNS},
    {d: f"{pm(g(d), 2)} ({sr(d, 'by_label_kind_3'):.2f}, {sr(d, 'by_calibre_under_10um'):.2f}, {sr(d, 'by_calibre_under_8um'):.2f})" for d in DESIGNS},
)
PR = (WF, "pressure")
g = lambda d: eight(d, *PR, "drop_over_the_beds_mmhg")  # noqa: E731
ga = lambda d: eight(d, *PR, "at_the_places_where_blood_leaves_the_arteries_mmhg (flow-weighted)")  # noqa: E731
gv = lambda d: eight(d, *PR, "at_the_places_where_blood_enters_the_veins_mmhg (flow-weighted)")  # noqa: E731
gsh = lambda d: eight(d, *PR, "capillary_nodes_with_a_pressure_share")  # noqa: E731
T.auto("Pressure drop over the beds, from where blood leaves the drawn arteries to where it joins the drawn veins, flow-weighted (mmHg); the two pressures; share of capillary nodes that carry a pressure", "no measurement in man; of the order of 5 to 15 (the research note)", [(5, 15)], {d: [mean_of(g(d))] for d in DESIGNS}, {d: f"{pm(g(d))}; {num(mean_of(ga(d)))} and {num(mean_of(gv(d)))}; {num(mean_of(gsh(d)), 2)}" for d in DESIGNS})
DR = (WF, "direction")
g1 = lambda d: eight(d, *PR, "share_that_run_against_the_pressures_given")  # noqa: E731
g2 = lambda d: eight(d, *DR, "their_share_of_connections_on_arteries")  # noqa: E731
g3_ = lambda d: eight(d, *DR, "their_share_of_connections_on_veins")  # noqa: E731
g4 = lambda d: eight(d, WF, "where_blood_enters_and_leaves_the_vessels_that_are_not_drawn", "share_entering_at_drawn_veins")  # noqa: E731
T.auto("Direction, arteries to veins: share of vessels that run against the pressures of their own nodes; share of the connections on arteries that take blood out of the beds; share of the connections on veins that give blood to the beds; share of the blood of the beds that comes from a drawn vein", "0; 0; 0; 0", [0.0, 0.0, 0.0, 0.0], {d: [mean_of(g1(d)), mean_of(g2(d)), mean_of(g3_(d)), mean_of(g4(d))] for d in DESIGNS}, {d: f"{num(mean_of(g1(d)), 2)}; {pm(g2(d), 2)}; {pm(g3_(d), 2)}; {num(mean_of(g4(d)), 2)}" for d in DESIGNS})
g = lambda d, k: f"{num(one('tree_flow', d, 'fovea3_2001', k, 'share_of_length_with_blood_running_the_right_way'), 3)} ; {num(one('tree_flow', d, 'fovea3_57', k, 'share_of_length_with_blood_running_the_right_way'), 3)}"  # noqa: E731
gv_ = lambda d: [one("tree_flow", d, "fovea3_2001", "veins", "share_of_length_with_blood_running_the_right_way"), one("tree_flow", d, "fovea3_57", "veins", "share_of_length_with_blood_running_the_right_way")]  # noqa: E731
T.auto("Flows given to the drawn vessels: share of the length of drawn veins on which blood runs toward the disc (eye 2001 ; eye 57); arteries away from it", "1; 1", [1.0, 1.0], {d: gv_(d) for d in DESIGNS}, {d: f"veins {g(d, 'veins')}; arteries {g(d, 'arteries')}" for d in DESIGNS})
g = lambda d: one("cycles", d, "fovea3_2001", "closed_circuits")  # noqa: E731
gq = lambda d: one("cycles", d, "fovea3_2001", "vessel_length_on_closed_circuits_mm")  # noqa: E731
if rep.data("cycles"):
    T.auto("Closed circuits of flow when the flows of the drawn vessels are taken with those of the beds (eye 2001, 3 mm): number; vessel length on them (mm)", "0", [0.0], {d: [g(d)] for d in DESIGNS}, {d: f"{num(g(d))}; {num(gq(d))}" for d in DESIGNS})
DV = (WF, "division_of_flow_where_one_vessel_feeds_two")
g1 = lambda d: eight(d, *DV, "larger_over_smaller_median")  # noqa: E731
g2 = lambda d: eight(d, *DV, "larger_over_smaller_mean_of_those_under_20")  # noqa: E731
T.auto("Division of flow where one capillary feeds two, larger over smaller: median; mean of those under 20", "mean 2.13 ± 1.13, range 1.06 to 5.55 (Ding 2025, 32 junctions)", [2.13], {d: [mean_of(g1(d))] for d in DESIGNS}, {d: f"{pm(g1(d))}; {pm(g2(d))}" for d in DESIGNS}, note="nearest judged on the median")
g = lambda d, k: f"{num(one('tree_flow', d, 'fovea3_2001', k, 'median'))} ; {num(one('tree_flow', d, 'fovea3_57', k, 'median'))}"  # noqa: E731
gn = lambda d: [one("tree_flow", d, "fovea3_2001", "speed_mm_s_in_drawn_arteries_20-40um", "median"), one("tree_flow", d, "fovea3_57", "speed_mm_s_in_drawn_arteries_20-40um", "median")]  # noqa: E731
T.auto("Speed in the drawn arterioles of 20 to 40 um, median (mm/s; eye 2001 ; eye 57)", "8.9 in one arteriole of 28 um (Zhong 2008)", [8.9, 8.9], {d: gn(d) for d in DESIGNS}, {d: g(d, "speed_mm_s_in_drawn_arteries_20-40um") for d in DESIGNS}, note="calibres and tree flows come from the node table; the scale of flow is the design's")
g = lambda d: eight(d, *DR, "arterial_inflow_ul_min_per_mm2")  # noqa: E731
gv2 = lambda d: eight(d, *DR, "venous_outflow_ul_min_per_mm2")  # noqa: E731
T.add("Blood that leaves the drawn arteries into the beds; that joins the drawn veins (uL/min per mm2 of field)", "no measurement (33 to 49 uL/min for the whole retina)", {d: f"{pm(g(d))}; {pm(gv2(d))}" for d in DESIGNS})

# ============================================================================== 8
T.head("8. The trees in the 3 x 3 mm field at the fovea")
SB = rep.data("m8b").get("summary_of_8_eyes", {})
sb = lambda k: f"{num(SB[k]['mean'])} ± {num(SB[k]['sd'], 2)} ({num(SB[k]['min'])} to {num(SB[k]['max'])})" if k in SB else "n/a"  # noqa: E731
same = lambda text: {d: text for d in DESIGNS}  # noqa: E731
T.add("Node table, 8 eyes (the same in all three designs): crossings of an artery and a vein in projection, all; thinner vessel of 12 um or more; 15 um or more; 20 um or more", "17.2 ± 8.4 marked per image, median 16, 4 to 37 (ROSE-O, 39 images)", same(f"{sb('crossings')}; {sb('crossings_thinner_at_least_12um')}; {sb('crossings_thinner_at_least_15um')}; {sb('crossings_thinner_at_least_20um')}"), "equal (inherited)")
AV = ("artery_vein_crossings", "all_vessels_labelled_artery_or_vein")
g = lambda d, f, k: one("m8", d, f, *AV, "thinner_vessel_at_least_um", k)  # noqa: E731
ga = lambda d, f: one("m8", d, f, *AV, "crossings")  # noqa: E731
T.auto("With the design's own arterioles and venules (every vessel labelled artery or vein): crossings in all / thinner vessel of 10 / 12 / 15 um or more; eye 2001 then eye 57", "17.2 ± 8.4", [17.2, 17.2], {d: [g(d, "fovea3_2001", "12"), g(d, "fovea3_57", "12")] for d in DESIGNS}, {d: f"{num(ga(d, 'fovea3_2001'))} / {num(g(d, 'fovea3_2001', '10'))} / {num(g(d, 'fovea3_2001', '12'))} / {num(g(d, 'fovea3_2001', '15'))}; {num(ga(d, 'fovea3_57'))} / {num(g(d, 'fovea3_57', '10'))} / {num(g(d, 'fovea3_57', '12'))} / {num(g(d, 'fovea3_57', '15'))}" for d in DESIGNS}, note="nearest judged at 12 um, about the thinnest vessel a 3 mm scan shows as a vessel; node table of these two eyes: 72 / 72 / 56 / 30 and 68 / 59 / 30 / 15")
T.add("Node table, 8 eyes: bifurcations, all; widest branch of 15 um or more; 20 um or more; every branch of 15 um or more", "80.5 ± 18.5 marked per image (ROSE-O; nine in ten marks on a vessel drawn 3 pixels wide or more, six in ten with a branch drawn 1 or 2 pixels wide)", same(f"{sb('bifurcations_all')}; {sb('bifurcations_widest_at_least_15um')}; {sb('bifurcations_widest_at_least_20um')}; {sb('bifurcations_every_branch_at_least_15um')}"), "equal (inherited)")
BF = ("bifurcations", "all_vessels_labelled_artery_or_vein")
g = lambda d, f, k: one("m8", d, f, *BF, k)  # noqa: E731
k1, k2, k3 = "widest_at_least_20um_every_branch_at_least_0um", "widest_at_least_20um_every_branch_at_least_10um", "widest_at_least_15um_every_branch_at_least_10um"
T.auto("With the design's own arterioles and venules: nodes where three or more vessels labelled artery or vein meet, widest of 20 um or more / and every branch of 10 um or more / widest of 15 um or more and every branch of 10 um or more; eye 2001 then eye 57", "80.5 ± 18.5", [80.5, 80.5], {d: [g(d, "fovea3_2001", k2), g(d, "fovea3_57", k2)] for d in DESIGNS}, {d: f"{num(g(d, 'fovea3_2001', k1))} / {num(g(d, 'fovea3_2001', k2))} / {num(g(d, 'fovea3_2001', k3))}; {num(g(d, 'fovea3_57', k1))} / {num(g(d, 'fovea3_57', k2))} / {num(g(d, 'fovea3_57', k3))}" for d in DESIGNS}, note="nearest judged on the middle number; node table of these eyes: 98 / 98 / 102 and 71 / 63 / 69")
T.add("Node table, 8 eyes: arterioles and venules that cross a circle of 1.2 mm about the fovea, all; of 15 um or more; of 20 um or more", "about 9 pairs (Yu 2010, histology); about 7 pairs per 3 x 3 mm scan (Bonnin 2015)", same(f"arteries {sb('arteries_crossing_1.2mm')}, veins {sb('veins_crossing_1.2mm')}; {sb('arteries_crossing_1.2mm_at_least_15um')}, {sb('veins_crossing_1.2mm_at_least_15um')}; {sb('arteries_crossing_1.2mm_at_least_20um')}, {sb('veins_crossing_1.2mm_at_least_20um')}"), "equal (inherited)")
T.add("Node table, 8 eyes: the same for a circle of 0.6 mm, all; of 15 um or more", "no count at this radius (about 2.9 arterioles feed the terminal ring: Yu 2010)", same(f"arteries {sb('arteries_crossing_0.6mm')}, veins {sb('veins_crossing_0.6mm')}; {sb('arteries_crossing_0.6mm_at_least_15um')}, {sb('veins_crossing_0.6mm_at_least_15um')}"), "equal (inherited)")
CC = ("crossing_circles_about_the_fovea", "all_vessels_of_10um_or_more_whatever_the_label")
g = lambda d, f, r, k: one("m8", d, f, *CC, r, k)  # noqa: E731
T.auto("With the design's own vessels: vessels of 10 um or more of any label that cross the circle of 1.2 mm (and of 0.6 mm), connecting vessels left out; eye 2001 then eye 57", "about 18 (9 pairs) at 1.2 mm", [18, 18], {d: [g(d, "fovea3_2001", "radius_1.2mm", "at_least_10um"), g(d, "fovea3_57", "radius_1.2mm", "at_least_10um")] for d in DESIGNS}, {d: f"{num(g(d, 'fovea3_2001', 'radius_1.2mm', 'at_least_10um'))} ({num(g(d, 'fovea3_2001', 'radius_0.6mm', 'at_least_10um'))}); {num(g(d, 'fovea3_57', 'radius_1.2mm', 'at_least_10um'))} ({num(g(d, 'fovea3_57', 'radius_0.6mm', 'at_least_10um'))})" for d in DESIGNS}, note="node table of these eyes: 41 (16) and 43 (11)")
g = lambda d, f, k: one("collisions", d, f, "drawn_artery_against_drawn_vein", k)  # noqa: E731
T.auto("Where a drawn artery and a drawn vein cross: pairs whose lumens run through each other in space, of all pairs (3 mm field of eye 2001; 6 mm field)", "0 (the lumen stays round at a crossing: Tomita 2023)", [0.0, 0.0], {d: [g(d, "fovea3_2001", "share"), g(d, "fovea6_2001", "share")] for d in DESIGNS}, {d: f"{num(g(d, 'fovea3_2001', 'lumens_run_through_each_other'))} of {num(g(d, 'fovea3_2001', 'segment_pairs_that_cross_in_projection'))}; {num(g(d, 'fovea6_2001', 'lumens_run_through_each_other'))} of {num(g(d, 'fovea6_2001', 'segment_pairs_that_cross_in_projection'))}" for d in DESIGNS})
T.auto("Artery on top at a crossing (share of pairs; 6 mm field of eye 2001, temporal of the disc; disc field of eye 57)", "74 % temporal, 60 % nasal, about 70 % of all (Feist 1992)", [0.74, 0.70], {d: [g(d, "fovea6_2001", "artery_on_top_share"), g(d, "disc_57", "artery_on_top_share")] for d in DESIGNS}, digits=2)

# ============================================================================== 9
T.head("9. Two networks of one eye where their fields overlap (3 mm against 6 mm at the fovea, eye 2001; in brackets 3 mm against 4 mm, eye 57)")
M9 = "ends_within_1nm"


def nine(d: str, *path) -> str:
    a = one("m9", d, M9, *path)
    b = one("m9b", d, M9, *path)
    return f"{num(a, 4)} ({num(b, 4)})"


g = lambda d: one("m9", d, M9, "share_of_length_with_a_counterpart")  # noqa: E731
T.auto("Share of the vessel length of the 3 mm network that has the same piece in the larger one (both ends within 1 nm, depth included); pieces of the 3 mm network without one", "1 (the same capillaries)", [1.0], {d: [g(d)] for d in DESIGNS}, {d: f"{nine(d, 'share_of_length_with_a_counterpart')}; {num(one('m9', d, M9, 'segments_in_field') - one('m9', d, M9, 'with_a_counterpart')) if one('m9', d, M9, 'segments_in_field') is not None else 'n/a'} of {num(one('m9', d, M9, 'segments_in_field'))}" for d in DESIGNS})
T.rows[-1]["nearest"] = "mesh and growth (every piece); units misses 15 to 18 pieces"
g = lambda d: one("m9", d, M9, "of_those_with_a_counterpart", "share_with_a_lumen_within_1_percent")  # noqa: E731
T.auto("Of these, share with the same lumen to 1e-9; within 1 %; more than 10 % off", "1; 1; 0", [1.0], {d: [g(d)] for d in DESIGNS}, {d: f"{nine(d, 'of_those_with_a_counterpart', 'share_with_the_same_lumen (to 1e-9)')}; {nine(d, 'of_those_with_a_counterpart', 'share_with_a_lumen_within_1_percent')}; {nine(d, 'of_those_with_a_counterpart', 'share_with_a_lumen_more_than_10_percent_off')}" for d in DESIGNS})
F9 = ("flow_of_vessels_not_drawn", "whole_3mm_field")
g = lambda d: one("m9", d, M9, *F9, "share_more_than_10_percent_off")  # noqa: E731
T.auto("Flow of the same vessel in the two networks: median relative difference; share of length more than 10 % off; share running the other way", "0; 0; 0 (not required of a design, but labels of flow should not depend on the field)", [0.0], {d: [g(d)] for d in DESIGNS}, {d: f"{nine(d, *F9, 'relative_difference_median')}; {nine(d, *F9, 'share_more_than_10_percent_off')}; {nine(d, *F9, 'share_running_the_other_way')}" for d in DESIGNS})
g = lambda d: one("m9", d, M9, "of_those_with_a_counterpart", "share_with_the_same_kind")  # noqa: E731
T.auto("Share with the same label of kind (artery, vein, capillary)", "1", [1.0], {d: [g(d)] for d in DESIGNS}, {d: nine(d, "of_those_with_a_counterpart", "share_with_the_same_kind") for d in DESIGNS})

# ============================================================================== 10
T.head("10. Lumens in space (not asked for, measured because depth is the new thing)")
for name, label in (("fovea6_2001", "6 mm field at the fovea, eye 2001"), ("temporal_2001", "temporal-superior field, eye 2001"), ("disc_57", "disc field, eye 57")):
    g = lambda d, k: one("collisions", d, name, "vessels_not_drawn_inside_a_drawn_lumen", k)  # noqa: E731
    T.auto(f"Vessels of the design that run inside the lumen of a drawn vessel, the stretch where one leaves a drawn vessel not counted ({label}): length (mm); per mm of drawn vessel of 40 um or more; deepest inside (um)", "0", [0.0], {d: [g(d, "per_mm2_of_field")] for d in DESIGNS}, {d: f"{num(g(d, 'length_mm'))}; {num(g(d, 'length_inside_lumens_of_40um_or_more_per_mm_of_them'), 2)}; {num(g(d, 'deepest_inside_um'))}" for d in DESIGNS})
    g = lambda d, k: one("collisions", d, name, "above_and_below", k)  # noqa: E731
    T.auto(f"Drawn vessels whose wall reaches below the inner retina of the design's layer model: share of drawn length; deepest (um below the outer plexiform layer); least cover of a lumen under the inner limiting membrane (um) ({label})", "0 (large vessels lie in the superficial layers: An 2020)", [0.0], {d: [g(d, "share_of_drawn_length_with_the_wall_below")] for d in DESIGNS}, {d: f"{num(g(d, 'share_of_drawn_length_with_the_wall_below'), 2)}; {num(g(d, 'deepest_wall_below_the_inner_retina_um'))}; {num(g(d, 'least_cover_of_a_lumen_um'))}" for d in DESIGNS})

(WORK / "anatomy_table.md").write_text(T.markdown())
(WORK / "anatomy_rows.json").write_text(json.dumps(T.rows, indent=1, default=lambda o: None if o is None else float(o)) + "\n")
print(len(T.rows), "rows written")
wins: dict[str, int] = {d: 0 for d in DESIGNS}
for r in T.rows:
    for d in DESIGNS:
        if r["nearest"] == d:
            wins[d] += 1
print("rows in which one design alone is nearest:", wins)
