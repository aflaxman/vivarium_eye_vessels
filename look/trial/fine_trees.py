"""Branches of the drawn vessels, by one rule for every size.

A drawn vessel gives off branches at uneven distances on both sides, every branch does the
same and forks towards its end, and the end of a drawn vessel goes on as a branch. A branch is
a way of steps of one length whose planned length is drawn from a power law, the longest
first. It winds a little, turns away from what is near, ends before it comes too near to
anything, and never turns far from the direction in which it began. Its lumen follows from the
length of tree beyond every place, so it thins from fork to fork.

Next to the dark centre of the macula the rule has one part more. Vessels that end near its rim
go on to it, and a stretch of the rim to which nothing comes gets a branch of a vessel near it.
The line from tip to tip is the rim (``FineTrees.rim``).

The module knows nothing of the retina: it is given plain arrays (the drawn vessels in straight
pieces), the key of an eye, a function of places that says where a branch may stand, a box that
holds every such place and, where there is one, the outline of the dark centre. Of the package it
imports ``tissue`` alone. The branches of an eye are grown once and are the same whatever is asked
of them afterwards.

How the growth is made fast: branches are grown in classes of planned length, all of one class at
the same time and step by step. What stands already is looked up in rasters: the distance to the
walls and to the branches of the longer classes, and the node in every small cell. A branch never
has a child of its own class, because a child is planned with at most ``of_host`` of what its host
has left and the classes fall by ``CLASS_RATIO``, which is larger.

Every random number is a hash of a name: of a vessel, of a branch, of a step of a branch. Lengths
are mm; a lumen is a diameter. A box is x0, x1, y0, y1.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Callable

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

from vivarium_eye_vessels.retina import tissue

ARTERY, VEIN = 1, 2
Box = tuple[float, float, float, float]
Mask = Callable[[np.ndarray, np.ndarray], np.ndarray]

STREAM_PORT = tissue.STREAMS["fine_tree_port"]
STREAM_WAY = tissue.STREAMS["fine_tree_way"]
STREAM_CHILD = tissue.STREAMS["fine_tree_child"]
STREAM_NODE = tissue.STREAMS["fine_tree_node"]

CLASS_RATIO = 0.70
CELL = 0.005  # mm, the raster that holds the nodes
COARSE = 0.010  # mm, the raster of the distances
_NONE = -1


@dataclass(frozen=True)
class Rule:
    """The numbers of the rule. Angles are degrees, pairs are (long branches, short ones)
    where a name says ``_long`` and ``_short``."""

    step: float = 0.008
    # where branches leave
    every: float = 0.12  # mm of one side of a drawn vessel of 20 um to a branch
    every_branch: float = 0.065  # the same along a branch, both sides together
    uneven: float = 0.40  # spread of the logarithm of these distances
    # how long they are planned
    shortest: float = 0.06
    longest: float = 0.80
    power: float = 1.6  # of the law of the planned lengths
    per_lumen: float = 28.0  # mm of the longest branch to a mm of the lumen of its vessel
    of_host: float = 0.65  # of what the host has left, the longest branch of a branch
    # how they run
    leave_long: float = 32.0
    leave_short: float = 66.0
    leave_sd: float = 9.0
    wind: float = 6.0
    wind_long: float = 0.35  # the longest branch winds so much less
    keep: float = 0.72  # what a step keeps of the last bend
    back: float = 0.07  # share of the turn back to the first direction, a step
    room: float = 0.35  # turn away from what is near
    turn_run: float = 55.0  # the farthest from the first direction
    turn: float = 75.0
    even: int = 6  # passes that draw a branch towards the middle of its neighbours
    even_long: int = 24  # the same for the branches that fill and for the ends that go on
    waviness: float = 1.0  # the share of the waviness of the tissue that a node takes
    curve_long: float = 0.0  # mm: no long branch turns in a tighter curve (0: not held)
    curve_short: float = 0.0  # and no short one in a tighter one than this
    # how they fork
    fork_from: float = 0.10
    fork_low: float = 0.45
    fork_high: float = 0.80
    fork_deg_low: float = 14.0
    fork_deg_high: float = 34.0
    generations: int = 4
    farthest: float = 1.4  # mm: no node of a tree lies farther from the node that it leaves
    # filling: before the branches of the law above, branches from the longest to the shortest
    # of these lengths grow into the widest free places (0: none)
    fill_long: float = 1.4
    fill_short: float = 0.26
    fill_ratio: float = 0.72  # from one class of lengths to the next
    fill_apart: float = 0.20  # of its planned length, what a branch keeps from every vessel
    fill_same: float = 1.25  # so much more from its own kind, and so much less from the other
    fill_every: float = 0.33  # of the length, from port to port along one side of a vessel
    fill_least: float = 0.60  # of the least length of its class, the shortest that stays
    fill_per_lumen: float = 50.0  # mm of such a branch to a mm of the lumen of its vessel
    fill_farthest: float = 0.21  # mm: a place farther than that from every vessel gets a branch
    fill_rounds: int = 6
    fill_turn: float = 85.0
    fill_leave: float = 48.0
    fill_reach: float = 0.0  # the share of them that go on to the wall of a vessel of the other kind
    fill_fan: float = 0.0  # mm: at its end such a branch parts into two that are planned about so long
    # what they keep from others
    clear_short: float = 0.026
    clear_long: float = 0.042
    # the ends of drawn vessels
    run_low: float = 0.28
    run_high: float = 0.55
    run_clear: float = 0.0  # what they keep from others, where that is more than a branch keeps
    aim_from: float = 2.2  # mm from the dark centre within which they turn towards it
    aim_deg: float = 40.0  # by so much at the most
    aim_low: float = 0.55  # and go on over so much of the way to its rim
    aim_high: float = 0.95
    aim_most: float = 1.2  # mm, and no farther
    # lumens, in capillary lumens where the name says so
    end_lumen: float = 1.0  # capillary lumens, a branch at its end
    beyond: float = 0.045  # mm of tree from which the lumen grows
    law: float = 3.0
    widest: float = 3.6  # capillary lumens
    of_wall: float = 0.80  # share of the lumen of the vessel that a branch leaves at its side
    ease: float = 0.40  # over which the end of a drawn vessel goes over to the law
    thin: float = 0.0  # mm of lumen to a mm of way: no vessel thins faster to its end (0: not held)
    # the dark centre
    rim_ends: float = 0.60  # ends nearer to the rim than that go on to it
    rim_apart: float = 0.17  # but not to a place nearer than that to one that is there
    rim_gap: float = 0.50  # the longest stretch of rim to which nothing comes
    rim_from_low: float = 0.10
    rim_from_high: float = 0.90
    rim_lumen: float = 1.15  # capillary lumens at the rim, at the least
    rim_lumen_out: float = 1.65  # and rim_over before it
    rim_over: float = 0.35
    rim_slope: float = 0.0  # mm of lumen to a mm from the rim: no branch is wider than rim_lumen and that (0: not held)
    rim_pull: float = 0.10
    rim_turn: float = 65.0  # the farthest from the way to its place on the rim
    rim_clear: float = 0.022
    rim_bare: float = 0.16  # no branch leaves nearer to the rim
    rim_keep: float = 0.10  # what other branches keep from the rim
    rim_aside: float = 0.60  # over how much of such a stretch the place of its vessel is drawn
    rim_deepest: float = 0.045  # how far inside the outline the line from tip to tip may lie
    rim_taut: float = 0.65  # between two tips the line is that share of the way from the outline to the chord, on average
    rim_wavy: float = 0.006  # and strays by so much


@dataclass(frozen=True, eq=False)
class FineTrees:
    """The branches of an eye as arrays, a parent before its children.

    One entry per node: ``x``, ``y``, ``parent`` (a node, -1 for the first of a tree),
    ``vtype``, ``name`` (uint64), ``tree`` (the number of its tree), ``along`` (mm from the
    port), ``beyond`` (mm of tree beyond the piece that ends at the node, the piece with it),
    ``lumen`` (mm) and ``arriving`` (whether it belongs to a vessel on its way to the rim).
    One entry per tree: ``port_x``, ``port_y``, ``port_vtype``, ``port_tip`` and ``port_node``
    as a side tree has them. ``rim`` is the line from tip to tip as a closed polygon (the
    outline where fewer than three vessels arrive, None without a centre), ``tips`` the places
    at which vessels arrive with their kinds in the third column.
    """

    x: np.ndarray
    y: np.ndarray
    parent: np.ndarray
    vtype: np.ndarray
    name: np.ndarray
    born: np.ndarray
    tree: np.ndarray
    along: np.ndarray
    beyond: np.ndarray
    lumen: np.ndarray
    arriving: np.ndarray
    port_x: np.ndarray
    port_y: np.ndarray
    port_vtype: np.ndarray
    port_tip: np.ndarray
    port_node: np.ndarray
    rim: np.ndarray | None
    tips: np.ndarray
    record: dict = field(default_factory=dict)
    thinned: np.ndarray | None = None


def _wrap(angle: np.ndarray) -> np.ndarray:
    return np.arctan2(np.sin(angle), np.cos(angle))


def dense(outline: np.ndarray, step: float = 0.004) -> np.ndarray:
    """A closed line as points at most ``step`` apart, in order."""
    after = np.roll(outline, -1, axis=0)
    parts = []
    for a, b in zip(outline, after):
        n = max(1, math.ceil(float(np.hypot(*(b - a))) / step))
        parts.append(a + (np.arange(n) / n)[:, None] * (b - a))
    return np.concatenate(parts)


class _Drawn:
    """The drawn vessels: tangents towards the tips, the paths of the trees, the ends."""

    def __init__(
        self, x: np.ndarray, y: np.ndarray, radius: np.ndarray, vtype: np.ndarray, a: np.ndarray, b: np.ndarray
    ) -> None:
        n = len(x)
        self.xy = np.column_stack([x, y]).astype(float)
        self.radius, self.vtype = radius.astype(float), vtype.astype(np.int64)
        parent = np.full(n, _NONE, dtype=np.int64)
        parent[a] = b
        self.parent = parent
        self.has = parent >= 0
        up = np.where(self.has, parent, np.arange(n))
        way = self.xy - self.xy[up]
        self.long = np.hypot(way[:, 0], way[:, 1])
        # the child that goes on with the widest lumen carries the path on
        order = np.lexsort((*tissue.cell_names(x, y), -self.radius))
        first = np.full(n, n, dtype=np.int64)
        rank = np.empty(n, dtype=np.int64)
        rank[order] = np.arange(n)
        kids = np.flatnonzero(self.has)
        np.minimum.at(first, parent[kids], rank[kids])
        main = np.zeros(n, dtype=bool)
        main[kids] = rank[kids] == first[parent[kids]]
        # the top of every path and the way from it, by doubling
        top = np.where(main, parent, np.arange(n))
        far = np.where(main, self.long, 0.0)
        while True:
            onward = top[top]
            if (onward == top).all():
                break
            far = far + far[top]
            top = onward
        # a node that begins a side path hangs one piece below the vessel that it leaves
        self.top, self.far = top, far
        unit = way / np.maximum(self.long, 1e-9)[:, None]
        after = np.zeros((n, 2))
        on = kids[main[kids] & (self.radius[kids] >= 0.55 * self.radius[parent[kids]])]
        np.add.at(after, parent[on], unit[on])
        tangent = np.where(self.has[:, None], unit, 0.0) + after
        size = np.hypot(tangent[:, 0], tangent[:, 1])
        self.tangent = tangent / np.maximum(size, 1e-9)[:, None]
        # an end: nothing goes on from the node, or nothing nearly as wide
        widest = np.zeros(n)
        np.maximum.at(widest, parent[kids], self.radius[kids])
        self.ends = np.flatnonzero((widest < 0.55 * self.radius) & self.has)


class _Raster:
    """What stands already: the distance to the walls, to the longer branches and to the edge of
    the tissue, and the last node in every small cell."""

    def __init__(self, drawn: _Drawn, box: Box) -> None:
        x0, x1, y0, y1 = box
        self.x0, self.y0 = x0, y0
        self.nx, self.ny = int(math.ceil((x1 - x0) / CELL)) + 1, int(math.ceil((y1 - y0) / CELL)) + 1
        self.mx, self.my = int(math.ceil((x1 - x0) / COARSE)) + 1, int(math.ceil((y1 - y0) / COARSE)) + 1
        self.who = np.full((self.nx, self.ny), _NONE, dtype=np.int32)
        # the walls on the coarse raster: the nearest place of an axis, less its radius
        kids = np.flatnonzero(drawn.has)
        parts = np.maximum(1, np.ceil(drawn.long[kids] / 0.005)).astype(int)
        row = np.repeat(kids, parts)
        t = (np.arange(len(row)) - np.repeat(np.cumsum(parts) - parts, parts) + 0.5) / np.repeat(parts, parts)
        at = drawn.xy[row] + t[:, None] * (drawn.xy[drawn.parent[row]] - drawn.xy[row])
        i, j = self.coarse(at)
        inside = (i >= 0) & (i < self.mx) & (j >= 0) & (j < self.my)
        at, i, j, r = at[inside], i[inside], j[inside], drawn.radius[row][inside]
        by = np.argsort(r, kind="stable")  # the widest of a cell is written last
        holder = np.full((self.mx, self.my), _NONE, dtype=np.int32)
        holder[i[by], j[by]] = np.arange(len(at))[by]
        index = ndimage.distance_transform_edt(holder < 0, return_distances=False, return_indices=True)
        near = holder[index[0], index[1]]
        cx = x0 + (np.arange(self.mx) + 0.5) * COARSE
        cy = y0 + (np.arange(self.my) + 0.5) * COARSE
        self.wall = (np.hypot(cx[:, None] - at[near, 0], cy[None, :] - at[near, 1]) - r[near]).astype(np.float32)
        self.edge = np.full((self.mx, self.my), 9.0, dtype=np.float32)
        self.field = self.wall.copy()

    def hold_from(self, rim: cKDTree, places: np.ndarray, more: float) -> None:
        """The distance to a rim, less what is kept from it, for the turn away from what is near."""
        low = self.coarse(np.array([places.min(axis=0) - 0.3, places.max(axis=0) + 0.3]))
        i = np.arange(max(int(low[0][0]), 0), min(int(low[0][1]) + 1, self.mx))
        j = np.arange(max(int(low[1][0]), 0), min(int(low[1][1]) + 1, self.my))
        if not len(i) or not len(j):
            return
        u, v = np.meshgrid(self.x0 + (i + 0.5) * COARSE, self.y0 + (j + 0.5) * COARSE, indexing="ij")
        far = rim.query(np.column_stack([u.ravel(), v.ravel()]))[0].reshape(u.shape)
        self.edge[i[0] : i[-1] + 1, j[0] : j[-1] + 1] = np.maximum(far - more, 0.0)
        self.field = np.minimum(self.wall, self.edge)

    def coarse(self, at: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        return (np.floor((at[:, 0] - self.x0) / COARSE).astype(np.int64), np.floor((at[:, 1] - self.y0) / COARSE).astype(np.int64))

    def fine(self, at: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        return (np.floor((at[:, 0] - self.x0) / CELL).astype(np.int64), np.floor((at[:, 1] - self.y0) / CELL).astype(np.int64))

    def read(self, of: np.ndarray, at: np.ndarray) -> np.ndarray:
        """A coarse raster at places, linear between the middles of its cells."""
        u, v = (at[:, 0] - self.x0) / COARSE - 0.5, (at[:, 1] - self.y0) / COARSE - 0.5
        i = np.clip(np.floor(u).astype(np.int64), 0, self.mx - 2)
        j = np.clip(np.floor(v).astype(np.int64), 0, self.my - 2)
        s, t = np.clip(u - i, 0.0, 1.0), np.clip(v - j, 0.0, 1.0)
        return (
            (1 - s) * (1 - t) * of[i, j] + s * (1 - t) * of[i + 1, j] + (1 - s) * t * of[i, j + 1] + s * t * of[i + 1, j + 1]
        )

    def lay(self, number: np.ndarray, at: np.ndarray) -> None:
        i, j = self.fine(at)
        ok = (i >= 0) & (i < self.nx) & (j >= 0) & (j < self.ny)
        self.who[i[ok], j[ok]] = number[ok]

    def take(self, number: np.ndarray, at: np.ndarray) -> None:
        i, j = self.fine(at)
        ok = (i >= 0) & (i < self.nx) & (j >= 0) & (j < self.ny)
        i, j, number = i[ok], j[ok], number[ok]
        mine = self.who[i, j] == number
        self.who[i[mine], j[mine]] = _NONE

    def far(self, x: np.ndarray, y: np.ndarray, radius: np.ndarray) -> np.ndarray:
        """The distance of every cell from places, less the radius at the nearest."""
        holder = np.full((self.mx, self.my), _NONE, dtype=np.int32)
        i, j = self.coarse(np.column_stack([x, y]))
        ok = np.flatnonzero((i >= 0) & (i < self.mx) & (j >= 0) & (j < self.my))
        if not len(ok):
            return np.full((self.mx, self.my), 9.0, dtype=np.float32)
        by = ok[np.argsort(radius[ok], kind="stable")]
        holder[i[by], j[by]] = by
        away, index = ndimage.distance_transform_edt(holder < 0, return_indices=True)
        return (away * COARSE - radius[holder[index[0], index[1]]]).astype(np.float32)

    def renew(self, x: np.ndarray, y: np.ndarray) -> None:
        """The distances with the branches laid so far."""
        there = np.ones((self.mx, self.my), dtype=bool)
        i, j = self.coarse(np.column_stack([x, y]))
        ok = (i >= 0) & (i < self.mx) & (j >= 0) & (j < self.my)
        there[i[ok], j[ok]] = False
        if there.all():
            return
        far = ndimage.distance_transform_edt(there).astype(np.float32) * COARSE
        self.field = np.minimum(np.minimum(self.wall, far), self.edge)


class _Growth:
    """The branches while they grow."""

    def __init__(
        self, key: np.uint64, drawn: _Drawn, allowed: Mask, box: Box, rule: Rule, capillary: float,
        outline: np.ndarray | None,
    ) -> None:
        self.key, self.drawn, self.allowed, self.rule, self.capillary = key, drawn, allowed, rule, capillary
        self.box, self.outline = box, outline
        self.raster = _Raster(drawn, box)
        self.walls = cKDTree(drawn.xy)
        self.rim = None if outline is None else dense(np.asarray(outline, dtype=float))
        self.rim_tree = None if self.rim is None else cKDTree(self.rim)
        if self.rim is not None:
            self.raster.hold_from(self.rim_tree, self.rim, max(rule.rim_keep - 0.03, 0.0))
        room = 1 << 18
        self.xy = np.zeros((room, 2))
        self.before = np.zeros(room, dtype=np.int64)
        self.branch = np.zeros(room, dtype=np.int64)
        self.heading = np.zeros(room)
        self.count = 0
        # one entry per branch
        self.of: dict[str, list[np.ndarray]] = {k: [] for k in ("foot", "run", "sent", "generation", "name", "long", "fills")}
        self.branches = 0
        self.queue: list[dict[str, np.ndarray]] = []
        self.tips: list[tuple[float, float, int]] = []
        self.record: dict[str, int] = {}
        span = int(math.ceil((max(rule.clear_long, rule.clear_short, rule.run_clear) + 0.006) / CELL))
        i, j = np.meshgrid(np.arange(-span, span + 1), np.arange(-span, span + 1), indexing="ij")
        near = np.hypot(i, j) <= span + 0.5
        self.offsets = np.column_stack([i[near], j[near]])

    # --- numbers of a name
    def u(self, name: np.ndarray, stream: int, *of: int | np.ndarray) -> np.ndarray:
        return tissue.hash01(name, stream, *of)

    def z(self, name: np.ndarray, stream: int, *of: int | np.ndarray) -> np.ndarray:
        return tissue.hash_normal(name, stream, *of)

    def planned(self, longest: np.ndarray, u: np.ndarray) -> np.ndarray:
        r = self.rule
        top = np.maximum(np.minimum(longest, r.longest), 1.05 * r.shortest)
        a = r.power - 1.0
        if abs(a) < 1e-6:
            return r.shortest * (top / r.shortest) ** u
        return r.shortest * (1.0 - u * (1.0 - (r.shortest / top) ** a)) ** (-1.0 / a)

    def share(self, long: np.ndarray) -> np.ndarray:
        r = self.rule
        return np.clip(np.log(long / r.shortest) / math.log(r.longest / r.shortest), 0.0, 1.0)

    def bends(self, long: np.ndarray) -> np.ndarray:
        """How far branches of these lengths turn in one step at the most, radians."""
        r = self.rule
        if r.curve_long <= 0.0:
            return np.full(np.shape(long), 9.0)
        return r.step / np.maximum(r.curve_short + (r.curve_long - r.curve_short) * self.share(long), r.step)

    def leaving(self, long: np.ndarray, z: np.ndarray) -> np.ndarray:
        r = self.rule
        deg = r.leave_short - (r.leave_short - r.leave_long) * self.share(long) + r.leave_sd * z
        return np.radians(np.clip(deg, 18.0, 90.0))

    # --- the store of nodes
    def more(self, n: int) -> None:
        while self.count + n > len(self.xy):
            for entry in ("xy", "before", "branch", "heading"):
                old = getattr(self, entry)
                setattr(self, entry, np.concatenate([old, np.zeros_like(old)]))

    def lay(self, at: np.ndarray, before: np.ndarray, branch: np.ndarray, heading: np.ndarray) -> np.ndarray:
        n = len(at)
        self.more(n)
        ids = np.arange(self.count, self.count + n)
        self.xy[ids], self.before[ids], self.branch[ids], self.heading[ids] = at, before, branch, heading
        self.count += n
        self.raster.lay(ids, at)
        return ids

    def new_branches(self, **of: np.ndarray) -> np.ndarray:
        n = len(of["foot"])
        for k in self.of:
            none = np.zeros(n) if k == "long" else np.zeros(n, dtype=bool)
            self.of[k].append(np.asarray(of[k]) if k in of else none)
        ids = np.arange(self.branches, self.branches + n)
        self.branches += n
        return ids

    def entry(self, name: str) -> np.ndarray:
        if len(self.of[name]) > 1:
            self.of[name] = [np.concatenate(self.of[name])]
        return self.of[name][0] if self.of[name] else np.zeros(0)

    def near_others(self, at: np.ndarray, own: np.ndarray, port: np.ndarray, hangs: np.ndarray) -> np.ndarray:
        """The distance from every place to the nearest node of another branch; of the branch that
        it hangs on what lies about its port does not count."""
        i, j = self.raster.fine(at)
        best = np.full(len(at), 9.0)
        for part in range(0, len(at), 4096):
            s = slice(part, part + 4096)
            ii = np.clip(i[s, None] + self.offsets[None, :, 0], 0, self.raster.nx - 1)
            jj = np.clip(j[s, None] + self.offsets[None, :, 1], 0, self.raster.ny - 1)
            who = self.raster.who[ii, jj]
            row, col = np.nonzero(who >= 0)
            if not len(row):
                continue
            u = who[row, col]
            k = row + part
            other = self.branch[u] != own[k]
            kin = hangs[k] & (np.hypot(*(self.xy[u] - port[k]).T) < 0.034)
            ok = other & ~kin
            k, u = k[ok], u[ok]
            np.minimum.at(best, k, np.hypot(*(self.xy[u] - at[k]).T) - 0.004)
        return best

    def from_rim(self, at: np.ndarray) -> np.ndarray:
        if self.rim_tree is None:
            return np.full(len(at), 9.0)
        far = np.full(len(at), 9.0)
        x0, y0 = self.rim.min(axis=0) - 0.2
        x1, y1 = self.rim.max(axis=0) + 0.2
        near = (at[:, 0] > x0) & (at[:, 0] < x1) & (at[:, 1] > y0) & (at[:, 1] < y1)
        if near.any():
            far[near] = self.rim_tree.query(at[near])[0]
        return far

    # --- what waits
    def push(self, **of: np.ndarray) -> None:
        if len(of["long"]):
            self.queue.append(of)

    def waiting(self, low: float) -> dict[str, np.ndarray] | None:
        """What waits and is planned longer than ``low``, taken out of the queue."""
        if not self.queue:
            return None
        whole = {k: np.concatenate([q[k] for q in self.queue]) for k in self.queue[0]}
        now = whole["long"] > low
        self.queue = [{k: v[~now] for k, v in whole.items()}] if (~now).any() else []
        return {k: v[now] for k, v in whole.items()} if now.any() else None

    # --- ports on the drawn vessels
    def ports(self) -> None:
        d, r = self.drawn, self.rule
        by = np.lexsort((d.far, d.top))
        top, far = d.top[by], d.far[by]
        paths, start = np.unique(top, return_index=True)
        end = np.append(start[1:], len(top))
        length = far[end - 1]
        cx, cy = tissue.cell_names(d.xy[paths, 0], d.xy[paths, 1])
        name = tissue.hash_u64(self.key, STREAM_PORT, cx, cy, d.vtype[paths])
        number = np.arange(len(paths))
        line = number.repeat(end - start) * 1e4 + far
        found = []
        for side in (1, -1):
            s = np.zeros(len(paths))
            live = number.copy()
            k = 0
            while len(live):
                node = by[np.minimum(np.searchsorted(line, live * 1e4 + s[live]), end[live] - 1)]
                size = np.sqrt(np.clip(2000.0 * d.radius[node] / 20.0, 0.7, 1.7))
                u = np.clip(np.exp(r.uneven * self.z(name[live], STREAM_PORT, np.int64(side + 2), np.int64(k), np.int64(1))), 0.25, 3.0)
                gap = r.every * size * u
                if k == 0:
                    gap = gap * self.u(name[live], STREAM_PORT, np.int64(side + 2), np.int64(k), np.int64(2))
                s[live] += gap
                on = s[live] < length[live]
                live = live[on]
                if len(live):
                    node = by[np.minimum(np.searchsorted(line, live * 1e4 + s[live]), end[live] - 1)]
                    found.append(np.column_stack([live, node, np.full(len(live), side), np.full(len(live), k)]))
                k += 1
        if not found:
            return
        path, node, side, k = np.concatenate(found).T
        # two that face each other nearly at one place: the later one goes
        order = np.lexsort((d.far[node], path))
        path, node, side, k = path[order], node[order], side[order], k[order]
        gap = np.diff(d.far[node])
        clash = (np.diff(path) == 0) & (gap < 0.22 * r.every) & (np.diff(side) != 0)
        keep = np.ones(len(path), dtype=bool)
        keep[1:] = ~clash
        path, node, side, k = path[keep], node[keep], side[keep], k[keep]
        own = tissue.hash_u64(name[path], STREAM_CHILD, side + 2, k)
        lumen = 2.0 * d.radius[node]
        long = self.planned(r.per_lumen * lumen, self.u(own, STREAM_WAY, np.int64(1)))
        turn = side * self.leaving(long, self.z(own, STREAM_WAY, np.int64(2)))
        t = d.tangent[node]
        heading = np.arctan2(t[:, 1], t[:, 0]) + turn
        out = d.radius[node] + 0.001
        at = d.xy[node] + out[:, None] * np.column_stack([np.cos(heading), np.sin(heading)])
        whole = (np.hypot(t[:, 0], t[:, 1]) > 0.5) & (d.xy[node, 0] > self.box[0]) & (d.xy[node, 0] < self.box[1])
        whole &= (d.xy[node, 1] > self.box[2]) & (d.xy[node, 1] < self.box[3])
        whole &= self.allowed(at[:, 0], at[:, 1])
        n = int(whole.sum())
        self.record["ports_on_vessels"] = n
        self.push(
            at_x=at[whole, 0], at_y=at[whole, 1], heading=heading[whole], before=np.full(n, _NONE), foot=node[whole],
            long=long[whole], generation=np.ones(n, dtype=np.int64), run=np.zeros(n, dtype=bool), name=own[whole],
        )

    # --- filling
    def fill(self) -> None:
        """Branches into the widest free places, the longest first."""
        r, d = self.rule, self.drawn
        if r.fill_long <= 0.0:
            return
        kids = np.flatnonzero(d.has)
        parts = np.maximum(1, np.ceil(d.long[kids] / 0.006)).astype(int)
        row = np.repeat(kids, parts)
        u = (np.arange(len(row)) - np.repeat(np.cumsum(parts) - parts, parts) + 0.5) / np.repeat(parts, parts)
        dense_xy = d.xy[row] + u[:, None] * (d.xy[d.parent[row]] - d.xy[row])
        dense_r, dense_v = d.radius[row], d.vtype[row]
        high, k = r.fill_long, 0
        self.record["filling"] = 0
        while high > r.fill_short * 1.001:
            low = max(high * r.fill_ratio, r.fill_short)
            here = np.flatnonzero(self.branch[: self.count] >= 0)
            foot = self.entry("foot")[self.branch[here]].astype(np.int64) if len(here) else here
            fields = {}
            for v in (ARTERY, VEIN):
                mine = d.vtype[foot] == v if len(here) else np.zeros(0, dtype=bool)
                xy = np.concatenate([dense_xy[dense_v == v], self.xy[here][mine]])
                rad = np.concatenate([dense_r[dense_v == v], np.full(int(mine.sum()), 0.005)])
                fields[v] = self.raster.far(xy[:, 0], xy[:, 1], rad)
            w = self._fill_ports(low, high, k)
            if w is not None:
                self.record["filling"] += self._grow_long(w, fields, low)
            high, k = low, k + 1

    def _dense(self) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """Places 6 um apart on the drawn vessels: where, the radius, the kind, the node."""
        d = self.drawn
        kids = np.flatnonzero(d.has)
        parts = np.maximum(1, np.ceil(d.long[kids] / 0.006)).astype(int)
        row = np.repeat(kids, parts)
        u = (np.arange(len(row)) - np.repeat(np.cumsum(parts) - parts, parts) + 0.5) / np.repeat(parts, parts)
        return d.xy[row] + u[:, None] * (d.xy[d.parent[row]] - d.xy[row]), d.radius[row], d.vtype[row], row

    def cover(self) -> None:
        """A place that lies far from every vessel gets a branch: the farthest first, of the kind
        that is the farther away, and of the other where that comes to nothing."""
        r, d = self.rule, self.drawn
        if r.fill_farthest <= 0.0:
            return
        dense_xy, dense_r, dense_v, _ = self._dense()
        self.record["covering"] = 0
        tried: list[tuple[float, float]] = []
        ras = self.raster
        cx = ras.x0 + (np.arange(ras.mx) + 0.5) * COARSE
        cy = ras.y0 + (np.arange(ras.my) + 0.5) * COARSE
        for k in range(r.fill_rounds):
            here = np.flatnonzero(self.branch[: self.count] >= 0)
            foot = self.entry("foot")[self.branch[here]].astype(np.int64) if len(here) else here
            fields, trees, nodes = {}, {}, {}
            for v in (ARTERY, VEIN):
                mine = d.vtype[foot] == v if len(here) else np.zeros(0, dtype=bool)
                xy = np.concatenate([dense_xy[dense_v == v], self.xy[here][mine]])
                fields[v] = ras.far(xy[:, 0], xy[:, 1], np.concatenate([dense_r[dense_v == v], np.full(int(mine.sum()), 0.005)]))
                of = np.flatnonzero((d.vtype == v) & d.has)
                nodes[v] = (np.concatenate([d.xy[of], self.xy[here][mine]]), np.concatenate([of, here[mine]]), len(of))
                trees[v] = cKDTree(nodes[v][0])
            both = np.minimum(fields[ARTERY], fields[VEIN])
            i, j = np.nonzero(both[::3, ::3] > r.fill_farthest)
            i, j = 3 * i, 3 * j
            q, value = np.column_stack([cx[i], cy[j]]), both[i, j]
            ok = self.allowed(q[:, 0], q[:, 1]) & (self.from_rim(q) > r.rim_keep + 0.05)
            q, value, i, j = q[ok], value[ok], i[ok], j[ok]
            if not len(q):
                break
            order = np.lexsort((q[:, 1], q[:, 0], -np.round(value, 4)))
            free = np.ones(len(q), dtype=bool)
            near = cKDTree(q)
            some = []
            for m in order.tolist():
                if free[m]:
                    some.append(m)
                    free[near.query_ball_point(q[m], 2.2 * r.fill_farthest)] = False
            goal, i, j = q[some], i[some], j[some]
            again = np.zeros(len(goal), dtype=bool)
            if tried:
                again = cKDTree(np.array(tried)).query(goal)[0] < 0.06
            one, two = fields[ARTERY][i, j], fields[VEIN][i, j]
            kind = np.where(one >= two, ARTERY, VEIN)
            kind = np.where(np.maximum(one, two) > 1.2, 3 - kind, kind)
            kind = np.where(again & (k % 2 == 1), 3 - kind, kind)
            w = dict(at=[], heading=[], before=[], foot=[], long=[], name=[], goal=[], first=[])
            for m in range(len(goal)):
                xy, number, own = nodes[int(kind[m])]
                far, s = trees[int(kind[m])].query(goal[m])
                n = int(number[s])
                if s < own:
                    along, f, before, out = math.atan2(d.tangent[n, 1], d.tangent[n, 0]), n, _NONE, d.radius[n] + 0.001
                else:
                    along, f, before, out = float(self.heading[n]), int(self.entry("foot")[self.branch[n]]), n, 0.0
                to = math.atan2(goal[m, 1] - xy[s, 1], goal[m, 0] - xy[s, 0])
                off = float(_wrap(np.array(to - along)))
                off = math.copysign(min(max(abs(off), math.radians(28.0)), math.radians(80.0)), off if off else 1.0)
                gx, gy = tissue.cell_names(goal[m : m + 1, 0], goal[m : m + 1, 1], 0.01)
                w["name"].append(tissue.hash_u64(self.key, STREAM_CHILD, gx, gy, np.int64(kind[m]), np.int64(80 + k))[0])
                w["at"].append(xy[s] + out * np.array([math.cos(along + off), math.sin(along + off)]))
                w["heading"].append(along + off)
                w["first"].append(to)
                w["before"].append(before)
                w["foot"].append(f)
                w["long"].append(1.15 * far + 0.9 * r.fill_farthest)
                w["goal"].append(goal[m])
                tried.append((float(goal[m, 0]), float(goal[m, 1])))
            whole = {key: np.array(value) for key, value in w.items()}
            by = np.argsort(whole["name"], kind="stable")
            whole = {key: value[by] for key, value in whole.items()}
            whole["generation"] = np.ones(len(by), dtype=np.int64)
            ok = self.allowed(whole["at"][:, 0], whole["at"][:, 1])
            whole = {key: value[ok] for key, value in whole.items()}
            if len(whole["long"]):
                self.record["covering"] += self._grow_long(whole, fields, whole["long"], 0.35 * r.fill_farthest)

    def _fill_ports(self, low: float, high: float, k: int) -> dict[str, np.ndarray] | None:
        """Where branches of a class of lengths may leave: at even distances, moved by a hash,
        along both sides of the drawn vessels and of the branches that fill."""
        r, d = self.rule, self.drawn
        every = r.fill_every * high
        found = []
        # the drawn vessels, path by path
        by = np.lexsort((d.far, d.top))
        top, far = d.top[by], d.far[by]
        paths, start = np.unique(top, return_index=True)
        end = np.append(start[1:], len(top))
        cx, cy = tissue.cell_names(d.xy[paths, 0], d.xy[paths, 1])
        name = tissue.hash_u64(self.key, STREAM_PORT, cx, cy, d.vtype[paths], np.int64(31))
        line = np.arange(len(paths)).repeat(end - start) * 1e4 + far
        for side in (1, -1):
            many = np.maximum(np.floor(far[end - 1] / every).astype(int) + 1, 1)
            path = np.repeat(np.arange(len(paths)), many)
            m = np.arange(len(path)) - np.repeat(np.cumsum(many) - many, many)
            u = self.u(name[path], STREAM_PORT, np.int64(side + 2), m.astype(np.int64), np.int64(40 + k))
            s = (m + u) * every
            ok = s < far[end - 1][path]
            path, m, s = path[ok], m[ok], s[ok]
            node = by[np.minimum(np.searchsorted(line, path * 1e4 + s), end[path] - 1)]
            own = tissue.hash_u64(name[path], STREAM_CHILD, np.int64(side + 2), m.astype(np.int64), np.int64(60 + k))
            t = d.tangent[node]
            found.append((
                d.xy[node], np.arctan2(t[:, 1], t[:, 0]), np.full(len(node), side), np.full(len(node), _NONE), node,
                r.fill_per_lumen * 2.0 * d.radius[node], own, d.radius[node] + 0.001, np.hypot(t[:, 0], t[:, 1]) > 0.5,
            ))
        # the branches that fill already and the ends that went on
        if self.branches:
            whole = self.entry("long")
            fills = np.flatnonzero(self.entry("fills") & (whole > 1.15 * low / r.of_host))
            at = np.flatnonzero(np.isin(self.branch[: self.count], fills))
            if len(at):
                at = at[np.argsort(self.branch[at], kind="stable")]
                of = self.branch[at]
                first = np.flatnonzero(np.append(True, of[1:] != of[:-1]))
                size = np.diff(np.append(first, len(of)))
                bname = self.entry("name")[of[first]]
                for side in (1, -1):
                    many = np.maximum(np.floor(size * r.step / every).astype(int) + 1, 1)
                    b = np.repeat(np.arange(len(first)), many)
                    m = np.arange(len(b)) - np.repeat(np.cumsum(many) - many, many)
                    u = self.u(bname[b], STREAM_PORT, np.int64(side + 2), m.astype(np.int64), np.int64(40 + k))
                    s = ((m + u) * every / r.step).astype(np.int64)
                    ok = (s >= 4) & (s < size[b])
                    b, m, s = b[ok], m[ok], s[ok]
                    node = at[first[b] + s]
                    own = tissue.hash_u64(bname[b], STREAM_CHILD, np.int64(side + 2), m.astype(np.int64), np.int64(60 + k))
                    left = whole[of[first[b]]] - s * r.step
                    found.append((
                        self.xy[node], self.heading[node], np.full(len(node), side), node,
                        self.entry("foot")[of[first[b]]].astype(np.int64), r.of_host * np.maximum(left, 0.6 * whole[of[first[b]]]), own,
                        np.zeros(len(node)), np.ones(len(node), dtype=bool),
                    ))
        xy, along, side, before, foot, most, own, out, ok = (np.concatenate([f[q] for f in found]) for q in range(9))
        long = low * (high / low) ** self.u(own, STREAM_WAY, np.int64(1))
        ok &= most >= low
        long = np.minimum(long, np.maximum(most, low))
        heading = along + side * np.radians(np.clip(r.fill_leave + r.leave_sd * self.z(own, STREAM_WAY, np.int64(2)), 24.0, 90.0))
        at = xy + out[:, None] * np.column_stack([np.cos(heading), np.sin(heading)])
        ok &= (at[:, 0] > self.box[0]) & (at[:, 0] < self.box[1]) & (at[:, 1] > self.box[2]) & (at[:, 1] < self.box[3])
        ok &= self.allowed(at[:, 0], at[:, 1]) & (self.from_rim(at) > r.rim_bare)
        if not ok.any():
            return None
        order = np.flatnonzero(ok)[np.argsort(own[ok], kind="stable")]
        n = len(order)
        return dict(
            at=at[order], heading=heading[order], before=before[order], foot=foot[order], long=long[order], name=own[order],
            generation=np.ones(n, dtype=np.int64),
        )

    def _grow_long(
        self, w: dict[str, np.ndarray], fields: dict[int, np.ndarray], low: float | np.ndarray, apart_by: float | None = None
    ) -> int:
        """Branches of one class of lengths, all at the same time, each in the middle of the free
        place before it, or towards its goal. One that comes too near to anything ends there; the
        short go."""
        r, d = self.rule, self.drawn
        n = len(w["long"])
        branch = self.new_branches(
            foot=w["foot"], run=np.zeros(n, dtype=bool), sent=np.zeros(n, dtype=bool), generation=w["generation"],
            name=w["name"], long=w["long"], fills=np.ones(n, dtype=bool),
        )
        kind = d.vtype[w["foot"]]
        clear = r.fill_apart * w["long"] if apart_by is None else np.full(n, apart_by)
        at, heading, last = w["at"].copy(), w["heading"].copy(), w["before"].copy()
        first, bend = w["first"].copy() if "first" in w else heading.copy(), np.zeros(n)
        steps, live = np.zeros(n, dtype=np.int64), np.arange(n)
        most = np.radians(r.fill_turn)
        held = self.bends(w["long"])
        reach = np.zeros(n, dtype=bool)
        if r.fill_reach > 0.0 and "goal" not in w:
            reach = self.u(w["name"], STREAM_WAY, np.int64(31)) < r.fill_reach
        limit = w["long"] * np.where(reach, 1.6, 1.0)
        mates_xy, mates_of = [], []

        def apart(q: np.ndarray, some: np.ndarray) -> np.ndarray:
            """The room at places for the branches ``some``, in units of what each keeps."""
            one, two = (self.raster.read(fields[v], q) for v in (ARTERY, VEIN))
            same = np.where(kind[some] == ARTERY, one, two)
            other = np.where(kind[some] == ARTERY, two, one)
            at_wall = np.where(other >= 0.010, 9.0, -9.0)
            return np.minimum(same / r.fill_same, np.where(reach[some], at_wall, other * r.fill_same))

        turn_number = 0
        there_ = np.zeros(n, dtype=bool)  # whether it has come to its goal
        tree, of = None, None
        while len(live):
            gone = steps[live] * r.step
            c = clear[live]
            wind = np.radians(r.wind) * r.wind_long
            bend[live] = r.keep * bend[live] + wind * self.z(w["name"][live], STREAM_WAY, steps[live], np.int64(3))
            h = heading[live] + bend[live]
            # into the open: what lies to the two sides ahead
            look = np.clip(0.55 * c, 0.03, 0.12)
            sides = []
            for sign in (1, -1):
                q = at[live] + look[:, None] * np.column_stack([np.cos(h + sign * 0.8), np.sin(h + sign * 0.8)])
                sides.append(np.minimum(apart(q, live), 1.4 * c))
            h = h + np.clip(0.30 * (sides[0] - sides[1]) / c, -0.16, 0.16)
            if "goal" in w:
                to = w["goal"][live] - at[live]
                there_[live] |= np.hypot(to[:, 0], to[:, 1]) < 0.10
                on = ~there_[live]
                aim = np.arctan2(to[:, 1], to[:, 0])
                h = h + np.where(on, 0.12 * _wrap(aim - h), 0.5 * r.back * _wrap(first[live] - h))
                first[live] = np.where(on, aim, first[live])
            else:
                h = h + 0.5 * r.back * _wrap(first[live] - h)
            h = heading[live] + np.clip(h - heading[live], -held[live], held[live])
            off = _wrap(h - first[live])
            h = np.where(np.abs(off) > most, first[live] + np.sign(off) * most, h)
            q = at[live] + r.step * np.column_stack([np.cos(h), np.sin(h)])
            need = np.minimum(c, 0.38 * gone) - 0.003
            ok = (apart(q, live) >= need) & self.allowed(q[:, 0], q[:, 1])
            ok &= np.hypot(*(q - d.xy[w["foot"][live]]).T) <= r.farthest
            ok &= self.from_rim(q) > r.rim_keep
            ok |= gone == 0.0
            # mates of the class: those that were laid until a few steps ago, and those of this step
            if tree is not None:
                away, j = tree.query(q, k=8, distance_upper_bound=float(c.max()))
                there = np.isfinite(away)
                mine = of[np.minimum(j, len(of) - 1)] == live[:, None]
                near = np.where(there & ~mine, away, 9.0).min(axis=1)
                ok &= (near >= np.minimum(c, 0.5 * gone)) | (gone < 0.03)
            some = np.flatnonzero(ok)
            if len(some) > 1:
                pairs = cKDTree(q[some]).query_pairs(float(c[some].max()), output_type="ndarray")
                if len(pairs):
                    a, b = some[pairs[:, 0]], some[pairs[:, 1]]
                    swap = w["name"][live[a]] > w["name"][live[b]]
                    a, b = np.where(swap, b, a), np.where(swap, a, b)
                    near = np.hypot(*(q[a] - q[b]).T) < np.minimum(c[b], 0.5 * gone[b])
                    ok[b[near]] = False
            go = live[ok]
            ids = self.lay(q[ok], last[go], branch[go], h[ok])
            at[go], heading[go], last[go] = q[ok], h[ok], ids
            steps[go] += 1
            mates_xy.append(q[ok])
            mates_of.append(go)
            turn_number += 1
            if turn_number % 4 == 0:
                keep_xy, of = np.concatenate(mates_xy), np.concatenate(mates_of)
                tree = cKDTree(keep_xy)
            live = go[steps[go] * r.step < limit[go]]
        short = steps * r.step < r.fill_least * low
        nodes = np.flatnonzero(np.isin(self.branch[: self.count], branch[short]) & (self.branch[: self.count] >= 0))
        if len(nodes):
            self.raster.take(nodes, self.xy[nodes])
            self.branch[nodes] = _NONE
        # what is left is as long as it grew
        whole = self.entry("long")
        whole[branch] = steps * r.step
        self.entry("fills")[branch[short]] = False
        return int((~short).sum())

    def children_of_the_filling(self) -> None:
        """The branches that fill send branches of the law."""
        r = self.rule
        if not self.branches:
            return
        fills = np.flatnonzero(self.entry("fills"))
        if not len(fills):
            return
        ids = np.flatnonzero(np.isin(self.branch[: self.count], fills))
        by = ids[np.argsort(self.branch[ids], kind="stable")]
        first = np.searchsorted(self.branch[by], fills)
        steps = np.bincount(np.searchsorted(fills, self.branch[by]), minlength=len(fills))
        long = self.entry("long")[fills]
        self._children(
            self.entry("name")[fills], self.entry("foot")[fills].astype(np.int64), np.ones(len(fills), dtype=np.int64), steps,
            np.maximum(long, steps * r.step) + 0.12, np.zeros(len(fills), dtype=bool), by, first, r.every_branch, 0.0, 1.0,
        )
        if r.fill_fan <= 0.0:
            return
        last = by[first + steps - 1]
        name = self.entry("name")[fills]
        for sign in (1, -1):
            own = tissue.hash_u64(name, STREAM_CHILD, np.int64(14), np.int64(sign + 2))
            deg = r.fork_deg_low + (r.fork_deg_high - r.fork_deg_low) * self.u(own, STREAM_WAY, np.int64(6))
            n = len(last)
            self.push(
                at_x=self.xy[last, 0], at_y=self.xy[last, 1], heading=self.heading[last] + sign * np.radians(deg), before=last,
                foot=self.entry("foot")[fills].astype(np.int64), long=r.fill_fan * (0.6 + 0.8 * self.u(own, STREAM_WAY, np.int64(5))),
                generation=np.full(n, 2, dtype=np.int64), run=np.zeros(n, dtype=bool), name=own,
            )

    # --- growth of one class
    def grow(self, w: dict[str, np.ndarray]) -> None:
        r = self.rule
        n = len(w["long"])
        order = np.argsort(w["name"], kind="stable")  # no result hangs on the order of the queue
        w = {k: v[order] for k, v in w.items()}
        live = dict(w)
        live["branch"] = self.new_branches(
            foot=w["foot"], run=w["run"], sent=np.zeros(n, dtype=bool), generation=w["generation"], name=w["name"]
        )
        live["port"] = np.column_stack([w["at_x"], w["at_y"]])
        live["at"] = live["port"].copy()
        live["first"] = w["aim"].copy() if "aim" in w else w["heading"].copy()
        live.pop("aim", None)
        live["last"] = w["before"].copy()
        live["hangs"] = w["before"] >= 0
        for k in ("at_x", "at_y", "before"):
            del live[k]
        live["steps"] = np.zeros(n, dtype=np.int64)
        live["bend"] = np.zeros(n)
        live["fork"] = self._forks(live)
        done: list[tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]] = []
        while len(live["long"]):
            gone = live["steps"] * r.step
            wind = np.radians(r.wind) * (1.0 - (1.0 - r.wind_long) * self.share(live["long"]))
            live["bend"] = r.keep * live["bend"] + wind * self.z(live["name"], STREAM_WAY, live["steps"], np.int64(3))
            heading = live["heading"] + live["bend"]
            far = gone > 0.028
            if far.any():
                h, at = live["heading"][far], live["at"][far]
                sides = []
                for sign in (1, -1):
                    look = at + 0.026 * np.column_stack([np.cos(h + sign * 0.75), np.sin(h + sign * 0.75)])
                    sides.append(np.clip(self.raster.read(self.raster.field, look), 0.0, 0.07))
                heading[far] += r.room * (sides[0] - sides[1]) / 0.07
            heading += r.back * _wrap(live["first"] - live["heading"])
            held = self.bends(live["long"])
            heading = live["heading"] + np.clip(heading - live["heading"], -held, held)
            off = _wrap(heading - live["first"])
            most = np.radians(np.where(live["run"], r.turn_run, r.turn))
            over = np.abs(off) > most
            heading = np.where(over, live["first"] + np.sign(off) * most, heading)
            live["bend"] = np.where(over, 0.0, live["bend"])
            step = live["at"] + r.step * np.column_stack([np.cos(heading), np.sin(heading)])
            clear = r.clear_short + (r.clear_long - r.clear_short) * self.share(live["long"])
            clear = np.where(live["run"], np.maximum(clear, r.run_clear), clear)
            # near its port a branch lies within the clearance of its own vessel
            need = np.where(live["run"], 0.8 * gone - self.drawn.radius[live["foot"]], 0.35 * gone) - 0.003
            need = np.minimum(clear, need)

            def free(at: np.ndarray, some: np.ndarray) -> np.ndarray:
                room = np.minimum(
                    self.raster.read(self.raster.wall, at),
                    self.near_others(at, live["branch"][some], live["port"][some], live["hangs"][some]),
                )
                room = np.minimum(room, self.from_rim(at) - max(r.rim_keep - 0.03, 0.0))
                return ((room >= need[some]) | (gone[some] == 0.0)) & self.allowed(at[:, 0], at[:, 1])

            home = self.drawn.xy[live["foot"]]
            ok = free(step, np.arange(len(step)))
            for turn in (0.35, -0.35, 0.75, -0.75):
                aside = turn * np.minimum(1.0, 3.3 * held)
                shut = np.flatnonzero(~ok & (np.abs(_wrap(heading + aside - live["first"])) <= most + 0.35))
                if not len(shut):
                    break
                way = heading[shut] + aside[shut]
                at = live["at"][shut] + r.step * np.column_stack([np.cos(way), np.sin(way)])
                found = shut[free(at, shut)]
                good = np.isin(shut, found)
                step[found], heading[found], ok[found] = at[good], way[good], True
                live["bend"][found] = 0.0
            ok &= np.hypot(*(step - home).T) <= r.farthest
            # two that step to one place: the one of the lower name goes on
            some = np.flatnonzero(ok)
            if len(some) > 1:
                pairs = cKDTree(step[some]).query_pairs(float(need[some].max()), output_type="ndarray")
                if len(pairs):
                    a, b = some[pairs[:, 0]], some[pairs[:, 1]]
                    a, b = np.where(live["name"][a] < live["name"][b], a, b), np.where(live["name"][a] < live["name"][b], b, a)
                    near = np.hypot(*(step[a] - step[b]).T) - 0.004 < need[b]
                    near &= (live["steps"][b] > 0) & (np.hypot(*(live["port"][a] - live["port"][b]).T) > 1e-9)
                    ok[b[near]] = False
            ids = np.full(len(ok), _NONE)
            ids[ok] = self.lay(step[ok], live["last"][ok], live["branch"][ok], heading[ok])
            live["at"][ok], live["heading"][ok], live["last"][ok] = step[ok], heading[ok], ids[ok]
            live["steps"][ok] += 1
            gone = live["steps"] * r.step
            forked = ok & (gone >= live["fork"])
            over = ~ok | forked | (gone >= live["long"])
            if over.any():
                fin = np.flatnonzero(over)
                done.append((live["branch"][fin], live["steps"][fin], live["long"][fin], forked[fin]))
                arms = self._arms({k: v[np.flatnonzero(forked)] for k, v in live.items()}) if forked.any() else None
                live = {k: v[~over] for k, v in live.items()}
                if arms is not None:
                    live = {k: np.concatenate([live[k], arms[k]]) for k in live}
        self._finish(done, w)

    def _forks(self, live: dict[str, np.ndarray]) -> np.ndarray:
        r = self.rule
        may = (live["long"] >= r.fork_from) & (live["generation"] < r.generations)
        u = self.u(live["name"], STREAM_WAY, np.int64(4))
        return np.where(may, live["long"] * (r.fork_low + (r.fork_high - r.fork_low) * u), 9.0)

    def _arms(self, f: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
        r = self.rule
        left = np.maximum(f["long"] - f["steps"] * r.step, 0.0)
        out = []
        for sign, low, high in ((1, 0.80, 1.15), (-1, 0.45, 0.95)):
            name = tissue.hash_u64(f["name"], STREAM_CHILD, np.int64(sign + 2), np.int64(0))
            much = low + (high - low) * self.u(name, STREAM_WAY, np.int64(5))
            deg = r.fork_deg_low + (r.fork_deg_high - r.fork_deg_low) * self.u(name, STREAM_WAY, np.int64(6))
            flip = np.where(self.u(f["name"], STREAM_WAY, np.int64(7)) < 0.5, 1.0, -1.0)
            heading = f["heading"] + flip * sign * np.radians(deg)
            long = np.maximum(much * np.maximum(left, 0.35 * f["long"]), 0.045)
            n = len(long)
            one = dict(
                heading=heading, foot=f["foot"], long=long, generation=f["generation"] + 1, run=np.zeros(n, dtype=bool),
                name=name, port=f["at"].copy(), at=f["at"].copy(), first=heading.copy(), last=f["last"].copy(),
                hangs=np.ones(n, dtype=bool), steps=np.zeros(n, dtype=np.int64), bend=np.zeros(n),
            )
            one["branch"] = self.new_branches(
                foot=f["foot"], run=one["run"], sent=np.zeros(n, dtype=bool), generation=one["generation"], name=name
            )
            one["fork"] = self._forks(one)
            out.append(one)
        return {k: np.concatenate([out[0][k], out[1][k]]) for k in out[0]}

    def _finish(self, done: list[tuple[np.ndarray, ...]], w: dict[str, np.ndarray]) -> None:
        """Ways that stayed too short go; the others send branches of their own."""
        r = self.rule
        branch, steps, long, forked = (np.concatenate([d[k] for d in done]) for k in range(4))
        run = self.entry("run")[branch]
        least = np.where(run, 0.016, np.maximum(0.040, 0.22 * long))
        short = steps * r.step < least
        # what carries a fork stays whatever its length, and so does an arm that was laid
        short &= ~forked
        nodes = np.flatnonzero(np.isin(self.branch[: self.count], branch[short]) & (self.branch[: self.count] >= 0))
        if len(nodes):
            # a branch of which another hangs is not taken: none hangs on one that is not finished
            self.raster.take(nodes, self.xy[nodes])
            self.branch[nodes] = _NONE
        stay = ~short
        branch, steps, long, forked = branch[stay], steps[stay], long[stay], forked[stay]
        generation = self.entry("generation")[branch]
        may = generation < r.generations
        branch, steps, long, forked, generation = (v[may] for v in (branch, steps, long, forked, generation))
        if not len(branch):
            return
        name, foot = self.entry("name")[branch], self.entry("foot")[branch]
        ids = np.flatnonzero(np.isin(self.branch[: self.count], branch))
        by = ids[np.argsort(self.branch[ids], kind="stable")]
        first = np.searchsorted(self.branch[by], branch)
        self._children(name, foot, generation, steps, long, forked, by, first, r.every_branch, 0.012, 1.0)

    def _children(
        self, name: np.ndarray, foot: np.ndarray, generation: np.ndarray, steps: np.ndarray, long: np.ndarray,
        forked: np.ndarray, by: np.ndarray, first: np.ndarray, every: float, end: float, uneven: float,
    ) -> None:
        r = self.rule
        total = steps * r.step
        left = np.maximum(long - total, 0.0)
        s = every * (0.5 + 1.1 * self.u(name, STREAM_CHILD, np.int64(9), np.int64(0)))
        side = np.where(self.u(name, STREAM_CHILD, np.int64(9), np.int64(1)) < 0.5, 1.0, -1.0)
        live, k = np.arange(len(name)), 0
        while True:
            live = live[s[live] < total[live] - end]
            if not len(live):
                break
            at = np.minimum((s[live] / r.step).astype(np.int64), steps[live] - 1)
            node = by[first[live] + at]
            ahead = np.where(forked[live], total[live] + 0.5 * left[live], long[live]) - s[live]
            most = r.of_host * np.maximum(ahead, 0.4 * long[live])
            own = tissue.hash_u64(name[live], STREAM_CHILD, np.int64(10), np.int64(k))
            size = self.planned(most, self.u(own, STREAM_WAY, np.int64(1)))
            ok = most > r.shortest
            turn = side[live] * self.leaving(size, self.z(own, STREAM_WAY, np.int64(2)))
            if ok.any():
                q = node[ok]
                n = len(q)
                self.push(
                    at_x=self.xy[q, 0], at_y=self.xy[q, 1], heading=(self.heading[q] + turn[ok]), before=q, foot=foot[live][ok],
                    long=size[ok], generation=generation[live][ok] + 1, run=np.zeros(n, dtype=bool), name=own[ok],
                )
            stay = self.u(own, STREAM_WAY, np.int64(8)) < 0.72
            side[live] = np.where(stay, -side[live], side[live])
            gap = np.clip(np.exp(r.uneven * uneven * self.z(own, STREAM_WAY, np.int64(9))), 0.3, 3.5)
            s[live] += every * gap
            k += 1

    # --- the dark centre
    def to_the_rim(self) -> np.ndarray:
        """Ends near the rim go on to it, the nearest first; then the longest stretches of rim to
        which nothing comes get a branch each. Returns the ends that went on."""
        d, r = self.drawn, self.rule
        went: list[int] = []
        ends = d.ends
        far, at = self.rim_tree.query(d.xy[ends])
        n = len(self.rim)
        around = n * float(np.hypot(*(self.rim[1] - self.rim[0])))
        for k in np.argsort(far, kind="stable").tolist():
            v = int(ends[k])
            if far[k] >= r.rim_ends:
                break
            t = d.tangent[v]
            ahead = int(self.rim_tree.query(d.xy[v] + 0.6 * far[k] * t)[1])
            for aside in (0.0, 1.15, -1.15):
                goal = self.rim[(ahead + int(round(aside * r.rim_apart / around * n))) % n]
                if any(math.hypot(x - goal[0], y - goal[1]) < r.rim_apart for x, y, _ in self.tips):
                    continue
                if self._arriving(d.xy[v].copy(), math.atan2(t[1], t[0]), goal, v, True):
                    went.append(v)
                    break
        places = [int(self.rim_tree.query((x, y))[1]) for x, y, _ in self.tips]
        kinds = [k for _, _, k in self.tips]
        near = np.flatnonzero(np.hypot(*(d.xy - self.rim.mean(axis=0)).T) < 2.0)
        away, j = self.rim_tree.query(d.xy[near])
        for v, p in zip(near[away - d.radius[near] < 0.022].tolist(), j[away - d.radius[near] < 0.022].tolist()):
            places.append(int(p))
            kinds.append(int(d.vtype[v]))
        centre = self.rim.mean(axis=0)
        for turn in range(18):
            if not places:
                break
            order = np.argsort(places, kind="stable")
            here = np.array(places)[order]
            gap = np.diff(np.append(here, here[0] + n))
            k = int(np.argmax(gap))
            if gap[k] * around / n < r.rim_gap:
                break
            u = [float(self.u(self.key, STREAM_WAY, np.int64(turn), np.int64(q), np.int64(11))) for q in range(2)]
            goal_at = int(here[k] + gap[k] * (0.5 + r.rim_aside * (u[0] - 0.5))) % n
            goal = self.rim[goal_at]
            beside = [kinds[order[k]], kinds[order[(k + 1) % len(order)]]]
            out = (goal - centre) / np.hypot(*(goal - centre))
            sent = np.flatnonzero(self.entry("sent")[self.branch[: self.count]]) if self.count else np.zeros(0, dtype=np.int64)
            sent = sent[self.rim_tree.query(self.xy[sent])[0] > r.rim_bare] if len(sent) else sent
            from_xy = np.concatenate([d.xy[near], self.xy[sent]])
            foot = np.concatenate([near, self.entry("foot")[self.branch[sent]].astype(np.int64)]) if len(sent) else near
            along = np.concatenate([np.arctan2(d.tangent[near, 1], d.tangent[near, 0]), self.heading[sent]])
            way = goal - from_xy
            long = np.hypot(way[:, 0], way[:, 1])
            off = _wrap(np.arctan2(way[:, 1], way[:, 0]) - along)
            can = (long >= r.rim_from_low) & (long <= r.rim_from_high) & (-(way @ out) >= 0.35 * long)
            can &= np.abs(off) < np.radians(100.0)
            cost = long + 0.16 * np.array([beside.count(int(q)) for q in d.vtype[foot]]) + 0.10 * np.maximum(np.abs(off) - 0.6, 0.0)
            done, v = False, _NONE
            for _ in range(4):
                if not can.any():
                    break
                m = int(np.argmin(np.where(can, cost, 99.0)))
                v = int(foot[m])
                turn_off = math.copysign(min(max(abs(float(off[m])), math.radians(24.0)), math.radians(80.0)), float(off[m]))
                heading = float(along[m]) + turn_off
                hang = _NONE if m < len(near) else int(sent[m - len(near)])
                start = from_xy[m] + (d.radius[v] + 0.001 if hang < 0 else 0.0) * np.array([math.cos(heading), math.sin(heading)])
                done = self._arriving(start, heading, goal, v, False, hang)
                if done:
                    break
                can &= np.hypot(*(from_xy - from_xy[m]).T) > 0.08  # elsewhere then
            places.append(int(self.rim_tree.query(self.tips[-1][:2])[1]) if done else goal_at)
            kinds.append(int(d.vtype[v]) if v >= 0 else 0)
        return np.array(went, dtype=np.int64)

    def _arriving(self, at: np.ndarray, heading: float, goal: np.ndarray, foot: int, run: bool, hang: int = _NONE) -> bool:
        r, d = self.rule, self.drawn
        cx, cy = tissue.cell_names(np.array([at[0]]), np.array([at[1]]))
        name = tissue.hash_u64(self.key, STREAM_CHILD, cx, cy, d.vtype[foot : foot + 1], np.int64(12))
        number = np.array([self.branches])
        port, far = at.copy(), float(np.hypot(*(goal - at)))
        near = self.walls
        ways, turns, bend, gone, reached = [], [], 0.0, 0.0, False
        steps = int((1.7 * far + 0.06) / r.step)
        z = self.z(np.repeat(name, steps + 1), STREAM_WAY, np.arange(steps + 1), np.int64(3))
        first_off = abs(float(_wrap(np.array(math.atan2(goal[1] - at[1], goal[0] - at[0]) - heading))))

        def room(q: np.ndarray) -> float:
            one, other = near.query(q, k=6)
            foot_near = 0.03 + d.radius[foot] + 0.02
            away = 9.0
            for a, b in zip(one.tolist(), other.tolist()):
                if math.hypot(*(d.xy[b] - d.xy[foot])) >= foot_near:
                    away = min(away, a - d.radius[b])
            others = self.near_others(q[None], number, port[None], np.array([hang >= 0]))[0]
            return min(away, float(others))

        for k in range(steps):
            rim_far, j = self.rim_tree.query(at)
            if rim_far < 0.0075:
                reached = True
                break
            aim = goal if float(np.hypot(*(goal - at))) > 0.05 else self.rim[j]
            to_it = math.atan2(aim[1] - at[1], aim[0] - at[0])
            off = float(_wrap(np.array(to_it - heading)))
            bend = r.keep * bend + math.radians(0.45 * r.wind) * float(z[k])
            pull = r.rim_pull * min(1.0, 0.30 / max(float(np.hypot(*(goal - at))), 0.05))
            held = r.step / (0.5 * r.curve_long) if r.curve_long > 0.0 and rim_far > 0.05 else 9.0
            heading += min(max(bend + min(max(pull * off, -0.3), 0.3), -held), held)
            # how far it may point beside its goal: as far as it began, and less from step to step
            most = max(math.radians(r.rim_turn), first_off - 2.0 * gone)
            found = None
            for turn in (0.0, 0.3, -0.3, 0.6, -0.6, 0.95, -0.95):
                more = turn * min(1.0, 3.3 * held)
                if abs(float(_wrap(np.array(heading + more - to_it)))) > most:
                    continue
                q = at + r.step * np.array([math.cos(heading + more), math.sin(heading + more)])
                if room(q) >= min(r.rim_clear, 0.35 * gone + 0.004):
                    found = more
                    break
            if found is None or float(np.hypot(*(at - d.xy[foot]))) > r.farthest - r.step:
                break
            heading += found
            at = at + r.step * np.array([math.cos(heading), math.sin(heading)])
            gone += r.step
            ways.append(at)
            turns.append(heading)
        if not reached:
            return False
        if ways:
            self.new_branches(
                foot=np.array([foot]), run=np.array([run]), sent=np.array([True]), generation=np.array([1]), name=name
            )
            n = len(ways)
            self.more(n)
            before = np.concatenate([[hang], np.arange(self.count, self.count + n - 1)])
            ids = self.lay(np.array(ways), before, np.repeat(number, n), np.array(turns))
            far_ = self.rim_tree.query(self.xy[ids])[0]
            bare = int(np.searchsorted(-far_, -r.rim_bare)) if (far_ > r.rim_bare).any() else 0
            if bare > 3:
                self._children(
                    name, np.array([foot]), np.array([1]), np.array([bare]), np.array([bare * r.step]), np.array([False]), ids,
                    np.array([0]), r.every_branch * 1.25, 0.03, 1.0,
                )
        if reached:
            last = ways[-1] if ways else at
            self.tips.append((float(last[0]), float(last[1]), int(d.vtype[foot])))
        return reached

    def runs(self, went: np.ndarray) -> None:
        d, r = self.drawn, self.rule
        ends = np.setdiff1d(d.ends, went)
        t = d.tangent[ends]
        x, y = d.xy[ends, 0], d.xy[ends, 1]
        ok = (np.hypot(t[:, 0], t[:, 1]) > 0.5) & self.allowed(x, y)
        ends, t = ends[ok], t[ok]
        cx, cy = tissue.cell_names(d.xy[ends, 0], d.xy[ends, 1])
        name = tissue.hash_u64(self.key, STREAM_CHILD, cx, cy, d.vtype[ends], np.int64(13))
        u = self.u(name, STREAM_WAY, np.int64(1))
        long = r.run_low + (r.run_high - r.run_low) * u
        long = long * np.clip(2000.0 * d.radius[ends] / 20.0, 0.7, 1.4)
        heading = np.arctan2(t[:, 1], t[:, 0])
        aim = heading.copy()
        if self.rim is not None:
            to = self.rim.mean(axis=0) - d.xy[ends]
            far = self.rim_tree.query(d.xy[ends])[0]
            near = np.hypot(to[:, 0], to[:, 1]) < r.aim_from
            off = _wrap(np.arctan2(to[:, 1], to[:, 0]) - heading)
            wide = np.clip(2000.0 * d.radius[ends] / 20.0, 0.5, 1.4)
            aims = near & (np.abs(off) < np.radians(100.0))
            turn = np.sign(off) * np.minimum(np.abs(off), np.radians(r.aim_deg))
            aim = np.where(aims, heading + turn, aim)
            whole = (r.aim_low + (r.aim_high - r.aim_low) * u) * np.maximum(far - 0.10, 0.0) * np.minimum(wide, 1.0)
            whole = np.minimum(whole, r.aim_most)
            long = np.where(aims, np.maximum(long, whole), long)
        n = len(ends)
        self.record["ends_that_go_on"] = n
        if n:
            self.grow(dict(
                at_x=d.xy[ends, 0], at_y=d.xy[ends, 1], heading=heading, before=np.full(n, _NONE), foot=ends,
                long=long, generation=np.zeros(n, dtype=np.int64), run=np.ones(n, dtype=bool), name=name, aim=aim,
            ))

    def result(self) -> FineTrees:
        d, r = self.drawn, self.rule
        n = self.count
        here = self.branch[:n] >= 0
        number = np.cumsum(here) - 1
        ids = np.flatnonzero(here)
        # what hangs on a way that was taken goes with it
        before = self.before[ids]
        parent = np.where(before >= 0, number[np.maximum(before, 0)], _NONE)
        lost = (before >= 0) & ~here[np.maximum(before, 0)]
        if lost.any():
            raise RuntimeError("a branch hangs on a way that was taken away")
        m = len(ids)
        xy, branch = self.xy[ids], self.branch[ids]
        xy = self._evened(xy, parent, branch)
        foot, run, sent = self.entry("foot")[branch], self.entry("run")[branch], self.entry("sent")[branch]
        up = parent.tolist()
        beyond = [r.step] * m
        for k in range(m - 1, -1, -1):
            if up[k] >= 0:
                beyond[up[k]] += beyond[k]
        along, tree, trees = [0.0] * m, [0] * m, []
        for k in range(m):
            if up[k] >= 0:
                along[k], tree[k] = along[up[k]] + r.step, tree[up[k]]
            else:
                along[k], tree[k] = r.step, len(trees)
                trees.append(k)
        beyond, along, tree = np.array(beyond), np.array(along), np.array(tree, dtype=np.int64)
        c = self.capillary
        lumen = c * r.end_lumen * np.cbrt(np.maximum(beyond / r.beyond, 1.0)) if r.law == 3.0 else (
            c * r.end_lumen * np.maximum(beyond / r.beyond, 1.0) ** (1.0 / r.law)
        )
        lumen = np.minimum(lumen, c * r.widest)
        if self.rim_tree is not None and r.rim_slope > 0.0:
            held = c * r.rim_lumen + r.rim_slope * self.rim_tree.query(xy)[0]
        else:
            held = np.full(m, np.inf)
        lumen = np.minimum(lumen, held)
        thinned = d.radius
        wall = 2.0 * d.radius[foot]
        if self.rim_tree is not None and sent.any():
            away = self.rim_tree.query(xy[sent])[0]
            least = c * np.interp(away, (0.0, r.rim_over), (r.rim_lumen, r.rim_lumen_out))
            lumen[sent] = np.maximum(lumen[sent], least)
        ease = np.clip(1.0 - along / r.ease, 0.0, 1.0)
        if r.thin > 0.0:
            run_lumen = lumen + ease * np.maximum(wall - lumen, 0.0)
            way = [r.step] * m
            for k in range(m - 1, -1, -1):
                if up[k] >= 0:
                    way[up[k]] = max(way[up[k]], way[k] + r.step)
            run_lumen = np.minimum(np.minimum(run_lumen, c * r.end_lumen + r.thin * np.array(way)), held)
            thinned = self._thinned(foot[trees], np.where(run | sent, np.minimum(run_lumen, wall), 0.0)[trees])
            wall = 2.0 * thinned[foot]
            lumen = np.where(run, run_lumen, np.minimum(lumen, r.of_wall * wall))
        else:
            lumen = np.where(run, lumen + ease * np.maximum(wall - lumen, 0.0), np.minimum(lumen, r.of_wall * wall))
        wide = lumen.tolist()
        of_wall = wall.tolist()
        for k in range(m):
            most = wide[up[k]] if up[k] >= 0 else of_wall[k]
            if wide[k] > most:
                wide[k] = most
        lumen = np.maximum(np.array(wide), min(c * r.end_lumen, 1.0))
        first = np.array(trees, dtype=np.int64)
        name = tissue.hash_u64(self.entry("name")[branch], STREAM_NODE, self._order(branch))
        rim = None if self.outline is None else self._rim()
        self.record.update(nodes=m, trees=len(trees), branches=int(len(np.unique(branch))), arrivals=len(self.tips))
        return FineTrees(
            x=xy[:, 0], y=xy[:, 1], parent=parent, vtype=d.vtype[foot], name=name, born=self.entry("generation")[branch],
            tree=tree, along=along, beyond=beyond, lumen=lumen, arriving=sent, port_x=d.xy[foot[first], 0],
            port_y=d.xy[foot[first], 1], port_vtype=d.vtype[foot[first]], port_tip=run[first], port_node=foot[first],
            rim=rim, tips=np.array(self.tips).reshape(-1, 3), record=dict(self.record), thinned=thinned,
        )

    def _thinned(self, foot: np.ndarray, first: np.ndarray) -> np.ndarray:
        """The radii of the drawn vessels with their ends thinned: at an end the lumen of what goes on
        from it, or a capillary's, and from there up no more than ``thin`` wider for every mm."""
        d, r = self.drawn, self.rule
        most = np.full(len(d.xy), self.capillary * r.end_lumen)
        np.maximum.at(most, foot, first)
        x0, x1, y0, y1 = self.box
        out = (d.xy[:, 0] <= x0) | (d.xy[:, 0] >= x1) | (d.xy[:, 1] <= y0) | (d.xy[:, 1] >= y1)
        most[out] = np.inf
        # from the tips up
        depth = np.zeros(len(d.xy), dtype=np.int64)
        above, some = d.parent.copy(), d.has.copy()
        while some.any():
            depth[some] += 1
            above = np.where(some, d.parent[np.maximum(above, 0)], above)
            some = above >= 0
        values, up, long = most.tolist(), d.parent.tolist(), (r.thin * d.long).tolist()
        for k in np.argsort(-depth, kind="stable").tolist():
            j = up[k]
            if j >= 0 and values[k] + long[k] > values[j]:
                values[j] = values[k] + long[k]
        return np.minimum(d.radius, 0.5 * np.array(values))

    def _evened(self, xy: np.ndarray, parent: np.ndarray, branch: np.ndarray) -> np.ndarray:
        """The nodes drawn towards the middle of the two beside them on their branch. The first
        node of a tree, a fork and an end stay."""
        after = np.full(len(xy), _NONE, dtype=np.int64)
        kids = np.flatnonzero(parent >= 0)
        same = kids[branch[parent[kids]] == branch[kids]]
        after[parent[same]] = same
        inner = np.flatnonzero((parent >= 0) & (after >= 0))
        of = branch[inner]
        slow = self.entry("fills")[of] | self.entry("run")[of] | self.entry("sent")[of]
        for k in range(max(self.rule.even, self.rule.even_long)):
            some = inner[(slow & (k < self.rule.even_long)) | (~slow & (k < self.rule.even))]
            middle = 0.5 * (xy[parent[some]] + xy[after[some]])
            xy = xy.copy()
            xy[some] = 0.5 * (xy[some] + middle)
        return xy

    @staticmethod
    def _order(branch: np.ndarray) -> np.ndarray:
        """The number of a node within its branch."""
        by = np.argsort(branch, kind="stable")
        of = branch[by]
        start = np.flatnonzero(np.append(True, of[1:] != of[:-1])) if len(of) else np.zeros(0, dtype=np.int64)
        within = np.arange(len(of)) - np.repeat(start, np.diff(np.append(start, len(of))))
        out = np.empty(len(of), dtype=np.int64)
        out[by] = within
        return out

    def _rim(self) -> np.ndarray:
        """The line from tip to tip, nowhere farther inside the outline than allowed."""
        r, d = self.rule, self.drawn
        outline = np.asarray(self.outline, dtype=float)
        tips = [np.array(t[:2]) for t in self.tips]
        near = np.flatnonzero(np.hypot(*(d.xy - self.rim.mean(axis=0)).T) < 2.0)
        away, j = self.rim_tree.query(d.xy[near])
        last = -(10**6)
        for p in np.sort(j[away - d.radius[near] < 0.012]).tolist():
            if p - last > 40:
                tips.append(self.rim[p])
                last = p
        if len(tips) < 3:
            return outline
        about = outline.mean(axis=0)
        phi = np.arange(0.0, 2 * math.pi, math.pi / 120)
        off = outline - about
        turn = np.arctan2(off[:, 1], off[:, 0]) % (2 * math.pi)
        by = np.argsort(turn)
        whole = np.interp(phi, turn[by], np.hypot(off[by, 0], off[by, 1]), period=2 * math.pi)
        t = np.array(tips) - about
        t = t[np.argsort(np.arctan2(t[:, 1], t[:, 0]) % (2 * math.pi))]
        where = np.arctan2(t[:, 1], t[:, 0]) % (2 * math.pi)
        new = whole.copy()
        for k in range(len(t)):
            one, two = t[k], t[(k + 1) % len(t)]
            wide = (where[(k + 1) % len(t)] - where[k]) % (2 * math.pi)
            if not 0.0 < wide < 0.95 * math.pi:
                continue
            inside = (phi - where[k]) % (2 * math.pi) < wide
            u = np.column_stack([np.cos(phi[inside]), np.sin(phi[inside])])
            way = two - one
            chord = (one[0] * way[1] - one[1] * way[0]) / (u[:, 0] * way[1] - u[:, 1] * way[0])
            # from tip to tip the line hangs between the outline and the chord, more or less taut
            taut = np.clip(r.rim_taut + 0.9 * (float(self.u(self.key, STREAM_WAY, np.int64(k), np.int64(21))) - 0.5), 0.0, 1.0)
            bent = (phi[inside] - where[k]) % (2 * math.pi) / wide
            ends = [np.hypot(*one), np.hypot(*two)]
            loose = whole[inside] + (1.0 - bent) * (ends[0] - self._at(phi, whole, where[k])) + bent * (
                ends[1] - self._at(phi, whole, where[(k + 1) % len(t)])
            )
            line = np.maximum(chord, whole[inside] - r.rim_deepest)
            waves = tissue.waves(self.key, STREAM_WAY, (0.09, 0.24), component=1)
            stray = tissue.noise(about + loose[:, None] * u, waves)
            new[inside] = loose + taut * (line - loose) + r.rim_wavy * stray * np.minimum(1.0, 4.0 * np.minimum(bent, 1.0 - bent))
        return about + new[:, None] * np.column_stack([np.cos(phi), np.sin(phi)])

    @staticmethod
    def _at(phi: np.ndarray, radius: np.ndarray, turn: float) -> float:
        """The radius of a closed line in a direction."""
        return float(np.interp(turn % (2 * math.pi), phi, radius, period=2 * math.pi))


