"""Synthetic networks with known answers, to test the judge's own measuring code."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from netlib import Net


def make_net(
    xy: np.ndarray,
    depth: np.ndarray,
    a: np.ndarray,
    b: np.ndarray,
    radius: np.ndarray | float,
    kind: np.ndarray | int = 3,
    bed: np.ndarray | int = 1,
    role: np.ndarray | int = 3,
    flow: np.ndarray | None = None,
    pressure: np.ndarray | None = None,
    centre: tuple[float, float] = (0.0, 0.0),
    side: float = 1.0,
) -> Net:
    m = len(a)
    full = lambda v, dtype: np.broadcast_to(np.asarray(v, dtype=dtype), (m,)).copy()  # noqa: E731
    radius = full(radius, float)
    flow = np.full(m, np.nan) if flow is None else np.asarray(flow, float)
    return Net(
        design="synthetic",
        name="synthetic",
        prefix=Path("."),
        meta={"field": {"centre": list(centre), "side": side, "margin": 0.0}},
        x=xy[:, 0].astype(float),
        y=xy[:, 1].astype(float),
        depth=np.asarray(depth, float),
        pressure=pressure,
        a=np.asarray(a, int),
        b=np.asarray(b, int),
        radius=radius,
        kind=full(kind, int),
        bed=full(bed, int),
        role=full(role, int),
        flow=flow,
        speed=np.abs(flow) / (np.pi * radius**2),
    )


def honeycomb(side_mm: float, extent: float, pieces_per_edge: int = 4, radius: float = 0.0035) -> Net:
    """A honeycomb of regular hexagons with edge side_mm that covers [-extent, extent]^2.

    Every edge is cut into pieces_per_edge segments. Hexagon area 1.5 sqrt(3) s^2, length per
    area 2 / (sqrt(3) s).
    """
    s = side_mm
    points: dict[tuple[int, int], int] = {}
    coords: list[tuple[float, float]] = []
    edges: set[tuple[int, int]] = set()

    def node(x: float, y: float) -> int:
        key = (int(round(x / s * 1000)), int(round(y / s * 1000)))
        if key not in points:
            points[key] = len(coords)
            coords.append((x, y))
        return points[key]

    w, h = np.sqrt(3) * s, 1.5 * s
    rows = int(extent / h) + 3
    cols = int(extent / w) + 3
    for r in range(-rows, rows + 1):
        for c in range(-cols, cols + 1):
            cx, cy = c * w + (r % 2) * w / 2, r * h
            corners = [node(cx + s * np.sin(k * np.pi / 3), cy + s * np.cos(k * np.pi / 3)) for k in range(6)]
            for k in range(6):
                i, j = corners[k], corners[(k + 1) % 6]
                edges.add((min(i, j), max(i, j)))
    xy = list(coords)
    a, b = [], []
    for i, j in sorted(edges):
        previous = i
        for k in range(1, pieces_per_edge):
            t = k / pieces_per_edge
            xy.append((coords[i][0] + t * (coords[j][0] - coords[i][0]), coords[i][1] + t * (coords[j][1] - coords[i][1])))
            a.append(previous)
            b.append(len(xy) - 1)
            previous = len(xy) - 1
        a.append(previous)
        b.append(j)
    xy_array = np.array(xy)
    return make_net(xy_array, np.full(len(xy_array), 0.05), np.array(a), np.array(b), radius, side=2 * extent)
