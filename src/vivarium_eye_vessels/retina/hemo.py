"""Blood in a network of vessels: its viscosity, the conductance of a vessel, and the
pressures that given inflows and given pressures leave at every node.

**Viscosity.** In a living microvessel blood flows as a fluid would whose viscosity
depends on the width of the lumen and on the share of red cells in the blood that
passes, the discharge haematocrit. :func:`relative_viscosity` is that viscosity in units
of the viscosity of plasma, by the law that Pries and Secomb fitted to the flow in
networks of living vessels, their in vivo viscosity law (Pries, Secomb, Gessner,
Sperandio, Gross and Gaehtgens 1994, Circ Res 75:904, doi:10.1161/01.res.75.5.904). At a
haematocrit of 0.45 it is 10 in a capillary of 6 um, lowest, 2.3, near 50 um, and it
approaches 3.2 in vessels of a millimetre.

**Conductance.** :func:`conductance` is Poiseuille's law for a straight piece of a
vessel: the volume that passes per second for every pascal of pressure between its ends.

**Along a tree.** :func:`path_sum` adds up a number per node from every node of a tree to
its root. With the fall of pressure over every segment of a tree whose flows are known,
that is the fall of pressure from the root to every node.

**In a network.** :func:`solve` gives the pressures at the nodes of a network in which
the inflow is given at some nodes and the pressure at others, such that everywhere else
as much blood arrives as leaves. A part of the network that reaches no node of given
pressure has no such pressures and is returned as not solved.

Lengths are in mm, times in s and pressures in Pa, so a conductance is in mm^3 per second
per Pa; multiplied by ``MMHG`` it is in mm^3 per second per mmHg. :func:`solve` takes any
units that fit together. Nothing here is random, and nothing knows of the retina.

What cannot be is refused with ``ValueError``, in a sentence that names the argument and
the first vessel or node that has it: a haematocrit that is no share below 1, a lumen or
a length below 0, a node that the network does not have. Beyond that the functions compute
the same however numpy has been told to report an exponential that is too small for a
number: a simulation makes numpy raise there, and the viscosity law means zero.
"""

from __future__ import annotations

import warnings

import numpy as np
from scipy import sparse
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import MatrixRankWarning, spsolve

# Pascal in one mmHg.
MMHG = 133.322
# Viscosity of blood plasma in Pa s (1.2 cP).
PLASMA = 1.2e-3
# The viscosity law is followed down to this diameter of the lumen, um: its formula has a
# pole at 1.1 um.
_NARROWEST_UM = 3.2
# A piece of a vessel counts as at least this long, mm, so that no conductance is infinite.
_SHORTEST_MM = 1e-6


def _refuse(wrong: np.ndarray, values: np.ndarray, name: str, demand: str) -> None:
    """Raise ``ValueError`` for the first value of an argument that cannot be, with the
    vessel that has it where there is one value for each."""
    if not wrong.any():
        return
    first = int(np.flatnonzero(np.ravel(wrong))[0])
    value = np.ravel(np.broadcast_to(values, np.shape(wrong)))[first]
    whose = f" of vessel {first}" if np.ndim(wrong) else ""
    raise ValueError(f"The {name}{whose} is {value}; {demand}.")


def _check_haematocrit(haematocrit: np.ndarray) -> None:
    """Refuse a haematocrit that is no share of the blood below 1."""
    _refuse(
        ~((haematocrit >= 0.0) & (haematocrit < 1.0)),
        haematocrit,
        "haematocrit",
        "a haematocrit is the share of red cells in the blood, from 0 to below 1 (0.42, "
        "not 42)",
    )


