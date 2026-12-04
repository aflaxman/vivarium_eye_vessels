"""The capillary beds of one field of one eye, built from the units of plan.py.

``build(seed, centre, side, margin)`` returns a ``Net``: graph nodes with depth, links between
them (drawn vessels cut into short pieces, connecting vessels, capillaries) and the units. The
geometry of a place is the same in every field that holds it with its surroundings.
"""

from __future__ import annotations

from typing import Any

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import Delaunay, cKDTree
from scipy.special import ndtri

import layers as L
import tissue as T
from plan import ARTERY, VEIN, eye_plan

CAPILLARY = 3
NFL_BED, SUPERFICIAL, INTERMEDIATE, DEEP, CONNECTING = 0, 1, 2, 3, 4
# roles of a link
TREE, A1, V1, MESH, RING, COLLECTING, DOWN, UP, BRIDGE, RPC, BORDER = range(11)
ROLE_NAMES = (
    "drawn vessel", "precapillary arteriole", "postcapillary venule", "capillary", "terminal ring",
    "collecting venule", "descending arteriole", "ascending venule", "capillary between beds",
    "radial peripapillary capillary", "border arcade",
)

PARAMS: dict[str, Any] = dict(
    # mesh points per mm^2 of each bed where it is fully developed (calibrated so that the length of
    # capillaries per area at 2 mm nasal is that of Chan 2012: 26.9, 23.6, 21.7 mm per mm^2, and its
    # loops are of the size measured there: 3954, 5424, 6867 um^2)
    points=dict(svp=240.0, icp=200.0, dcp=140.0),
    packing=0.62,  # points per area that the thinning leaves, in units of 1 / radius^2
    path_noise=dict(svp=(0.25, 0.20), icp=(0.35, 0.30), dcp=(0.30, 0.10)),  # irregularity of the ways from an arteriole, to a venule
    extra_links=dict(svp=0.7, icp=0.4, dcp=0.3),  # share of the unused mesh edges that lead on towards a venule and are kept as cross-connections
    forward=0.5,  # ... an edge leads on when it makes at least this share of the progress of a vessel on a way
    crossing_cost=8.0,  # a capillary that passes under a drawn vessel counts as this many times its length
    straighten=(3, 0.5, 0.018),  # rounds, share and largest shift (mm) by which mesh points move towards the line between their neighbours
    piece=0.010,  # mm: length of a straight piece of the output
    tree_piece=0.012,
    warp_um=4.5,  # amplitude of the waviness of capillaries
    sinuous=0.05,  # sideways swing of a capillary between two junctions, as a share of their distance
    warp_lengths=(0.045, 0.14),  # mm
    # where beds exist
    icp_from_um=20.0,  # the intermediate bed begins where the inner retina is this much thicker than at the ring (Wang 2011: one layer of capillaries for about 70 um outside the rim)
    dcp_from_um=32.0,  # the deep bed (Bonnin 2024: its zone is about 110 um wider in radius)
    # how a bed fills in outward from its inner edge: (share of its points at the edge, um of inner retina over which it becomes full).
    # Tam 2010: 30 to 34 mm of capillary per mm^2 in the first 44 um outside the zone; Rosen 2019: the first 200 um hold 0.78 of the plateau
    foveal_rise=dict(svp=(0.08, 60.0), icp=(0.3, 50.0), dcp=(0.4, 40.0)),
    foveal_reach=(0.9, 1.5),  # mm from the fovea: between these distances the rules of the foveal slope fade out
    ring_ease=0.35,  # blood runs along the terminal ring as if it were this much shorter: few vessels leave it
    icp_axes=(7.9, 10.0, 8.5, 7.0),  # mm temporal, nasal, superior, inferior at which it is gone (Lavia 2020)
    icp_fade=(0.685, 2.2),  # length per area = exp(-(e / 0.685) ** 2.2) of the elliptical radius e (Lavia 2020: a quarter at e 0.79, a tenth at e 1)
    # (mm from the fovea, factor on the length per area): Lavia 2020 and Torres-Villaros 2026, temporal meridian, mean of the two samples
    svp_fall=((2.5, 1.0), (4.0, 0.77), (8.0, 0.50), (10.0, 0.36), (13.0, 0.30)),
    dcp_fall=((2.5, 1.0), (4.5, 0.88), (8.0, 0.79), (10.0, 0.66), (13.0, 0.60)),
    ring_spacing=0.032,  # mm between the points of the terminal ring
    ring_wobble=0.09,  # spread of the critical thickness along the ring
    # depth
    svp_level=(0.90, 0.18),
    svp_level_thin=(0.15, 15.0, 40.0),  # where the ganglion cell layer is thinner than 40 um the sheet rises, to 0.15 of it at 15 um (Lavia 2020: 70 um above the deep bed at 5 mm, 50 um at 8 mm)  # mean and spread of the place of the superficial sheet in the GCL (0 inner, 1 outer edge)
    icp_spread_um=5.0,
    dcp_spread_um=2.0,
    vessel_cover_um=6.0,  # tissue between the inner limiting membrane and the wall of a large vessel
    artery_above_um=3.0,  # centre of an arteriole above the NFL-GCL boundary, of a venule below it
    vein_below_um=8.0,
    crossing_gap_um=2.0,
    artery_on_top=(0.77, 0.62),  # share of crossings temporal and nasal of the disc; it gives 0.74 and 0.60 in the graph (Feist 1992)
    # capillary-free zone beside arteries (the trait free_zone_um is its full width beside an artery)
    free_zone_taper=(6.0, 22.0, 0.25),  # um: below 6 um a quarter of the width, the full width from 22 um
    vein_clearance_um=7.0,
    vein_strip_from_um=15.0,
    # units
    twig_reach=0.30,  # mm of a terminal twig, from its tip, along which vessels of the superficial bed leave or enter it
    branches=dict(svp_feed=2, svp_drain=2, icp_feed=2, icp_drain=2, dcp_feed=2, dcp_path=2, dcp_start=0),  # vessels at one such place (0: any)
    arms=dict(icp_feed=(3, 0.085), icp_drain=(2, 0.085), dcp_feed=(2, 0.085), dcp_drain=(3, 0.085)),  # short vessels of a unit in a bed: number, mm
    landings=(1, 2),  # precapillary arterioles of one pathway into the deep bed
    flow_per_landing=600e-6,  # mm^3 per second: blood for which a pathway gets a second one
    apart=0.10,  # mm kept between where blood enters a bed and where it leaves it
    spare_drains=(0.12, 0.25),  # share of the points along a larger vein at which capillaries may enter it, and how much further (mm) such a place counts
    bridges=dict(svp_icp=0.045, icp_dcp=0.012),  # share of the mesh points with a capillary to the next bed
    deep_inlets=(0.6, 0.09),  # share of the outermost points of a deep unit (further than 0.09 mm from its venule) that a capillary from the intermediate bed reaches
    points_per_capillary=2.0,  # mesh points that a capillary serves; a vessel of a tree that serves more is wider
    trunk_exponent=0.12,  # ... by this power, when the division of the flow is solved (see assemble.solve)
    junction_exponent=2.15,  # r0^x = r1^x + r2^x at capillary junctions (Neriyanuri 2023: 2.13 and 2.19)
    capillary_flow=(6e-6, 40e-6),  # mm^3 per second: between these flows a vessel has the capillary lumen of the eye (red cells at 0.35 to 2.3 mm/s)
    narrow_exponent=0.25,  # lumen ~ flow^0.25 below that flow (sets the spread of capillary lumens)
    narrowest=0.65,  # lumen of the least perfused capillary that is kept, in capillary lumens
    widest=2.7,  # widest vessel of a unit or a mesh, in capillary lumens (An 2020: a3 2.6, v3 2.7)
    regress_below=0.0,  # mm per second: a capillary whose red cells would be slower is taken out as unperfused (0: none, the default: see design.md 4; the handle for capillary dropout)
    regress_rounds=3,
    # lumens, as multiples of the capillary lumen of the eye (An 2020: capillary 6.9, a1 8.4, a2 10.9, v1 9.8, v2 12.1 um)
    lumen_sd=0.13,
    a1=1.22, a2=1.58, a3=2.2, v1=1.42, v2=1.75, v3=2.7,
    # radial peripapillary capillaries
    rpc_from_um=17.9,  # Jia 2017
    rpc_full_um=38.0,
    rpc_spacing_um=(46.0, 0.065, 30.0),  # spacing = max(30, 46 - 0.065 NFL) um (Yu 2015)
    rpc_more=0.85,  # candidates are laid this much denser: some find no place to join
    rpc_length=(0.45, 0.35),  # mm: median and log spread
    rpc_join=0.09,  # mm: an end joins a point of the superficial bed no further away than this
    rpc_reach=0.30,  # mm: how far an end looks for a feeding or draining twig where there is no such bed
    rpc_depth=(0.25, 0.90),  # share of the thickness of the fibre layer
)

