"""The bed of the nerve fibre layer (bed 0) by rule 3.6 of the capillary specification, version 2.

Round 3, third stage. ``lay`` puts the bed into the graph of a field after the three grown beds stand and the
prototype has taken out what lies on no way (wire.prune_dead) and tied the bare tips (wire.tie_bare_tips). The bed
reads three things and nothing else:

* the layer model and the traits of the eye (layers.py): thickness of the nerve fibre layer, the disc, the zone;
* the DRAWN VESSELS through an interface (``drawn_interface``): straight pieces, each with its two ends (x, y, depth,
  the node of the graph), the radius of its lumen, artery or vein, and for each end whether the vessel ends there
  (a tip). It never reads the node table, a flow, a twig, a unit or which rule made the pieces;
* the SUPERFICIAL BED as it stands (``standing_interface``): the nodes on its capillaries as they are written, each with
  its depth and whether a link may land on it (it lies on a capillary of the bed, at least a fifth of the length of
  its vessel from both junctions of that vessel, and the vessel is on a way).

Items of rule 3.6 (design.md says where the build departs from the text, and why):

1. starting places on a triangular lattice at absolute coordinates with a hashed jitter, kept by a hash against
   3 x target / (mean length x lattice density), sheet by sheet;
2. a hashed length, a gap across the fibres from the target at the place;
3. the clash rule in the frame of the fibre axis at the place of higher priority, three passes. It needs the layer
   model only, so it is computed on the built box padded by five clash distances and half a length: the thinning
   reads nothing of what a field builds;
4. tracing along the fibre axis in steps of 20 um, written as two pieces of 10 um; an end where the sheet is not
   present, and before the wall of a drawn vessel whose lumen holds the depth of the sheet;
5. depth by rule 2.2 with its two limits;
6. joins to the nearest point of another capillary of the same sheet, both neighbours reaching out;
7. links to the superficial bed at each end and every 0.30 mm; on the nerve head places and ties; what is on no way
   from a drawn artery to a drawn vein goes, by the prototype's rule with its bound (wire._no_blood).

Every choice is a hash of whole numbers that name something of the tissue (sheet, lattice cell, step along a
capillary); no generator with state is made here; where two things compete the one whose name comes first wins, and
nothing depends on the order of an array.
"""

from __future__ import annotations

import time
from typing import Any

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree

import hashing as H
import layers as L
import sprout as SP
import tissue as T
from beds import A1, ARTERY, CAPILLARY, CONNECTING, LINK, MESH, NFL_BED, RPC, STREAMS, SUPERFICIAL, TREE, V1, VEIN

SQRT3 = float(np.sqrt(3.0))
PIECE = 0.010  # mm: the longest piece of a capillary, a join, a link or a tie of this bed
JOIN, TO_BED1, TIE = 1, 2, 3  # what a piece that is not of a capillary belongs to (a name for hashes)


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


