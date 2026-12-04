"""Measurement 8, and the check that the drawn vessels of every network are the node table.

In the 3 x 3 mm field at the fovea: crossings of an artery and a vein in projection by the
calibre of the thinner vessel; bifurcations of vessels a grader would see; arterioles and
venules that cross circles of 0.6 and 1.2 mm radius about the fovea; and what a network does
with depth where a drawn artery and a drawn vein cross.

Against: ROSE-O junction labels (39 real 3 x 3 mm images): 17.2 +- 8.5 crossings (median 16,
4 to 37) and 80.5 +- 18.7 bifurcations per image; nine in ten marks lie on a vessel whose label
is 3 pixels (30 um) wide or more, and at six in ten the thinnest branch is a line of 1 or 2
pixels (rose_o_junctions.py, rose_o_branches.py). About 9 arteriole-venule pairs cross a circle
of 1.2 mm about the fovea in histology (Yu 2010), about 7 on OCTA (Bonnin 2015). At a crossing
the artery lies on top in about 70 % (temporal 74 %, nasal 60 %; Feist 1992).

Crossings nearer than 15 um to each other are one crossing. A bifurcation is a node at which
three or more vessels of at least t um meet, the widest of at least T um.
"""

from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

import crossings as cr
import netlib as nl
from paths import DESIGNS, WORK
from synthetic import make_net

FIELD = 1.5
THIN_CLASSES = [(0, 10), (10, 12), (12, 15), (15, 20), (20, 400)]
BIFURCATION_RULES = [(15, 0), (15, 10), (15, 12), (15, 15), (20, 0), (20, 10), (20, 15), (12, 0), (0, 0)]


def eye_net(seed: int) -> nl.Net:
    table = pd.read_parquet(WORK / "eyes" / f"eye{seed}_nodes.parquet")
    position = pd.Series(np.arange(len(table)), index=table.index)
    child = table[table["parent"] >= 0]
    a = position.loc[child["parent"].to_numpy()].to_numpy()
    b = position.loc[child.index].to_numpy()
    xy = table[["x", "y"]].to_numpy(float)
    return make_net(xy, np.zeros(len(table)), a, b, child["radius"].to_numpy(float), kind=child["vtype"].to_numpy(int), bed=1, role=0)


