"""Measurement 8 on the node tables of the eight eyes (seeds 2001, 57, 1 to 6): what every design
inherits. In the 3 x 3 mm field at the fovea: crossings of an artery and a vein in projection by
the calibre of the thinner vessel, bifurcations, arterioles and venules crossing circles of 0.6
and 1.2 mm about the fovea; in the parafoveal ring (0.5 to 1.4 mm): thin parts of the trees that
leave a vessel of the threshold or more (the pathways of An 2020), per mm2.

The eyes were grown by the judge with the package (build_cache.py). Writes anatomy_work/m8b.json."""

from __future__ import annotations

import json
import pickle

import numpy as np
from scipy import sparse
from scipy.sparse import csgraph

import m8_trees as m8
import netlib as nl
from paths import WORK
from synthetic import make_net

SEEDS = (2001, 57, 1, 2, 3, 4, 5, 6)
RING = (0.5, 1.4)


def eye_net(seed: int) -> nl.Net:
    with open(WORK / "build" / "cache_shared" / f"eye{seed}.pkl", "rb") as handle:
        _, table = pickle.load(handle)
    position = {node: i for i, node in enumerate(table.index)}
    child = table[table["parent"] >= 0]
    a = np.array([position[p] for p in child["parent"].to_numpy()])
    b = np.array([position[c] for c in child.index])
    xy = table[["x", "y"]].to_numpy(float)
    return make_net(xy, np.zeros(len(table)), a, b, child["radius"].to_numpy(float), kind=child["vtype"].to_numpy(int), bed=1, role=0)


def pathways(net: nl.Net, threshold_um: float) -> dict:
    out = {}
    n = net.n_nodes
    area = np.pi * (RING[1] ** 2 - RING[0] ** 2)
    r = np.hypot(net.x, net.y)
    for kind, name in ((1, "feeding"), (2, "draining")):
        mine = net.kind == kind
        thin = mine & (net.diameter_um < threshold_um)
        thick = mine & ~thin
        on_thick = np.zeros(n, bool)
        on_thick[net.a[thick]] = True
        on_thick[net.b[thick]] = True
        # every thin segment that touches a vessel of the threshold or more starts a pathway
        roots = np.concatenate([net.a[thin][on_thick[net.a[thin]]], net.b[thin][on_thick[net.b[thin]]]])
        out[name] = float(((r[roots] >= RING[0]) & (r[roots] < RING[1])).sum() / area)
    return out


