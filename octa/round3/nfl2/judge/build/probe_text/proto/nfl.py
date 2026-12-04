"""The bed of the nerve fibre layer (bed 0): rule 3.6 of the capillary specification as mended in the fourth stage of round 3.

``lay`` puts the bed into the graph of a field after the three grown beds stand and the prototype has taken out what lies on no
way (wire.prune_dead) and tied the bare tips (wire.tie_bare_tips). The text of the rule, item by item, with every hash and
every number, is ``nfl2/build/spec_3_6_amended.md``; ``nfl2/build/design.md`` says what was changed against the first rebuild
(``nfl/build``) and why. The bed reads four things and nothing else:

* the layer model and the traits of the eye (layers.py): thickness of the nerve fibre layer, the disc, the zone;
* the DRAWN VESSELS through an interface (``drawn_interface``): straight pieces, each with its two ends (x, y, depth, the node of
  the graph), the radius of its lumen, artery or vein, and for each end whether the vessel ends there (a tip);
* the SUPERFICIAL BED as it stands (``standing_interface``): the nodes on its capillaries as they are written, each with its
  depth, whether a link may land on it, its lean (the way to a draining place less the way from a feeding place, as the bed
  hands it on: no solve) and whether its vessel was left standing on no way;
* what the removal of the other beds LEFT STANDING ON NO WAY (``left_standing``): pieces that the bed may bring back onto a way.

What is new in this stage:

1. NO REMOVAL AND NO PEEL. A piece of the bed is made only if it lies on an EAR: a way without a repeated node, of at most
   ``ear`` mm of capillary and join, between two different places where the bed hangs on what stands (a landing on the
   superficial bed, the root of a tie on a drawn vessel; not two arteries and not two veins). Whatever is made lies on a way
   from an artery to a vein, in every field, and the rule reads no farther than ``ear`` and the reach of a link (``_ears``).
   A vessel that the removal of the other beds left standing on no way may be a landing and lie on an ear (``revive``).
2. THE WALL IN SPACE: a piece is not made where its axis comes nearer in space to the axis of a drawn piece than the radius
   of that lumen and the clearance (``Walls``); and a capillary or a join is not laid through a vessel of the superficial
   bed or between beds (``clear_of_beds``), a link not through a tie, a tie not through a vessel of another bed.
3. THE NERVE HEAD: the places of the bed are the two ends of the stretch of every part of a capillary that lies on the head,
   the inner one feeding and the outer one draining, as a pair where they are near enough (``_head_ties``); a tip of a drawn
   vessel at which nothing stands takes the nearest point of the bed that stands (``_tip_ties``).
4. THE COURSE AND THE JOINS: the course wanders about the fibre axis by a noise of the tissue (``wander_um``); the landing of
   a join is moved along the capillary it lands on by a hashed length (``join_shift``); an end that the least gap to a
   capillary of higher priority made reaches out with a join and has no link (``gap_end``).
5. Switches that the stage measured and did not keep (each off by default; ``design.md`` has the numbers): no link, a link
   only where it is needed, or a hashed stop at an end that a drawn wall made (``wall_end``, ``wall_join``), a hashed spacing
   of the joins (``join_spacing``), links that land on the two sides of the superficial bed in turn (``link_sides``), links on
   their own ground (``link_ground``), a piece only where the superficial bed is near (``need_bed1``).

Every choice is a hash of whole numbers that name something of the tissue (sheet, lattice cell, step along a capillary, the
1 um cell of a place); no generator with state is made here; where two things compete the one whose name comes first wins,
and nothing depends on the order of an array.
"""

from __future__ import annotations

import time
from typing import Any

import numpy as np
from scipy.sparse import coo_matrix, csr_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree

import hashing as H
import layers as L
import sprout as SP
import tissue as T
from beds import A1, ARTERY, CAPILLARY, CONNECTING, LINK, MESH, NFL_BED, RPC, STREAMS, SUPERFICIAL, TREE, V1, VEIN

SQRT3 = float(np.sqrt(3.0))
PIECE = 0.010  # mm: the longest piece of a capillary, a join, a link or a tie of this bed
JOIN, TO_BED1, TIE, TIP_TIE, STANDING = 1, 2, 3, 4, 9  # what a piece that is not of a capillary belongs to (a name for hashes)
NET = np.int64(1) << np.int64(40)  # a node of the graph of the field is named NET + its number, beside the bed's own points
LIGHT = 1e-4  # a tie and a piece that was left standing count this share of their length in the length of an ear
TIE_WIDEST = 1.35  # the lumen of a tie is at most this many times the widest lumen of a capillary (v1 x exp(0.1 x 3) over 1.45)


