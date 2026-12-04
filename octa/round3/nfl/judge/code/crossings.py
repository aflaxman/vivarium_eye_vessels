"""Crossings of two sets of straight segments in projection (the judge's own code)."""

from __future__ import annotations

import numpy as np
from scipy import sparse
from scipy.sparse import csgraph
from scipy.spatial import cKDTree


def cross_points(
    ax0: np.ndarray, ay0: np.ndarray, ax1: np.ndarray, ay1: np.ndarray,
    bx0: np.ndarray, by0: np.ndarray, bx1: np.ndarray, by1: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Proper intersections of segments A with segments B.

    Returns the index in A, the index in B, the position along A (0 to 1), the position along B,
    and the point. Pairs are found through a grid whose cells are longer than every segment.
    """
    la, lb = np.hypot(ax1 - ax0, ay1 - ay0), np.hypot(bx1 - bx0, by1 - by0)
    cell = max(0.06, 1.05 * float(max(la.max(initial=0.0), lb.max(initial=0.0))))
    amx, amy = (ax0 + ax1) / 2, (ay0 + ay1) / 2
    bmx, bmy = (bx0 + bx1) / 2, (by0 + by1) / 2
    x_min, y_min = min(amx.min(), bmx.min()) - cell, min(amy.min(), bmy.min()) - cell
    aix, aiy = np.floor((amx - x_min) / cell).astype(np.int64), np.floor((amy - y_min) / cell).astype(np.int64)
    bix, biy = np.floor((bmx - x_min) / cell).astype(np.int64), np.floor((bmy - y_min) / cell).astype(np.int64)
    width = int(max(aix.max(), bix.max())) + 3
    bkey = biy * width + bix
    order = np.argsort(bkey, kind="stable")
    bkey_sorted = bkey[order]
    found: list[tuple[np.ndarray, ...]] = []
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            key = (aiy + dy) * width + (aix + dx)
            lo = np.searchsorted(bkey_sorted, key, side="left")
            hi = np.searchsorted(bkey_sorted, key, side="right")
            count = hi - lo
            if count.sum() == 0:
                continue
            ia = np.repeat(np.arange(len(key)), count)
            offsets = np.arange(count.sum()) - np.repeat(np.cumsum(count) - count, count)
            ib = order[np.repeat(lo, count) + offsets]
            rx, ry = ax1[ia] - ax0[ia], ay1[ia] - ay0[ia]
            sx, sy = bx1[ib] - bx0[ib], by1[ib] - by0[ib]
            denominator = rx * sy - ry * sx
            qpx, qpy = bx0[ib] - ax0[ia], by0[ib] - ay0[ia]
            with np.errstate(divide="ignore", invalid="ignore"):
                t = (qpx * sy - qpy * sx) / denominator
                u = (qpx * ry - qpy * rx) / denominator
            hit = (denominator != 0) & (t > 0) & (t < 1) & (u > 0) & (u < 1)
            if hit.any():
                found.append((ia[hit], ib[hit], t[hit], u[hit], ax0[ia[hit]] + t[hit] * rx[hit], ay0[ia[hit]] + t[hit] * ry[hit]))
    if not found:
        empty = np.zeros(0)
        return empty.astype(int), empty.astype(int), empty, empty, empty, empty
    return tuple(np.concatenate([f[k] for f in found]) for k in range(6))  # type: ignore[return-value]


def clusters(x: np.ndarray, y: np.ndarray, within: float) -> np.ndarray:
    """Label of the group of each point; points nearer than `within` are one group."""
    if len(x) == 0:
        return np.zeros(0, int)
    pairs = cKDTree(np.column_stack([x, y])).query_pairs(within, output_type="ndarray")
    graph = sparse.coo_matrix((np.ones(len(pairs), np.int8), (pairs[:, 0], pairs[:, 1])), shape=(len(x), len(x)))
    return csgraph.connected_components(graph, directed=False)[1]