def main() -> None:
    result: dict = {}
    for seed in SEEDS:
        eye = eye_net(seed)
        everything = np.ones(eye.n_segments, bool)
        crossings, _ = m8.crossing_table(eye, eye.kind == 1, eye.kind == 2)
        row = {
            "length_mm_per_mm2": m8.length_by_class(eye, everything),
            "artery_vein_crossings": crossings,
            "bifurcations": m8.bifurcations(eye, everything),
            "crossing_circles_about_the_fovea": m8.circle_counts(eye, everything),
            "pathways_per_mm2_parafoveal_ring": {f"thinner_than_{t}um": pathways(eye, t) for t in (15.0, 20.0, 24.0)},
            "thinnest_lumen_um": float(eye.diameter_um.min()),
        }
        result[str(seed)] = row
        c = row["crossing_circles_about_the_fovea"]
        print(seed, "crossings", crossings["crossings"], "thinner>=15um", crossings["thinner_vessel_at_least_um"]["15"], "| bifurcations widest>=20", row["bifurcations"]["widest_at_least_20um_every_branch_at_least_0um"], "| circle 1.2 mm A/V", c["radius_1.2mm"]["arteries"]["all"], c["radius_1.2mm"]["veins"]["all"], ">=15um", c["radius_1.2mm"]["arteries"]["at_least_15um"], c["radius_1.2mm"]["veins"]["at_least_15um"], "| circle 0.6 mm", c["radius_0.6mm"]["arteries"]["all"], c["radius_0.6mm"]["veins"]["all"], "| pathways<20um", nl.rounded(row["pathways_per_mm2_parafoveal_ring"]["thinner_than_20.0um"], 3))

    def stat(get) -> dict:
        v = np.array([get(result[str(s)]) for s in SEEDS], float)
        return {"mean": float(v.mean()), "sd": float(v.std(ddof=1)), "min": float(v.min()), "max": float(v.max())}

    result["summary_of_8_eyes"] = {
        "crossings": stat(lambda r: r["artery_vein_crossings"]["crossings"]),
        "crossings_thinner_at_least_12um": stat(lambda r: r["artery_vein_crossings"]["thinner_vessel_at_least_um"]["12"]),
        "crossings_thinner_at_least_15um": stat(lambda r: r["artery_vein_crossings"]["thinner_vessel_at_least_um"]["15"]),
        "crossings_thinner_at_least_20um": stat(lambda r: r["artery_vein_crossings"]["thinner_vessel_at_least_um"]["20"]),
        "bifurcations_all": stat(lambda r: r["bifurcations"]["widest_at_least_0um_every_branch_at_least_0um"]),
        "bifurcations_widest_at_least_15um": stat(lambda r: r["bifurcations"]["widest_at_least_15um_every_branch_at_least_0um"]),
        "bifurcations_widest_at_least_20um": stat(lambda r: r["bifurcations"]["widest_at_least_20um_every_branch_at_least_0um"]),
        "bifurcations_every_branch_at_least_15um": stat(lambda r: r["bifurcations"]["widest_at_least_15um_every_branch_at_least_15um"]),
        "arteries_crossing_1.2mm": stat(lambda r: r["crossing_circles_about_the_fovea"]["radius_1.2mm"]["arteries"]["all"]),
        "veins_crossing_1.2mm": stat(lambda r: r["crossing_circles_about_the_fovea"]["radius_1.2mm"]["veins"]["all"]),
        "arteries_crossing_1.2mm_at_least_15um": stat(lambda r: r["crossing_circles_about_the_fovea"]["radius_1.2mm"]["arteries"]["at_least_15um"]),
        "veins_crossing_1.2mm_at_least_15um": stat(lambda r: r["crossing_circles_about_the_fovea"]["radius_1.2mm"]["veins"]["at_least_15um"]),
        "arteries_crossing_1.2mm_at_least_20um": stat(lambda r: r["crossing_circles_about_the_fovea"]["radius_1.2mm"]["arteries"]["at_least_20um"]),
        "veins_crossing_1.2mm_at_least_20um": stat(lambda r: r["crossing_circles_about_the_fovea"]["radius_1.2mm"]["veins"]["at_least_20um"]),
        "arteries_crossing_0.6mm": stat(lambda r: r["crossing_circles_about_the_fovea"]["radius_0.6mm"]["arteries"]["all"]),
        "veins_crossing_0.6mm": stat(lambda r: r["crossing_circles_about_the_fovea"]["radius_0.6mm"]["veins"]["all"]),
        "arteries_crossing_0.6mm_at_least_15um": stat(lambda r: r["crossing_circles_about_the_fovea"]["radius_0.6mm"]["arteries"]["at_least_15um"]),
        "veins_crossing_0.6mm_at_least_15um": stat(lambda r: r["crossing_circles_about_the_fovea"]["radius_0.6mm"]["veins"]["at_least_15um"]),
        "feeding_pathways_thinner_than_20um_per_mm2": stat(lambda r: r["pathways_per_mm2_parafoveal_ring"]["thinner_than_20.0um"]["feeding"]),
        "draining_pathways_thinner_than_20um_per_mm2": stat(lambda r: r["pathways_per_mm2_parafoveal_ring"]["thinner_than_20.0um"]["draining"]),
        "feeding_pathways_thinner_than_15um_per_mm2": stat(lambda r: r["pathways_per_mm2_parafoveal_ring"]["thinner_than_15.0um"]["feeding"]),
        "draining_pathways_thinner_than_15um_per_mm2": stat(lambda r: r["pathways_per_mm2_parafoveal_ring"]["thinner_than_15.0um"]["draining"]),
        "feeding_pathways_thinner_than_24um_per_mm2": stat(lambda r: r["pathways_per_mm2_parafoveal_ring"]["thinner_than_24.0um"]["feeding"]),
        "draining_pathways_thinner_than_24um_per_mm2": stat(lambda r: r["pathways_per_mm2_parafoveal_ring"]["thinner_than_24.0um"]["draining"]),
        "drawn_length_mm_per_mm2": stat(lambda r: r["length_mm_per_mm2"]["all"]),
    }
    print(json.dumps(nl.rounded(result["summary_of_8_eyes"], 3), indent=0))
    (WORK / "m8b.json").write_text(json.dumps(nl.rounded(result), indent=1) + "\n")


if __name__ == "__main__":
    main()
