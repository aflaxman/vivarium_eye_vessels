"""Where arteries and veins of the drawn table meet in the plane: what a depth model has
to take apart.

For every cached eye and field: the crossings of an arterial with a venous centreline
(vnv.anatomy.crossing_points), by the caliber of the thinner of the two, and the length
of artery whose lumen overlaps the lumen of a vein in projection (centrelines closer
than the sum of the two radii).

Usage: measure_crossings.py [SEED ...]; writes cache/crossings_<seed>.json
"""

from __future__ import annotations

import json
import sys

import numpy as np
from scipy.spatial import cKDTree

import common as c
from vivarium_eye_vessels.retina import ARTERY, VEIN
from vivarium_eye_vessels.vnv import anatomy


def measure_eye(seed: int) -> dict:
    state, nodes = c.load(seed)
    anat = state["anat"]
    a = c.node_arrays(nodes)
    samples = c.dense_samples(a)
    seg = np.flatnonzero(a["parent"] >= 0)
    start, end = a["xy"][a["parent"][seg]], a["xy"][seg]
    middle = 0.5 * (start + end)
    art, vein = a["vtype"][seg] == ARTERY, a["vtype"][seg] == VEIN
    first, second, points = anatomy.crossing_points(start[art], end[art], start[vein], end[vein])
    d_art = a["diameter_um"][seg][art][first]
    d_vein = a["diameter_um"][seg][vein][second]
    thinner = np.minimum(d_art, d_vein)
    wider = np.maximum(d_art, d_vein)

    # arterial samples whose lumen overlaps a venous lumen in projection
    is_a, is_v = samples["vtype"] == ARTERY, samples["vtype"] == VEIN
    tree_v = cKDTree(samples["xy"][is_v])
    dist, j = tree_v.query(samples["xy"][is_a])
    r_a = samples["diameter_um"][is_a] / 2000.0
    r_v = samples["diameter_um"][is_v][j] / 2000.0
    overlapping = dist < (r_a + r_v)
    result: dict = {"seed": seed, "fields": {}}
    result["whole_eye_crossings"] = int(len(points))
    for name, field in c.fields(anat).items():
        area = (2 * field[2]) ** 2
        inside = c.in_field(points, field)
        out = {
            "crossings": int(inside.sum()),
            "crossings_per_mm2": float(inside.sum() / area),
            "crossings_thinner_lt15um": int((inside & (thinner < 15)).sum()),
            "crossings_thinner_15to30um": int((inside & (thinner >= 15) & (thinner < 30)).sum()),
            "crossings_thinner_ge30um": int((inside & (thinner >= 30)).sum()),
            "crossings_both_lt15um": int((inside & (wider < 15)).sum()),
        }
        in_a = c.in_field(samples["xy"][is_a], field)
        weight = samples["weight"][is_a]
        out["artery_length_mm"] = float(weight[in_a].sum())
        out["artery_length_overlapping_a_vein_mm"] = float(weight[in_a & overlapping].sum())
        out["share_of_artery_length_overlapping_a_vein"] = float(
            weight[in_a & overlapping].sum() / max(weight[in_a].sum(), 1e-12)
        )
        result["fields"][name] = out
    return result


def main() -> None:
    seeds = [int(s) for s in sys.argv[1:]] or list(c.SEEDS)
    for seed in seeds:
        result = measure_eye(seed)
        with open(c.CACHE / f"crossings_{seed}.json", "w") as f:
            json.dump(result, f, indent=1)
        f3 = result["fields"]["fovea_3mm"]
        print(
            f"seed {seed}: {result['whole_eye_crossings']} artery-vein crossings in the eye, "
            f"{f3['crossings']} in the 3 mm field ({f3['crossings_per_mm2']:.1f} per mm2), "
            f"{100 * f3['share_of_artery_length_overlapping_a_vein']:.1f} % of artery length "
            "overlaps a vein",
            flush=True,
        )


if __name__ == "__main__":
    main()