def _smooth(t: np.ndarray) -> np.ndarray:
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def seg_seg(p0: np.ndarray, p1: np.ndarray, q0: np.ndarray, q1: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Least distance between the straight segments p0-p1 and q0-q1 (arrays (n, d)) and where on each (0 to 1) it is
    taken: the closest points of two segments, element by element."""
    d1, d2, r = p1 - p0, q1 - q0, p0 - q0
    a, e, f = (d1 * d1).sum(1), (d2 * d2).sum(1), (d2 * r).sum(1)
    c, b = (d1 * r).sum(1), (d1 * d2).sum(1)
    a_, e_ = np.maximum(a, 1e-300), np.maximum(e, 1e-300)
    den = a * e - b * b
    s = np.where(den > 1e-24, np.clip((b * f - c * e) / np.where(den > 1e-24, den, 1.0), 0.0, 1.0), 0.0)
    t = (b * s + f) / e_
    s = np.where(t < 0.0, np.clip(-c / a_, 0.0, 1.0), np.where(t > 1.0, np.clip((b - c) / a_, 0.0, 1.0), s))
    t = np.clip(t, 0.0, 1.0)
    gap = (p0 + s[:, None] * d1) - (q0 + t[:, None] * d2)
    return np.sqrt((gap * gap).sum(1)), s, t


# ------------------------------------------------------------------------------------------------------------------
# what the bed reads of a field
# ------------------------------------------------------------------------------------------------------------------
def drawn_interface(net: Any, tip_node: np.ndarray) -> dict[str, np.ndarray]:
    """THE DRAWN VESSELS AS THE BED READS THEM. One row per straight piece of a drawn vessel: its two ends (place,
    depth of the centre of the lumen, the node of the graph a tie can hang on), the radius of its lumen, artery or
    vein, and whether the vessel ends at an end (``tip_a``, ``tip_b``). Whatever draws the vessels of an eye (the node
    table with a cut, a drawn table with stems) has to give these columns and nothing more."""
    links = net.links
    k = np.flatnonzero(links["role"] == TREE)
    a, b = links["a"][k], links["b"][k]
    return dict(a=a, b=b, ax=net.x[a], ay=net.y[a], az=net.z[a], bx=net.x[b], by=net.y[b], bz=net.z[b],
                radius=links["radius"][k], kind=links["kind"][k], tip_a=tip_node[a], tip_b=tip_node[b])


def standing_interface(net: Any, seed: int, p: dict[str, Any], keep: float, gap: float, bed1: dict[str, Any] | None = None, keep_is_a_length: bool = True) -> dict[str, Any]:
    """THE SUPERFICIAL BED AND THE VESSELS BETWEEN BEDS AS THE BED READS THEM, when the prototype's own removal has run.

    ``id, x, y, z, ok``: the nodes that lie on a capillary of the superficial bed (two pieces of it meet there and
    nothing else), as they are written (assemble.courses displaces a node by the waviness of the tissue), with their
    depth, and ``ok``: a link may land here, because the node lies at least ``keep`` mm along its vessel from both
    junctions of the vessel (``keep_is_a_length`` False: the first rebuild's rule, at least the share ``keep`` of the length
    of the vessel, which reads the whole vessel). ``dead``: the vessel of the node is one that the removal of the other beds left
    standing on no way (a landing there is no way to anything until an ear brings the vessel back onto one). ``lean``: what
    the bed hands on for the node (``bed1``: the nodes of the superficial bed with their lean, specification 3.1, step 9j: the
    way to a draining place less the way from a feeding place, by places and ways and no solve; 0 where it has none).
    ``lumens``: the pieces of the superficial bed and of the vessels between beds as lumens that a link must not pass
    through (ends in space, radius, the two nodes)."""
    links = net.links
    a, b, role, bed, kind = links["a"], links["b"], links["role"], links["bed"], links["kind"]
    n = net.count
    degree = np.bincount(np.r_[a, b], minlength=n)
    about = np.flatnonzero((role != TREE) & np.isin(bed, (SUPERFICIAL, CONNECTING)))
    nodes, inverse = np.unique(np.r_[a[about], b[about]], return_inverse=True)
    warp = T.Noise(seed, STREAMS["warp"], p["warp_lengths"], components=2)
    amplitude = 1e-3 * p["warp_um"] * net.warp[nodes]
    wx = net.x[nodes] + amplitude * warp(net.x[nodes], net.y[nodes], 0)
    wy = net.y[nodes] + amplitude * warp(net.x[nodes], net.y[nodes], 1)
    xyz = np.column_stack([wx, wy, net.z[nodes]])
    a3, b3 = xyz[inverse[: len(about)]], xyz[inverse[len(about) :]]
    radius = links["radius"][about]
    # a piece that assemble.courses cuts into several is written with a swing or a bow of up to 0.16 of its length: its lumen
    # is taken that much wider here, and it is cut into parts of at most 12.5 um so that no part is long
    span = np.linalg.norm(b3 - a3, axis=1)
    parts = np.maximum(1, np.ceil(span / p["piece"]).astype(np.int64))
    radius = radius + np.where(parts > 1, 0.16 * np.hypot(*(b3 - a3)[:, :2].T), 0.0)
    owner = np.repeat(np.arange(len(about)), parts)
    i = np.arange(len(owner)) - (np.cumsum(parts) - parts)[owner]
    t0, t1 = (i / parts[owner])[:, None], ((i + 1) / parts[owner])[:, None]
    lumens = Lumens(a3[owner] + t0 * (b3 - a3)[owner], a3[owner] + t1 * (b3 - a3)[owner], radius[owner], a[about][owner], b[about][owner], gap)
    # the nodes of capillaries of the superficial bed
    own = np.flatnonzero((bed == SUPERFICIAL) & (role != TREE))
    none = np.zeros(0)
    empty = dict(id=np.zeros(0, np.int64), x=none, y=none, z=none, ok=np.zeros(0, bool), dead=np.zeros(0, bool), lean=none, lumens=lumens)
    if len(own) == 0:
        return empty
    ea, eb = a[own], b[own]
    seg = np.hypot(net.x[ea] - net.x[eb], net.y[ea] - net.y[eb])
    chain, count, _, _, _ = SP.chains(n, ea, eb, degree != 2)
    length = np.bincount(chain, seg, minlength=count)
    junction = np.zeros(n, bool)
    junction[ea] = True
    junction[eb] = True
    junction &= degree != 2
    sources = np.flatnonzero(junction)
    near = np.full(n, np.inf)
    if len(sources):
        graph = coo_matrix((np.r_[seg, seg], (np.r_[ea, eb], np.r_[eb, ea])), shape=(n, n)).tocsr()
        near = dijkstra(graph, directed=True, indices=sources, min_only=True)
    vessel = np.zeros(n)
    vessel[ea] = length[chain]
    vessel[eb] = length[chain]
    plain = (kind[own] == CAPILLARY) & (role[own] == MESH)
    left = getattr(net, "left_on_no_way", None)
    flagged = left[own] if left is not None else np.zeros(len(own), bool)
    pieces_plain = np.bincount(np.r_[ea[plain], eb[plain]], minlength=n)
    on_capillary = (degree == 2) & (pieces_plain == 2)
    dead = np.bincount(np.r_[ea[flagged], eb[flagged]], minlength=n) > 0
    ok = on_capillary & (near >= (keep if keep_is_a_length else keep * vessel) - 1e-9)
    ids = np.flatnonzero(on_capillary)
    lean = np.zeros(n)
    if bed1 is not None and len(bed1["id"]):
        lean[np.asarray(bed1["id"], np.int64)] = np.asarray(bed1["lean"], float)
    pos = np.searchsorted(nodes, ids)
    return dict(id=ids, x=wx[pos], y=wy[pos], z=net.z[ids], ok=ok[ids], dead=dead[ids], lean=lean[ids], lumens=lumens)


def left_standing(net: Any) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """WHAT THE REMOVAL OF THE OTHER BEDS LEFT STANDING ON NO WAY, as the bed reads it: the two nodes of every such piece (a
    dead branch wider than the bound of that removal, which the prototype leaves and counts), and for every node of the
    graph whether a vessel that is not drawn and lies on a way stands on it."""
    links = net.links
    other = links["role"] != TREE
    left = getattr(net, "left_on_no_way", None)
    left = np.zeros(len(other), bool) if left is None else left
    k = np.flatnonzero(other & left)
    on_a_way = np.zeros(net.count, bool)
    live = other & ~left
    on_a_way[links["a"][live]] = True
    on_a_way[links["b"][live]] = True
    return links["a"][k], links["b"][k], on_a_way


# ------------------------------------------------------------------------------------------------------------------
# rule 2.2: where the bed is, how much of it, how deep; the fibre axis
# ------------------------------------------------------------------------------------------------------------------
class Model:
    """What the layer model says of the bed at a place (specification 2.1, 2.2). A function of the eye alone."""

    def __init__(self, eye: dict[str, Any], q: dict[str, Any]) -> None:
        self.eye, self.q = eye, q
        self.disc = np.asarray(eye["disc"], float)
        self.plateau = q["length"] * eye["density"] * eye["density_bed"][0]
        self._zone: tuple[np.ndarray, np.ndarray] | None = None

    def nfl_um(self, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return 1e3 * L.nfl_thickness(x, y, self.eye)

    def allowed(self, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        """Outside the cup of the nerve head (0.55 disc radii) and outside the smooth contour of the avascular zone (the
        contour is laid down once in 2880 directions and read between them: a function of the eye alone)."""
        x, y = np.asarray(x, float), np.asarray(y, float)
        out = np.hypot(x - self.disc[0], y - self.disc[1]) > self.q["disc_inner"] * self.eye["disc_radius"]
        r = np.hypot(x, y)
        close = np.flatnonzero(out & (r < 1.2))  # (the contour lies within 1.2 mm of the fovea)
        if len(close):
            if self._zone is None:
                theta = np.linspace(-np.pi, np.pi, 2881)
                self._zone = (theta, L.zone_radius(theta, self.eye))
            out[close] = r[close] > np.interp(np.arctan2(y[close], x[close]), self._zone[0], self._zone[1])
        return out

    def present(self, x: np.ndarray, y: np.ndarray, nfl: np.ndarray | None = None) -> tuple[np.ndarray, np.ndarray]:
        """(3, n): whether each sheet is at the place; and the thickness of the layer (um)."""
        nfl = self.nfl_um(x, y) if nfl is None else nfl
        base = self.allowed(x, y)
        return np.array([base & (nfl >= t) for t in self.q["sheets_um"]]), nfl

    def total(self, nfl: np.ndarray) -> np.ndarray:
        """All sheets together: the target length per area (mm/mm2) by the thickness of the layer."""
        lo, rise = self.q["sheets_um"][0], self.q["rise_um"]
        return np.where(nfl >= lo, self.plateau * (1.0 - np.exp(-(np.maximum(nfl, lo) - lo) / rise)), 0.0)

    def target(self, x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """(3, n) present, (3, n) target length of each sheet (the total divided equally among the sheets present), nfl."""
        present, nfl = self.present(x, y)
        count = np.maximum(present.sum(axis=0), 1)
        return present, np.where(present, self.total(nfl) / count, 0.0), nfl

    def depth(self, nfl: np.ndarray, sheet: np.ndarray | int) -> np.ndarray:
        """Depth (mm) of a sheet where the layer is ``nfl`` um thick: a share of the layer that moves over
        ``sheet_blend_um`` of thickness where a sheet is added, never above the first limit under the inner
        limiting membrane nor below the second above the border to the ganglion cell layer."""
        q = self.q
        blend = q["sheet_blend_um"]
        s1 = _smooth((nfl - (q["sheets_um"][1] - 0.5 * blend)) / blend)
        s2 = _smooth((nfl - (q["sheets_um"][2] - 0.5 * blend)) / blend)
        l0, d01, d02, l1, d12, l2 = q["levels"]
        sheet = np.broadcast_to(np.asarray(sheet), np.shape(nfl))
        level = np.where(sheet == 0, l0 - d01 * s1 - d02 * s2, np.where(sheet == 1, l1 - d12 * s2, l2))
        top, bottom = q["limits_um"]
        return 1e-3 * np.clip(level * nfl, top, np.maximum(nfl - bottom, top))

    def fibre(self, x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Unit vector along the nerve fibres (specification 2.1): field lines of a source at the disc and a sink far
        along the raphe, pushed round the fovea, radial nasal of the disc."""
        q = self.q
        px, py = x - self.disc[0], y - self.disc[1]
        qx, qy = x - q["fibre_raphe"][0], y - q["fibre_raphe"][1]
        w = 1.0 - _smooth((x - (self.disc[0] - q["fibre_nasal"][0])) / q["fibre_nasal"][1])
        p2, q2, r2 = np.maximum(px * px + py * py, 1e-12), np.maximum(qx * qx + qy * qy, 1e-12), np.maximum(x * x + y * y, 1e-12)
        ex = px / p2 - w * qx / q2 - q["fibre_fovea"] * x / r2
        ey = py / p2 - w * qy / q2 - q["fibre_fovea"] * y / r2
        norm = np.maximum(np.hypot(ex, ey), 1e-12)
        return ex / norm, ey / norm


# ------------------------------------------------------------------------------------------------------------------
# items 1 to 3: starting places, lengths, gaps, the clash rule
# ------------------------------------------------------------------------------------------------------------------
def starting_places(key: np.uint64, model: Model, box: tuple[float, float, float, float]) -> dict[str, np.ndarray]:
    """Items 1 and 2: the candidates of the three sheets in ``box``: place (rounded to 1 nm), sheet, lattice cell,
    length, gap across the fibres, priority."""
    q = model.q
    pitch, row = q["lattice"], q["lattice"] * SQRT3 / 2
    x0, y0, x1, y1 = box
    i = np.arange(int(np.floor(x0 / pitch)) - 2, int(np.floor(x1 / pitch)) + 3)
    j = np.arange(int(np.floor(y0 / row)) - 2, int(np.floor(y1 / row)) + 3)
    ii, jj = (v.ravel() for v in np.meshgrid(i, j, indexing="ij"))
    per_area = 1.0 / (pitch * row)  # lattice points per mm2
    mean_length = 0.5 * (q["length_range"][0] + q["length_range"][1])
    share = q["candidates"] / (mean_length * per_area)  # a place stays with probability share x target of the sheet
    parts = []
    for sheet in range(len(q["sheets_um"])):
        draw = H.hash01(key, H.STREAMS["rpc_keep"], sheet, ii, jj)
        maybe = draw < share * model.plateau  # (no sheet asks for more than the plateau: the thickness is looked up for these only)
        ci, cj, draw = ii[maybe], jj[maybe], draw[maybe]
        radius = q["jitter"] * pitch * np.sqrt(H.hash01(key, H.STREAMS["rpc_cells"], sheet, ci, cj, 0))
        angle = 2 * np.pi * H.hash01(key, H.STREAMS["rpc_cells"], sheet, ci, cj, 1)
        x = np.round(pitch * (ci + 0.5 * (cj % 2)) + radius * np.cos(angle), 6)
        y = np.round(row * cj + radius * np.sin(angle), 6)
        _, length, _ = model.target(x, y)
        target = length[sheet]
        keep = (target > 0) & (draw < share * target) & (x >= x0) & (x <= x1) & (y >= y0) & (y <= y1)
        ci, cj, x, y, target = ci[keep], cj[keep], x[keep], y[keep], target[keep]
        lo, hi = q["length_range"]
        parts.append(dict(
            x=x, y=y, sheet=np.full(len(x), sheet, np.int64), ci=ci, cj=cj, target=target,
            length=lo + (hi - lo) * H.hash01(key, H.STREAMS["rpc_length"], sheet, ci, cj),
            gap=np.clip(q["gap"] / target, q["gap_limits"][0], q["gap_limits"][1]),
            priority=H.hash_u64(key, H.STREAMS["rpc_priority"], sheet, ci, cj),
        ))
    return {k: np.concatenate([part[k] for part in parts]) for k in parts[0]}


def no_two_side_by_side(c: dict[str, np.ndarray], model: Model) -> np.ndarray:
    """Item 3: which candidates stay. Two places of one sheet up to ``clash`` apart clash when, in the frame of the
    fibre axis at the one of higher priority, they are nearer across than the mean of their gaps and nearer along than
    a quarter of the sum of their lengths. In each of ``passes`` passes every open candidate that clashes with no open
    candidate of higher priority is chosen, and every open candidate that clashes with a newly chosen one is out; what
    is open after the last pass is out (specification 3.1, step 2)."""
    q = model.q
    n = len(c["x"])
    chosen = np.zeros(n, bool)
    for sheet in np.unique(c["sheet"]):
        idx = np.flatnonzero(c["sheet"] == sheet)
        xy = np.column_stack([c["x"][idx], c["y"][idx]])
        pairs = cKDTree(xy).query_pairs(q["clash"], output_type="ndarray")
        hi, lo = np.zeros(0, np.int64), np.zeros(0, np.int64)
        if len(pairs):
            a, b = idx[pairs[:, 0]], idx[pairs[:, 1]]
            first = c["priority"][a] > c["priority"][b]
            hi, lo = np.where(first, a, b), np.where(first, b, a)
            ux, uy = model.fibre(c["x"][hi], c["y"][hi])
            dx, dy = c["x"][lo] - c["x"][hi], c["y"][lo] - c["y"][hi]
            along, across = np.abs(dx * ux + dy * uy), np.abs(dx * uy - dy * ux)
            clash = (np.round(np.hypot(dx, dy), 6) <= q["clash"]) & (across < 0.5 * (c["gap"][hi] + c["gap"][lo])) & (along < 0.25 * (c["length"][hi] + c["length"][lo]))
            hi, lo = hi[clash], lo[clash]
        open_ = np.zeros(n, bool)
        open_[idx] = True
        for _ in range(q["passes"]):
            blocked = np.zeros(n, bool)
            blocked[lo[open_[hi] & open_[lo]]] = True
            new = open_ & ~blocked
            chosen |= new
            open_ &= ~new
            open_[lo[new[hi]]] = False
            open_[hi[new[lo]]] = False
    return chosen


# ------------------------------------------------------------------------------------------------------------------
# lumens in the way
# ------------------------------------------------------------------------------------------------------------------
def _pairs(mine: np.ndarray, theirs: cKDTree, reach: float) -> tuple[np.ndarray, np.ndarray]:
    """All pairs (i of ``mine``, j of the tree ``theirs``) of points within ``reach`` of each other, as two arrays."""
    if len(mine) == 0 or theirs is None or theirs.n == 0:
        return np.zeros(0, np.int64), np.zeros(0, np.int64)
    found = cKDTree(mine).sparse_distance_matrix(theirs, reach, output_type="ndarray")
    return found["i"].astype(np.int64), found["j"].astype(np.int64)


class Walls:
    """The drawn pieces as walls: which straight pieces of this bed come nearer to the wall of a drawn vessel than
    ``clear`` in the plane where the lumen of the vessel, widened by the radius of a capillary and a gap, holds
    their depth."""

    CLASSES = (0.010, 0.025, np.inf)  # mm of radius: thin, middle and wide drawn pieces are looked up apart, each with its own reach

    def __init__(self, drawn: dict[str, np.ndarray], clear: float, capillary_radius: float, gap: float, in_space: bool = True) -> None:
        self.d = drawn
        self.in_space, self.stopped_in_space_alone = in_space, 0
        self.a = np.column_stack([drawn["ax"], drawn["ay"]])
        self.b = np.column_stack([drawn["bx"], drawn["by"]])
        self.a3 = np.column_stack([self.a, drawn["az"]])
        self.b3 = np.column_stack([self.b, drawn["bz"]])
        self.half = 0.5 * np.hypot(*(self.a - self.b).T) if len(self.a) else np.zeros(0)
        self.mid = 0.5 * (self.a + self.b)
        self.clear, self.room = clear, capillary_radius + gap
        self.groups = []
        lower = 0.0
        for upper in self.CLASSES:
            k = np.flatnonzero((drawn["radius"] > lower) & (drawn["radius"] <= upper))
            if len(k):
                self.groups.append((k, cKDTree(self.mid[k]), float(drawn["radius"][k].max()), float(self.half[k].max())))
            lower = upper

    def _near(self, mid: np.ndarray, half_mine: float, beyond: float) -> tuple[np.ndarray, np.ndarray]:
        """Pairs (piece of mine, drawn piece) that can be nearer than the radius of the drawn piece plus ``beyond``."""
        pi, dj = [np.zeros(0, np.int64)], [np.zeros(0, np.int64)]
        for k, tree, radius, half in self.groups:
            i, j = _pairs(mid, tree, radius + beyond + half + half_mine + 1e-6)
            pi.append(i)
            dj.append(k[j])
        return np.concatenate(pi), np.concatenate(dj)

    def hit(self, p0: np.ndarray, p1: np.ndarray, z0: np.ndarray, z1: np.ndarray) -> np.ndarray:
        """For every piece p0-p1 (depths z0, z1) of a capillary or a join, which lie in their sheet: whether a drawn
        lumen is in its way (item 4: nearer than ``clear`` to the wall in the plane, where the lumen holds the depth)."""
        out = np.zeros(len(p0), bool)
        if len(p0) == 0 or len(self.a) == 0:
            return out
        pi, dj = self._near(0.5 * (p0 + p1), 0.5 * float(np.hypot(*(p1 - p0).T).max()), self.clear)
        if len(pi) == 0:
            return out
        dist, s, t = seg_seg(p0[pi], p1[pi], self.a[dj], self.b[dj])
        radius = self.d["radius"][dj]
        zc = z0[pi] + s * (z1[pi] - z0[pi])
        zv = self.d["az"][dj] + t * (self.d["bz"][dj] - self.d["az"][dj])
        out[pi[(dist < radius + self.clear) & (np.abs(zc - zv) < radius + self.room)]] = True
        # (fourth stage) ... and the wall IN SPACE: the axis of the piece nearer in space to the axis of a drawn piece than the
        # radius of its lumen and the clearance. The test above takes the depth of the drawn piece at the point nearest in the
        # plane, which lets a piece pass a drawn piece that is steep in depth (at the margin of the nerve head).
        if self.in_space:
            a3, b3 = np.column_stack([p0, z0]), np.column_stack([p1, z1])
            space, _, _ = seg_seg(a3[pi], b3[pi], self.a3[dj], self.b3[dj])
            more = np.zeros(len(p0), bool)
            more[pi[space < radius + self.clear]] = True
            self.stopped_in_space_alone += int((more & ~out).sum())
            out |= more
        return out

    def hit3(self, a3: np.ndarray, b3: np.ndarray, own: tuple[np.ndarray, np.ndarray, np.ndarray] | None = None) -> np.ndarray:
        """For every piece a3-b3 in space (arrays (n, 3): x, y, depth) of a vessel that is steep (a link, a tie): whether
        its axis comes nearer to the axis of a drawn piece than the radius of that lumen, the radius of a capillary and the
        gap. ``own``: for a tie, per piece the place (n, 3) where it hangs on a drawn vessel, a distance and artery or vein:
        the drawn pieces of that kind whose middle lies within the distance of the place are the tie's own vessel (it
        leaves from the axis of that lumen) and do not count."""
        out = np.zeros(len(a3), bool)
        if len(a3) == 0 or len(self.a) == 0:
            return out
        pi, dj = self._near(0.5 * (a3[:, :2] + b3[:, :2]), 0.5 * float(np.linalg.norm(b3 - a3, axis=1).max()), self.room)
        if len(pi) == 0:
            return out
        dist, _, _ = seg_seg(a3[pi], b3[pi], self.a3[dj], self.b3[dj])
        bad = dist < self.d["radius"][dj] + self.room
        if own is not None:
            place, within, kind = own
            middle = 0.5 * (self.a3[dj] + self.b3[dj])
            bad &= ~((self.d["kind"][dj] == kind[pi]) & (np.linalg.norm(middle - place[pi], axis=1) < within[pi]))
        out[pi[bad]] = True
        return out


class Lumens:
    """Vessels that are not drawn, as lumens that a link must not pass through: straight pieces in space with their radius
    and the two nodes each joins (so that the pieces a link meets at its own two ends can be told apart)."""

    THIN = 0.006  # mm of radius: thin and wide lumens are looked up apart, each with its own reach

    def __init__(self, a3: np.ndarray, b3: np.ndarray, radius: np.ndarray, node_a: np.ndarray, node_b: np.ndarray, gap: float) -> None:
        self.a3, self.b3, self.radius, self.node_a, self.node_b, self.gap = a3, b3, radius, node_a, node_b, gap
        self.groups = []
        mid, half = 0.5 * (a3 + b3), 0.5 * np.linalg.norm(b3 - a3, axis=1)
        for k in (np.flatnonzero(radius <= self.THIN), np.flatnonzero(radius > self.THIN)):
            if len(k):
                self.groups.append((k, cKDTree(mid[k]), float(radius[k].max()), float(half[k].max())))

    def hit(self, a3: np.ndarray, b3: np.ndarray, radius: float, excused: np.ndarray, near: np.ndarray | None = None) -> np.ndarray:
        """For every piece a3-b3 of a vessel that is laid: whether one of these lumens is in its way.

        ``excused`` (n, k): nodes at which the piece's own vessel begins or ends (-1: none); a lumen piece at such a node
        meets the vessel there and does not count. ``near`` (n, k): the nodes next to those; a lumen piece at one of them
        lies within 20 um of the junction along its vessel, where two vessels that meet must come close: it is in the way
        only when the piece crosses it en face with less than the two radii between the centres in depth. Every other
        lumen piece is in the way when the two axes come nearer in space than the two radii and the gap."""
        out = np.zeros(len(a3), bool)
        if len(a3) == 0 or not self.groups:
            return out
        mid, half_mine = 0.5 * (a3 + b3), 0.5 * float(np.linalg.norm(b3 - a3, axis=1).max())
        mine = cKDTree(mid)
        for k, tree, widest, half in self.groups:
            found = mine.sparse_distance_matrix(tree, widest + radius + self.gap + half + half_mine + 1e-6, output_type="ndarray")
            if len(found) == 0:
                continue
            pi, oj = found["i"].astype(np.int64), k[found["j"].astype(np.int64)]
            meets = np.zeros(len(pi), bool)
            for c in range(excused.shape[1]):
                e = excused[pi, c]
                meets |= (e >= 0) & ((self.node_a[oj] == e) | (self.node_b[oj] == e))
            close = np.zeros(len(pi), bool)
            if near is not None:
                for c in range(near.shape[1]):
                    e = near[pi, c]
                    close |= (e >= 0) & ((self.node_a[oj] == e) | (self.node_b[oj] == e))
            close &= ~meets
            far = ~meets & ~close
            bad = np.zeros(len(pi), bool)
            if far.any():
                f = np.flatnonzero(far)
                bad[f] = seg_seg(a3[pi[f]], b3[pi[f]], self.a3[oj[f]], self.b3[oj[f]])[0] < self.radius[oj[f]] + radius + self.gap
            if close.any():
                f = np.flatnonzero(close)
                pa, pb, qa, qb = a3[pi[f]], b3[pi[f]], self.a3[oj[f]], self.b3[oj[f]]
                dist, u, v = seg_seg(pa[:, :2], pb[:, :2], qa[:, :2], qb[:, :2])
                apart = np.abs(pa[:, 2] + u * (pb[:, 2] - pa[:, 2]) - qa[:, 2] - v * (qb[:, 2] - qa[:, 2]))
                bad[f] = (dist < 1e-9) & (u > 0) & (u < 1) & (v > 0) & (v < 1) & (apart < self.radius[oj[f]] + radius)
            out[pi[bad]] = True
        return out


def pieces_of(x0, y0, z0, x1, y1, z1, depth_last: bool = False) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The straight pieces (at most 10 um) of the vessels from (x0, y0, z0) to (x1, y1, z1): the two ends of every piece
    in space, (n, 3) each, and the vessel it belongs to."""
    x0, y0, z0, x1, y1, z1 = (np.asarray(v, float) for v in (x0, y0, z0, x1, y1, z1))
    ix, iy, iz, owner, _ = straight(x0, y0, z0, x1, y1, z1, depth_last)
    per = np.bincount(owner, minlength=len(x0))
    begin = np.cumsum(per) - per
    v = np.repeat(np.arange(len(x0)), per + 1)
    i = np.arange(len(v)) - (np.cumsum(per + 1) - (per + 1))[v]
    inner = np.column_stack([ix, iy, iz]) if len(ix) else np.zeros((1, 3))
    first, last = np.column_stack([x0, y0, z0]), np.column_stack([x1, y1, z1])
    safe = max(len(inner) - 1, 0)
    a3 = np.where((i == 0)[:, None], first[v], inner[np.clip(begin[v] + i - 1, 0, safe)])
    b3 = np.where((i == per[v])[:, None], last[v], inner[np.clip(begin[v] + i, 0, safe)])
    return a3, b3, v


def _near_a_higher_capillary(p0: np.ndarray, p1: np.ndarray, owner: np.ndarray, sheet: np.ndarray, priority: np.ndarray, least: float) -> np.ndarray:
    """For every piece p0-p1 of a capillary (``owner``): whether it comes nearer than ``least`` in the plane to a piece of
    another capillary of its sheet whose priority is higher."""
    out = np.zeros(len(p0), bool)
    if len(p0) < 2:
        return out
    mid = 0.5 * (p0 + p1)
    longest = float(np.hypot(*(p1 - p0).T).max())
    for s in np.unique(sheet[owner]):
        idx = np.flatnonzero(sheet[owner] == s)
        if len(idx) < 2:
            continue
        pairs = cKDTree(mid[idx]).query_pairs(least + longest + 1e-9, output_type="ndarray")
        if len(pairs) == 0:
            continue
        i, j = idx[pairs[:, 0]], idx[pairs[:, 1]]
        other = owner[i] != owner[j]
        i, j = i[other], j[other]
        dist, _, _ = seg_seg(p0[i], p1[i], p0[j], p1[j])
        close = dist < least
        i, j = i[close], j[close]
        lower_i = priority[owner[i]] < priority[owner[j]]
        out[np.where(lower_i, i, j)] = True
    return out


def straight(x0, y0, z0, x1, y1, z1, depth_last: bool = False) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Straight vessels from (x0, y0, z0) to (x1, y1, z1) in pieces of at most 10 um: for all vessels together the
    inner points (x, y, z), the vessel each belongs to and its number along the vessel (1, 2, ...); a vessel of
    k pieces has k - 1 inner points. ``depth_last``: the depth stays at z0 and goes to z1 over the last part of the
    vessel (the course of a tie, specification 5.2), else it runs evenly from z0 to z1."""
    flat = np.hypot(x1 - x0, y1 - y0)
    if depth_last:
        dive = np.minimum(flat, np.maximum(0.020, 2.0 * np.abs(z1 - z0)))
    span = np.hypot(flat, z1 - z0)
    pieces = np.maximum(1, np.ceil(span / PIECE - 1e-9).astype(np.int64))
    owner = np.repeat(np.arange(len(x0)), pieces - 1)
    first = np.cumsum(pieces - 1) - (pieces - 1)
    number = np.arange(len(owner)) - first[owner] + 1
    t = number / pieces[owner]
    x, y = x0[owner] + t * (x1 - x0)[owner], y0[owner] + t * (y1 - y0)[owner]
    if depth_last:
        along = t * flat[owner]
        tz = _smooth((along - (flat - dive)[owner]) / np.maximum(dive[owner], 1e-12))
    else:
        tz = t
    return x, y, z0[owner] + tz * (z1 - z0)[owner], owner, number


# ------------------------------------------------------------------------------------------------------------------
# the bed
# ------------------------------------------------------------------------------------------------------------------
def _without_short_runs(exists: np.ndarray, least: int) -> tuple[np.ndarray, int]:
    """``exists`` (m, w): pieces of m capillaries in their order along each. Runs of pieces shorter than ``least`` go.
    Returns what is left and the number of runs that are left."""
    m, w = exists.shape
    padded = np.zeros((m, w + 2), np.int8)
    padded[:, 1:-1] = exists
    change = np.diff(padded, axis=1)
    start, end = np.argwhere(change == 1), np.argwhere(change == -1)
    length = end[:, 1] - start[:, 1]
    short = length < least
    out = exists.copy()
    if short.any():
        rows = np.repeat(start[short, 0], length[short])
        cols = np.repeat(start[short, 1], length[short]) + np.arange(length[short].sum()) - np.repeat(np.cumsum(length[short]) - length[short], length[short])
        out[rows, cols] = False
    return out, int((~short).sum())


def _back_from_walls(exists: np.ndarray, wall_piece: np.ndarray, key: np.uint64, cap: dict[str, np.ndarray], most: int, pieces: int) -> tuple[np.ndarray, int]:
    """(``wall_end`` = "shift") A part of a capillary that a drawn wall ends stops a hashed number of pieces, 0 to ``pieces``,
    before the wall: the number is a hash of the capillary and of the number of the end point. Returns what is left and the
    number of ends moved."""
    m, w = exists.shape
    padded = np.zeros((m, w + 2), np.int8)
    padded[:, 1:-1] = exists
    change = np.diff(padded, axis=1)
    start, end = np.argwhere(change == 1), np.argwhere(change == -1)
    r, s, e = start[:, 0], start[:, 1], end[:, 1]  # the run of row r holds the pieces s to e - 1
    out = exists.copy()
    moved = 0
    for at_wall, point, side in (((s > 0) & wall_piece[r, np.maximum(s - 1, 0)], s, 1), ((e < w) & wall_piece[r, np.minimum(e, w - 1)], e, -1)):
        cut = np.floor((pieces + 1) * H.hash01(key, H.STREAMS["rpc_link"], cap["sheet"][r], cap["ci"][r], cap["cj"][r], point - 2 * most, 0)).astype(np.int64)
        cut = np.where(at_wall, np.minimum(cut, e - s), 0)
        moved += int((cut > 0).sum())
        rows = np.repeat(r, cut)
        i = np.arange(len(rows)) - np.repeat(np.cumsum(cut) - cut, cut)
        cols = np.repeat(point, cut) + (i if side == 1 else -1 - i)
        out[rows, cols] = False
    return out, moved


def lay(*, net: Any, seed: int, key: np.uint64, eye: dict[str, Any], p: dict[str, Any], box: tuple[float, float, float, float],
        save_box: tuple[float, float, float, float], tree_nodes: int, tip_node: np.ndarray, bed1: dict[str, Any] | None = None) -> dict[str, Any]:
    """Lay the bed of the nerve fibre layer into ``net`` (after net.finish, wire.prune_dead and wire.tie_bare_tips).
    ``bed1``: the nodes of the superficial bed as that bed hands them on (``id`` and ``lean``; read only when ``link_sides``).
    Returns the record of what was made (the description of the field carries it under growth.nfl)."""
    start, cpu = time.time(), time.process_time()
    q = p["nfl"]
    stats: dict[str, Any] = dict(rule="rule 3.6 as amended in round 3, fourth stage: nfl2/build/spec_3_6_amended.md")
    model = Model(eye, q)
    lumen = 1e-3 * eye["lumen_um"]
    widest = 0.5 * lumen * 1.45  # the widest lumen a capillary can be given (the clip of its hashed number)
    gap = 1e-3 * q["depth_gap_um"]
    step, half_step = q["step"], 0.5 * q["step"]
    longest_half = 0.5 * q["length_range"][1]
    disc = model.disc
    edge = q["disc_edge"] * eye["disc_radius"]

    # ---- items 1 to 3 on the built box padded by what the clash rule reads: nothing of the field enters
    pad = (2 * q["passes"] - 1) * q["clash"] + longest_half
    cand = starting_places(key, model, (box[0] - pad, box[1] - pad, box[2] + pad, box[3] + pad))
    stays = no_two_side_by_side(cand, model)
    reach_in = stays & (cand["x"] >= box[0] - longest_half) & (cand["x"] <= box[2] + longest_half) & (cand["y"] >= box[1] - longest_half) & (cand["y"] <= box[3] + longest_half)
    stats["starting_places"] = dict(candidates_in_the_padded_box=int(len(stays)), stay_after_the_clash_rule=int(stays.sum()), of_these_within_reach_of_the_built_box=int(reach_in.sum()), padded_by_mm=round(pad, 3))
    order = np.flatnonzero(reach_in)
    order = order[np.lexsort((cand["cj"][order], cand["ci"][order], cand["sheet"][order]))]  # in the order of their names
    cap = {k: v[order] for k, v in cand.items()}
    m = len(order)
    if m == 0:
        stats["seconds"] = round(time.time() - start, 2)
        return stats

    # ---- item 4: tracing both ways along the fibre axis; every step of 20 um is two pieces of 10 um
    n_steps = np.floor(0.5 * cap["length"] / step + 1e-9).astype(np.int64)
    most = int(n_steps.max())
    width = 4 * most + 1
    px, py = np.full((m, width), np.nan), np.full((m, width), np.nan)
    px[:, 2 * most], py[:, 2 * most] = cap["x"], cap["y"]
    for sign in (1, -1):
        x, y = cap["x"].copy(), cap["y"].copy()
        for k in range(1, most + 1):
            ux, uy = model.fibre(x, y)
            px[:, 2 * most + sign * (2 * k - 1)], py[:, 2 * most + sign * (2 * k - 1)] = x + sign * half_step * ux, y + sign * half_step * uy
            x, y = x + sign * step * ux, y + sign * step * uy
            px[:, 2 * most + sign * 2 * k], py[:, 2 * most + sign * 2 * k] = x, y
    h_of = np.arange(width) - 2 * most  # the number of a point along its capillary, in half steps from the starting place
    inside = np.abs(h_of)[None, :] <= 2 * n_steps[:, None]
    rows, cols = np.nonzero(inside)
    if q["wander_um"] > 0:
        # (fourth stage) the course wanders about the fibre axis: every point is moved to the left of the axis by a smooth noise
        # of the tissue. Neighbours move together (the noise is a function of the place), and every test below (walls, the
        # least gap to a capillary of higher priority, depth in the layer) is made on the moved points.
        wave = H.Noise(key, H.STREAMS["rpc_wander"], tuple(q["wander_lengths"]))
        ux, uy = model.fibre(px[rows, cols], py[rows, cols])
        aside = 1e-3 * q["wander_um"] * wave(px[rows, cols], py[rows, cols])
        px[rows, cols], py[rows, cols] = px[rows, cols] - aside * uy, py[rows, cols] + aside * ux
    nfl = np.full((m, width), np.nan)
    nfl[rows, cols] = model.nfl_um(px[rows, cols], py[rows, cols])
    ok = np.zeros((m, width), bool)
    ok[rows, cols] = model.allowed(px[rows, cols], py[rows, cols]) & (nfl[rows, cols] >= np.asarray(q["sheets_um"])[cap["sheet"][rows]])
    pz = np.full((m, width), np.nan)
    pz[rows, cols] = model.depth(nfl[rows, cols], cap["sheet"][rows])
    # it ends where the sheet is not present: it reaches from its starting place as far as every point on the way is in the sheet
    sheet_ok = ok.copy()
    sheet_ok[:, 2 * most :] = np.logical_and.accumulate(ok[:, 2 * most :], axis=1)
    sheet_ok[:, : 2 * most + 1] = np.logical_and.accumulate(ok[:, 2 * most :: -1], axis=1)[:, ::-1]
    ended_absent = int((inside & ~sheet_ok).any(axis=1).sum())
    with np.errstate(invalid="ignore"):
        seg_len = np.hypot(np.diff(px, axis=1), np.diff(py, axis=1))

    def in_saved(x_: np.ndarray, y_: np.ndarray) -> np.ndarray:
        return (x_ >= save_box[0]) & (x_ <= save_box[2]) & (y_ >= save_box[1]) & (y_ <= save_box[3])

    def on_the_head(x_: np.ndarray, y_: np.ndarray) -> np.ndarray:
        return np.hypot(x_ - disc[0], y_ - disc[1]) <= edge

    def lengths(pieces: np.ndarray) -> tuple[float, float]:
        """Length (mm) of the capillary pieces ``pieces`` (m, width - 1) whose middle lies in what is saved, and of those on the nerve head."""
        r_, c_ = np.nonzero(pieces)
        mx_, my_ = 0.5 * (px[r_, c_] + px[r_, c_ + 1]), 0.5 * (py[r_, c_] + py[r_, c_ + 1])
        return float(seg_len[r_, c_][in_saved(mx_, my_)].sum()), float(seg_len[r_, c_][on_the_head(mx_, my_)].sum())

    # what rule 2.2 asks for in what is saved (the target on a grid of 20 um), to hold beside what each step leaves
    gx_, gy_ = np.meshgrid(np.arange(save_box[0] + 0.01, save_box[2], 0.02), np.arange(save_box[1] + 0.01, save_box[3], 0.02))
    asked_grid = model.target(gx_.ravel(), gy_.ravel())[1].sum(axis=0)
    asked = float(asked_grid.sum() * 0.02 * 0.02)
    asked_head = float(asked_grid[on_the_head(gx_.ravel(), gy_.ravel())].sum() * 0.02 * 0.02)
    piece_sheet = sheet_ok[:, :-1] & sheet_ok[:, 1:]
    stages = dict(asked_by_rule_2_2_mm=round(asked, 2), capillaries_as_traced_where_the_sheet_is_mm=round(lengths(piece_sheet)[0], 2))
    head_stages = dict(asked_by_rule_2_2_in_what_is_saved_mm=round(asked_head, 2))

    # ... not where a drawn lumen is in its way (item 4; the wall is asked in the plane and in space), nor where it would come nearer
    # than the least gap to a capillary of its sheet with a higher priority
    drawn = drawn_interface(net, tip_node)
    as_walls = drawn if q["walls_from_um"] <= 0 else {k: v[2e3 * drawn["radius"] >= q["walls_from_um"]] for k, v in drawn.items()}  # (all of them, but for a probe)
    walls = Walls(as_walls, 1e-3 * q["wall_um"], widest, gap, in_space=q["wall_in_space"])
    rows, cols = np.nonzero(piece_sheet)
    p0, p1 = np.column_stack([px[rows, cols], py[rows, cols]]), np.column_stack([px[rows, cols + 1], py[rows, cols + 1]])
    at_wall = walls.hit(p0, p1, pz[rows, cols], pz[rows, cols + 1])
    # ... nor where a vessel of the superficial bed or a vessel between beds is in its way in space (the same test as for a
    # link: the two axes nearer than the two radii and the clearance in depth). It is an end like one that a drawn wall makes.
    standing = standing_interface(net, seed, p, q["link_keep"], gap, bed1)  # (link_keep: a length in mm)
    at_bed = np.zeros(len(rows), bool)
    if q["clear_of_beds"]:
        nobody = np.full((len(rows), 1), -1, np.int64)
        at_bed = ~at_wall & standing["lumens"].hit(np.column_stack([p0, pz[rows, cols]]), np.column_stack([p1, pz[rows, cols + 1]]), widest, nobody)
        at_wall |= at_bed
    wall_piece = np.zeros((m, width - 1), bool)
    wall_piece[rows, cols] = at_wall
    exists = np.zeros((m, width - 1), bool)
    after_walls = np.zeros((m, width - 1), bool)
    after_walls[rows, cols] = ~at_wall
    clear = np.flatnonzero(~at_wall)
    near_own = np.zeros(len(rows), bool)
    near_own[clear] = _near_a_higher_capillary(p0[clear], p1[clear], rows[clear], cap["sheet"], cap["priority"], q["gap_limits"][0])
    exists[rows, cols] = ~at_wall & ~near_own
    gap_piece = np.zeros((m, width - 1), bool)
    gap_piece[rows, cols] = ~at_wall & near_own
    stages["capillaries_clear_of_drawn_walls_mm"] = round(lengths(after_walls)[0], 2)
    stages["capillaries_clear_of_a_capillary_of_higher_priority_too_mm"] = round(lengths(exists)[0], 2)
    usable = np.flatnonzero(standing["ok"] if q["revive"] else standing["ok"] & ~standing["dead"])
    bx, by, bz, bid, bdead, blean = (standing[k][usable] for k in ("x", "y", "z", "id", "dead", "lean"))
    bed1_tree = cKDTree(np.column_stack([bx, by])) if len(usable) else None
    if q["need_bed1"]:
        # (the first rebuild's departure 3, kept as a switch for a probe: with the ears below it is not needed) off the nerve
        # head a piece is made only where the superficial bed is within the reach of a link
        r_, c_ = np.nonzero(exists)
        mid_x, mid_y = 0.5 * (px[r_, c_] + px[r_, c_ + 1]), 0.5 * (py[r_, c_] + py[r_, c_ + 1])
        off_head = ~on_the_head(mid_x, mid_y)
        held = ~off_head
        if bed1_tree is not None and off_head.any():
            held[off_head] = np.isfinite(bed1_tree.query(np.column_stack([mid_x[off_head], mid_y[off_head]]), distance_upper_bound=q["link_reach"])[0])
        exists[r_[~held], c_[~held]] = False
        stages["capillaries_where_the_superficial_bed_is_within_the_reach_of_a_link_mm"] = round(lengths(exists)[0], 2)
    moved_back = 0
    if q["wall_end"] == "shift":
        exists, moved_back = _back_from_walls(exists, wall_piece, key, cap, most, int(round(q["wall_end_back"] / half_step)))
        stages["capillaries_that_stop_a_hashed_length_before_a_wall_mm"] = round(lengths(exists)[0], 2)
    exists, parts = _without_short_runs(exists, int(round(q["least_part"] / half_step)))
    stages["capillaries_without_parts_under_the_least_length_mm"], head_stages["capillaries_before_the_ears_mm"] = (round(v, 2) for v in lengths(exists))
    stats["capillaries"] = dict(traced=int(m), end_where_the_sheet_is_not_present=ended_absent, with_a_piece_at_a_drawn_wall=int(len(np.unique(rows[at_wall & ~at_bed]))), pieces_at_a_vessel_of_another_bed=int(at_bed.sum()),
                                with_a_piece_nearer_than_the_least_gap_to_a_capillary_of_higher_priority=int(len(np.unique(rows[near_own]))),
                                parts=parts, without_any_length=int((~exists.any(axis=1)).sum()), ends_moved_back_from_a_wall=moved_back)
    stats["length_in_what_is_saved_step_by_step"] = stages

    # ---- the points of the capillaries, in the order of their names (capillary, then the number of the point)
    node_exists = np.zeros((m, width), bool)
    node_exists[:, :-1] |= exists
    node_exists[:, 1:] |= exists
    n_cap, n_col = np.nonzero(node_exists)
    n0 = len(n_cap)
    if n0 == 0:
        stats["seconds"] = round(time.time() - start, 2)
        return stats
    nid = np.full((m, width), -1, np.int64)
    nid[n_cap, n_col] = np.arange(n0)
    n_h = n_col - 2 * most
    nx_, ny_, nz_ = px[n_cap, n_col], py[n_cap, n_col], pz[n_cap, n_col]
    sheet_n = cap["sheet"][n_cap]
    name_n = (sheet_n, cap["ci"][n_cap], cap["cj"][n_cap], n_h)  # the name of a point: sheet, lattice cell of its capillary, its number
    pieces_at = np.zeros((m, width), np.int8)
    pieces_at[:, :-1] += exists
    pieces_at[:, 1:] += exists
    at_end = pieces_at[n_cap, n_col] == 1
    r_, c_ = np.nonzero(exists)
    cap_a, cap_b = nid[r_, c_], nid[r_, c_ + 1]
    cap_len = seg_len[r_, c_]
    # the parts of the capillaries (a part: pieces in a row without a gap), numbered in the order of the points
    first_piece = exists.copy()
    first_piece[:, 1:] &= ~exists[:, :-1]
    part_of_piece = np.cumsum(first_piece.ravel()).reshape(m, width - 1) - 1
    n_parts = int(first_piece.sum())
    part_pt = np.full((m, width), -1, np.int64)
    part_pt[r_, c_] = part_of_piece[r_, c_]
    part_pt[r_, c_ + 1] = part_of_piece[r_, c_]
    part_n = part_pt[n_cap, n_col]
    # an end that a drawn wall made: the piece beyond it is one that a wall took out
    right = (n_col < width - 1) & exists[n_cap, np.minimum(n_col, width - 2)]
    beyond = np.where(right, n_col - 1, n_col)
    wall_made = at_end & (beyond >= 0) & (beyond < width - 1) & wall_piece[n_cap, np.clip(beyond, 0, width - 2)]
    gap_made = at_end & (beyond >= 0) & (beyond < width - 1) & gap_piece[n_cap, np.clip(beyond, 0, width - 2)]  # an end that the least gap to a capillary of higher priority made

    def along(node: np.ndarray, d: int | np.ndarray) -> np.ndarray:
        """The point ``d`` points on along the capillary of ``node`` (-1 where there is none)."""
        col = n_col[node] + d
        return np.where((col >= 0) & (col < width), nid[n_cap[node], np.clip(col, 0, width - 1)], -1)

    every_link = int(round(q["link_every"] / half_step))  # in half steps
    every_join = int(round(q["join_every"] / step))  # in steps
    link_end = at_end & ~wall_made if q["wall_end"] == "none" else at_end
    if q["gap_end"] == "join":
        link_end = link_end & ~gap_made  # (a switch) such an end reaches out with a join (to the capillary that made it, which is the nearest) and has no link
    link_point = link_end | (n_h % every_link == 0)
    # item 6: the places of the joins; where a link leaves the point the join leaves the next point
    if q["join_spacing"] == "hashed":
        # (fourth stage) every step of 20 um is the place of a join with the probability step / join_every: a hash of the point
        join_step = (n_h % 2 == 0) & (H.hash01(key, H.STREAMS["rpc_join"], *name_n[:3], n_h // 2, 3) < step / q["join_every"])
    else:
        offset = np.floor(every_join * H.hash01(key, H.STREAMS["rpc_join"], cap["sheet"], cap["ci"], cap["cj"])).astype(np.int64)
        join_step = (n_h % 2 == 0) & (((n_h // 2) - offset[n_cap]) % every_join == 0)
    origin = join_step & (at_end | ~link_point)
    moved = np.flatnonzero(join_step & link_point & ~at_end)
    origin[along(moved, 1)] = True  # (the next point exists: the point is not an end)
    if q["gap_end"] == "join":
        origin |= gap_made
    if q["wall_join"]:
        origin |= wall_made  # (a switch) an end that a drawn wall made reaches out with a join
    reserved = origin | link_point  # a join that arrives does not land on such a point

    # ---- item 6: joins
    join_a, join_b = np.zeros(0, np.int64), np.zeros(0, np.int64)
    made = dict(places=int(origin.sum()), no_neighbour_in_reach=0, landing_taken_by_a_join_or_link=0, through_a_drawn_lumen=0, through_a_vessel_of_another_bed=0, through_a_capillary_of_the_bed=0, crosses_a_join_that_comes_first=0, one_of_two_within_40um=0, same_landing=0)
    shift_lo, shift_hi = (int(round(v / half_step)) for v in q["join_shift"])
    for sheet in np.unique(sheet_n):
        members = np.flatnonzero(sheet_n == sheet)
        src = members[origin[members]]
        if len(src) == 0 or len(members) < 2:
            continue
        k = min(40, len(members))
        dist, idx = cKDTree(np.column_stack([nx_[members], ny_[members]])).query(np.column_stack([nx_[src], ny_[src]]), k=k, distance_upper_bound=q["join_reach"] * (1 + 1e-12))
        dist, idx = dist.reshape(len(src), -1), idx.reshape(len(src), -1)
        found = np.isfinite(dist)
        target = members[np.where(found, idx, 0)]
        foreign = found & (n_cap[target] != n_cap[src][:, None])
        # the nearest point of another capillary: distances to 1 nm, of two equal ones the point whose name comes first
        rank = np.where(foreign, np.round(dist, 6), np.inf)
        best = rank.min(axis=1)
        pick = np.where(foreign & (rank <= best[:, None]), target, np.iinfo(np.int64).max).min(axis=1)
        has = np.isfinite(best)
        made["no_neighbour_in_reach"] += int((~has).sum())
        src, land = src[has], pick[has]
        if shift_hi > 0 and len(src):
            # (fourth stage) the join does not stand square: its landing is moved along the capillary it lands on by a hashed
            # number of points to a hashed side, as far as that part of the capillary goes
            names = tuple(v[src] for v in name_n)
            want = shift_lo + np.floor((shift_hi - shift_lo + 1) * H.hash01(key, H.STREAMS["rpc_join"], *names, 1)).astype(np.int64)
            side = np.where(H.hash01(key, H.STREAMS["rpc_join"], *names, 2) < 0.5, 1, -1)
            at, going = land.copy(), np.ones(len(land), bool)
            for d in range(1, shift_hi + 1):
                nxt = along(land, side * d)
                going &= (d <= want) & (nxt >= 0) & (part_n[np.maximum(nxt, 0)] == part_n[land])
                at = np.where(going, nxt, at)
            land = at
        # a point from which a join or a link of that capillary leaves is not landed on: the neighbouring point nearer to the origin
        taken = reserved[land]
        if taken.any():
            beside = np.stack([along(land, -1), along(land, 1)], axis=1)
            safe = np.maximum(beside, 0)
            valid = (beside >= 0) & ~reserved[safe]
            d = np.where(valid, np.round(np.hypot(nx_[safe] - nx_[src][:, None], ny_[safe] - ny_[src][:, None]), 6), np.inf)
            choice = np.where(d[:, 0] <= d[:, 1], safe[:, 0], safe[:, 1])
            drop = taken & ~np.isfinite(d.min(axis=1))
            made["landing_taken_by_a_join_or_link"] += int(drop.sum())
            land = np.where(taken, choice, land)
            src, land = src[~drop], land[~drop]
        join_a, join_b = np.r_[join_a, src], np.r_[join_b, land]
    # a join lies in its sheet like a capillary: it keeps as clear of the wall of a drawn vessel
    if len(join_a):
        hit = walls.hit(np.column_stack([nx_[join_a], ny_[join_a]]), np.column_stack([nx_[join_b], ny_[join_b]]), nz_[join_a], nz_[join_b])
        made["through_a_drawn_lumen"] = int(hit.sum())
        join_a, join_b = join_a[~hit], join_b[~hit]
    if len(join_a) and q["clear_of_beds"]:
        a3, b3, v = pieces_of(nx_[join_a], ny_[join_a], nz_[join_a], nx_[join_b], ny_[join_b], nz_[join_b])
        hit = np.bincount(v, standing["lumens"].hit(a3, b3, widest, np.full((len(a3), 1), -1, np.int64)), minlength=len(join_a)) > 0
        made["through_a_vessel_of_another_bed"] = int(hit.sum())
        join_a, join_b = join_a[~hit], join_b[~hit]
    # ... and it does not run through a capillary of the bed (the nearest point of another capillary can lie beyond the end of
    # its own, on the same fibre line: the join would then run along its own capillary)
    own_cap = _own_lumens(nx_, ny_, nz_, cap_a, cap_b, join_a[:0], join_b[:0], widest, gap)
    if len(join_a):
        a3, b3, v = pieces_of(nx_[join_a], ny_[join_a], nz_[join_a], nx_[join_b], ny_[join_b], nz_[join_b])
        ends = np.column_stack([join_a, join_b])
        beside = np.column_stack([along(join_a, -1), along(join_a, 1), along(join_b, -1), along(join_b, 1)])
        hit = np.bincount(v, own_cap.hit(a3, b3, widest, ends[v], beside[v]), minlength=len(join_a)) > 0
        made["through_a_capillary_of_the_bed"] = int(hit.sum())
        join_a, join_b = join_a[~hit], join_b[~hit]
    # two joins between the same two capillaries less than 40 um apart are one: the one that leaves the capillary whose name comes first
    if len(join_a):
        ca, cb = n_cap[join_a], n_cap[join_b]
        first_c, second_c = np.minimum(ca, cb), np.maximum(ca, cb)
        h_first = np.where(ca < cb, n_h[join_a], n_h[join_b])
        h_second = np.where(ca < cb, n_h[join_b], n_h[join_a])
        order_j = np.lexsort((join_a, ~(ca < cb), second_c, first_c))
        keep_j = np.ones(len(join_a), bool)
        same = int(round(q["join_same"] / half_step))
        start_of = np.flatnonzero(np.r_[True, (first_c[order_j][1:] != first_c[order_j][:-1]) | (second_c[order_j][1:] != second_c[order_j][:-1]), True])
        for g in np.flatnonzero(np.diff(start_of) > 1):
            kept: list[int] = []
            for j in order_j[start_of[g] : start_of[g + 1]]:
                if any(abs(h_first[j] - h_first[i]) < same or abs(h_second[j] - h_second[i]) < same for i in kept):
                    keep_j[j] = False
                else:
                    kept.append(int(j))
        made["one_of_two_within_40um"] = int((~keep_j).sum())
        join_a, join_b = join_a[keep_j], join_b[keep_j]
        # of two joins that land on one point the one whose origin comes first by name
        order_j = np.lexsort((join_a, join_b))
        firsts = np.r_[True, join_b[order_j][1:] != join_b[order_j][:-1]]
        keep_j = np.zeros(len(join_a), bool)
        keep_j[order_j[firsts]] = True
        made["same_landing"] = int((~keep_j).sum())
        join_a, join_b = join_a[keep_j], join_b[keep_j]
    # of two joins of one sheet that cross each other en face (they lie at one depth) the one whose origin comes later by name is not
    # made: one step, every pair held at once. (With landings that are moved along, two joins between the same two capillaries can
    # stand as an X; square joins never cross.)
    if len(join_a) > 1:
        ja0, jb0 = np.column_stack([nx_[join_a], ny_[join_a]]), np.column_stack([nx_[join_b], ny_[join_b]])
        pairs = cKDTree(0.5 * (ja0 + jb0)).query_pairs(q["join_reach"] + q["join_shift"][1] + 1e-9, output_type="ndarray")
        if len(pairs):
            i, j = pairs[:, 0], pairs[:, 1]
            one_sheet = sheet_n[join_a[i]] == sheet_n[join_a[j]]
            i, j = i[one_sheet], j[one_sheet]
            dist, s_, t_ = seg_seg(ja0[i], jb0[i], ja0[j], jb0[j])
            cross = (dist < 1e-9) & (s_ > 1e-9) & (s_ < 1 - 1e-9) & (t_ > 1e-9) & (t_ < 1 - 1e-9)
            later = np.unique(np.where(join_a[i[cross]] > join_a[j[cross]], i[cross], j[cross]))
            made["crosses_a_join_that_comes_first"] = int(len(later))
            keep_j = np.ones(len(join_a), bool)
            keep_j[later] = False
            join_a, join_b = join_a[keep_j], join_b[keep_j]
    # ---- item 7: where the bed hangs on what stands. On the nerve head ties to drawn vessels, off it links to the superficial bed
    head_pt = on_the_head(nx_, ny_)
    first_pt, last_pt = np.r_[True, part_n[1:] != part_n[:-1]], np.r_[part_n[1:] != part_n[:-1], True]
    part_lo, part_hi = np.flatnonzero(first_pt), np.flatnonzero(last_pt)  # the two end points of every part, in the order of the parts
    head = _head_ties(q, model, drawn, walls, own_cap, along, net, widest, nx_, ny_, nz_, part_n, part_lo, part_hi, head_pt, box, [standing["lumens"]])
    stats["nerve_head"] = head["stats"]
    # a join that a tie would pass is not made (the tie is what the part hangs on; the search for its root reads no join)
    tie_lumens = None
    if len(head["root"]):
        a3, b3, v = pieces_of(net.x[head["root"]], net.y[head["root"]], net.z[head["root"]], nx_[head["place"]], ny_[head["place"]], nz_[head["place"]], True)
        nobody = np.full(len(a3), -2, np.int64)
        tie_lumens = Lumens(a3, b3, np.full(len(a3), TIE_WIDEST * widest), nobody, nobody, gap)  # (a link is not laid through a tie)
    if len(join_a) and len(head["root"]):
        ja3, jb3, jw = pieces_of(nx_[join_a], ny_[join_a], nz_[join_a], nx_[join_b], ny_[join_b], nz_[join_b])
        found = cKDTree(0.5 * (a3 + b3)).sparse_distance_matrix(cKDTree(0.5 * (ja3 + jb3)), (1 + TIE_WIDEST) * widest + gap + PIECE + 1e-9, output_type="ndarray")  # PROBE: the text of 1.8, item 5
        ti, ji = found["i"].astype(np.int64), found["j"].astype(np.int64)
        apart = (join_a[jw[ji]] != head["place"][v[ti]]) & (join_b[jw[ji]] != head["place"][v[ti]])  # (a join that ends on the place of the tie meets it there)
        ti, ji = ti[apart], ji[apart]
        passed = np.unique(jw[ji[seg_seg(a3[ti], b3[ti], ja3[ji], jb3[ji])[0] < (1 + TIE_WIDEST) * widest + gap]])  # PROBE: the text of 1.8, item 5
        keep_j = np.ones(len(join_a), bool)
        keep_j[passed] = False
        made["in_the_way_of_a_tie"] = int(len(passed))
        join_a, join_b = join_a[keep_j], join_b[keep_j]
    made["joins_laid_before_the_ears"] = int(len(join_a))
    own = _own_lumens(nx_, ny_, nz_, cap_a, cap_b, join_a, join_b, widest, gap)
    in_use = reserved.copy()
    in_use[join_b] = True
    link_from, link_to, linked = _links(q, key, net, standing, usable, bed1_tree, walls, own, own_cap, along, widest, gap, nx_, ny_, nz_,
                                        np.flatnonzero(link_point & ~head_pt), part_n, cap, n_cap, tie_lumens)
    stats["links"] = linked

    # ---- the graph of the bed. Its own points first, then the inner points of joins, links and ties; a node of the field
    # that it touches (a landing on the superficial bed, the root of a tie, a node of a piece left standing) is NET + its number
    jx, jy, jz, j_owner, _ = straight(nx_[join_a], ny_[join_a], nz_[join_a], nx_[join_b], ny_[join_b], nz_[join_b])
    lx, ly, lz, l_owner, _ = straight(nx_[link_from], ny_[link_from], nz_[link_from], bx[link_to], by[link_to], bz[link_to])
    tx, ty, tz, t_owner, _ = straight(net.x[head["root"]], net.y[head["root"]], net.z[head["root"]], nx_[head["place"]], ny_[head["place"]], nz_[head["place"]], True)
    all_x, all_y, all_z = np.r_[nx_, jx, lx, tx], np.r_[ny_, jy, ly, ty], np.r_[nz_, jz, lz, tz]
    off_j, off_l, off_t = n0, n0 + len(jx), n0 + len(jx) + len(lx)

    def chain_pieces(first_node: np.ndarray, last_node: np.ndarray, owner: np.ndarray, offset_: int) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """Pieces of straight vessels: from first_node through the inner points (numbered from ``offset_`` on) to last_node."""
        per = np.bincount(owner, minlength=len(first_node))  # inner points of every vessel
        begin = offset_ + np.cumsum(per) - per
        v = np.repeat(np.arange(len(first_node)), per + 1)
        i = np.arange(len(v)) - (np.cumsum(per + 1) - (per + 1))[v]
        return np.where(i == 0, first_node[v], begin[v] + i - 1), np.where(i == per[v], last_node[v], begin[v] + i), v, i

    landing = NET + bid[link_to]
    ja, jb, jv, ji = chain_pieces(join_a, join_b, j_owner, off_j)
    la, lb, lv, li = chain_pieces(link_from, landing, l_owner, off_l)
    ta, tb, tv, ti = chain_pieces(NET + head["root"], head["place"], t_owner, off_t)
    sa, sb, on_a_way = left_standing(net)
    if not q["revive"]:
        sa, sb = sa[:0], sb[:0]
    n_c, n_j, n_l, n_t, n_s = len(cap_a), len(ja), len(la), len(ta), len(sa)
    ea, eb = np.r_[cap_a, ja, la, ta, NET + sa], np.r_[cap_b, jb, lb, tb, NET + sb]
    what = np.r_[np.zeros(n_c, np.int64), np.full(n_j, JOIN), np.full(n_l, TO_BED1), np.full(n_t, TIE), np.full(n_s, STANDING)]

    def place_of(code: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        own_ = code < NET
        return (np.where(own_, all_x[np.where(own_, code, 0)], net.x[np.where(own_, 0, code - NET)]),
                np.where(own_, all_y[np.where(own_, code, 0)], net.y[np.where(own_, 0, code - NET)]))

    (ax_, ay_), (bx_, by_) = place_of(ea), place_of(eb)
    flat = np.hypot(ax_ - bx_, ay_ - by_)
    mx, my = 0.5 * (ax_ + bx_), 0.5 * (ay_ + by_)
    saved, on_head_piece = in_saved(mx, my), on_the_head(mx, my)
    bed_piece = what <= JOIN

    # ---- the ears (the rule that takes the place of the removal): what the bed hangs on, and which pieces lie on an ear
    kind_of_drawn = np.zeros(max(tree_nodes, 1), np.int64)
    kind_of_drawn[drawn["a"]] = drawn["kind"]
    kind_of_drawn[drawn["b"]] = drawn["kind"]
    s_nodes = np.unique(np.r_[sa, sb]).astype(np.int64)
    s_drawn = s_nodes[s_nodes < tree_nodes]
    s_live = s_nodes[(s_nodes >= tree_nodes) & on_a_way[s_nodes]]
    foot_code = np.r_[landing[~bdead[link_to]], NET + head["root"], NET + s_drawn, NET + s_live]
    foot_kind = np.r_[np.zeros(int((~bdead[link_to]).sum()), np.int64), head["kind"], kind_of_drawn[s_drawn], np.zeros(len(s_live), np.int64)]
    foot_code, first_ = np.unique(foot_code, return_index=True)
    foot_kind = foot_kind[first_]
    foot_node = foot_code - NET
    fcx, fcy = H.cell_names(net.x[foot_node], net.y[foot_node])
    foot_delta = 1e-9 * (0.1 + H.hash01(key, H.STREAMS["rpc_ear"], fcx, fcy, np.floor(net.z[foot_node] / 1e-4).astype(np.int64)))
    # the length of an ear: capillaries, joins and links in the plane; a tie and a piece left standing next to nothing (a tie
    # counts at its full length where the ear hangs on another bed: _ears, item 2c)
    weight = np.where((what == TIE) | (what == STANDING), LIGHT * (flat + 1e-3), flat)
    tie_length = np.zeros(len(ea))
    tie_length[n_c + n_j + n_l : n_c + n_j + n_l + n_t] = np.bincount(tv, flat[n_c + n_j + n_l : n_c + n_j + n_l + n_t], minlength=len(head["root"]))[tv]
    codes, inverse = np.unique(np.r_[ea, eb], return_inverse=True)
    ca_, cb_ = inverse[: len(ea)], inverse[len(ea) :]
    feet = np.searchsorted(codes, foot_code)
    present = (feet < len(codes)) & (codes[np.minimum(feet, len(codes) - 1)] == foot_code) if len(codes) else np.zeros(0, bool)
    piece_cx, piece_cy = H.cell_names(mx, my, 1e-4)
    weight = weight + 1e-9 * H.hash01(key, H.STREAMS["rpc_ear"], piece_cx, piece_cy, 7)  # (no two ways of one length)
    spared = 0
    if q["wall_end"] == "spare" and n_l:
        # (a switch) AN END THAT A DRAWN WALL MADE KEEPS ITS LINK ONLY WHERE ITS PART WOULD OTHERWISE LIE ON NO EAR. Said in two
        # steps: the ears without the links of such ends (bound ``ear_first``); such an end has no link if a piece of its
        # part lies on an ear then; then the ears with the links that are left (bound ``ear``). What lies on an ear of either
        # step is made. (The stretch between the last join of the part and the wall is then a blind end and is not made.)
        at_wall = wall_made[link_from]
        spare_piece = np.zeros(len(ea), bool)
        spare_piece[n_c + n_j : n_c + n_j + n_l] = at_wall[lv]

        def said(pieces: np.ndarray, links: np.ndarray, bound: float) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, dict[str, Any]]:
            code = np.r_[landing[links & ~bdead[link_to]], NET + head["root"], NET + s_drawn, NET + s_live]
            kind_ = np.r_[np.zeros(int((links & ~bdead[link_to]).sum()), np.int64), head["kind"], kind_of_drawn[s_drawn], np.zeros(len(s_live), np.int64)]
            code, first__ = np.unique(code, return_index=True)
            at = np.searchsorted(foot_code, code)
            there = np.searchsorted(codes, code)
            ok_ = (there < len(codes)) & (codes[np.minimum(there, len(codes) - 1)] == code)
            alive_, stood_, hangs_, debt_, stats_ = _ears(len(codes), ca_[pieces], cb_[pieces], weight[pieces], tie_length[pieces], there[ok_], kind_[first__][ok_], foot_delta[at][ok_], bound)
            whole = np.zeros(len(ea), bool)
            whole[pieces] = alive_
            return whole, stood_, hangs_, debt_, stats_

        alive1, stood1, hangs1, debt1, stats1 = said(~spare_piece, ~at_wall, q["ear_first"])
        part_stands = np.zeros(int(part_n.max()) + 1, bool)
        part_stands[part_n[cap_a[alive1[:n_c]]]] = True  # (a part of which a piece lies on an ear of the first step)
        dropped = at_wall & part_stands[part_n[link_from]]
        spared = int(dropped.sum())
        alive2, stood2, hangs2, debt2, ear_stats = said(~(spare_piece & np.r_[np.zeros(n_c + n_j, bool), dropped[lv], np.zeros(n_t + n_s, bool)]), ~dropped, q["ear"])
        alive = alive1 | alive2
        stood = stood1 | stood2
        hangs, debt = np.where(stood2, hangs2, hangs1), np.where(stood2, debt2, debt1)
        ear_stats["first_saying"] = dict(bound_mm=q["ear_first"], middles_of_ears=stats1["middles_of_ears"], ends_at_a_wall_that_asked_a_link=int(at_wall.sum()), of_these_stand_without_it=spared)
    else:
        alive, stood, hangs, debt, ear_stats = _ears(len(codes), ca_, cb_, weight, tie_length, feet[present], foot_kind[present], foot_delta[present], q["ear"])
    keep = alive
    point_stands, point_debt = np.zeros(n0, bool), np.full(n0, -1.0)  # (-1: the point stands by ties alone and reads no other bed)
    own_codes = codes < n0
    point_stands[codes[own_codes]] = stood[own_codes]
    point_debt[codes[own_codes]] = np.where(hangs[own_codes], debt[own_codes], -1.0)
    ear_stats.update(
        links_laid=int(len(link_from)), links_on_an_ear=int(len(np.unique(lv[alive[n_c + n_j : n_c + n_j + n_l]]))), links_made=int(len(np.unique(lv[keep[n_c + n_j : n_c + n_j + n_l]]))),
        ties_laid=int(len(head["root"])), ties_made=int(len(np.unique(tv[keep[n_c + n_j + n_l : n_c + n_j + n_l + n_t]]))),
        joins_laid=int(len(join_a)), joins_made=int(len(np.unique(jv[keep[n_c : n_c + n_j]]))),
        pieces_left_standing_by_the_other_beds=int(n_s), of_these_brought_onto_an_ear=int(alive[n_c + n_j + n_l + n_t :].sum()),
        their_length_mm=float(flat[n_c + n_j + n_l + n_t :][alive[n_c + n_j + n_l + n_t :]].sum()),
    )
    before_saved, after_saved = float(flat[bed_piece & saved].sum()), float(flat[bed_piece & saved & keep].sum())
    before_head, after_head = float(flat[bed_piece & on_head_piece].sum()), float(flat[bed_piece & on_head_piece & keep].sum())
    ear_stats.update(
        bed_before_the_ears_in_what_is_saved_mm=before_saved, on_no_ear_in_what_is_saved_mm=before_saved - after_saved,
        share_of_the_bed_on_no_ear_in_what_is_saved=(before_saved - after_saved) / max(before_saved, 1e-12),
        on_the_nerve_head=dict(bed_before_the_ears_mm=before_head, on_no_ear_mm=before_head - after_head, share_on_no_ear=(before_head - after_head) / max(before_head, 1e-12)),
    )
    stats["ears"] = ear_stats
    made["joins"] = ear_stats["joins_made"]
    stats["joins"] = made
    linked["links"] = ear_stats["links_made"]

    # ---- a tip of a drawn vessel at which nothing stands takes the nearest free point of the bed that stands on an ear
    tie_place_made = np.unique(head["place"][np.unique(tv[keep[n_c + n_j + n_l : n_c + n_j + n_l + n_t]])]) if n_t else np.zeros(0, np.int64)
    tie_root_made = np.unique(head["root"][np.unique(tv[keep[n_c + n_j + n_l : n_c + n_j + n_l + n_t]])]) if n_t else np.zeros(0, np.int64)
    free_point = point_stands & ~in_use
    free_point[tie_place_made] = False
    others = [standing["lumens"]] + ([tie_lumens] if tie_lumens is not None else [])
    made_link = np.unique(lv[keep[n_c + n_j : n_c + n_j + n_l]]) if n_l else np.zeros(0, np.int64)
    if len(made_link):
        a3, b3, v = pieces_of(nx_[link_from[made_link]], ny_[link_from[made_link]], nz_[link_from[made_link]], bx[link_to[made_link]], by[link_to[made_link]], bz[link_to[made_link]])
        nobody = np.full(len(a3), -2, np.int64)
        others.append(Lumens(a3, b3, np.full(len(a3), widest), nobody, nobody, gap))
    tips = _tip_ties(q, drawn, walls, own, own_cap, others, along, net, widest, nx_, ny_, nz_, free_point, point_debt, tie_root_made, disc, edge)
    stats["tips"] = tips["stats"]
    ux_, uy_, uz_, u_owner, _ = straight(net.x[tips["root"]], net.y[tips["root"]], net.z[tips["root"]], nx_[tips["place"]], ny_[tips["place"]], nz_[tips["place"]], True)
    off_u = len(all_x)
    all_x, all_y, all_z = np.r_[all_x, ux_], np.r_[all_y, uy_], np.r_[all_z, uz_]
    ua, ub, uv, ui = chain_pieces(NET + tips["root"], tips["place"], u_owner, off_u)
    n_u = len(ua)

    # ---- what is made: the pieces on ears, the links and ties that hang on them, the ties of the tips (never a piece left standing)
    mine = keep & (what != STANDING)
    fa_code, fb_code = np.r_[ea[mine], ua], np.r_[eb[mine], ub]
    what_f = np.r_[what[mine], np.full(n_u, TIP_TIE)]
    # the name of every piece (for the lumen of its vessel): sheet, lattice cell, point, what it is, its number along a join, link or tie
    src_all = np.r_[cap_a, join_a[jv], link_from[lv], head["place"][tv], np.zeros(n_s, np.int64)]
    sub_all = np.r_[np.zeros(n_c, np.int64), ji, li, ti, np.zeros(n_s, np.int64)]
    kind_all = np.r_[np.zeros(n_c + n_j + n_l, np.int64), head["kind"][tv], np.zeros(n_s, np.int64)]
    src_node = np.r_[src_all[mine], tips["place"][uv]]
    sub = np.r_[sub_all[mine], ui]
    tie_kind = np.r_[kind_all[mine], tips["kind"][uv]]
    piece_name = H.hash_u64(key, H.STREAMS["rpc_lumen"], cap["sheet"][n_cap[src_node]], cap["ci"][n_cap[src_node]], cap["cj"][n_cap[src_node]], n_h[src_node], what_f, sub)
    sheet_piece = cap["sheet"][n_cap[src_node]]
    (fax, fay), (fbx, fby) = place_of(fa_code), place_of(fb_code)
    seg_f = np.hypot(fax - fbx, fay - fby)
    fmx, fmy = 0.5 * (fax + fbx), 0.5 * (fay + fby)
    in_save, head_f = in_saved(fmx, fmy), on_the_head(fmx, fmy)

    # ---- the check (no rule: nothing is taken out by it): by the rule of the prototype's removal, with no bound, is every
    # piece that was made on a way from a drawn artery to a drawn vein? And which pieces left standing by the other beds are now?
    if q["check_ways"]:
        left_a, left_b, _ = left_standing(net)
        (qx, qy), (rx, ry) = place_of(NET + left_a), place_of(NET + left_b)
        stats["check_of_ways"] = _check_ways(fa_code, fb_code, what_f, seg_f, in_save, NET + left_a, NET + left_b, np.hypot(qx - rx, qy - ry),
                                             in_saved(0.5 * (qx + rx), 0.5 * (qy + ry)), tree_nodes, kind_of_drawn, on_a_way)

    # ---- the vessels between junctions, their lumens (one hashed number per vessel: the least name of its pieces)
    codes_f, inverse_f = np.unique(np.r_[fa_code, fb_code], return_inverse=True)
    fa_, fb_ = inverse_f[: len(fa_code)], inverse_f[len(fa_code) :]
    total = len(codes_f)
    degree = np.bincount(np.r_[fa_, fb_], minlength=total)
    hold = (degree != 2) | (codes_f >= NET)
    chain, n_chain, _, _, _ = SP.chains(total, fa_, fb_, hold)
    chain_name = np.full(n_chain, np.iinfo(np.uint64).max, np.uint64)
    np.minimum.at(chain_name, chain, piece_name)
    z = H.normal(H.mix(chain_name))[chain]
    is_tie = what_f >= TIE
    radius = 0.5 * lumen * np.clip(np.exp(q["lumen_sd"] * z), 0.62, 1.45)
    radius = np.where(is_tie, 0.5 * lumen * np.where(tie_kind == ARTERY, p["a1"], p["v1"]) * np.exp(0.10 * z), radius)  # (specification 5.3: a tie has the lumen of an arm of a pathway; the first rebuild took a2 for the arterial ones)
    kind = np.where(is_tie, tie_kind, CAPILLARY)
    bed = np.where(what_f <= JOIN, NFL_BED, CONNECTING)
    role = np.where(what_f <= JOIN, RPC, np.where(what_f == TO_BED1, LINK, np.where(tie_kind == ARTERY, A1, V1)))

    # ---- into the graph of the field (a point of this bed is written where it stands: it takes none of the waviness)
    local = codes_f < NET
    new_local = codes_f[local]
    number = np.where(local, 0, codes_f - NET)
    number[local] = net.count + np.arange(len(new_local))
    net.x = np.r_[net.x, all_x[new_local]]
    net.y = np.r_[net.y, all_y[new_local]]
    net.z = np.r_[net.z, all_z[new_local]]
    net.warp = np.r_[net.warp, np.zeros(len(new_local))]
    net.count += len(new_local)
    fa, fb = number[fa_], number[fb_]
    # blood runs from an arterial tie into the bed and out of it through a venous one (the direction of a piece is a label only)
    flip = is_tie & (tie_kind == VEIN)
    fa, fb = np.where(flip, fb, fa), np.where(flip, fa, fb)
    # ``before`` names the piece's own first node: assemble.courses then writes a piece that it has to cut in two (the last
    # piece of a link, whose far node takes the waviness of the tissue) on its straight line, without a bow
    add = dict(a=fa, b=fb, radius=radius, kind=kind, bed=bed, role=role, unit=np.full(len(fa), -1), before=fa, after=np.full(len(fa), -1),
               side=np.zeros(len(fa)), strand=net.strands + chain)
    net.links = {k: np.r_[v, np.asarray(add[k]).astype(v.dtype)] for k, v in net.links.items()}
    net.strands += n_chain
    if getattr(net, "left_on_no_way", None) is not None:
        net.left_on_no_way = np.r_[net.left_on_no_way, np.zeros(len(fa), bool)]
    by_what = {name: float(seg_f[in_save & (what_f == w_)].sum()) for name, w_ in (("capillaries", 0), ("joins", JOIN), ("links", TO_BED1), ("ties", TIE), ("ties_of_tips", TIP_TIE))}
    stats["made"] = dict(
        nodes=int(len(new_local)), pieces=int(len(fa)), vessels_between_junctions=int(n_chain), length_in_what_is_saved_mm=by_what,
        by_sheet_in_what_is_saved_mm={str(s): float(seg_f[in_save & (what_f <= JOIN) & (sheet_piece == s)].sum()) for s in range(3)},
    )
    stages["capillaries_on_ears_mm"] = round(by_what["capillaries"], 2)
    stages["joins_on_ears_mm"] = round(by_what["joins"], 2)
    stages["bed_made_over_asked"] = round((by_what["capillaries"] + by_what["joins"]) / max(asked, 1e-9), 3)
    # how much of the ties lies outside the lumen of the drawn vessel they hang on (a tie leaves from the axis of that lumen)
    is_root = fa_code >= NET
    outside = np.ones(len(fa_code), bool)
    if (is_tie & is_root).any():
        root_of_chain = np.full(n_chain, -1, np.int64)
        root_of_chain[chain[is_tie & is_root]] = (fa_code - NET)[is_tie & is_root]
        root_radius = np.zeros(max(tree_nodes, 1))
        np.maximum.at(root_radius, drawn["a"], drawn["radius"])
        np.maximum.at(root_radius, drawn["b"], drawn["radius"])
        r_ = root_of_chain[chain]
        outside = ~(is_tie & (r_ >= 0) & (np.hypot(fmx - net.x[np.maximum(r_, 0)], fmy - net.y[np.maximum(r_, 0)]) < root_radius[np.maximum(r_, 0)]))
    head_stages.update(capillaries_on_ears_mm=round(float(seg_f[head_f & (what_f == 0)].sum()), 2), joins_on_ears_mm=round(float(seg_f[head_f & (what_f == JOIN)].sum()), 2),
                       ties_mm=round(float(seg_f[head_f & (what_f >= TIE)].sum()), 2), ties_outside_the_lumen_they_hang_on_mm=round(float(seg_f[head_f & is_tie & outside].sum()), 2))
    stats["nerve_head"]["length_step_by_step"] = head_stages
    stats["walls"] = dict(asked_in_space=bool(walls.in_space), pieces_of_capillaries_and_joins_stopped_by_the_test_in_space_alone=int(walls.stopped_in_space_alone))
    stats["seconds"] = round(time.time() - start, 2)
    stats["processor_seconds"] = round(time.process_time() - cpu, 2)
    return stats


def _own_lumens(nx_: np.ndarray, ny_: np.ndarray, nz_: np.ndarray, cap_a: np.ndarray, cap_b: np.ndarray, join_a: np.ndarray, join_b: np.ndarray, radius: float, gap: float) -> Lumens:
    """The capillaries and joins of this bed as lumens (nodes named by the number of the capillary point; a join by its two ends)."""
    a3 = np.column_stack([nx_[cap_a], ny_[cap_a], nz_[cap_a]])
    b3 = np.column_stack([nx_[cap_b], ny_[cap_b], nz_[cap_b]])
    node_a, node_b = cap_a, cap_b
    if len(join_a):
        ja3, jb3, v = pieces_of(nx_[join_a], ny_[join_a], nz_[join_a], nx_[join_b], ny_[join_b], nz_[join_b])
        a3, b3 = np.vstack([a3, ja3]), np.vstack([b3, jb3])
        node_a, node_b = np.r_[node_a, join_a[v]], np.r_[node_b, join_b[v]]
    return Lumens(a3, b3, np.full(len(a3), radius), node_a, node_b, gap)


def _neighbours(net: Any, nodes: np.ndarray) -> np.ndarray:
    """(n, 2): the nodes next to each of ``nodes`` along the pieces of the graph (the two with the lowest numbers; -1 where
    there is none). A node on which a link may land has exactly two."""
    links = net.links
    out = np.full((len(nodes), 2), -1, np.int64)
    if len(nodes) == 0:
        return out
    uniq, inverse = np.unique(nodes, return_inverse=True)
    ends, others = np.r_[links["a"], links["b"]], np.r_[links["b"], links["a"]]
    hit = np.flatnonzero(np.isin(ends, uniq))
    pos, oth = np.searchsorted(uniq, ends[hit]), others[hit]
    order = np.lexsort((oth, pos))
    pos, oth = pos[order], oth[order]
    first = np.r_[True, pos[1:] != pos[:-1]] if len(pos) else np.zeros(0, bool)
    rank = np.arange(len(pos)) - np.maximum.accumulate(np.where(first, np.arange(len(pos)), 0))
    nb = np.full((len(uniq), 2), -1, np.int64)
    sel = rank < 2
    nb[pos[sel], rank[sel]] = oth[sel]
    return nb[inverse]


def _no_blood_small(n: int, a: np.ndarray, b: np.ndarray, cand: np.ndarray, x: np.ndarray, y: np.ndarray, reach: float) -> tuple[np.ndarray, dict[str, Any]]:
    """wire._no_blood on a graph whose nodes 0 and 1 stand for all drawn arteries and all drawn veins: the same
    blocks, the same branches, the same bound. (wire._no_blood itself joins a source and a sink to every drawn node by
    its type; here that is done by the caller, and the tie between the two is added below.)"""
    import networkx as nx

    keep = np.ones(len(a), bool)
    special = np.zeros(n, bool)
    special[:2] = True
    chain, count, _, end_a, end_b = SP.chains(n, a, b, special)
    lo_x, hi_x, lo_y, hi_y = np.full(count, np.inf), np.full(count, -np.inf), np.full(count, np.inf), np.full(count, -np.inf)
    for ends in (a, b):
        px, py = x[ends], y[ends]
        real = np.isfinite(px)
        np.minimum.at(lo_x, chain[real], px[real])
        np.maximum.at(hi_x, chain[real], px[real])
        np.minimum.at(lo_y, chain[real], py[real])
        np.maximum.at(hi_y, chain[real], py[real])
    whole = (end_a >= 0) & (end_b >= 0)
    plain = np.flatnonzero(whole & (end_a != end_b))
    graph = nx.Graph()
    lo, hi = np.minimum(end_a[plain], end_b[plain]), np.maximum(end_a[plain], end_b[plain])
    graph.add_edges_from(zip(lo.tolist(), hi.tolist()))
    graph.add_edge(0, 1)
    blocks = [list(edges) for edges in nx.biconnected_component_edges(graph)]
    block_of_pair: dict[tuple[int, int], int] = {}
    root = -1
    for k, edges in enumerate(blocks):
        for u, v in edges:
            block_of_pair[(u, v) if u < v else (v, u)] = k
            if (u == 0 and v == 1) or (u == 1 and v == 0):
                root = k
    chain_block = np.full(count, -1, np.int64)
    chain_block[plain] = np.fromiter((block_of_pair[pair] for pair in zip(lo.tolist(), hi.tolist())), np.int64, len(plain))
    m = len(blocks)
    box = np.column_stack([np.full(m, np.inf), np.full(m, -np.inf), np.full(m, np.inf), np.full(m, -np.inf)])
    in_block = np.flatnonzero(chain_block >= 0)
    np.minimum.at(box[:, 0], chain_block[in_block], lo_x[in_block])
    np.maximum.at(box[:, 1], chain_block[in_block], hi_x[in_block])
    np.minimum.at(box[:, 2], chain_block[in_block], lo_y[in_block])
    np.maximum.at(box[:, 3], chain_block[in_block], hi_y[in_block])
    blocks_at: dict[int, list[int]] = {}
    nodes_of: list[set[int]] = []
    for k, edges in enumerate(blocks):
        members = {u for u, _ in edges} | {v for _, v in edges}
        nodes_of.append(members)
        for u in members:
            blocks_at.setdefault(u, []).append(k)
    parent = np.full(m, -2, np.int64)
    order = []
    if root >= 0:
        parent[root] = -1
        order.append(root)
        at = 0
        while at < len(order):
            k = order[at]
            at += 1
            for u in nodes_of[k]:
                found = blocks_at[u]
                if len(found) > 1:
                    for other in found:
                        if parent[other] == -2:
                            parent[other] = k
                            order.append(other)
    branch = box.copy()
    for k in reversed(order):
        up = parent[k]
        if up >= 0:
            branch[up, 0], branch[up, 1] = min(branch[up, 0], branch[k, 0]), max(branch[up, 1], branch[k, 1])
            branch[up, 2], branch[up, 3] = min(branch[up, 2], branch[k, 2]), max(branch[up, 3], branch[k, 3])
    island = np.flatnonzero(parent == -2)
    if len(island):
        label = {}
        for part_no, part in enumerate(nx.connected_components(graph)):
            if 0 in part:
                continue
            for u in part:
                label[u] = part_no
        part_of = np.array([label[next(iter(nodes_of[k]))] for k in island], np.int64)
        for part_no in np.unique(part_of):
            members = island[part_of == part_no]
            branch[members, 0], branch[members, 1] = box[members, 0].min(), box[members, 1].max()
            branch[members, 2], branch[members, 3] = box[members, 2].min(), box[members, 3].max()
    with np.errstate(invalid="ignore"):
        across_block = np.hypot(branch[:, 1] - branch[:, 0], branch[:, 3] - branch[:, 2])
    across_block = np.where(np.isfinite(across_block), across_block, 0.0)
    with np.errstate(invalid="ignore"):
        across = np.hypot(hi_x - lo_x, hi_y - lo_y)
    across = np.where(np.isfinite(across), across, 0.0)
    in_tie = np.zeros(count, bool)
    across[in_block] = across_block[chain_block[in_block]]
    in_tie[in_block] = chain_block[in_block] == root
    goes = ~in_tie & (across <= reach)
    dead = goes[chain] & cand & keep
    left = (~in_tie & ~goes)[chain] & cand
    taken = np.unique(chain[dead])
    return dead, dict(vessels_taken_out=int(len(taken)), widest_branch_taken_out_mm=float(across[taken].max()) if len(taken) else 0.0, left=left)


def _links(q: dict[str, Any], key: np.uint64, net: Any, standing: dict[str, Any], usable: np.ndarray, bed1_tree: cKDTree | None, walls: Walls, own: Lumens,
           own_cap: Lumens, along: Any, widest: float, gap: float, nx_: np.ndarray, ny_: np.ndarray, nz_: np.ndarray, lp: np.ndarray, part_n: np.ndarray,
           cap: dict[str, np.ndarray], n_cap: np.ndarray, ties: Lumens | None = None) -> tuple[np.ndarray, np.ndarray, dict[str, Any]]:
    """Item 7, off the nerve head: for every link point ``lp`` (in the order of the names) a link to a node of the superficial bed
    that may take one, within ``link_reach`` in the plane.

    1. THE LANDING. Of the ``link_tries`` nearest usable nodes within ``link_reach`` (distance to 1 nm; of two equal ones the node
       with the smaller x, then y) the point takes the first to which the straight way is clear: it passes no drawn lumen
       (in space), no lumen of the superficial bed or of a vessel between beds, no capillary of this bed and no tie. This
       search reads NO JOIN and no other link, so what a point finds does not hang on the joins or links about another point.
       (With ``link_sides``, a switch that was measured and is off: among the clear ones the node whose lean lies farthest
       to the side that the point wants, the points of a part wanting the two sides in turn.)
    2. TWO LINKS THAT TOUCH (their axes nearer than two widest capillary lumens and the clearance, a shared landing among
       them): the later by name is not made. One step: the links of step 1 are all held against each other at once, and a
       link that goes does not bring another back.
    3. A LINK THROUGH A JOIN of the bed is not made (``link_reads_joins``).
    (``link_ground``, a switch that was tried and is off: a point may land only where no other link point is nearly as near.)
    Returns the points, their landings (numbers among the usable nodes) and the record."""
    bx, by, bz, bid, blean = (standing[k][usable] for k in ("x", "y", "z", "id", "lean"))
    none = np.zeros(0, np.int64)
    linked: dict[str, Any] = dict(points=int(len(lp)), no_edge_in_reach=0, no_edge_on_its_own_ground=0, every_edge_behind_a_lumen=0, links_that_touch_another=0, through_a_join_not_made=0)
    if len(lp) == 0 or len(usable) == 0 or bed1_tree is None:
        linked["no_edge_in_reach"] = int(len(lp))
        linked["links_laid_before_the_ears"] = 0
        return none, none, linked
    here = np.column_stack([nx_[lp], ny_[lp]])
    k = min(int(q["link_tries"]), len(usable))
    dist, idx = bed1_tree.query(here, k=k, distance_upper_bound=q["link_reach"] * (1 + 1e-12))
    dist, idx = dist.reshape(len(lp), -1), idx.reshape(len(lp), -1)
    found = np.isfinite(dist)
    linked["no_edge_in_reach"] = int((~found.any(axis=1)).sum())
    safe = np.where(found, idx, 0)
    if q["link_ground"]:
        apart = 2 * widest + gap
        d2, i2 = cKDTree(here).query(np.column_stack([bx[safe].ravel(), by[safe].ravel()]), k=2)
        d2, i2 = d2.reshape(-1, 2), i2.reshape(-1, 2)
        mine = (i2[:, 0] == np.repeat(np.arange(len(lp)), safe.shape[1])) & (d2[:, 1] >= d2[:, 0] + apart)
        on_ground = found & mine.reshape(safe.shape)
        linked["no_edge_on_its_own_ground"] = int((found.any(axis=1) & ~on_ground.any(axis=1)).sum())
        found = on_ground
    # in the order of distance (to 1 nm), of two equal ones the landing with the smaller coordinates
    near_first = np.where(found, np.round(dist, 6), np.inf)
    if q["link_sides"]:
        # the link points of a part want the two sides of the superficial bed in turn: the first by a hash of the capillary
        pn = part_n[lp]
        rank = np.arange(len(lp)) - np.maximum.accumulate(np.where(np.r_[True, pn[1:] != pn[:-1]], np.arange(len(lp)), 0))
        turn = (H.hash01(key, H.STREAMS["rpc_side"], cap["sheet"], cap["ci"], cap["cj"]) < 0.5)[n_cap[lp]]
        want = np.where((rank % 2 == 0) == turn, 1.0, -1.0)  # +1: towards the arterioles (the largest lean), -1: towards the venules
        lean_first = np.where(found, -want[:, None] * np.round(blean[safe], 6), np.inf)
        order_k = np.lexsort((by[safe], bx[safe], near_first, lean_first), axis=1)
    else:
        order_k = np.lexsort((by[safe], bx[safe], near_first), axis=1)
    rows_ = np.arange(len(lp))[:, None]
    found, safe = found[rows_, order_k], safe[rows_, order_k]
    # A link is steep: the lumens in its way are asked piece by piece in space (drawn vessels; the superficial bed and the
    # vessels between beds; the capillaries of this bed; its ties). The pieces that meet the link at its two ends do not count,
    # and those next to them only when the link crosses them en face at one depth (Lumens.hit).
    first_clear = np.full(len(lp), -1, np.int64)
    for c_ in range(found.shape[1]):
        r_ = np.flatnonzero((first_clear < 0) & found[:, c_])
        if len(r_) == 0:
            break
        node, land = lp[r_], safe[r_, c_]
        a3, b3, v = pieces_of(nx_[node], ny_[node], nz_[node], bx[land], by[land], bz[land])
        bad = walls.hit3(a3, b3)
        bad |= standing["lumens"].hit(a3, b3, widest, bid[land][v][:, None], _neighbours(net, bid[land])[v])
        beside = np.column_stack([along(node, -1), along(node, 1)])[v]
        bad |= own_cap.hit(a3, b3, widest, node[v][:, None], beside)
        if ties is not None:
            bad |= ties.hit(a3, b3, widest, np.full((len(a3), 1), -1, np.int64))
        blocked = np.bincount(v, bad, minlength=len(node)) > 0
        first_clear[r_[~blocked]] = c_
    any_clear = first_clear >= 0
    linked["every_edge_behind_a_lumen"] = int((found.any(axis=1) & ~any_clear).sum())
    link_from = lp[any_clear]
    link_to = safe[np.arange(len(lp)), np.maximum(first_clear, 0)][any_clear]  # index into the usable nodes of the superficial bed
    if len(link_from) > 1:
        a3, b3, v = pieces_of(nx_[link_from], ny_[link_from], nz_[link_from], bx[link_to], by[link_to], bz[link_to])
        pairs = cKDTree(0.5 * (a3 + b3)).query_pairs(2 * widest + gap + PIECE + 1e-9, output_type="ndarray")
        if len(pairs):
            i, j = pairs[:, 0], pairs[:, 1]
            other = v[i] != v[j]
            i, j = i[other], j[other]
            touch = seg_seg(a3[i], b3[i], a3[j], b3[j])[0] < 2 * widest + gap
            later = np.unique(np.maximum(v[i[touch]], v[j[touch]]))
            linked["links_that_touch_another"] = int(len(later))
            if not q["link_ground"]:
                # (without the grounds: the one step of the first try) of two links that touch the later by name is not made
                keep_l = np.ones(len(link_from), bool)
                keep_l[later] = False
                link_from, link_to = link_from[keep_l], link_to[keep_l]
    if q["link_reads_joins"] and len(link_from):
        # a link that would pass the lumen of a join of the bed is not made (the search above reads no join, so that what one
        # link point finds does not hang on the joins about another)
        a3, b3, v = pieces_of(nx_[link_from], ny_[link_from], nz_[link_from], bx[link_to], by[link_to], bz[link_to])
        beside = np.column_stack([along(link_from, -1), along(link_from, 1)])[v]
        through = np.bincount(v, own.hit(a3, b3, widest, link_from[v][:, None], beside), minlength=len(link_from)) > 0
        linked["through_a_join_not_made"] = int(through.sum())
        link_from, link_to = link_from[~through], link_to[~through]
    linked["links_laid_before_the_ears"] = int(len(link_from))
    return link_from, link_to, linked


def _drawn_ends(drawn: dict[str, np.ndarray], net: Any, keep: np.ndarray) -> dict[str, np.ndarray]:
    """The ends of the drawn pieces ``keep`` (a choice among all ends, the a ends first), one row per node: the node, its place,
    artery or vein, the radius of the lumen, and whether it is a tip at which no vessel that is not drawn stands."""
    node = np.r_[drawn["a"], drawn["b"]]
    cols = dict(x=np.r_[drawn["ax"], drawn["bx"]], y=np.r_[drawn["ay"], drawn["by"]], z=np.r_[drawn["az"], drawn["bz"]], kind=np.r_[drawn["kind"], drawn["kind"]],
                tip=np.r_[drawn["tip_a"], drawn["tip_b"]], radius=np.r_[drawn["radius"], drawn["radius"]])
    _, first = np.unique(node[keep], return_index=True)
    sel = np.flatnonzero(keep)[first]
    out = {k: v[sel] for k, v in cols.items()}
    out["node"] = node[sel]
    links = net.links
    other = links["role"] != TREE
    touched = np.zeros(net.count, bool)
    touched[links["a"][other]] = True
    touched[links["b"][other]] = True
    out["free_tip"] = out["tip"] & ~touched[out["node"]]
    return out


def _clear_tie(ends: dict[str, np.ndarray], e: np.ndarray, node: np.ndarray, walls: Walls, own: Lumens, along: Any, widest: float,
               nx_: np.ndarray, ny_: np.ndarray, nz_: np.ndarray, others: list[Lumens] | None = None) -> np.ndarray:
    """Whether the straight tie from the end ``e`` of a drawn piece to the point ``node`` of the bed passes no other drawn lumen
    and none of the lumens ``own`` of the bed (nor of ``others``). The tie leaves from the axis of its own vessel: the pieces
    of that vessel whose middle lies within 1.5 lumen radii + 20 um of the place where it hangs do not count."""
    if len(e) == 0:
        return np.zeros(0, bool)
    a3, b3, v = pieces_of(ends["x"][e], ends["y"][e], ends["z"][e], nx_[node], ny_[node], nz_[node], True)
    root = np.column_stack([ends["x"][e], ends["y"][e], ends["z"][e]])
    bad = walls.hit3(a3, b3, own=(root[v], (1.5 * ends["radius"][e] + 0.02)[v], ends["kind"][e][v]))
    bad |= own.hit(a3, b3, widest, node[v][:, None], np.column_stack([along(node, -1), along(node, 1)])[v])
    for lumens in others or ():
        bad |= lumens.hit(a3, b3, TIE_WIDEST * widest, np.full((len(a3), 1), -1, np.int64))
    return np.bincount(v, bad, minlength=len(e)) == 0


def _head_ties(q: dict[str, Any], model: Model, drawn: dict[str, np.ndarray], walls: Walls, own_cap: Lumens, along: Any, net: Any, widest: float,
               nx_: np.ndarray, ny_: np.ndarray, nz_: np.ndarray, part_n: np.ndarray, part_lo: np.ndarray, part_hi: np.ndarray, head_pt: np.ndarray,
               box: tuple[float, float, float, float], others: list[Lumens] | None = None) -> dict[str, Any]:
    """Item 7, on the nerve head (within ``disc_edge`` disc radii of the centre of the disc, where no other bed is): THE PLACES OF
    THE BED ARE THE TWO ENDS OF THE STRETCH OF EVERY PART OF A CAPILLARY THAT LIES ON THE HEAD: its first and its last point on
    the head (an end of the part, or the last point before the part leaves the head). The one nearer to the centre of the disc
    is the feeding place and wants an artery, the other the draining place and wants a vein; a stretch of one point has one
    place, which wants an artery. (The two places are a PAIR only when they lie at most ``tie_pair`` apart; a place without a
    pair is the inner one when its part runs from it away from the centre of the disc.) For a place and a kind, the root of the tie is the nearest end of a drawn piece of that
    kind, on the head or at most ``tie_root_beyond`` outside it, within ``tie_reach`` whose straight way is clear (among the ``tie_tries`` nearest, in the order of distance, then of
    x, then of y). The two places of a stretch take one feeding and one draining tie: the kinds they want, or the kinds
    the other way round if that makes the two ties shorter together (or is the only way); where neither way can be made,
    and for a stretch of one place, a place takes the nearer of the two roots it finds, the kind it wants if they are equal.
    "Clear" is: the way passes no other drawn lumen, no capillary of the bed and no vessel of the superficial bed or between
    beds. (A join that a tie would pass is not made:
    ``lay``.) Returns for every tie the node of the drawn vessel it hangs on (``root``), the point of the bed it ends on
    (``place``) and artery or vein (``kind``). Nothing here reads another bed, and no tie depends on another tie."""
    eye = model.eye
    disc, edge, reach = model.disc, q["disc_edge"] * eye["disc_radius"], q["tie_reach"]
    none = np.zeros(0, np.int64)
    empty = dict(root=none, place=none, kind=none, stats=dict(places_on_the_head=0, ties=0))
    if len(part_lo) == 0 or not (box[0] <= disc[0] + edge and box[2] >= disc[0] - edge and box[1] <= disc[1] + edge and box[3] >= disc[1] - edge):
        return empty
    on = np.flatnonzero(head_pt)
    if len(on) == 0:
        return empty
    # the stretch of every part that lies on the head: its first and its last point there, in the order of the parts
    _, first = np.unique(part_n[on], return_index=True)
    _, last = np.unique(part_n[on][::-1], return_index=True)
    lo, hi = on[first], on[len(on) - 1 - last]
    two = lo != hi
    # the two places of a stretch are a pair when they lie at most ``tie_pair`` apart in the plane: then the one nearer to the
    # centre of the disc is the inner one. A place without a pair is inner when its part runs from it away from the centre
    # (the next point of the part is no nearer to the centre), and a stretch of one point is inner: read at the place alone.
    def from_centre(point: np.ndarray) -> np.ndarray:
        return np.hypot(nx_[point] - disc[0], ny_[point] - disc[1])

    pair = two & (np.hypot(nx_[lo] - nx_[hi], ny_[lo] - ny_[hi]) <= q["tie_pair"])
    lo_inner = np.where(pair, from_centre(lo) <= from_centre(hi), ~two | (from_centre(np.minimum(lo + 1, len(nx_) - 1)) >= from_centre(lo)))
    hi_inner = np.where(pair, from_centre(lo) > from_centre(hi), from_centre(np.maximum(hi - 1, 0)) > from_centre(hi))
    place = np.r_[lo, hi[two]]
    inner = np.r_[lo_inner, hi_inner[two]]
    partner = np.r_[np.where(pair, len(lo) + np.cumsum(two) - 1, -1), np.where(pair[two], np.flatnonzero(two), -1)]  # where the other place of the pair stands among the places
    end_of_part = np.r_[np.isin(lo, part_lo) | np.isin(lo, part_hi), (np.isin(hi, part_lo) | np.isin(hi, part_hi))[two]]
    # (the root of a tie lies on the head or at most ``tie_root_beyond`` outside it; a tie is not laid through a vessel of
    # the superficial bed or between beds, and no link is laid through a tie)
    ends = _drawn_ends(drawn, net, np.hypot(np.r_[drawn["ax"], drawn["bx"]] - disc[0], np.r_[drawn["ay"], drawn["by"]] - disc[1]) <= edge + q["tie_root_beyond"])
    here = np.column_stack([nx_[place], ny_[place]])

    def first_clear(vessel: int) -> np.ndarray:
        """For every end on the head: the first end of a drawn piece of the kind ``vessel`` whose way is clear (-1: none)."""
        out = np.full(len(place), -1, np.int64)
        of_kind = np.flatnonzero(ends["kind"] == vessel)
        if len(of_kind) == 0:
            return out
        k = min(int(q["tie_tries"]), len(of_kind))
        d, idx = cKDTree(np.column_stack([ends["x"][of_kind], ends["y"][of_kind]])).query(here, k=k, distance_upper_bound=reach * (1 + 1e-12))
        d, idx = d.reshape(len(place), -1), idx.reshape(len(place), -1)
        found = np.isfinite(d)
        cand = of_kind[np.where(found, idx, 0)]
        order = np.lexsort((ends["y"][cand], ends["x"][cand], np.where(found, np.round(d, 6), np.inf)), axis=1)
        rows_ = np.arange(len(place))[:, None]
        found, cand = found[rows_, order], cand[rows_, order]
        for c in range(found.shape[1]):
            r = np.flatnonzero((out < 0) & found[:, c])
            if len(r) == 0:
                break
            way = _clear_tie(ends, cand[r, c], place[r], walls, own_cap, along, widest, nx_, ny_, nz_, others)
            out[r[way]] = cand[r[way], c]
        return out

    root_a, root_v = first_clear(ARTERY), first_clear(VEIN)

    def far(root: np.ndarray) -> np.ndarray:
        """How far the root lies from its place in the plane, to 1 nm (no root: infinitely far)."""
        return np.where(root >= 0, np.round(np.hypot(ends["x"][np.maximum(root, 0)] - nx_[place], ends["y"][np.maximum(root, 0)] - ny_[place]), 6), np.inf)

    d_want, d_other = np.where(inner, far(root_a), far(root_v)), np.where(inner, far(root_v), far(root_a))
    paired = partner >= 0
    mate = np.maximum(partner, 0)
    # the two places of a stretch: one feeding and one draining tie, the way round that makes the two ties shorter together
    # (as wanted when the two ways are equal); where neither way can be made each place takes the nearer root it finds
    as_pair, other_pair = d_want + d_want[mate], d_other + d_other[mate]
    both_want = paired & np.isfinite(as_pair) & (as_pair <= other_pair)
    both_other = paired & np.isfinite(other_pair) & ~both_want
    alone = ~both_want & ~both_other
    # a place of a stretch whose other place lies beyond ``tie_pair`` takes the kind it wants where it finds one (so that the
    # stretch has a feeding and a draining tie whenever both are there); every other place alone takes the nearer root
    apart = np.r_[two & ~pair, (two & ~pair)[two]]
    as_wanted = both_want | (alone & np.isfinite(d_want) & (apart | (d_want <= d_other)))
    other_way = both_other | (alone & np.isfinite(d_other) & ~as_wanted)
    feeding = (as_wanted & inner) | (other_way & ~inner)
    root = np.where(as_wanted | other_way, np.where(feeding, root_a, root_v), -1)
    tied = root >= 0
    kind = np.where(feeding, ARTERY, VEIN)[tied]
    both = paired & tied & tied[mate]
    stats = dict(
        places_on_the_head=int(len(place)), of_these_ends_of_parts=int(end_of_part.sum()), parts_with_two_places=int(two.sum()), of_these_paired=int(paired.sum() // 2), ends_that_find_an_artery=int((root_a >= 0).sum()),
        ends_that_find_a_vein=int((root_v >= 0).sum()), ends_without_a_root=int((~tied).sum()), ties=int(tied.sum()), feeding=int((kind == ARTERY).sum()),
        ties_as_wanted=int((tied & as_wanted).sum()), ties_from_a_free_tip=int(ends["free_tip"][root[tied]].sum()),
        parts_on_the_head_with_a_feeding_and_a_draining_tie=int((both & (feeding != feeding[mate])).sum() // 2),
        parts_on_the_head_with_two_ties_of_one_kind=int((both & (feeding == feeding[mate])).sum() // 2),
        free_tips_within_reach_of_the_head=int(ends["free_tip"].sum()),
    )
    return dict(root=ends["node"][root[tied]], place=place[tied], kind=kind, stats=stats)


def _tip_ties(q: dict[str, Any], drawn: dict[str, np.ndarray], walls: Walls, own: Lumens, own_cap: Lumens, others: list[Lumens], along: Any, net: Any, widest: float, nx_: np.ndarray,
              ny_: np.ndarray, nz_: np.ndarray, free_point: np.ndarray, debt: np.ndarray, roots_used: np.ndarray, disc: np.ndarray, edge: float) -> dict[str, Any]:
    """A TIP OF A DRAWN VESSEL AT WHICH NOTHING STANDS (no vessel that is not drawn, no tie of this bed) takes the nearest free
    point of the bed that stands on an ear: within ``tie_reach`` in the plane, the first in the order of distance whose
    straight way passes no drawn lumen, no capillary of the bed, no vessel of the superficial bed or between beds, no link
    and no tie of a place, among the ``tip_tries`` nearest; a point that hangs on
    another bed (``debt`` >= 0) only if the distance and its debt are together at most ``ear`` (the tie then reads no
    farther than an ear does). The tie has the kind of the tip. A tie that would pass a join of the bed is not laid. Of two
    tips that take one point the one with the smaller coordinates keeps it and the other stays bare. ``tip_ties``: "all" tips
    of the built box, those on the nerve "head" only, or "none". Nothing depends on such a tie."""
    none = np.zeros(0, np.int64)
    ends = _drawn_ends(drawn, net, np.ones(2 * len(drawn["a"]), bool))
    bare = ends["free_tip"] & ~np.isin(ends["node"], roots_used)
    on_head = np.hypot(ends["x"] - disc[0], ends["y"] - disc[1]) <= edge
    stats: dict[str, Any] = dict(rule=q["tip_ties"], bare_tips_in_the_built_box=int(bare.sum()), of_these_on_the_nerve_head=int((bare & on_head).sum()))
    tips = np.flatnonzero(bare if q["tip_ties"] == "all" else bare & on_head if q["tip_ties"] == "head" else np.zeros(len(bare), bool))
    points = np.flatnonzero(free_point)
    root, place = np.full(len(tips), -1, np.int64), np.full(len(tips), -1, np.int64)
    if len(tips) and len(points):
        tips = tips[np.lexsort((np.round(ends["y"][tips], 6), np.round(ends["x"][tips], 6)))]
        k = min(int(q["tip_tries"]), len(points))
        d, idx = cKDTree(np.column_stack([nx_[points], ny_[points]])).query(np.column_stack([ends["x"][tips], ends["y"][tips]]), k=k, distance_upper_bound=q["tie_reach"] * (1 + 1e-12))
        d, idx = d.reshape(len(tips), -1), idx.reshape(len(tips), -1)
        found = np.isfinite(d)
        cand = points[np.where(found, idx, 0)]
        found &= (debt[cand] < 0) | (np.where(found, d, 0.0) + debt[cand] <= q["ear"] + 1e-9)
        order = np.lexsort((cand, np.where(found, np.round(d, 6), np.inf)), axis=1)  # by distance, then by the name of the point
        rows_ = np.arange(len(tips))[:, None]
        found, cand = found[rows_, order], cand[rows_, order]
        for c in range(found.shape[1]):
            r = np.flatnonzero((place < 0) & found[:, c])
            if len(r) == 0:
                break
            way = _clear_tie(ends, tips[r], cand[r, c], walls, own_cap, along, widest, nx_, ny_, nz_, others)
            place[r[way]] = cand[r[way], c]
        # a tie through a join of the bed is not laid; of two tips on one point the first (the tips stand in the order of their coordinates)
        got = np.flatnonzero(place >= 0)
        through_join = ~_clear_tie(ends, tips[got], place[got], walls, own, along, widest, nx_, ny_, nz_)
        stats["ties_not_laid_through_a_join"] = int(through_join.sum())
        place[got[through_join]] = -1
        taken = place >= 0
        _, first = np.unique(place[taken], return_index=True)
        keep = np.zeros(len(tips), bool)
        keep[np.flatnonzero(taken)[first]] = True
        stats["tips_that_lost_their_point_to_another_tip"] = int((taken & ~keep).sum())
        tips, place = tips[keep], place[keep]
    else:
        tips, place = none, none
    stats.update(tips_given_a_tie=int(len(tips)), tips_left_bare_in_the_built_box=int(bare.sum() - len(tips)),
                 left_bare_on_the_nerve_head=int((bare & on_head).sum() - on_head[tips].sum()) if len(tips) else int((bare & on_head).sum()))
    return dict(root=ends["node"][tips] if len(tips) else none, place=place, kind=ends["kind"][tips] if len(tips) else none, stats=stats)


def _ears(n: int, ea: np.ndarray, eb: np.ndarray, weight: np.ndarray, tie_length: np.ndarray, feet: np.ndarray, foot_kind: np.ndarray, foot_delta: np.ndarray,
          bound: float) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, dict[str, Any]]:
    """WHICH PIECES LIE ON AN EAR (the rule that takes the place of the removal and of the peel).

    The graph: ``n`` nodes, pieces ``ea``-``eb`` with a length ``weight`` (a piece of a capillary, a join or a link: its length
    in the plane; a piece of a tie or one that another bed left standing: a ten-thousandth of it; every piece a hashed length
    under a picometre more, so that no two ways have one length). ``tie_length``: for a piece of a tie the length in the
    plane of the whole tie, else 0. ``feet``: the nodes where the bed hangs on what stands, each with its kind (0: a node of
    another bed that lies on a way; ARTERY or VEIN: a node of a drawn vessel) and a number ``foot_delta`` under a picometre
    that is added to every way from it, so that no node is equally far from two feet.

    1. Every node within ``bound`` of a foot along the pieces belongs to the foot it is nearest to, and has one way back to
       it (the shortest). A foot STANDS. A foot of kind 0 HANGS ON ANOTHER BED; a foot on a drawn vessel does not.
    2. A piece whose two ends belong to two different feet is the MIDDLE OF AN EAR when, with x and y the first nodes that
       stand on the ways back from its two ends,
       a. x and y are not two arteries and not two veins (a node of an ear is neither);
       b. the way from x through the piece to y (ties counting next to nothing) and the larger of the witness lengths
          of x and y are together at most ``bound``: that sum is the witness length of the nodes of the ear;
       c. if x or y hangs on another bed: the same way with its ties at their full length, and the larger of the debts of
          those of x and y that hang on another bed, are together at most ``bound``; that sum is the debt of the nodes of
          the ear, and they hang on another bed. (A foot has the witness length 0 and the debt 0.)
       The ear is that way: every piece of it is on an ear, and every node of it stands from now on.
    3. Item 2 is said again until no piece is added. Where a node lies on several new ears of one saying it takes its
       numbers from one of them: an ear that hangs on no other bed first, then the least debt, then the least witness length.

    Why this is sound: the two ways back from the ends of a middle share no node (every node of a shortest way to a foot
    belongs to that foot), so an ear is a way without a repeated node between two different nodes that lie on a way from an
    artery to a vein (or are an artery and a vein, or one of the two and a node on a way): every piece of it lies on such a
    way. Why it has a reach: the witness length of a node is the length of bed within which everything lies that makes it
    stand, and its debt is the length in the plane within which every link lies that makes it stand; neither passes
    ``bound``. A part that stands by ties alone reads no other bed. The rule is a rule on sets and has no order.
    Returns for every piece whether it is on an ear; for every node whether it stands (a foot, or a node of an ear), whether
    it hangs on another bed and its debt; and counts."""
    m = len(ea)
    alive, stands = np.zeros(m, bool), np.zeros(n, bool)
    stats: dict[str, Any] = dict(bound_mm=float(bound), feet=int(len(feet)), middles_of_ears=0, said_again=0, longest_witness_mm=0.0, largest_debt_mm=0.0)
    if m == 0 or len(feet) == 0:
        return alive, stands, np.zeros(n, bool), np.zeros(n), stats
    source = n
    graph = csr_matrix((np.r_[weight, weight, foot_delta], (np.r_[ea, eb, np.full(len(feet), source)], np.r_[eb, ea, feet])), shape=(n + 1, n + 1))
    dist, before = dijkstra(graph, directed=True, indices=source, return_predecessors=True, limit=bound + 1e-6)
    dist, before = dist[:n], before[:n].astype(np.int64)
    reached = np.isfinite(dist)
    is_foot = np.zeros(n, bool)
    is_foot[feet] = True
    me = np.arange(n)
    parent = np.where(reached & ~is_foot, before, me)  # the node before it on its way back; a foot (and a node out of reach) is its own

    def first_that(mark: np.ndarray) -> np.ndarray:
        """For every node the first node on its way back (itself included) that is marked."""
        at = np.where(mark, me, parent)
        for _ in range(64):
            nxt = at[at]
            if np.array_equal(nxt, at):
                break
            at = nxt
        return at

    foot = first_that(is_foot)
    kind_at = np.zeros(n, np.int64)
    kind_at[feet] = foot_kind
    # the piece by which every node hangs on the node before it
    tree_edge = np.full(n, -1, np.int64)
    both = reached[ea] & reached[eb]
    down, up = both & (parent[eb] == ea) & ~is_foot[eb], both & (parent[ea] == eb) & ~is_foot[ea]
    tree_edge[eb[down]] = np.flatnonzero(down)
    tree_edge[ea[up]] = np.flatnonzero(up)
    # the tie through which the way back of a node reaches its foot: its length in the plane (0: the way passes no tie)
    by_tie = np.zeros(n)
    hung = tree_edge >= 0
    by_tie[hung] = tie_length[tree_edge[hung]]
    through = first_that((by_tie > 0) | is_foot)
    tie_way = np.where(is_foot[through], 0.0, by_tie[through])
    stands = is_foot.copy()
    witness, debt = np.zeros(n), np.zeros(n)
    hangs = is_foot & (kind_at == 0)  # the node stands by something that another bed holds
    cand = np.flatnonzero(both & (foot[ea] != foot[eb]))  # the pieces between two feet
    cu, cv, cw = ea[cand], eb[cand], weight[cand]
    middles = 0
    for said in range(1, 65):
        at = first_that(stands)
        x, y = at[cu], at[cv]
        one_kind = is_foot[x] & is_foot[y] & (kind_at[x] == kind_at[y]) & (kind_at[x] != 0)
        way = (dist[cu] - dist[x]) + cw + (dist[cv] - dist[y])
        with_ties = way + np.where(is_foot[x], tie_way[cu], 0.0) + np.where(is_foot[y], tie_way[cv], 0.0)
        on_bed = hangs[x] | hangs[y]
        wit = way + np.maximum(witness[x], witness[y])
        owe = np.where(on_bed, with_ties + np.maximum(np.where(hangs[x], debt[x], 0.0), np.where(hangs[y], debt[y], 0.0)), 0.0)
        new = np.flatnonzero(~alive[cand] & ~one_kind & (wit <= bound + 1e-9) & (owe <= bound + 1e-9))
        if len(new) == 0:
            break
        stats["said_again"] = said
        middles += len(new)
        alive[cand[new]] = True
        # one number that puts the new ears in the order of item 3 (no other bed, least debt, least witness length)
        order = np.lexsort((wit[new], owe[new], on_bed[new]))  # PROBE: the text of 1.10, item 3, strictly in that order
        new = new[order]
        rank = np.arange(len(new), dtype=float)
        need = np.full(n, np.inf)
        np.minimum.at(need, cu[new], rank)
        np.minimum.at(need, cv[new], rank)
        while True:  # down the ways to the first node that stands: the first of the ears that pass a node
            act = np.flatnonzero(np.isfinite(need) & ~stands)
            old = need[parent[act]].copy()
            np.minimum.at(need, parent[act], need[act])
            if np.array_equal(old, need[parent[act]]):
                break
        fresh = np.flatnonzero(np.isfinite(need) & ~stands)
        ear = new[np.minimum(np.searchsorted(rank, need[fresh]), len(new) - 1)]
        witness[fresh], debt[fresh], hangs[fresh] = wit[ear], owe[ear], on_bed[ear]
        alive[tree_edge[fresh]] = True
        stands[fresh] = True
    at = first_that(stands)
    stats.update(middles_of_ears=middles, longest_witness_mm=float(witness.max()), largest_debt_mm=float(debt.max()),
                 pieces_between_two_arteries_or_two_veins_at_the_end=int((~alive[cand] & is_foot[at[cu]] & is_foot[at[cv]] & (kind_at[at[cu]] == kind_at[at[cv]]) & (kind_at[at[cu]] != 0)).sum()))
    return alive, stands, hangs, debt, stats


def _check_ways(fa: np.ndarray, fb: np.ndarray, what: np.ndarray, seg: np.ndarray, saved: np.ndarray, sa: np.ndarray, sb: np.ndarray, s_len: np.ndarray,
                s_saved: np.ndarray, tree_nodes: int, kind_of_drawn: np.ndarray, on_a_way: np.ndarray) -> dict[str, Any]:
    """THE CHECK OF THE EARS, by another rule (no piece is made or taken out by it): the rule of the prototype's removal
    (wire._no_blood: the block of the graph that holds the tie between all arteries and all veins) with no bound, on the
    bed as it was made together with the pieces that the other beds left standing on no way. A node of a drawn artery or
    vein is that side; a node of the field on which a vessel on a way stands counts as joined to both sides. Counted: the
    pieces of the bed, of its links and of its ties that this rule finds on no way (the ears say: none), and the pieces
    left standing that are on a way now."""
    codes, inverse = np.unique(np.r_[fa, fb, sa, sb], return_inverse=True)
    m, ms = len(fa), len(sa)
    a, b = np.r_[inverse[:m], inverse[2 * m : 2 * m + ms]] + 2, np.r_[inverse[m : 2 * m], inverse[2 * m + ms :]] + 2
    outer = np.flatnonzero(codes >= NET)
    node = codes[outer] - NET
    is_drawn = node < tree_nodes
    kind = np.where(is_drawn, kind_of_drawn[np.minimum(node, len(kind_of_drawn) - 1)], 0)
    both = ~is_drawn & on_a_way[node]
    art = outer[(is_drawn & (kind == ARTERY)) | both] + 2
    ven = outer[(is_drawn & (kind == VEIN)) | both] + 2
    a_all = np.r_[a, np.zeros(len(art), np.int64), np.ones(len(ven), np.int64)]
    b_all = np.r_[b, art, ven]
    cand = np.r_[np.ones(len(a), bool), np.zeros(len(art) + len(ven), bool)]
    place = np.zeros(len(codes) + 2)
    dead, _ = _no_blood_small(len(codes) + 2, a_all, b_all, cand, place, place, np.inf)
    dead_mine, dead_standing = dead[:m], dead[m : m + ms]
    bed, anchor = what <= JOIN, what > JOIN
    return dict(
        rule="the block that holds the tie between arteries and veins, no bound (the prototype's wire._no_blood)",
        pieces_of_the_bed_on_no_way=int((dead_mine & bed).sum()), their_length_mm=float(seg[dead_mine & bed].sum()), of_these_in_what_is_saved=int((dead_mine & bed & saved).sum()),
        pieces_of_links_and_ties_on_no_way=int((dead_mine & anchor).sum()), of_these_in_what_is_saved_too=int((dead_mine & anchor & saved).sum()),
        pieces_left_standing_by_the_other_beds=int(ms), their_length_in_the_built_box_mm=float(s_len.sum()), in_what_is_saved_mm=float(s_len[s_saved].sum()),
        of_these_on_a_way_now_mm=float(s_len[~dead_standing].sum()), on_a_way_now_in_what_is_saved_mm=float(s_len[~dead_standing & s_saved].sum()),
        still_on_no_way_in_what_is_saved=dict(pieces=int((dead_standing & s_saved).sum()), mm=float(s_len[dead_standing & s_saved].sum())),
    )
