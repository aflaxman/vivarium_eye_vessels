"""Write code_integration.md and code_measurements.json from the cached measurements.

Every number of the tables is read from cache/aggregate_*.json and the experiment
records; the prose around them is in report_text.py. Run after the measure_*.py,
experiment_*.py, aggregate.py and population_traits.py scripts.
"""

from __future__ import annotations

import json
import platform
from typing import Any

import numpy as np

import common as c
import report_text as text
from vivarium_eye_vessels.retina import ARTERY, geometry

FIELDS = ("fovea_3mm", "fovea_6mm", "disc_4p5mm", "temporal_superior_3mm")
HEAD = "| | Fovea, 3 x 3 mm | Fovea, 6 x 6 mm | Disc, 4.5 x 4.5 mm | Temporal-superior, 3 x 3 mm |\n|---|---|---|---|---|"


def load(name: str) -> Any:
    with open(c.CACHE / name) as f:
        return json.load(f)


def ms(s: dict, d: int = 1) -> str:
    """Mean over the eyes and their range."""
    return f"{s['mean']:.{d}f} ({s['min']:.{d}f} to {s['max']:.{d}f})"


def pct(s: dict, d: int = 0) -> str:
    return f"{100 * s['mean']:.{d}f} % ({100 * s['min']:.{d}f} to {100 * s['max']:.{d}f})"


def row(label: str, cells: list[str]) -> str:
    return "| " + label + " | " + " | ".join(cells) + " |"


def table(rows: list[tuple[str, Any]], data: dict) -> str:
    lines = [HEAD]
    for label, getter in rows:
        lines.append(row(label, [getter(data[name]) for name in FIELDS]))
    return "\n".join(lines)


