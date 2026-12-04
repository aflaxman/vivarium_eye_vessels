"""Growth of a planar capillary bed by sprouts (design "sprouts").

A bed is what is left when sprouts have advanced, turned, branched and fused for a fixed number
of rounds and the rules of regression have taken out what a real bed loses. Nothing is solved.

* Seeds stand on a tissue-fixed lattice (``matern_seeds``) or at given places; each sends out
  two or three sprouts.
* In every round every live tip does the same, at the same time (``grow``): it looks for a
  vessel within the reach of its filopodia in front of it and fuses with it (or turns to it);
  otherwise it turns by a rule (keep the heading, wobble, lean to the axis of the place, turn
  away from what may not be entered) and advances one step; now and then it leaves a branch.
* Every random number is a hash of whole-number names: the lattice cell of the seed, the number
  of the arm, the number of the branch, the number of the step.
* A tip reads only what lies within ``reach`` of it and moves one ``step``, so that in a round
  no influence travels further than reach + step: after ``rounds`` rounds what stands at a place
  is fixed by the tissue within rounds x (reach + step) of it, whatever field is built.

The functions of the second half work on the graph that growth leaves: crossings, vessels
between junctions (``chains``), the meshes of the plane (``faces``) and regression (``regress``).
"""

from __future__ import annotations

from typing import Any, Callable

import numpy as np
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

import hashing as H

GROW: dict[str, Any] = dict(
    step=0.010,  # mm that a tip advances in a round
    cell=0.012,  # mm: cell of the occupancy grid (absolute coordinates)
    reach=0.024,  # mm: filopodia; a tip sees a vessel this far away in front of it and turns to it
    cone_deg=75.0,  # half angle of what "in front" means
    link=0.024,  # mm: a vessel this near is fused with at once (as far as the filopodia reach: the filopodium becomes the vessel)
    tip_reach=0.011,  # mm: two live tips this near fuse whatever their headings
    rounds=24,  # rounds of growth
    last_reach=0.024,  # mm: in the last round a tip fuses with whatever is this near, in any direction
    own_after=6,  # a sprout may fuse with its own course where that is more than this many steps old
    birth_clear=0.004,  # mm: a sprout does not fuse with the node it was born at (nor, in its first three steps, with the sprout it left or with a sprout born at the same node)
    align=0.22,  # share of the angle between heading and axis that a tip takes back per step (times the coherence of the axis)
    align_cross=0.06,  # the same for a sprout that was born across the axis
    wobble_deg=7.0,  # SD of the turn per step that is the sprout's own
    wobble_steps=4,  # the turn is a smooth function of the step number: one new number every so many steps
    turn_cap_deg=40.0,  # largest turn per step
    seek_cap_deg=50.0,  # largest turn per step towards a vessel that the filopodia have found
    rim_split=0.3,  # a tip that arrives this deep in the margin of the inner edge of its bed sends a branch the other way along the edge
    rim_arrive_sin=0.35,  # ... if it meets the edge at more than 20 degrees (sine of the angle); a tip that runs along the edge already does not
    stop_turn_share=1.0,  # ... and the share of the tips that do so
    stop_turn_deg=(),  # (round 3) angles by which a tip turns back from a seam it would enter (empty: it ends there)
    rim_ends=False,  # (round 3) a tip that arrives at the inner edge and cannot join the bed above ends instead of running along the edge
    rim_far=0.045,  # mm: a place on the edge that has no vessel within this distance after the first wave sends out a sprout each way along the edge
    barrier_turn_deg=38.0,  # largest turn per step away from what may not be entered
    branch_mean=9.0,  # steps between two branches of a sprout (mean of the hashed number)
    branch_least=4,  # and the least
    branch_angle_deg=(50.0, 85.0),  # a branch leaves at an angle in this range
    branch_room=(0.016, 0.030),  # mm: no branch where a vessel stands this far out on its side (when no function of the place is given)
    room_probes=(0.4, 0.7, 1.0),  # with a function of the place: the side is probed at these shares of the distance it gives
    room_least=0.02,  # mm: limits of that distance
    room_most=0.08,
    branch_until=14,  # no branch is born after this round
    start_spread=0,  # sprouts of lattice seeds start in rounds 0 .. this (hashed); 0: all at once
    second_at=12,  # round after which tissue that is still far from every vessel sends out new sprouts
    dive=False,  # a sprout that has not fused when its life is over leaves the plane for the next bed (where ``can_dive`` allows)
    life=(10, 26),  # steps: the life of a sprout is a hashed number in this range
)