STREAMS = dict(svp=41101, icp=41102, dcp=41103, rpc=41104, warp=41120, depth=41121, ring=41122, lumen=41123, turn=41124)

# ------------------------------------------------------------------------------------------
# The pattern of round 2 ("fitted"): parameters of the beds as foams between islands of tissue.
# Sources: "Chan" = Chan 2012 (length per area and loop area at 2 mm nasal); "tracings" = the hand
# tracings of Giarratano et al., regions 1 to 30 only (work/giarratano_dev_stats.json); "eye" =
# set by looking at real slabs beside drawings; see design.md for the table.
# ------------------------------------------------------------------------------------------
FITTED: dict[str, Any] = dict(
    # mm of capillary per mm^2 of each bed where it is fully developed, before the courses (calibrated on Chan)
    length=dict(svp=42.5, icp=23.2, dcp=25.7),
    # length over width of an island of tissue: mean where the bed has a direction, and at its inner edge
    aspect=dict(svp=2.2, icp=1.6, dcp=1.8),
    aspect_edge=dict(svp=2.0, icp=1.8, dcp=1.6),
    edge_weight=dict(svp=0.4, icp=0.4, dcp=0.4),  # how far the edge decides the direction where it acts (the rest is the random field)
    aspect_most=4.0,
    # the direction of a bed where nothing else gives it one: a smooth random field of these wavelengths (mm)
    axis_waves=(0.5, 1.2),
    # islands lie along the edge of the avascular zone: fully within the first, not beyond the second distance (mm) outside it
    edge_reach=(0.05, 0.25),
    # the length per area varies from place to place: sd of its logarithm, wavelengths (mm)
    patch=(dict(svp=0.18, icp=0.15, dcp=0.30), (0.25, 0.7)),
    # the terminal ring: the zone is one empty cell laid along the outline, this far inside it (mm); no island nearer than twice that
    ring_side=(0.045, 0.100),  # mm: shortest and longest side of the polygon that the terminal ring is (a cell of the row that stands on the outline)
    ring_side_gap=0.012,  # mm between two cells of that row
    ring_inset=0.018,
    # drawn vessels in the sheet are empty cells of the superficial bed: (kept from the wall, um) besides the free zone of arteries
    vein_wall_um=4.0,
    flank_um=12.0,  # a vessel with a wider clearance than 1.5 times this has a line of seam points on either side, this far inside its clearance
    relax_rounds=8,  # rounds in which the corners of the foam are rounded
    seam_near_sheet=0.5,  # a drawn vessel is part of the sheet when the sheet lies no deeper below it (0 to 1, see field.py)
    kept_from_um=15.0,  # lumen from which a drawn vessel is no pathway vessel of the bed
    # share of the capillaries that reach a drawn vessel and enter it: arterial twig, kept artery, venous twig, kept vein
    join=dict(artery_twig=1.0, artery=0.0, vein_twig=1.0, vein=1.0),
    # deep bed: stems of a collecting venule
    stem_step=0.010,  # mm between the points of a stem
    stem_arms=(2, 0.08, 0.16),  # arms at the far end of a stem: number, shortest, longest (mm)
    stem_branches=(1, 0.06, 0.12),  # side branches along a stem
    stem_wall_um=8.0,
    stem_reach=(0.15, 0.32),  # mm from a stem: islands point at the stem fully within the first, not beyond the second distance
    stem_aspect=4.0,  # aspect of the islands that point at a stem (An 2020, Figure 5 C: loops three to five times as long as wide)
    stem_density=(1.25, 0.85),  # length per area of the deep bed at a stem and beyond its reach, over the mean
    icp_venule_reach=(0.05, 0.25),  # the islands of the intermediate bed point at the place where a venule drains it
    icp_venule_aspect=1.0,  # (1: no convergence; tried 2.5 in round 2)
    stem_widen=(0.12, 0.06),  # capillaries are this much wider at a stem, not at all from this distance (mm) on
    waviness=dict(svp=0.8, icp=2.2, dcp=1.0),  # warp of the course of a capillary by bed, in units of warp_um
    stem_swirl=(10.0, 35.0),  # degrees by which the islands of one venule lean, to one side (a vortex)
    # places where a vessel between beds meets a bed are junctions of the bed no further away than this (mm)
    place_reach=0.08,
    swing_tie=0.12,  # sideways swing of a single vessel (a tie, a vessel between beds)
    warp_um=5.0,
    warp_lengths=(0.06, 0.20),  # mm: wavelengths of the warp (units has 0.045 to 0.14: too shaky at twice the amplitude)
)


