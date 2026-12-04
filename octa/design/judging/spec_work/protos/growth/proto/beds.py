"""The capillary beds of one field of one eye, grown as development grows them.

Order of events, as in the developing retina:

1. The arterioles and venules of the eye are there (the node table). Every tissue site of
   the growth state asks its arteriole for its demand; that is the inflow of the beds.
2. A primitive plexus fills each vascular plane wherever the layers of the eye have room
   for that bed: capillaries along the borders of tissue-fixed cells of oxygen demand. A
   cell that needs no capillary (in the avascular zone, in the oxygen of an artery, where
   the bed ends) stays empty, and the plexus runs along its border: that makes the
   terminal ring of the fovea and the capillary-free zone beside arteries.
3. In the nerve fibre layer the sprouts follow the nerve fibres instead.
4. Vessels dive: venules sink collecting venules to the outer border of the inner nuclear
   layer, where the deep plexus drains toward them; terminal arterioles go down to it from
   the intermediate plexus, which itself drains upward.
5. Flow decides what stays: the pressures of the whole network are solved with the inflow
   that each arteriole owes its sites and the pressure of the veins; the capillaries that
   carry least where the tissue is served best by others are taken away, and what carries
   more than a capillary widens into a precapillary arteriole or a postcapillary venule.

Nothing here draws from the generator of the growth engine or changes the node table.
"""

from __future__ import annotations

import time
from typing import Any

import numpy as np
import pandas as pd
from scipy import ndimage, sparse
from scipy.sparse.csgraph import connected_components
from scipy.spatial import Delaunay, cKDTree

import hemo
import interchange as ix
import tissue
from layers import UM, Layers, ramp
from vivarium_eye_vessels.retina import ARTERY, VEIN, geometry, plexus

# roles of a segment (an extra column of the segment table)
TREE, FEEDER, RPC, MESH, RING, VEN_STUB, DIVE, LINK, A1, ICP_VENULE, COLLECTING, SPOKE = range(12)
# why a vessel of the primitive plexus is not in the adult bed
REMODELLED, UNPERFUSED, BLIND = 1, 2, 3
ROLE_NAMES = (
    "arteriole or venule of the node table",
    "feeding sprout from an arteriole into the superficial bed",
    "radial capillary of the nerve fibre layer",
    "capillary of a bed",
    "terminal ring of the fovea",
    "capillary joining a venule",
    "arteriole diving straight to the intermediate bed",
    "capillary linking two beds",
    "terminal arteriole from the intermediate to the deep bed",
    "venule of the intermediate bed",
    "collecting venule of the deep bed",
    "venule of the deep bed converging on its collecting venule",
)
BEDS = ("nfl", "svp", "icp", "dcp")
BED_CODE = {"nfl": ix.NFL_BED, "svp": ix.SUPERFICIAL, "icp": ix.INTERMEDIATE, "dcp": ix.DEEP}

BED_PARAMS: dict[str, Any] = dict(
    # mm: the tables hold the network this far beyond the field (it is made further out,
    # as far as the remodelling of the field needs: two tiles, a halo and the inset)
    margin=0.4,
    # mm: spacing of the tissue-fixed lattice of places at which a cell of the primitive
    # plexus may have its centre (the plexus is the honeycomb between the cells), and the
    # jitter of a lattice point in spacings
    spacing=0.023,
    jitter=0.45,
    # the cells are chosen so that none has another within a gap of cell_gap / sqrt(cells
    # per area): of two that are too near the one of higher priority stays, and one that
    # only lost to losers comes back (cell_passes). cell_candidates places compete for one
    # cell; a honeycomb of n such cells per area has a length of foam_length * sqrt(n)
    cell_gap=0.70,
    cell_passes=2,
    cell_candidates=8.0,
    cell_gap_most=0.12,
    foam_length=1.945,
    # round the fovea the loops are long toward its centre: the gap between two cells is
    # this much longer along the radius and as much shorter across it at the outline, and
    # the same in every direction from radial_reach (mm) outside it
    radial_stretch=dict(svp=1.5, icp=1.3, dcp=1.3),
    radial_reach=0.7,
    # relative: capillary length of the primitive plexus over that of the adult bed
    primitive_excess=dict(svp=1.07, icp=1.09, dcp=1.10),
    # relative: length of a finished capillary over the length of its plexus edges
    course=dict(nfl=1.0, svp=0.97, icp=0.99, dcp=0.97),
    # mm per mm^2: capillary length per area of each bed 2 mm nasal of the fovea
    # (Chan 2012: area fraction over tube diameter; raised a little toward what its loop
    # areas ask for); for the nerve fibre layer the ceiling of all its sheets together
    length=dict(nfl=30.0, svp=28.0, icp=26.0, dcp=22.5),
    # um: the bed of the nerve fibre layer rises to that ceiling over this thickness
    # above its threshold
    rpc_rise=24.0,
    # relative spread of capillary density between eyes (log; Pinhas 2014: CV 0.10)
    density_sd=0.10,
    # eccentricity (mm) and relative density of the superficial and of the deep bed
    svp_fall=((0.0, 2.5, 4.0, 8.0, 10.0, 16.0), (1.0, 1.0, 0.78, 0.49, 0.36, 0.30)),
    dcp_fall=((0.0, 4.0, 8.0, 10.0, 16.0), (1.0, 0.96, 0.83, 0.64, 0.50)),
    # the oval on which the intermediate bed ends: centre (mm), semi-axes (mm), and its
    # relative density against the oval radius
    icp_oval=((1.05, 0.75), (8.95, 7.75)),
    icp_fall=((0.0, 0.34, 0.56, 0.77, 1.0, 1.25), (0.95, 1.0, 0.63, 0.26, 0.10, 0.0)),
    # relative density of each bed at the edge of the avascular zone, and the thickness
    # of inner retina (um above that of the edge) over which it becomes complete
    edge_density=dict(svp=0.50, icp=0.40, dcp=0.50),
    edge_rise=40.0,
    # mm: beyond this eccentricity the thickness of the inner retina no longer thins a bed
    # (from there the fall with eccentricity says how dense it is), and the width of that change
    edge_reach=(1.0, 2.0),
    # mm: the intermediate and the deep bed begin this far outside the outline: at the
    # edge of the zone there is one ring of capillaries (Wang 2011: one layer for about
    # 70 um; Bonnin 2024: the zone of the deep bed is 225 um wider)
    start_outside=dict(nfl=0.0, svp=0.0, icp=0.07, dcp=0.11),
    # mm: the cells on either side of the innermost capillaries of a bed, their pitch
    # along the outline and their distance from it
    ring_pitch=0.058,
    ring_offset=0.024,
    # mm per mm^2: no bed is made where its target is below this
    least_length=1.5,
    # --- radial capillaries of the nerve fibre layer --------------------------------------
    # mm: lattice of their starting points; shortest and longest capillary. No two of a
    # sheet run side by side closer than rpc_gap times their mean spacing (within limits,
    # mm); rpc_candidates times as many start as stay
    rpc_lattice=0.035,
    rpc_length=(0.25, 0.70),
    rpc_gap=0.48,
    rpc_gap_limits=(0.014, 0.15),
    rpc_candidates=3.0,
    rpc_passes=3,
    # mm: along a radial capillary, a link to the superficial bed about every so far
    rpc_link_every=0.30,
    # mm: neighbouring radial capillaries of a sheet join each other about every so far
    # along them, where another runs within the reach (Chan 2012: loops of 4,940 um^2)
    rpc_join_every=0.125,
    rpc_join_reach=0.07,
    # --- oxygen: the capillary-free zone --------------------------------------------------
    # um from the wall of an artery, its spread between eyes (log), and the lumen
    # diameters (um) between which it rises from nothing to its full width
    free_zone=38.0,
    free_zone_sd=0.20,
    free_zone_calibers=(8.0, 26.0),
    # --- lumens ---------------------------------------------------------------------------
    # um: capillary lumen of an eye of average caliber (the capillary anchor of the caliber
    # law of the geometry; the caliber trait of the eye multiplies it), spread within an
    # eye (log)
    lumen=6.0,
    lumen_sd=0.14,
    # a vessel of a bed that carries more than a capillary is wider by (flow / capillary
    # flow) ** exponent on the arteriolar and on the venular side, up to a limit (um)
    capillary_flow=20e-6,
    widening=dict(art=0.30, ven=0.36),
    widest=17.0,
    # um: mean and SD of terminal arterioles, venules of the intermediate bed, collecting
    # venules (An 2020: a1, v1 to v2, v3)
    a1_lumen=(8.4, 0.8),
    icp_venule_lumen=(10.5, 1.2),
    collecting_lumen=(18.8, 4.0),
    # um: the venules of the deep bed that converge on a collecting venule (v1 of An 2020)
    spoke_lumen=(9.8, 0.9),
    # --- wiring ---------------------------------------------------------------------------
    # mm: a vessel joins a bed at its nearest junction within this distance; a capillary
    # links two beds only where their junctions lie this near above each other
    join_reach=0.085,
    link_reach=0.035,
    # per mm^2: most places at which arterioles open into the beds (terminal arterioles;
    # where the tissue sites are denser than this, every site has its own), and most
    # places at which venules take the beds up; the spread between eyes (log)
    pathways=32.0,
    pathways_sd=0.20,
    # mm: no draining pathway this near a feeding one
    drain_from_feed=0.108,
    # which beds the draining pathways take up (An 2020 Fig. 10 and Cabral 2022 Fig. 2, mean)
    drain_patterns={"svp": 0.33, "svp+icp": 0.245, "svp+icp+dcp": 0.155, "icp+dcp": 0.185, "icp": 0.055, "dcp": 0.025, "svp+dcp": 0.005},
    # um: lumen of a feeding sprout (a2 of An 2020)
    feeder_lumen=10.9,
    # share of arteriolar pathways that go straight to the intermediate bed (An 2020)
    direct_share=0.21,
    # um: an arteriolar pathway is what hangs on the first vessel thinner than this
    pathway_caliber=15.0,
    # share of the other feeding arterioles that go on down to the intermediate bed
    sprout_down=0.9,
    # per mm^2: capillary links between the superficial and the intermediate bed at
    # tissue-fixed places
    link_density=10.0,
    # terminal arterioles of the deep bed: how many leave the intermediate bed where a
    # feeding arteriole has reached it, within what distance (mm) of that place, and no
    # nearer than this (mm) to a collecting venule
    a1_per_landing=2,
    a1_reach=0.11,
    a1_from_vortex=0.10,
    # --- flow -----------------------------------------------------------------------------
    # mm^3 per second: total retinal blood flow of an eye of average caliber (44 uL/min).
    # The flow of an eye follows the cube of its caliber trait (an eye with wider vessels
    # carries more blood at the same pressures) times a spread of its own (log)
    total_flow=44.0 / 60.0,
    total_flow_sd=0.12,
    # mmHg: where the central artery leaves the nerve (about two thirds of the mean
    # pressure of the arm) and where the central vein enters it (a little above the
    # pressure of the eye)
    artery_pressure=62.0,
    vein_pressure=18.0,
    # discharge haematocrit of the trees and of the beds
    haematocrit=dict(tree=0.42, bed=0.36),
    # mm^3 per second: a capillary that carries less than this is unperfused and goes
    unperfused=0.5e-6,
    # --- remodelling ----------------------------------------------------------------------
    # mm: side of a tile of tissue that is remodelled as one, and the halo round it
    tile=0.5,
    halo=0.4,
    # mm: the plexus is the same in every field only this far inside the border of a field
    tile_inset=0.15,
    # rounds in which the excess of the primitive plexus is taken away, and how much of
    # the excess a round may take where flow and oxygen allow it
    prune_rounds=3,
    prune_haste=1.6,
    # relative: nothing is taken away where a bed has no more than this of its adult
    # density; a capillary without flow goes only where the bed keeps this less 0.1
    keep_full=1.0,
    # mm: reach of the oxygen of a capillary into the tissue
    oxygen_reach=0.028,
    # what stays: (flow / typical flow + floor) ** flow_weight / (oxygen from the other
    # capillaries) ** oxygen_weight
    flow_floor=0.05,
    flow_weight=1.0,
    oxygen_weight=1.0,
    # --- geometry of a finished capillary -------------------------------------------------
    # um: amplitude of the wander of each bed, mm: its wavelengths
    wander=dict(nfl=6.0, svp=7.0, icp=11.0, dcp=5.5),
    wander_lengths=(0.03, 0.07, 0.16),
    # relative: a capillary between two junctions bows sideways by up to this share of its length
    bow=dict(nfl=0.0, svp=0.10, icp=0.16, dcp=0.07),
    # mm: longest piece of a capillary in the tables
    piece=0.016,
)