def standing_interface(net: Any, seed: int, p: dict[str, Any], keep: float, gap: float) -> dict[str, Any]:
    """THE SUPERFICIAL BED AND THE VESSELS BETWEEN BEDS AS THE BED READS THEM, when the prototype's own removal has run.

    ``id, x, y, z, ok``: the nodes that lie on a capillary of the superficial bed (two pieces of it meet there and
    nothing else), as they are written (assemble.courses displaces a node by the waviness of the tissue), with their
    depth, and ``ok``: a link may land here, because the node lies at least ``keep`` (a fifth) of the length of its
    vessel from both junctions of the vessel and the vessel is not one that the removal left standing on no way.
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
    empty = dict(id=np.zeros(0, np.int64), x=np.zeros(0), y=np.zeros(0), z=np.zeros(0), ok=np.zeros(0, bool), lumens=lumens)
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
    if left is not None:
        plain &= ~left[own]
    pieces_plain = np.bincount(np.r_[ea[plain], eb[plain]], minlength=n)
    on_capillary = (degree == 2) & (pieces_plain == 2)
    ok = on_capillary & (near >= keep * vessel - 1e-9)
    ids = np.flatnonzero(on_capillary)
    pos = np.searchsorted(nodes, ids)
    return dict(id=ids, x=wx[pos], y=wy[pos], z=net.z[ids], ok=ok[ids], lumens=lumens)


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


def lay(*, net: Any, seed: int, key: np.uint64, eye: dict[str, Any], p: dict[str, Any], box: tuple[float, float, float, float],
        save_box: tuple[float, float, float, float], tree_nodes: int, tip_node: np.ndarray) -> dict[str, Any]:
    """Lay the bed of the nerve fibre layer into ``net`` (after net.finish, wire.prune_dead and wire.tie_bare_tips).
    Returns the record of what was made and taken out (the description of the field carries it under growth.nfl)."""
    start, cpu = time.time(), time.process_time()
    q = p["nfl"]
    stats: dict[str, Any] = dict(rule="specification 3.6 (version 2), as built in round 3, third stage: design.md")
    model = Model(eye, q)
    lumen = 1e-3 * eye["lumen_um"]
    widest = 0.5 * lumen * 1.45  # the widest lumen a capillary can be given (the clip of its hashed number)
    gap = 1e-3 * q["depth_gap_um"]
    step, half_step = q["step"], 0.5 * q["step"]
    longest_half = 0.5 * q["length_range"][1]
    disc = model.disc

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

    def saved_length(pieces: np.ndarray) -> float:
        """Length (mm) of the capillary pieces ``pieces`` (m, width - 1) whose middle lies in what is saved."""
        r_, c_ = np.nonzero(pieces)
        mx_, my_ = 0.5 * (px[r_, c_] + px[r_, c_ + 1]), 0.5 * (py[r_, c_] + py[r_, c_ + 1])
        return float(half_step * ((mx_ >= save_box[0]) & (mx_ <= save_box[2]) & (my_ >= save_box[1]) & (my_ <= save_box[3])).sum())

    # what rule 2.2 asks for in what is saved (the target on a grid of 20 um), to hold beside what each step leaves
    gx_, gy_ = np.meshgrid(np.arange(save_box[0] + 0.01, save_box[2], 0.02), np.arange(save_box[1] + 0.01, save_box[3], 0.02))
    asked = float(model.target(gx_.ravel(), gy_.ravel())[1].sum() * 0.02 * 0.02)
    piece_sheet = sheet_ok[:, :-1] & sheet_ok[:, 1:]
    stages = dict(asked_by_rule_2_2_mm=round(asked, 2), capillaries_as_traced_where_the_sheet_is_mm=round(saved_length(piece_sheet), 2))

    # ... and before the wall of a drawn vessel whose lumen holds its depth (item 4), and (departure 2 of design.md) where it
    # would come nearer than the least gap to a capillary of its sheet with a higher priority
    drawn = drawn_interface(net, tip_node)
    walls = Walls(drawn, 1e-3 * q["wall_um"], widest, gap)
    rows, cols = np.nonzero(piece_sheet)
    p0, p1 = np.column_stack([px[rows, cols], py[rows, cols]]), np.column_stack([px[rows, cols + 1], py[rows, cols + 1]])
    at_wall = walls.hit(p0, p1, pz[rows, cols], pz[rows, cols + 1])
    exists = np.zeros((m, width - 1), bool)
    if q["at_a_wall"] == "end":
        # the text of item 4: the capillary ends at the first such place, and what lies beyond is not made. A capillary of
        # higher priority counts with its whole course in the sheet, whatever ends it, so that no end hangs on a third capillary.
        near_own = _near_a_higher_capillary(p0, p1, rows, cap["sheet"], cap["priority"], q["gap_limits"][0])
        free = np.zeros((m, width - 1), bool)
        free[rows, cols] = ~at_wall
        after_walls = free.copy()
        free[rows, cols] &= ~near_own
        for pieces in (after_walls, free):
            pieces[:, 2 * most :] = np.logical_and.accumulate(pieces[:, 2 * most :], axis=1)
            pieces[:, : 2 * most] = np.logical_and.accumulate(pieces[:, 2 * most - 1 :: -1], axis=1)[:, ::-1]
        exists = free
    else:
        # as built (departure 1): the capillary is interrupted there and goes on beyond the vessel
        after_walls = np.zeros((m, width - 1), bool)
        after_walls[rows, cols] = ~at_wall
        clear = np.flatnonzero(~at_wall)
        near_own = np.zeros(len(rows), bool)
        near_own[clear] = _near_a_higher_capillary(p0[clear], p1[clear], rows[clear], cap["sheet"], cap["priority"], q["gap_limits"][0])
        exists[rows, cols] = ~at_wall & ~near_own
    stages["capillaries_clear_of_drawn_walls_mm"] = round(saved_length(after_walls), 2)
    stages["capillaries_clear_of_a_capillary_of_higher_priority_too_mm"] = round(saved_length(exists), 2)
    # ... and (departure 3) off the nerve head a piece is made only where the superficial bed is within the reach of a link:
    # the bed hangs on bed 1 there and on nothing else, and a piece that no link can reach lies on no way
    standing = standing_interface(net, seed, p, q["link_keep"], gap)
    usable = np.flatnonzero(standing["ok"])
    bx, by, bz, bid = (standing[k][usable] for k in ("x", "y", "z", "id"))
    bed1_tree = cKDTree(np.column_stack([bx, by])) if len(usable) else None
    r_, c_ = np.nonzero(exists)
    mid_x, mid_y = 0.5 * (px[r_, c_] + px[r_, c_ + 1]), 0.5 * (py[r_, c_] + py[r_, c_ + 1])
    off_head = np.hypot(mid_x - disc[0], mid_y - disc[1]) > q["disc_edge"] * eye["disc_radius"]
    held = ~off_head
    if bed1_tree is not None and off_head.any():
        held[off_head] = np.isfinite(bed1_tree.query(np.column_stack([mid_x[off_head], mid_y[off_head]]), distance_upper_bound=q["link_reach"])[0])
    exists[r_[~held], c_[~held]] = False
    stages["capillaries_where_the_superficial_bed_is_within_the_reach_of_a_link_mm"] = round(saved_length(exists), 2)
    exists, parts = _without_short_runs(exists, int(round(q["least_part"] / half_step)))
    stages["capillaries_without_parts_under_the_least_length_mm"] = round(saved_length(exists), 2)
    stats["capillaries"] = dict(traced=int(m), end_where_the_sheet_is_not_present=ended_absent, with_a_piece_at_a_drawn_wall=int(len(np.unique(rows[at_wall]))),
                                with_a_piece_nearer_than_the_least_gap_to_a_capillary_of_higher_priority=int(len(np.unique(rows[near_own]))),
                                parts=parts, without_any_length=int((~exists.any(axis=1)).sum()), at_a_wall=q["at_a_wall"])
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
    pieces_at = np.zeros((m, width), np.int8)
    pieces_at[:, :-1] += exists
    pieces_at[:, 1:] += exists
    at_end = pieces_at[n_cap, n_col] == 1
    r_, c_ = np.nonzero(exists)
    cap_a, cap_b = nid[r_, c_], nid[r_, c_ + 1]

    def along(node: np.ndarray, d: int) -> np.ndarray:
        """The point ``d`` points on along the capillary of ``node`` (-1 where there is none)."""
        col = n_col[node] + d
        return np.where((col >= 0) & (col < width), nid[n_cap[node], np.clip(col, 0, width - 1)], -1)

    every_link = int(round(q["link_every"] / half_step))  # in half steps
    every_join = int(round(q["join_every"] / step))  # in steps
    link_point = at_end | (n_h % every_link == 0)
    # item 6: the places of the joins, every 0.14 mm from a hashed first one; where a link leaves the point the join leaves the next point
    offset = np.floor(every_join * H.hash01(key, H.STREAMS["rpc_join"], cap["sheet"], cap["ci"], cap["cj"])).astype(np.int64)
    join_step = (n_h % 2 == 0) & (((n_h // 2) - offset[n_cap]) % every_join == 0)
    origin = join_step & (at_end | ~link_point)
    moved = np.flatnonzero(join_step & link_point & ~at_end)
    origin[along(moved, 1)] = True  # (the next point exists: the point is not an end)
    reserved = origin | link_point  # a join that arrives does not land on such a point

    # ---- item 6: joins
    join_a, join_b = np.zeros(0, np.int64), np.zeros(0, np.int64)
    made = dict(places=int(origin.sum()), no_neighbour_in_reach=0, landing_taken_by_a_join_or_link=0, through_a_drawn_lumen=0, through_a_capillary_of_the_bed=0, one_of_two_within_40um=0, same_landing=0)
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
    # ... and it does not run through a capillary of the bed (the nearest point of another capillary can lie beyond the end of
    # its own, on the same fibre line: the join would then run along its own capillary)
    if len(join_a):
        capillaries = _own_lumens(nx_, ny_, nz_, cap_a, cap_b, join_a[:0], join_b[:0], widest, gap)
        a3, b3, v = pieces_of(nx_[join_a], ny_[join_a], nz_[join_a], nx_[join_b], ny_[join_b], nz_[join_b])
        ends = np.column_stack([join_a, join_b])
        beside = np.column_stack([along(join_a, -1), along(join_a, 1), along(join_b, -1), along(join_b, 1)])
        hit = np.bincount(v, capillaries.hit(a3, b3, widest, ends[v], beside[v]), minlength=len(join_a)) > 0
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
    made["joins"] = int(len(join_a))
    stats["joins"] = made
    own = _own_lumens(nx_, ny_, nz_, cap_a, cap_b, join_a, join_b, widest, gap)

    # ---- item 7: links to the superficial bed at each end and at every point whose step number is a multiple of 15
    lp = np.flatnonzero(link_point)
    link_from, link_to = np.zeros(0, np.int64), np.zeros(0, np.int64)
    linked = dict(points=int(len(lp)), of_these_ends=int(at_end[lp].sum()), no_edge_in_reach=0, every_edge_in_reach_behind_a_lumen=0, landing_taken_by_another_link=0, lumen_through_another_link=0)
    if len(lp) and len(usable):
        k = min(12, len(usable))
        dist, idx = bed1_tree.query(np.column_stack([nx_[lp], ny_[lp]]), k=k, distance_upper_bound=q["link_reach"] * (1 + 1e-12))
        dist, idx = dist.reshape(len(lp), -1), idx.reshape(len(lp), -1)
        found = np.isfinite(dist)
        linked["no_edge_in_reach"] = int((~found.any(axis=1)).sum())
        # in the order of distance (to 1 nm), of two equal ones the landing with the smaller coordinates
        safe = np.where(found, idx, 0)
        order_k = np.lexsort((by[safe], bx[safe], np.where(found, np.round(dist, 6), np.inf)), axis=1)
        rows_ = np.arange(len(lp))[:, None]
        found, safe = found[rows_, order_k], safe[rows_, order_k]
        # A link is steep: the lumens in its way are asked piece by piece in space (drawn vessels; the superficial bed and
        # the vessels between beds; the capillaries and joins of this bed). The pieces that meet the link at its two ends do
        # not count, and those next to them only when the link crosses them en face at one depth (Lumens.hit).
        # The edges in reach are tried in the order of their distance; the first that can be reached is taken.
        first_clear = np.full(len(lp), -1, np.int64)
        for c_ in range(found.shape[1]):
            r_ = np.flatnonzero((first_clear < 0) & found[:, c_])
            if len(r_) == 0:
                break
            node, land = lp[r_], safe[r_, c_]
            a3, b3, v = pieces_of(nx_[node], ny_[node], nz_[node], bx[land], by[land], bz[land])
            bad = walls.hit3(a3, b3)
            bad |= standing["lumens"].hit(a3, b3, widest, bid[land][v][:, None], _neighbours(net, bid[land])[v])
            bad |= own.hit(a3, b3, widest, node[v][:, None], np.column_stack([along(node, -1), along(node, 1)])[v])
            first_clear[r_[np.bincount(v, bad, minlength=len(node)) == 0]] = c_
        any_clear = first_clear >= 0
        linked["every_edge_in_reach_behind_a_lumen"] = int((found.any(axis=1) & ~any_clear).sum())
        link_from = lp[any_clear]
        link_to = safe[np.arange(len(lp)), np.maximum(first_clear, 0)][any_clear]  # index into the usable nodes of the superficial bed
        # a second link that would land where one already lands is left out: the one whose point comes first by name stays
        order_l = np.lexsort((link_from, link_to))
        firsts = np.r_[True, link_to[order_l][1:] != link_to[order_l][:-1]]
        keep_l = np.zeros(len(link_from), bool)
        keep_l[order_l[firsts]] = True
        linked["landing_taken_by_another_link"] = int((~keep_l).sum())
        link_from, link_to = link_from[keep_l], link_to[keep_l]
        # of two links whose lumens would touch, the one whose point comes first by name is made
        if len(link_from) > 1:
            a3, b3, v = pieces_of(nx_[link_from], ny_[link_from], nz_[link_from], bx[link_to], by[link_to], bz[link_to])
            pairs = cKDTree(0.5 * (a3 + b3)).query_pairs(2 * widest + gap + PIECE + 1e-9, output_type="ndarray")
            if len(pairs):
                i, j = pairs[:, 0], pairs[:, 1]
                other = v[i] != v[j]
                i, j = i[other], j[other]
                touch = seg_seg(a3[i], b3[i], a3[j], b3[j])[0] < 2 * widest + gap
                later = np.unique(np.maximum(v[i[touch]], v[j[touch]]))  # (the links stand in the order of the names of their points)
                keep_l = np.ones(len(link_from), bool)
                keep_l[later] = False
                linked["lumen_through_another_link"] = int(len(later))
                link_from, link_to = link_from[keep_l], link_to[keep_l]
    elif len(lp):
        linked["no_edge_in_reach"] = int(len(lp))
    linked["links"] = int(len(link_from))
    stats["links"] = linked

    # ---- on the nerve head: places of the bed's own and ties to the drawn vessels (specification 5.1 item 4, 5.2 item 9)
    in_use = reserved.copy()
    in_use[join_b] = True
    head = _nerve_head(key, model, drawn, walls, own, along, net, widest, nx_, ny_, nz_, in_use, box)
    stats["nerve_head"] = head["stats"]

    # ---- the graph of the bed: its own points first, then the inner points of joins, links and ties; the nodes of the
    # field that it touches (landings on the superficial bed, roots of ties on drawn vessels) get numbers after those
    jx, jy, jz, j_owner, _ = straight(nx_[join_a], ny_[join_a], nz_[join_a], nx_[join_b], ny_[join_b], nz_[join_b])
    lx, ly, lz, l_owner, _ = straight(nx_[link_from], ny_[link_from], nz_[link_from], bx[link_to], by[link_to], bz[link_to])
    tx, ty, tz, t_owner, _ = straight(net.x[head["root"]], net.y[head["root"]], net.z[head["root"]], nx_[head["place"]], ny_[head["place"]], nz_[head["place"]], True)
    all_x, all_y, all_z = np.r_[nx_, jx, lx, tx], np.r_[ny_, jy, ly, ty], np.r_[nz_, jz, lz, tz]
    local = len(all_x)
    off_j, off_l, off_t = n0, n0 + len(jx), n0 + len(jx) + len(lx)

    def chain_pieces(first_node: np.ndarray, last_node: np.ndarray, owner: np.ndarray, offset_: int) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """Pieces of straight vessels: from first_node through the inner points (numbered from ``offset_`` on) to last_node."""
        per = np.bincount(owner, minlength=len(first_node))  # inner points of every vessel
        begin = offset_ + np.cumsum(per) - per
        v = np.repeat(np.arange(len(first_node)), per + 1)
        i = np.arange(len(v)) - (np.cumsum(per + 1) - (per + 1))[v]
        return np.where(i == 0, first_node[v], begin[v] + i - 1), np.where(i == per[v], last_node[v], begin[v] + i), v, i

    outer_ids = np.unique(np.r_[bid[link_to], head["root"]]).astype(np.int64)
    link_end = local + np.searchsorted(outer_ids, bid[link_to])
    tie_begin = local + np.searchsorted(outer_ids, head["root"])
    ja, jb, jv, ji = chain_pieces(join_a, join_b, j_owner, off_j)
    la, lb, lv, li = chain_pieces(link_from, link_end, l_owner, off_l)
    ta, tb, tv, ti = chain_pieces(tie_begin, head["place"], t_owner, off_t)
    ea, eb = np.r_[cap_a, ja, la, ta], np.r_[cap_b, jb, lb, tb]
    what = np.r_[np.zeros(len(cap_a), np.int64), np.full(len(ja), JOIN), np.full(len(la), TO_BED1), np.full(len(ta), TIE)]
    # the name of every piece (for the lumen of its vessel): sheet, lattice cell, point, what it is, its number along a join, link or tie
    src_node = np.r_[cap_a, join_a[jv], link_from[lv], head["place"][tv]]
    sub = np.r_[np.zeros(len(cap_a), np.int64), ji, li, ti]
    piece_name = H.hash_u64(key, H.STREAMS["rpc_lumen"], cap["sheet"][n_cap[src_node]], cap["ci"][n_cap[src_node]], cap["cj"][n_cap[src_node]], n_h[src_node], what, sub)
    tie_kind = np.r_[np.zeros(len(cap_a) + len(ja) + len(la), np.int64), head["kind"][tv]]
    sheet_piece = cap["sheet"][n_cap[src_node]]

    # ---- item 7, last part: what lies on no way from a drawn artery to a drawn vein goes (the prototype's rule with its bound)
    gx = np.r_[all_x, net.x[outer_ids]]
    gy = np.r_[all_y, net.y[outer_ids]]
    total = local + len(outer_ids)
    dead, record = _on_no_way(total, ea, eb, gx, gy, local, outer_ids, tree_nodes, net, q["reach"])
    seg2 = np.hypot(gx[ea] - gx[eb], gy[ea] - gy[eb])
    mx, my = 0.5 * (gx[ea] + gx[eb]), 0.5 * (gy[ea] + gy[eb])
    saved = (mx >= save_box[0]) & (mx <= save_box[2]) & (my >= save_box[1]) & (my <= save_box[3])
    bed_piece = what <= JOIN
    n_c, n_j, n_l = len(cap_a), len(ja), len(la)
    record.update(
        length_of_the_bed_before_mm=float(seg2[bed_piece].sum()), length_of_the_bed_before_in_what_is_saved_mm=float(seg2[bed_piece & saved].sum()),
        taken_out_of_the_bed_in_what_is_saved_mm=float(seg2[bed_piece & saved & dead].sum()),
        share_of_the_bed_taken_out_in_what_is_saved=float(seg2[bed_piece & saved & dead].sum() / max(seg2[bed_piece & saved].sum(), 1e-12)),
        joins_taken_out=int(len(np.unique(jv[dead[n_c : n_c + n_j]]))), links_taken_out=int(len(np.unique(lv[dead[n_c + n_j : n_c + n_j + n_l]]))),
        ties_taken_out=int(len(np.unique(tv[dead[n_c + n_j + n_l :]]))),
    )
    head_piece = np.hypot(mx - disc[0], my - disc[1]) <= q["disc_edge"] * eye["disc_radius"]
    record["on_the_nerve_head"] = dict(length_of_the_bed_before_mm=float(seg2[bed_piece & head_piece].sum()), taken_out_mm=float(seg2[bed_piece & head_piece & dead].sum()),
                                       share_taken_out=float(seg2[bed_piece & head_piece & dead].sum() / max(seg2[bed_piece & head_piece].sum(), 1e-12)),
                                       left_standing_on_no_way_mm=float(seg2[bed_piece & head_piece & record["left"]].sum()))
    stand = record["left"] & saved
    record["left_standing_on_no_way_in_what_is_saved"] = dict(pieces=int(stand.sum()), mm=float(seg2[stand].sum()),
                                                             where=[[round(float(mx[i]), 3), round(float(my[i]), 3)] for i in np.flatnonzero(stand)[:: max(1, int(stand.sum()) // 8)]])
    record.pop("left")
    stats["removal"] = record
    keep = ~dead
    ea, eb, what, piece_name, tie_kind, sheet_piece = ea[keep], eb[keep], what[keep], piece_name[keep], tie_kind[keep], sheet_piece[keep]

    # ---- the vessels between junctions, their lumens (one hashed number per vessel: the least name of its pieces)
    degree = np.bincount(np.r_[ea, eb], minlength=total)
    hold = degree != 2
    hold[local:] = True
    chain, n_chain, _, _, _ = SP.chains(total, ea, eb, hold)
    chain_name = np.full(n_chain, np.iinfo(np.uint64).max, np.uint64)
    np.minimum.at(chain_name, chain, piece_name)
    z = H.normal(H.mix(chain_name))[chain]
    is_tie = what == TIE
    radius = 0.5 * lumen * np.clip(np.exp(q["lumen_sd"] * z), 0.62, 1.45)
    radius = np.where(is_tie, 0.5 * lumen * np.where(tie_kind == ARTERY, p["a2"], p["v1"]) * np.exp(0.10 * z), radius)
    kind = np.where(is_tie, tie_kind, CAPILLARY)
    bed = np.where(what <= JOIN, NFL_BED, CONNECTING)
    role = np.where(what <= JOIN, RPC, np.where(what == TO_BED1, LINK, np.where(tie_kind == ARTERY, A1, V1)))

    # ---- into the graph of the field (a point of this bed is written where it stands: it takes none of the waviness)
    used = np.zeros(total, bool)
    used[ea] = True
    used[eb] = True
    used[local:] = False
    new_local = np.flatnonzero(used)
    number = np.full(total, -1, np.int64)
    number[new_local] = net.count + np.arange(len(new_local))
    number[local:] = outer_ids
    net.x = np.r_[net.x, all_x[new_local]]
    net.y = np.r_[net.y, all_y[new_local]]
    net.z = np.r_[net.z, all_z[new_local]]
    net.warp = np.r_[net.warp, np.zeros(len(new_local))]
    net.count += len(new_local)
    fa, fb = number[ea], number[eb]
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
    in_save, seg_kept = saved[keep], seg2[keep]
    stats["made"] = dict(
        nodes=int(len(new_local)), pieces=int(len(fa)), vessels_between_junctions=int(n_chain),
        length_in_what_is_saved_mm=dict(capillaries=float(seg_kept[in_save & (what == 0)].sum()), joins=float(seg_kept[in_save & (what == JOIN)].sum()),
                                        links=float(seg_kept[in_save & (what == TO_BED1)].sum()), ties=float(seg_kept[in_save & (what == TIE)].sum())),
        by_sheet_in_what_is_saved_mm={str(s): float(seg_kept[in_save & (what <= JOIN) & (sheet_piece == s)].sum()) for s in range(3)},
    )
    stages["capillaries_after_the_removal_mm"] = round(stats["made"]["length_in_what_is_saved_mm"]["capillaries"], 2)
    stages["joins_after_the_removal_mm"] = round(stats["made"]["length_in_what_is_saved_mm"]["joins"], 2)
    stages["bed_made_over_asked"] = round((stages["capillaries_after_the_removal_mm"] + stages["joins_after_the_removal_mm"]) / max(asked, 1e-9), 3)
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


def _on_no_way(total: int, ea: np.ndarray, eb: np.ndarray, gx: np.ndarray, gy: np.ndarray, local: int, outer_ids: np.ndarray, tree_nodes: int,
               net: Any, reach: float) -> tuple[np.ndarray, dict[str, Any]]:
    """Which pieces of the bed (with its links and ties) lie on no way from a drawn artery to a drawn vein, by the
    prototype's own rule (wire._no_blood): everything that is not in the part of the graph through which a way
    without a repeated node leads from an artery to a vein hangs on that part in branches; a branch goes when it is
    at most ``reach`` across, a wider one is left standing and counted. The rest of the field stands: a node of the
    superficial bed on which a link lands is on a way (the prototype's removal has run), so it counts as joined to
    both sides; a node of a drawn artery or vein is that side."""
    # nodes of a small graph: [0: artery, 1: vein | the bed's own nodes and the field's nodes it touches]
    on_tree = outer_ids < tree_nodes
    t_kind = np.zeros(len(outer_ids), np.int64)
    if on_tree.any():
        links = net.links
        k = np.flatnonzero(links["role"] == TREE)
        kind_of = np.zeros(tree_nodes, np.int64)
        kind_of[links["a"][k]] = links["kind"][k]
        kind_of[links["b"][k]] = links["kind"][k]
        t_kind[on_tree] = kind_of[outer_ids[on_tree]]
    n = total + 2
    shift = 2
    a, b = ea + shift, eb + shift
    out_nodes = local + np.arange(len(outer_ids)) + shift
    art = out_nodes[(~on_tree) | (t_kind == ARTERY)]
    ven = out_nodes[(~on_tree) | (t_kind == VEIN)]
    a_all = np.r_[a, np.zeros(len(art), np.int64), np.ones(len(ven), np.int64)]
    b_all = np.r_[b, art, ven]
    cand = np.r_[np.ones(len(a), bool), np.zeros(len(art) + len(ven), bool)]
    x = np.r_[0.0, 0.0, gx]
    y = np.r_[0.0, 0.0, gy]
    # the two ends that stand for all arteries and all veins lie on no place: their pieces get the place of their other end
    x[0], y[0], x[1], y[1] = np.nan, np.nan, np.nan, np.nan
    dead, found = _no_blood_small(n, a_all, b_all, cand, x, y, reach)
    left = found.pop("left")
    seg = np.hypot(gx[ea] - gx[eb], gy[ea] - gy[eb])
    dead, left = dead[: len(ea)], left[: len(ea)]
    # what the bound leaves standing and ends blind goes all the same, back to its junction (as assemble.tables does for every bed)
    stay = ~dead
    hold = np.zeros(total, bool)
    hold[local:] = True
    peeled = np.zeros(len(ea), bool)
    while True:
        degree = np.bincount(np.r_[ea[stay], eb[stay]], minlength=total)
        loose = (degree == 1) & ~hold
        gone = stay & (loose[ea] | loose[eb])
        if not gone.any():
            break
        stay &= ~gone
        peeled |= gone
    record = dict(
        reach_mm=float(reach), vessels_taken_out=found["vessels_taken_out"], widest_branch_taken_out_mm=found["widest_branch_taken_out_mm"],
        taken_out_mm=float(seg[dead].sum()), blind_ends_beyond_the_bound_taken_out_mm=float(seg[peeled].sum()),
        left_standing_on_no_way_in_the_built_box=dict(pieces=int((left & stay).sum()), mm=float(seg[left & stay].sum())),
        left=left & stay,
    )
    return ~stay, record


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


def _nerve_head(key: np.uint64, model: Model, drawn: dict[str, np.ndarray], walls: Walls, own: Lumens, along: Any, net: Any, widest: float,
                nx_: np.ndarray, ny_: np.ndarray, nz_: np.ndarray, taken: np.ndarray, box: tuple[float, float, float, float]) -> dict[str, Any]:
    """Places of the bed on the nerve head and their ties (specification 5.1 items 1, 2, 4, 5; 5.2 items 3, 5, 6, 9).
    Returns for every tie the node of the drawn vessel it hangs on (``root``), the node of the bed it ends on
    (``place``) and artery or vein (``kind``)."""
    q = model.q
    eye = model.eye
    disc, radius = model.disc, eye["disc_radius"]
    empty = dict(root=np.zeros(0, np.int64), place=np.zeros(0, np.int64), kind=np.zeros(0, np.int64), stats=dict(cells=0))
    edge = q["disc_edge"] * radius
    pitch = q["place_pitch"]
    if not (box[0] - pitch <= disc[0] + edge and box[2] + pitch >= disc[0] - edge and box[1] - pitch <= disc[1] + edge and box[3] + pitch >= disc[1] - edge) or len(nx_) == 0:
        return empty
    # the lattice of places: square, at absolute coordinates, turned by an angle that is a trait of the eye
    angle = 0.5 * np.pi * float(H.hash01(key, H.STREAMS["nh_places"], 0))
    ca, sa = np.cos(angle), np.sin(angle)
    span = int(np.ceil((np.hypot(*disc) + edge) / pitch)) + 2
    i, j = (v.ravel() for v in np.meshgrid(np.arange(-span, span + 1), np.arange(-span, span + 1), indexing="ij"))
    ux, uy = pitch * (i + 0.5), pitch * (j + 0.5)
    r_j = q["place_jitter"] * pitch * np.sqrt(H.hash01(key, H.STREAMS["nh_places"], i, j, 1))
    a_j = 2 * np.pi * H.hash01(key, H.STREAMS["nh_places"], i, j, 2)
    cx = np.round(ca * ux - sa * uy + r_j * np.cos(a_j), 6)
    cy = np.round(sa * ux + ca * uy + r_j * np.sin(a_j), 6)
    on_head = np.hypot(cx - disc[0], cy - disc[1]) <= edge
    i, j, cx, cy = i[on_head], j[on_head], cx[on_head], cy[on_head]
    if len(i) == 0:
        return empty
    _, length, _ = model.target(cx, cy)
    exists = length.sum(axis=0) > 0
    stats: dict[str, Any] = dict(cells=int(len(i)), cells_where_the_bed_is=int(exists.sum()))
    i, j, cx, cy = i[exists], j[exists], cx[exists], cy[exists]
    order = np.lexsort((j, i))
    i, j, cx, cy = i[order], j[order], cx[order], cy[order]
    feeding = (i + j) % 2 == 0
    n_places = len(i)
    if n_places == 0:
        empty["stats"] = stats
        return empty
    # a place is put on the nearest point of a capillary of the bed (of any sheet) from which nothing else leaves
    free = np.flatnonzero(~taken)
    place_node = np.full(n_places, -1, np.int64)
    if len(free):
        d, k = cKDTree(np.column_stack([nx_[free], ny_[free]])).query(np.column_stack([cx, cy]), distance_upper_bound=q["place_reach"])
        ok = np.isfinite(d)
        place_node[ok] = free[k[ok]]
    # of two places on one point the one whose cell comes first
    seen: set[int] = set()
    for k in range(n_places):
        if place_node[k] >= 0:
            if int(place_node[k]) in seen:
                place_node[k] = -1
            else:
                seen.add(int(place_node[k]))
    stats["places_without_a_capillary_in_reach"] = int((place_node < 0).sum())
    # the ends of drawn pieces on and about the nerve head, by artery and vein
    end_node = np.r_[drawn["a"], drawn["b"]]
    end_x, end_y, end_z = np.r_[drawn["ax"], drawn["bx"]], np.r_[drawn["ay"], drawn["by"]], np.r_[drawn["az"], drawn["bz"]]
    end_kind = np.r_[drawn["kind"], drawn["kind"]]
    end_tip = np.r_[drawn["tip_a"], drawn["tip_b"]]
    end_radius = np.r_[drawn["radius"], drawn["radius"]]
    near_head = np.hypot(end_x - disc[0], end_y - disc[1]) <= edge + q["tie_reach"]
    _, first = np.unique(end_node[near_head], return_index=True)
    sel = np.flatnonzero(near_head)[first]
    end_node, end_x, end_y, end_z, end_kind, end_tip, end_radius = end_node[sel], end_x[sel], end_y[sel], end_z[sel], end_kind[sel], end_tip[sel], end_radius[sel]
    # a tip is free when no vessel of a bed stands at it
    links = net.links
    other = links["role"] != TREE
    touched = np.zeros(net.count, bool)
    touched[links["a"][other]] = True
    touched[links["b"][other]] = True
    free_tip = end_tip & ~touched[end_node]
    roots: list[int] = []
    places: list[int] = []
    kinds: list[int] = []
    tied_place = np.zeros(n_places, bool)
    tip_used = np.zeros(len(end_node), bool)
    dropped = 0
    blocked_ties = 0

    def clear(e: np.ndarray, node: np.ndarray) -> np.ndarray:
        """Whether the straight tie from the end ``e`` of a drawn piece to the node of the bed passes no other drawn lumen."""
        if len(e) == 0:
            return np.zeros(0, bool)
        a3, b3, v = pieces_of(end_x[e], end_y[e], end_z[e], nx_[node], ny_[node], nz_[node], True)
        # the tie leaves from the axis of its own vessel: the pieces of that vessel about the place where it hangs do not count
        root = np.column_stack([end_x[e], end_y[e], end_z[e]])
        bad = walls.hit3(a3, b3, own=(root[v], (1.5 * end_radius[e] + 0.02)[v], end_kind[e][v]))
        bad |= own.hit(a3, b3, widest, node[v][:, None], np.column_stack([along(node, -1), along(node, 1)])[v])  # nor through a capillary or join of the bed
        return np.bincount(v, bad, minlength=len(e)) == 0

    for vessel, is_feeding in ((ARTERY, True), (VEIN, False)):
        cells = np.flatnonzero((feeding == is_feeding) & (place_node >= 0))
        ends = np.flatnonzero(end_kind == vessel)
        if len(cells) == 0 or len(ends) == 0:
            dropped += len(cells)
            continue
        # (a) tips first: places and free tips within tip_reach of the place of the cell, nearest pairs first
        tips = ends[free_tip[ends]]
        if len(tips):
            near = cKDTree(np.column_stack([end_x[tips], end_y[tips]])).query_ball_point(np.column_stack([cx[cells], cy[cells]]), q["tip_reach"])
            pairs = [(round(float(np.hypot(end_x[tips[t]] - cx[c], end_y[tips[t]] - cy[c])), 6), float(end_x[tips[t]]), float(end_y[tips[t]]), int(c), int(tips[t])) for c, found in zip(cells, near) for t in found]
            for _, _, _, c, t in sorted(pairs):
                if tied_place[c] or tip_used[t]:
                    continue
                if not clear(np.array([t]), np.array([place_node[c]]))[0]:
                    continue
                tied_place[c], tip_used[t] = True, True
                roots.append(int(end_node[t])), places.append(int(place_node[c])), kinds.append(vessel)
        # (b) every other cell: the nearest end of a drawn piece of that kind within tie_reach whose way is clear
        rest = cells[~tied_place[cells]]
        if len(rest):
            k = min(12, len(ends))
            d, idx = cKDTree(np.column_stack([end_x[ends], end_y[ends]])).query(np.column_stack([nx_[place_node[rest]], ny_[place_node[rest]]]), k=k, distance_upper_bound=q["tie_reach"])
            d, idx = d.reshape(len(rest), -1), idx.reshape(len(rest), -1)
            found = np.isfinite(d)
            r_, c_ = np.nonzero(found)
            way = np.zeros(found.shape, bool)
            way[r_, c_] = clear(ends[idx[r_, c_]], place_node[rest][r_])
            pick = np.argmax(way, axis=1)
            has = way.any(axis=1)
            blocked_ties += int((found.any(axis=1) & ~has).sum())
            dropped += int((~has).sum())
            for r in np.flatnonzero(has):
                c = int(rest[r])
                tied_place[c] = True
                tip_used[ends[idx[r, pick[r]]]] = True
                roots.append(int(end_node[ends[idx[r, pick[r]]]])), places.append(int(place_node[c])), kinds.append(vessel)
        # tips that are bare even now: a tie to the nearest tied place of that kind within tie_reach (the place then has two ties)
        bare = ends[free_tip[ends] & ~tip_used[ends] & (np.hypot(end_x[ends] - disc[0], end_y[ends] - disc[1]) <= edge)]
        tied_cells = cells[tied_place[cells]]
        stats[f"bare_tips_{'arterial' if vessel == ARTERY else 'venous'}"] = int(len(bare))
        left_bare = 0
        if len(bare) and len(tied_cells):
            k = min(8, len(tied_cells))
            d, idx = cKDTree(np.column_stack([nx_[place_node[tied_cells]], ny_[place_node[tied_cells]]])).query(np.column_stack([end_x[bare], end_y[bare]]), k=k, distance_upper_bound=q["tie_reach"])
            d, idx = d.reshape(len(bare), -1), idx.reshape(len(bare), -1)
            found = np.isfinite(d)
            r_, c_ = np.nonzero(found)
            way = np.zeros(found.shape, bool)
            way[r_, c_] = clear(bare[r_], place_node[tied_cells[idx[r_, c_]]])
            pick = np.argmax(way, axis=1)
            has = way.any(axis=1)
            left_bare = int((~has).sum())
            for r in np.flatnonzero(has):
                roots.append(int(end_node[bare[r]])), places.append(int(place_node[tied_cells[idx[r, pick[r]]]])), kinds.append(vessel)
        else:
            left_bare = int(len(bare))
        stats[f"tips_left_bare_{'arterial' if vessel == ARTERY else 'venous'}"] = left_bare
    stats.update(places=int(n_places), feeding=int(feeding.sum()), places_tied=int(tied_place.sum()), places_dropped_for_want_of_a_drawn_vessel_in_reach=int(dropped),
                 of_these_every_vessel_in_reach_behind_another_drawn_lumen=int(blocked_ties), ties=int(len(roots)))
    return dict(root=np.array(roots, np.int64), place=np.array(places, np.int64), kind=np.array(kinds, np.int64), stats=stats)