class Net:
    """Graph nodes and links of one field."""

    def __init__(self) -> None:
        self.x: list[np.ndarray] = []
        self.y: list[np.ndarray] = []
        self.z: list[np.ndarray] = []
        self.warp: list[np.ndarray] = []
        self.count = 0
        self.links: dict[str, list[np.ndarray]] = {k: [] for k in ("a", "b", "radius", "kind", "bed", "role", "unit", "before", "after", "side", "key1", "key2", "sway")}

    def add_nodes(self, x: np.ndarray, y: np.ndarray, z: np.ndarray, warp: float | np.ndarray = 1.0) -> np.ndarray:
        x = np.atleast_1d(np.asarray(x, float))
        ids = np.arange(self.count, self.count + len(x))
        self.x.append(x)
        self.y.append(np.atleast_1d(np.asarray(y, float)))
        self.z.append(np.broadcast_to(np.asarray(z, float), x.shape).copy())
        self.warp.append(np.broadcast_to(np.asarray(warp, float), x.shape).copy())
        self.count += len(x)
        return ids

    def add_links(self, a, b, radius, kind, bed, role, unit=-1, before=-1, after=-1, side=0, key1=-1, key2=-1, sway=0.0) -> None:
        """``key1``, ``key2``: whole numbers that name the vessel in the tissue (-1: none); ``sway``: how
        far the course of the link swings to the side, as a share of its length."""
        a = np.atleast_1d(np.asarray(a, np.int64))
        if len(a) == 0:
            return
        values = dict(a=a, b=b, radius=radius, kind=kind, bed=bed, role=role, unit=unit, before=before, after=after, side=side, key1=key1, key2=key2, sway=sway)
        for name, value in values.items():
            dtype = float if name in ("radius", "sway") else np.int64
            self.links[name].append(np.broadcast_to(np.asarray(value, dtype), a.shape).copy())

    def finish(self) -> None:
        self.x, self.y, self.z, self.warp = (np.concatenate(v) for v in (self.x, self.y, self.z, self.warp))
        self.links = {k: np.concatenate(v) for k, v in self.links.items()}