def crossing_table(net: nl.Net, arteries: np.ndarray, veins: np.ndarray, with_depth: bool = False) -> tuple[dict, dict]:
    ia_all, iv_all = np.flatnonzero(arteries), np.flatnonzero(veins)
    near = lambda idx: idx[(np.abs((net.x[net.a[idx]] + net.x[net.b[idx]]) / 2) < FIELD + 0.2) & (np.abs((net.y[net.a[idx]] + net.y[net.b[idx]]) / 2) < FIELD + 0.2)]  # noqa: E731
    ia_all, iv_all = near(ia_all), near(iv_all)
    if len(ia_all) == 0 or len(iv_all) == 0:
        return {"crossings": 0}, {}
    i, j, t, u, px, py = cr.cross_points(
        net.x[net.a[ia_all]], net.y[net.a[ia_all]], net.x[net.b[ia_all]], net.y[net.b[ia_all]],
        net.x[net.a[iv_all]], net.y[net.a[iv_all]], net.x[net.b[iv_all]], net.y[net.b[iv_all]],
    )
    inside = (np.abs(px) <= FIELD) & (np.abs(py) <= FIELD)
    i, j, t, u, px, py = i[inside], j[inside], t[inside], u[inside], px[inside], py[inside]
    sa, sv = ia_all[i], iv_all[j]
    da, dv = net.diameter_um[sa], net.diameter_um[sv]
    thin = np.minimum(da, dv)
    label = cr.clusters(px, py, 0.015)
    n = int(label.max() + 1) if len(label) else 0
    # one crossing per group: the member whose thinner vessel is widest
    order = np.lexsort((-thin, label))
    first = order[np.concatenate([[True], label[order][1:] != label[order][:-1]])] if n else np.zeros(0, int)
    thin_c = thin[first]
    thick_c = np.maximum(da, dv)[first]
    drawn_a, drawn_v = net.tree[sa][first], net.tree[sv][first]
    out = {
        "segment_pairs_that_cross": int(len(px)),
        "crossings": n,
        "by_calibre_of_the_thinner_vessel_um": {f"{lo}-{hi}": int(((thin_c >= lo) & (thin_c < hi)).sum()) for lo, hi in THIN_CLASSES},
        "thinner_vessel_at_least_um": {str(v): int((thin_c >= v).sum()) for v in (10, 12, 15, 20)},
        "wider_at_least_15_and_thinner_at_least_10um": int(((thick_c >= 15) & (thin_c >= 10)).sum()),
        "wider_at_least_20_and_thinner_at_least_10um": int(((thick_c >= 20) & (thin_c >= 10)).sum()),
        "wider_at_least_20um_any_thinner": int((thick_c >= 20).sum()),
        "both_drawn": int((drawn_a & drawn_v).sum()),
        "one_drawn": int((drawn_a ^ drawn_v).sum()),
        "neither_drawn": int((~drawn_a & ~drawn_v).sum()),
    }
    depth = {}
    if with_depth and n:
        za = net.depth[net.a[sa]] + t * (net.depth[net.b[sa]] - net.depth[net.a[sa]])
        zv = net.depth[net.a[sv]] + u * (net.depth[net.b[sv]] - net.depth[net.a[sv]])
        gap = np.abs(za - zv)[first] - (net.radius[sa] + net.radius[sv])[first]
        on_top = (za < zv)[first]
        depth = {
            "crossings": n,
            "artery_on_top_share": float(on_top.mean()),
            "lumens_run_through_each_other_share": float((gap < 0).mean()),
            "lumens_run_through_each_other": int((gap < 0).sum()),
            "gap_between_the_walls_um_median": float(1000 * np.median(gap)),
            "gap_um_p5": float(1000 * np.quantile(gap, 0.05)),
            "gap_um_min": float(1000 * gap.min()),
            "deeper_vessel_centre_depth_um_p95": float(1000 * np.quantile(np.maximum(za, zv)[first], 0.95)),
            "deeper_vessel_centre_depth_um_max": float(1000 * np.maximum(za, zv)[first].max()),
            "both_at_least_15um": {
                "crossings": int((thin_c >= 15).sum()),
                "artery_on_top_share": float(on_top[thin_c >= 15].mean()) if (thin_c >= 15).any() else None,
                "lumens_run_through_each_other": int((gap[thin_c >= 15] < 0).sum()),
            },
        }
    return out, depth


def bifurcations(net: nl.Net, vessel: np.ndarray) -> dict:
    out = {}
    in_field = (np.abs(net.x) <= FIELD) & (np.abs(net.y) <= FIELD)
    for widest, least in BIFURCATION_RULES:
        sub = vessel & (net.diameter_um >= least)
        idx = np.flatnonzero(sub)
        degree = np.bincount(np.concatenate([net.a[idx], net.b[idx]]), minlength=net.n_nodes)
        top = np.zeros(net.n_nodes)
        np.maximum.at(top, net.a[idx], net.diameter_um[idx])
        np.maximum.at(top, net.b[idx], net.diameter_um[idx])
        out[f"widest_at_least_{widest}um_every_branch_at_least_{least}um"] = int((in_field & (degree >= 3) & (top >= widest)).sum())
    return out