def grow(
    key: np.uint64, x: np.ndarray, y: np.ndarray, radius: np.ndarray, vtype: np.ndarray, a: np.ndarray, b: np.ndarray,
    allowed: Mask, box: Box, capillary: float, rule: Rule | None = None, outline: np.ndarray | None = None,
) -> FineTrees:
    """The branches of drawn vessels. ``a`` is the end of a piece away from the root and ``b`` the
    end towards it, ``capillary`` the capillary lumen of the eye (mm), ``outline`` the closed line
    of the dark centre."""
    rule = Rule() if rule is None else rule
    growth = _Growth(key, _Drawn(x, y, radius, vtype, a, b), allowed, box, rule, capillary, outline)
    went = growth.to_the_rim() if outline is not None else np.zeros(0, dtype=np.int64)
    growth.runs(went)
    growth.fill()
    growth.cover()
    growth.children_of_the_filling()
    growth.ports()
    low = rule.longest
    while low > rule.shortest * 0.999:
        low = max(low * CLASS_RATIO, rule.shortest * 0.5 if low * CLASS_RATIO < rule.shortest else 0.0)
        some = growth.waiting(low)
        if some is not None:
            here = growth.branch[: growth.count] >= 0
            growth.raster.renew(growth.xy[: growth.count, 0][here], growth.xy[: growth.count, 1][here])
            growth.grow(some)
    return growth.result()