class Occupancy:
    """One node per cell of a square lattice at absolute coordinates."""

    def __init__(self, box: tuple[float, float, float, float], cell: float, pad: int):
        self.g, self.pad = cell, pad
        self.i0, self.j0 = int(np.floor(box[0] / cell)), int(np.floor(box[1] / cell))
        nx, ny = int(np.floor(box[2] / cell)) - self.i0 + 1, int(np.floor(box[3] / cell)) - self.j0 + 1
        self.shape = (ny + 2 * pad, nx + 2 * pad)
        self.node = np.full(self.shape, -1, np.int32)

    def index(self, x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        ix = np.floor(x / self.g).astype(np.int64) - self.i0 + self.pad
        iy = np.floor(y / self.g).astype(np.int64) - self.j0 + self.pad
        return np.clip(iy, self.pad, self.shape[0] - self.pad - 1), np.clip(ix, self.pad, self.shape[1] - self.pad - 1)

    def write(self, x: np.ndarray, y: np.ndarray, ids: np.ndarray, rank: np.ndarray) -> None:
        """Enter nodes; where several fall into one cell the one of the highest rank stays."""
        order = np.argsort(rank, kind="stable")
        iy, ix = self.index(x[order], y[order])
        self.node[iy, ix] = ids[order]


def matern_seeds(
    key: np.uint64, stream: int, box: tuple[float, float, float, float], pitch: float,
    per_area: Callable[[np.ndarray, np.ndarray], np.ndarray], hard: float, jitter: float = 0.45,
) -> dict[str, np.ndarray]:
    """Seeds of ``per_area(x, y)`` per mm^2 on a jittered square lattice at absolute coordinates.

    A lattice site is a candidate when a hash of its cell is below what the density asks for;
    a candidate goes when a candidate of higher rank (another hash of the cell) stands within
    ``hard / sqrt(per_area)`` of it. No candidate reads beyond that distance. Returns x, y, the
    lattice indices i, j and the rank.
    """
    i0, i1 = int(np.floor(box[0] / pitch)) - 1, int(np.floor(box[2] / pitch)) + 1
    j0, j1 = int(np.floor(box[1] / pitch)) - 1, int(np.floor(box[3] / pitch)) + 1
    i, j = np.meshgrid(np.arange(i0, i1 + 1), np.arange(j0, j1 + 1), indexing="ij")
    i, j = i.ravel(), j.ravel()
    x = pitch * (i + 0.5 + jitter * (2 * H.hash01(key, stream, i, j, 0) - 1))
    y = pitch * (j + 0.5 + jitter * (2 * H.hash01(key, stream, i, j, 1) - 1))
    n = np.maximum(per_area(x, y), 0.0)
    cover = np.pi * hard * hard
    boost = -np.log(1.0 - cover) / cover  # candidates per seed that the hard core leaves
    keep = H.hash01(key, stream, i, j, 2) < n * boost * pitch * pitch
    i, j, x, y, n = i[keep], j[keep], x[keep], y[keep], n[keep]
    rank = H.hash01(key, stream, i, j, 3)
    gap = hard / np.sqrt(np.maximum(n, 1e-9))
    stay = np.ones(len(x), bool)
    if len(x) > 1:
        pairs = cKDTree(np.column_stack([x, y])).query_pairs(float(gap.max()), output_type="ndarray")
        if len(pairs):
            a, b = pairs[:, 0], pairs[:, 1]
            near = np.hypot(x[a] - x[b], y[a] - y[b]) < 0.5 * (gap[a] + gap[b])
            a, b = a[near], b[near]
            stay[a[rank[b] > rank[a]]] = False
            stay[b[rank[a] > rank[b]]] = False
    return dict(x=x[stay], y=y[stay], i=i[stay], j=j[stay], rank=rank[stay])


def lattice_sites(key: np.uint64, stream: int, box: tuple[float, float, float, float], pitch: float, jitter: float = 0.45) -> dict[str, np.ndarray]:
    """Every site of a jittered square lattice at absolute coordinates: x, y, i, j and a rank."""
    i0, i1 = int(np.floor(box[0] / pitch)) - 1, int(np.floor(box[2] / pitch)) + 1
    j0, j1 = int(np.floor(box[1] / pitch)) - 1, int(np.floor(box[3] / pitch)) + 1
    i, j = np.meshgrid(np.arange(i0, i1 + 1), np.arange(j0, j1 + 1), indexing="ij")
    i, j = i.ravel(), j.ravel()
    x = pitch * (i + 0.5 + jitter * (2 * H.hash01(key, stream, i, j, 0) - 1))
    y = pitch * (j + 0.5 + jitter * (2 * H.hash01(key, stream, i, j, 1) - 1))
    return dict(x=x, y=y, i=i, j=j, rank=H.hash01(key, stream, i, j, 3))


def _rotate(hx: np.ndarray, hy: np.ndarray, angle: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    c, s = np.cos(angle), np.sin(angle)
    return hx * c - hy * s, hx * s + hy * c


def _signed_angle(hx: np.ndarray, hy: np.ndarray, gx: np.ndarray, gy: np.ndarray) -> np.ndarray:
    """Angle by which (hx, hy) has to turn to point along (gx, gy)."""
    return np.arctan2(hx * gy - hy * gx, hx * gx + hy * gy)


def grow(
    key: np.uint64,
    box: tuple[float, float, float, float],
    fixed: dict[str, np.ndarray],
    seeds: dict[str, np.ndarray],
    axis: Callable[[np.ndarray, np.ndarray], tuple[np.ndarray, np.ndarray, np.ndarray]],
    barrier: Callable[[np.ndarray, np.ndarray], tuple[np.ndarray, np.ndarray, np.ndarray]],
    params: dict[str, Any] | None = None,
    second: dict[str, np.ndarray] | None = None,
    side_room: Callable[[np.ndarray, np.ndarray], np.ndarray] | None = None,
    can_dive: Callable[[np.ndarray, np.ndarray], np.ndarray] | None = None,
    rim: Callable[[np.ndarray, np.ndarray], tuple[np.ndarray, np.ndarray, np.ndarray]] | None = None,
    rise: Callable[[np.ndarray, np.ndarray], np.ndarray] | None = None,
    stop: Callable[[np.ndarray, np.ndarray], np.ndarray] | None = None,
) -> dict[str, np.ndarray]:
    """Grow one bed.

    ``fixed``: nodes that stand before growth: x, y, capture (a sprout may fuse with it), port (it
    lies on a vessel that sprouts may not approach otherwise), and the vessels between them
    ea, eb. ``seeds``: one row per sprout: node (index of the fixed node it leaves), hx, hy
    (heading), key (its name, unsigned 64 bit), start (round), cross (born across the axis),
    free (steps for which it may run inside what is barred: a sprout that leaves a place on a
    vessel), arm (first steps that belong to a vessel of its unit), stays (it never leaves the plane).
    ``axis(x, y)`` gives the unit vector of the local axis and its coherence (0 none, 1 full).
    ``barrier(x, y)`` gives, for what may not be entered, how deep a place lies in the margin
    before it (0 outside, 1 and more: barred) and the unit vector that points out of it.
    ``side_room(x, y)``: how far (mm) the side of a sprout has to be free of vessels for a branch to
    leave it there (default: the two distances of ``branch_room``).
    ``can_dive(x, y)``: where a sprout may leave the plane for the bed below (with ``dive``): a
    sprout whose life is over, or that cannot advance, or that is still alive in the last round,
    ends there as it is and is not taken back; its tip is returned in ``dive`` (node, heading).
    ``rim(x, y)``: the margin of the inner edge of the bed alone (depth and the unit vector that points
    out of it, as ``barrier``): a tip that arrives there sends a branch the other way along the edge,
    so that the innermost vessels close to a ring of arcs between the vessels that come in.
    ``rise(x, y)``: where a tip that arrives at that edge joins the bed above instead (a vessel of that bed is
    within reach): it ends there and is not taken back; its tip is returned in ``rise_node``.
    ``stop(x, y)``: barred places of another kind (round 3, the seam beside arteries): a tip whose step would
    enter one neither turns along the edge nor passes beside it: it joins a vessel within the reach of its
    filopodia, whatever its heading, or ends where it stands (ended 2), and what it leaves then regresses to
    its last junction. The border of such a place is made of the ends of loops; no capillary runs along it.
    ``second``: places that send out two sprouts after round ``second_at`` if no vessel and
    nothing barred lies within ``far`` of them by then (x, y, far, rank, key, hx, hy): of two
    such places within ``far`` of each other the one of higher rank does.

    Returns the nodes x, y, own (sprout, -1 fixed), order (step at which the sprout made it) and
    the vessels ea, eb, the sprouts (key, parent, born, arm) and how each sprout ended.
    """
    p = dict(GROW, **(params or {}))
    s, r_f, r_link, r_tt = p["step"], p["reach"], p["link"], p["tip_reach"]
    pad = int(np.ceil(max(r_f, p["last_reach"], max(p["branch_room"][1], p["room_most"]) + p["cell"]) / p["cell"])) + 1
    grid = Occupancy(box, p["cell"], pad)
    m = int(np.ceil(r_f / p["cell"]))
    off = np.arange(-m, m + 1)
    dy_off, dx_off = (v.ravel() for v in np.meshgrid(off, off, indexing="ij"))
    cos_cone = np.cos(np.deg2rad(p["cone_deg"]))
    cap, cap_b, cap_s = np.deg2rad(p["turn_cap_deg"]), np.deg2rad(p["barrier_turn_deg"]), np.deg2rad(p["seek_cap_deg"])
    wob = np.deg2rad(p["wobble_deg"])

    # ---- nodes
    n_fixed = len(fixed["x"])
    size = max(4 * n_fixed + 40 * len(seeds["node"]) + 1000, 1000)
    nx, ny = np.zeros(size), np.zeros(size)
    own = np.full(size, -1, np.int32)
    order = np.zeros(size, np.int16)
    made = np.zeros(size, np.int16)  # round in which a node was made
    capture = np.ones(size, bool)
    port = np.zeros(size, bool)
    nx[:n_fixed], ny[:n_fixed] = fixed["x"], fixed["y"]
    capture[:n_fixed], port[:n_fixed] = fixed["capture"], fixed["port"]
    count = n_fixed
    if n_fixed:
        grid.write(nx[:n_fixed], ny[:n_fixed], np.arange(n_fixed, dtype=np.int32), H.u01(H.hash_u64(key, H.STREAMS["place"], *H.cell_names(nx[:n_fixed], ny[:n_fixed]))))
    edges_a, edges_b = [np.asarray(fixed.get("ea", np.zeros(0, np.int64)), np.int64)], [np.asarray(fixed.get("eb", np.zeros(0, np.int64)), np.int64)]
    edges_s, edges_arm = [np.full(len(edges_a[0]), -1, np.int64)], [np.zeros(len(edges_a[0]), bool)]  # the sprout that made a vessel; whether it is of the first steps of an arm

    # ---- sprouts
    ns = len(seeds["node"])
    room = max(3 * ns + 1000, 1000)

    def blank(dtype, fill=0):
        return np.full(room, fill, dtype)

    skey, tip, hx, hy = blank(np.uint64), blank(np.int32, -1), blank(float), blank(float)
    age, start, alive = blank(np.int16), blank(np.int16), blank(bool, False)
    cross, free, arm = blank(bool, False), blank(np.int16), blank(np.int16)
    bx, by = blank(float), blank(float)
    since, nextb, nb = blank(np.int16), blank(np.int16), blank(np.int16)
    ignp, ign1, ign2 = blank(np.int32, -9), blank(np.int32, -9), blank(np.int32, -9)
    parent, ended, born = blank(np.int32, -1), blank(np.int8), blank(np.int32, -1)
    gain = blank(float, 1.0)
    life = blank(np.int16, 32000)
    turned = blank(bool, False)  # the sprout has met the inner edge of its bed (or was born on it)
    diving = bool(p["dive"]) and can_dive is not None

    def life_of(k: np.ndarray) -> np.ndarray:
        lo_, hi_ = p["life"]
        return (lo_ + np.floor(H.hash01(k, H.STREAMS["branch"], 77) * (hi_ - lo_ + 1))).astype(np.int16)

    skey[:ns], tip[:ns], hx[:ns], hy[:ns] = seeds["key"], seeds["node"], seeds["hx"], seeds["hy"]
    start[:ns], cross[:ns], free[:ns], arm[:ns] = seeds["start"], seeds["cross"], seeds["free"], seeds["arm"]
    alive[:ns] = True
    born[:ns] = seeds["node"]
    bx[:ns], by[:ns] = nx[tip[:ns]], ny[tip[:ns]]

    def new_branch_time(k: np.ndarray, ordinal: np.ndarray) -> np.ndarray:
        u = H.hash01(k, H.STREAMS["branch"], ordinal, 0)
        return (p["branch_least"] + np.floor(-np.log(1.0 - u) * max(p["branch_mean"] - p["branch_least"], 0.0))).astype(np.int16)

    nextb[:ns] = new_branch_time(skey[:ns], nb[:ns])
    stays_ = np.asarray(seeds.get("stays", np.zeros(ns, bool)), bool)
    turned[:ns] = stays_
    if diving:
        life[:ns] = np.where(stays_, 32000, life_of(skey[:ns]) + free[:ns] + arm[:ns])
    gain[:ns] = 0.6 + 0.8 * H.hash01(skey[:ns], H.STREAMS["wobble"], 7)
    rank = np.zeros(room)
    rank[:ns] = H.u01(H.hash_u64(skey[:ns], H.STREAMS["prune"], 1))
    scount = ns
    arm_node = np.zeros(size, bool)  # nodes made in the first steps of a sprout that leaves a unit

    def wobble_turn(k: np.ndarray, a: np.ndarray) -> np.ndarray:
        """The sprout's own turn at step a: a smooth course through hashed normal numbers."""
        w = p["wobble_steps"]
        knot = a // w
        t = (a % w) / w
        t = t * t * (3 - 2 * t)
        return wob * ((1 - t) * H.hash_normal(k, H.STREAMS["wobble"], knot) + t * H.hash_normal(k, H.STREAMS["wobble"], knot + 1))

    def ensure(extra: int) -> None:
        nonlocal nx, ny, own, order, made, capture, port, arm_node, size
        if count + extra <= size:
            return
        more = max(size, extra)
        nx, ny = np.r_[nx, np.zeros(more)], np.r_[ny, np.zeros(more)]
        own, order, made = np.r_[own, np.full(more, -1, np.int32)], np.r_[order, np.zeros(more, np.int16)], np.r_[made, np.zeros(more, np.int16)]
        capture, port = np.r_[capture, np.ones(more, bool)], np.r_[port, np.zeros(more, bool)]
        arm_node = np.r_[arm_node, np.zeros(more, bool)]
        size += more

    def ensure_sprouts(extra: int) -> None:
        nonlocal skey, tip, hx, hy, age, start, alive, cross, free, arm, bx, by, since, nextb, nb, ignp, ign1, ign2, parent, ended, born, gain, rank, room, life, turned
        if scount + extra <= room:
            return
        more = max(room, extra)

        def ext(a, fill=0):
            return np.r_[a, np.full(more, fill, a.dtype)]

        skey, tip, hx, hy = ext(skey), ext(tip, -1), ext(hx), ext(hy)
        age, start, alive = ext(age), ext(start), ext(alive, False)
        cross, free, arm = ext(cross, False), ext(free), ext(arm)
        bx, by, since, nextb, nb = ext(bx), ext(by), ext(since), ext(nextb), ext(nb)
        ignp, ign1, ign2, parent, ended, born = ext(ignp, -9), ext(ign1, -9), ext(ign2, -9), ext(parent, -1), ext(ended), ext(born, -1)
        gain, rank, life, turned = ext(gain, 1.0), ext(rank), ext(life, 32000), ext(turned, False)
        room += more

    def candidates(act: np.ndarray, radius: float, cone: bool):
        """The nearest vessel node that each tip may fuse with: (node or -1, squared distance)."""
        px, py = nx[tip[act]], ny[tip[act]]
        iy, ix = grid.index(px, py)
        cand = grid.node[iy[:, None] + dy_off[None, :], ix[:, None] + dx_off[None, :]]
        ok = cand >= 0
        cx, cy = nx[cand], ny[cand]
        ddx, ddy = cx - px[:, None], cy - py[:, None]
        d2 = ddx * ddx + ddy * ddy
        co = own[cand]
        ok &= (d2 <= radius * radius) & capture[cand] & (age[act] > 0)[:, None]  # (a sprout takes a step before it can fuse)
        ok &= ~((co == act[:, None]) & (order[cand] > (age[act] - p["own_after"])[:, None]))  # not its own last steps
        cs0 = np.maximum(co, 0)
        ok &= co != ignp[act][:, None]
        ok &= ~((co >= 0) & (parent[cs0] == act[:, None]) & (age[cs0] <= 3))  # nor a sprout with the branch that has just left it
        tail = order[cand] >= age[np.maximum(co, 0)] - 2  # the last nodes of the sprout that made the node
        ok &= ~(tail & ((co == ign1[act][:, None]) | (co == ign2[act][:, None])))
        ok &= (cx - bx[act][:, None]) ** 2 + (cy - by[act][:, None]) ** 2 >= p["birth_clear"] ** 2  # not the node it was born at
        ok &= ~((co >= 0) & (born[cs0] == born[act][:, None]) & (age[act] <= 3)[:, None])  # nor, in its first steps, a sprout born at the same node
        dot = ddx * hx[act][:, None] + ddy * hy[act][:, None]
        in_cone = dot >= cos_cone * np.sqrt(d2) if cone else np.ones(d2.shape, bool)
        has_owner = co >= 0
        cs = np.where(has_owner, co, 0)
        live = has_owner & alive[cs] & (tip[cs] == cand) & (age[cs] > 0)
        opposed = (hx[act][:, None] * hx[cs] + hy[act][:, None] * hy[cs]) < -0.5
        lower = rank[act][:, None] < rank[cs]
        ok &= np.where(live, (lower | opposed) & (in_cone | (d2 <= r_tt * r_tt)), in_cone)
        d2 = np.where(ok, d2, np.inf)
        k = np.argmin(d2, axis=1)
        rows = np.arange(len(act))
        best_d2 = d2[rows, k]
        best = np.where(np.isfinite(best_d2), cand[rows, k], -1)
        into = live[rows, k] & ~opposed[rows, k]
        # a fusion may not run through what is barred, unless it ends at a place on that vessel: then the next nearest is tried
        q = np.flatnonzero(best >= 0)
        if len(q):
            depth_mid, _, _ = barrier(0.5 * (px[q] + nx[best[q]]), 0.5 * (py[q] + ny[best[q]]))
            bad = q[(depth_mid >= 1.0) & ~port[best[q]] & (free[act[q]] <= 0)]
            if len(bad):
                d2[bad, k[bad]] = np.inf
                k2 = np.argmin(d2[bad], axis=1)
                second_d2 = d2[bad, k2]
                second = np.where(np.isfinite(second_d2), cand[bad, k2], -1)
                ok2 = second >= 0
                if ok2.any():
                    depth_2, _, _ = barrier(0.5 * (px[bad[ok2]] + nx[second[ok2]]), 0.5 * (py[bad[ok2]] + ny[second[ok2]]))
                    fine = (depth_2 < 1.0) | port[second[ok2]]
                    second[np.flatnonzero(ok2)[~fine]] = -1
                best[bad], best_d2[bad] = second, np.where(second >= 0, second_d2, np.inf)
                into[bad] = np.where(second >= 0, live[bad, k2] & ~opposed[bad, k2], False)
        return best, best_d2, into

    def fuse(sprouts: np.ndarray, targets: np.ndarray, into_tip: np.ndarray) -> None:
        edges_a.append(tip[sprouts].astype(np.int64))
        edges_b.append(targets.astype(np.int64))
        edges_s.append(sprouts.astype(np.int64))
        edges_arm.append(arm[sprouts] > 0)
        alive[sprouts] = False
        ended[sprouts] = 1
        if into_tip.any():  # the sprout that goes on does not fuse back with the one that joined its tip
            i, target = sprouts[into_tip], targets[into_tip]
            by_rank = np.argsort(rank[i], kind="stable")
            i, j = i[by_rank], own[target[by_rank]]
            ign2[j] = ign1[j]
            ign1[j] = i

    def second_wave(t: int) -> int:
        """Tissue that is still far from every vessel sends out sprouts. Returns how many places did."""
        nonlocal count, scount
        empty = grid.node < 0
        on_rim = second.get("rim")
        on_rim = on_rim if on_rim is not None and on_rim.any() else None
        from_vessels = ndimage.distance_transform_edt(empty) * grid.g if on_rim is not None else None
        # what is barred counts as supplied: looked up on every second cell of the lattice
        jj, ii = np.meshgrid(np.arange(grid.shape[0]), np.arange(grid.shape[1]), indexing="ij")
        even = (((jj + grid.j0 - grid.pad) % 2) == 0) & (((ii + grid.i0 - grid.pad) % 2) == 0)
        cy_, cx_ = (jj[even] + grid.j0 - grid.pad + 1.0) * grid.g, (ii[even] + grid.i0 - grid.pad + 1.0) * grid.g
        barred, _, _ = barrier(cx_, cy_)
        bj, bi = jj[even][barred >= 1.0], ii[even][barred >= 1.0]
        for dj in (0, 1):
            for di in (0, 1):
                empty[np.minimum(bj + dj, grid.shape[0] - 1), np.minimum(bi + di, grid.shape[1] - 1)] = False
        dist = ndimage.distance_transform_edt(empty) * grid.g
        iy, ix = grid.index(second["x"], second["y"])
        apart = dist[iy, ix]
        if on_rim is not None:  # a place on the edge of the bed lies beside what is barred: for it only vessels count
            apart = np.where(on_rim, from_vessels[iy, ix], apart)
        q = np.flatnonzero(apart > second["far"])
        if len(q) > 1:
            sx_, sy_, sr, sf = second["x"][q], second["y"][q], second["rank"][q], second["far"][q]
            pairs = cKDTree(np.column_stack([sx_, sy_])).query_pairs(float(sf.max()), output_type="ndarray")
            stay = np.ones(len(q), bool)
            if len(pairs):
                a_, b_ = pairs[:, 0], pairs[:, 1]
                close = np.hypot(sx_[a_] - sx_[b_], sy_[a_] - sy_[b_]) < 0.5 * (sf[a_] + sf[b_])
                a_, b_ = a_[close], b_[close]
                stay[a_[sr[b_] > sr[a_]]] = False
                stay[b_[sr[a_] > sr[b_]]] = False
            q = q[stay]
        if len(q):
            k2 = len(q)
            ensure(k2)
            ids = np.arange(count, count + k2, dtype=np.int32)
            nx[ids], ny[ids], own[ids], order[ids] = second["x"][q], second["y"][q], -1, 0
            count += k2
            grid.write(nx[ids], ny[ids], ids, second["rank"][q])
            ensure_sprouts(2 * k2)
            child = np.arange(scount, scount + 2 * k2)
            sign = np.r_[np.ones(k2), -np.ones(k2)]
            skey[child] = H.hash_u64(np.r_[second["key"][q], second["key"][q]], H.STREAMS["branch"], np.r_[np.zeros(k2, np.int64), np.ones(k2, np.int64)], 5)
            tip[child] = np.r_[ids, ids]
            hx[child], hy[child] = sign * np.r_[second["hx"][q], second["hx"][q]], sign * np.r_[second["hy"][q], second["hy"][q]]
            age[child], start[child], alive[child] = 0, t + 1, True
            bx[child], by[child] = nx[tip[child]], ny[tip[child]]
            born[child] = tip[child]
            nextb[child] = new_branch_time(skey[child], np.zeros(2 * k2, np.int64))
            gain[child] = 0.6 + 0.8 * H.hash01(skey[child], H.STREAMS["wobble"], 7)
            rank[child] = H.u01(H.hash_u64(skey[child], H.STREAMS["prune"], 1))
            if diving:
                life[child] = life_of(skey[child])
            if on_rim is not None:  # the sprouts of a place on the edge stay in their plane and on the edge
                edge_born = np.r_[on_rim[q], on_rim[q]]
                life[child[edge_born]] = 32000
                turned[child] = edge_born
            scount += 2 * k2
            return k2
        return 0

    rounds = int(p["rounds"])
    second_made = 0
    for t in range(rounds):
        if second is not None and t == p["second_at"] + 1 and len(second["x"]):
            second_made = second_wave(t - 1)
        node_at_start = grid.node.copy()  # VARIANT C5
        act = np.flatnonzero(alive[:scount] & (start[:scount] <= t))
        if len(act) == 0:
            if not (alive[:scount] & (start[:scount] > t)).any() and (second is None or t > p["second_at"]):
                break
            continue
        # ---- 1. what the filopodia find
        best, best_d2, into_tip = candidates(act, r_f, True)
        has = best >= 0
        near = has & (best_d2 <= r_link * r_link)
        if near.any():
            fuse(act[near], best[near], into_tip[near])
        go = ~near
        act, best, has = act[go], best[go], has[go]
        if diving and len(act):  # a tip whose life is over and that has found nothing leaves the plane
            over = age[act] >= life[act]
            if over.any():
                q = np.flatnonzero(over)
                q = q[can_dive(nx[tip[act[q]]], ny[tip[act[q]]])]
                alive[act[q]] = False
                ended[act[q]] = 4
                keep = np.ones(len(act), bool)
                keep[q] = False
                act, best, has = act[keep], best[keep], has[keep]
        if len(act) == 0:
            continue
        px, py = nx[tip[act]], ny[tip[act]]
        h0x, h0y = hx[act], hy[act]
        # ---- 2. the turn of a tip that has found nothing
        ux, uy, coherence = axis(px, py)
        flip = np.where(h0x * ux + h0y * uy < 0, -1.0, 1.0)
        to_axis = _signed_angle(h0x, h0y, flip * ux, flip * uy)
        turn = np.where(cross[act], p["align_cross"], p["align"]) * coherence * to_axis + gain[act] * wobble_turn(skey[act], age[act].astype(np.int64))
        depth, ox, oy = barrier(px, py)
        in_margin = (depth > 0) & (free[act] <= 0)
        if in_margin.any():
            side = np.where(h0x * oy - h0y * ox >= 0, 1.0, -1.0)  # the tangent on the side the tip heads to
            tx_, ty_ = side * oy, -side * ox
            out = np.clip(2.0 * depth - 1.0, 0.0, 1.5)
            gx, gy = tx_ + out * ox, ty_ + out * oy
            away = np.clip(_signed_angle(h0x, h0y, gx, gy), -cap_b, cap_b) * np.minimum(1.0, 1.5 * depth)
            share = np.minimum(1.0, 1.5 * depth)
            turn = np.where(in_margin, (1 - share) * turn + away, turn)
        turn = np.clip(turn, -cap, cap)
        h1x, h1y = _rotate(h0x, h0y, turn)
        # a tip whose filopodia have found a vessel turns to it
        if has.any():
            q = np.flatnonzero(has)
            seek = np.clip(_signed_angle(h0x[q], h0y[q], nx[best[q]] - px[q], ny[best[q]] - py[q]), -cap_s, cap_s)
            h1x[q], h1y[q] = _rotate(h0x[q], h0y[q], seek)
        # ---- 3. the step; a tip that would enter what is barred tries to pass beside it
        qx, qy = px + s * h1x, py + s * h1y
        depth_new, _, _ = barrier(qx, qy)
        stuck = (depth_new >= 1.0) & (free[act] <= 0)
        if stop is not None and stuck.any():  # the seam: a tip that would enter it ends here
            q = np.flatnonzero(stuck)
            halt = q[stop(qx[q], qy[q])]
            if len(halt):  # it joins a vessel beside it if its filopodia reach one (the end of a loop), else it ends
                dead = act[halt]
                best_s, _, into_s = candidates(dead, r_f, False)
                found = best_s >= 0
                if found.any():
                    fuse(dead[found], best_s[found], into_s[found])
                # (round 3, second version) ``stop_turn_deg``: a tip that finds no vessel there turns back from the seam by one of these
                # angles (to the side a hash names first) and goes on, if that step is free; it does not run along the seam. Without it
                # the tip ended and its vessel regressed to the last junction: the bed was thin beside every sleeve and all but absent in
                # a corridor between two arteries that run 0.15 to 0.2 mm apart (log.md 17:25).
                lost = np.flatnonzero(~found & (H.hash01(skey[dead], H.STREAMS["wobble"], age[dead].astype(np.int64), 12) < p["stop_turn_share"]))  # (a share of them, by a hash of the sprout and its step)
                goes_on = np.zeros(len(halt), bool)
                if len(lost) and len(p["stop_turn_deg"]):
                    first_ = np.where(H.hash01(skey[dead], H.STREAMS["wobble"], age[dead].astype(np.int64), 11) < 0.5, 1.0, -1.0)
                    for angle in p["stop_turn_deg"]:
                        for sign_ in (1.0, -1.0):
                            q2 = lost[~goes_on[lost]]
                            if len(q2) == 0:
                                break
                            ax_, ay_ = _rotate(h1x[halt[q2]], h1y[halt[q2]], np.deg2rad(angle) * sign_ * first_[q2])
                            tx_, ty_ = px[halt[q2]] + s * ax_, py[halt[q2]] + s * ay_
                            d_try, _, _ = barrier(tx_, ty_)
                            ok_ = d_try < 1.0
                            hit = halt[q2[ok_]]
                            h1x[hit], h1y[hit], qx[hit], qy[hit], depth_new[hit], stuck[hit] = ax_[ok_], ay_[ok_], tx_[ok_], ty_[ok_], d_try[ok_], False
                            goes_on[q2[ok_]] = True
                ends_ = ~found & ~goes_on
                alive[dead[ends_]] = False
                ended[dead[ends_]] = 2
                keep = np.ones(len(act), bool)
                keep[halt[~goes_on]] = False
                act, px, py, qx, qy, h1x, h1y, depth_new, stuck = (v[keep] for v in (act, px, py, qx, qy, h1x, h1y, depth_new, stuck))
        if stuck.any():
            first = np.where(H.hash01(skey[act], H.STREAMS["wobble"], age[act].astype(np.int64), 9) < 0.5, 1.0, -1.0)
            for angle in (25.0, -25.0, 50.0, -50.0, 75.0, -75.0, 100.0, -100.0):
                q = np.flatnonzero(stuck)
                if len(q) == 0:
                    break
                ax_, ay_ = _rotate(h1x[q], h1y[q], np.deg2rad(angle) * first[q])
                tx_, ty_ = px[q] + s * ax_, py[q] + s * ay_
                d_try, _, _ = barrier(tx_, ty_)
                ok = d_try < 1.0
                h1x[q[ok]], h1y[q[ok]] = ax_[ok], ay_[ok]
                qx[q[ok]], qy[q[ok]] = tx_[ok], ty_[ok]
                depth_new[q[ok]] = d_try[ok]
                stuck[q[ok]] = False
        if stuck.any():  # no way on: the tip fuses with whatever its filopodia reach, or it ends here
            dead = act[stuck]
            best_s, _, into_s = candidates(dead, r_f, False)
            found = best_s >= 0
            if found.any():
                fuse(dead[found], best_s[found], into_s[found])
            alive[dead[~found]] = False
            ended[dead[~found]] = 2
            if diving:
                lost = dead[~found]
                ended[lost[can_dive(nx[tip[lost]], ny[tip[lost]]) & (age[lost] > 0)]] = 4
            keep = ~stuck
            act, qx, qy, h1x, h1y, depth_new = act[keep], qx[keep], qy[keep], h1x[keep], h1y[keep], depth_new[keep]
        # ---- 4. the new nodes
        k = len(act)
        ensure(k)
        ids = np.arange(count, count + k, dtype=np.int32)
        nx[ids], ny[ids], own[ids], order[ids], made[ids] = qx, qy, act, age[act] + 1, t
        arm_node[ids] = arm[act] > 0
        edges_a.append(tip[act].astype(np.int64))
        edges_b.append(ids.astype(np.int64))
        edges_s.append(act.astype(np.int64))
        edges_arm.append(arm[act] > 0)
        count += k
        tip[act], hx[act], hy[act] = ids, h1x, h1y
        age[act] += 1
        since[act] += 1
        arm[act] = np.maximum(arm[act] - 1, 0)
        free[act] = np.where(depth_new < 1.0, 0, np.maximum(free[act] - 1, 0))
        late = (free[act] <= 0) & (depth_new >= 1.0)  # a sprout that has not left what is barred in its free steps ends
        if late.any():
            alive[act[late]] = False
            ended[act[late]] = 2
        grid.write(qx, qy, ids, rank[act])
        # ---- 4b. a tip that arrives at the inner edge of its bed sends a branch the other way along the edge
        if rim is not None:
            q = np.flatnonzero(~turned[act] & alive[act] & (free[act] <= 0))
            if len(q):
                depth_r, rx, ry = rim(qx[q], qy[q])
                at = depth_r >= p["rim_split"]
                q, rx, ry = q[at], rx[at], ry[at]
            if len(q) and rise is not None:  # at the inner edge of a deeper bed the tip goes up to the bed above
                up = rise(qx[q], qy[q])
                alive[act[q[up]]] = False
                ended[act[q[up]]] = 5
                q, rx, ry = q[~up], rx[~up], ry[~up]
            if len(q) and p["rim_ends"]:  # (round 3, second version) a tip that arrives at the inner edge of its bed and finds no bed above to join ends
                alive[act[q]] = False  # there and regresses to its last junction: the edge is made of the ends of loops and of the vessels that go up,
                ended[act[q]] = 2  # and no arcade runs along it (in a deep slab the hollow of a real scan has a soft edge, the arcade drew a sharp one)
                q, rx, ry = q[:0], rx[:0], ry[:0]
            if len(q):
                i = act[q]
                turned[i] = True
                life[i] = 32000  # a sprout of the edge stays in its plane
                arrives = -(h1x[q] * rx + h1y[q] * ry) >= p["rim_arrive_sin"]
                i, q, rx, ry = i[arrives], q[arrives], rx[arrives], ry[arrives]
            if len(q):
                side = np.where(h1x[q] * ry - h1y[q] * rx >= 0, 1.0, -1.0)  # the tip itself turns to this side
                ensure_sprouts(len(i))
                child = np.arange(scount, scount + len(i))
                skey[child] = H.hash_u64(skey[i], H.STREAMS["branch"], 4242, 3)
                tip[child], hx[child], hy[child] = tip[i], -side * ry, side * rx
                age[child], start[child], alive[child] = 0, t + 1, True
                bx[child], by[child] = nx[tip[i]], ny[tip[i]]
                parent[child], born[child] = i, tip[i]
                nextb[child] = new_branch_time(skey[child], np.zeros(len(i), np.int64)) + 2
                gain[child] = 0.6 + 0.8 * H.hash01(skey[child], H.STREAMS["wobble"], 7)
                rank[child] = H.u01(H.hash_u64(skey[child], H.STREAMS["prune"], 1))
                ignp[child] = i
                turned[child] = True
                scount += len(i)
        # ---- 5. branches
        if t < p["branch_until"]:
            want = alive[act] & (since[act] >= nextb[act]) & (free[act] <= 0)
            q = act[want]
            if len(q):
                side = np.where(H.hash01(skey[q], H.STREAMS["branch"], nb[q], 1) < 0.5, 1.0, -1.0)
                lo, hi = p["branch_angle_deg"]
                angle = np.deg2rad(lo + (hi - lo) * H.hash01(skey[q], H.STREAMS["branch"], nb[q], 2)) * side
                cxh, cyh = _rotate(hx[q], hy[q], angle)
                clear = np.ones(len(q), bool)
                if side_room is None:
                    probes = [np.full(len(q), d) for d in p["branch_room"]]
                else:
                    wide = np.clip(side_room(nx[tip[q]], ny[tip[q]]), p["room_least"], p["room_most"])
                    probes = [share * wide for share in p["room_probes"]]
                for reach_out in probes:  # is there room on that side?
                    iy, ix = grid.index(nx[tip[q]] + reach_out * cxh, ny[tip[q]] + reach_out * cyh)
                    for ddy in (-1, 0, 1):
                        for ddx in (-1, 0, 1):
                            found = node_at_start[iy + ddy, ix + ddx]  # VARIANT C5
                            clear &= (found < 0) | (own[found] == q)
                depth_b, _, _ = barrier(nx[tip[q]] + probes[0] * cxh, ny[tip[q]] + probes[0] * cyh)
                clear &= depth_b < 0.5
                nextb[q[~clear]] += 2  # no room: asked again two steps on
                q, cxh, cyh = q[clear], cxh[clear], cyh[clear]
                if len(q):
                    ensure_sprouts(len(q))
                    child = np.arange(scount, scount + len(q))
                    skey[child] = H.hash_u64(skey[q], H.STREAMS["branch"], nb[q], 3)
                    tip[child], hx[child], hy[child] = tip[q], cxh, cyh
                    age[child], start[child], alive[child] = 0, t + 1, True
                    cross[child] = True
                    bx[child], by[child] = nx[tip[q]], ny[tip[q]]
                    parent[child], born[child] = q, tip[q]
                    nextb[child] = new_branch_time(skey[child], np.zeros(len(q), np.int64)) + 2
                    gain[child] = 0.6 + 0.8 * H.hash01(skey[child], H.STREAMS["wobble"], 7)
                    rank[child] = H.u01(H.hash_u64(skey[child], H.STREAMS["prune"], 1))
                    if diving:
                        life[child] = life_of(skey[child])
                    ignp[child] = q  # a branch does not fuse with the sprout it leaves in its first steps (see below)
                    scount += len(q)
                    nb[q] += 1
                    since[q] = 0
                    nextb[q] = new_branch_time(skey[q], nb[q])
        # a branch may fuse with the sprout it left once it is three steps old
        grown_up = (age[:scount] == 3) & (ignp[:scount] >= 0)
        ignp[:scount][grown_up] = -9
    # ---- the last round: a tip that is still alive fuses with whatever its filopodia reach
    act = np.flatnonzero(alive[:scount] & (age[:scount] > 0))
    if len(act):
        best, best_d2, _ = candidates(act, min(p["last_reach"], r_f), False)
        has = best >= 0
        fuse(act[has], best[has], np.zeros(int(has.sum()), bool))
        ended[act[~has]] = 3
        if diving:
            lost = act[~has]
            ended[lost[can_dive(nx[tip[lost]], ny[tip[lost]])]] = 4
    alive[:scount] = False
    ea, eb = np.concatenate(edges_a), np.concatenate(edges_b)
    down = np.flatnonzero((ended[:scount] == 4) & (age[:scount] > 0))
    risen = np.flatnonzero(ended[:scount] == 5)
    return dict(
        rise_node=tip[risen].astype(np.int64),
        dive_node=tip[down].astype(np.int64), dive_hx=hx[down].copy(), dive_hy=hy[down].copy(),
        x=nx[:count].copy(), y=ny[:count].copy(), own=own[:count].copy(), order=order[:count].copy(), made=made[:count].copy(), arm=arm_node[:count].copy(),
        ea=ea, eb=eb, es=np.concatenate(edges_s), earm=np.concatenate(edges_arm), n_fixed=n_fixed, origin=seeds.get("origin"), key=skey[:scount].copy(), parent=parent[:scount].copy(), ended=ended[:scount].copy(),
        born=born[:scount].copy(), rank=rank[:scount].copy(), sprouts=scount, second_made=second_made,
    )


# ------------------------------------------------------------------------------------------
# the graph that growth leaves
# ------------------------------------------------------------------------------------------
def unique_edges(ea: np.ndarray, eb: np.ndarray, *more: np.ndarray):
    """Vessels without doubles and without vessels from a node to itself."""
    lo, hi = np.minimum(ea, eb), np.maximum(ea, eb)
    keep = lo != hi
    pair = lo.astype(np.int64) * (int(hi.max()) + 1 if len(hi) else 1) + hi
    _, first = np.unique(pair, return_index=True)
    first = first[keep[first]]
    first.sort()
    return (ea[first], eb[first]) + tuple(m[first] for m in more)


def resolve_crossings(x: np.ndarray, y: np.ndarray, ea: np.ndarray, eb: np.ndarray, longest: float = 0.02, passes: int = 3):
    """Where two vessels of the bed cross without a junction, make one: a node at the crossing.
    Returns x, y, ea, eb, and for every vessel the vessel it was cut from (-1: as it was)."""
    origin = np.arange(len(ea))
    made = 0
    for _ in range(passes):
        mx, my = 0.5 * (x[ea] + x[eb]), 0.5 * (y[ea] + y[eb])
        pairs = cKDTree(np.column_stack([mx, my])).query_pairs(longest, output_type="ndarray")
        if len(pairs) == 0:
            break
        i, j = pairs[:, 0], pairs[:, 1]
        apart = (ea[i] != ea[j]) & (ea[i] != eb[j]) & (eb[i] != ea[j]) & (eb[i] != eb[j])
        i, j = i[apart], j[apart]
        x1, y1, x2, y2 = x[ea[i]], y[ea[i]], x[eb[i]], y[eb[i]]
        x3, y3, x4, y4 = x[ea[j]], y[ea[j]], x[eb[j]], y[eb[j]]
        den = (x2 - x1) * (y4 - y3) - (y2 - y1) * (x4 - x3)
        den = np.where(np.abs(den) < 1e-18, np.nan, den)
        u = ((x3 - x1) * (y4 - y3) - (y3 - y1) * (x4 - x3)) / den
        v = ((x3 - x1) * (y2 - y1) - (y3 - y1) * (x2 - x1)) / den
        hit = (u > 1e-9) & (u < 1 - 1e-9) & (v > 1e-9) & (v < 1 - 1e-9)
        i, j, u = i[hit], j[hit], u[hit]
        if len(i) == 0:
            break
        # one crossing per vessel and pass: the pair with the lowest names
        order = np.lexsort((j, i))
        i, j, u = i[order], j[order], u[order]
        used = np.zeros(len(ea), bool)
        take = np.zeros(len(i), bool)
        first_i = np.r_[True, i[1:] != i[:-1]]
        for k in np.flatnonzero(first_i):  # few crossings are left after growth: a short loop
            if not used[i[k]] and not used[j[k]]:
                take[k] = True
                used[i[k]] = used[j[k]] = True
        i, j, u = i[take], j[take], u[take]
        cx, cy = x[ea[i]] + u * (x[eb[i]] - x[ea[i]]), y[ea[i]] + u * (y[eb[i]] - y[ea[i]])
        new = len(x) + np.arange(len(i))
        x, y = np.r_[x, cx], np.r_[y, cy]
        cut = np.r_[i, j]
        node = np.r_[new, new]
        add_a, add_b = node, eb[cut].copy()
        eb = eb.copy()
        eb[cut] = node
        ea, eb = np.r_[ea, add_a], np.r_[eb, add_b]
        origin = np.r_[origin, origin[cut]]
        made += len(i)
    return x, y, ea, eb, origin, made


def split_junctions(x: np.ndarray, y: np.ndarray, ea: np.ndarray, eb: np.ndarray, exempt: np.ndarray | None = None, passes: int = 3):
    """A junction of four or more vessels becomes junctions of three. Of the two vessels that
    leave it closest beside each other the shorter first piece is moved to the middle of the
    first piece of the other: the vessel joins its neighbour a few micrometres before the
    junction. ``exempt`` nodes (places on drawn vessels) are left as they are.
    Returns x, y, ea, eb, the piece that every piece comes from, and how many nodes were split."""
    x, y, ea, eb = x.copy(), y.copy(), ea.copy(), eb.copy()
    origin = np.arange(len(ea))
    done = 0
    for _ in range(passes):
        n = len(x)
        degree = np.bincount(np.r_[ea, eb], minlength=n)
        big = degree >= 4
        if exempt is not None:
            big[: len(exempt)] &= ~exempt
        if not big.any():
            break
        at: dict[int, list[int]] = {}
        for e in np.flatnonzero(big[ea] | big[eb]):
            for node in (int(ea[e]), int(eb[e])):
                if big[node]:
                    at.setdefault(node, []).append(int(e))
        nodes = np.flatnonzero(big)
        nodes = nodes[np.lexsort((y[nodes], x[nodes]))]  # an order that is the tissue's, not the table's
        touched: set[int] = set()
        add_x, add_y, add_a, add_b, add_o = [], [], [], [], []
        for j in nodes:
            pieces = at[int(j)]
            if any(e in touched for e in pieces):
                continue
            others = [int(eb[e]) if ea[e] == j else int(ea[e]) for e in pieces]
            angle = [float(np.arctan2(y[o] - y[j], x[o] - x[j])) for o in others]
            ring = sorted(range(len(pieces)), key=lambda k: angle[k])
            gap, k1, k2 = min(((angle[ring[(t + 1) % len(ring)]] - angle[ring[t]]) % (2 * np.pi), ring[t], ring[(t + 1) % len(ring)]) for t in range(len(ring)))
            l1, l2 = float(np.hypot(x[others[k1]] - x[j], y[others[k1]] - y[j])), float(np.hypot(x[others[k2]] - x[j], y[others[k2]] - y[j]))
            move, host = (k1, k2) if l2 >= l1 else (k2, k1)
            e_move, e_host, far = pieces[move], pieces[host], others[host]
            m = n + len(add_x)
            add_x.append(0.5 * (x[j] + x[far]))
            add_y.append(0.5 * (y[j] + y[far]))
            if ea[e_host] == far:  # the host now ends at the new node; a new piece runs from there to its far end
                ea[e_host] = m
            else:
                eb[e_host] = m
            add_a.append(m)
            add_b.append(far)
            add_o.append(origin[e_host])
            if ea[e_move] == j:
                ea[e_move] = m
            else:
                eb[e_move] = m
            touched.update(pieces)
            done += 1
        if not add_x:
            break
        x, y = np.r_[x, add_x], np.r_[y, add_y]
        ea, eb, origin = np.r_[ea, add_a], np.r_[eb, add_b], np.r_[origin, add_o]
    return x, y, ea, eb, origin, done


def chains(n: int, ea: np.ndarray, eb: np.ndarray, hold: np.ndarray | None = None):
    """The vessels between junctions: every piece gets the number of its chain. A node is a
    junction when it has other than two pieces or is held (``hold``). Returns the chain of every
    piece, the number of chains, the degree of every node, and the two end nodes of every chain
    (-1 where a chain is a closed ring without a junction)."""
    m = len(ea)
    degree = np.bincount(np.r_[ea, eb], minlength=n)
    through = degree == 2
    if hold is not None:
        through &= ~hold
    inc_node, inc_piece = np.r_[ea, eb], np.r_[np.arange(m), np.arange(m)]
    sel = through[inc_node]
    inc_node, inc_piece = inc_node[sel], inc_piece[sel]
    order = np.argsort(inc_node, kind="stable")
    paired = inc_piece[order]  # the two pieces at every node that a vessel runs through stand side by side
    la, lb = paired[0::2], paired[1::2]
    count, label = connected_components(coo_matrix((np.ones(len(la)), (la, lb)), shape=(m, m)), directed=False)
    junction = ~through
    end_node, end_chain = np.r_[ea, eb], np.r_[label, label]
    sel = junction[end_node]
    end_node, end_chain = end_node[sel], end_chain[sel]
    order = np.argsort(end_chain, kind="stable")
    end_node, end_chain = end_node[order], end_chain[order]
    end_a, end_b = np.full(count, -1, np.int64), np.full(count, -1, np.int64)
    if len(end_chain):
        first = np.r_[True, end_chain[1:] != end_chain[:-1]]
        last = np.r_[end_chain[1:] != end_chain[:-1], True]
        end_a[end_chain[first]] = end_node[first]
        end_b[end_chain[last & ~first]] = end_node[last & ~first]
    return label, count, degree, end_a, end_b


def faces(x: np.ndarray, y: np.ndarray, ea: np.ndarray, eb: np.ndarray):
    """The meshes of a plane graph. Returns for every piece the face on its left when walked from
    a to b and the face on its left when walked from b to a, and the signed area of every face
    (positive: an enclosed mesh; negative: the outside of a connected part)."""
    m = len(ea)
    tail = np.r_[ea, eb]  # half-edge h: from tail[h] to head[h]; h and (h + m) % 2m are twins
    head = np.r_[eb, ea]
    angle = np.arctan2(y[head] - y[tail], x[head] - x[tail])
    order = np.lexsort((angle, tail))  # around every node by angle
    pos = np.empty(2 * m, np.int64)
    pos[order] = np.arange(2 * m)
    tails = tail[order]
    first = np.r_[True, tails[1:] != tails[:-1]]
    start = np.flatnonzero(first)
    group = np.cumsum(first) - 1
    size = np.diff(np.r_[start, 2 * m])
    # the next half-edge of a face: at the head of h, the one before the twin of h in the order by angle
    twin = (np.arange(2 * m) + m) % (2 * m)
    tp = pos[twin]
    g = group[tp]
    prev = start[g] + (tp - start[g] - 1) % size[g]
    nxt = order[prev]
    count, label = connected_components(coo_matrix((np.ones(2 * m), (np.arange(2 * m), nxt)), shape=(2 * m, 2 * m)), directed=True, connection="weak")
    cross = 0.5 * (x[tail] * y[head] - x[head] * y[tail])
    area = np.bincount(label, cross, minlength=count)
    return label[:m], label[m:], area


def regress(
    x: np.ndarray, y: np.ndarray, ea: np.ndarray, eb: np.ndarray, held: np.ndarray, fixed_edge: np.ndarray, rank_edge: np.ndarray,
    tiny: float = 6.0e-4, passes: int = 2, hold_blind: np.ndarray | None = None,
):
    """What a real bed loses: (1) a vessel that ends blind goes, back to its junction; (2) of a
    mesh smaller than ``tiny`` mm^2 one side goes: the longest vessel whose two junctions keep
    three vessels each, never two at one junction in one pass. ``held`` nodes
    (places where the bed meets the trees) keep a blind vessel; ``fixed_edge`` pieces never go.
    Returns the mask of the pieces that stay."""
    n = len(x)
    stay = np.ones(len(ea), bool)

    def blind_ends() -> None:
        while True:
            degree = np.bincount(np.r_[ea[stay], eb[stay]], minlength=n)
            loose = (degree == 1) & ~held
            if hold_blind is not None:
                loose &= ~hold_blind
            gone = stay & ~fixed_edge & (loose[ea] | loose[eb])
            if not gone.any():
                return
            stay[gone] = False

    blind_ends()
    for _ in range(passes):
        idx = np.flatnonzero(stay)
        a, b = ea[idx], eb[idx]
        left, right, area = faces(x, y, a, b)
        small = (area > 0) & (area < tiny)
        if not small.any():
            break
        label, count, degree, end_a, end_b = chains(n, a, b, held)
        # a chain may go when it borders a small mesh, is not a bridge, holds no fixed piece and both its ends keep three vessels
        cand_piece = (small[left] | small[right]) & (left != right)
        chain_ok = np.ones(count, bool)
        chain_ok[label[fixed_edge[idx]]] = False
        chain_cand = np.zeros(count, bool)
        chain_cand[label[cand_piece]] = True
        chain_cand &= chain_ok
        whole = (end_a >= 0) & (end_b >= 0)
        chain_cand &= whole
        jdeg = np.bincount(np.r_[end_a[whole], end_b[whole]], minlength=n)  # chain ends at every junction
        ok = chain_cand & (jdeg[np.maximum(end_a, 0)] >= 3) & (jdeg[np.maximum(end_b, 0)] >= 3)  # (a ring that hangs on one junction goes with its stalk)
        # of the sides of a small mesh the longest goes first (a sprout that came back to where it left); equal ones by rank
        seg = np.hypot(x[a] - x[b], y[a] - y[b])
        clen = np.bincount(label, seg, minlength=count)
        tie = np.full(count, np.inf)
        np.minimum.at(tie, label, rank_edge[idx])
        crank = np.where(ok, -np.round(clen, 9) + 1e-6 * tie, np.inf)
        best = np.full(n, np.inf)
        np.minimum.at(best, np.maximum(end_a, 0), crank)
        np.minimum.at(best, np.maximum(end_b, 0), crank)
        go = ok & (crank <= best[np.maximum(end_a, 0)]) & (crank <= best[np.maximum(end_b, 0)])
        if not go.any():
            break
        stay[idx[go[label]]] = False
        blind_ends()
    return stay
