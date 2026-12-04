"""Do two fields of one eye have the same vessels where they overlap?"""
from __future__ import annotations

import sys

import numpy as np

import assemble as A


def keys(res, box, places=7):
    nodes, seg = res["nodes"], res["segments"]
    x, y, z = nodes["x"].to_numpy(), nodes["y"].to_numpy(), nodes["depth"].to_numpy()
    a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
    mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
    inside = (mx > box[0]) & (mx < box[2]) & (my > box[1]) & (my < box[3])
    rows = np.column_stack([np.minimum(x[a], x[b]), np.maximum(x[a], x[b]), np.minimum(y[a], y[b]), np.maximum(y[a], y[b]),
                            0.5 * (z[a] + z[b]), seg["bed"].to_numpy()])[inside]
    table = {}
    for row, radius, flow, kind in zip(np.round(rows, places), seg["radius"].to_numpy()[inside], np.abs(seg["flow"].to_numpy()[inside]),
                                       seg["kind"].to_numpy()[inside]):
        table[tuple(row)] = (radius, flow, kind)
    return table


def compare(seed, first, second, box):
    one = keys(A.make(seed, *first), box)
    two = keys(A.make(seed, *second), box)
    common = set(one) & set(two)
    out = dict(pieces_first=len(one), pieces_second=len(two), same_course=len(common),
               share_same_course=len(common) / max(len(one), 1))
    if common:
        r1 = np.array([one[k][0] for k in common]); r2 = np.array([two[k][0] for k in common])
        f1 = np.array([one[k][1] for k in common]); f2 = np.array([two[k][1] for k in common])
        ok = np.isfinite(f1) & np.isfinite(f2) & (f1 > 0)
        out["share_same_lumen_within_2_percent"] = float(np.mean(np.abs(r1 - r2) <= 0.02 * r1))
        out["share_same_kind"] = float(np.mean([one[k][2] == two[k][2] for k in common]))
        out["median_relative_flow_difference"] = float(np.median(np.abs(f1[ok] - f2[ok]) / f1[ok]))
        out["share_flow_within_10_percent"] = float(np.mean(np.abs(f1[ok] - f2[ok]) <= 0.1 * f1[ok]))
    return out


if __name__ == "__main__":
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 2001
    print("3 mm against 6 mm on the fovea, inner 3 x 3 mm:", compare(seed, ((0.0, 0.0), 3.0, 0.5), ((0.0, 0.0), 6.0, 0.5), (-1.5, -1.5, 1.5, 1.5)))
    print("the same, inner 2 x 2 mm:", compare(seed, ((0.0, 0.0), 3.0, 0.5), ((0.0, 0.0), 6.0, 0.5), (-1.0, -1.0, 1.0, 1.0)))
    print("3 mm on the fovea against 3 mm shifted by (1.1, 0.7), overlap:", compare(seed, ((0.0, 0.0), 3.0, 0.5), ((1.1, 0.7), 3.0, 0.5), (-0.4, -0.8, 1.5, 1.5)))