def main() -> None:
    six, second, twelve = (load(f"aggregate_{n}.json") for n in ("six", "second", "twelve"))
    traits = load("population_traits.json")
    tables_x = load("experiment_tables_2001.json")
    seeding = load("experiment_seeding.json")
    template = load("template_2001.json")
    pins = load("terminal_pins.json")
    render_order = load("experiment_render_order.json")
    shared = load("shared_sites.json")
    inside_zone = {seed: load(f"faz_{seed}.json")["vessel_inside_planned_outline_mm"] for seed in twelve["seeds"]}
    with open(c.CACHE / "volume_cost.jsonl") as f:
        volumes = [json.loads(line) for line in f if line.startswith("{")]
    with open(c.CACHE / "trace_cost_2001.jsonl") as f:
        traced = {r["stage"]: r for r in (json.loads(line) for line in f if line.startswith("{"))}

    F, S, Z, X, A = (
        six["fields"]["fields"],
        six["state_measure"]["fields"],
        six["faz"],
        six["crossings"]["fields"],
        six["all_channels"]["fields"],
    )
    values: dict[str, str] = {}

    # ------------------------------------------------------------------ table 1.1
    def term_d(t: str):
        def get(f: dict) -> str:
            d = f[f"terminal_diameter_um_{t}"]
            return f"{d['median']['mean']:.1f} ({d['min']['min']:.1f} to {d['max']['max']:.1f})"

        return get

    def term_q(t: str):
        def get(f: dict) -> str:
            d = f[f"terminal_flow_mm2_{t}"]
            return f"{d['median']['mean']:.3f} ({d['min']['min']:.3f} to {d['max']['max']:.3f})"

        return get

    def node_d(t: str):
        def get(f: dict) -> str:
            d = f[f"node_diameter_um_{t}"]
            return f"{d['median']['mean']:.1f} / {d['p90']['mean']:.0f} / {d['max']['mean']:.0f} ({d['max']['min']:.0f} to {d['max']['max']:.0f})"

        return get

    def node_q(t: str):
        def get(f: dict) -> str:
            d = f[f"node_flow_mm2_{t}"]
            return f"{d['median']['mean']:.2f} / {d['max']['mean']:.0f} ({d['max']['min']:.0f} to {d['max']['max']:.0f})"

        return get

    values["table_terminals"] = table(
        [
            ("Area of the field, mm^2", lambda f: f"{f['area_mm2']['mean']:g}"),
            ("Arterial terminals", lambda f: ms(f["terminals_artery"], 0)),
            ("Venous terminals", lambda f: ms(f["terminals_vein"], 0)),
            ("Terminals per mm^2, both systems", lambda f: ms(f["terminals_all_per_mm2"], 1)),
            ("All nodes", lambda f: ms(f["nodes_all"], 0)),
            ("of them arterial", lambda f: ms(f["nodes_artery"], 0)),
            ("of them venous", lambda f: ms(f["nodes_vein"], 0)),
            ("Branch points, arterial", lambda f: ms(f["branch_points_artery"], 0)),
            ("Branch points, venous", lambda f: ms(f["branch_points_vein"], 0)),
            ("Arterial terminals, diameter in um: median (smallest to largest)", term_d("artery")),
            ("Venous terminals, diameter in um: median (smallest to largest)", term_d("vein")),
            ("Arterial terminals, flow in mm^2: median (smallest to largest)", term_q("artery")),
            ("Venous terminals, flow in mm^2: median (smallest to largest)", term_q("vein")),
            ("Arterial nodes, diameter in um: median / 90th percentile / largest (range of the largest)", node_d("artery")),
            ("Venous nodes, diameter in um: median / 90th percentile / largest (range of the largest)", node_d("vein")),
            ("Arterial nodes, flow in mm^2: median / largest (range of the largest)", node_q("artery")),
            ("Venous nodes, flow in mm^2: median / largest (range of the largest)", node_q("vein")),
        ],
        F,
    )

    # ------------------------------------------------------------------ table 1.2
    def both(fields: dict, states: dict, getter) -> list[str]:
        return [getter(fields[name], states[name]) for name in FIELDS]

    rows = [HEAD]
    for t, other in (("artery", "venous"), ("vein", "arterial")):
        own = "arterial" if t == "artery" else "venous"
        rows.append(row(f"From an {own} terminal to the nearest {other} terminal, um: median", both(F, S, lambda f, s: ms(f[f"{t}_terminal_to_other_terminal_um"]["median"], 0))) if t == "artery" else row(f"From a {own} terminal to the nearest {other} terminal, um: median", both(F, S, lambda f, s: ms(f[f"{t}_terminal_to_other_terminal_um"]["median"], 0))))
        rows.append(row("90th percentile", both(F, S, lambda f, s: ms(f[f"{t}_terminal_to_other_terminal_um"]["p90"], 0))))
        rows.append(row("largest", both(F, S, lambda f, s: ms(f[f"{t}_terminal_to_other_terminal_um"]["max"], 0))))
        an_other = "an arterial" if other == "arterial" else "a venous"
        rows.append(row(f"share that end on the tissue site of {an_other} terminal (distance 0)", both(F, S, lambda f, s: pct(s[f"{t}_terminal_on_other_terminal_site_share"]))))
        rows.append(row(f"to the nearest {other} vessel, um: median", both(F, S, lambda f, s: ms(f[f"{t}_terminal_to_other_vessel_um"]["median"], 0))))
        rows.append(row("90th percentile", both(F, S, lambda f, s: ms(f[f"{t}_terminal_to_other_vessel_um"]["p90"], 0))))
        rows.append(row("largest", both(F, S, lambda f, s: ms(f[f"{t}_terminal_to_other_vessel_um"]["max"], 0))))
        rows.append(row(f"share that end on a tissue site which {an_other} vessel passes or ends at", both(F, S, lambda f, s: pct(s[f"{t}_terminal_on_other_vessel_site_share"]))))
        rows.append(row(f"share with the nearest {other} vessel one mesh edge away / two", both(F, S, lambda f, s: f"{100 * s[f'{t}_terminal_mesh_hops_to_other_vessel_share']['1']['mean']:.0f} % / {100 * s[f'{t}_terminal_mesh_hops_to_other_vessel_share']['2']['mean']:.0f} %")))
        rows.append(row(f"to the nearest other {own} terminal, um: median", both(F, S, lambda f, s: ms(f[f"{t}_terminal_to_own_terminal_um"]["median"], 0))))
    values["table_terminal_distances"] = "\n".join(rows)

    # ------------------------------------------------------------------ table 1.3
    def gap(scope: str, key: str, stat: str):
        return lambda f: ms(f[scope][key][stat], 0)

    rows13 = []
    for key, label in (("any", "nearest vessel"), ("artery", "nearest artery"), ("vein", "nearest vein")):
        for stat, sl in (("median", "median"), ("p90", "90th percentile"), ("p99", "99th percentile"), ("max", "largest")):
            rows13.append((f"To the {label}, um: {sl}" if stat == "median" else sl, gap("distance_um_tissue", key, stat)))
    rows13.append(("To the nearest artery plus to the nearest vein, um: median", gap("distance_um_tissue", "artery_plus_vein", "median")))
    rows13.append(("99th percentile", gap("distance_um_tissue", "artery_plus_vein", "p99")))
    rows13.append(("To the nearest vessel wall (centreline distance less the radius), um: median", gap("distance_um_tissue", "any_wall", "median")))
    for far in ("25", "50", "75", "100", "150"):
        rows13.append((f"Share of the tissue more than {far} um from every vessel", lambda f, far=far: pct(f["distance_um_tissue"]["share_farther_than_um"][far], 0 if far != "150" else 1)))
    rows13.append(("Whole field, avascular zone and disc included: 99th percentile, um", gap("distance_um_field", "any", "p99")))
    rows13.append(("Whole field: largest, um", gap("distance_um_field", "any", "max")))
    rows13.append(("Share of the field inside the planned avascular zone / on the disc", lambda f: f"{100 * f['faz_share_of_field']['mean']:.1f} % / {100 * f['disc_share_of_field']['mean']:.1f} %"))
    values["table_gap"] = table(rows13, F)

    # ------------------------------------------------------------------ table 1.4
    def dens(cls: str, who: str = "all"):
        return lambda f: ms(f["length_mm_per_mm2"][cls][who], 2)

    values["table_density"] = table(
        [
            ("Thinner than 15 um", dens("lt15")),
            ("15 to 30 um", dens("15to30")),
            ("30 to 60 um", dens("30to60")),
            ("Wider than 60 um", dens("gt60")),
            ("All vessels", dens("total")),
            ("of that, arteries", dens("total", "artery")),
            ("of that, veins", dens("total", "vein")),
            ("At the calibers of the average eye: thinner than 15 um", lambda f: ms(f["length_mm_per_mm2_average_calibers"]["lt15"], 2)),
            ("15 to 30 um", lambda f: ms(f["length_mm_per_mm2_average_calibers"]["15to30"], 2)),
            ("30 to 60 um", lambda f: ms(f["length_mm_per_mm2_average_calibers"]["30to60"], 2)),
            ("wider than 60 um", lambda f: ms(f["length_mm_per_mm2_average_calibers"]["gt60"], 2)),
            ("Lumen in projection, share of the field (length times diameter; overlaps counted twice)", lambda f: pct(f["lumen_area_share"], 1)),
            ("the same at the calibers of the average eye", lambda f: pct(f["lumen_area_share_average_calibers"], 1)),
        ],
        F,
    )

    # ------------------------------------------------------------------ table 1.5
    values["table_crossings"] = table(
        [
            ("Crossings of an arterial with a venous centreline", lambda f: ms(f["crossings"], 0)),
            ("per mm^2", lambda f: ms(f["crossings_per_mm2"], 1)),
            ("the thinner of the two under 15 um", lambda f: ms(f["crossings_thinner_lt15um"], 0)),
            ("the thinner of the two 15 to 30 um", lambda f: ms(f["crossings_thinner_15to30um"], 0)),
            ("both 30 um or wider", lambda f: ms(f["crossings_thinner_ge30um"], 0)),
            ("both under 15 um", lambda f: ms(f["crossings_both_lt15um"], 0)),
            ("Share of the arterial length whose lumen overlaps a venous lumen in projection", lambda f: pct(f["share_of_artery_length_overlapping_a_vein"], 0)),
        ],
        X,
    )

    # ------------------------------------------------------------------ second set
    def cmp(label: str, path: list[str], d: int) -> str:
        def get(a: dict) -> dict:
            for p in path:
                a = a[p]
            return a

        return f"| {label} | {ms(get(six), d)} | {ms(get(second), d)} |"

    ff = ["fields", "fields"]
    values["table_second_set"] = "\n".join(
        [
            "| Quantity | Seeds 2001 to 2006 | Seeds 2007 to 2012 |",
            "|---|---|---|",
            cmp("Caliber trait of the eye", ["fields", "eye", "caliber"], 3),
            cmp("Radius of the planned avascular zone, mm", ["fields", "eye", "faz_radius"], 3),
            cmp("Nodes of the eye", ["fields", "whole_eye", "nodes"], 0),
            cmp("Vessel length of the eye, mm", ["fields", "whole_eye", "length_mm"], 0),
            cmp("Thinnest vessel, um", ["fields", "whole_eye", "min_diameter_um"], 2),
            cmp("Fovea 3 x 3 mm: arterial terminals", ff + ["fovea_3mm", "terminals_artery"], 0),
            cmp("venous terminals", ff + ["fovea_3mm", "terminals_vein"], 0),
            cmp("median distance to the nearest vessel, um", ff + ["fovea_3mm", "distance_um_tissue", "any", "median"], 1),
            cmp("99th percentile, um", ff + ["fovea_3mm", "distance_um_tissue", "any", "p99"], 0),
            cmp("vessel length, mm per mm^2", ff + ["fovea_3mm", "length_mm_per_mm2", "total", "all"], 2),
            cmp("tissue sites per mm^2 outside the planned zone", ["state_measure", "fields", "fovea_3mm", "sites_per_mm2_outside_faz"], 1),
            cmp("Fovea 6 x 6 mm: median distance to the nearest vessel, um", ff + ["fovea_6mm", "distance_um_tissue", "any", "median"], 1),
            cmp("vessel length, mm per mm^2", ff + ["fovea_6mm", "length_mm_per_mm2", "total", "all"], 2),
            cmp("Disc 4.5 x 4.5 mm: median distance to the nearest vessel, um", ff + ["disc_4p5mm", "distance_um_tissue", "any", "median"], 1),
            cmp("vessel length, mm per mm^2", ff + ["disc_4p5mm", "length_mm_per_mm2", "total", "all"], 2),
            cmp("Temporal-superior 3 x 3 mm: median distance to the nearest vessel, um", ff + ["temporal_superior_3mm", "distance_um_tissue", "any", "median"], 1),
            cmp("vessel length, mm per mm^2", ff + ["temporal_superior_3mm", "length_mm_per_mm2", "total", "all"], 2),
            cmp("From the fovea to the nearest vessel, um", ["faz", "fovea_to_nearest_um", "any"], 0),
            cmp("Area of the planned avascular zone, mm^2", ["faz", "planned_area_mm2"], 3),
            cmp("Area inside the innermost drawn vessels, mm^2", ["faz", "vessel_outline_10deg", "area_mm2"], 2),
            cmp("Growth, s", ["cost", "growth", "growth_s"], 2),
            cmp("Geometry, s", ["cost", "geometry", "geometry_s"], 2),
        ]
    )

    # ------------------------------------------------------------------ table 2.3 sites and mesh
    values["table_sites"] = table(
        [
            ("Tissue sites", lambda s: ms(s["sites"], 0)),
            ("of them on the nerve head", lambda s: ms(s["sites_on_disc"], 0)),
            ("Sites per mm^2 (outside the planned avascular zone)", lambda s: ms(s["sites_per_mm2_outside_faz"], 1)),
            ("Spacing of a triangular lattice of that density, um", lambda s: ms(s["equivalent_spacing_um"], 0)),
            ("Distance from a site to its nearest site, um: median", lambda s: ms(s["nearest_site_um"]["median"], 0)),
            ("Mesh edges (middle in the field)", lambda s: ms(s["mesh_edges"], 0)),
            ("Length of a mesh edge, um: median (10th to 90th percentile)", lambda s: f"{s['mesh_edge_um']['median']['mean']:.0f} ({s['mesh_edge_um']['p10']['mean']:.0f} to {s['mesh_edge_um']['p90']['mean']:.0f})"),
            ("All mesh edges, mm per mm^2", lambda s: ms(s["mesh_edge_length_mm_per_mm2"], 1)),
            ("Edges that hold a drawn vessel, mm per mm^2", lambda s: ms(s["edge_occupancy"]["edges_with_a_vessel_mm_per_mm2"], 1)),
            ("Edges that hold any perfused channel, mm per mm^2", lambda s: ms(s["edge_occupancy"]["edges_with_any_channel_mm_per_mm2"], 1)),
            ("Share of the edges that hold a channel", lambda s: pct(s["edge_occupancy"]["edges_with_any_channel_share"])),
            ("an arterial vessel / an arterial channel below q_min", lambda s: f"{100 * s['edge_occupancy']['artery_vessel_share_of_edges']['mean']:.0f} % / {100 * s['edge_occupancy']['artery_capillary_share_of_edges']['mean']:.0f} %"),
            ("a venous vessel / a venous channel below q_min", lambda s: f"{100 * s['edge_occupancy']['vein_vessel_share_of_edges']['mean']:.0f} % / {100 * s['edge_occupancy']['vein_capillary_share_of_edges']['mean']:.0f} %"),
            ("a channel of each system in the same edge", lambda s: pct(s["edge_occupancy"]["edges_with_artery_and_vein_channel_share"])),
            ("Share of the edges that hold no channel", lambda s: pct(s["edge_occupancy"]["edges_with_no_channel_share"])),
        ],
        S,
    )

    # ------------------------------------------------------------------ table 2.4 every site
    def hops(t: str):
        return lambda s: " / ".join(f"{100 * s[f'hops_to_{t}_vessel_share'][k]['mean']:.0f} %" for k in ("0", "1", "2"))

    values["table_site_paths"] = table(
        [
            ("Sites on a drawn arterial vessel", lambda s: pct(s["site_share_arterial_vessel"])),
            ("Sites on a drawn venous vessel", lambda s: pct(s["site_share_venous_vessel"])),
            ("Sites on a drawn vessel of each system", lambda s: pct(s["site_share_both"])),
            ("Sites on no drawn vessel", lambda s: pct(s["site_share_neither"])),
            ("Channels from a site to its arteriole: none / one / two", hops("artery")),
            ("Channels from a site to its venule: none / one / two", hops("vein")),
            ("Diameter of the arteriole that feeds a site, um: median / 90th percentile", lambda s: f"{s['artery_feeder_diameter_um']['median']['mean']:.1f} / {s['artery_feeder_diameter_um']['p90']['mean']:.0f}"),
            ("Diameter of the venule that drains a site, um: median / 90th percentile", lambda s: f"{s['vein_feeder_diameter_um']['median']['mean']:.1f} / {s['vein_feeder_diameter_um']['p90']['mean']:.0f}"),
            ("Path arteriole - site - venule along the mesh, um: median", lambda s: ms(s["artery_to_vein_path_through_site_um"]["median"], 0)),
            ("90th percentile", lambda s: ms(s["artery_to_vein_path_through_site_um"]["p90"], 0)),
            ("longest", lambda s: ms(s["artery_to_vein_path_through_site_um"]["max"], 0)),
            ("Straight distance from the feeding to the draining node, um: median", lambda s: ms(s["feeding_node_to_draining_node_um"]["median"], 0)),
            ("90th percentile", lambda s: ms(s["feeding_node_to_draining_node_um"]["p90"], 0)),
        ],
        S,
    )

    # ------------------------------------------------------------------ table q_min 0
    values["table_all_channels"] = table(
        [
            ("Vessel length, mm per mm^2", lambda f: ms(f["length_mm_per_mm2"], 1)),
            ("of it thinner than 15 um", lambda f: ms(f["length_mm_per_mm2_lt15um"], 1)),
            ("Terminals per mm^2", lambda f: ms(f["terminals_per_mm2"], 1)),
            ("Distance from tissue to the nearest vessel, um: median", lambda f: ms(f["distance_um_tissue_median"], 0)),
            ("90th percentile", lambda f: ms(f["distance_um_tissue_p90"], 0)),
            ("99th percentile", lambda f: ms(f["distance_um_tissue_p99"], 0)),
            ("largest", lambda f: ms(f["distance_um_tissue_max"], 0)),
            ("Share of the tissue more than 50 um from every vessel", lambda f: pct(f["share_farther_than_50um"])),
        ],
        A,
    )

    # ------------------------------------------------------------------ table 3 faz
    lines = [
        "| Direction from the fovea | Radius of the planned zone, mm | Innermost tissue site beyond the outline, um | Innermost drawn vessel beyond the outline, um | Where the ray first comes within 20 um of a vessel, mm | Distance to the nearest vessel on the outline, um | Median distance 0.7 to 1.5 mm out, um |",
        "|---|---|---|---|---|---|---|",
    ]
    for name, d in Z["by_direction"].items():
        lines.append(
            f"| {name} ({d['angle_deg']['mean']:.0f} degrees) | {ms(d['planned_radius_mm'], 2)} | {ms(d['innermost_site_minus_planned_um'], 0)} | "
            f"{ms(d['innermost_vessel_minus_planned_um'], 0)} | {ms(d['ray_first_within_20um_mm'], 2)} | "
            f"{ms(d['distance_at_planned_outline_um'], 0)} | {ms(d['distance_median_0p7_to_1p5mm_um'], 0)} |"
        )
    values["table_faz_directions"] = "\n".join(lines)
    Z12 = twelve["faz"]
    pop = traits["population"]
    values["table_faz_overall"] = "\n".join(
        [
            "| Quantity | Six eyes (2001 to 2006) | Twelve eyes (2001 to 2012) |",
            "|---|---|---|",
            f"| Radius of the planned zone (trait `faz_radius`), mm | {ms(six['fields']['eye']['faz_radius'], 3)} | {ms(twelve['fields']['eye']['faz_radius'], 3)} |",
            f"| Area of the planned zone, mm^2 | {ms(Z['planned_area_mm2'], 3)} | {ms(Z12['planned_area_mm2'], 3)} |",
            f"| Smallest and largest radius of its outline, mm | {Z['planned_radius_min_mm']['mean']:.2f} and {Z['planned_radius_max_mm']['mean']:.2f} | {Z12['planned_radius_min_mm']['mean']:.2f} and {Z12['planned_radius_max_mm']['mean']:.2f} |",
            f"| Tissue sites within 100 um outside the outline | {ms(Z['sites_within_100um_of_outline'], 0)} | {ms(Z12['sites_within_100um_of_outline'], 0)} |",
            f"| Nearest site to the outline, um outside it | {ms(Z['site_minus_outline_um_min'], 1)} | {ms(Z12['site_minus_outline_um_min'], 1)} |",
            f"| From the fovea to the nearest drawn vessel, um | {ms(Z['fovea_to_nearest_um']['any'], 0)} | {ms(Z12['fovea_to_nearest_um']['any'], 0)} |",
            f"| to the nearest artery / vein, um | {Z['fovea_to_nearest_um']['artery']['mean']:.0f} / {Z['fovea_to_nearest_um']['vein']['mean']:.0f} | {Z12['fovea_to_nearest_um']['artery']['mean']:.0f} / {Z12['fovea_to_nearest_um']['vein']['mean']:.0f} |",
            f"| to the nearest vessel of 23.5 um or more, um | {ms(Z['fovea_to_nearest_um']['wider_than_23.5um'], 0)} | {ms(Z12['fovea_to_nearest_um']['wider_than_23.5um'], 0)} |",
            f"| to the nearest vessel of 40 um or more, um | {ms(Z['fovea_to_nearest_um']['wider_than_40um'], 0)} | {ms(Z12['fovea_to_nearest_um']['wider_than_40um'], 0)} |",
            f"| Innermost drawn vessel in 36 sectors of 10 degrees, um beyond the outline: median | {ms(Z['vessel_outline_10deg']['minus_planned_um']['median'], 0)} | {ms(Z12['vessel_outline_10deg']['minus_planned_um']['median'], 0)} |",
            f"| 90th percentile of the sectors | {ms(Z['vessel_outline_10deg']['minus_planned_um']['p90'], 0)} | {ms(Z12['vessel_outline_10deg']['minus_planned_um']['p90'], 0)} |",
            f"| Area inside the innermost drawn vessels (36 sectors), mm^2 | {ms(Z['vessel_outline_10deg']['area_mm2'], 2)} | {ms(Z12['vessel_outline_10deg']['area_mm2'], 2)} |",
            f"| Radius of a circle of that area, mm | {ms(Z['vessel_outline_10deg']['equivalent_radius_mm'], 2)} | {ms(Z12['vessel_outline_10deg']['equivalent_radius_mm'], 2)} |",
            f"| Drawn vessel inside the planned outline, mm | {ms(Z['vessel_inside_planned_outline_mm'], 2)} | {ms(Z12['vessel_inside_planned_outline_mm'], 2)} |",
            f"| Terminals within 250 um outside the outline: arterial / venous | {Z['terminals_within_250um_of_outline']['artery']['mean']:.1f} / {Z['terminals_within_250um_of_outline']['vein']['mean']:.1f} | {Z12['terminals_within_250um_of_outline']['artery']['mean']:.1f} / {Z12['terminals_within_250um_of_outline']['vein']['mean']:.1f} |",
        ]
    )

    # ------------------------------------------------------------------ template table
    tf = template["fields"]
    values["table_template"] = "\n".join(
        [
            HEAD,
            row("Share of the field in which the template acts (A above 0.02)", [f"{100 * tf[n]['share_with_template']:.0f} %" for n in FIELDS]),
            row("Share with A above 0.1", [f"{100 * tf[n]['share_strength_above_0p1']:.0f} %" for n in FIELDS]),
            row("Mean and largest A", [f"{tf[n]['mean_strength']:.2f} and {tf[n]['max_strength']:.2f}" for n in FIELDS]),
            row("Share where the axis is the radius from the disc (within 10 degrees)", [f"{100 * tf[n]['share_radial_from_disc_within_10deg']:.0f} %" for n in FIELDS]),
            row("Share where the axis is the radius from the fovea (within 10 degrees)", [f"{100 * tf[n]['share_radial_from_fovea_within_10deg']:.0f} %" for n in FIELDS]),
        ]
    )

    # ------------------------------------------------------------------ experiments table
    def inv(name: str) -> dict:
        return tables_x[name]["invariants"]

    def rd(name: str, key: str) -> Any:
        return tables_x[name][key]

    names = ("as_made", "channels_layer0_same_vtype", "channels_layer1_same_vtype", "channels_layer0_vtype3")
    labels = ("The table as the package makes it", "Channels added in layer 0, as arteries and veins", "Channels added in layer 1 at z = -0.05 mm, as arteries and veins", "Channels added in layer 0 as a third type (vtype 3)")
    lines = ["| Check or reader | " + " | ".join(labels) + " |", "|---|---|---|---|---|"]

    def render_cell(name: str, frame: str) -> str:
        r = rd(name, f"render_{frame}")
        if "identical_to_package_table" not in r:
            return f"{r['vessel_pixels']} vessel pixels"
        return "the same picture" if r["identical_to_package_table"] else f"{r['pixels_that_differ']} pixels differ"

    def card_cell(name: str) -> str:
        r = rd(name, "anatomy_card")
        if "quantities_that_change" not in r:
            return "49 quantities"
        return "no quantity changes" if not r["quantities_that_change"] else f"{len(r['quantities_that_change'])} change"

    def element_cell(name: str) -> str:
        r = rd(name, "component_element_radius")
        return r.get("error") or f"{r['elements_with_radius']} elements get a radius"

    checks = [
        ("Rows", lambda n: f"{inv(n)['rows']}"),
        ("`vtype` within 1 and 2 (test_retina_engine.py:380)", lambda n: "yes" if inv(n)["vtypes_within_1_2"] else "no"),
        ("Roots per type (:393-394)", lambda n: ", ".join(f"type {k}: {v}" for k, v in inv(n)["roots_per_vtype"].items())),
        ("Rows whose parent is of another type (:389)", lambda n: str(inv(n)["parent_of_another_vtype"])),
        ("Rows wider than their parent (:406)", lambda n: str(inv(n)["wider_than_parent"])),
        ("Radius never falls with flow, per type (:414-415)", lambda n: ", ".join(f"type {k}: {'holds' if v else 'fails'}" for k, v in inv(n)["radius_monotone_in_flow_per_vtype"].items())),
        ("One node per site and type (:418-419)", lambda n: ", ".join(f"type {k}: {'holds' if v else 'fails'}" for k, v in inv(n)["site_unique_per_vtype"].items())),
        ("Crossings within a type, as the tests count them (:115-143, :396)", lambda n: str(inv(n)["same_type_crossings"])),
        ("`network.summary`: nodes / mm of vessel", lambda n: f"{rd(n, 'summary')['nodes']} / {rd(n, 'summary')['length_mm']:.0f}"),
        ("`network.to_volume`, 3 x 3 x 0.3 mm at 10 um: lumen in mm^3, arteries / veins", lambda n: f"{rd(n, 'to_volume_3mm_10um')['lumen_mm3_artery']:.4f} / {rd(n, 'to_volume_3mm_10um')['lumen_mm3_vein']:.4f}"),
        ("`observation.render` in the frame of 07_h (smooth strokes), 876 x 584", lambda n: render_cell(n, "07_h")),
        ("`observation.render` in the frame of 12_h (painted by hand)", lambda n: render_cell(n, "12_h")),
        ("`anatomy.anatomy_card`", card_cell),
        ("Viewer: pieces it would paint of the pieces of the table", lambda n: f"{rd(n, 'viewer')['pieces_that_would_be_painted']} of {rd(n, 'viewer')['pieces']}"),
        ("Viewer: capillary-level channels it still finds in the state", lambda n: str(rd(n, "viewer")["capillary_channels_found_in_state"])),
        ("`RetinalVasculature._element_radius`", element_cell),
        ("`panel._eye_of`: recognised as the same eye by", lambda n: "(the table itself)" if n == "as_made" else "seed and flows at the roots; the two hashes differ"),
    ]
    for label, get in checks:
        lines.append("| " + label + " | " + " | ".join(get(n) for n in names) + " |")
    values["table_experiments"] = "\n".join(lines)

    # ------------------------------------------------------------------ cost tables
    G, Q = six["cost"]["growth"], six["cost"]["geometry"]
    values["table_cost"] = "\n".join(
        [
            "| What | Six eyes: mean (smallest to largest) |",
            "|---|---|",
            f"| Tissue sites / mesh edges | {ms(six['state_measure']['sites']['all'], 0)} / {ms(six['state_measure']['sites']['mesh_edges'], 0)} |",
            f"| `plexus.init_state` (anatomy, mesh, nerve head), s | {ms(G['init_s'], 2)} |",
            f"| Steps to completion | {ms(G['steps'], 0)} |",
            f"| One step, ms: mean of a run / slowest | {ms(G['step_ms_mean'], 1)} / {ms(G['step_ms_max'], 0)} |",
            f"| Growth to completion (`init_state` and all steps), s wall / s CPU | {ms(G['growth_s'], 2)} / {ms(G['growth_cpu_s'], 2)} |",
            f"| Peak resident memory of the growing process, MB | {ms(G['rss_peak_mb'], 0)} |",
            f"| of which the interpreter with numpy, scipy and pandas imported | {six['cost']['rss_after_import_mb']['mean']:.0f} |",
            f"| Growth state as a pickle, MB | {ms(G['state_pickle_mb'], 1)} |",
            f"| `network.vessel_network` (the geometry), first call, s | {ms(Q['geometry_s'], 2)} |",
            f"| second call in the same process, s | {ms(Q['geometry_second_s'], 2)} |",
            f"| Peak resident memory of the geometry, MB (state loaded: {Q['rss_after_load_mb']['mean']:.0f}) | {ms(Q['rss_peak_mb'], 0)} |",
            f"| Node table: rows / MB in memory / MB as parquet | {ms(Q['n_nodes'], 0)} / {Q['nodes_memory_mb']['mean']:.1f} / {Q['parquet_mb']['mean']:.2f} |",
            f"| Geometry with `q_min` 0 (every channel drawn), s | {ms(six['all_channels']['geometry_seconds'], 1)} |",
        ]
    )
    lines = [
        "| Block, mm | Voxels | Voxel, um | Time, s | Peak resident memory, MB | Array, MB | Slices along z that hold lumen |",
        "|---|---|---|---|---|---|---|",
    ]
    for v in volumes:
        ext = v["extent_mm"]
        size = " x ".join(f"{hi - lo:g}" for lo, hi in ext)
        lines.append(
            f"| {size} | {' x '.join(str(n) for n in v['shape'])} | {' x '.join(f'{u:g}' for u in np.round(v['voxel_um'], 1))} | "
            f"{v['seconds']:.2f} | {v['rss_peak_mb']:.0f} | {v['volume_mb']:.0f} | {v['slices_with_lumen']} |"
        )
    values["table_volume"] = "\n".join(lines)

    # ------------------------------------------------------------------ scalars for the prose
    W = six["fields"]["whole_eye"]
    SM = six["state_measure"]
    ch_a, ch_v = SM["channels"]["artery"], SM["channels"]["vein"]
    hop_total = sum(ch_a["hops_to_vessel"][k]["mean"] for k in ch_a["hops_to_vessel"])
    disp = SM["node_displacement_from_site_um"]
    scal = {
        "nodes": ms(W["nodes"], 0),
        "length": ms(W["length_mm"], 0),
        "terminals_a": ms(W["terminals_artery"], 0),
        "terminals_v": ms(W["terminals_vein"], 0),
        "thinnest": ms(W["min_diameter_um"], 2),
        "widest": ms(W["max_diameter_um"], 0),
        "caliber_six": ms(six["fields"]["eye"]["caliber"], 3),
        "caliber_pop": f"{pop['caliber']['mean']:.3f} (standard deviation {pop['caliber']['sd']:.3f}, {pop['caliber']['min']:.3f} to {pop['caliber']['max']:.3f})",
        "caliber_run6": f"{100 * traits['caliber_draw']['share_of_runs_of_6_seeds_with_a_mean_at_least_as_high']:.1f}",
        "faz_six": ms(six["fields"]["eye"]["faz_radius"], 3),
        "faz_pop": f"{pop['faz_radius']['mean']:.3f} (standard deviation {pop['faz_radius']['sd']:.3f}, {pop['faz_radius']['min']:.2f} to {pop['faz_radius']['max']:.2f})",
        "faz_area_pop": f"{pop['faz_planned_area_mm2']['mean']:.2f} (standard deviation {pop['faz_planned_area_mm2']['sd']:.2f}, {pop['faz_planned_area_mm2']['min']:.2f} to {pop['faz_planned_area_mm2']['max']:.2f})",
        "faz_below": f"{100 * traits['faz_draw']['share_of_population_below_the_largest_of_the_six']:.0f}",
        "sites": ms(SM["sites"]["all"], 0),
        "sites_disc": ms(SM["sites"]["on_disc"], 0),
        "sites_fine": ms(SM["sites"]["imaged_ellipse"], 0),
        "sites_far": ms(SM["sites"]["far_periphery"], 0),
        "edges": ms(SM["sites"]["mesh_edges"], 0),
        "demand": ms(SM["sites"]["total_demand_mm2"], 0),
        "vessel_sites_a": ms(ch_a["vessel_sites"], 0),
        "vessel_sites_v": ms(ch_v["vessel_sites"], 0),
        "sub_a": ms(ch_a["sub_threshold_channels"], 0),
        "sub_v": ms(ch_v["sub_threshold_channels"], 0),
        "sub_share": f"{100 * ch_a['sub_threshold_share_of_sites']['mean']:.0f}",
        "sub_len_a": ms(ch_a["sub_threshold_length_mm"], 0),
        "sub_len_v": ms(ch_v["sub_threshold_length_mm"], 0),
        "sub_flow": f"{ch_a['sub_threshold_flow_mm2']['min']['mean']:.4f} to {ch_a['sub_threshold_flow_mm2']['max']['mean']:.3f} (median {ch_a['sub_threshold_flow_mm2']['median']['mean']:.4f})",
        "sub_d": f"{ch_a['sub_threshold_caliber_law_um']['median']['mean']:.1f} um in the median ({ch_a['sub_threshold_caliber_law_um']['min']['min']:.1f} to {max(ch_a['sub_threshold_caliber_law_um']['max']['max'], ch_v['sub_threshold_caliber_law_um']['max']['max']):.1f})",
        "sub_edge": f"{ch_a['sub_threshold_channel_length_um']['median']['mean']:.0f} um in the median ({ch_a['sub_threshold_channel_length_um']['p10']['mean']:.0f} to {ch_a['sub_threshold_channel_length_um']['p90']['mean']:.0f} between the 10th and the 90th percentile)",
        "hops1": f"{100 * ch_a['hops_to_vessel']['1']['mean'] / hop_total:.0f}",
        "hops2": f"{100 * ch_a['hops_to_vessel']['2']['mean'] / hop_total:.0f}",
        "hops3": f"{100 * sum(ch_a['hops_to_vessel'][k]['mean'] for k in ('3', '4', '5', '6', '7', '8')) / hop_total:.0f}",
        "max_hops": f"{max(ch_a['max_hops']['max'], ch_v['max_hops']['max']):.0f}",
        "nodes_at_sites": ms(SM["nodes_at_sites"], 0),
        "nodes_inserted": ms(SM["nodes_inserted"], 0),
        "seg_len": f"{SM['segment_length_um']['median']['mean']:.0f} um in the median, {SM['segment_length_um']['max']['max']:.0f} um at most",
        "disp_lt15": f"{disp['lt15']['median']['mean']:.0f} / {disp['lt15']['p90']['mean']:.0f} / {disp['lt15']['max']['max']:.0f}",
        "disp_15": f"{disp['15to30']['median']['mean']:.0f} / {disp['15to30']['p90']['mean']:.0f} / {disp['15to30']['max']['max']:.0f}",
        "disp_30": f"{disp['30to60']['median']['mean']:.0f} / {disp['30to60']['p90']['mean']:.0f} / {disp['30to60']['max']['max']:.0f}",
        "disp_60": f"{disp['gt60']['median']['mean']:.0f} / {disp['gt60']['p90']['mean']:.0f} / {disp['gt60']['max']['max']:.0f}",
        "all_nodes": ms(six["all_channels"]["nodes"], 0),
        "all_length": ms(six["all_channels"]["length_mm"], 0),
        "all_min": ms(six["all_channels"]["min_diameter_um"], 1),
        "all_terminals": ms(six["all_channels"]["terminals"], 0),
        "all_seconds": ms(six["all_channels"]["geometry_seconds"], 1),
        "crossings_eye": ms(six["crossings"]["whole_eye_crossings"], 0),
        "steps": ms(G["steps"], 0),
        "growth_s": ms(G["growth_s"], 2),
        "geometry_s": ms(Q["geometry_s"], 2),
        "rss_growth": ms(G["rss_peak_mb"], 0),
        "rss_geometry": ms(Q["rss_peak_mb"], 0),
        "extra_draw": str(seeding["channels_that_differ_after_40_steps"]),
        "noise_diff": f"{seeding['smooth_field']['max_abs_difference_between_3mm_grid_and_crop_of_6mm_grid']:.0e}",
        "noise_s": f"{seeding['noise_seconds_for_450000_points_24_waves']:.2f}",
        "tile_points": str(seeding["tile_points"]["points_in_3mm_field"]),
        "generate_s": f"{seeding['generate_seconds_in_process']:.1f}",
        "crossings_naive": str(tables_x["channels_layer0_same_vtype"]["invariants"]["same_type_crossings"]),
        "render_s": f"{tables_x['as_made']['render_07_h']['s']:.1f} to {tables_x['as_made']['render_12_h']['s']:.1f}",
        "card_s": f"{tables_x['as_made']['anatomy_card']['s']:.1f}",
        "python": platform.python_version(),
        "numpy": np.__version__,
    }
    values.update(scal)

    # terminals off their sites, vessels inside the planned zone, the render experiment,
    # the sites that the two systems share
    words = ("no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve")
    inside = [v for v in inside_zone.values() if v > 0]
    frames = render_order["frames"]

    def share_range(*cases: str) -> str:
        per_field = [sum(shared["fields"][name][f"share_{case}"]["mean"] for case in cases) for name in FIELDS]
        lo, hi = round(100 * min(per_field)), round(100 * max(per_field))
        return f"{lo} %" if lo == hi else f"{lo} to {hi} %"

    values.update(
        {
            "trace_growth": f"{traced['growth']['tracemalloc_peak_mb']:.0f}",
            "trace_geometry": f"{traced['geometry']['tracemalloc_peak_mb']:.0f}",
            "pins_total": str(sum(eye["terminals_moved"] for eye in pins["eyes"].values())),
            "pins_min": str(pins["terminals_moved_per_eye"]["min"]),
            "pins_max": str(pins["terminals_moved_per_eye"]["max"]),
            "pins_largest": f"{pins['largest_displacement_um']:.0f}",
            "inside_eyes": words[len(inside)],
            "inside_lo": f"{min(inside):.2f}",
            "inside_hi": f"{max(inside):.2f}",
            "render_rows_added": f"{render_order['rows_with_channels'] - render_order['rows_as_made']:,}",
            "render_07_pixels": f"{frames['07_h']['vessel_pixels']:,}",
            "render_12_pixels": f"{frames['12_h']['vessel_pixels']:,}",
            "render_07_rows": f"{frames['07_h']['pixels_that_differ_with_channels_in_layer_0']:,}",
            "render_12_rows": f"{frames['12_h']['pixels_that_differ_with_channels_in_layer_0']:,}",
            "render_07_seed": f"{frames['07_h']['pixels_that_differ_with_another_labeller_seed']:,}",
            "render_12_seed": f"{frames['12_h']['pixels_that_differ_with_another_labeller_seed']:,}",
            "render_07_quiet": f"{frames['07_h']['pixels_that_differ_with_channels_in_layer_0_random_rules_off']:,}",
            "render_12_quiet": f"{frames['12_h']['pixels_that_differ_with_channels_in_layer_0_random_rules_off']:,}",
            "shared_n3": ms(shared["fields"]["fovea_3mm"]["sites_with_a_vessel_of_each_system"], 0),
            "shared_pass": share_range("both_pass"),
            "shared_one_end": share_range("arterial_end_on_passing_vein", "venous_end_on_passing_artery"),
            "shared_both_end": share_range("both_end"),
        }
    )

    report = text.REPORT.format(**values)
    out = c.RESEARCH / "code_integration.md"
    out.write_text(report)
    print("wrote", out, len(report.splitlines()), "lines")

    # ------------------------------------------------------------------ machine-readable
    def pick(s: dict) -> dict:
        return {k: s[k] for k in ("mean", "sd", "min", "max", "n")}

    def spreads(d: dict) -> dict:
        """The entries of a record that are summaries over eyes."""
        return {
            k: pick(v)
            for k, v in d.items()
            if isinstance(v, dict) and set(v) >= {"mean", "sd", "min", "max", "n"} and k != "seed"
        }

    measurements: dict = {
        "about": "Headline measurements on simulated eyes of vivarium_eye_vessels as the package makes them (default parameters), for the OCTA extension. Each quantity is a per-eye value summarised over the eyes: mean, standard deviation (ddof 1), smallest, largest, n. Lengths in um or mm as the names say; flows in mm^2 of tissue supplied. Distances are to vessel centrelines unless a name says wall.",
        "seeds": {"primary": six["seeds"], "second_set": second["seeds"]},
        "fields": {
            "fovea_3mm": "3 x 3 mm centred on the fovea (0, 0)",
            "fovea_6mm": "6 x 6 mm centred on the fovea",
            "disc_4p5mm": "4.5 x 4.5 mm centred on the centre of the optic disc of the eye",
            "temporal_superior_3mm": "3 x 3 mm centred at (-4.243, +4.243) mm, 6 mm from the fovea at 45 degrees between temporal (-x) and superior (+y)",
        },
        "caveats": [
            f"Seeds 2001 to 2006 are an unusual draw of two traits: the caliber trait averages {six['fields']['eye']['caliber']['mean']:.3f} where eyes of the model average {pop['caliber']['mean']:.3f} ({values['caliber_run6']} % of runs of six consecutive seeds are as high), and all six planned avascular zones are smaller than the population mean. Diameters carry that; positions, lengths, flows and centreline distances do not depend on the caliber trait.",
            "Diameter classes 'average_calibers' divide every diameter by the caliber trait of the eye (and, for veins, by its vein-to-artery trait).",
            "A terminal is a node of the node table without children. Every terminal is the node of a tissue site; the removal of crossings moves 0 to 9 terminals of an eye off their sites (terminals_off_their_sites).",
            "The comparison with real capillary densities in the note is quoted from another note of this research (plexuses.md) and was not checked here; this file holds only what was measured on simulated eyes.",
        ],
        "commit": {"measured_at": "1939139", "line_numbers_also_hold_at": "c632059"},
        "machine": {"cores": 4, "python": platform.python_version(), "numpy": np.__version__},
        "population_traits_seeds_1_to_4000": {k: traits["population"][k] for k in ("caliber", "vein_to_artery", "faz_radius", "faz_planned_area_mm2", "h_macula")},
        "eye_traits": {"six": {k: pick(v) for k, v in six["fields"]["eye"].items()}, "twelve": {k: pick(v) for k, v in twelve["fields"]["eye"].items()}},
        "whole_eye": {"six": {k: pick(v) for k, v in W.items()}, "twelve": {k: pick(v) for k, v in twelve["fields"]["whole_eye"].items()}},
        "per_field": {},
        "state": {},
        "avascular_zone": {},
        "template_of_directions": template,
        "tables_with_extra_rows_seed_2001": {n: {"invariants": tables_x[n]["invariants"], **{k: tables_x[n][k] for k in ("summary", "to_volume_3mm_10um", "render_07_h", "render_12_h", "anatomy_card", "viewer", "component_element_radius") if k in tables_x[n]}} for n in names},
        "z_and_link_experiments_seed_2001": {"veins_at_z_20um": tables_x["veins_at_z_20um"], "links": tables_x["links"], "columns_as_made": tables_x["columns_as_made"]},
        "fundus_drawing_with_thin_rows_in_layer_0_seed_2001": render_order,
        "terminals_off_their_sites": pins,
        "sites_with_a_vessel_of_each_system": {"about": "per field, over the six eyes: the tissue sites that hold a drawn vessel of each system, by whether the arterial and the venous node there end (terminals) or pass", "fields": shared["fields"]},
        "vessel_inside_planned_avascular_zone_mm_by_seed": inside_zone,
        "seeding": seeding,
        "cost": {
            "six": {"growth": spreads(G), "geometry": spreads(Q)},
            "to_volume_seed_2001": volumes,
            "python_allocations_at_peak_mb_seed_2001": {stage: r["tracemalloc_peak_mb"] for stage, r in traced.items()},
        },
        "second_set_check": {},
    }
    for name in FIELDS:
        f, s, x, a = F[name], S[name], X[name], A[name]
        entry = {
            "area_mm2": f["area_mm2"]["mean"],
            "terminals_artery": pick(f["terminals_artery"]),
            "terminals_vein": pick(f["terminals_vein"]),
            "terminals_per_mm2": pick(f["terminals_all_per_mm2"]),
            "nodes_all": pick(f["nodes_all"]),
            "nodes_artery": pick(f["nodes_artery"]),
            "nodes_vein": pick(f["nodes_vein"]),
            "branch_points_artery": pick(f["branch_points_artery"]),
            "branch_points_vein": pick(f["branch_points_vein"]),
            "faz_share_of_field": pick(f["faz_share_of_field"]),
            "disc_share_of_field": pick(f["disc_share_of_field"]),
            "lumen_area_share": pick(f["lumen_area_share"]),
            "lumen_area_share_average_calibers": pick(f["lumen_area_share_average_calibers"]),
            "length_mm_per_mm2": {cls: {who: pick(v) for who, v in d.items()} for cls, d in f["length_mm_per_mm2"].items()},
            "length_mm_per_mm2_average_calibers": {cls: pick(v) for cls, v in f["length_mm_per_mm2_average_calibers"].items()},
            "distance_um_tissue": {key: {stat: pick(v) for stat, v in d.items()} for key, d in f["distance_um_tissue"].items()},
            "distance_um_whole_field": {key: {stat: pick(v) for stat, v in d.items()} for key, d in f["distance_um_field"].items()},
            "artery_vein_crossings": {k: pick(v) for k, v in x.items()},
            "tissue_sites": {k: pick(s[k]) for k in ("sites", "sites_on_disc", "sites_per_mm2", "sites_per_mm2_outside_faz", "equivalent_spacing_um", "mesh_edges", "mesh_edge_length_mm_per_mm2", "site_share_arterial_vessel", "site_share_venous_vessel", "site_share_both", "site_share_neither")},
            "mesh_edge_um": {k: pick(v) for k, v in s["mesh_edge_um"].items()},
            "mesh_edge_occupancy": {k: pick(v) for k, v in s["edge_occupancy"].items()},
            "artery_to_vein_path_through_site_um": {k: pick(v) for k, v in s["artery_to_vein_path_through_site_um"].items()},
            "feeding_node_to_draining_node_um": {k: pick(v) for k, v in s["feeding_node_to_draining_node_um"].items()},
            "with_q_min_0": {k: pick(v) for k, v in a.items()},
        }
        for t in ("artery", "vein"):
            for key in (f"terminal_diameter_um_{t}", f"terminal_diameter_um_{t}_average_calibers", f"terminal_flow_mm2_{t}", f"node_diameter_um_{t}", f"node_flow_mm2_{t}", f"{t}_terminal_to_other_terminal_um", f"{t}_terminal_to_other_vessel_um", f"{t}_terminal_to_own_terminal_um"):
                entry[key] = {stat: pick(v) for stat, v in f[key].items()}
            for key in (f"{t}_terminal_on_other_vessel_site_share", f"{t}_terminal_on_other_terminal_site_share"):
                entry[key] = pick(s[key])
            entry[f"{t}_terminal_mesh_hops_to_other_vessel_share"] = {k: pick(v) for k, v in s[f"{t}_terminal_mesh_hops_to_other_vessel_share"].items()}
            entry[f"hops_to_{t}_vessel_share"] = {k: pick(v) for k, v in s[f"hops_to_{t}_vessel_share"].items()}
            entry[f"{t}_feeder_diameter_um"] = {k: pick(v) for k, v in s[f"{t}_feeder_diameter_um"].items()}
        measurements["per_field"][name] = entry
    measurements["state"] = {
        "sites": spreads(SM["sites"]),
        "state_keys": SM["state_keys"],
        "mesh_keys": SM["mesh_keys"],
        "tree_attributes": SM["tree_attributes"],
        "q_min_mm2": SM["q_min"]["mean"],
        "thinnest_vessel_um": pick(SM["thinnest_vessel_um"]),
        "diameter_at_q_min_um": {k: pick(v) for k, v in SM["diameter_at_q_min_um"].items()},
        "diameter_at_q_min_um_average_eye": float(geometry.diameter_um(geometry.GEOMETRY_PARAMS["q_min"], ARTERY, geometry.parameters(None))),
        "diameter_of_one_site_channel_um_average_eye": float(geometry.diameter_um(SM["channels"]["artery"]["sub_threshold_flow_mm2"]["median"]["mean"], ARTERY, geometry.parameters(None))),
        "diameter_of_three_site_terminal_um_average_eye": float(geometry.diameter_um(3 * SM["channels"]["artery"]["sub_threshold_flow_mm2"]["median"]["mean"], ARTERY, geometry.parameters(None))),
        "channels_below_q_min": {
            t: {
                "vessel_sites": pick(d["vessel_sites"]),
                "channels": pick(d["sub_threshold_channels"]),
                "share_of_sites": pick(d["sub_threshold_share_of_sites"]),
                "length_mm": pick(d["sub_threshold_length_mm"]),
                "flow_mm2": {k: pick(v) for k, v in d["sub_threshold_flow_mm2"].items()},
                "caliber_law_um": {k: pick(v) for k, v in d["sub_threshold_caliber_law_um"].items()},
                "channel_length_um": {k: pick(v) for k, v in d["sub_threshold_channel_length_um"].items()},
                "channels_to_the_vessel": {k: pick(v) for k, v in d["hops_to_vessel"].items()},
            }
            for t, d in SM["channels"].items()
        },
        "node_displacement_from_site_um": {cls: {k: pick(v) for k, v in d.items()} for cls, d in disp.items()},
        "with_q_min_0": spreads(six["all_channels"]),
        "artery_vein_crossings_whole_eye": pick(six["crossings"]["whole_eye_crossings"]),
    }

    def faz_block(z: dict) -> dict:
        return {
            "planned_area_mm2": pick(z["planned_area_mm2"]),
            "planned_equivalent_radius_mm": pick(z["planned_equivalent_radius_mm"]),
            "fovea_to_nearest_um": {k: pick(v) for k, v in z["fovea_to_nearest_um"].items()},
            "sites_within_100um_of_outline": pick(z["sites_within_100um_of_outline"]),
            "nearest_site_beyond_outline_um": pick(z["site_minus_outline_um_min"]),
            "innermost_vessel_beyond_outline_um_by_10_degree_sector": {k: pick(v) for k, v in z["vessel_outline_10deg"]["minus_planned_um"].items()},
            "area_inside_innermost_vessels_mm2": pick(z["vessel_outline_10deg"]["area_mm2"]),
            "equivalent_radius_of_that_area_mm": pick(z["vessel_outline_10deg"]["equivalent_radius_mm"]),
            "vessel_inside_planned_outline_mm": pick(z["vessel_inside_planned_outline_mm"]),
            "by_direction": {name: spreads(d) for name, d in z["by_direction"].items()},
        }

    measurements["avascular_zone"] = {"six": faz_block(Z), "twelve": faz_block(Z12), "angiography_area_mm2_quoted_in_docs_model_md": [0.25, 0.28]}
    for label, source in (("six", six), ("second_six", second)):
        ff_ = source["fields"]["fields"]
        measurements["second_set_check"][label] = {
            "caliber_trait": pick(source["fields"]["eye"]["caliber"]),
            "faz_radius_mm": pick(source["fields"]["eye"]["faz_radius"]),
            **{f"{name}_distance_to_nearest_vessel_um_median": pick(ff_[name]["distance_um_tissue"]["any"]["median"]) for name in FIELDS},
            **{f"{name}_distance_to_nearest_vessel_um_p99": pick(ff_[name]["distance_um_tissue"]["any"]["p99"]) for name in FIELDS},
            **{f"{name}_length_mm_per_mm2": pick(ff_[name]["length_mm_per_mm2"]["total"]["all"]) for name in FIELDS},
            **{f"{name}_terminals_per_mm2": pick(ff_[name]["terminals_all_per_mm2"]) for name in FIELDS},
            "fovea_to_nearest_vessel_um": pick(source["faz"]["fovea_to_nearest_um"]["any"]),
            "growth_s": pick(source["cost"]["growth"]["growth_s"]),
            "geometry_s": pick(source["cost"]["geometry"]["geometry_s"]),
        }
    # the headline numbers once more, flat: mean over the six eyes, smallest and largest eye
    def mm(s: dict, digits: int = 3) -> dict:
        return {k: float(f"{s[k]:.{digits + 2}g}") for k in ("mean", "min", "max")}

    headline: dict = {"about": "mean over seeds 2001 to 2006, smallest and largest eye", "per_field": {}}
    for name in FIELDS:
        f, s, x, a = F[name], S[name], X[name], A[name]
        tissue = f["distance_um_tissue"]
        headline["per_field"][name] = {
            "terminals_artery": mm(f["terminals_artery"]),
            "terminals_vein": mm(f["terminals_vein"]),
            "terminals_per_mm2": mm(f["terminals_all_per_mm2"]),
            "nodes": mm(f["nodes_all"]),
            "terminal_diameter_um_median_artery": mm(f["terminal_diameter_um_artery"]["median"]),
            "terminal_diameter_um_median_vein": mm(f["terminal_diameter_um_vein"]["median"]),
            "terminal_diameter_um_median_average_calibers": mm(f["terminal_diameter_um_artery_average_calibers"]["median"]),
            "terminal_flow_mm2_median": mm(f["terminal_flow_mm2_artery"]["median"]),
            "artery_terminal_to_nearest_vein_terminal_um_median": mm(f["artery_terminal_to_other_terminal_um"]["median"]),
            "vein_terminal_to_nearest_artery_terminal_um_median": mm(f["vein_terminal_to_other_terminal_um"]["median"]),
            "artery_terminal_to_nearest_vein_um_median": mm(f["artery_terminal_to_other_vessel_um"]["median"]),
            "vein_terminal_to_nearest_artery_um_median": mm(f["vein_terminal_to_other_vessel_um"]["median"]),
            "artery_terminals_on_a_site_of_a_venous_vessel_share": mm(s["artery_terminal_on_other_vessel_site_share"]),
            "vein_terminals_on_a_site_of_an_arterial_vessel_share": mm(s["vein_terminal_on_other_vessel_site_share"]),
            "tissue_to_nearest_vessel_um": {k: mm(tissue["any"][k]) for k in ("median", "p90", "p99", "max")},
            "tissue_to_nearest_artery_um": {k: mm(tissue["artery"][k]) for k in ("median", "p90", "p99", "max")},
            "tissue_to_nearest_vein_um": {k: mm(tissue["vein"][k]) for k in ("median", "p90", "p99", "max")},
            "vessel_length_mm_per_mm2": {cls: mm(f["length_mm_per_mm2"][cls]["all"]) for cls in ("lt15", "15to30", "30to60", "gt60", "total")},
            "vessel_length_mm_per_mm2_average_calibers": {cls: mm(f["length_mm_per_mm2_average_calibers"][cls]) for cls in ("lt15", "15to30", "30to60", "gt60")},
            "artery_vein_crossings": mm(x["crossings"]),
            "tissue_sites_per_mm2": mm(s["sites_per_mm2_outside_faz"]),
            "site_spacing_um": mm(s["equivalent_spacing_um"]),
            "mesh_edges_mm_per_mm2": mm(s["mesh_edge_length_mm_per_mm2"]),
            "perfused_channels_mm_per_mm2": mm(s["edge_occupancy"]["edges_with_any_channel_mm_per_mm2"]),
            "arteriole_site_venule_path_um_median": mm(s["artery_to_vein_path_through_site_um"]["median"]),
            "with_q_min_0_vessel_length_mm_per_mm2": mm(a["length_mm_per_mm2"]),
            "with_q_min_0_tissue_to_nearest_vessel_um_median": mm(a["distance_um_tissue_median"]),
        }
    headline["whole_eye"] = {
        "nodes": mm(W["nodes"]),
        "vessel_length_mm": mm(W["length_mm"]),
        "terminals_artery": mm(W["terminals_artery"]),
        "terminals_vein": mm(W["terminals_vein"]),
        "thinnest_vessel_um": mm(W["min_diameter_um"]),
        "widest_vessel_um": mm(W["max_diameter_um"]),
        "tissue_sites": mm(SM["sites"]["all"]),
        "mesh_edges": mm(SM["sites"]["mesh_edges"]),
        "channels_below_q_min_artery": mm(ch_a["sub_threshold_channels"]),
        "channels_below_q_min_vein": mm(ch_v["sub_threshold_channels"]),
        "artery_vein_crossings": mm(six["crossings"]["whole_eye_crossings"]),
        "q_min_mm2": SM["q_min"]["mean"],
    }
    headline["avascular_zone"] = {
        "planned_radius_mm": mm(six["fields"]["eye"]["faz_radius"]),
        "planned_area_mm2": mm(Z["planned_area_mm2"]),
        "planned_radius_mm_4000_seeds": {k: pop["faz_radius"][k] for k in ("mean", "sd", "min", "max")},
        "planned_area_mm2_4000_seeds": {k: pop["faz_planned_area_mm2"][k] for k in ("mean", "sd", "min", "max")},
        "fovea_to_nearest_vessel_um": mm(Z["fovea_to_nearest_um"]["any"]),
        "fovea_to_nearest_vessel_um_twelve_eyes": mm(Z12["fovea_to_nearest_um"]["any"]),
        "area_inside_innermost_vessels_mm2": mm(Z["vessel_outline_10deg"]["area_mm2"]),
        "innermost_vessel_beyond_outline_um_median_of_sectors": mm(Z["vessel_outline_10deg"]["minus_planned_um"]["median"]),
    }
    headline["cost"] = {
        "growth_s": mm(G["growth_s"]),
        "geometry_s": mm(Q["geometry_s"]),
        "growth_peak_rss_mb": mm(G["rss_peak_mb"]),
        "geometry_peak_rss_mb": mm(Q["rss_peak_mb"]),
        "interpreter_with_imports_rss_mb": six["cost"]["rss_after_import_mb"]["mean"],
        "steps": mm(G["steps"]),
    }
    measurements = {"about": measurements.pop("about"), "headline": headline, **measurements}

    out_json = c.RESEARCH / "code_measurements.json"
    with open(out_json, "w") as f:
        json.dump(measurements, f, indent=1, default=float)
    print("wrote", out_json, f"{out_json.stat().st_size / 1024:.0f} kB")


if __name__ == "__main__":
    main()
