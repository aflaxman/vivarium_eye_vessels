"""Scratch (reader of the protocol): the gates of R2 held against the simulated truth itself,
and the slopes that level tubes lack. Simulated eyes only; no random draw, so no seed.

Usage: attack_gates.py OUT_JSON      (reads truth_eye600N.npz beside it)
"""

import json
import sys

import numpy as np
from scipy import ndimage

sys.path.insert(0, sys.argv[0].rsplit("/", 2)[0] + "/probes")
import count_positive_class as probe  # noqa: E402

HERE = sys.argv[0].rsplit("/", 1)[0]
NETWORKS = HERE.rsplit("/three_d/", 1)[0] + "/octa/round3/combined/networks"
found: dict = {"script": "protocol/attack/attack_gates.py"}
for eye in (6006, 6007, 6008):
    d = dict(np.load(f"{HERE}/truth_eye{eye}.npz"))
    cls = (d["share"] >= 0.5) | (d["axis_um"] > 0)
    wide = cls & (d["holder_kind"] != 3)
    made = probe.read_scene(f"{NETWORKS}/eye{eye}_3mm_fovea")
    x, y = np.meshgrid(made.grid.x_mm(), made.grid.y_mm())
    surface = {n: made.surfaces.boundary(n, x, y) for n in ("IPL_INL", "INL_OPL", "OPL_ONL")}
    top = 12.5 * np.arange(16)[:, None, None]
    centre = top + 6.25
    deep = top >= surface["OPL_ONL"][None] + 12.5  # more than one sample below the surface
    below_ipl = centre > surface["IPL_INL"][None]
    row: dict = {
        "surface_um_least_median_greatest": {
            n: [round(float(v), 1) for v in (s.min(), np.median(s), s.max())]
            for n, s in surface.items()
        },
        "gate_ii": {
            "share_of_the_volume_more_than_one_sample_below_OPL_ONL": round(
                float(deep.mean()), 4
            ),
            "share_of_a_scans_with_no_such_voxel": round(float((~deep.any(axis=0)).mean()), 4),
            "share_of_truth_lumen_voxels_there": round(float((cls & deep).sum() / cls.sum()), 5),
            "share_of_truth_lumen_voxels_below_OPL_ONL_at_all": round(
                float((cls & (centre > surface["OPL_ONL"][None])).sum() / cls.sum()), 5
            ),
        },
        "gate_i": {
            "share_of_artery_or_vein_voxels_below_IPL_INL": round(
                float((wide & below_ipl).sum() / wide.sum()), 4
            ),
            "share_of_the_volume_below_IPL_INL": round(float(below_ipl.mean()), 4),
        },
    }
    # gate iii on the truth: depth of the lumen run over the width in the plane
    height_above = (np.cumsum(d["share"], axis=0) - d["share"]) * 12.5
    has = d["share"] > 0
    starts = has & ~np.r_[np.zeros((1, 304, 304), bool), has[:-1]]
    seen = (np.cumsum(starts, axis=0) - starts) + height_above / 5.0 < 8.0
    plane = wide.any(axis=0)
    reach = ndimage.distance_transform_edt(plane)
    middle = plane & (reach == ndimage.maximum_filter(reach, size=3)) & (reach >= 2.0)
    width_um = (2.0 * reach - 1.0) * made.grid.pitch_um
    depth_all = wide.sum(axis=0) * 12.5
    depth_seen = (wide & seen).sum(axis=0) * 12.5
    widest = np.where(wide, d["holder_um"], 0.0).max(axis=0)
    iii: dict = {"places": int(middle.sum())}
    for name, chosen in (
        ("all_places_3_a_scans_wide", middle),
        ("vessel_25_to_35um", middle & (widest >= 25) & (widest < 35)),
        ("vessel_35_to_50um", middle & (widest >= 35) & (widest < 50)),
        ("vessel_50um_or_more", middle & (widest >= 50)),
    ):
        if chosen.sum() < 20:
            iii[name] = {"places": int(chosen.sum())}
            continue
        iii[name] = {
            "places": int(chosen.sum()),
            "median_depth_over_width_truth": round(
                float(np.median(depth_all[chosen] / width_um[chosen])), 3
            ),
            "median_depth_over_width_truth_the_scan_could_show": round(
                float(np.median(depth_seen[chosen] / width_um[chosen])), 3
            ),
            "share_of_places_inside_0.7_to_1.5_truth": round(
                float(
                    (
                        (depth_all[chosen] / width_um[chosen] >= 0.7)
                        & (depth_all[chosen] / width_um[chosen] <= 1.5)
                    ).mean()
                ),
                3,
            ),
        }
    row["gate_iii"] = iii
    pieces = made.pieces
    plan = np.linalg.norm((pieces.end - pieces.start) * made.grid.fine_um, axis=1)
    drop = np.abs(pieces.depth_um[:, 1] - pieces.depth_um[:, 0])
    length = np.hypot(plan, drop)
    slope = np.degrees(np.arctan2(drop, np.maximum(plan, 1e-9)))
    cap = pieces.kind == 3
    row["slopes_of_capillary_pieces"] = {
        f"share_of_axis_length_steeper_than_{a}_degrees": round(
            float(length[cap & (slope > a)].sum() / length[cap].sum()), 4
        )
        for a in (10, 30, 60)
    }
    row["slopes_of_wide_pieces_steeper_than_10_degrees"] = round(
        float(length[~cap & (slope > 10)].sum() / length[~cap].sum()), 4
    )
    found[f"eye{eye}"] = row
json.dump(found, open(sys.argv[1], "w"), indent=1)
print(json.dumps(found, indent=1))
