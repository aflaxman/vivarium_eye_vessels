"""Point 1: what a capillary bed has to fill, in four fields of every eye.

For every cached eye and field: terminals and nodes with their diameters and flows,
distances between the terminals of one system and the terminals and vessels of the
other, the distance from every point of a 10 um grid to the nearest vessel, artery and
vein, and vessel length per area by class of diameter.

Usage: measure_fields.py [SEED ...]   (default: the six seeds of common.SEEDS)
Writes cache/fields_<seed>.json and cache/maps_<seed>.npz.
"""

from __future__ import annotations

import json
import sys
import time

import numpy as np

import common as c
from vivarium_eye_vessels.retina import ARTERY, VEIN

OTHER = {ARTERY: VEIN, VEIN: ARTERY}
FAR_UM = (25.0, 50.0, 75.0, 100.0, 150.0)


def measure_eye(seed: int) -> dict:
    state, nodes = c.load(seed)
    anat = state["anat"]
    a = c.node_arrays(nodes)
    samples = c.dense_samples(a)
    trees = c.trees_of(samples)
    radius_of = {
        "any": samples["diameter_um"] / 2.0,
        "artery": samples["diameter_um"][samples["vtype"] == ARTERY] / 2.0,
        "vein": samples["diameter_um"][samples["vtype"] == VEIN] / 2.0,
    }
    terminal_tree = {
        vt: c.cKDTree(a["xy"][a["terminal"] & (a["vtype"] == vt)]) for vt in (ARTERY, VEIN)
    }
    disc = np.asarray(anat["disc"], dtype=float)
    trait = np.where(
        samples["vtype"] == VEIN,
        anat["eye"]["caliber"] * anat["eye"]["vein_to_artery"],
        anat["eye"]["caliber"],
    )
    plain_um = samples["diameter_um"] / trait
    node_trait = np.where(
        a["vtype"] == VEIN, anat["eye"]["caliber"] * anat["eye"]["vein_to_artery"], anat["eye"]["caliber"]
    )
    result: dict = {
        "seed": seed,
        "disc": disc.tolist(),
        "disc_radius": float(anat["disc_radius"]),
        "faz_radius": float(anat["eye"]["faz_radius"]),
        "eye": {k: float(v) for k, v in anat["eye"].items()},
        "whole_eye": {
            "nodes": int(len(nodes)),
            "terminals_artery": int((a["terminal"] & (a["vtype"] == ARTERY)).sum()),
            "terminals_vein": int((a["terminal"] & (a["vtype"] == VEIN)).sum()),
            "length_mm": float(samples["weight"].sum()),
            "min_diameter_um": float(a["diameter_um"][a["parent"] >= 0].min()),
            "max_diameter_um": float(a["diameter_um"][a["parent"] >= 0].max()),
        },
        "fields": {},
    }
    maps = {}
    for name, field in c.fields(anat).items():
        cx, cy, half = field
        area = (2 * half) ** 2
        inside_nodes = c.in_field(a["xy"], field)
        out: dict = {"centre": [cx, cy], "half_side_mm": half, "area_mm2": area}

        # --- terminals and nodes ---------------------------------------------------
        for vt, tname in c.TYPE_NAMES.items():
            of_type = a["vtype"] == vt
            terminal = inside_nodes & a["terminal"] & of_type
            out[f"terminals_{tname}"] = int(terminal.sum())
            out[f"terminals_{tname}_per_mm2"] = float(terminal.sum() / area)
            out[f"nodes_{tname}"] = int((inside_nodes & of_type).sum())
            out[f"branch_points_{tname}"] = int((inside_nodes & of_type & a["branch"]).sum())
            out[f"terminal_diameter_um_{tname}"] = c.percentiles(a["diameter_um"][terminal])
            out[f"terminal_diameter_um_{tname}_average_calibers"] = c.percentiles(
                (a["diameter_um"] / node_trait)[terminal]
            )
            out[f"terminal_flow_mm2_{tname}"] = c.percentiles(a["flow"][terminal])
            with_segment = inside_nodes & of_type & (a["parent"] >= 0)
            out[f"node_diameter_um_{tname}"] = c.percentiles(a["diameter_um"][with_segment])
            out[f"node_flow_mm2_{tname}"] = c.percentiles(a["flow"][with_segment])
            # from every terminal of this system to the other system
            other = OTHER[vt]
            if terminal.any():
                points = a["xy"][terminal]
                to_terminal = terminal_tree[other].query(points)[0] * 1000.0
                to_vessel = trees[c.TYPE_NAMES[other]].query(points)[0] * 1000.0
                own = terminal_tree[vt].query(points, k=2)[0][:, 1] * 1000.0
            else:
                to_terminal = to_vessel = own = np.zeros(0)
            out[f"{tname}_terminal_to_other_terminal_um"] = c.percentiles(to_terminal)
            out[f"{tname}_terminal_to_other_vessel_um"] = c.percentiles(to_vessel)
            out[f"{tname}_terminal_to_own_terminal_um"] = c.percentiles(own)
        out["nodes_all"] = int(inside_nodes.sum())
        out["terminals_all"] = int((inside_nodes & a["terminal"]).sum())
        out["terminals_all_per_mm2"] = float((inside_nodes & a["terminal"]).sum() / area)

        # --- the gap: distance from every point of the 10 um grid ------------------
        points, n = c.grid(field)
        distance, wall = {}, {}
        for key, tree in trees.items():
            d, j = tree.query(points)
            distance[key] = d * 1000.0
            wall[key] = np.maximum(d * 1000.0 - radius_of[key][j], 0.0)
        in_faz = c.inside_faz(points, anat) if name.startswith("fovea") else np.zeros(len(points), bool)
        on_disc = np.hypot(*(points - disc).T) < anat["disc_radius"]
        tissue = ~in_faz & ~on_disc
        out["faz_share_of_field"] = float(in_faz.mean())
        out["disc_share_of_field"] = float(on_disc.mean())
        for label, chosen in (("field", np.ones(len(points), bool)), ("tissue", tissue)):
            block = {}
            for key in ("any", "artery", "vein"):
                d = distance[key][chosen]
                p50, p90, p99 = np.percentile(d, [50, 90, 99])
                block[key] = {
                    "median": float(p50),
                    "p90": float(p90),
                    "p99": float(p99),
                    "max": float(d.max()),
                    "mean": float(d.mean()),
                }
            w = wall["any"][chosen]
            block["any_wall"] = {
                "median": float(np.median(w)),
                "p90": float(np.percentile(w, 90)),
                "p99": float(np.percentile(w, 99)),
                "max": float(w.max()),
                "mean": float(w.mean()),
            }
            both = (distance["artery"] + distance["vein"])[chosen]
            block["artery_plus_vein"] = {
                "median": float(np.median(both)),
                "p90": float(np.percentile(both, 90)),
                "p99": float(np.percentile(both, 99)),
                "max": float(both.max()),
            }
            block["share_farther_than_um"] = {
                str(int(far)): float((distance["any"][chosen] > far).mean()) for far in FAR_UM
            }
            out[f"distance_um_{label}"] = block
        maps[f"{name}__any"] = distance["any"].reshape(n, n).astype(np.float32)
        maps[f"{name}__artery"] = distance["artery"].reshape(n, n).astype(np.float32)
        maps[f"{name}__vein"] = distance["vein"].reshape(n, n).astype(np.float32)

        # --- vessel length per area, by class of diameter --------------------------
        inside = c.in_field(samples["xy"], field)
        density = {}
        for cname, (low, high) in zip(c.CLASS_NAMES, c.DIAMETER_CLASSES_UM):
            in_class = inside & (samples["diameter_um"] >= low) & (samples["diameter_um"] < high)
            density[cname] = {
                "all": float(samples["weight"][in_class].sum() / area),
                "artery": float(samples["weight"][in_class & (samples["vtype"] == ARTERY)].sum() / area),
                "vein": float(samples["weight"][in_class & (samples["vtype"] == VEIN)].sum() / area),
            }
        density["total"] = {
            "all": float(samples["weight"][inside].sum() / area),
            "artery": float(samples["weight"][inside & (samples["vtype"] == ARTERY)].sum() / area),
            "vein": float(samples["weight"][inside & (samples["vtype"] == VEIN)].sum() / area),
        }
        out["length_mm_per_mm2"] = density
        # the same tree at the calibers of the average eye: every diameter divided by the
        # caliber trait of this eye and, for a vein, by its vein-to-artery trait
        average = {}
        for cname, (low, high) in zip(c.CLASS_NAMES, c.DIAMETER_CLASSES_UM):
            in_class = inside & (plain_um >= low) & (plain_um < high)
            average[cname] = float(samples["weight"][in_class].sum() / area)
        out["length_mm_per_mm2_average_calibers"] = average
        out["lumen_area_share_average_calibers"] = float(
            (samples["weight"][inside] * plain_um[inside] / 1000.0).sum() / area
        )
        # projected lumen area over field area (overlaps counted twice)
        out["lumen_area_share"] = float(
            (samples["weight"][inside] * samples["diameter_um"][inside] / 1000.0).sum() / area
        )
        result["fields"][name] = out
    np.savez_compressed(c.CACHE / f"maps_{seed}.npz", **maps)
    return result


def main() -> None:
    seeds = [int(s) for s in sys.argv[1:]] or list(c.SEEDS)
    for seed in seeds:
        t0 = time.perf_counter()
        result = measure_eye(seed)
        with open(c.CACHE / f"fields_{seed}.json", "w") as f:
            json.dump(result, f, indent=1)
        f3 = result["fields"]["fovea_3mm"]
        print(
            f"seed {seed}: {time.perf_counter() - t0:.1f} s; 3 mm field: "
            f"{f3['terminals_artery']} + {f3['terminals_vein']} terminals, median gap "
            f"{f3['distance_um_tissue']['any']['median']:.1f} um",
            flush=True,
        )


if __name__ == "__main__":
    main()