class Graph:
    """Nodes and segments while the network is made."""

    FIELDS = ("a", "b", "radius", "kind", "bed", "role", "prunable", "given", "key")

    def __init__(self) -> None:
        self._x: list[np.ndarray] = []
        self._y: list[np.ndarray] = []
        self._d: list[np.ndarray] = []
        self.count = 0
        self._e: dict[str, list[np.ndarray]] = {k: [] for k in self.FIELDS}
        self._cache: tuple[np.ndarray, np.ndarray] | None = None

    def add_nodes(self, xy: np.ndarray, depth: np.ndarray | float) -> np.ndarray:
        xy = np.atleast_2d(np.asarray(xy, dtype=float))
        self._x.append(xy[:, 0])
        self._y.append(xy[:, 1])
        self._d.append(np.broadcast_to(np.asarray(depth, dtype=float), (len(xy),)).copy())
        ids = np.arange(self.count, self.count + len(xy))
        self.count += len(xy)
        self._cache = None
        return ids

    def add_edges(
        self,
        a: np.ndarray,
        b: np.ndarray,
        radius: np.ndarray | float,
        kind: int,
        bed: int,
        role: int,
        prunable: bool = False,
        given: np.ndarray | float = np.nan,
        key: np.ndarray | int = 0,
    ) -> None:
        a = np.atleast_1d(np.asarray(a, dtype=np.int64))
        n = len(a)
        if n == 0:
            return
        self._e["a"].append(a)
        self._e["b"].append(np.atleast_1d(np.asarray(b, dtype=np.int64)))
        self._e["radius"].append(np.broadcast_to(np.asarray(radius, dtype=float), (n,)).copy())
        self._e["kind"].append(np.full(n, kind, dtype=np.int64))
        self._e["bed"].append(np.full(n, bed, dtype=np.int64))
        self._e["role"].append(np.full(n, role, dtype=np.int64))
        self._e["prunable"].append(np.full(n, prunable, dtype=bool))
        self._e["given"].append(np.broadcast_to(np.asarray(given, dtype=float), (n,)).copy())
        self._e["key"].append(np.broadcast_to(np.asarray(key).astype(np.int64), (n,)).copy())

    def nodes(self) -> tuple[np.ndarray, np.ndarray]:
        if self._cache is None:
            self._cache = (
                np.column_stack([np.concatenate(self._x), np.concatenate(self._y)]),
                np.concatenate(self._d),
            )
        return self._cache

    def edges(self) -> dict[str, np.ndarray]:
        return {k: np.concatenate(v) for k, v in self._e.items()}