def relative_viscosity(
    diameter_um: np.ndarray, haematocrit: float | np.ndarray
) -> np.ndarray:
    """Viscosity of blood in a living vessel, in units of the viscosity of plasma.

    ``diameter_um`` is the diameter of the lumen in um and ``haematocrit`` the share of
    red cells in the blood that passes (the discharge haematocrit), one number for all
    vessels or one for each. The law is the in vivo law of Pries and Secomb (see the
    module docstring). A lumen narrower than 3.2 um is given the value of one of 3.2 um,
    so a diameter given in mm is taken for a narrow lumen without a word.

    A diameter below 0 or that is no number, and a haematocrit that is not a share from
    0 to below 1, raise ``ValueError``.
    """
    given = np.asarray(diameter_um, dtype=float)
    haematocrit = np.asarray(haematocrit, dtype=float)
    _refuse(
        ~(np.isfinite(given) & (given >= 0.0)),
        given,
        "diameter of the lumen",
        "a diameter is a number of um from 0 up",
    )
    _check_haematocrit(haematocrit)
    diameter = np.maximum(given, _NARROWEST_UM)
    # The terms of the law: the viscosity at a haematocrit of 0.45, the exponent by which
    # it follows the haematocrit (1 in narrow vessels; it changes sign at 8 um and settles
    # at -0.8 in wide ones) and the layer on the wall, which acts as a lumen 1.1 um
    # narrower. In a lumen of many millimetres an exponential is too small for a number
    # and means zero, also where numpy has been told to raise, as Vivarium tells it.
    with np.errstate(all="ignore"):
        at_045 = (
            6.0 * np.exp(-0.085 * diameter) + 3.2 - 2.44 * np.exp(-0.06 * diameter**0.645)
        )
        narrow = 1.0 / (1.0 + 1e-11 * diameter**12)
        exponent = (0.8 + np.exp(-0.075 * diameter)) * (-1.0 + narrow) + narrow
        wall_layer = (diameter / (diameter - 1.1)) ** 2
        by_haematocrit = _haematocrit_term(exponent, haematocrit)
        return (1.0 + (at_045 - 1.0) * by_haematocrit * wall_layer) * wall_layer


def _haematocrit_term(exponent: np.ndarray, haematocrit: np.ndarray) -> np.ndarray:
    """The term by which the viscosity law follows the haematocrit H with its exponent C:
    ((1 - H)^C - 1) / ((1 - 0.45)^C - 1), which is 1 at a haematocrit of 0.45.

    Each of the two differences is computed in one step from C times a logarithm. With
    the powers written out, both differences vanish where C passes zero, in a lumen of
    8.05 um, and their ratio loses a digit for every zero that C has after its point:
    at C = 1e-9 it is right to seven digits, at 1e-15 to one, and at 0 it is 0 / 0. There
    the term is its limit, log(1 - H) / log(1 - 0.45).
    """
    log_plasma, log_reference = np.log1p(-haematocrit), np.log1p(-0.45)
    with np.errstate(all="ignore"):
        term = np.expm1(exponent * log_plasma) / np.expm1(exponent * log_reference)
    return np.where(exponent == 0.0, log_plasma / log_reference, term)


def conductance(
    radius: np.ndarray,
    length: np.ndarray,
    haematocrit: float | np.ndarray,
    plasma: float = PLASMA,
) -> np.ndarray:
    """Conductance of straight pieces of vessel by Poiseuille's law, in mm^3 per second
    per Pa: the flow through a piece is its conductance times the fall of pressure
    between its ends.

    ``radius`` of the lumen and ``length`` are in mm, ``haematocrit`` is that of
    :func:`relative_viscosity` and ``plasma`` the viscosity of plasma in Pa s. A piece
    shorter than a nanometre counts as one of a nanometre, and a piece without a lumen
    conducts nothing.

    A radius or a length below 0 or that is no number, a haematocrit that is not a share
    from 0 to below 1 and a viscosity of plasma that is not above 0 raise ``ValueError``.
    """
    radius = np.asarray(radius, dtype=float)
    length = np.asarray(length, dtype=float)
    for values, name in ((radius, "radius of the lumen"), (length, "length")):
        _refuse(
            ~(np.isfinite(values) & (values >= 0.0)),
            values,
            name,
            f"a {name.split()[0]} is a number of mm from 0 up",
        )
    if not (np.ndim(plasma) == 0 and 0.0 < plasma < np.inf):
        raise ValueError(
            f"The viscosity of plasma is {plasma!r}; it is one number of Pa s above 0, "
            f"like {PLASMA}."
        )
    viscosity = plasma * relative_viscosity(2000.0 * radius, haematocrit)
    with np.errstate(all="ignore"):
        return np.pi * radius**4 / (8.0 * viscosity * np.maximum(length, _SHORTEST_MM))