def _hash01(x: np.ndarray, y: np.ndarray, salt: float = 0.0) -> np.ndarray:
    """A number in (0, 1) fixed by a position."""
    return np.mod(np.sin(np.asarray(x) * 127.1 + np.asarray(y) * 311.7 + salt * 74.7) * 43758.5453123, 1.0)


def _smoothstep(t: np.ndarray) -> np.ndarray:
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _piecewise(r: np.ndarray, table: tuple[tuple[float, float], ...]) -> np.ndarray:
    xs, ys = zip(*table)
    return np.interp(r, xs, ys)


def icp_density(x: np.ndarray, y: np.ndarray, p: dict[str, Any]) -> np.ndarray:
    temporal, nasal, superior, inferior = p["icp_axes"]
    e = np.hypot(x / np.where(x < 0, temporal, nasal), y / np.where(y > 0, superior, inferior))
    return np.exp(-2.0 * (e / p["icp_fade"][0]) ** p["icp_fade"][1])  # points per area: the square of the factor on length


def free_zone(diameter_um: np.ndarray, eye: dict[str, Any], p: dict[str, Any]) -> np.ndarray:
    """Width (mm) of the capillary-free zone beside an arterial vessel of this lumen."""
    lo, hi, least = p["free_zone_taper"]
    share = least + (1.0 - least) * np.clip((diameter_um - lo) / (hi - lo), 0.0, 1.0)
    return 1e-3 * eye["free_zone_um"] * share


