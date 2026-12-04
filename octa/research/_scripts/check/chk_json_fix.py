"""Correct code_measurements.json in place where the check found it wrong, keep what it
held before under "checked" -> "as_received", and add what the check measured.

Run once, after chk_measure.py (seeds 2001 to 2014), chk_exact_extras.py and
chk_more_eyes.py. The file as it was received is out/code_measurements.as_received.json.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TARGET = HERE.parent.parent / "code_measurements.json"
RECEIVED = HERE / "out" / "code_measurements.as_received.json"
AUTHOR = HERE.parent / "cache"
FIELDS = ("fovea_3mm", "fovea_6mm", "disc_4p5mm", "temporal_superior_3mm")
SIX = list(range(2001, 2007))
TWELVE = list(range(2001, 2013))
DIRECTION = {0: "nasal", 45: "nasal-superior", 90: "superior", 135: "temporal-superior", 180: "temporal", 225: "temporal-inferior", 270: "inferior", 315: "nasal-inferior"}


def spread(values) -> dict:
    v = np.asarray(values, dtype=float)
    return {"mean": float(v.mean()), "sd": float(v.std(ddof=1)) if len(v) > 1 else 0.0, "min": float(v.min()), "max": float(v.max()), "n": int(len(v))}


def main() -> None:
    data = json.load(open(RECEIVED))
    if "checked" in data:
        raise SystemExit("the received copy is not the file as it was received")
    mine = {s: json.load(open(HERE / "out" / f"eye_{s}.json")) for s in range(2001, 2015)}
    extras = {int(s): v for s, v in json.load(open(HERE / "out" / "exact_extras.json")).items()}
    more = json.load(open(HERE / "out" / "more_eyes.json"))
    crossings = {s: json.load(open(AUTHOR / f"crossings_{s}.json")) for s in TWELVE}
    as_received: dict = {}
    corrections: list[dict] = []

    # 1. arterial length whose lumen overlaps a venous lumen: every vein, not the nearest centreline only
    for f in FIELDS:
        block = data["per_field"][f]["artery_vein_crossings"]
        share = [mine[s]["lumen_overlap_share_of_arterial_length"][f] for s in SIX]
        length = [crossings[s]["fields"][f]["artery_length_mm"] for s in SIX]
        as_received[f"per_field.{f}.artery_vein_crossings.share_of_artery_length_overlapping_a_vein"] = block["share_of_artery_length_overlapping_a_vein"]
        as_received[f"per_field.{f}.artery_vein_crossings.artery_length_overlapping_a_vein_mm"] = block["artery_length_overlapping_a_vein_mm"]
        block["share_of_artery_length_overlapping_a_vein"] = spread(share)
        block["artery_length_overlapping_a_vein_mm"] = spread([a * b for a, b in zip(share, length)])
    corrections.append({
        "where": "per_field.<field>.artery_vein_crossings.share_of_artery_length_overlapping_a_vein and artery_length_overlapping_a_vein_mm",
        "why": "The report tested every arterial point against the nearest venous centreline only; a wider vein whose centreline is farther away can still overlap. Now every vein is tested (checked against a brute-force count on seed 2001).",
        "effect": "disc field 18.6 % -> 20.0 % (17.2 to 24.7); the other fields change by 0.1 to 0.2 points",
    })

    # 2. low end of the distances from a terminal to the nearest vessel of the other system
    for f in FIELDS:
        for v in ("artery", "vein"):
            key = f"{v}_terminal_to_other_vessel_um"
            block = data["per_field"][f][key]
            for stat in ("min", "p10"):
                as_received[f"per_field.{f}.{key}.{stat}"] = block[stat]
                block[stat] = spread([extras[s]["fields"][f][key][stat] for s in SIX])
    corrections.append({
        "where": "per_field.<field>.{artery,vein}_terminal_to_other_vessel_um.min and .p10",
        "why": "These were the floor of the sampling (centreline points at the middles of 2 um pieces, so a terminal that lies on a vessel of the other system read 0.5 to 1 um). Now exact distances to the segments.",
        "effect": "min and p10 are 0 to 1e-7 um instead of 0.7 to 1.0 um; medians and higher percentiles are unchanged within 0.5 um",
    })

    # 3. the ray that does not come within 20 um of a vessel inside 1.5 mm
    for which, seeds in (("six", SIX), ("twelve", TWELVE)):
        block = data["avascular_zone"][which]["by_direction"]["nasal-inferior"]
        as_received[f"avascular_zone.{which}.by_direction.nasal-inferior.ray_first_within_20um_mm"] = block["ray_first_within_20um_mm"]
        block["ray_first_within_20um_mm"] = spread([mine[s]["faz"]["directions"]["315"]["ray_first_within_20um_mm"] for s in seeds])
    corrections.append({
        "where": "avascular_zone.{six,twelve}.by_direction.nasal-inferior.ray_first_within_20um_mm",
        "why": "In seed 2003 the nasal-inferior ray does not come within 20 um of a vessel inside the 1.5 mm of the profile; the value was missing and the mean was taken over the other eyes (n = 5 and 11). Followed further, the ray comes within 20 um at 1.60 mm.",
        "effect": "six eyes 0.55 (0.39 to 0.81) -> 0.72 (0.39 to 1.60) mm",
    })

    # 4. the 36 sectors of the twelve eyes: one twig tip of seed 2009
    block = data["avascular_zone"]["twelve"]
    key = "innermost_vessel_beyond_outline_um_by_10_degree_sector"
    as_received[f"avascular_zone.twelve.{key}"] = block[key]
    block[key] = {stat: spread([extras[s]["sectors"]["minus_planned_um"][stat] for s in TWELVE]) for stat in ("min", "p10", "median", "mean", "p90", "p99", "max")}
    for name, source in (("area_inside_innermost_vessels_mm2", "area_mm2"), ("equivalent_radius_of_that_area_mm", "equivalent_radius_mm")):
        as_received[f"avascular_zone.twelve.{name}"] = block[name]
        block[name] = spread([extras[s]["sectors"][source] for s in TWELVE])
    corrections.append({
        "where": "avascular_zone.twelve.innermost_vessel_beyond_outline_um_by_10_degree_sector, .area_inside_innermost_vessels_mm2, .equivalent_radius_of_that_area_mm",
        "why": "In seed 2009 a twig tip reaches less than 1 um into the sector of 30 to 40 degrees; points 2 um apart missed it and gave that sector 235 um instead of 62 um. Now from points 0.5 um apart, ends included, for all twelve eyes.",
        "effect": "median of the sectors, twelve eyes: 129 (77 to 241) -> 128 (72 to 240) um; area inside the innermost vessels 1.02 -> 1.01 mm^2",
    })

    # 5. notes on entries that are right for one eye only
    data["state"]["mesh_keys_note"] = (
        "The shapes are those of seed 2001. nbr, nlen and glen have as many columns as the largest number of "
        "neighbours of a site in the eye: 9, 10 or 11 in the eyes of seeds 2001 to 2014."
    )
    data["caveats"].append(
        "Added by the check: the six seeds are an unusual draw of a third trait as well. h_macula, the spacing of the tissue "
        "sites at the centre of the macula, is 0.1226 mm (0.1168 to 0.1280) in the six where eyes of the model have "
        "0.1180 +/- 0.0048 (0.9 % of runs of six consecutive seeds are as high). The numbers of the 3 x 3 mm field follow it "
        "(sites per mm^2 against h_macula: r = -0.91 over fourteen eyes): against 24 further eyes the six have 8 % fewer "
        "sites there, 3 % less vessel and gaps that are 6 to 7 % larger. See checked.average_eye."
    )

    # what the check measured in addition
    def of_more(field: str, key: str) -> list[float]:
        return [more[s][field][key] for s in sorted(more)]

    average: dict = {"about": "24 further eyes, seeds 3001 to 3024, default parameters, measured with the check's own code (exact distances); mean, sd, range", "seeds": sorted(int(s) for s in more), "traits": {}, "fields": {}}
    for trait in ("caliber", "faz_radius", "h_macula", "vein_to_artery"):
        average["traits"][trait] = spread([more[s]["eye"][trait] for s in sorted(more)])
    for name, key in (("nodes", "nodes"), ("vessel_length_mm", "length_mm"), ("thinnest_vessel_um", "thinnest_um"), ("tissue_sites", "sites"), ("steps", "steps"), ("fovea_to_nearest_vessel_um", "fovea_to_nearest_um"), ("planned_area_mm2", "faz_area_mm2"), ("shared_edges_left", "shared_edges_left")):
        average[name] = spread([more[s][key] for s in sorted(more)])
    for f in FIELDS:
        average["fields"][f] = {key: spread(of_more(f, key)) for key in more[sorted(more)[0]][f]}
    unseen = {}
    for s in (2013, 2014):
        m = mine[s]
        unseen[str(s)] = {
            "eye": m["eye"],
            "shared_edges_left": m["shared_edges_left"],
            "whole_eye": {k: m["whole_eye"][k] for k in ("nodes", "length_mm", "terminals_artery", "terminals_vein", "min_diameter_um", "max_diameter_um")},
            "artery_vein_crossings": m["crossings"]["whole_eye_proper"],
            "fields": {
                f: {
                    "terminals_artery": m["fields"][f]["terminals_artery"],
                    "terminals_vein": m["fields"][f]["terminals_vein"],
                    "artery_terminal_to_nearest_vein_terminal_um_median": m["fields"][f]["artery_terminal_to_other_terminal_um"]["median"],
                    "artery_terminal_to_nearest_vein_um_median": m["fields"][f]["artery_terminal_to_other_vessel_um"]["median"],
                    "tissue_to_nearest_vessel_um": {k: m["fields"][f]["distance_um"]["tissue"]["any"][k] for k in ("median", "p90", "p99", "max")},
                    "vessel_length_mm_per_mm2": {**{c: m["fields"][f]["length_mm_per_mm2"]["as_drawn"][c]["all"] for c in ("lt15", "15to30", "30to60", "gt60")}, "total": m["fields"][f]["length_mm_per_mm2"]["total"]["all"]},
                    "share_of_arterial_length_overlapping_a_vein": m["lumen_overlap_share_of_arterial_length"][f],
                }
                for f in FIELDS
            },
            "fovea_to_nearest_vessel_um": m["faz"]["fovea_to_nearest_um"]["any"],
            "innermost_vessel_beyond_outline_um_median_of_sectors": m["faz"]["sectors_10deg"]["innermost_vessel_beyond_outline_um"]["median"],
            "area_inside_innermost_vessels_mm2": m["faz"]["sectors_10deg"]["area_inside_innermost_vessels_mm2"],
        }
    tables = json.load(open(HERE / "out" / "tables.json"))
    data["checked"] = {
        "about": "Independent check of this file and of code_integration.md; see code_integration_checked.md. Entries listed under corrections were changed in place; what they held before is under as_received.",
        "eyes_recomputed": "seeds 2001 to 2012 (all twelve of the report) and the unseen seeds 2013 and 2014, grown again; the tables of the twelve are identical to the report's cached tables",
        "agreement": "567 quantities per eye compared with the note's per-eye records for the twelve eyes: 6,804 pairs, 6,759 within tolerance (1 um on distances, 0.005 on shares and densities, 0.1 % elsewhere). Of the 45 others, 16 are the corrections 1, 3 and 4 below; 18 are sums of two sampled distances that differ by 1 to 2 um, 6 areas that differ by 0.1 %, 2 distances that differ by 1.0 to 1.1 um, 3 shares of the disc field of seed 2004 in which the note's two scripts count 82 and 81 venous terminals. 1,380 numbers of the per-field tables of the note were compared with six-eye means computed here; apart from the overlap row they are reproduced.",
        "corrections": corrections,
        "as_received": as_received,
        "distance_bias_of_the_report": "Distances of the report are to points at the middles of 2 um pieces of centreline, so the last micrometre before a vessel tip is missing: every distance is 0 to 1.0 um too large (mean 0.13 um in the 3 mm field of seed 2001; 0.3 um between 100 and 200 um). The stated error bound of 1 um holds.",
        "share_of_arterial_length_overlapping_a_vein_whole_eye": spread([mine[s]["lumen_overlap_share_of_arterial_length"]["whole_eye"] for s in SIX]),
        "h_macula": {"six": spread([mine[s]["eye"]["h_macula"] for s in SIX]), "second_six": spread([mine[s]["eye"]["h_macula"] for s in range(2007, 2013)]), "seeds_1_to_4000": {"mean": 0.11799950144984289, "sd": 0.00483572366554811, "min": 0.108, "max": 0.128}, "share_of_runs_of_six_consecutive_seeds_with_a_mean_as_high": 0.009},
        "average_eye": average,
        "unseen_eyes": unseen,
        "fundus_drawing_residual_traced_seed_2001": {
            "about": "What is left of the difference when thin rows are added in layer 0 and the labeller's random rules are off (111 and 152 px): the cup rule draws two numbers per course (vnv/observation.py:1424-1426), and a thin row that hangs on a terminal continues the course of that twig (_courses, :1147-1167), which moves its stamps.",
            "with_the_cup_rule_off_as_well_07_h": {"all_rows": 103, "rows_that_hang_on_no_terminal": 0, "rows_that_hang_on_terminals": 103},
            "with_the_cup_rule_off_as_well_12_h": {"all_rows": 92, "rows_that_hang_on_no_terminal": 0, "rows_that_hang_on_terminals": 92},
        },
        "third_type_rows_cross_each_other": {"about": "The tests count crossings within types 1 and 2 only, so the stand-in as a third type counts 0; its rows cross each other in projection", "crossings_among_rows_of_type_3": tables["same_type_crossings"]["vtype3"]},
        "eye_keys_of_fourteen_eyes_distinct": True,
        "caliber_trait_moves_the_paths": {
            "about": "The note says that positions, lengths and centreline distances do not depend on the caliber trait. Flows, sites and trees do not; the paths do. The geometry of four eyes with the two caliber traits taken out (eye_caliber and eye_vein_to_artery set to their inverses), nodes at tissue sites matched by type and site.",
            "eyes": json.load(open(HERE / "out" / "caliber_dependence_sites.json")),
        },
        "shared_edges_left_in_118_eyes": {
            "about": "A side finding outside the note: eyes that keep a plexus edge shared by an arterial and a venous vessel. docs/model.md (4.7) says about one eye in a hundred and calls that a lower bound.",
            "eyes_grown": 118,
            "eyes_with_a_shared_edge": {"2014": 2, "3003": 1, "3013": 1, "4007": 1},
            "share": 4 / 118,
            "interval_95_percent": [0.0093, 0.0845],
            "all_on_the_nerve_head": True,
        },
        "figures": {
            "field_figures": "axes in mm as labelled; vessel widths measured in the image are 0.94 to 0.98 of the calibers of the table (one pixel is 3.2 or 6.4 um); the distance maps read back through the colour bar agree with exact distances with slope 0.998 to 1.002",
            "code_faz_radial_profiles_centre_panel": "positions and outlines to scale; vessels drawn 1.37 times as wide as their calibers (the caption does not claim calibers)",
            "code_template_quiver": "ellipse, disc, axes and strengths as stated",
        },
    }
    json.dump(data, open(TARGET, "w"), indent=1)
    print(f"wrote {TARGET} with {len(corrections)} corrections and {len(as_received)} entries kept as received")


if __name__ == "__main__":
    main()
