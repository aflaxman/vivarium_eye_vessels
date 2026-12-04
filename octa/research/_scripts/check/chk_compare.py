"""Compare my per-eye measurements (out/eye_<seed>.json) with the author's per-eye records
(../cache/*_<seed>.json). Prints every pair and flags those that differ by more than a
tolerance. python chk_compare.py SEED [SEED ...]"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
AUTHOR = HERE.parent / "cache"
FIELDS = ("fovea_3mm", "fovea_6mm", "disc_4p5mm", "temporal_superior_3mm")


def load(seed: int):
    mine = json.load(open(HERE / "out" / f"eye_{seed}.json"))
    theirs = {}
    for kind in ("fields", "state_measure", "faz", "crossings", "all_channels"):
        path = AUTHOR / f"{kind}_{seed}.json"
        theirs[kind] = json.load(open(path)) if path.exists() else None
    return mine, theirs


def pairs(seed: int):
    """(quantity, mine, theirs, kind) with kind 'count', 'um', 'rel'."""
    m, t = load(seed)
    rows = []
    tf, ts, tz, tc, ta = (t[k] for k in ("fields", "state_measure", "faz", "crossings", "all_channels"))
    if tf is None:
        return rows
    w, tw = m["whole_eye"], tf["whole_eye"]
    rows += [
        ("eye nodes", w["nodes"], tw["nodes"], "count"),
        ("eye length mm", w["length_mm"], tw["length_mm"], "rel"),
        ("eye terminals artery", w["terminals_artery"], tw["terminals_artery"], "count"),
        ("eye terminals vein", w["terminals_vein"], tw["terminals_vein"], "count"),
        ("eye thinnest um", w["min_diameter_um"], tw["min_diameter_um"], "rel"),
        ("eye widest um", w["max_diameter_um"], tw["max_diameter_um"], "rel"),
    ]
    for f in FIELDS:
        mf, tff = m["fields"][f], tf["fields"][f]
        for key in ("terminals_artery", "terminals_vein", "nodes_all", "branch_points_artery", "branch_points_vein"):
            rows.append((f"{f} {key}", mf[key], tff[key], "count"))
        for v in ("artery", "vein"):
            for q in ("other_terminal", "other_vessel", "own_terminal"):
                key = f"{v}_terminal_to_{q}_um"
                for stat in ("median", "p90", "max"):
                    rows.append((f"{f} {key} {stat}", mf[key][stat], tff[key][stat], "um"))
            rows.append((f"{f} terminal diameter {v} median", mf[f"terminal_diameter_um_{v}"]["median"], tff[f"terminal_diameter_um_{v}"]["median"], "rel"))
        md, td = mf["distance_um"]["tissue"], tff["distance_um_tissue"]
        for which in ("any", "artery", "vein", "artery_plus_vein"):
            for stat in ("median", "p90", "p99", "max"):
                rows.append((f"{f} tissue to {which} {stat}", md[which][stat], td[which][stat], "um"))
        for thr in ("25", "50", "75", "100", "150"):
            rows.append((f"{f} share farther than {thr} um", md["share_farther_than_um"][thr], td["share_farther_than_um"][thr], "share"))
        rows.append((f"{f} wall median", md["wall_of_nearest_centreline_median"], td["any_wall"]["median"], "um"))
        rows.append((f"{f} whole field p99", mf["distance_um"]["whole_field"]["any"]["p99"], tff["distance_um_field"]["any"]["p99"], "um"))
        rows.append((f"{f} whole field max", mf["distance_um"]["whole_field"]["any"]["max"], tff["distance_um_field"]["any"]["max"], "um"))
        ml, tl = mf["length_mm_per_mm2"], tff["length_mm_per_mm2"]
        for c in ("lt15", "15to30", "30to60", "gt60"):
            rows.append((f"{f} length {c}", ml["as_drawn"][c]["all"], tl[c]["all"], "density"))
            rows.append((f"{f} length {c} average calibers", ml["average_calibers"][c], tff["length_mm_per_mm2_average_calibers"][c], "density"))
        for who in ("all", "artery", "vein"):
            rows.append((f"{f} length total {who}", ml["total"][who], tl["total"][who], "density"))
        rows.append((f"{f} lumen share", ml["lumen_area_share"], tff["lumen_area_share"], "share"))
        if tc is not None:
            mc, tcf = m["crossings"]["fields"][f], tc["fields"][f]
            rows.append((f"{f} crossings", mc["crossings_proper"], tcf["crossings"], "count"))
            rows.append((f"{f} crossings thinner<15", mc["thinner_lt15"], tcf["crossings_thinner_lt15um"], "count"))
            rows.append((f"{f} crossings thinner 15-30", mc["thinner_15to30"], tcf["crossings_thinner_15to30um"], "count"))
            rows.append((f"{f} crossings both>=30", mc["both_ge30"], tcf["crossings_thinner_ge30um"], "count"))
            rows.append((f"{f} crossings both<15", mc["both_lt15"], tcf["crossings_both_lt15um"], "count"))
            rows.append((f"{f} arterial length overlapping a vein", m["lumen_overlap_share_of_arterial_length"][f], tcf["share_of_artery_length_overlapping_a_vein"], "share"))
        if ts is not None:
            ms, tsf = m["state"]["fields"][f], ts["fields"][f]
            rows += [
                (f"{f} sites", ms["sites"], tsf["sites"], "count"),
                (f"{f} sites per mm2 outside faz", ms["sites_per_mm2_outside_faz"], tsf["sites_per_mm2_outside_faz"], "rel"),
                (f"{f} lattice spacing um", ms["lattice_spacing_um"], tsf["equivalent_spacing_um"], "rel"),
                (f"{f} nearest site median um", ms["nearest_site_um_median"], tsf["nearest_site_um"]["median"], "rel"),
                (f"{f} mesh edges", ms["mesh_edges"], tsf["mesh_edges"], "count"),
                (f"{f} mesh edge median um", ms["mesh_edge_um"]["median"], tsf["mesh_edge_um"]["median"], "rel"),
                (f"{f} all edges mm/mm2", ms["all_edges_mm_per_mm2"], tsf["mesh_edge_length_mm_per_mm2"], "rel"),
                (f"{f} vessel edges mm/mm2", ms["vessel_edges_mm_per_mm2"], tsf["edge_occupancy"]["edges_with_a_vessel_mm_per_mm2"], "rel"),
                (f"{f} channel edges mm/mm2", ms["channel_edges_mm_per_mm2"], tsf["edge_occupancy"]["edges_with_any_channel_mm_per_mm2"], "rel"),
                (f"{f} share edges with channel", ms["share_of_edges_with_channel"], tsf["edge_occupancy"]["edges_with_any_channel_share"], "share"),
                (f"{f} share edges both systems", ms["share_of_edges_both_systems"], tsf["edge_occupancy"]["edges_with_artery_and_vein_channel_share"], "share"),
                (f"{f} sites on arterial vessel", ms["sites_on_drawn_artery_share"], tsf["site_share_arterial_vessel"], "share"),
                (f"{f} sites on venous vessel", ms["sites_on_drawn_vein_share"], tsf["site_share_venous_vessel"], "share"),
                (f"{f} sites on both", ms["sites_on_both_share"], tsf["site_share_both"], "share"),
                (f"{f} sites on neither", ms["sites_on_neither_share"], tsf["site_share_neither"], "share"),
                (f"{f} path median um", ms["arteriole_site_venule_path_um"]["median"], tsf["artery_to_vein_path_through_site_um"]["median"], "um"),
                (f"{f} path p90 um", ms["arteriole_site_venule_path_um"]["p90"], tsf["artery_to_vein_path_through_site_um"]["p90"], "um"),
                (f"{f} path max um", ms["arteriole_site_venule_path_um"]["max"], tsf["artery_to_vein_path_through_site_um"]["max"], "um"),
                (f"{f} straight median um", ms["feeding_to_draining_node_um"]["median"], tsf["feeding_node_to_draining_node_um"]["median"], "um"),
                (f"{f} straight p90 um", ms["feeding_to_draining_node_um"]["p90"], tsf["feeding_node_to_draining_node_um"]["p90"], "um"),
                (f"{f} feeder diameter artery median", ms["feeder_diameter_um_artery"]["median"], tsf["artery_feeder_diameter_um"]["median"], "rel"),
                (f"{f} feeder diameter vein p90", ms["feeder_diameter_um_vein"]["p90"], tsf["vein_feeder_diameter_um"]["p90"], "rel"),
            ]
            for v in ("artery", "vein"):
                rows.append((f"{f} {v} terminal on other vessel site", m["fields"][f][f"{v}_terminal_on_other_vessel_site_share"], tsf[f"{v}_terminal_on_other_vessel_site_share"], "share"))
                rows.append((f"{f} {v} terminal on other terminal site", m["fields"][f][f"{v}_terminal_on_other_terminal_site_share"], tsf[f"{v}_terminal_on_other_terminal_site_share"], "share"))
                for k in ("0", "1", "2"):
                    rows.append((f"{f} {v} terminal hops {k}", m["fields"][f][f"{v}_terminal_mesh_hops_to_other_vessel_share"][k], tsf[f"{v}_terminal_mesh_hops_to_other_vessel_share"][k], "share"))
                    rows.append((f"{f} channels to {v} {k}", ms[f"channels_to_{v}_share"][k], tsf[f"hops_to_{v}_vessel_share"][k], "share"))
        if ta is not None:
            ma, taf = m["all_channels"]["fields"][f], ta["fields"][f]
            rows += [
                (f"{f} q0 length", ma["length_mm_per_mm2"], taf["length_mm_per_mm2"], "density"),
                (f"{f} q0 length <15", ma["length_lt15_mm_per_mm2"], taf["length_mm_per_mm2_lt15um"], "density"),
                (f"{f} q0 terminals per mm2", ma["terminals_per_mm2"], taf["terminals_per_mm2"], "rel"),
                (f"{f} q0 tissue median", ma["tissue_any"]["median"], taf["distance_um_tissue_median"], "um"),
                (f"{f} q0 tissue p90", ma["tissue_any"]["p90"], taf["distance_um_tissue_p90"], "um"),
                (f"{f} q0 tissue p99", ma["tissue_any"]["p99"], taf["distance_um_tissue_p99"], "um"),
                (f"{f} q0 tissue max", ma["tissue_any"]["max"], taf["distance_um_tissue_max"], "um"),
                (f"{f} q0 share > 50 um", ma["share_farther_than_50um"], taf["share_farther_than_50um"], "share"),
            ]
    if tc is not None:
        rows.append(("eye crossings", m["crossings"]["whole_eye_proper"], tc["whole_eye_crossings"], "count"))
    if ts is not None:
        s = m["state"]
        rows += [
            ("sites", s["sites"], ts["n_sites"], "count"),
            ("sites in ellipse", s["sites_in_fine_ellipse"], ts["sites"]["imaged_ellipse"], "count"),
            ("sites on disc", s["sites_on_nerve_head"], ts["sites"]["on_disc"], "count"),
            ("mesh edges", s["mesh_edges"], ts["sites"]["mesh_edges"], "count"),
            ("total demand", s["total_demand_mm2"], ts["sites"]["total_demand_mm2"], "rel"),
            ("nodes at sites", s["nodes_at_sites"], ts["nodes_at_sites"], "count"),
            ("nodes inserted", s["nodes_inserted"], ts["nodes_inserted"], "count"),
        ]
        for v in ("artery", "vein"):
            c, tcv = s[f"channels_below_q_min_{v}"], ts["channels"][v]
            rows += [
                (f"sites drawn {v}", s[f"sites_drawn_{v}"], tcv["vessel_sites"], "count"),
                (f"channels below {v}", c["count"], tcv["sub_threshold_channels"], "count"),
                (f"channels below {v} length mm", c["length_mm"], tcv["sub_threshold_length_mm"], "rel"),
                (f"channels below {v} flow median", c["flow_mm2"]["median"], tcv["sub_threshold_flow_mm2"]["median"], "rel"),
                (f"channels below {v} flow min", c["flow_mm2"]["min"], tcv["sub_threshold_flow_mm2"]["min"], "rel"),
                (f"channels below {v} flow max", c["flow_mm2"]["max"], tcv["sub_threshold_flow_mm2"]["max"], "rel"),
                (f"channels below {v} caliber median", c["diameter_um_this_eye"]["median"], tcv["sub_threshold_caliber_law_um"]["median"], "rel"),
                (f"channels below {v} length median um", c["length_um"]["median"], tcv["sub_threshold_channel_length_um"]["median"], "rel"),
                (f"channels below {v} hang directly", c["hang_directly_on_vessel_share"], tcv["hops_to_vessel"]["1"] / tcv["sub_threshold_channels"], "share"),
                (f"channels below {v} behind one", c["behind_one_channel_share"], tcv["hops_to_vessel"]["2"] / tcv["sub_threshold_channels"], "share"),
            ]
        for c in ("lt15", "15to30", "30to60", "gt60"):
            for stat in ("median", "p90", "max"):
                rows.append((f"displacement {c} {stat}", s["displacement_um"][c][stat], ts["node_displacement_from_site_um"][c][stat], "um"))
    if tz is not None:
        z = m["faz"]
        rows += [
            ("faz planned area", z["planned_area_mm2"], tz["planned_area_mm2"], "rel"),
            ("faz outline min radius", z["outline_radius_min_mm"], tz["planned_radius_min_mm"], "rel"),
            ("faz outline max radius", z["outline_radius_max_mm"], tz["planned_radius_max_mm"], "rel"),
            ("faz sites within 100 um", z["sites_within_100um_outside_outline"], tz["sites_within_100um_of_outline"], "count"),
            ("faz nearest site beyond outline um", z["nearest_site_beyond_outline_um"], tz["site_minus_outline_um_min"], "um"),
            ("fovea to nearest vessel um", z["fovea_to_nearest_um"]["any"], tz["fovea_to_nearest_um"]["any"], "um"),
            ("fovea to nearest artery um", z["fovea_to_nearest_um"]["artery"], tz["fovea_to_nearest_um"]["artery"], "um"),
            ("fovea to nearest vein um", z["fovea_to_nearest_um"]["vein"], tz["fovea_to_nearest_um"]["vein"], "um"),
            ("fovea to nearest >=23.5 um", z["fovea_to_nearest_um"]["ge_23.5um"], tz["fovea_to_nearest_um"]["wider_than_23.5um"], "um"),
            ("fovea to nearest >=40 um", z["fovea_to_nearest_um"]["ge_40um"], tz["fovea_to_nearest_um"]["wider_than_40um"], "um"),
            ("vessel inside outline mm", z["vessel_inside_outline_mm"], tz["vessel_inside_planned_outline_mm"], "mm"),
            ("sectors innermost beyond outline median um", z["sectors_10deg"]["innermost_vessel_beyond_outline_um"]["median"], tz["vessel_outline_10deg"]["minus_planned_um"]["median"], "um"),
            ("sectors innermost beyond outline p90 um", z["sectors_10deg"]["innermost_vessel_beyond_outline_um"]["p90"], tz["vessel_outline_10deg"]["minus_planned_um"]["p90"], "um"),
            ("sectors area inside innermost mm2", z["sectors_10deg"]["area_inside_innermost_vessels_mm2"], tz["vessel_outline_10deg"]["area_mm2"], "rel"),
            ("terminals within 250 um artery", z["terminals_within_250um_outside_outline"]["artery"], tz["terminals_within_250um_of_outline"]["artery"], "count"),
            ("terminals within 250 um vein", z["terminals_within_250um_outside_outline"]["vein"], tz["terminals_within_250um_of_outline"]["vein"], "count"),
        ]
        for d in tz["directions"]:
            deg = str(int(d["angle_deg"]))
            md = z["directions"][deg]
            rows += [
                (f"dir {deg} planned radius", md["planned_radius_mm"], d["planned_radius_mm"], "rel"),
                (f"dir {deg} innermost site beyond um", md["innermost_site_beyond_outline_um"], d["innermost_site_minus_planned_um"], "um"),
                (f"dir {deg} innermost vessel beyond um", md["innermost_vessel_beyond_outline_um"], d["innermost_vessel_minus_planned_um"], "um"),
                (f"dir {deg} ray first within 20 um (mm)", md["ray_first_within_20um_mm"], d["ray_first_within_20um_mm"], "ray"),
                (f"dir {deg} distance on outline um", md["distance_on_outline_um"], d["distance_at_planned_outline_um"], "um2"),
                (f"dir {deg} median 0.7-1.5 mm um", md["median_distance_0p7_to_1p5mm_um"], d["distance_median_0p7_to_1p5mm_um"], "um2"),
            ]
    if ta is not None:
        a = m["all_channels"]
        rows += [
            ("q0 nodes", a["nodes"], ta["nodes"], "count"),
            ("q0 length mm", a["length_mm"], ta["length_mm"], "rel"),
            ("q0 terminals", a["terminals"], ta["terminals"], "count"),
            ("q0 thinnest um", a["min_diameter_um"], ta["min_diameter_um"], "rel"),
            ("q0 same type crossings", a["same_type_crossings"], ta["same_type_crossings"], "count"),
        ]
    return rows


TOLERANCE = {
    "count": lambda a, b: a == b,
    "rel": lambda a, b: abs(a - b) <= 1e-3 * max(abs(a), abs(b), 1e-12),
    "um": lambda a, b: abs(a - b) <= 1.0,  # the author's stated sampling error
    "um2": lambda a, b: abs(a - b) <= 3.0,  # read on a ray sampled every 10 um
    "ray": lambda a, b: abs(a - b) <= 0.011,
    "share": lambda a, b: abs(a - b) <= 0.005,
    "density": lambda a, b: abs(a - b) <= 0.005,
    "mm": lambda a, b: abs(a - b) <= 0.005,
}

if __name__ == "__main__":
    verbose = "-v" in sys.argv
    for seed in [int(s) for s in sys.argv[1:] if s != "-v"]:
        rows = pairs(seed)
        bad = [(q, a, b, k) for q, a, b, k in rows if not TOLERANCE[k](a, b)]
        print(f"seed {seed}: {len(rows)} pairs compared, {len(rows) - len(bad)} agree, {len(bad)} outside tolerance")
        for q, a, b, k in (rows if verbose else bad):
            print(f"   {q}: mine {a:.6g}  theirs {b:.6g}  ({k})")