def fibre_direction(x: np.ndarray, y: np.ndarray, eye: dict[str, Any]) -> np.ndarray:
    """Unit vector along the nerve fibre bundle through each point (towards the disc): radial
    about the disc, leaning to the temporal side with distance as the ridges of the fibre
    layer do."""
    q = L.NFL
    disc = np.asarray(eye["disc"])
    to_fovea = -disc / np.hypot(*disc)
    vx, vy = np.asarray(x) - disc[0], np.asarray(y) - disc[1]
    d = np.maximum(np.hypot(vx, vy), 1e-6)
    ex, ey = vx / d, vy / d  # radial, away from the disc
    along = ex * to_fovea[0] + ey * to_fovea[1]
    across = -(to_fovea[0] * ey - to_fovea[1] * ex)
    phi = np.arctan2(across, along)
    # the tangential unit vector that turns towards the temporal direction
    tx, ty = -ey, ex  # counter-clockwise
    turn = np.sign(to_fovea[0] * tx + to_fovea[1] * ty)
    leaning = np.sin(phi) ** 2 * (d > q["d_ref"]) * (np.abs(np.degrees(phi)) > q["bend_floor"])
    slope = d * np.deg2rad(q["bend"]) * leaning
    fx, fy = ex + slope * turn * tx, ey + slope * turn * ty
    norm = np.hypot(fx, fy)
    return -np.column_stack([fx / norm, fy / norm])


# ------------------------------------------------------------------------------------------
# one bed: points, the ways from the arterioles and to the venules, the links between them
# ------------------------------------------------------------------------------------------
def _ways(n: int, a: np.ndarray, b: np.ndarray, weight: np.ndarray, roots: np.ndarray, further: np.ndarray | None):
    """Cheapest way from every point to one of ``roots`` over the edges (a, b): cost and the
    next point on the way (-1 at a root and where no way exists). All ways start from one
    point outside the bed that is joined to every root; a root with ``further`` (mm) is that
    much further away, so that it gathers a smaller territory."""
    start = np.full(len(roots), 1e-9) if further is None else 1e-9 + further[roots]
    rows, cols = np.r_[a, b, np.full(len(roots), n)], np.r_[b, a, roots]
    graph = coo_matrix((np.r_[weight, weight, start], (rows, cols)), shape=(n + 1, n + 1)).tocsr()
    cost, parent = dijkstra(graph, indices=n, return_predecessors=True)
    cost, parent = cost[:n], parent[:n]
    parent = np.where((parent < 0) | (parent == n), -1, parent)
    parent[roots] = -1
    return cost, parent


def _subtree(parent: np.ndarray, cost: np.ndarray, member: np.ndarray) -> np.ndarray:
    """Number of member points whose way passes through each point (itself included)."""
    size = member.astype(np.int64)
    order = np.argsort(-np.where(member, cost, -np.inf))
    order = order[: int(member.sum())]
    for node in order:
        up = parent[node]
        if up >= 0:
            size[up] += size[node]
    return size