def circle_counts(net: nl.Net, vessel: np.ndarray) -> dict:
    out = {}
    ra, rb = np.hypot(net.x[net.a], net.y[net.a]), np.hypot(net.x[net.b], net.y[net.b])
    for radius in (0.6, 1.2):
        crosses = vessel & (np.minimum(ra, rb) < radius) & (np.maximum(ra, rb) >= radius)
        row = {}
        for kind, name in ((1, "arteries"), (2, "veins")):
            mine = crosses & (net.kind == kind)
            row[name] = {"all": int(mine.sum())} | {f"at_least_{t}um": int((mine & (net.diameter_um >= t)).sum()) for t in (10, 12, 15, 20, 30)}
            row[name]["lumen_um_median"] = float(np.median(net.diameter_um[mine])) if mine.any() else None
        out[f"radius_{radius}mm"] = row
    return out


def length_by_class(net: nl.Net, vessel: np.ndarray) -> dict:
    p = nl.pieces(net, vessel)
    inside = (np.abs(p.x) <= FIELD) & (np.abs(p.y) <= FIELD)
    d = net.diameter_um[p.seg]
    area = (2 * FIELD) ** 2
    return {"all": float(p.len2[inside].sum() / area)} | {f"{lo}-{hi}um": float(p.len2[inside & (d >= lo) & (d < hi)].sum() / area) for lo, hi in ((0, 10), (10, 15), (15, 20), (20, 30), (30, 60), (60, 400))}


def same_as_table(net: nl.Net, eye: nl.Net) -> dict:
    """Are the drawn vessels of the network the rows of the node table: place and lumen."""
    pe = nl.pieces(eye, None, step=0.001)
    near = (np.abs(pe.x) < FIELD + 0.5) & (np.abs(pe.y) < FIELD + 0.5)
    tree = cKDTree(np.column_stack([pe.x[near], pe.y[near]]))
    radius_e = eye.radius[pe.seg][near]
    kind_e = eye.kind[pe.seg][near]
    pn = nl.pieces(net, net.tree, step=0.001)
    inside = (np.abs(pn.x) <= FIELD) & (np.abs(pn.y) <= FIELD)
    dist, idx = tree.query(np.column_stack([pn.x[inside], pn.y[inside]]))
    dr = np.abs(net.radius[pn.seg][inside] - radius_e[idx])
    dk = net.kind[pn.seg][inside] != kind_e[idx]
    # the other way: is every piece of the node table in the field in the network
    tree_n = cKDTree(np.column_stack([pn.x, pn.y]))
    inside_e = (np.abs(pe.x) <= FIELD) & (np.abs(pe.y) <= FIELD)
    dist_back, _ = tree_n.query(np.column_stack([pe.x[inside_e], pe.y[inside_e]]))
    return {
        "drawn_length_in_field_mm": float(pn.len2[inside].sum()),
        "node_table_length_in_field_mm": float(pe.len2[inside_e].sum()),
        "farthest_drawn_piece_from_the_node_table_um": float(1000 * dist.max()),
        "share_of_drawn_length_more_than_1um_from_the_node_table": float(pn.len2[inside][dist > 0.001].sum() / pn.len2[inside].sum()),
        "share_of_drawn_length_with_another_lumen (by more than 0.01 um)": float(pn.len2[inside][(dr > 5e-6) & (dist < 0.0015)].sum() / pn.len2[inside].sum()),
        "share_of_drawn_length_with_another_type": float(pn.len2[inside][dk & (dist < 0.0005)].sum() / pn.len2[inside].sum()),
        "farthest_piece_of_the_node_table_from_the_network_um": float(1000 * dist_back.max()),
        "share_of_node_table_length_missing_from_the_network (more than 2 um away)": float(pe.len2[inside_e][dist_back > 0.002].sum() / pe.len2[inside_e].sum()),
    }


