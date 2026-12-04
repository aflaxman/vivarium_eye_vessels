"""Blood as the flow solver needs it: apparent viscosity, the pressures along the two
trees of an eye, and a sparse solve of a network with given inflows and given pressures.

Units: mm, s, Pa inside; pressures are reported in mmHg, flows in mm^3 per second.
"""

from __future__ import annotations

import numpy as np
from scipy import sparse
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import spsolve

MMHG = 133.322  # Pa
PLASMA = 1.2e-3  # Pa s


def relative_viscosity(diameter_um: np.ndarray, haematocrit: float | np.ndarray) -> np.ndarray:
    """Apparent viscosity of blood in a living vessel relative to plasma (Pries and
    Secomb, the in vivo law), for a lumen diameter in um and a discharge haematocrit."""
    d = np.maximum(np.asarray(diameter_um, dtype=float), 3.2)
    mu45 = 6.0 * np.exp(-0.085 * d) + 3.2 - 2.44 * np.exp(-0.06 * d**0.645)
    tail = 1.0 / (1.0 + 1e-11 * d**12)
    c = (0.8 + np.exp(-0.075 * d)) * (-1.0 + tail) + tail
    crowd = (d / (d - 1.1)) ** 2
    shape = ((1.0 - haematocrit) ** c - 1.0) / ((1.0 - 0.45) ** c - 1.0)
    return (1.0 + (mu45 - 1.0) * shape * crowd) * crowd


def conductance(
    radius_mm: np.ndarray, length_mm: np.ndarray, haematocrit: float | np.ndarray, factor: float = 1.0
) -> np.ndarray:
    """Poiseuille conductance (mm^3 per second per Pa) of segments."""
    mu = PLASMA * relative_viscosity(2000.0 * radius_mm, haematocrit) * factor
    return np.pi * radius_mm**4 / (8.0 * mu * np.maximum(length_mm, 1e-6))


def path_sum(parent: np.ndarray, cost: np.ndarray) -> np.ndarray:
    """Sum of ``cost`` over every node and its ancestors (``parent`` is a position, -1
    for a root), by pointer doubling."""
    n = len(parent)
    ancestor = np.r_[np.where(parent >= 0, parent, n), n]
    total = np.r_[cost, 0.0]
    while (ancestor != n).any():
        total = total + total[ancestor]
        ancestor = ancestor[ancestor]
    return total[:n]


def solve(
    n_nodes: int,
    a: np.ndarray,
    b: np.ndarray,
    g: np.ndarray,
    source: np.ndarray,
    fixed: np.ndarray,
    fixed_value: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """Pressures at the nodes of a network of conductances ``g`` between ``a`` and ``b``,
    with inflow ``source`` at the free nodes and pressure ``fixed_value`` at the
    ``fixed`` ones. Returns the pressures (NaN at nodes that no fixed node can be reached
    from, or that no edge touches) and whether each node is solved."""
    touched = np.zeros(n_nodes, bool)
    touched[a] = True
    touched[b] = True
    adjacency = sparse.coo_matrix((np.ones(len(a)), (a, b)), shape=(n_nodes, n_nodes))
    _, label = connected_components(adjacency, directed=False)
    grounded = np.zeros(label.max() + 1, bool)
    grounded[label[fixed & touched]] = True
    solved = touched & grounded[label]
    free = solved & ~fixed
    index = np.full(n_nodes, -1)
    index[free] = np.arange(free.sum())
    live = solved[a] & solved[b]
    a, b, g = a[live], b[live], g[live]
    diagonal = np.bincount(a, weights=g, minlength=n_nodes) + np.bincount(
        b, weights=g, minlength=n_nodes
    )
    rhs = np.where(free, source, 0.0).astype(float)
    both = free[a] & free[b]
    rows = np.r_[index[a[both]], index[b[both]]]
    cols = np.r_[index[b[both]], index[a[both]]]
    data = np.r_[-g[both], -g[both]]
    # a fixed neighbour moves to the right-hand side
    for u, v in ((a, b), (b, a)):
        m = free[u] & fixed[v]
        rhs += np.bincount(u[m], weights=g[m] * fixed_value[v[m]], minlength=n_nodes)
    count = int(free.sum())
    matrix = sparse.csc_matrix(
        (np.r_[data, diagonal[free]], (np.r_[rows, np.arange(count)], np.r_[cols, np.arange(count)])),
        shape=(count, count),
    )
    pressure = np.full(n_nodes, np.nan)
    pressure[fixed] = fixed_value[fixed]
    if count:
        pressure[free] = spsolve(matrix, rhs[free])
    pressure[~solved & ~fixed] = np.nan
    return pressure, solved