def forest(
    xy: np.ndarray,
    marks: np.ndarray,
    spacing: np.ndarray,
    drains: np.ndarray,
    sources: np.ndarray,
    limit: np.ndarray,
    forbidden,
    noise_sd: tuple[float, float],
    extra: float,
    forced: np.ndarray | None = None,
    handicap: np.ndarray | None = None,
    overlay: bool = True,
    drop_unused: bool = False,
    penalty=None,
    forward: float = 0.5,
    forced_ease: float = 1.0,
) -> dict[str, np.ndarray]:
    """The mesh of one bed on the points ``xy``.

    The candidate vessels are the Delaunay edges of the points. Every point has a cheapest
    way from a source (a point where an arteriole enters the bed) and a cheapest way to a
    drain (a point where blood leaves it); the cost of an edge is its length times a
    log-normal factor from the marks of its two points, drawn separately for the two kinds
    of way (``noise_sd``: arterial, venous). Every point keeps the first edge of both ways.
    The bed is thus two families of trees laid over each other, one spreading from the
    arterioles and one converging on the venules, and every vessel of it lies on a path
    from an arteriole to a venule. A point left with one vessel gets the best of its other
    edges. Of the remaining short edges those that lead on from the side of the arterioles to
    the side of the venules (by at least ``forward`` of the progress of a vessel on a way) are
    cross-connections, and a share ``extra`` of them is kept: they close the trees into a mesh
    of loops in which blood moves everywhere. ``penalty(a, b)`` is a factor on the cost of
    an edge (a capillary that has to pass under a drawn vessel); such an edge is used by a
    way only where there is no other, and never as a cross-connection. ``limit`` is the
    largest number of edges at a source or drain (0: no limit), ``forbidden(a, b)`` says
    which edges cannot exist and ``forced`` edges (pairs of points) always do. Without
    ``overlay`` only the ways to the drains are laid (the deep bed: vessels that converge on
    a collecting venule) and a source is a point like any other, at which blood happens to
    arrive. With ``drop_unused`` a point through which no way of another point passes is
    not made.

    Returns the links (``a``, ``b``: blood is meant to run from a to b; ``through``: how
    many points the link serves; ``side``: 1 arterial tree, 2 venous tree, 0 neither;
    ``before`` and ``after``: the points next on the way at either end, for a smooth course)
    and per point ``reached``.
    """
    n = len(xy)
    tri = Delaunay(xy)
    s = tri.simplices
    edges = np.vstack([s[:, [0, 1]], s[:, [1, 2]], s[:, [2, 0]]])
    edges = np.unique(np.sort(edges, axis=1), axis=0)
    a, b = edges[:, 0], edges[:, 1]
    length = np.hypot(xy[a, 0] - xy[b, 0], xy[a, 1] - xy[b, 1])
    special = drains | sources
    ok = (length < 2.6 * np.minimum(spacing[a], spacing[b])) & ~forbidden(a, b) & ~(special[a] & special[b])
    a, b, length = a[ok], b[ok], length[ok]
    mark = T.edge_mark(marks[a], marks[b])
    # no more than ``limit`` edges at a source or a drain: the shortest ones
    if (limit > 0).any():
        rank_key = length * (1.0 + 0.5 * mark)
        edge_of = np.r_[np.arange(len(a)), np.arange(len(a))]
        node_of = np.r_[a, b]
        chosen = np.flatnonzero(limit[node_of] > 0)
        order = chosen[np.lexsort((rank_key[edge_of[chosen]], node_of[chosen]))]
        node = node_of[order]
        first = np.r_[True, node[1:] != node[:-1]]
        position = np.arange(len(order)) - np.maximum.accumulate(np.where(first, np.arange(len(order)), 0))
        keep = np.ones(len(a), bool)
        keep[edge_of[order[position >= limit[node]]]] = False
        a, b, length, mark = a[keep], b[keep], length[keep], mark[keep]
    is_forced = np.zeros(len(a), bool)
    if forced is not None and len(forced):
        fa, fb = forced[:, 0], forced[:, 1]
        a, b = np.r_[a, fa], np.r_[b, fb]
        length = np.r_[length, np.hypot(xy[fa, 0] - xy[fb, 0], xy[fa, 1] - xy[fb, 1])]
        mark = np.r_[mark, np.full(len(fa), 0.5)]
        is_forced = np.r_[is_forced, np.ones(len(fa), bool)]
    factor = np.ones(len(a)) if penalty is None else np.where(is_forced, 1.0, penalty(a, b))
    factor = np.where(is_forced, forced_ease, factor)
    mark_a = T.edge_mark(marks[a], marks[b], 0.33)
    weight_a = factor * length * np.exp(noise_sd[0] * ndtri(np.clip(mark_a, 1e-6, 1 - 1e-6)))
    weight_v = factor * length * np.exp(noise_sd[1] * ndtri(np.clip(mark, 1e-6, 1 - 1e-6)))
    cost_v, par_v = _ways(n, a, b, weight_v, np.flatnonzero(drains), handicap)
    reached = np.isfinite(cost_v)
    if sources.any():
        cost_a, par_a = _ways(n, a, b, weight_a, np.flatnonzero(sources), None)
    else:
        cost_a, par_a = np.full(n, np.inf), np.full(n, -1)
    if overlay:
        a_member = reached & ~sources & ~drains & (par_a >= 0) & np.isfinite(cost_a)
        v_member = reached & ~drains & ~sources & (par_v >= 0)
    else:
        a_member = np.zeros(n, bool)
        v_member = reached & ~drains & (par_v >= 0)
    if drop_unused:
        passed = np.bincount(par_a[a_member], minlength=n) + np.bincount(par_v[v_member], minlength=n)
        kept = (passed > 0) | special | (limit < 0)
        reached = reached & kept
        a_member &= kept
        v_member &= kept
    through_a = _subtree(par_a, cost_a, a_member)
    through_v = _subtree(par_v, cost_v, v_member)
    main_a = np.full(n, -1)
    main_a[par_a[a_member]] = np.flatnonzero(a_member)
    main_v = np.full(n, -1)
    main_v[par_v[v_member]] = np.flatnonzero(v_member)
    src_a = np.flatnonzero(a_member)
    src_v = np.flatnonzero(v_member)
    la = np.r_[par_a[src_a], src_v]
    lb = np.r_[src_a, par_v[src_v]]
    through = np.r_[through_a[src_a], through_v[src_v]]
    side = np.r_[np.full(len(src_a), 1), np.full(len(src_v), 2)]
    # a vessel runs on smoothly through a point from the side of its arteriole to the side of its venule
    before = np.r_[par_a[par_a[src_a]], np.where(a_member[src_v], par_a[src_v], main_v[src_v])]
    after = np.r_[np.where(v_member[src_a], par_v[src_a], main_a[src_a]), par_v[par_v[src_v]]]
    # the same edge may serve both trees; an edge that both use in opposite directions is a blind end
    pair = np.minimum(la, lb) * n + np.maximum(la, lb)
    order = np.lexsort((-through, pair))
    first = order[np.r_[True, pair[order][1:] != pair[order][:-1]]]
    la, lb, through, side, before, after, pair = la[first], lb[first], through[first], side[first], before[first], after[first], pair[first]
    key = np.minimum(a, b) * n + np.maximum(a, b)
    used = np.isin(key, pair)
    usable = ~used & reached[a] & reached[b] & ((factor <= 1.0) | is_forced)
    mark2 = T.edge_mark(marks[a], marks[b], 0.71)
    degree = np.bincount(np.r_[la, lb], minlength=n)
    lone = reached & ~drains & (degree <= 1) & (~sources | (not overlay))
    score = np.where(usable, length / np.minimum(spacing[a], spacing[b]) + 0.7 * mark2, np.inf)
    best = np.full(n, np.inf)
    np.minimum.at(best, a, score)
    np.minimum.at(best, b, score)
    lone_link = usable & (((score <= best[a]) & lone[a]) | ((score <= best[b]) & lone[b]))
    short = length < 1.9 * np.minimum(spacing[a], spacing[b])
    # progress along an edge: how much nearer to a venule and further from an arteriole its far end is
    with np.errstate(invalid="ignore"):
        level = np.where(np.isfinite(cost_a) & overlay, cost_a, 0.0) - np.where(np.isfinite(cost_v), cost_v, 0.0)
    gain = level[b] - level[a]
    onward = np.abs(gain) >= forward * (2.0 if overlay else 1.0) * length
    on_chain = (limit[a] < 0) | (limit[b] < 0)  # no cross-connection begins on the terminal ring or on a border arcade
    more = usable & (lone_link | (short & onward & (mark2 < extra) & ~special[a] & ~special[b] & ~on_chain) | is_forced)
    count = int(more.sum())
    # a cross-connection runs from the side of the arterioles to the side of the venules, and on smoothly at both ends
    turn = more & (gain < 0) & ~is_forced
    ea, eb = np.where(turn, b, a)[more], np.where(turn, a, b)[more]
    plain = ~(lone_link | is_forced)[more]
    e_before = np.where(plain & a_member[ea], par_a[ea], -1)
    e_after = np.where(plain & v_member[eb], par_v[eb], -1)
    return dict(
        a=np.r_[la, ea], b=np.r_[lb, eb], through=np.r_[through, np.ones(count, np.int64)],
        side=np.r_[side, np.zeros(count, np.int64)], before=np.r_[before, e_before], after=np.r_[after, e_after],
        reached=reached, cost_v=cost_v, cost_a=cost_a,
        upstream=np.where(a_member, par_a, -1), downstream=np.where(v_member, par_v, -1),
    )
