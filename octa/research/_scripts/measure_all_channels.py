"""What the geometry draws when every perfused channel counts as a vessel (q_min = 0),
and how much of the gap that closes.

The parameter geometry.q_min decides which channels are vessels. With it at 0 the
package's own geometry draws every channel of both trees: still two trees, with the
channels of single tissue sites as their last branches. This script measures that
table in the four fields, by the definitions of measure_fields.py.

Usage: measure_all_channels.py [SEED ...]; writes cache/all_channels_<seed>.json
"""

from __future__ import annotations

import json
import sys
import time

import numpy as np

import common as c
from vivarium_eye_vessels.retina import ARTERY, VEIN, geometry, network

sys.path.insert(0, "/home/user/vivarium_eye_vessels/tests")
from test_retina_engine import same_type_crossings  # noqa: E402


def measure_eye(seed: int) -> dict:
    state, nodes = c.load(seed)
    anat = state["anat"]
    t0 = time.perf_counter()
    everything = geometry.vessel_nodes(state, {"q_min": 0.0})
    took = time.perf_counter() - t0
    a = c.node_arrays(everything)
    samples = c.dense_samples(a)
    trees = c.trees_of(samples)
    summary = network.summary(everything)
    result: dict = {
        "seed": seed,
        "geometry_seconds": took,
        "nodes": int(len(everything)),
        "nodes_at_q_min_0p07": int(len(nodes)),
        "length_mm": summary["length_mm"],
        "terminals": summary["terminals"],
        "branch_points": summary["branch_points"],
        "min_diameter_um": float(a["diameter_um"][a["parent"] >= 0].min()),
        "same_type_crossings": int(same_type_crossings(everything)),
        "stats": everything.attrs["stats"],
        "fields": {},
    }
    disc = np.asarray(anat["disc"], dtype=float)
    for name, field in c.fields(anat).items():
        area = (2 * field[2]) ** 2
        points, n = c.grid(field)
        d = trees["any"].query(points)[0] * 1000.0
        in_faz = c.inside_faz(points, anat) if name.startswith("fovea") else np.zeros(len(points), bool)
        tissue = ~in_faz & ~(np.hypot(*(points - disc).T) < anat["disc_radius"])
        p50, p90, p99 = np.percentile(d[tissue], [50, 90, 99])
        inside = c.in_field(samples["xy"], field)
        inside_nodes = c.in_field(a["xy"], field)
        thin = inside & (samples["diameter_um"] < 15)
        result["fields"][name] = {
            "distance_um_tissue_median": float(p50),
            "distance_um_tissue_p90": float(p90),
            "distance_um_tissue_p99": float(p99),
            "distance_um_tissue_max": float(d[tissue].max()),
            "share_farther_than_50um": float((d[tissue] > 50).mean()),
            "length_mm_per_mm2": float(samples["weight"][inside].sum() / area),
            "length_mm_per_mm2_lt15um": float(samples["weight"][thin].sum() / area),
            "terminals_per_mm2": float((inside_nodes & a["terminal"]).sum() / area),
            "terminals_artery": int((inside_nodes & a["terminal"] & (a["vtype"] == ARTERY)).sum()),
            "terminals_vein": int((inside_nodes & a["terminal"] & (a["vtype"] == VEIN)).sum()),
        }
    return result


def main() -> None:
    seeds = [int(s) for s in sys.argv[1:]] or list(c.SEEDS)
    for seed in seeds:
        result = measure_eye(seed)
        with open(c.CACHE / f"all_channels_{seed}.json", "w") as f:
            json.dump(result, f, indent=1, default=float)
        f3 = result["fields"]["fovea_3mm"]
        print(
            f"seed {seed}: q_min 0 draws {result['nodes']} nodes, {result['length_mm']:.0f} mm, "
            f"thinnest {result['min_diameter_um']:.1f} um, {result['same_type_crossings']} "
            f"same-type crossings, geometry {result['geometry_seconds']:.1f} s; 3 mm field: "
            f"{f3['length_mm_per_mm2']:.1f} mm/mm2, median gap {f3['distance_um_tissue_median']:.0f} um, "
            f"p99 {f3['distance_um_tissue_p99']:.0f}",
            flush=True,
        )


if __name__ == "__main__":
    main()