def path_sum(parent: np.ndarray, cost: np.ndarray) -> np.ndarray:
    """For every node of a tree, the sum of ``cost`` over the node and all its ancestors.

    ``parent`` holds for each node the position of its parent in the arrays, and a
    negative number for a root; the arrays may hold several trees. The sums are made by
    pointer doubling: each round doubles how far every node has looked up its tree, so a
    tree that is a thousand nodes deep takes ten rounds. Parents that lead round in a
    circle raise ``ValueError``.
    """
    parent = np.asarray(parent, dtype=np.int64)
    n = len(parent)
    if len(cost) != n:
        raise ValueError(f"path_sum takes one cost per node: got {len(cost)} for {n} nodes.")
    beyond = np.flatnonzero(parent >= n)
    if len(beyond):
        raise ValueError(
            f"The parent of node {beyond[0]} is {parent[beyond[0]]}, and the tree has the "
            f"nodes 0 to {n - 1}."
        )
    ancestor = np.r_[np.where(parent >= 0, parent, n), n]
    total = np.r_[cost, 0.0]
    # enough rounds for the deepest tree that n nodes can make
    rounds_left = n.bit_length()
    while (ancestor != n).any():
        if not rounds_left:
            lost = int(np.flatnonzero(ancestor[:n] != n)[0])
            raise ValueError(
                f"The parents of node {lost} never reach a root: they lead round in a circle."
            )
        total = total + total[ancestor]
        ancestor = ancestor[ancestor]
        rounds_left -= 1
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
    """Pressures at the ``n_nodes`` nodes of a network of vessels.

    Vessel i joins the nodes ``a[i]`` and ``b[i]`` with the conductance ``g[i]``. Where
    ``fixed`` is true the pressure of a node is given, as ``fixed_value``. At every other
    node the inflow from outside the network is given, as ``source``: 0 where blood only
    passes, negative where it is taken out. The pressures returned are those at which
    every such node passes on what it receives: the flows ``g * (pressure[a] -
    pressure[b])`` of its vessels, counted away from it, add up to its ``source``.
    ``source`` is not read at a node of given pressure, nor ``fixed_value`` at any other.

    Returns the pressures and whether each node is solved. A node is solved when a
    vessel touches it and a node of given pressure can be reached from it through
    vessels. Where none can be reached, the givens fix no pressure: such nodes are
    returned as not solved, with the pressure NaN, and so is a node that no vessel
    touches. A node of given pressure keeps that pressure in either case. A vessel of
    conductance 0 and a vessel from a node to itself carry nothing and join nothing.

    The pressures come from one sparse direct solve, with the equations in the order of
    the node numbers: the same network numbered the same way gives the same pressures to
    the last bit, another numbering the same to rounding. Such a solve suits networks
    that lie nearly in a plane, as beds of vessels do (87,000 nodes take a second or
    so); nodes joined at random would fill the memory.

    Any units that fit together will do: with conductances in mm^3 per second per mmHg
    and inflows in mm^3 per second the pressures are in mmHg. A node number that the
    network does not have, a conductance that is negative or no number, and an inflow
    or a pressure that is no number where it is needed raise ``ValueError``. So does a
    network in which conductances differ by so many orders of magnitude that, to the
    precision of the numbers, a part of it reaches no given pressure.

    A flow that is computed from the pressures, ``g * (pressure[a] - pressure[b])``, has
    fewer digits than they have where the difference is small against the pressures
    themselves. On a square mesh of 240,100 nodes the nodes balance to 6e-12 of what
    passes through them between two given pressures; to 4e-10 with the conductances of
    capillaries, inflows of 20 pL per second and one given pressure of 18 mmHg; and to
    1e-7 with the same givens and conductances so large that neighbouring pressures
    differ by a millionth of their level.
    """
    a, b = np.asarray(a, dtype=np.int64), np.asarray(b, dtype=np.int64)
    g = np.asarray(g, dtype=float)
    source = np.asarray(source, dtype=float)
    fixed = np.asarray(fixed, dtype=bool)
    fixed_value = np.asarray(fixed_value, dtype=float)
    _check_network(n_nodes, a, b, g, source, fixed, fixed_value)

    joins = (g > 0.0) & (a != b)
    a, b, g = a[joins], b[joins], g[joins]
    touched = np.zeros(n_nodes, bool)
    touched[a] = True
    touched[b] = True
    adjacency = sparse.coo_matrix((np.ones(len(a)), (a, b)), shape=(n_nodes, n_nodes))
    parts, label = connected_components(adjacency, directed=False)
    grounded = np.zeros(parts, bool)
    grounded[label[fixed & touched]] = True
    solved = touched & grounded[label]
    free = solved & ~fixed
    _check_givens(source, free, "inflow")
    _check_givens(fixed_value, solved & fixed, "pressure")

    index = np.full(n_nodes, -1)
    index[free] = np.arange(free.sum())
    live = solved[a] & solved[b]
    a, b, g = a[live], b[live], g[live]
    diagonal = np.bincount(a, weights=g, minlength=n_nodes) + np.bincount(
        b, weights=g, minlength=n_nodes
    )
    rhs = np.where(free, source, 0.0)
    both = free[a] & free[b]
    rows = np.r_[index[a[both]], index[b[both]]]
    cols = np.r_[index[b[both]], index[a[both]]]
    data = np.r_[-g[both], -g[both]]
    # a neighbour of given pressure moves to the right-hand side
    for u, v in ((a, b), (b, a)):
        m = free[u] & fixed[v]
        rhs += np.bincount(u[m], weights=g[m] * fixed_value[v[m]], minlength=n_nodes)
    count = int(free.sum())
    matrix = sparse.csc_matrix(
        (
            np.r_[data, diagonal[free]],
            (np.r_[rows, np.arange(count)], np.r_[cols, np.arange(count)]),
        ),
        shape=(count, count),
    )
    pressure = np.full(n_nodes, np.nan)
    pressure[fixed] = fixed_value[fixed]
    if count:
        with warnings.catch_warnings():
            # of a singular matrix scipy warns and returns no numbers; the check below
            # says so in the words of a network
            warnings.simplefilter("ignore", MatrixRankWarning)
            # always the solver that comes with scipy, so that an installation that has
            # UMFPACK as well computes the same pressures
            pressure[free] = spsolve(matrix, rhs[free], use_umfpack=False)
        if not np.isfinite(pressure[free]).all():
            raise ValueError(
                "The pressures of the network cannot be computed: to the precision of "
                "the numbers a part of it reaches no node of given pressure. Conductances "
                "that differ by more than about fifteen orders of magnitude do that."
            )
    return pressure, solved


