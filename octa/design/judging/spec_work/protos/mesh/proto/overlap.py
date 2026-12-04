"""Do two networks of one eye hold the same vessels where their fields overlap?"""
from __future__ import annotations

import json
import sys

import numpy as np
from scipy.spatial import cKDTree

import interchange as ix

TOLERANCE = 1e-6  # mm


def ends(prefix: str, box):
    nodes, segs, meta = ix.load(prefix)
    xyz = nodes[["x", "y", "depth"]].to_numpy()
    a, b = segs["a"].to_numpy(), segs["b"].to_numpy()
    swap = (xyz[a] > xyz[b])
    first_low = np.where(xyz[a][:, 0] != xyz[b][:, 0], xyz[a][:, 0] < xyz[b][:, 0], xyz[a][:, 1] < xyz[b][:, 1])
    lo = np.where(first_low[:, None], xyz[a], xyz[b])
    hi = np.where(first_low[:, None], xyz[b], xyz[a])
    inside = ((np.minimum(lo, hi)[:, :2] > [box[0], box[1]]) & (np.maximum(lo, hi)[:, :2] < [box[2], box[3]])).all(axis=1)
    return np.hstack([lo, hi])[inside], segs[inside].reset_index(drop=True), meta


def out_box(meta):
    c, h = meta["field"]["centre"], meta["field"]["side"] / 2 + meta["field"]["margin"]
    return (c[0] - h, c[1] - h, c[0] + h, c[1] + h)


def compare(first: str, second: str, shrink: float = 0.02) -> dict:
    _, _, m1 = ends(first, (-1e9, -1e9, 1e9, 1e9))
    _, _, m2 = ends(second, (-1e9, -1e9, 1e9, 1e9))
    b1, b2 = out_box(m1), out_box(m2)
    box = (max(b1[0], b2[0]) + shrink, max(b1[1], b2[1]) + shrink, min(b1[2], b2[2]) - shrink, min(b1[3], b2[3]) - shrink)
    e1, s1, _ = ends(first, box)
    e2, s2, _ = ends(second, box)
    dist, idx = cKDTree(e2).query(e1, distance_upper_bound=TOLERANCE)
    found = np.isfinite(dist)
    back, _ = cKDTree(e1).query(e2, distance_upper_bound=TOLERANCE)
    j = idx[found]
    same_radius = np.isclose(s1["radius"].to_numpy()[found], s2["radius"].to_numpy()[j], rtol=1e-9, atol=1e-12)
    same_label = (s1["kind"].to_numpy()[found] == s2["kind"].to_numpy()[j]) & (s1["bed"].to_numpy()[found] == s2["bed"].to_numpy()[j])
    v1, v2 = s1["speed"].to_numpy()[found], s2["speed"].to_numpy()[j]
    both = np.isfinite(v1) & np.isfinite(v2) & (s1["kind"].to_numpy()[found] == ix.CAPILLARY)
    rel = np.abs(v1[both] - v2[both]) / np.maximum(0.5 * (v1[both] + v2[both]), 1e-3)
    missing_bed = s1["bed"].to_numpy()[~found]
    return {
        "box": [round(v, 3) for v in box],
        "segments_first": int(len(e1)), "segments_second": int(len(e2)),
        "same_course": int(found.sum()), "only_in_first": int((~found).sum()), "only_in_second": int((~np.isfinite(back)).sum()),
        "only_in_first_by_bed": {int(b): int((missing_bed == b).sum()) for b in np.unique(missing_bed)},
        "same_course_other_radius": int((~same_radius).sum()), "same_course_other_kind_or_bed": int((~same_label).sum()),
        "capillary_speed_relative_difference_median": float(np.median(rel)) if len(rel) else None,
        "capillary_speed_relative_difference_90th": float(np.percentile(rel, 90)) if len(rel) else None,
    }


if __name__ == "__main__":
    out = {"whole_overlap": compare(sys.argv[1], sys.argv[2]), "inner_field_only": compare(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 0.4)}
    print(json.dumps(out, indent=1))
