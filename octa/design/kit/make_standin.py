"""A stand-in network in the interchange format: the trees of an eye plus three crude planar
capillary meshes at fixed depths. Not a design. It exists so that work on the instrument model
can start before the capillary model is designed.

    python make_standin.py SEED SIDE_MM OUT_PREFIX
"""

from __future__ import annotations

import sys

import numpy as np
import pandas as pd
from scipy.spatial import Voronoi, cKDTree

import interchange as ix
from vivarium_eye_vessels.retina import ARTERY, network, plexus

DEPTH = {ix.SUPERFICIAL: 0.067, ix.INTERMEDIATE: 0.115, ix.DEEP: 0.157}
SPACING = {ix.SUPERFICIAL: 0.072, ix.INTERMEDIATE: 0.085, ix.DEEP: 0.092}
ZONE = {ix.SUPERFICIAL: 0.72, ix.INTERMEDIATE: 0.74, ix.DEEP: 0.82}


def jittered_lattice(rng: np.random.Generator, reach: float, spacing: float) -> np.ndarray:
    rows = np.arange(-reach, reach, spacing * np.sqrt(3) / 2)
    points = []
    for index, y in enumerate(rows):
        x = np.arange(-reach + (index % 2) * spacing / 2, reach, spacing)
        points.append(np.column_stack([x, np.full_like(x, y)]))
    pts = np.vstack(points)
    return pts + rng.normal(0, 0.3 * spacing, pts.shape)


def main() -> None:
    seed, side, prefix = int(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
    margin = 0.4
    reach = side / 2 + margin
    state = plexus.run(seed)
    table = network.vessel_network(state, seed)
    faz = state["anat"]["faz"]

    def zone_radius(q: np.ndarray) -> np.ndarray:
        theta = np.arctan2(q[:, 1], q[:, 0])
        shape = 1.0 + faz["oval"] * np.cos(2 * (theta - faz["axis"]))
        for order, (amplitude, phase) in zip(plexus.FAZ_LOBE_ORDERS, faz["lobes"]):
            shape = shape + amplitude * np.cos(order * theta + phase)
        return faz["radius"] * shape

    tree = network.segments(table)
    near = (
        (np.abs(tree[["x0", "x1"]].to_numpy()).min(axis=1) <= reach)
        & (np.abs(tree[["y0", "y1"]].to_numpy()).min(axis=1) <= reach)
    )
    tree = tree[near]
    node_x, node_y, node_depth = [], [], []
    seg = {name: [] for name in ("a", "b", "radius", "kind", "bed")}

    def add_nodes(xy: np.ndarray, depth: float) -> np.ndarray:
        start = len(node_x)
        node_x.extend(xy[:, 0])
        node_y.extend(xy[:, 1])
        node_depth.extend(np.full(len(xy), depth))
        return np.arange(start, start + len(xy))

    first = add_nodes(tree[["x0", "y0"]].to_numpy(), 0.045)
    second = add_nodes(tree[["x1", "y1"]].to_numpy(), 0.045)
    seg["a"].extend(first)
    seg["b"].extend(second)
    seg["radius"].extend(tree["radius"])
    seg["kind"].extend(tree["vtype"])
    seg["bed"].extend(np.full(len(tree), ix.SUPERFICIAL))

    samples = np.vstack([tree[["x0", "y0"]].to_numpy(), tree[["x1", "y1"]].to_numpy()])
    sample_radius = np.concatenate([tree["radius"], tree["radius"]])
    sample_kind = np.concatenate([tree["vtype"], tree["vtype"]])
    vessel_tree = cKDTree(samples)

    for bed in (ix.SUPERFICIAL, ix.INTERMEDIATE, ix.DEEP):
        rng = np.random.default_rng([seed, bed])
        voronoi = Voronoi(jittered_lattice(rng, reach, SPACING[bed]))
        vertices = voronoi.vertices
        ridges = np.array([r for r in voronoi.ridge_vertices if r[0] >= 0 and r[1] >= 0])
        inside = (np.abs(vertices) <= reach).all(axis=1)
        ridges = ridges[inside[ridges].all(axis=1)]
        middle = vertices[ridges].mean(axis=1)
        keep = np.hypot(*middle.T) > ZONE[bed] * zone_radius(middle)
        if bed == ix.SUPERFICIAL:
            distance, index = vessel_tree.query(middle)
            free = np.where(sample_kind[index] == ARTERY, sample_radius[index] + 0.03, sample_radius[index])
            keep &= distance > np.where(sample_radius[index] > 0.009, free, 0.0)
        ridges = ridges[keep]
        ids = add_nodes(vertices, DEPTH[bed])
        seg["a"].extend(ids[ridges[:, 0]])
        seg["b"].extend(ids[ridges[:, 1]])
        seg["radius"].extend(np.clip(rng.normal(0.0028, 0.0005, len(ridges)), 0.0018, 0.004))
        seg["kind"].extend(np.full(len(ridges), ix.CAPILLARY))
        seg["bed"].extend(np.full(len(ridges), bed))

    nodes = pd.DataFrame({"x": node_x, "y": node_y, "depth": node_depth})
    nodes.index.name = "node"
    segments = pd.DataFrame(seg)
    outline = [
        [float(angle), float(0.72 * zone_radius(np.array([[np.cos(np.deg2rad(angle)), np.sin(np.deg2rad(angle))]]))[0])]
        for angle in range(0, 360, 2)
    ]
    meta = {
        "what": "stand-in: trees of the eye plus three crude Voronoi meshes at fixed depths; not a design",
        "seed": seed,
        "field": {"centre": [0.0, 0.0], "side": side, "margin": margin},
        "anat": table.attrs["anat"],
        "avascular_zone_outline_deg_mm": outline,
    }
    ix.save(prefix, nodes, segments, meta)
    print(len(nodes), "nodes", len(segments), "segments")
    print(ix.length_per_area(nodes, segments, (0.0, 0.0), side).round(2).to_string(index=False))


if __name__ == "__main__":
    main()
