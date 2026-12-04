"""A first sketch, to see what is feasible: one capillary layer as the edges of a Voronoi
diagram, tied to the arterioles and venules of an eye and perfused by a linear flow solve.
Not the model: a look at sizes, costs and what the picture is like.

    python sketch_mesh.py SEED OUT_PREFIX
"""

from __future__ import annotations

import sys
import time

import numpy as np
import pandas as pd
from scipy import ndimage, sparse
from scipy.sparse.linalg import spsolve
from scipy.spatial import Voronoi, cKDTree

from vivarium_eye_vessels.retina import ARTERY, VEIN, network, plexus

HALF = 1.5  # mm, half side of the field
MARGIN = 0.6
SPACING = 0.075  # mm between mesh seeds


def blue_noise(rng: np.random.Generator, lo: float, hi: float, spacing: float) -> np.ndarray:
    """Jittered hexagonal lattice, relaxed a little: an even but irregular point set."""
    rows = np.arange(lo, hi, spacing * np.sqrt(3) / 2)
    points = []
    for index, y in enumerate(rows):
        x = np.arange(lo + (index % 2) * spacing / 2, hi, spacing)
        points.append(np.column_stack([x, np.full_like(x, y)]))
    pts = np.vstack(points)
    return pts + rng.normal(0, 0.28 * spacing, pts.shape)


def main() -> None:
    seed, prefix = int(sys.argv[1]), sys.argv[2]
    started = time.time()
    state = plexus.run(seed)
    nodes = network.vessel_network(state, seed)
    segments = network.segments(nodes)
    print(f"eye grown in {time.time() - started:.1f} s")
    faz = state["anat"]["faz"]

    def faz_radius(q: np.ndarray) -> np.ndarray:
        theta = np.arctan2(q[:, 1], q[:, 0])
        shape = 1.0 + faz["oval"] * np.cos(2 * (theta - faz["axis"]))
        for order, (amplitude, phase) in zip(plexus.FAZ_LOBE_ORDERS, faz["lobes"]):
            shape = shape + amplitude * np.cos(order * theta + phase)
        return faz["radius"] * shape

    rng = np.random.default_rng(seed)
    reach = HALF + MARGIN
    started = time.time()
    seeds = blue_noise(rng, -reach, reach, SPACING)
    voronoi = Voronoi(seeds)
    vertices = voronoi.vertices
    ridges = np.array([r for r in voronoi.ridge_vertices if r[0] >= 0 and r[1] >= 0])
    inside = (np.abs(vertices) <= reach).all(axis=1)
    ridges = ridges[inside[ridges].all(axis=1)]

    # keep out of the avascular zone (a smaller one than the planned zone of the trunks)
    middle = vertices[ridges].mean(axis=1)
    keep = np.hypot(*middle.T) > 0.72 * faz_radius(middle)

    # a capillary-free zone beside arteries of some size
    near = (np.abs(segments[["x0", "y0"]].to_numpy()) <= reach + 0.2).all(axis=1)
    local = segments[near]
    samples, radius, kind = [], [], []
    for row in local.itertuples():
        count = max(2, int(np.ceil(row.length / 0.008)))
        t = np.linspace(0, 1, count)[:, None]
        samples.append(np.array([[row.x0, row.y0]]) * (1 - t) + np.array([[row.x1, row.y1]]) * t)
        radius.append(np.full(count, row.radius))
        kind.append(np.full(count, row.vtype))
    samples, radius, kind = np.vstack(samples), np.concatenate(radius), np.concatenate(kind)
    tree = cKDTree(samples)
    distance, index = tree.query(middle)
    free_zone = np.where(kind[index] == ARTERY, 2.5 * radius[index] + 0.010, radius[index])
    keep &= distance > free_zone
    ridges = ridges[keep]

    # tie the mesh to the trees: every 60 um along vessels thinner than 22 um, and at their ends
    thin = samples[(radius < 0.011)]
    thin_kind = kind[(radius < 0.011)]
    thin = thin[::7]
    thin_kind = thin_kind[::7]
    used = np.unique(ridges)
    mesh_tree = cKDTree(vertices[used])
    gap, nearest = mesh_tree.query(thin)
    close = gap < 0.09
    feeders = np.column_stack([np.arange(len(thin))[close], used[nearest[close]]])
    feeder_kind = thin_kind[close]

    # flow: unit pressure at arterial ties, zero at venous ones, Poiseuille in between
    n_mesh = len(vertices)
    length = np.linalg.norm(vertices[ridges[:, 0]] - vertices[ridges[:, 1]], axis=1)
    conductance = 1.0 / np.maximum(length, 1e-4)
    tie_conductance = 1.0 / np.maximum(gap[close], 0.01)
    rows = np.concatenate([ridges[:, 0], ridges[:, 1], ridges[:, 0], ridges[:, 1]])
    cols = np.concatenate([ridges[:, 1], ridges[:, 0], ridges[:, 0], ridges[:, 1]])
    vals = np.concatenate([-conductance, -conductance, conductance, conductance])
    laplacian = sparse.coo_matrix((vals, (rows, cols)), shape=(n_mesh, n_mesh)).tocsr()
    diagonal = np.zeros(n_mesh)
    source = np.zeros(n_mesh)
    np.add.at(diagonal, feeders[:, 1], tie_conductance)
    np.add.at(source, feeders[:, 1], tie_conductance * (feeder_kind == ARTERY))
    active = np.zeros(n_mesh, dtype=bool)
    active[used] = True
    system = (laplacian + sparse.diags(diagonal + 1e-9))[active][:, active]
    pressure = np.zeros(n_mesh)
    pressure[active] = spsolve(system.tocsc(), source[active])
    flow = np.abs(conductance * (pressure[ridges[:, 0]] - pressure[ridges[:, 1]]))
    print(
        f"mesh: {len(ridges)} capillary edges, {length.sum():.0f} mm, "
        f"{len(feeders)} ties ({(feeder_kind == ARTERY).sum()} arterial), "
        f"built and solved in {time.time() - started:.1f} s"
    )
    perfused = flow > np.quantile(flow, 0.12)
    in_field = (np.abs(vertices[ridges].mean(axis=1)) <= HALF).all(axis=1)
    print(
        f"in the field: {length[perfused & in_field].sum() / (2 * HALF) ** 2:.1f} mm of perfused "
        f"capillary per mm2"
    )

    pd.DataFrame(
        {
            "x0": vertices[ridges[:, 0], 0],
            "y0": vertices[ridges[:, 0], 1],
            "x1": vertices[ridges[:, 1], 0],
            "y1": vertices[ridges[:, 1], 1],
            "flow": flow,
            "perfused": perfused,
        }
    ).to_parquet(prefix + "_capillaries.parquet")
    local.to_parquet(prefix + "_vessels.parquet")
    pd.DataFrame(
        {"x": thin[close][:, 0], "y": thin[close][:, 1], "kind": feeder_kind}
    ).to_parquet(prefix + "_ties.parquet")
    _ = ndimage


if __name__ == "__main__":
    main()