def _check_network(
    n_nodes: int,
    a: np.ndarray,
    b: np.ndarray,
    g: np.ndarray,
    source: np.ndarray,
    fixed: np.ndarray,
    fixed_value: np.ndarray,
) -> None:
    """Refuse a network whose arrays do not fit together or name what cannot be."""
    if not (a.ndim == 1 and a.shape == b.shape == g.shape):
        raise ValueError(
            "The vessels of a network are three flat arrays of one length, a, b and g; "
            f"got the shapes {a.shape}, {b.shape} and {g.shape}."
        )
    per_node = {"source": source, "fixed": fixed, "fixed_value": fixed_value}
    misfits = {name: v.shape for name, v in per_node.items() if v.shape != (n_nodes,)}
    if misfits:
        raise ValueError(
            f"A network of {n_nodes} nodes takes one value per node; got the shapes "
            f"{misfits}."
        )
    ends = np.r_[a, b]
    outside = ends[(ends < 0) | (ends >= n_nodes)]
    if len(outside):
        raise ValueError(
            f"A vessel ends at node {outside[0]}, and the network has the nodes 0 to "
            f"{n_nodes - 1}."
        )
    impossible = np.flatnonzero(~(np.isfinite(g) & (g >= 0.0)))
    if len(impossible):
        raise ValueError(
            f"The conductance of vessel {impossible[0]} is {g[impossible[0]]}; a "
            "conductance is a number from 0 up."
        )


def _check_givens(given: np.ndarray, needed: np.ndarray, what: str) -> None:
    """Refuse an inflow or a pressure that is no number at a node where it is needed."""
    missing = np.flatnonzero(needed & ~np.isfinite(given))
    if len(missing):
        raise ValueError(
            f"The {what} given at node {missing[0]} is {given[missing[0]]}; the pressures "
            "of its part of the network follow from it."
        )
