"""Point 3: the planned avascular zone against where vessels end around the fovea.

For every cached eye: the planned outline (plexus._faz_outline), the innermost tissue
sites and the innermost drawn vessels in eight sectors, and the distance to the nearest
vessel along eight rays from the fovea (0 = nasal, 90 = superior), every 10 um.

Usage: measure_faz.py [SEED ...]; writes cache/faz_<seed>.json and cache/faz_profiles.npz
"""

from __future__ import annotations

import json
import sys

import numpy as np

import common as c
from vivarium_eye_vessels.retina import ARTERY, VEIN

DIRECTIONS_DEG = np.arange(0.0, 360.0, 45.0)
DIRECTION_NAMES = (
    "nasal",
    "nasal-superior",
    "superior",
    "temporal-superior",
    "temporal",
    "temporal-inferior",
    "inferior",
    "nasal-inferior",
)
R_MAX = 1.5
R_STEP = 0.01
NEAR_UM = 20.0  # a ray "meets" a vessel where it comes this close to a centreline
BIN_DEG = 10.0


def measure_eye(seed: int) -> tuple[dict, dict]:
    state, nodes = c.load(seed)
    anat, pts = state["anat"], state["pts"]
    a = c.node_arrays(nodes)
    samples = c.dense_samples(a)
    trees = c.trees_of(samples)
    faz = anat["faz"]
    theta_fine = np.radians(np.arange(0.0, 360.0, 0.5))
    unit_fine = np.column_stack([np.cos(theta_fine), np.sin(theta_fine)])
    outline = c.faz_radius_towards(unit_fine, anat)
    planned_area = float(0.5 * np.mean(outline**2) * 2 * np.pi)
    result: dict = {
        "seed": seed,
        "faz_parameters": {
            "radius": float(faz["radius"]),
            "oval": float(faz["oval"]),
            "axis_deg": float(np.degrees(faz["axis"])),
            "lobes": [[float(x) for x in lobe] for lobe in faz["lobes"]],
        },
        "planned_area_mm2": planned_area,
        "planned_equivalent_radius_mm": float(np.sqrt(planned_area / np.pi)),
        "planned_radius_min_mm": float(outline.min()),
        "planned_radius_max_mm": float(outline.max()),
    }
    origin = np.zeros((1, 2))
    result["fovea_to_nearest_um"] = {
        key: float(tree.query(origin)[0][0] * 1000) for key, tree in trees.items()
    }
    for limit in (15.0, 23.5, 40.0):
        wide = samples["diameter_um"] >= limit
        result["fovea_to_nearest_um"][f"wider_than_{limit:g}um"] = float(
            np.hypot(*samples["xy"][wide].T).min() * 1000
        )
    site_r = np.hypot(pts[:, 0], pts[:, 1])
    site_theta = np.degrees(np.arctan2(pts[:, 1], pts[:, 0])) % 360
    sample_r = np.hypot(*samples["xy"].T)
    sample_theta = np.degrees(np.arctan2(samples["xy"][:, 1], samples["xy"][:, 0])) % 360
    result["innermost_site_mm"] = float(site_r.min())
    # sites within 0.1 mm outside the planned outline: the ring the plexus starts from
    site_outline = c.faz_radius_towards(pts, anat)
    site_gap = site_r - site_outline  # of every site: how far outside the planned outline
    sample_gap = sample_r - c.faz_radius_towards(samples["xy"], anat)
    result["vessel_inside_planned_outline_mm"] = float(samples["weight"][sample_gap < 0].sum())
    result["innermost_vessel_minus_outline_um"] = float(1000 * sample_gap.min())
    result["sites_within_100um_of_outline"] = int(((site_r - site_outline) < 0.1).sum())
    result["site_minus_outline_um_min"] = float(((site_r - site_outline) * 1000).min())

    radii = np.arange(0.0, R_MAX + 1e-9, R_STEP)
    profiles = {}
    per_direction = []
    for angle, name in zip(DIRECTIONS_DEG, DIRECTION_NAMES):
        u = np.array([np.cos(np.radians(angle)), np.sin(np.radians(angle))])
        ray = radii[:, None] * u[None, :]
        d_any = trees["any"].query(ray)[0] * 1000
        d_art = trees["artery"].query(ray)[0] * 1000
        d_vein = trees["vein"].query(ray)[0] * 1000
        profiles[f"{seed}_{int(angle)}_any"] = d_any.astype(np.float32)
        profiles[f"{seed}_{int(angle)}_artery"] = d_art.astype(np.float32)
        profiles[f"{seed}_{int(angle)}_vein"] = d_vein.astype(np.float32)
        planned = float(c.faz_radius_towards(u[None, :], anat)[0])
        in_sector_site = np.abs((site_theta - angle + 180) % 360 - 180) <= 22.5
        in_sector_sample = np.abs((sample_theta - angle + 180) % 360 - 180) <= 22.5
        met = np.flatnonzero(d_any <= NEAR_UM)
        beyond = (radii >= 0.7) & (radii <= 1.5)
        per_direction.append(
            {
                "direction": name,
                "angle_deg": float(angle),
                "planned_radius_mm": planned,
                "innermost_site_mm": float(site_r[in_sector_site].min()),
                "innermost_vessel_mm": float(sample_r[in_sector_sample].min()),
                "innermost_vessel_minus_planned_um": float(
                    1000 * sample_gap[in_sector_sample].min()
                ),
                "innermost_site_minus_planned_um": float(
                    1000 * site_gap[in_sector_site].min()
                ),
                "ray_first_within_20um_mm": float(radii[met[0]]) if len(met) else float("nan"),
                "distance_at_planned_outline_um": float(np.interp(planned, radii, d_any)),
                "distance_median_0p7_to_1p5mm_um": float(np.median(d_any[beyond])),
                "distance_p90_0p7_to_1p5mm_um": float(np.percentile(d_any[beyond], 90)),
            }
        )
    result["directions"] = per_direction

    # the polar outline of the innermost drawn vessels, in bins of 10 degrees
    edges = np.arange(0.0, 360.0 + 1e-9, BIN_DEG)
    which = np.digitize(sample_theta, edges) - 1
    n_bins = len(edges) - 1
    inner = np.array([sample_r[which == k].min() if (which == k).any() else np.nan for k in range(n_bins)])
    inner_gap = np.array([sample_gap[which == k].min() if (which == k).any() else np.nan for k in range(n_bins)])
    result["vessel_outline_10deg"] = {
        "inner_radius_mm": c.percentiles(inner),
        "minus_planned_um": c.percentiles(1000 * inner_gap),
        "area_mm2": float(0.5 * np.nansum(inner**2) * np.radians(BIN_DEG)),
    }
    site_which = np.digitize(site_theta, edges) - 1
    site_inner_gap = np.array([site_gap[site_which == k].min() if (site_which == k).any() else np.nan for k in range(n_bins)])
    result["site_outline_10deg_minus_planned_um"] = c.percentiles(1000 * site_inner_gap[np.isfinite(site_inner_gap)])
    result["vessel_outline_10deg"]["equivalent_radius_mm"] = float(
        np.sqrt(result["vessel_outline_10deg"]["area_mm2"] / np.pi)
    )
    for vt, name in c.TYPE_NAMES.items():
        of = samples["vtype"] == vt
        which_t = which[of]
        r_t = sample_r[of]
        gap_t = sample_gap[of]
        inner_t = np.array([gap_t[which_t == k].min() if (which_t == k).any() else np.nan for k in range(n_bins)])
        result["vessel_outline_10deg"][f"{name}_minus_planned_um"] = c.percentiles(
            1000 * inner_t[np.isfinite(inner_t)]
        )
    # terminals that face the zone: terminals within 0.25 mm outside the planned outline
    t_xy = a["xy"][a["terminal"]]
    t_r = np.hypot(*t_xy.T)
    t_gap = t_r - c.faz_radius_towards(t_xy, anat)
    result["terminals_within_250um_of_outline"] = {
        "all": int((t_gap < 0.25).sum()),
        "artery": int(((t_gap < 0.25) & (a["vtype"][a["terminal"]] == ARTERY)).sum()),
        "vein": int(((t_gap < 0.25) & (a["vtype"][a["terminal"]] == VEIN)).sum()),
    }
    profiles[f"{seed}_outline"] = outline.astype(np.float32)
    return result, profiles


def main() -> None:
    seeds = [int(s) for s in sys.argv[1:]] or list(c.SEEDS)
    everything = {"radii": np.arange(0.0, R_MAX + 1e-9, R_STEP)}
    for seed in seeds:
        result, profiles = measure_eye(seed)
        everything.update(profiles)
        with open(c.CACHE / f"faz_{seed}.json", "w") as f:
            json.dump(result, f, indent=1)
        print(
            f"seed {seed}: planned radius {result['faz_parameters']['radius']:.3f} mm "
            f"(area {result['planned_area_mm2']:.3f} mm2), nearest vessel "
            f"{result['fovea_to_nearest_um']['any']:.0f} um, innermost vessels "
            f"{result['vessel_outline_10deg']['minus_planned_um']['median']:.0f} um outside "
            f"the outline (median of 36 bins)",
            flush=True,
        )
    np.savez_compressed(c.CACHE / "faz_profiles.npz", **everything)


if __name__ == "__main__":
    main()
