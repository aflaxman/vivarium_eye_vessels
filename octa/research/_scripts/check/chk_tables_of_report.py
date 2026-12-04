"""Every cell of the per-field tables of code_integration.md against my own six-eye means.

The report's tables are parsed from the markdown; my numbers come from out/eye_<seed>.json
(my code). Rows for which I have no measurement of my own are taken from the author's
per-eye records and marked "(author's per-eye records, aggregated here)".
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPORT = HERE.parent.parent / "code_integration.md"
AUTHOR = HERE.parent / "cache"
FIELDS = ("fovea_3mm", "fovea_6mm", "disc_4p5mm", "temporal_superior_3mm")
SIX = (2001, 2002, 2003, 2004, 2005, 2006)
SECOND = (2007, 2008, 2009, 2010, 2011, 2012)
TWELVE = SIX + SECOND

MINE = {s: json.load(open(HERE / "out" / f"eye_{s}.json")) for s in TWELVE}
THEIRS = {
    s: {k: json.load(open(AUTHOR / f"{k}_{s}.json")) for k in ("fields", "state_measure", "faz", "crossings", "all_channels")}
    for s in TWELVE
}


def get(d, path):
    for key in path:
        d = d[key]
    return d


def ser(path, seeds=SIX, source=MINE):
    return np.array([get(source[s], path) for s in seeds], dtype=float)


def mmm(path, seeds=SIX, scale=1.0, source=MINE):
    v = ser(path, seeds, source) * scale
    return [v.mean(), v.min(), v.max()]


def mean(path, seeds=SIX, scale=1.0, source=MINE):
    return [float(ser(path, seeds, source).mean() * scale)]


def tables():
    lines = REPORT.read_text().split("\n")
    out, cur = [], None
    for line in lines:
        if line.startswith("|"):
            if cur is None:
                cur = []
                out.append(cur)
            cur.append([c.strip() for c in line.strip().strip("|").split("|")])
        else:
            cur = None
    return out


NUMBER = re.compile(r"(?<![\w.])-?\d+(?:\.\d+)?")


def numbers(cell: str):
    found = []
    for m in NUMBER.finditer(cell.replace(",", "")):
        text = m.group(0)
        decimals = len(text.split(".")[1]) if "." in text else 0
        found.append((float(text), decimals))
    return found


def check(table_index, rows, slack=None, title=""):
    """rows: list of (label fragment, function(field) -> list of numbers, extra slack)."""
    table = tables()[table_index][2:]
    problems, compared = [], 0
    for k, (fragment, fn, extra) in enumerate(rows):
        if fn is None:
            continue
        cells = table[k]
        label = cells[0]
        if fragment.lower() not in label.lower():
            problems.append(f"   row {k}: expected a label with {fragment!r}, found {label!r}")
            continue
        for column, field in enumerate(FIELDS):
            theirs = numbers(cells[1 + column])
            mine = fn(field)
            if len(theirs) != len(mine):
                problems.append(f"   {label} | {field}: {len(theirs)} numbers in the report, {len(mine)} here: {cells[1 + column]} vs {mine}")
                continue
            for (value, decimals), own in zip(theirs, mine):
                compared += 1
                tolerance = 0.5 * 10.0 ** (-decimals) * 1.02 + extra
                if not abs(value - own) <= tolerance:
                    problems.append(f"   {label} | {field}: report {value:g}, here {own:.5g}  (cell: {cells[1 + column]})")
    print(f"{title}: {compared} numbers compared, {len(problems)} differ")
    for line in problems:
        print(line)
    return compared, problems


F = lambda *path: (lambda field: ("fields", field) + path)


def stat(v, key, field, kind="mmm", seeds=SIX):
    return mmm(("fields", field, key, v), seeds)


def table_1_1():
    def term_diam(vt):
        def fn(field):
            med = ser(("fields", field, f"terminal_diameter_um_{vt}", "median"))
            lo = ser(("fields", field, f"terminal_diameter_um_{vt}", "min"))
            hi = ser(("fields", field, f"terminal_diameter_um_{vt}", "max"))
            return [med.mean(), lo.min(), hi.max()]
        return fn

    def term_flow(vt):
        def fn(field):
            med = ser(("fields", field, f"terminal_flow_mm2_{vt}", "median"))
            lo = ser(("fields", field, f"terminal_flow_mm2_{vt}", "min"))
            hi = ser(("fields", field, f"terminal_flow_mm2_{vt}", "max"))
            return [med.mean(), lo.min(), hi.max()]
        return fn

    def node_diam(vt):
        def fn(field):
            med = ser(("fields", field, f"node_diameter_um_{vt}", "median"))
            p90 = ser(("fields", field, f"node_diameter_um_{vt}", "p90"))
            hi = ser(("fields", field, f"node_diameter_um_{vt}", "max"))
            return [med.mean(), p90.mean(), hi.mean(), hi.min(), hi.max()]
        return fn

    def node_flow(vt):  # from the author's per-eye records
        def fn(field):
            med = ser(("fields", "fields", field, f"node_flow_mm2_{vt}", "median"), source=THEIRS)
            hi = ser(("fields", "fields", field, f"node_flow_mm2_{vt}", "max"), source=THEIRS)
            return [med.mean(), hi.mean(), hi.min(), hi.max()]
        return fn

    rows = [
        ("Area", lambda f: [MINE[2001]["fields"][f]["area_mm2"]], 0),
        ("Arterial terminals", lambda f: mmm(("fields", f, "terminals_artery")), 0),
        ("Venous terminals", lambda f: mmm(("fields", f, "terminals_vein")), 0),
        ("Terminals per mm^2", lambda f: mmm(("fields", f, "terminals_per_mm2")), 0),
        ("All nodes", lambda f: mmm(("fields", f, "nodes_all")), 0),
        ("arterial", lambda f: mmm(("fields", f, "nodes_artery")), 0),
        ("venous", lambda f: mmm(("fields", f, "nodes_vein")), 0),
        ("Branch points, arterial", lambda f: mmm(("fields", f, "branch_points_artery")), 0),
        ("Branch points, venous", lambda f: mmm(("fields", f, "branch_points_vein")), 0),
        ("Arterial terminals, diameter", term_diam("artery"), 0),
        ("Venous terminals, diameter", term_diam("vein"), 0),
        ("Arterial terminals, flow", term_flow("artery"), 0),
        ("Venous terminals, flow", term_flow("vein"), 0),
        ("Arterial nodes, diameter", node_diam("artery"), 0),
        ("Venous nodes, diameter", node_diam("vein"), 0),
        ("Arterial nodes, flow", node_flow("artery"), 0),
        ("Venous nodes, flow", node_flow("vein"), 0),
    ]
    return check(0, rows, title="Table 1.1 terminals and nodes")


def table_1_2():
    def block(v):
        o = "vein" if v == "artery" else "artery"
        return [
            ("nearest", lambda f: mmm(("fields", f, f"{v}_terminal_to_other_terminal_um", "median")), 0.5),
            ("90th", lambda f: mmm(("fields", f, f"{v}_terminal_to_other_terminal_um", "p90")), 0.5),
            ("largest", lambda f: mmm(("fields", f, f"{v}_terminal_to_other_terminal_um", "max")), 0.5),
            ("share that end on the tissue site", lambda f: mmm(("fields", f, f"{v}_terminal_on_other_terminal_site_share"), scale=100), 0),
            ("vessel, um: median", lambda f: mmm(("fields", f, f"{v}_terminal_to_other_vessel_um", "median")), 0.6),
            ("90th", lambda f: mmm(("fields", f, f"{v}_terminal_to_other_vessel_um", "p90")), 0.6),
            ("largest", lambda f: mmm(("fields", f, f"{v}_terminal_to_other_vessel_um", "max")), 0.6),
            ("passes or ends", lambda f: mmm(("fields", f, f"{v}_terminal_on_other_vessel_site_share"), scale=100), 0),
            ("one mesh edge", lambda f: mean(("fields", f, f"{v}_terminal_mesh_hops_to_other_vessel_share", "1"), scale=100) + mean(("fields", f, f"{v}_terminal_mesh_hops_to_other_vessel_share", "2"), scale=100), 0),
            ("other", lambda f: mmm(("fields", f, f"{v}_terminal_to_own_terminal_um", "median")), 0.5),
        ]
    return check(1, block("artery") + block("vein"), title="Table 1.2 from each terminal to the other system")


def table_1_3():
    def d(which, statname, extra=0.6):
        return lambda f: mmm(("fields", f, "distance_um", "tissue", which, statname))
    rows = [
        ("nearest vessel, um: median", d("any", "median"), 0.6),
        ("90th", d("any", "p90"), 0.6),
        ("99th", d("any", "p99"), 0.6),
        ("largest", d("any", "max"), 1.0),
        ("nearest artery", d("artery", "median"), 0.6),
        ("90th", d("artery", "p90"), 0.6),
        ("99th", d("artery", "p99"), 0.6),
        ("largest", d("artery", "max"), 1.0),
        ("nearest vein", d("vein", "median"), 0.6),
        ("90th", d("vein", "p90"), 0.6),
        ("99th", d("vein", "p99"), 0.6),
        ("largest", d("vein", "max"), 1.0),
        ("plus", d("artery_plus_vein", "median"), 1.0),
        ("99th", d("artery_plus_vein", "p99"), 2.0),
        ("wall", lambda f: mmm(("fields", f, "distance_um", "tissue", "wall_of_nearest_centreline_median")), 0.6),
        ("more than 25", lambda f: mmm(("fields", f, "distance_um", "tissue", "share_farther_than_um", "25"), scale=100), 0.2),
        ("more than 50", lambda f: mmm(("fields", f, "distance_um", "tissue", "share_farther_than_um", "50"), scale=100), 0.2),
        ("more than 75", lambda f: mmm(("fields", f, "distance_um", "tissue", "share_farther_than_um", "75"), scale=100), 0.2),
        ("more than 100", lambda f: mmm(("fields", f, "distance_um", "tissue", "share_farther_than_um", "100"), scale=100), 0.2),
        ("more than 150", lambda f: mmm(("fields", f, "distance_um", "tissue", "share_farther_than_um", "150"), scale=100), 0.05),
        ("Whole field", lambda f: mmm(("fields", f, "distance_um", "whole_field", "any", "p99")), 1.0),
        ("Whole field: largest", lambda f: mmm(("fields", f, "distance_um", "whole_field", "any", "max")), 1.0),
        ("inside the planned", lambda f: mean(("fields", f, "distance_um", "faz_share_of_field"), scale=100) + mean(("fields", f, "distance_um", "disc_share_of_field"), scale=100), 0),
    ]
    return check(2, rows, title="Table 1.3 the gap")


def table_1_4():
    L = lambda *p: (lambda f: mmm(("fields", f, "length_mm_per_mm2") + p))
    rows = [
        ("Thinner than 15", L("as_drawn", "lt15", "all"), 0.001),
        ("15 to 30", L("as_drawn", "15to30", "all"), 0.001),
        ("30 to 60", L("as_drawn", "30to60", "all"), 0.001),
        ("Wider than 60", L("as_drawn", "gt60", "all"), 0.001),
        ("All vessels", L("total", "all"), 0.001),
        ("arteries", L("total", "artery"), 0.001),
        ("veins", L("total", "vein"), 0.001),
        ("average eye: thinner than 15", L("average_calibers", "lt15"), 0.001),
        ("15 to 30", L("average_calibers", "15to30"), 0.001),
        ("30 to 60", L("average_calibers", "30to60"), 0.001),
        ("wider than 60", L("average_calibers", "gt60"), 0.001),
        ("Lumen in projection", lambda f: mmm(("fields", f, "length_mm_per_mm2", "lumen_area_share"), scale=100), 0.01),
        ("average eye", lambda f: mmm(("fields", f, "length_mm_per_mm2", "lumen_area_share_average_calibers"), scale=100), 0.01),
    ]
    return check(3, rows, title="Table 1.4 vessel length per area")


def table_1_5():
    C = lambda key: (lambda f: mmm(("crossings", "fields", f, key)))
    rows = [
        ("Crossings", C("crossings_proper"), 0),
        ("per mm^2", C("per_mm2"), 0),
        ("thinner of the two under 15", C("thinner_lt15"), 0),
        ("15 to 30", C("thinner_15to30"), 0),
        ("both 30", C("both_ge30"), 0),
        ("both under 15", C("both_lt15"), 0),
        ("overlaps", lambda f: mmm(("lumen_overlap_share_of_arterial_length", f), scale=100), 0),
    ]
    return check(4, rows, title="Table 1.5 arteries on veins")


def table_2_3():
    S = lambda *p, scale=1.0: (lambda f: mmm(("state", "fields", f) + p, scale=scale))
    M = lambda *p, scale=1.0: (lambda f: mean(("state", "fields", f) + p, scale=scale))
    rows = [
        ("Tissue sites", S("sites"), 0),
        ("nerve head", S("sites_on_disc"), 0),
        ("Sites per mm^2", S("sites_per_mm2_outside_faz"), 0),
        ("Spacing", S("lattice_spacing_um"), 0),
        ("nearest site", S("nearest_site_um_median"), 0),
        ("Mesh edges", S("mesh_edges"), 0),
        ("Length of a mesh edge", lambda f: mean(("state", "fields", f, "mesh_edge_um", "median")) + mean(("state", "fields", f, "mesh_edge_um", "p10")) + mean(("state", "fields", f, "mesh_edge_um", "p90")), 0),
        ("All mesh edges", S("all_edges_mm_per_mm2"), 0),
        ("drawn vessel", S("vessel_edges_mm_per_mm2"), 0),
        ("any perfused", S("channel_edges_mm_per_mm2"), 0),
        ("Share of the edges that hold a channel", S("share_of_edges_with_channel", scale=100), 0),
        ("arterial vessel", lambda f: mean(("state", "fields", f, "share_edges_artery_vessel"), scale=100) + mean(("state", "fields", f, "share_edges_artery_below"), scale=100), 0),
        ("venous vessel", lambda f: mean(("state", "fields", f, "share_edges_vein_vessel"), scale=100) + mean(("state", "fields", f, "share_edges_vein_below"), scale=100), 0),
        ("each system", S("share_of_edges_both_systems", scale=100), 0),
        ("no channel", S("share_of_edges_without_channel", scale=100), 0),
    ]
    return check(7, rows, title="Table 2.3 sites and mesh")


def table_2_4():
    S = lambda *p, scale=1.0: (lambda f: mmm(("state", "fields", f) + p, scale=scale))

    def hops(v):
        return lambda f: sum((mean(("state", "fields", f, f"channels_to_{v}_share", k), scale=100) for k in ("0", "1", "2")), [])

    def feeder(v):
        return lambda f: mean(("state", "fields", f, f"feeder_diameter_um_{v}", "median")) + mean(("state", "fields", f, f"feeder_diameter_um_{v}", "p90"))

    rows = [
        ("arterial vessel", S("sites_on_drawn_artery_share", scale=100), 0),
        ("venous vessel", S("sites_on_drawn_vein_share", scale=100), 0),
        ("each system", S("sites_on_both_share", scale=100), 0),
        ("no drawn vessel", S("sites_on_neither_share", scale=100), 0),
        ("to its arteriole", hops("artery"), 0),
        ("to its venule", hops("vein"), 0),
        ("arteriole that feeds", feeder("artery"), 0),
        ("venule that drains", feeder("vein"), 0),
        ("Path arteriole", S("arteriole_site_venule_path_um", "median"), 0),
        ("90th", S("arteriole_site_venule_path_um", "p90"), 0),
        ("longest", S("arteriole_site_venule_path_um", "max"), 0),
        ("Straight distance", S("feeding_to_draining_node_um", "median"), 0),
        ("90th", S("feeding_to_draining_node_um", "p90"), 0),
    ]
    return check(8, rows, title="Table 2.4 arteriole and venule of every site")


def table_2_5():
    A = lambda *p, scale=1.0: (lambda f: mmm(("all_channels", "fields", f) + p, scale=scale))
    rows = [
        ("Vessel length", A("length_mm_per_mm2"), 0.001),
        ("thinner than 15", A("length_lt15_mm_per_mm2"), 0.001),
        ("Terminals per mm^2", A("terminals_per_mm2"), 0),
        ("median", A("tissue_any", "median"), 0.6),
        ("90th", A("tissue_any", "p90"), 0.6),
        ("99th", A("tissue_any", "p99"), 0.6),
        ("largest", A("tissue_any", "max"), 1.0),
        ("more than 50", A("share_farther_than_50um", scale=100), 0.2),
    ]
    return check(9, rows, title="Table 2.5 every channel drawn")


if __name__ == "__main__":
    total, bad = 0, 0
    for fn in (table_1_1, table_1_2, table_1_3, table_1_4, table_1_5, table_2_3, table_2_4, table_2_5):
        n, problems = fn()
        total += n
        bad += len(problems)
    print(f"TOTAL: {total} numbers of the per-field tables compared, {bad} differ")