def measure(net: nl.Net, eye: nl.Net) -> dict:
    drawn = net.tree
    labelled = np.isin(net.kind, (1, 2))
    added = labelled & ~drawn
    out: dict = {}
    out["drawn_vessels_are_the_node_table"] = same_as_table(net, eye)
    out["length_mm_per_mm2"] = {"drawn": length_by_class(net, drawn), "not_drawn_labelled_artery": length_by_class(net, added & (net.kind == 1)), "not_drawn_labelled_vein": length_by_class(net, added & (net.kind == 2))}
    c_drawn, depth = crossing_table(net, drawn & (net.kind == 1), drawn & (net.kind == 2), with_depth=True)
    c_all, _ = crossing_table(net, labelled & (net.kind == 1), labelled & (net.kind == 2))
    out["artery_vein_crossings"] = {"drawn_vessels": c_drawn, "all_vessels_labelled_artery_or_vein": c_all}
    out["depth_where_a_drawn_artery_and_vein_cross"] = depth
    out["bifurcations"] = {"drawn_vessels": bifurcations(net, drawn), "all_vessels_labelled_artery_or_vein": bifurcations(net, labelled)}
    out["crossing_circles_about_the_fovea"] = {"drawn_vessels": circle_counts(net, drawn), "all_vessels_labelled_artery_or_vein": circle_counts(net, labelled), "all_vessels_of_10um_or_more_whatever_the_label": circle_counts_any(net)}
    return out


def circle_counts_any(net: nl.Net) -> dict:
    out = {}
    ra, rb = np.hypot(net.x[net.a], net.y[net.a]), np.hypot(net.x[net.b], net.y[net.b])
    for radius in (0.6, 1.2):
        crosses = (np.minimum(ra, rb) < radius) & (np.maximum(ra, rb) >= radius) & (net.bed != 4)
        out[f"radius_{radius}mm"] = {f"at_least_{t}um": int((crosses & (net.diameter_um >= t)).sum()) for t in (10, 12, 15, 20)} | {"superficial_slab (beds 0 and 1) at_least_10um": int((crosses & (net.diameter_um >= 10) & (net.bed <= 1)).sum())}
    return out


def main() -> None:
    path = WORK / "m8.json"
    result = json.loads(path.read_text()) if path.exists() else {}
    result.setdefault("node_table", {})
    eyes = {}
    for seed in (2001, 57):
        eye = eye_net(seed)
        eyes[seed] = eye
        everything = np.ones(eye.n_segments, bool)
        c, _ = crossing_table(eye, eye.kind == 1, eye.kind == 2)
        result["node_table"][f"eye_{seed}"] = {
            "length_mm_per_mm2": length_by_class(eye, everything),
            "artery_vein_crossings": c,
            "bifurcations": bifurcations(eye, everything),
            "crossing_circles_about_the_fovea": circle_counts(eye, everything),
            "tips_in_field": int(((np.abs(eye.x) <= FIELD) & (np.abs(eye.y) <= FIELD) & (eye.degree() == 1)).sum()),
        }
        print("node table", seed, json.dumps(result["node_table"][f"eye_{seed}"])[:1500])
    for design in [a for a in sys.argv[1:] if a in DESIGNS] or DESIGNS:
        result.setdefault(design, {})
        for name, seed in (("fovea3_2001", 2001), ("fovea3_57", 57)):
            net = nl.load(design, name)
            result[design][name] = measure(net, eyes[seed])
            r = result[design][name]
            print(design, name)
            print("   same:", r["drawn_vessels_are_the_node_table"])
            print("   crossings drawn:", r["artery_vein_crossings"]["drawn_vessels"])
            print("   crossings all:", r["artery_vein_crossings"]["all_vessels_labelled_artery_or_vein"])
            print("   depth:", r["depth_where_a_drawn_artery_and_vein_cross"])
            print("   bifurcations:", r["bifurcations"])
            print("   circles:", json.dumps(r["crossing_circles_about_the_fovea"])[:900])
            print("   length:", json.dumps(nl.rounded(r["length_mm_per_mm2"], 3)))
    path.write_text(json.dumps(nl.rounded(result), indent=1) + "\n")


if __name__ == "__main__":
    main()