def foam(points: np.ndarray, spacing: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """The honeycomb between cells that have ``points`` as their centres (their Voronoi
    diagram): its vertices, its edges as pairs of vertices, and for every edge the two
    cells it runs between. A vertex is the circumcentre of three neighbouring cells, so it
    is the same whatever larger set of points it is computed in."""
    tri = Delaunay(points)
    simplices, neighbors = tri.simplices, tri.neighbors
    p0, p1, p2 = points[simplices[:, 0]], points[simplices[:, 1]], points[simplices[:, 2]]
    d = 2.0 * (p0[:, 0] * (p1[:, 1] - p2[:, 1]) + p1[:, 0] * (p2[:, 1] - p0[:, 1]) + p2[:, 0] * (p0[:, 1] - p1[:, 1]))
    d = np.where(np.abs(d) < 1e-15, 1e-15, d)
    s0, s1, s2 = (p0**2).sum(1), (p1**2).sum(1), (p2**2).sum(1)
    cx = (s0 * (p1[:, 1] - p2[:, 1]) + s1 * (p2[:, 1] - p0[:, 1]) + s2 * (p0[:, 1] - p1[:, 1])) / d
    cy = (s0 * (p2[:, 0] - p1[:, 0]) + s1 * (p0[:, 0] - p2[:, 0]) + s2 * (p1[:, 0] - p0[:, 0])) / d
    centre = np.column_stack([cx, cy])
    good = np.hypot(*(centre - p0).T) < 2.2 * spacing[simplices].mean(axis=1)
    t = np.repeat(np.arange(len(simplices)), 3)
    k = np.tile(np.arange(3), len(simplices))
    other = neighbors[t, k]
    use = (other > t) & good[t] & good[np.maximum(other, 0)]
    t, k, other = t[use], k[use], other[use]
    # the edge opposite corner k of triangle t runs between the two other corners
    left = simplices[t, (k + 1) % 3]
    right = simplices[t, (k + 2) % 3]
    return centre, np.column_stack([t, other]), left, right


def hard_core(
    points: np.ndarray, gap: np.ndarray, priority: np.ndarray, passes: int, always: np.ndarray | None = None,
    axis: np.ndarray | None = None, stretch: np.ndarray | None = None,
) -> np.ndarray:
    """Which of the points stay when none may have another within its gap. Of two that are
    too near each other the one of higher priority stays; a point that lost only to points
    which lost themselves comes back in the next pass. ``always`` points stay whatever
    happens and keep the others at their distance. Every point decides from the points
    within ``passes`` gaps of it, so every field agrees on it. With ``axis`` (radians) and
    ``stretch`` the gap of a point is that much longer along its axis and that much
    shorter across it: the cells become long along the axis and keep their number."""
    n = len(points)
    chosen = np.zeros(n, bool) if always is None else always.copy()
    if n < 2:
        return np.ones(n, bool)
    near = cKDTree(points).query_ball_point(points, gap if stretch is None else gap * stretch)
    count = np.fromiter((len(c) for c in near), dtype=np.int64, count=n)
    i = np.repeat(np.arange(n), count)
    j = np.fromiter((k for c in near for k in c), dtype=np.int64, count=int(count.sum()))
    m = i != j
    if stretch is not None:
        d = points[j] - points[i]
        along = d[:, 0] * np.cos(axis[i]) + d[:, 1] * np.sin(axis[i])
        across = -d[:, 0] * np.sin(axis[i]) + d[:, 1] * np.cos(axis[i])
        m &= np.hypot(along / stretch[i], across * stretch[i]) < gap[i]
    return keep_apart(n, i[m], j[m], priority, passes, chosen)


def keep_apart(n: int, i: np.ndarray, j: np.ndarray, priority: np.ndarray, passes: int, chosen: np.ndarray | None = None) -> np.ndarray:
    """Which of ``n`` things stay when the pairs (i, j) may not both stay: of a pair the one
    of higher priority, and in the next pass those that lost only to losers."""
    i, j = np.r_[i, j], np.r_[j, i]
    chosen = np.zeros(n, bool) if chosen is None else chosen
    open_ = ~chosen
    blocked = np.zeros(n, bool)
    blocked[i[chosen[j]]] = True
    open_ &= ~blocked
    for _ in range(passes):
        live = open_[i] & open_[j]
        beaten = np.zeros(n, bool)
        beaten[i[live & (priority[j] > priority[i])]] = True
        new = open_ & ~beaten
        chosen |= new
        blocked = np.zeros(n, bool)
        blocked[i[new[j]]] = True
        open_ &= ~new & ~blocked
    return chosen


def chain_ends(label: np.ndarray, a: np.ndarray, b: np.ndarray, n_nodes: int) -> tuple[np.ndarray, np.ndarray]:
    """The ends of chains of edges: for edges with chain ``label`` between nodes ``a`` and
    ``b``, the (label, node) of every node that one edge of the chain touches only once."""
    pair = np.r_[label, label].astype(np.int64) * n_nodes + np.r_[a, b]
    unique, counts = np.unique(pair, return_counts=True)
    once = unique[counts == 1]
    return once // n_nodes, once % n_nodes


def round_corners(xy: np.ndarray, ka: np.ndarray, kb: np.ndarray, role: np.ndarray, foam_node: np.ndarray) -> np.ndarray:
    """Round the corners of the honeycomb: a node between two others moves toward their
    middle, a junction a little toward the middle of its neighbours; a node of the terminal
    ring follows the ring. ``ka``, ``kb``, ``role`` are the vessels that are there."""
    n = len(xy)
    xy = xy.copy()
    in_plane = np.isin(role, (MESH, RING))
    pa, pb = ka[in_plane], kb[in_plane]
    plane_degree = np.bincount(pa, minlength=n) + np.bincount(pb, minlength=n)
    on_ring = role == RING
    ring_degree = np.bincount(ka[on_ring], minlength=n) + np.bincount(kb[on_ring], minlength=n)
    ring_node = ring_degree == 2
    free = foam_node & (plane_degree >= 2)
    for _ in range(2):
        total = np.zeros((n, 2))
        np.add.at(total, pa, xy[pb])
        np.add.at(total, pb, xy[pa])
        mean = total / np.maximum(plane_degree, 1)[:, None]
        ring_total = np.zeros((n, 2))
        np.add.at(ring_total, ka[on_ring], xy[kb[on_ring]])
        np.add.at(ring_total, kb[on_ring], xy[ka[on_ring]])
        mean = np.where(ring_node[:, None], 0.5 * ring_total, mean)
        pull = np.where(ring_node, 0.3, np.where(plane_degree == 2, 0.4, 0.15))[:, None]
        xy = np.where(free[:, None], xy + pull * (mean - xy), xy)
    return xy


def matern(points: np.ndarray, priority: np.ndarray, gap: float) -> np.ndarray:
    """Which of the points stay when none may have a neighbour of higher priority within
    ``gap``: a rule that a place can apply to itself, so every field agrees on it."""
    keep = np.ones(len(points), bool)
    if len(points) < 2:
        return keep
    pairs = cKDTree(points).query_pairs(gap, output_type="ndarray")
    if len(pairs):
        loser = np.where(priority[pairs[:, 0]] < priority[pairs[:, 1]], pairs[:, 0], pairs[:, 1])
        keep[loser] = False
    return keep


def template_of_directions(
    points: np.ndarray, anat: dict[str, Any], p: dict[str, Any]
) -> tuple[np.ndarray, np.ndarray]:
    """Axis (radians) and strength of the engine's template of directions at points, read
    off plexus._direction_field with two probe edges per point."""
    probe = 0.01

    def log_factor(angle: float) -> np.ndarray:
        step = 0.5 * probe * np.array([np.cos(angle), np.sin(angle)])
        return np.log(
            plexus._direction_field(points - step, points + step, np.full(len(points), probe), anat, p)
        )

    l0, l45 = log_factor(0.0), log_factor(np.pi / 4)
    return 0.5 * np.arctan2(-l45, -l0), np.hypot(l0, l45)


def chains(a: np.ndarray, b: np.ndarray, alive: np.ndarray, joinable: np.ndarray, group: np.ndarray, n_nodes: int) -> np.ndarray:
    """A label per edge: edges that follow each other through a node which no other
    vessel touches share one, if both are ``joinable`` and of one ``group``."""
    live = np.flatnonzero(alive)
    ends = np.r_[a[live], b[live]]
    edge = np.r_[live, live]
    order = np.argsort(ends, kind="stable")
    ends, edge = ends[order], edge[order]
    degree = np.bincount(ends, minlength=n_nodes)
    first = np.cumsum(degree) - degree
    two = np.flatnonzero(degree == 2)
    e1, e2 = edge[first[two]], edge[first[two] + 1]
    join = joinable[e1] & joinable[e2] & (group[e1] == group[e2])
    e1, e2 = e1[join], e2[join]
    graph = sparse.coo_matrix((np.ones(len(e1)), (e1, e2)), shape=(len(a), len(a)))
    return connected_components(graph, directed=False)[1]


class Field:
    """One field of one eye: everything from the trees to the finished tables."""

    def __init__(
        self,
        state: dict[str, Any],
        table: pd.DataFrame,
        seed: int,
        centre: tuple[float, float],
        side: float,
        params: dict[str, Any] | None = None,
        layer_params: dict[str, Any] | None = None,
        verbose: bool = False,
    ) -> None:
        self.p = {**BED_PARAMS, **(params or {})}
        self.state, self.table, self.seed = state, table, int(seed)
        self.centre, self.side = (float(centre[0]), float(centre[1])), float(side)
        self.anat = state["anat"]
        self.layers = Layers(self.anat, seed, layer_params)
        # the network is made as far out as the remodelling of the field needs, and the
        # tables hold it to the margin
        self.pad = max(self.p["margin"], 2.0 * self.p["tile"] + self.p["halo"] + self.p["tile_inset"])
        half = 0.5 * side + self.pad
        self.box = (self.centre[0] - half, self.centre[0] + half, self.centre[1] - half, self.centre[1] + half)
        half = 0.5 * side + self.p["margin"]
        self.out_box = (self.centre[0] - half, self.centre[0] + half, self.centre[1] - half, self.centre[1] + half)
        z, p = self.layers.z, self.p
        self.traits = dict(
            density=float(np.exp(p["density_sd"] * z[6])),
            free_zone_um=float(p["free_zone"] * np.exp(p["free_zone_sd"] * z[7])),
            pathways=float(p["pathways"] * np.exp(p["pathways_sd"] * z[8])),
            lumen_um=float(p["lumen"] * self.anat["eye"]["caliber"]),
            total_flow=float(p["total_flow"] * self.anat["eye"]["caliber"] ** 3 * np.exp(p["total_flow_sd"] * z[10])),
        )
        self.g = Graph()
        self.fixed: dict[int, float] = {}
        self.source: dict[int, float] = {}
        self.mesh_nodes: dict[str, np.ndarray] = {}
        self.vertex_key: dict[int, int] = {}
        self.rpc_lines: list[dict[str, Any]] = []
        self.timing: dict[str, float] = {}
        self.notes: dict[str, Any] = {}
        self.verbose = verbose
        self._clock = time.time()
        self._mesh_tree: dict[str, tuple[cKDTree, np.ndarray]] = {}

    def _tick(self, name: str) -> None:
        now = time.time()
        self.timing[name] = round(now - self._clock, 2)
        if self.verbose:
            print(f"  {name}: {now - self._clock:.1f} s", flush=True)
        self._clock = now

    def inside(self, xy: np.ndarray, pad: float = 0.0) -> np.ndarray:
        x0, x1, y0, y1 = self.box
        return (xy[:, 0] >= x0 - pad) & (xy[:, 0] < x1 + pad) & (xy[:, 1] >= y0 - pad) & (xy[:, 1] < y1 + pad)

    # ------------------------------------------------------------------ targets
    def target(self, bed: str, xy: np.ndarray, sheet: int = 0, zone: bool = True) -> np.ndarray:
        """Capillary length per area (mm per mm^2) that the adult bed has at points; with
        ``zone`` false, what it would have if there were no avascular zone."""
        p, lay = self.p, self.layers
        x, y = xy[:, 0], xy[:, 1]
        r = np.hypot(x, y)
        outside = lay.outside_zone(x, y) - p["start_outside"][bed]
        from_disc = np.hypot(x - lay.disc[0], y - lay.disc[1])
        if bed == "nfl":
            presence = lay.bed_presence(x, y)
            rise = 1.0 - np.exp(-np.maximum(presence["nfl_um"] - lay.p["rpc_threshold"], 0.0) / p["rpc_rise"])
            sheets = np.maximum(presence["rpc_sheets"], 1)
            value = p["length"]["nfl"] * rise / sheets * (presence["rpc_sheets"] > sheet)
            value = value * (from_disc > lay.disc_radius)
        else:
            inner_um = lay.boundaries(x, y)["opl"] / UM
            edge = lay.traits["edge_inner_um"]
            low = p["edge_density"][bed]
            near_fovea = low + (1.0 - low) * np.maximum(ramp(inner_um, edge, edge + p["edge_rise"]), ramp(r, *p["edge_reach"]))
            if bed == "svp":
                value = p["length"]["svp"] * np.interp(r, *p["svp_fall"])
            elif bed == "icp":
                (cx, cy), (ax, ay) = p["icp_oval"]
                rho = np.hypot((x - cx) / ax, (y - cy) / ay)
                value = p["length"]["icp"] * np.interp(rho, *p["icp_fall"])
            else:
                value = p["length"]["dcp"] * np.interp(r, *p["dcp_fall"])
            value = value * near_fovea * ramp(from_disc, 0.92 * lay.disc_radius, 1.05 * lay.disc_radius)
        return value * self.traits["density"] * ((outside > 0) | (not zone))

    # ------------------------------------------------------------------ 1. the trees
    def trees(self) -> None:
        p, lay = self.p, self.layers
        table = self.table
        ids = table.index.to_numpy()
        if not np.array_equal(ids, np.arange(len(ids))):
            raise ValueError("The node table is expected to be indexed 0 .. n-1.")
        xy_all = table[["x", "y"]].to_numpy(dtype=float)
        parent = table["parent"].to_numpy()
        radius = table["radius"].to_numpy(dtype=float)
        vtype = table["vtype"].to_numpy()
        flow = table["flow"].to_numpy(dtype=float)
        # pressures along both trees of the whole eye, from their flows and calibers
        roots = parent < 0
        total = float(flow[roots & (vtype == ARTERY)].sum())
        self.per_demand = self.traits["total_flow"] / total  # mm^3/s per mm^2 of demand
        length = np.where(parent >= 0, np.hypot(*(xy_all - xy_all[np.maximum(parent, 0)]).T), 0.0)
        conduct = hemo.conductance(radius, np.maximum(length, 1e-5), p["haematocrit"]["tree"])
        drop = np.where(parent >= 0, flow * self.per_demand / conduct, 0.0) / hemo.MMHG
        fall = hemo.path_sum(parent, drop)
        pressure = np.where(vtype == ARTERY, p["artery_pressure"] - fall, p["vein_pressure"] + fall)
        self.tree_pressure_all = pressure
        near = self.inside(xy_all, pad=0.6)
        keep = near.copy()
        keep[parent[near & (parent >= 0)]] = True  # the upstream end of every kept segment
        local = np.full(len(table), -1)
        local[keep] = np.arange(keep.sum())
        self.t_id = ids[keep]
        self.t_xy = xy_all[keep]
        self.t_radius = radius[keep]
        self.t_vtype = vtype[keep]
        self.t_flow = flow[keep]
        self.t_site = table["site"].to_numpy()[keep]
        self.t_parent = np.where(parent[keep] >= 0, local[np.maximum(parent[keep], 0)], -1)
        self.t_pressure = pressure[keep]
        self.local_of = local
        diameter_um = 2000.0 * self.t_radius
        # depth of the lumen centre: wide vessels lie under the inner limiting membrane,
        # thin ones at the level of the superficial bed, arterioles before venules
        b = lay.boundaries(self.t_xy[:, 0], self.t_xy[:, 1])
        thick = b["thickness"]
        d_mm = 2.0 * self.t_radius
        vein = self.t_vtype == VEIN
        surface = 0.004 + (0.62 + 0.10 * vein) * d_mm
        level = b["nfl"] + np.where(vein, 0.80, 0.45) * thick["gcl"]
        w = ramp(diameter_um, 12.0, 40.0)
        self.t_depth = np.maximum(w * surface + (1.0 - w) * level, 0.003 + 0.62 * d_mm)
        self.t_depth_plain = self.t_depth.copy()
        self._crossings()
        self.t_node = self.g.add_nodes(self.t_xy, self.t_depth)
        has = self.t_parent >= 0
        child = np.flatnonzero(has)
        for vessel_type in (ARTERY, VEIN):
            m = self.t_vtype[child] == vessel_type
            self.g.add_edges(
                self.t_node[self.t_parent[child[m]]],
                self.t_node[child[m]],
                self.t_radius[child[m]],
                vessel_type,
                ix.SUPERFICIAL,
                TREE,
                given=self.t_flow[child[m]] * self.per_demand * (1.0 if vessel_type == ARTERY else -1.0),
                key=self.t_id[child[m]],
            )
        # samples along the vessels, for distances from tissue to a vessel
        a, bnode = self.t_parent[child], child
        seg_len = np.hypot(*(self.t_xy[a] - self.t_xy[bnode]).T)
        count = np.maximum(np.ceil(seg_len / 0.006).astype(int), 1)
        seg = np.repeat(np.arange(len(child)), count)
        offset = np.arange(len(seg)) - np.repeat(np.cumsum(count) - count, count)
        t = (offset + 0.5) / count[seg]
        self.s_xy = self.t_xy[a[seg]] * (1 - t[:, None]) + self.t_xy[bnode[seg]] * t[:, None]
        self.s_node = np.where(t < 0.5, a[seg], bnode[seg])  # the nearer end, a local tree node
        self.s_radius = self.t_radius[bnode[seg]]
        self.s_vtype = self.t_vtype[bnode[seg]]
        self.s_depth = self.t_depth[a[seg]] * (1 - t) + self.t_depth[bnode[seg]] * t
        self.art_index = np.flatnonzero(self.s_vtype == ARTERY)
        self.ven_index = np.flatnonzero(self.s_vtype == VEIN)
        self.art_tree = cKDTree(self.s_xy[self.art_index])
        self.ven_tree = cKDTree(self.s_xy[self.ven_index])
        self.all_tree = cKDTree(self.s_xy)
        # venous nodes hold the pressure of the venous tree
        for node, value in zip(self.t_node[vein], self.t_pressure[vein]):
            self.fixed[int(node)] = float(value)
        self._tick("trees")

    def _crossings(self) -> None:
        """Where an artery crosses a vein one of them is on top: the artery in about 70 %
        of crossings (Feist 1992: temporal 74 %, nasal 60 %), by a hash of the crossing.
        The other dips under it over a few vessel widths."""
        child = np.flatnonzero(self.t_parent >= 0)
        art, ven = child[self.t_vtype[child] == ARTERY], child[self.t_vtype[child] == VEIN]
        self.crossings: list[dict[str, Any]] = []
        if len(art) == 0 or len(ven) == 0:
            return
        mid_v = 0.5 * (self.t_xy[self.t_parent[ven]] + self.t_xy[ven])
        mid_a = 0.5 * (self.t_xy[self.t_parent[art]] + self.t_xy[art])
        pairs = cKDTree(mid_v).query_ball_point(mid_a, 0.06)
        depth = self.t_depth.copy()
        for i, near in enumerate(pairs):
            if not near:
                continue
            p1, p2 = self.t_xy[self.t_parent[art[i]]], self.t_xy[art[i]]
            for j in near:
                p3, p4 = self.t_xy[self.t_parent[ven[j]]], self.t_xy[ven[j]]
                d1, d2 = p2 - p1, p4 - p3
                den = d1[0] * d2[1] - d1[1] * d2[0]
                if abs(den) < 1e-12:
                    continue
                s = ((p3[0] - p1[0]) * d2[1] - (p3[1] - p1[1]) * d2[0]) / den
                u = ((p3[0] - p1[0]) * d1[1] - (p3[1] - p1[1]) * d1[0]) / den
                if not (0.0 <= s < 1.0 and 0.0 <= u < 1.0):
                    continue
                point = p1 + s * d1
                na, nv = art[i], ven[j]
                nasal = point[0] > self.layers.disc[0]
                superior = point[1] > self.layers.disc[1]
                share = 0.60 if nasal else (0.78 if superior else 0.70)
                on_top = bool(tissue.hash01(self.seed, tissue.CROSSING, self.t_id[na], self.t_id[nv]) < share)
                top, low = (na, nv) if on_top else (nv, na)
                r_top, r_low = self.t_radius[top], self.t_radius[low]
                # the upper one keeps to the inner surface, the lower one passes below it
                top_depth = max(min(self.t_depth[top], self.t_depth[low]), 0.003 + r_top)
                need_low = top_depth + 1.15 * r_top + 1.15 * r_low + 0.002 - self.t_depth[low]
                need_top = top_depth - self.t_depth[top]
                self.crossings.append(
                    dict(x=float(point[0]), y=float(point[1]), artery_on_top=on_top,
                         artery_um=float(2000 * self.t_radius[na]), vein_um=float(2000 * self.t_radius[nv]))
                )
                reach = 3.0 * (r_top + r_low) + 0.02
                for vessel, need in ((low, need_low), (top, need_top)):
                    if abs(need) < 1e-6:
                        continue
                    for start in (vessel, self.t_parent[vessel]):
                        node, steps = start, 0
                        while node >= 0 and steps < 12:
                            dist = np.hypot(*(self.t_xy[node] - point))
                            if dist > 2.5 * reach:
                                break
                            bump = need * np.exp(-((dist / reach) ** 2))
                            if need > 0:
                                depth[node] = max(depth[node], self.t_depth[node] + bump)
                            else:
                                depth[node] = max(min(depth[node], self.t_depth[node] + bump), 0.003 + self.t_radius[node])
                            node, steps = self.t_parent[node], steps + 1
        self.t_depth = depth

    def vessel_distance(self, xy: np.ndarray, which: str) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """Distance (mm) from points to the nearest centreline of an artery ('art'), a vein
        ('ven') or any vessel ('all'), the lumen radius there, the local tree node and the
        depth of the vessel there."""
        tree, index = {
            "art": (self.art_tree, self.art_index),
            "ven": (self.ven_tree, self.ven_index),
            "all": (self.all_tree, np.arange(len(self.s_xy))),
        }[which]
        dist, near = tree.query(xy)
        sample = index[np.minimum(near, len(index) - 1)]
        return dist, self.s_radius[sample], self.s_node[sample], self.s_depth[sample]

    def free_zone(self, radius_mm: np.ndarray) -> np.ndarray:
        """Width (mm) of the capillary-free zone outside the wall of an artery."""
        lo, hi = self.p["free_zone_calibers"]
        return self.traits["free_zone_um"] * UM * ramp(2000.0 * radius_mm, lo, hi)

    # ------------------------------------------------------------------ 2. primitive plexus
    def _ring_cells(self, bed: str) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Two rows of cells on either side of the innermost capillaries of a bed, so that
        these run along the outline of the eye as one closed ring of loops."""
        p, lay = self.p, self.layers
        start = p["start_outside"][bed]
        theta = np.linspace(0.0, 2.0 * np.pi, 1441)
        r = lay.outline(theta) + start
        perimeter = float(np.hypot(np.diff(r), 0.5 * (r[1:] + r[:-1]) * np.diff(theta)).sum())
        count = max(int(round(perimeter / p["ring_pitch"])), 12)
        k = np.arange(count)
        stream = tissue.LATTICE + 5 + BEDS.index(bed)
        h = [tissue.hash01(self.seed, stream, k, np.int64(j)) for j in range(4)]
        t_out = (k + 0.5 + 0.5 * (h[0] - 0.5)) * 2.0 * np.pi / count
        t_in = (k + 0.5 * (h[1] - 0.5)) * 2.0 * np.pi / count
        off = p["ring_offset"]
        r_out = lay.outline(t_out) + start + off * (0.8 + 0.5 * h[2])
        r_in = lay.outline(t_in) + start - off * (0.8 + 0.5 * h[3])
        cells = np.vstack([
            np.column_stack([r_out * np.cos(t_out), r_out * np.sin(t_out)]),
            np.column_stack([r_in * np.cos(t_in), r_in * np.sin(t_in)]),
        ])
        ci = np.r_[-(10**6) - k, -(10**6) - k]
        cj = np.r_[np.full(count, 1), np.full(count, -1)]
        return cells, ci, cj

    def plexus_of(self, bed: str) -> None:
        """The primitive plexus of one bed: a honeycomb between tissue-fixed cells,
        wherever the layers of the eye have room for the bed. A cell that the bed does not
        supply (inside the avascular zone, in the oxygen of an artery, beyond the end of
        the bed) is empty, and the plexus runs along its border."""
        p, lay = self.p, self.layers
        spacing = p["spacing"]
        index = BEDS.index(bed)
        stream = tissue.LATTICE + index
        pad = 0.5
        box = (self.box[0] - pad, self.box[1] + pad, self.box[2] - pad, self.box[3] + pad)
        cells, ci, cj = tissue.lattice(self.seed, stream, spacing, box, p["jitter"])
        # as many cells as the adult bed needs loops; inside the avascular zone as many as
        # just outside it
        outside = lay.outside_zone(cells[:, 0], cells[:, 1]) - p["start_outside"][bed]
        probe = cells.copy()
        near = outside < 0.06
        if near.any():
            theta = np.arctan2(cells[near, 1], cells[near, 0])
            r = lay.outline(theta) + p["start_outside"][bed] + 0.06
            probe[near] = np.column_stack([r * np.cos(theta), r * np.sin(theta)])
        wanted = p["primitive_excess"][bed] * self.target(bed, probe, zone=False) / p["course"][bed]
        cells_per_area = (wanted / p["foam_length"]) ** 2
        lattice_per_area = 1.0 / (np.sqrt(3.0) / 2.0 * spacing**2)
        # where the bed is thin the cells keep the largest gap and are thinned afterwards
        least_cells = (p["cell_gap"] / p["cell_gap_most"]) ** 2
        packed = np.maximum(cells_per_area, least_cells)
        place = tissue.hash01(self.seed, tissue.THIN + index, ci, cj) < p["cell_candidates"] * packed / lattice_per_area
        place &= wanted > 0.5 * p["least_length"]
        place &= np.abs(outside) > 1.9 * p["ring_offset"]  # the two rows of the ring stand here
        cells, ci, cj, cells_per_area, packed = cells[place], ci[place], cj[place], cells_per_area[place], packed[place]
        ring_cells, ring_i, ring_j = self._ring_cells(bed)
        near_box = self.inside(ring_cells, pad=pad)
        ring_cells, ring_i, ring_j = ring_cells[near_box], ring_i[near_box], ring_j[near_box]
        ring_density = np.full(len(ring_cells), 1.0 / (p["ring_pitch"] * 2.0 * p["ring_offset"]))
        is_ring = np.r_[np.zeros(len(cells), bool), np.ones(len(ring_cells), bool)]
        cells = np.vstack([cells, ring_cells])
        ci, cj = np.r_[ci, ring_i], np.r_[cj, ring_j]
        cells_per_area = np.r_[cells_per_area, ring_density]
        packed = np.r_[packed, ring_density]
        priority = tissue.hash01(self.seed, tissue.THIN + index, ci, cj, np.int64(1))
        beyond = lay.outside_zone(cells[:, 0], cells[:, 1]) - p["start_outside"][bed]
        stretch = 1.0 + (p["radial_stretch"][bed] - 1.0) * (1.0 - ramp(beyond, 0.05, p["radial_reach"])) * ~is_ring
        kept = hard_core(cells, p["cell_gap"] / np.sqrt(packed), priority, p["cell_passes"], always=is_ring,
                         axis=np.arctan2(cells[:, 1], cells[:, 0]), stretch=stretch)
        kept &= is_ring | (tissue.hash01(self.seed, tissue.THIN + index, ci, cj, np.int64(2)) < cells_per_area / packed)
        cells, ci, cj, cells_per_area = cells[kept], ci[kept], cj[kept], cells_per_area[kept]
        if len(cells) < 8:
            self.mesh_nodes[bed] = np.zeros(0, dtype=np.int64)
            return
        outside = lay.outside_zone(cells[:, 0], cells[:, 1]) - p["start_outside"][bed]
        supplied = self.target(bed, cells) > p["least_length"]
        in_zone = outside <= 0
        if bed == "svp":
            # oxygen: no capillary grows in the sleeve round an artery
            dist, radius, _, _ = self.vessel_distance(cells, "art")
            supplied &= dist > radius + self.free_zone(radius)
        if supplied.sum() < 8:
            self.mesh_nodes[bed] = np.zeros(0, dtype=np.int64)
            return
        local_spacing = 1.0 / np.sqrt(np.sqrt(3.0) / 2.0 * np.maximum(cells_per_area, 1.0))
        vertex, edges, left, right = foam(cells, local_spacing)
        keep = supplied[left] | supplied[right]
        inside = self.inside(vertex, pad=0.05)
        keep &= inside[edges[:, 0]] & inside[edges[:, 1]]
        ring = keep & (supplied[left] != supplied[right]) & (in_zone[left] | in_zone[right])
        edges, left, right, ring = edges[keep], left[keep], right[keep], ring[keep]
        used = np.zeros(len(vertex), bool)
        used[edges] = True
        local = np.full(len(vertex), -1)
        local[used] = np.arange(used.sum())
        xy = vertex[used]
        ids = self.g.add_nodes(xy, lay.bed_depth(bed, xy[:, 0], xy[:, 1]))
        radius_cap = 0.5 * UM * self.traits["lumen_um"]
        # the identity of an edge in the tissue: the two cells it runs between
        cell_hash = tissue.hash_u64(self.seed, stream, ci, cj)
        key = (cell_hash[left] ^ cell_hash[right]).view(np.int64)
        # ... and of a vertex: the cells it lies between
        vertex_key = np.zeros(len(vertex), dtype=np.uint64)
        with np.errstate(over="ignore"):
            np.add.at(vertex_key, edges[:, 0], cell_hash[left] ^ cell_hash[right])
            np.add.at(vertex_key, edges[:, 1], cell_hash[left] ^ cell_hash[right])
        for node, value in zip(ids, vertex_key[used].view(np.int64)):
            self.vertex_key[int(node)] = int(value)
        code = BED_CODE[bed]
        ea, eb = ids[local[edges[:, 0]]], ids[local[edges[:, 1]]]
        ring_role = RING if bed == "svp" else MESH
        self.g.add_edges(ea[~ring], eb[~ring], radius_cap, ix.CAPILLARY, code, MESH, prunable=True, key=key[~ring])
        self.g.add_edges(ea[ring], eb[ring], radius_cap, ix.CAPILLARY, code, ring_role, key=key[ring])
        self.mesh_nodes[bed] = ids
        self.notes.setdefault("primitive_nodes", {})[bed] = int(len(ids))
        self.notes.setdefault("ring_edges", {})[bed] = int(ring.sum())

    # ------------------------------------------------------------------ 3. along the fibres
    def radial_capillaries(self, sheet: int) -> None:
        """The capillaries of the nerve fibre layer: sprouts that follow the nerve fibres.
        Each starts at a tissue-fixed place and runs along the fibres both ways; none runs
        close beside another."""
        p, lay, seed = self.p, self.layers, self.seed
        name = f"nfl{sheet}"
        self.mesh_nodes[name] = np.zeros(0, dtype=np.int64)
        lo, hi = p["rpc_length"]
        pad = p["rpc_passes"] * 0.5 * hi + 0.05
        box = (self.box[0] - pad, self.box[1] + pad, self.box[2] - pad, self.box[3] + pad)
        stream = tissue.LATTICE + 30 + sheet
        cells, ci, cj = tissue.lattice(seed, stream, p["rpc_lattice"], box, 0.5)
        target = self.target("nfl", cells, sheet)
        length = lo + (hi - lo) * tissue.hash01(seed, stream, ci, cj, np.int64(5))
        per_area = target / (0.5 * (lo + hi)) * p["rpc_candidates"]
        lattice_per_area = 1.0 / (np.sqrt(3.0) / 2.0 * p["rpc_lattice"] ** 2)
        keep = (tissue.hash01(seed, stream, ci, cj, np.int64(6)) < per_area / lattice_per_area) & (target > p["least_length"])
        cells, ci, cj, length = cells[keep], ci[keep], cj[keep], length[keep]
        gap = np.clip(p["rpc_gap"] / np.maximum(target[keep], 1e-6), *p["rpc_gap_limits"])
        if len(cells) == 0:
            return
        # no two side by side: of two that would run within the gap, the one of higher
        # priority stays
        axis = lay.fibre_axis(cells[:, 0], cells[:, 1])
        priority = tissue.hash01(seed, stream, ci, cj, np.int64(7))
        pairs = cKDTree(cells).query_pairs(0.5 * hi, output_type="ndarray")
        if len(pairs):
            d = cells[pairs[:, 1]] - cells[pairs[:, 0]]
            ax = axis[pairs[:, 0]]
            du = d[:, 0] * np.cos(ax) + d[:, 1] * np.sin(ax)
            dv = -d[:, 0] * np.sin(ax) + d[:, 1] * np.cos(ax)
            clash = (np.abs(dv) < 0.5 * (gap[pairs[:, 0]] + gap[pairs[:, 1]])) & (np.abs(du) < 0.25 * (length[pairs[:, 0]] + length[pairs[:, 1]]))
            pairs = pairs[clash]
            stay = keep_apart(len(cells), pairs[:, 0], pairs[:, 1], priority, p["rpc_passes"])
            cells, ci, cj, length, axis = cells[stay], ci[stay], cj[stay], length[stay], axis[stay]
        step = 0.02
        steps = int(np.ceil(0.5 * hi / step))
        half = [np.zeros((len(cells), steps, 2)) for _ in range(2)]
        for side, sign in enumerate((1.0, -1.0)):
            pos = cells.copy()
            direction = sign * np.column_stack([np.cos(axis), np.sin(axis)])
            for k in range(steps):
                ax = lay.fibre_axis(pos[:, 0], pos[:, 1])
                along = np.column_stack([np.cos(ax), np.sin(ax)])
                flip = (along * direction).sum(axis=1) < 0
                along[flip] *= -1.0
                direction = along
                pos = pos + step * along
                half[side][:, k, :] = pos
        # one polyline per capillary: backward half reversed, the start, the forward half
        line = np.concatenate([half[1][:, ::-1, :], cells[:, None, :], half[0]], axis=1)
        count = line.shape[1]
        offset = (np.arange(count) - steps)[None, :] * step
        valid = np.abs(offset) <= 0.5 * length[:, None]
        flat = line.reshape(-1, 2)
        present = (self.target("nfl", flat, sheet) > p["least_length"]).reshape(len(cells), count)
        # a capillary ends where the layer no longer holds this sheet
        present_fwd = np.minimum.accumulate(present[:, steps:], axis=1)
        present_bwd = np.minimum.accumulate(present[:, steps::-1], axis=1)[:, ::-1]
        valid &= np.concatenate([present_bwd[:, :-1], present_fwd], axis=1)
        valid &= self.inside(flat, pad=0.02).reshape(len(cells), count)
        index = np.full(valid.shape, -1)
        index[valid] = np.arange(valid.sum())
        xy = flat[valid.ravel()]
        if len(xy) < 2:
            return
        sheets = lay.bed_presence(xy[:, 0], xy[:, 1])["rpc_sheets"]
        depth = np.zeros(len(xy))
        for of in (0, 1, 2, 3):
            m = sheets == of
            if m.any():
                depth[m] = lay.bed_depth("nfl", xy[m, 0], xy[m, 1], min(sheet, max(of, 1) - 1), max(of, 1))
        ids = self.g.add_nodes(xy, depth)
        both = valid[:, :-1] & valid[:, 1:]
        ea, eb = ids[index[:, :-1][both]], ids[index[:, 1:][both]]
        line_of = np.repeat(np.arange(len(cells)), count - 1).reshape(len(cells), count - 1)[both]
        key = tissue.hash_u64(seed, stream, ci[line_of], cj[line_of], np.int64(9)).view(np.int64)
        self.g.add_edges(ea, eb, 0.5 * UM * self.traits["lumen_um"], ix.CAPILLARY, ix.NFL_BED, RPC, key=key)
        self.mesh_nodes[name] = ids
        # what the wiring needs: the two ends of every capillary and places along it
        node_line = np.repeat(np.arange(len(cells)), count).reshape(valid.shape)[valid]
        node_pos = np.tile(np.arange(count), len(cells)).reshape(valid.shape)[valid]
        # neighbours join: at places along a capillary a short capillary crosses to the
        # nearest other one of the sheet, if one runs within reach (of two neighbours the
        # one whose identity in the tissue comes first reaches out, so they join once)
        line_key = tissue.hash_u64(seed, stream, ci, cj, np.int64(12))
        every = max(int(round(p["rpc_join_every"] / step)), 2)
        phase = (tissue.hash01(seed, stream, ci, cj, np.int64(10)) * every).astype(int)
        reaching = np.flatnonzero((node_pos + phase[node_line]) % every == 0)
        if len(reaching) and len(xy) > 8:
            dist, near = cKDTree(xy).query(xy[reaching], k=8, distance_upper_bound=p["rpc_join_reach"])
            found = np.isfinite(dist)
            near = np.where(found, near, 0)
            other = found & (line_key[node_line[near]] > line_key[node_line[reaching]][:, None])
            first = np.argmax(other, axis=1)
            has = other.any(axis=1)
            from_node, to_node = reaching[has], near[has, first[has]]
            join_key = tissue.hash_u64(seed, stream, ci[node_line[from_node]], cj[node_line[from_node]], node_pos[from_node], np.int64(13)).view(np.int64)
            self.g.add_edges(ids[from_node], ids[to_node], 0.5 * UM * self.traits["lumen_um"], ix.CAPILLARY, ix.NFL_BED, RPC, key=join_key)
            self.notes.setdefault("radial_capillary_joins", {})[name] = int(has.sum())
        first = np.r_[True, node_line[1:] != node_line[:-1]]
        last = np.r_[node_line[1:] != node_line[:-1], True]
        every = max(int(round(p["rpc_link_every"] / step)), 2)
        phase = (tissue.hash01(seed, stream, ci, cj, np.int64(8)) * every).astype(int)
        along = ((node_pos + phase[node_line]) % every == 0) & ~first & ~last
        self.rpc_lines.append(dict(
            sheet=sheet, ids=ids, is_end=first | last, is_along=along,
            key=tissue.hash_u64(seed, stream, ci[node_line], cj[node_line], node_pos).view(np.int64),
        ))
        self.notes.setdefault("radial_capillaries", {})[name] = int(len(cells))

    # ------------------------------------------------------------------ 4. wiring
    def _nearest(self, name: str, xy: np.ndarray, k: int = 1) -> tuple[np.ndarray, np.ndarray]:
        """Distance to and graph node of the nearest junction(s) of a bed."""
        ids = self.mesh_nodes.get(name, np.zeros(0, dtype=np.int64))
        if len(ids) == 0 or len(xy) == 0:
            shape = (len(xy),) if k == 1 else (len(xy), k)
            return np.full(shape, np.inf), np.full(shape, -1)
        if name not in self._mesh_tree:
            all_xy, _ = self.g.nodes()
            self._mesh_tree[name] = (cKDTree(all_xy[ids]), ids)
        tree, ids = self._mesh_tree[name]
        dist, near = tree.query(xy, k=k)
        return dist, np.where(np.isfinite(dist), ids[np.minimum(near, len(ids) - 1)], -1)

    def _connectors(
        self, a: np.ndarray, b: np.ndarray, radius: np.ndarray | float, kind: int, role: int, key: np.ndarray,
        bed: int | tuple[int, int] = ix.CONNECTING, prunable: bool = False, given: np.ndarray | float = np.nan,
        lean: float = 0.006,
    ) -> np.ndarray:
        """Vessels from nodes ``a`` to nodes ``b`` with a node between, so that each has a
        course of its own; returns the nodes between. With two beds, the half at ``a`` is
        labelled with the first and the half at ``b`` with the second: a vessel between two
        neighbouring beds lies in the slab of the one as far as the middle, then in the
        slab of the other."""
        a, b = np.atleast_1d(a).astype(np.int64), np.atleast_1d(b).astype(np.int64)
        if len(a) == 0:
            return np.zeros(0, dtype=np.int64)
        key = np.broadcast_to(np.asarray(key).astype(np.int64), a.shape)
        xy, depth = self.g.nodes()
        shift = lean * (np.column_stack([tissue.hash01(self.seed, tissue.LINK, key, np.int64(1)), tissue.hash01(self.seed, tissue.LINK, key, np.int64(2))]) - 0.5)
        mid_xy = 0.5 * (xy[a] + xy[b]) + shift
        mid_depth = 0.5 * (depth[a] + depth[b])
        mid = self.g.add_nodes(mid_xy, mid_depth)
        radius = np.broadcast_to(np.asarray(radius, dtype=float), a.shape)
        given = np.broadcast_to(np.asarray(given, dtype=float), a.shape)
        if isinstance(bed, tuple):
            self.g.add_edges(a, mid, radius, kind, bed[0], role, prunable=prunable, given=given, key=key)
            self.g.add_edges(mid, b, radius, kind, bed[1], role, prunable=prunable, given=given, key=key + 1)
        else:
            self.g.add_edges(np.r_[a, mid], np.r_[mid, b], np.r_[radius, radius], kind, bed, role, prunable=prunable,
                             given=np.r_[given, given], key=np.r_[key, key + 1])
        return mid

    def wire(self) -> None:
        p, lay, seed = self.p, self.layers, self.seed
        state, table = self.state, self.table
        self._mesh_tree = {}
        cap = 0.5 * UM * self.traits["lumen_um"]
        xy, depth = (v.copy() for v in self.g.nodes())
        vertex_key = self.vertex_key

        def keys_of(nodes: np.ndarray) -> np.ndarray:
            return np.array([vertex_key.get(int(n), int(n)) for n in nodes], dtype=np.int64)

        # --- the inflow: every tissue site asks its arteriole for its demand ------------------
        pts, weight = state["pts"], state["mesh"]["weight"]
        site_col, vtype = table["site"].to_numpy(), table["vtype"].to_numpy()
        diameter_all = 2000.0 * table["radius"].to_numpy()
        parent_all = table["parent"].to_numpy()
        par = state["trees"][ARTERY].par
        node_of_site = np.full(len(pts), -1)
        rows = np.flatnonzero((vtype == ARTERY) & (site_col >= 0))
        node_of_site[site_col[rows]] = rows
        # (sites a little beyond the field too: their arteriole may lie inside it)
        in_field = np.flatnonzero(self.inside(pts, pad=0.5) & ~state["mesh"]["is_disc"])
        owed: dict[int, float] = {}
        sites_of: dict[int, int] = {}
        for site in in_field:
            s, hops = site, 0
            while s >= 0 and node_of_site[s] < 0 and hops < 12:
                s, hops = par[s], hops + 1
            if s < 0 or node_of_site[s] < 0:
                continue
            anchor = int(node_of_site[s])
            if self.local_of[anchor] < 0:
                continue
            owed[anchor] = owed.get(anchor, 0.0) + float(weight[site]) * self.per_demand
            sites_of[anchor] = sites_of.get(anchor, 0) + 1
        anchors = np.array(sorted(owed), dtype=np.int64)
        flows = np.array([owed[a] for a in anchors])
        children = np.bincount(parent_all[parent_all >= 0], minlength=len(table))
        # feeding pathways: not every place where an arteriole passes tissue opens into the
        # beds. The ends of twigs do, and of the other places those that no other lies near
        priority = tissue.hash01(seed, tissue.FEED, anchors) + 2.0 * (children[anchors] == 0) + 1.0 * (diameter_all[anchors] < 12.0)
        gap_a = 0.62 / np.sqrt(self.traits["pathways"])
        feeds = matern(self.t_xy[self.local_of[anchors]], priority, gap_a)
        feed_xy = self.t_xy[self.local_of[anchors[feeds]]]
        _, nearest_feed = cKDTree(feed_xy).query(self.t_xy[self.local_of[anchors]])
        feed_flow = np.bincount(nearest_feed, weights=flows, minlength=int(feeds.sum()))
        feed_sites = np.bincount(nearest_feed, weights=[sites_of[a] for a in anchors], minlength=int(feeds.sum()))
        anchors, flows = anchors[feeds], feed_flow
        local = self.local_of[anchors]
        anchor_xy = self.t_xy[local]
        # a pathway is the subtree of the first vessel thinner than the pathway caliber;
        # a sprout that leaves a wider artery is a pathway by itself
        root_of = np.zeros(len(anchors), dtype=np.int64)
        for i, anchor in enumerate(anchors):
            node, root = anchor, -1
            while node >= 0 and diameter_all[node] < p["pathway_caliber"]:
                root, node = node, parent_all[node]
            root_of[i] = root if root >= 0 else -(anchor + 1)
        d_icp, n_icp = self._nearest("icp", anchor_xy)
        d_svp, n_svp = self._nearest("svp", anchor_xy)
        direct = (tissue.hash01(seed, tissue.DIVE, root_of) < p["direct_share"]) & (d_icp < p["join_reach"])
        to_svp = ~direct & (d_svp < 1.6 * p["join_reach"])
        direct |= ~direct & ~to_svp & (d_icp < p["join_reach"])
        lost = ~direct & ~to_svp
        a1_radius = 0.5 * UM * p["a1_lumen"][0]
        feeder_radius = np.minimum(0.5 * UM * p["feeder_lumen"], self.t_radius[local])
        # feeding sprouts carry a given flow: the arteriole owes the sites their demand
        m = to_svp
        self._connectors(self.t_node[local[m]], n_svp[m], feeder_radius[m], ix.ARTERY, FEEDER,
                         anchors[m], bed=ix.SUPERFICIAL, given=flows[m], lean=0.012)
        for node, q in zip(n_svp[m], flows[m]):
            self.source[int(node)] = self.source.get(int(node), 0.0) + float(q)
        m = direct
        self._connectors(self.t_node[local[m]], n_icp[m], feeder_radius[m], ix.ARTERY, DIVE,
                         anchors[m], bed=(ix.SUPERFICIAL, ix.INTERMEDIATE), given=flows[m], lean=0.012)
        for node, q in zip(n_icp[m], flows[m]):
            self.source[int(node)] = self.source.get(int(node), 0.0) + float(q)
        self.feeders = dict(anchor=anchors, flow=flows, direct=direct, to_svp=to_svp, pathway=root_of,
                            sites=feed_sites, node=np.where(direct, n_icp, n_svp), x=anchor_xy[:, 0], y=anchor_xy[:, 1],
                            lumen_um=2000.0 * self.t_radius[local])
        # ... and the arteriole that fed the superficial bed goes on down to the intermediate one
        down = to_svp & (tissue.hash01(seed, tissue.DIVE, anchors, np.int64(7)) < p["sprout_down"])
        if down.any():
            d2, n2 = self._nearest("icp", xy[n_svp[down]])
            ok = d2 < p["join_reach"]
            self._connectors(n_svp[down][ok], n2[ok], a1_radius, ix.ARTERY, DIVE, anchors[down][ok] * 3 + 1,
                             bed=(ix.SUPERFICIAL, ix.INTERMEDIATE))
            self._landed = n2[ok]
        else:
            self._landed = np.zeros(0, dtype=np.int64)
        self.notes["feeding"] = dict(pathways=int(len(anchors)), into_superficial=int(to_svp.sum()), straight_down=int(direct.sum()),
                                     without_bed=int(lost.sum()), also_down=int(down.sum()),
                                     inflow_mm3_s=float(flows[~lost].sum()))
        # --- draining pathways: a venule takes up the beds at places of its own -----------------
        vrows = np.flatnonzero((self.t_vtype == VEIN) & (self.t_site >= 0) & self.inside(self.t_xy, pad=0.4))
        if len(anchor_xy):
            vrows = vrows[cKDTree(anchor_xy).query(self.t_xy[vrows])[0] > p["drain_from_feed"]]
        vid = self.t_id[vrows]
        priority = tissue.hash01(seed, tissue.DRAIN, vid) + 2.0 * (children[vid] == 0) + 1.0 * (diameter_all[vid] < 12.0)
        drains = vrows[matern(self.t_xy[vrows], priority, 0.62 / np.sqrt(self.traits["pathways"]))]
        drain_id = self.t_id[drains]
        drain_xy = self.t_xy[drains]
        names = list(p["drain_patterns"])
        edges = np.cumsum([p["drain_patterns"][k] for k in names])
        pattern = np.array(names)[np.minimum(np.searchsorted(edges / edges[-1], tissue.hash01(seed, tissue.DRAIN, drain_id, np.int64(3))), len(names) - 1)]
        has = {bed: np.array([bed in name.split("+") for name in pattern]) for bed in ("svp", "icp", "dcp")}
        d_s, n_s = self._nearest("svp", drain_xy, k=2)
        d_i, n_i = self._nearest("icp", drain_xy, k=2)
        d_d, n_d = self._nearest("dcp", drain_xy)
        top = self.t_node[drains]
        stubs = 0
        for j in range(2):
            ok = has["svp"] & (d_s[:, j] < p["join_reach"])
            self.g.add_edges(n_s[ok, j], top[ok], cap, ix.CAPILLARY, ix.SUPERFICIAL, VEN_STUB, key=drain_id[ok] * 7 + j)
            stubs += int(ok.sum())
        # the collecting venule of the deep bed rises through the level of the intermediate bed
        self.vortex: list[dict[str, Any]] = []
        deep = has["dcp"] & (d_d < p["join_reach"])
        mean, sd = p["collecting_lumen"]
        lumen = np.clip(mean + sd * tissue.hash_normal(seed, tissue.VORTEX, drain_id, np.int64(5)), 12.0, 28.0)
        waypoint = np.full(len(drains), -1)
        if deep.any():
            hub_xy = xy[n_d[deep]]
            wp_xy = hub_xy + 0.35 * (drain_xy[deep] - hub_xy)
            icp_depth = lay.bed_depth("icp", wp_xy[:, 0], wp_xy[:, 1])
            waypoint[deep] = self.g.add_nodes(wp_xy, np.minimum(icp_depth, depth[n_d[deep]] - 0.004))
            radius = np.minimum(0.5 * UM * lumen[deep], np.maximum(self.t_radius[drains[deep]], 0.5 * UM * 12.0))
            self.g.add_edges(np.r_[n_d[deep], waypoint[deep]], np.r_[waypoint[deep], top[deep]], np.r_[radius, radius], ix.VEIN,
                             ix.CONNECTING, COLLECTING, key=np.r_[drain_id[deep] * 7 + 2, drain_id[deep] * 7 + 3])
            # the deep bed converges on its collecting venule: besides the capillaries that
            # meet there, a short venule comes in from every junction next but one (it cuts
            # the corner of a loop, so it crosses nothing)
            now = self.g.edges()
            flat = (now["bed"] == ix.DEEP) & np.isin(now["role"], (MESH, RING))
            ea, eb = now["a"][flat], now["b"][flat]
            near = sparse.csr_matrix((np.ones(2 * len(ea), bool), (np.r_[ea, eb], np.r_[eb, ea])), shape=(self.g.count, self.g.count))
            hub_of, from_node = [], []
            for hub in np.unique(n_d[deep]):
                first = near.indices[near.indptr[hub]:near.indptr[hub + 1]]
                if len(first) == 0:
                    continue
                second = np.concatenate([near.indices[near.indptr[f]:near.indptr[f + 1]] for f in first])
                second = np.setdiff1d(second, np.r_[first, hub])
                hub_of.extend([hub] * len(second))
                from_node.extend(second)
            if hub_of:
                hub_of, from_node = np.array(hub_of, dtype=np.int64), np.array(from_node, dtype=np.int64)
                spoke_key = keys_of(from_node) ^ (keys_of(hub_of) * 3 + 7)
                mean, sd = p["spoke_lumen"]
                spoke = np.clip(mean + sd * tissue.hash_normal(seed, tissue.VORTEX, spoke_key, np.int64(9)), 7.0, 13.0)
                self.g.add_edges(from_node, hub_of, 0.5 * UM * spoke, ix.VEIN, ix.DEEP, SPOKE, key=spoke_key)
                self.notes["spokes"] = int(len(hub_of))
        mean, sd = p["icp_venule_lumen"]
        icp_lumen = np.clip(mean + sd * tissue.hash_normal(seed, tissue.ICP_VENULE, drain_id, np.int64(5)), 8.0, 14.0)
        icp_radius = np.minimum(0.5 * UM * icp_lumen, np.maximum(self.t_radius[drains], 0.5 * UM * 8.0))
        icp_venules = 0
        for j in range(2):
            # into the collecting venule where there is one, else up to the venule itself
            ok = has["icp"] & (d_i[:, j] < p["join_reach"]) & (waypoint >= 0)
            self.g.add_edges(n_i[ok, j], waypoint[ok], icp_radius[ok], ix.VEIN, ix.INTERMEDIATE, ICP_VENULE, key=drain_id[ok] * 7 + 4 + j)
            icp_venules += int(ok.sum())
        ok = has["icp"] & (d_i[:, 0] < p["join_reach"]) & (waypoint < 0)
        self._connectors(n_i[ok, 0], top[ok], icp_radius[ok], ix.VEIN, ICP_VENULE, drain_id[ok] * 7 + 6,
                         bed=(ix.INTERMEDIATE, ix.SUPERFICIAL))
        icp_venules += int(ok.sum())
        for i in np.flatnonzero(deep):
            self.vortex.append(dict(x=float(xy[n_d[i], 0]), y=float(xy[n_d[i], 1]), hub=int(n_d[i]), tree_node=int(drain_id[i]),
                                    lumen_um=float(lumen[i]), vein_um=float(2000 * self.t_radius[drains[i]]), pattern=str(pattern[i])))
        self.drains = dict(node=drain_id, x=drain_xy[:, 0], y=drain_xy[:, 1], pattern=pattern,
                           lumen_um=2000.0 * self.t_radius[drains])
        hub_xy = np.array([[v["x"], v["y"]] for v in self.vortex]) if self.vortex else np.zeros((0, 2))
        # --- the radial capillaries: both ends and places along them join the superficial
        # bed, and a venule where they pass one -----------------------------------------------
        rpc_links = 0
        for item in self.rpc_lines:
            nodes = item["ids"]
            pick = item["is_end"] | item["is_along"]
            chosen, keys, is_end = nodes[pick], item["key"][pick], item["is_end"][pick]
            d1, n1 = self._nearest("svp", xy[chosen])
            ok = d1 < np.where(is_end, p["join_reach"], p["link_reach"])
            self._connectors(chosen[ok], n1[ok], cap, ix.CAPILLARY, LINK, keys[ok], bed=(ix.NFL_BED, ix.SUPERFICIAL))
            rpc_links += int(ok.sum())
        # --- capillary links between the superficial and the intermediate bed ---------------
        links = 0
        ids = self.mesh_nodes.get("svp", np.zeros(0, dtype=np.int64))
        if len(ids) and len(self.mesh_nodes.get("icp", ())):
            d1, n1 = self._nearest("icp", xy[ids])
            close = d1 < p["link_reach"]
            ids, n1 = ids[close], n1[close]
            keys = keys_of(ids)
            chosen = matern(xy[ids], tissue.hash01(seed, tissue.LINK + 9, keys), 0.55 / np.sqrt(p["link_density"]))
            ok = chosen
            self._connectors(ids[ok], n1[ok], cap, ix.CAPILLARY, LINK, keys[ok] + 11, prunable=True,
                             bed=(ix.SUPERFICIAL, ix.INTERMEDIATE))
            links = int(ok.sum())
        # --- terminal arterioles of the deep bed: down from where a feeding arteriole has
        # reached the intermediate bed, and from a few junctions of that bed round it --------
        a1 = 0
        landing = np.r_[n_icp[direct], self._landed]
        if len(landing) and len(self.mesh_nodes.get("dcp", ())):
            ids = self.mesh_nodes["icp"]
            icp_tree, _ = self._mesh_tree["icp"]
            around = icp_tree.query_ball_point(xy[landing], p["a1_reach"])
            counts = np.array([len(c) for c in around])
            cand = ids[np.concatenate([np.asarray(c, dtype=np.int64) for c in around])] if counts.sum() else np.zeros(0, dtype=np.int64)
            owner = np.repeat(np.arange(len(landing)), counts)
            below, n_below = self._nearest("dcp", xy[cand])
            cand_key = keys_of(cand)
            # the junctions that have the deep bed right below them, the landing first
            rank = below + 0.01 * tissue.hash01(seed, tissue.A1, cand_key) - 1.0 * (cand == landing[owner])
            order = np.lexsort((rank, owner))
            cand, owner, cand_key, below, n_below = cand[order], owner[order], cand_key[order], below[order], n_below[order]
            place = np.arange(len(cand)) - np.searchsorted(owner, owner, side="left")
            take = (place < p["a1_per_landing"]) & (below < p["join_reach"])
            upper, first = np.unique(cand[take], return_index=True)
            keys, n_d = cand_key[take][first], n_below[take][first]
            ok = np.ones(len(upper), bool)
            if len(hub_xy) and len(upper):
                ok &= cKDTree(hub_xy).query(xy[n_d])[0] > p["a1_from_vortex"]
            mean, sd = p["a1_lumen"]
            lumen = np.clip(mean + sd * tissue.hash_normal(seed, tissue.A1, keys[ok], np.int64(5)), 6.5, 10.5)
            self._connectors(upper[ok], n_d[ok], 0.5 * UM * lumen, ix.ARTERY, A1, keys[ok] + 5, bed=(ix.INTERMEDIATE, ix.DEEP))
            a1 = int(ok.sum())
        self.notes["wiring"] = dict(draining_pathways=int(len(drains)), capillaries_joining_venules=stubs, radial_capillary_links=rpc_links,
                                    links_svp_icp=links, collecting_venules=len(self.vortex), icp_venules=icp_venules, terminal_arterioles=a1,
                                    patterns={k: int((pattern == k).sum()) for k in names})
        self._tick("wiring")

    # ------------------------------------------------------------------ 5. flow decides
    def _boundary_conditions(self, n: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        fixed = np.zeros(n, bool)
        value = np.zeros(n)
        keys = np.fromiter(self.fixed.keys(), dtype=np.int64, count=len(self.fixed))
        fixed[keys] = True
        value[keys] = np.fromiter(self.fixed.values(), dtype=float, count=len(self.fixed))
        source = np.zeros(n)
        keys = np.fromiter(self.source.keys(), dtype=np.int64, count=len(self.source))
        source[keys] = np.fromiter(self.source.values(), dtype=float, count=len(self.source))
        return source, fixed, value

    def _solve(self, e: dict[str, np.ndarray], alive: np.ndarray, radius: np.ndarray | None = None) -> tuple[np.ndarray, np.ndarray]:
        """Pressures (mmHg) at the nodes and flows (mm^3 per second, from a to b) in the
        segments of the whole field."""
        xy, depth = self._geometry
        n = len(xy)
        in_solve = alive & np.isnan(e["given"])
        a, b = e["a"][in_solve], e["b"][in_solve]
        length = np.sqrt(((xy[a] - xy[b]) ** 2).sum(axis=1) + (depth[a] - depth[b]) ** 2)
        r = (e["radius"] if radius is None else radius)[in_solve]
        g = hemo.conductance(r, length * self._stretch[in_solve], self.p["haematocrit"]["bed"]) * hemo.MMHG
        source, fixed, value = self._boundary_conditions(n)
        pressure, solved = hemo.solve(n, a, b, g, source, fixed, value)
        flow = np.full(len(alive), np.nan)
        flow[np.flatnonzero(in_solve)] = g * (pressure[a] - pressure[b])
        given = alive & ~np.isnan(e["given"])
        flow[given] = e["given"][given]
        return pressure, flow

    @staticmethod
    def _blind_ends(a: np.ndarray, b: np.ndarray, alive: np.ndarray, removable: np.ndarray, anchored: np.ndarray,
                    why: np.ndarray | None = None) -> int:
        """Take away what ends blind, again and again."""
        gone = 0
        n = len(anchored)
        while True:
            degree = np.bincount(a[alive], minlength=n) + np.bincount(b[alive], minlength=n)
            blind = (degree == 1) & ~anchored
            dead = alive & removable & (blind[a] | blind[b])
            if not dead.any():
                return gone
            alive[dead] = False
            if why is not None:
                why[dead] = BLIND
            gone += int(dead.sum())

    def _remodel_region(self, e: dict[str, np.ndarray], member: np.ndarray, box: tuple[float, float, float, float]) -> dict[str, np.ndarray]:
        """Remodelling of the part of the plexus that lies in one region of the tissue: the
        pressures of that part are solved, the capillaries that carry least where the
        tissue is best served by others go, and what then ends blind. Returns, for the
        segments ``member`` (indices), whether each stays, the flow it carries at the end
        and the pressure at its middle."""
        p = self.p
        xy_all, depth_all = self._geometry
        ga, gb = e["a"][member], e["b"][member]
        nodes, inverse = np.unique(np.r_[ga, gb], return_inverse=True)
        # One order of nodes and of vessels for the region, whatever field asks for it and
        # however that field numbers them, and places to the nanometre: then the pressures
        # of the region come out the same to the last digit, and with them what stays.
        xy, depth = np.round(xy_all[nodes], 9), np.round(depth_all[nodes], 9)
        node_order = np.lexsort((depth, xy[:, 1], xy[:, 0]))
        rank = np.empty(len(nodes), dtype=np.int64)
        rank[node_order] = np.arange(len(nodes))
        nodes, xy, depth = nodes[node_order], xy[node_order], depth[node_order]
        first_end, second_end = rank[inverse[: len(ga)]], rank[inverse[len(ga):]]
        lo, hi = np.minimum(first_end, second_end), np.maximum(first_end, second_end)
        edge_order = np.lexsort((e["key"][member], e["role"][member], hi, lo))
        back = np.empty(len(member), dtype=np.int64)
        back[edge_order] = np.arange(len(member))
        member = member[edge_order]
        a, b = lo[edge_order], hi[edge_order]
        n_nodes, n_edges = len(nodes), len(member)
        source, fixed, value = (v[nodes] for v in self._bc)
        role, bed, prunable, key = (e[k][member] for k in ("role", "bed", "prunable", "key"))
        given = e["given"][member]
        in_solve = np.isnan(given)
        length3 = np.sqrt(((xy[a] - xy[b]) ** 2).sum(axis=1) + (depth[a] - depth[b]) ** 2)
        conduct = hemo.conductance(np.round(e["radius"][member], 10), length3, p["haematocrit"]["bed"]) * hemo.MMHG
        length = np.hypot(*(xy[a] - xy[b]).T)
        mid = 0.5 * (xy[a] + xy[b])
        alive = np.ones(n_edges, bool)
        why = np.zeros(n_edges, dtype=np.int8)
        removable = np.isin(role, (RPC, LINK, VEN_STUB, MESH, SPOKE))

        def solve() -> tuple[np.ndarray, np.ndarray]:
            use = alive & in_solve
            pressure, _ = hemo.solve(n_nodes, a[use], b[use], conduct[use], source, fixed, value)
            flow = np.where(in_solve, 0.0, np.nan_to_num(given))
            flow[use] = conduct[use] * (pressure[a[use]] - pressure[b[use]])
            return pressure, np.nan_to_num(flow)

        # grids at absolute places, so that every region ranks and measures alike
        x0, y0 = box[0], box[2]
        rank_cell = 0.25
        cell_key = np.floor(mid[:, 0] / rank_cell).astype(np.int64) * 100003 + np.floor(mid[:, 1] / rank_cell).astype(np.int64)
        fine = 0.01
        f0x, f0y = int(np.floor(x0 / fine)) - 2, int(np.floor(y0 / fine)) - 2
        fx = int(np.ceil(box[1] / fine)) + 2 - f0x
        fy = int(np.ceil(box[3] / fine)) + 2 - f0y
        along = np.array([1.0 / 6.0, 0.5, 5.0 / 6.0])
        sample = xy[a][:, None, :] * (1 - along)[None, :, None] + xy[b][:, None, :] * along[None, :, None]
        si = np.clip(np.floor(sample[..., 0] / fine).astype(int) - f0x, 0, fx - 1)
        sj = np.clip(np.floor(sample[..., 1] / fine).astype(int) - f0y, 0, fy - 1)
        mi = np.clip(np.floor(mid[:, 0] / fine).astype(int) - f0x, 0, fx - 1)
        mj = np.clip(np.floor(mid[:, 1] / fine).astype(int) - f0y, 0, fy - 1)
        reach = p["oxygen_reach"]
        sigma = reach / fine
        own = (length / 3.0) * (1.0 + 2.0 * np.exp(-((length / 3.0) ** 2) / (2 * reach**2))) / (2 * np.pi * reach**2)
        tie = np.exp(0.25 * (2.0 * tissue.hash01(self.seed, tissue.THIN + 9, key) - 1.0))
        coarse = 0.05
        c0x, c0y = int(np.floor(x0 / coarse)) - 1, int(np.floor(y0 / coarse)) - 1
        cx = int(np.ceil(box[1] / coarse)) + 1 - c0x
        cy = int(np.ceil(box[3] / coarse)) + 1 - c0y
        gi = np.clip(np.floor(mid[:, 0] / coarse).astype(int) - c0x, 0, cx - 1)
        gj = np.clip(np.floor(mid[:, 1] / coarse).astype(int) - c0y, 0, cy - 1)
        ggx, ggy = np.meshgrid((c0x + np.arange(cx) + 0.5) * coarse, (c0y + np.arange(cy) + 0.5) * coarse, indexing="ij")
        grid_xy = np.column_stack([ggx.ravel(), ggy.ravel()])
        beds = [name for name in ("svp", "icp", "dcp") if (bed == BED_CODE[name]).any()]
        adult = {name: self.target(name, grid_xy).reshape(cx, cy) / p["course"][name] for name in beds}

        def fullness(name: str) -> np.ndarray:
            live = alive & (bed == BED_CODE[name]) & np.isin(role, (MESH, RING))
            dens = np.zeros((cx, cy))
            np.add.at(dens, (gi[live], gj[live]), length[live])
            dens = ndimage.gaussian_filter(dens / coarse**2, 1.6, mode="nearest")
            return (dens / np.maximum(adult[name], 1e-6))[gi, gj]

        def full_of_edges() -> np.ndarray:
            out = np.full(n_edges, np.inf)
            for name in beds:
                of_bed = bed == BED_CODE[name]
                out[of_bed] = fullness(name)[of_bed]
            return out

        def sound(label: np.ndarray, edges: np.ndarray, n_chains: int, degree: np.ndarray, score: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
            """Which chains may go in one step: those between two junctions that each keep
            two vessels, and of chains that share a junction only the one that scores
            least. So no step leaves a vessel that ends blind. Also returned: which chains
            are closed on themselves (a loop that hangs on one junction or on none)."""
            end_chain, end_node = chain_ends(label, a[edges], b[edges], n_nodes)
            ends = np.bincount(end_chain, minlength=n_chains)
            ok = ends == 2
            ok[end_chain[degree[end_node] < 3]] = False
            contends = ok[end_chain]
            least = np.full(n_nodes, np.inf)
            np.minimum.at(least, end_node[contends], score[end_chain[contends]])
            ok[end_chain[contends & (score[end_chain] > least[end_node])]] = False
            return ok, ends == 0

        self._blind_ends(a, b, alive, removable, fixed, why)
        for _ in range(p["prune_rounds"]):
            pressure, flow = solve()
            carried = np.abs(flow)
            chain = chains(a, b, alive, prunable & (role == MESH), bed, n_nodes)
            degree = np.bincount(a[alive], minlength=n_nodes) + np.bincount(b[alive], minlength=n_nodes)
            for name in beds:
                code = BED_CODE[name]
                live = alive & (bed == code) & np.isin(role, (MESH, RING))
                candidates = np.flatnonzero(live & prunable & (role == MESH))
                if len(candidates) == 0:
                    continue
                full = fullness(name)[candidates]
                share = p["prune_haste"] * (1.0 - 1.0 / p["primitive_excess"][name]) / p["prune_rounds"]
                oxygen = np.zeros((fx, fy))
                np.add.at(oxygen, (si[live].ravel(), sj[live].ravel()), np.repeat(length[live] / 3.0, 3))
                oxygen = ndimage.gaussian_filter(oxygen / fine**2, sigma, mode="nearest")
                others = np.maximum(oxygen[mi[candidates], mj[candidates]] - own[candidates], 1e-3)
                score = (
                    (carried[candidates] / p["capillary_flow"] + p["flow_floor"]) ** p["flow_weight"]
                    * tie[candidates] / others ** p["oxygen_weight"]
                )
                label = chain[candidates]
                unique, inv = np.unique(label, return_inverse=True)
                c_len = np.bincount(inv, weights=length[candidates])
                c_score = np.bincount(inv, weights=np.log(score) * length[candidates]) / c_len
                c_full = np.bincount(inv, weights=full * length[candidates]) / c_len
                # the neighbourhood of a capillary is that of the plexus edge of it whose
                # identity in the tissue comes first
                by_key = np.lexsort((key[candidates], inv))
                first = candidates[by_key[np.r_[True, inv[by_key][1:] != inv[by_key][:-1]]]]
                c_cell = cell_key[first]
                order = np.lexsort((c_score, c_cell))
                keys = c_cell[order]
                start = np.searchsorted(keys, keys, side="left")
                running = np.cumsum(c_len[order])
                before = running - c_len[order] - np.r_[0.0, running][start]
                group = np.unique(keys, return_inverse=True)[1]
                total = np.bincount(group, weights=c_len[order])[group]
                gone_chain = np.zeros(len(unique), bool)
                gone_chain[order] = before + 0.5 * c_len[order] < share * total
                # ... where the bed has more than its adult density, and no blind end is left
                gone_chain &= c_full > p["keep_full"]
                gone_chain &= sound(inv, candidates, len(unique), degree, np.where(gone_chain, c_score, np.inf))[0]
                alive[candidates[gone_chain[inv]]] = False
                why[candidates[gone_chain[inv]]] = REMODELLED
            self._blind_ends(a, b, alive, removable, fixed, why)
        # what carries nothing goes, where the bed can spare it: a capillary without flow
        for _ in range(3):
            pressure, flow = solve()
            carried = np.abs(flow)
            chain = chains(a, b, alive, removable, bed, n_nodes)
            degree = np.bincount(a[alive], minlength=n_nodes) + np.bincount(b[alive], minlength=n_nodes)
            in_bed = alive & removable
            peak = np.zeros(chain.max() + 1)
            np.maximum.at(peak, chain[in_bed], carried[in_bed])
            dead = in_bed & (peak[chain] < p["unperfused"])
            of_mesh = np.flatnonzero(dead & (role == MESH))
            if len(of_mesh):
                unique, inv = np.unique(chain[of_mesh], return_inverse=True)
                c_len = np.bincount(inv, weights=length[of_mesh])
                c_full = np.bincount(inv, weights=full_of_edges()[of_mesh] * length[of_mesh]) / c_len
                by_key = np.lexsort((key[of_mesh], inv))
                first = of_mesh[by_key[np.r_[True, inv[by_key][1:] != inv[by_key][:-1]]]]
                spare = c_full > p["keep_full"] - 0.1
                may, closed = sound(inv, of_mesh, len(unique), degree, np.where(spare, tie[first], np.inf))
                # (a loop without flow that hangs on one junction or on none goes wherever it is)
                dead[of_mesh[~((spare & may) | closed)[inv]]] = False
            if not dead.any():
                break
            alive[dead] = False
            why[dead] = UNPERFUSED
            self._blind_ends(a, b, alive, removable, fixed, why)
        pressure, flow = solve()
        level = 0.5 * (pressure[a] + pressure[b])
        # which side of the bed a vessel is on: where its pressure lies between that of the
        # nearest venule and that of the bed at the nearest place where an arteriole opens
        side = np.zeros(n_edges)
        opens, drains = np.flatnonzero((source > 0) & np.isfinite(pressure)), np.flatnonzero(fixed)
        if len(opens) and len(drains):
            high = pressure[opens[cKDTree(xy[opens]).query(mid)[1]]]
            low = value[drains[cKDTree(xy[drains]).query(mid)[1]]]
            side = np.nan_to_num(np.clip((level - low) / np.maximum(high - low, 1e-6), 0.0, 1.0))
        return dict(alive=alive[back], flow=flow[back], level=level[back], why=why[back], side=side[back])

    def remodel(self) -> None:
        """Flow decides what stays, tile of tissue by tile of tissue. A tile is a square
        at an absolute place of the eye. The plexus of the tile and of a halo round it is
        remodelled by itself, and the tile keeps what that says about its own segments: so
        the capillaries of a place do not depend on the field that asked for them."""
        p = self.p
        e = self.g.edges()
        xy, depth = self.g.nodes()
        self._geometry = (xy, depth)
        n_edges, n_nodes = len(e["a"]), len(xy)
        self._stretch = np.ones(n_edges)
        self._bc = self._boundary_conditions(n_nodes)
        a, b = e["a"], e["b"]
        mid = 0.5 * (xy[a] + xy[b])
        tile, halo = p["tile"], p["halo"]
        ti = np.floor(mid[:, 0] / tile).astype(np.int64)
        tj = np.floor(mid[:, 1] / tile).astype(np.int64)
        alive = np.ones(n_edges, bool)
        flow_local = np.full(n_edges, np.nan)
        level_local = np.full(n_edges, np.nan)
        exact = np.zeros(n_edges, bool)
        why = np.zeros(n_edges, dtype=np.int8)
        votes = np.zeros(n_edges, dtype=np.int16)
        side_local = np.zeros(n_edges)
        x0, x1, y0, y1 = self.box
        tiles = 0
        for i in np.unique(ti):
            in_columns = (mid[:, 0] >= i * tile - halo) & (mid[:, 0] < (i + 1) * tile + halo)
            column = np.flatnonzero(in_columns)
            for j in np.unique(tj[ti == i]):
                box = (i * tile - halo, (i + 1) * tile + halo, j * tile - halo, (j + 1) * tile + halo)
                member = column[(mid[column, 1] >= box[2]) & (mid[column, 1] < box[3])]
                if len(member) == 0:
                    continue
                result = self._remodel_region(e, member, box)
                owned = (ti[member] == i) & (tj[member] == j)
                alive[member[owned]] = result["alive"][owned]
                flow_local[member[owned]] = result["flow"][owned]
                level_local[member[owned]] = result["level"][owned]
                why[member[owned]] = result["why"][owned]
                side_local[member[owned]] = result["side"][owned]
                votes[member] += result["alive"]
                # the tile is the tile of every field only if its halo and the halos of
                # the tiles round it lie in this one
                safe = p["tile_inset"] + tile
                exact[member[owned]] = (box[0] >= x0 + safe) and (box[1] <= x1 - safe) and (box[2] >= y0 + safe) and (box[3] <= y1 - safe)
                tiles += 1
        anchored = self._bc[1]
        removable = np.isin(e["role"], (RPC, LINK, VEN_STUB, MESH, SPOKE))
        # seams: where the tile of a vessel let it go and left its neighbour a blind end,
        # the vessel comes back if any tile round it kept it (the one that most kept, first)
        mended = 0
        for _ in range(8):
            degree = np.bincount(a[alive], minlength=n_nodes) + np.bincount(b[alive], minlength=n_nodes)
            blind = (degree == 1) & ~anchored
            back = np.flatnonzero(~alive & removable & (votes > 0) & (blind[a] | blind[b]))
            if len(back) == 0:
                break
            at = np.where(blind[a[back]], a[back], b[back])
            order = np.lexsort((e["key"][back], -votes[back], at))
            first = order[np.r_[True, at[order][1:] != at[order][:-1]]]
            alive[back[first]] = True
            why[back[first]] = 0
            mended += len(first)
        seams = self._blind_ends(a, b, alive, removable, anchored, why)
        self.why = why
        gone = {}
        length = np.hypot(*(xy[a] - xy[b]).T)
        for name in ("svp", "icp", "dcp"):
            of_bed = (e["bed"] == BED_CODE[name]) & np.isin(e["role"], (MESH, RING))
            whole = max(float(length[of_bed].sum()), 1e-9)
            gone[name] = {label: round(float(length[of_bed & (why == code)].sum()) / whole, 4)
                          for label, code in (("remodelled", REMODELLED), ("without_flow", UNPERFUSED), ("blind", BLIND))}
        self.notes["remodelling"] = dict(tiles=tiles, kept=int(alive.sum()), primitive=int(n_edges), mended_at_seams=mended,
                                         blind_at_seams=seams, share_of_primitive_length_removed=gone,
                                         share_of_segments_in_exact_tiles=float(exact.mean()))
        self.e, self.alive = e, alive
        self.flow_local, self.level_local, self.exact, self.side_local = flow_local, level_local, exact, side_local
        self._tick("remodelling")

    # ------------------------------------------------------------------ 6. finished capillaries
    def finish(self) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
        """What is left of the plexus becomes capillaries: smooth courses, lumens, the
        flow that each carries; then the tables of the interchange format."""
        p, lay, seed = self.p, self.layers, self.seed
        e, alive = self.e, self.alive
        xy, depth = (v.copy() for v in self.g.nodes())
        a, b = e["a"], e["b"]
        n = len(xy)
        keep = np.flatnonzero(alive)
        ka, kb = a[keep], b[keep]
        degree = np.bincount(ka, minlength=n) + np.bincount(kb, minlength=n)
        mesh_of = np.full(n, -1)
        mesh_names = list(self.mesh_nodes)
        for index, name in enumerate(mesh_names):
            mesh_of[self.mesh_nodes[name]] = index
        foam_node = np.zeros(n, bool)
        for name in ("svp", "icp", "dcp"):
            foam_node[self.mesh_nodes.get(name, np.zeros(0, dtype=np.int64))] = True
        xy = round_corners(xy, ka, kb, e["role"][keep], foam_node)
        # cut every capillary into short pieces along a smooth curve through its nodes
        total = np.zeros((n, 2))
        np.add.at(total, ka, xy[kb])
        np.add.at(total, kb, xy[ka])
        curved = np.isin(e["role"][keep], (MESH, RING, VEN_STUB, RPC))
        before = np.where((degree[ka] == 2)[:, None], total[ka] - xy[kb], 2 * xy[ka] - xy[kb])
        after = np.where((degree[kb] == 2)[:, None], total[kb] - xy[ka], 2 * xy[kb] - xy[ka])
        seg_len = np.hypot(*(xy[ka] - xy[kb]).T)
        pieces = np.where(curved, np.maximum(np.ceil(seg_len / p["piece"]).astype(int), 1), 1)
        bow_of_edge = np.zeros(len(a))
        for name in ("svp", "icp", "dcp"):
            m = (e["bed"] == BED_CODE[name]) & np.isin(e["role"], (MESH,))
            bow_of_edge[m] = p["bow"][name]
        out_a, out_b, out_src = [], [], []
        new_xy, new_mesh, new_t, new_edge = [xy], [mesh_of], [], []
        next_id = n
        for count in np.unique(pieces):
            sel = np.flatnonzero(pieces == count)
            if count == 1:
                out_a.append(ka[sel]); out_b.append(kb[sel]); out_src.append(keep[sel])
                continue
            t = (np.arange(1, count) / count)[None, :, None]
            p0, p1, p2, p3 = before[sel][:, None, :], xy[ka[sel]][:, None, :], xy[kb[sel]][:, None, :], after[sel][:, None, :]
            curve = 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t**2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t**3)
            ids = next_id + np.arange(len(sel) * (count - 1)).reshape(len(sel), count - 1)
            next_id += ids.size
            # a capillary between two junctions is not straight: it bows to a side of its own
            chord = xy[kb[sel]] - xy[ka[sel]]
            # (to the same side whichever of its ends is called the first)
            chord = chord * np.where((chord[:, 0] > 0) | ((chord[:, 0] == 0) & (chord[:, 1] > 0)), 1.0, -1.0)[:, None]
            normal = np.column_stack([-chord[:, 1], chord[:, 0]])
            share = bow_of_edge[keep[sel]] * (2.0 * tissue.hash01(seed, tissue.WOBBLE + 20, e["key"][keep[sel]]) - 1.0)
            curve = curve + (share[:, None] * np.sin(np.pi * t[0, :, 0])[None, :])[..., None] * normal[:, None, :]
            new_xy.append(curve.reshape(-1, 2))
            owner = np.where(mesh_of[ka[sel]] >= 0, mesh_of[ka[sel]], mesh_of[kb[sel]])
            new_mesh.append(np.repeat(owner, count - 1))
            new_t.append(np.tile(t[0, :, 0], len(sel)))
            new_edge.append(np.repeat(keep[sel], count - 1))
            chain = np.column_stack([ka[sel], ids, kb[sel]])
            out_a.append(chain[:, :-1].ravel()); out_b.append(chain[:, 1:].ravel())
            out_src.append(np.repeat(keep[sel], count))
        all_xy = np.vstack(new_xy)
        all_mesh = np.concatenate(new_mesh)
        sa, sb, src = np.concatenate(out_a), np.concatenate(out_b), np.concatenate(out_src)
        ins_t = np.concatenate(new_t) if new_t else np.zeros(0)
        ins_edge = np.concatenate(new_edge).astype(np.int64) if new_edge else np.zeros(0, dtype=np.int64)
        total_nodes = len(all_xy)
        all_depth = np.r_[depth, np.zeros(total_nodes - n)]
        # each bed wanders in its own way, and lies where the layers of the eye put it
        for index, name in enumerate(mesh_names):
            bed = name[:3]
            m = np.flatnonzero(all_mesh == index)
            if len(m) == 0:
                continue
            amp = p["wander"][bed] * UM
            k = BEDS.index(bed)
            wx = tissue.waves(seed, tissue.WOBBLE + 2 * k, p["wander_lengths"])
            wy = tissue.waves(seed, tissue.WOBBLE + 2 * k + 1, p["wander_lengths"])
            base = all_xy[m].copy()
            all_xy[m, 0] += amp * tissue.noise(base, wx)
            all_xy[m, 1] += amp * tissue.noise(base, wy)
            if bed == "nfl":
                sheets = lay.bed_presence(all_xy[m, 0], all_xy[m, 1])["rpc_sheets"]
                sheet = int(name[3:])
                for of in (0, 1, 2, 3):
                    mm = sheets == of
                    if mm.any():
                        all_depth[m[mm]] = lay.bed_depth("nfl", all_xy[m[mm], 0], all_xy[m[mm], 1], min(sheet, max(of, 1) - 1), max(of, 1))
            else:
                all_depth[m] = lay.bed_depth(bed, all_xy[m, 0], all_xy[m, 1])
        # capillaries pass under the wide vessels of the inner surface, not through them:
        # where a vessel reaches below the level of the superficial bed, the layer that
        # holds it is thicker by that much, and every bed below lies deeper by the same
        cap_nodes = np.flatnonzero(all_mesh >= 0)
        node_lowered = np.zeros(total_nodes)
        if len(cap_nodes):
            dist, radius, node, vessel_depth = self.vessel_distance(all_xy[cap_nodes], "all")
            weight = np.clip((radius + 0.03 - dist) / 0.026, 0.0, 1.0) * (radius > 0.008)
            floor = vessel_depth + 1.15 * radius + 0.005
            level = lay.bed_depth("svp", all_xy[cap_nodes, 0], all_xy[cap_nodes, 1])
            lowered = all_depth[cap_nodes] + weight * np.maximum(floor - level, 0.0)
            lowered = np.where(weight >= 1.0, np.maximum(lowered, floor), lowered)
            node_lowered[cap_nodes] = lowered - all_depth[cap_nodes]
            all_depth[cap_nodes] = lowered
        # a capillary that joins a venule rises or sinks to it along its last pieces
        if len(ins_edge):
            stub = np.flatnonzero(e["role"][ins_edge] == VEN_STUB)
            ed = ins_edge[stub]
            all_depth[n + stub] = all_depth[a[ed]] * (1 - ins_t[stub]) + all_depth[b[ed]] * ins_t[stub]
        # true length of every plexus edge along its pieces
        piece_len = np.sqrt(((all_xy[sa] - all_xy[sb]) ** 2).sum(axis=1) + (all_depth[sa] - all_depth[sb]) ** 2)
        true_len = np.bincount(src, weights=piece_len, minlength=len(a))
        self._geometry = (all_xy[:n], all_depth[:n])
        straight = np.sqrt(((all_xy[a] - all_xy[b]) ** 2).sum(axis=1) + (all_depth[a] - all_depth[b]) ** 2)
        self._stretch = np.where(alive, true_len / np.maximum(straight, 1e-9), 1.0)
        # lumens: a capillary has the lumen of its place; a vessel of a bed that carries
        # more than a capillary is wider, by the side of the bed it is on
        mid = 0.5 * (all_xy[a] + all_xy[b])
        lumen_field = tissue.waves(seed, tissue.LUMEN, (0.08, 0.25))
        radius = e["radius"].copy()
        own = np.isin(e["role"], (MESH, RING, VEN_STUB, LINK, RPC))
        own_radius = 0.5 * UM * self.traits["lumen_um"] * np.exp(
            p["lumen_sd"] * (0.8 * tissue.noise(mid, lumen_field) + 0.6 * tissue.hash_normal(seed, tissue.LUMEN, e["key"]))
        )
        radius[own] = own_radius[own]
        # the flow that the plexus of a tile carries while all its vessels are capillaries
        # says which of them become precapillary arterioles and postcapillary venules; the
        # side of a vessel comes from the pressures of the same solution
        carried = np.abs(np.nan_to_num(self.flow_local))
        arterial_side = self.side_local
        more = np.maximum(carried / p["capillary_flow"], 1.0)
        widen = np.where(arterial_side > 0.5, more ** p["widening"]["art"], more ** p["widening"]["ven"])
        radius[own] = np.minimum(own_radius[own] * widen[own], np.maximum(own_radius[own], 0.5 * UM * p["widest"]))
        # a vessel of a bed that its flow has widened to 8 um and more is a precapillary
        # arteriole or a postcapillary venule (the classes of histology); a capillary whose
        # lumen is that wide by itself stays a capillary
        kind = e["kind"].copy()
        wide = own & (2.0 * radius >= 8.0 * UM) & (widen >= 1.15)
        kind[wide] = np.where(arterial_side[wide] > 0.5, ix.ARTERY, ix.VEIN)
        e = dict(e, kind=kind)
        pressure, flow = self._solve(e, alive, radius)
        self.final = dict(pressure=pressure, flow=flow, radius=radius, true_len=true_len, arterial_side=arterial_side)
        self._tick("courses, lumens and flow")
        node_pressure = np.r_[pressure, np.zeros(total_nodes - n)]
        if len(ins_edge):
            node_pressure[n:] = pressure[a[ins_edge]] * (1 - ins_t) + pressure[b[ins_edge]] * ins_t
        tree_id = np.full(total_nodes, -1)
        tree_id[self.t_node] = self.t_id
        node_pressure[self.t_node] = self.t_pressure
        seg_radius = radius[src]
        seg_flow = flow[src]
        area = np.pi * seg_radius**2
        segments = pd.DataFrame(
            dict(a=sa, b=sb, radius=seg_radius, kind=e["kind"][src], bed=e["bed"][src],
                 flow=seg_flow, speed=np.abs(seg_flow) / area, role=e["role"][src], edge=src,
                 arterial_side=arterial_side[src], exact=self.exact[src])
        )
        nodes = pd.DataFrame(dict(x=all_xy[:, 0], y=all_xy[:, 1], depth=all_depth, pressure=node_pressure, tree_node=tree_id,
                                  lowered=node_lowered))
        # only what lies in the field and its margin, and only nodes that a segment uses
        x0, x1, y0, y1 = self.out_box
        inside = (all_xy[:, 0] >= x0) & (all_xy[:, 0] < x1) & (all_xy[:, 1] >= y0) & (all_xy[:, 1] < y1)
        ok = inside[sa] | inside[sb]
        segments = segments[ok].reset_index(drop=True)
        used = np.zeros(len(nodes), bool)
        used[segments["a"]] = True
        used[segments["b"]] = True
        renumber = np.full(len(nodes), -1)
        renumber[used] = np.arange(used.sum())
        nodes = nodes[used].reset_index(drop=True)
        nodes.index.name = "node"
        segments["a"] = renumber[segments["a"].to_numpy()]
        segments["b"] = renumber[segments["b"].to_numpy()]
        self._tick("tables")
        return nodes, segments, self.describe()

    def _in_tables(self, x: float, y: float) -> bool:
        x0, x1, y0, y1 = self.out_box
        return bool(x0 <= x < x1 and y0 <= y < y1)

    def _listed_feeders(self) -> list[dict[str, Any]]:
        """Where the arterioles open into the beds: place, node of the node table, the
        arteriolar pathway it belongs to (the first vessel under the pathway caliber on the
        way from the disc; negative: the sprout is a pathway by itself), the bed it enters
        first and the flow it brings."""
        f = getattr(self, "feeders", None)
        if f is None:
            return []
        return [
            dict(x=float(f["x"][i]), y=float(f["y"][i]), tree_node=int(f["anchor"][i]), pathway=int(f["pathway"][i]),
                 first_bed="icp" if f["direct"][i] else ("svp" if f["to_svp"][i] else "none"),
                 flow_mm3_s=float(f["flow"][i]), lumen_um=float(f["lumen_um"][i]))
            for i in range(len(f["anchor"])) if self._in_tables(f["x"][i], f["y"][i])
        ]

    def _listed_drains(self) -> list[dict[str, Any]]:
        d = getattr(self, "drains", None)
        if d is None:
            return []
        return [
            dict(x=float(d["x"][i]), y=float(d["y"][i]), tree_node=int(d["node"][i]), beds=str(d["pattern"][i]),
                 lumen_um=float(d["lumen_um"][i]))
            for i in range(len(d["node"])) if self._in_tables(d["x"][i], d["y"][i])
        ]

    def describe(self) -> dict[str, Any]:
        lay = self.layers
        return {
            "what": "capillary beds grown on the trees of the eye (design 'growth', prototype)",
            "seed": self.seed,
            "field": {"centre": list(self.centre), "side": self.side, "margin": self.p["margin"]},
            "made_this_far_beyond_the_field_mm": self.pad,
            "anat": geometry.landmarks(self.anat),
            "avascular_zone_outline_deg_mm": lay.describe()["outline_deg_mm"],
            "layer_traits": lay.traits,
            "bed_traits": self.traits,
            "flow_per_demand_mm3_s_per_mm2": self.per_demand,
            "roles": {str(i): name for i, name in enumerate(ROLE_NAMES)},
            "feeding_pathways": self._listed_feeders(),
            "draining_pathways": self._listed_drains(),
            "collecting_venules": [v for v in getattr(self, "vortex", []) if self._in_tables(v["x"], v["y"])],
            "crossings": [c for c in getattr(self, "crossings", []) if self._in_tables(c["x"], c["y"])],
            "notes": self.notes,
            "timing_s": self.timing,
        }

    def build(self) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
        self.trees()
        gx, gy = np.meshgrid(np.linspace(self.box[0], self.box[1], 60), np.linspace(self.box[2], self.box[3], 60))
        sheets = int(self.layers.bed_presence(gx.ravel(), gy.ravel())["rpc_sheets"].max())
        for bed in ("svp", "icp", "dcp"):
            self.plexus_of(bed)
        for sheet in range(sheets):
            self.radial_capillaries(sheet)
        self._tick("primitive plexus")
        self.wire()
        self.remodel()
        return self.finish()
