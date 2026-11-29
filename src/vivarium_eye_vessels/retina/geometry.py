"""Vessel geometry: from the two trees on the plexus to the node table of drawable vessels.

A growth state (:mod:`~vivarium_eye_vessels.retina.plexus`) says through which channel
of the plexus every tissue site is supplied and drained, and how much flow each channel
carries. This module reads it through the interface of the package docstring only and
returns the vessels as they are at that moment:

**Which channels are vessels.** Every channel that supplies at least ``q_min`` mm^2 of
tissue, a pre-capillary vessel of about 9 um, and hangs on a vessel. The rest is the
capillary bed.

**Calibers.** The lumen diameter is a function of the flow and of the vessel type
alone: one power law from a capillary to the thinnest twig that a fundus photograph
shows and another from that twig to the trunks at the disc, fixed by anatomical anchors
in micrometres. A vessel therefore never widens downstream, and a parent and its
daughters obey a branching law of Murray's form, with the exponent of their power law
(:func:`caliber_exponents`).

**Where a side branch leaves its trunk.** Where three vessels meet, their walls pull on
each other, and the junction slides along the trunk until the three tensions balance.
A side branch therefore does not leave at the angle of the plexus edge it grew on: its
foot moves along the trunk to where it meets the trunk at the angle of balance.

**Paths.** A vessel is an elastic rod embedded in the tissue it grew in. The rod
resists bending, the more the wider it is, it is under a modest wall tension, and the
tissue holds it with the same stiffness per mm whatever its size. The balance of the
three is one sparse linear system for all nodes of both trees, solved directly. Its
solution is the path on the plexus with everything shorter than the bending length of
the rod ironed out: wide vessels run in long gentle arcs, thin ones stay crooked. A
side branch hangs on its trunk by a hinge and hardly pulls on it, so a trunk passes a
small side branch without a mark. Where a daughter of comparable size leaves, the rod
is weakened: the course may change direction there, and the fork opens as a Y with a
rounded corner. Tissue moves with the vessel that displaces it: side branches are
carried along by their trunk, and an artery and a vein that run side by side keep their
side and their distance, with a slit between their walls, so that couples stay couples.

**No crossings within a system.** The plexus is planar and a system uses an edge at
most once, so its vessels cannot cross where they grew. Where the balance has made two
of them cross, it is undone locally.

    nodes = vessel_nodes(state)      # the node table (mm) of the package docstring

Nothing here draws random numbers or changes the state: the same state always gives
the same table. Flows are in mm^2 of tissue supplied, lengths in mm and calibers, where
a name says so, in micrometres.
"""

from __future__ import annotations

from typing import Any, Protocol

import numpy as np
import pandas as pd
from scipy import sparse
from scipy.sparse.linalg import splu
from scipy.spatial import cKDTree

from vivarium_eye_vessels.retina import ARTERY, VEIN, VESSEL_TYPE_NAMES

# Tether weight of a node that must not move.
PINNED = 1e7
# Rounds of three-point averaging that take the zigzag of the mesh out of a direction
# (about 0.2 mm each way) and out of the side and distance of a couple (about 0.3 mm).
TANGENT_ROUNDS = 30
COUPLE_ROUNDS = 80
# Two courses are parallel, and their vessels a couple, within this angle in degrees.
PARALLEL_DEGREES = 30.0

GEOMETRY_PARAMS: dict[str, Any] = dict(
    # --- which channels are vessels -------------------------------------------------------
    # mm^2 of tissue: below this flow a channel belongs to the capillary bed
    q_min=0.07,
    # --- calibers: lumen diameter against flow, a straight line in log-log between -------
    # --- anchors. An anchor is (flow in mm^2 of tissue, lumen diameter in um). -----------
    # (mm^2 of tissue, um): a capillary, the channel of one patch of tissue
    capillary=(0.035, 6.0),
    # (mm^2 of tissue, um): the thinnest twig that a fundus photograph shows
    twig=(0.485, 23.5),
    # (mm^2 of tissue, um): the widest arteriole that leaves the disc; the central artery
    # on the nerve head, which carries more, follows the same line beyond it
    artery_trunk=(160.0, 113.0),
    # (mm^2 of tissue, um): the same for the widest venule and the central vein
    vein_trunk=(200.0, 150.0),
    # --- paths: an elastic rod under tension on an elastic foundation --------------------
    # vessel diameters: straightening length of a vessel, the square root of its wall
    # tension over the tether stiffness; a zigzag shorter than this is pulled straight
    straighten_diameters=4.0,
    # mm: least straightening length, for the thinnest twigs
    straighten_min=0.05,
    # mm: bending length of a vessel of 100 um, the fourth root of its bending stiffness
    # over the tether stiffness; no bend of the vessel is sharper than this
    bend_100um=0.40,
    # exponent: the bending length grows as the caliber to this power, so that thin twigs
    # keep their corners
    bend_exponent=1.5,
    # relative: both lengths of a vein, those of an artery of equal caliber being 1
    vein_slack=0.85,
    # exponent: where three vessels meet, the wall tension of each is its caliber to this
    # power; it places the foot of a side branch and sets the pull of the branch on its trunk
    tension_exponent=1.25,
    # relative: least share of the tension of a side branch that pulls on its trunk; the
    # share is its tension relative to that of the continuation of the trunk if that is more
    side_pull=0.3,
    # relative: at a fork the bending stiffness of the trunk is multiplied by
    # (1 - hinge * side caliber / main caliber) ** 3
    hinge=1.0,
    # relative: but by no less than this; a fork is a rounded corner, not a knife edge
    hinge_floor=0.05,
    # bending lengths of the trunk: reach along a side branch of the displacement of its
    # trunk, which the branch follows (0: not at all)
    drag_lengths=1.5,
    # disc radii: radius of the nerve head, within which feet do not slide and forks are
    # not weakened
    disc_pin=1.0,
    # relative: tether of a branch point on the nerve head, that of an ordinary node being 1
    disc_hold=8.0,
    # --- an artery and a vein that run side by side ---------------------------------------
    # tethers: stiffness of the tissue between neighbouring nodes of an artery and a vein
    # (0: the two systems do not hold each other)
    couple=12.0,
    # mm: neighbours further apart than this are not held together
    couple_reach=0.3,
    # um: nor are vessels thinner than this
    couple_min_um=28.0,
    # mm: least gap between the walls of an artery and a vein that run in parallel
    slit=0.03,
    # relative: distance of the two vessels of a couple, their distance on the plexus being 1
    couple_spread=1.15,
    # --- subdivision ----------------------------------------------------------------------
    # mm: longest segment of the node table
    max_segment=0.05,
    # count: most pieces that one plexus edge is cut into
    max_pieces=6,
    # --- where a side branch leaves its trunk --------------------------------------------
    # relative: a foot moves at most this fraction of the plexus edge of its trunk
    slide_cap=0.45,
    # mm: and never further than this
    slide_max=0.2,
    # mm: least distance between two feet on one edge
    slide_gap=0.03,
    # mm: shorter moves are not made
    slide_min=0.02,
    # relative: where two side branches of one site stay, one of them moves this fraction
    # of the edge onwards, so that four vessels do not meet in a point
    stagger=0.4,
)


class VascularSystem(Protocol):
    """What the geometry reads of a vascular system on the plexus."""

    par: np.ndarray
    flow: np.ndarray
    attached: np.ndarray
    root: int


# ----------------------------------------------------------------------------
# calibers
# ----------------------------------------------------------------------------
def caliber_exponents(g: dict[str, Any]) -> dict[str, float]:
    """Junction exponents k (diameter ~ flow ** (1 / k)) implied by the caliber anchors:
    ``fine`` below the twig anchor, ``artery`` and ``vein`` above it."""

    def exponent(low: tuple[float, float], high: tuple[float, float]) -> float:
        return float(np.log(high[0] / low[0]) / np.log(high[1] / low[1]))

    return {
        "fine": exponent(g["capillary"], g["twig"]),
        "artery": exponent(g["twig"], g["artery_trunk"]),
        "vein": exponent(g["twig"], g["vein_trunk"]),
    }


def diameter_um(flow: np.ndarray, vtype: int, g: dict[str, Any]) -> np.ndarray:
    """Lumen diameter (um) of a vessel of this type carrying this flow (mm^2 of tissue):
    one power law from capillary to twig, another from twig to trunk."""
    k = caliber_exponents(g)
    q_twig, d_twig = g["twig"]
    rel = np.maximum(np.asarray(flow, dtype=float), 1e-12) / q_twig
    exponent = np.where(
        rel < 1.0, 1.0 / k["fine"], 1.0 / (k["vein"] if vtype == VEIN else k["artery"])
    )
    return d_twig * rel**exponent


def _wall_tension(flow: np.ndarray, vtype: int, g: dict[str, Any]) -> np.ndarray:
    """Wall tension of a vessel (arbitrary units) where three vessels meet: its caliber
    to the power ``tension_exponent``. With 1.25 and the caliber law above, the balance
    puts the two daughters of a fork about 90 degrees apart whatever their sizes, and a
    twig below the caliber of a photograph weighs almost nothing."""
    return diameter_um(flow, vtype, g) ** g["tension_exponent"]


def _rod(flow: np.ndarray, vtype: int, g: dict[str, Any]) -> tuple[np.ndarray, np.ndarray]:
    """The two lengths (mm) of the rod model, per node, for a tether stiffness of 1 per
    mm: the straightening length, proportional to the caliber, and the bending length."""
    d_mm = diameter_um(flow, vtype, g) / 1000.0
    slack = g["vein_slack"] if vtype == VEIN else 1.0
    straighten = np.maximum(g["straighten_diameters"] * d_mm, g["straighten_min"]) * slack
    bend = g["bend_100um"] * (d_mm / 0.1) ** g["bend_exponent"] * slack
    return straighten, bend


# ----------------------------------------------------------------------------
# the vessels of one system on the plexus sites
# ----------------------------------------------------------------------------
def _crossing_pairs(
    p0: np.ndarray, p1: np.ndarray, ids: np.ndarray, parents: np.ndarray
) -> np.ndarray:
    """Pairs (i, j) of segments that properly cross and do not share a node."""
    if len(p0) < 2:
        return np.zeros((0, 2), dtype=np.int64)
    mid = (p0 + p1) / 2
    half = np.linalg.norm(p1 - p0, axis=1) / 2
    pairs = cKDTree(mid).query_pairs(r=2 * float(half.max()) + 1e-9, output_type="ndarray")
    if len(pairs) == 0:
        return pairs
    i, j = pairs[:, 0], pairs[:, 1]
    adjacent = (ids[i] == parents[j]) | (ids[j] == parents[i]) | (parents[i] == parents[j])
    i, j = i[~adjacent], j[~adjacent]

    def cross(u: np.ndarray, v: np.ndarray) -> np.ndarray:
        return u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]

    d1, d2 = p1[i] - p0[i], p1[j] - p0[j]
    denom = cross(d1, d2)
    ok = np.abs(denom) > 1e-15
    safe = np.where(ok, denom, 1.0)
    t = np.where(ok, cross(p0[j] - p0[i], d2) / safe, -1)
    u = np.where(ok, cross(p0[j] - p0[i], d1) / safe, -1)
    hit = (t > 1e-9) & (t < 1 - 1e-9) & (u > 1e-9) & (u < 1 - 1e-9)
    return np.column_stack([i[hit], j[hit]])


def _select(tree: VascularSystem, pts: np.ndarray, g: dict[str, Any]) -> dict[str, Any]:
    """Sites whose channel is a vessel, as a forest of their own.

    Returns ``parent`` (index among the vessel sites, -1 for the root), ``flow``,
    ``mesh`` (their positions on the plexus) and ``site`` (their tissue sites).
    """
    par = np.asarray(tree.par, dtype=np.int64)
    flow = np.asarray(tree.flow, dtype=float)
    attached = np.asarray(tree.attached, dtype=bool)
    n_sites = len(par)
    vessel = attached & (flow >= g["q_min"])
    vessel[int(tree.root)] = True
    safe_par = np.maximum(par, 0)
    for _ in range(n_sites):  # a vessel hangs on a vessel
        orphan = vessel & (par >= 0) & ~vessel[safe_par]
        if not orphan.any():
            break
        vessel &= ~orphan
    ids = np.flatnonzero(vessel)
    remap = np.full(n_sites, -1, dtype=np.int64)
    remap[ids] = np.arange(len(ids))
    parent = np.where(par[ids] >= 0, remap[safe_par[ids]], -1)
    return dict(parent=parent, flow=flow[ids].copy(), mesh=pts[ids].astype(float), site=ids)


def _place_junctions(
    t: dict[str, Any], disc: np.ndarray, keep_out: float, g: dict[str, Any], vtype: int
) -> dict[str, int]:
    """Move the foot of every side branch to where the three wall tensions balance.

    A junction is free to slide along the trunk, so a side branch does not leave at the
    angle of the plexus edge it grew on: its foot moves along the trunk (downstream if
    it points forward, upstream if it points back) to where it meets the trunk at the
    angle of balance. A new node is put on the edge of the trunk there, and the flows of
    the pieces of that edge change accordingly. Two side branches of one site never
    keep the same foot. A moved branch that would cross another vessel goes back to its
    site. Junctions within ``keep_out`` mm of the centre of the disc stay as they are.

    ``t`` (:func:`_select`) is changed in place. Returns how many feet were moved and
    how many were sent back, and ``failed`` if the moves had to be given up as a whole.
    """
    parent, flow, mesh, site = t["parent"].copy(), t["flow"], t["mesh"], t["site"]
    n = len(parent)
    child = np.flatnonzero(parent >= 0)
    n_children = np.bincount(parent[child], minlength=n)
    junction = (n_children >= 2) & (parent >= 0)
    junction &= np.hypot(*(mesh - disc).T) > keep_out
    stats = {"moved": 0, "sent_back": 0}
    if not junction.any():
        return stats
    depth = np.zeros(n, dtype=np.int64)
    cur = parent.copy()
    for _ in range(n):  # parents are placed before their children
        if not (cur >= 0).any():
            break
        depth += cur >= 0
        cur = np.where(cur >= 0, parent[np.maximum(cur, 0)], -1)
    order = child[np.lexsort((-flow[child], parent[child]))]  # by parent, largest flow first
    start = np.searchsorted(parent[order], np.arange(n))
    tension = _wall_tension(flow, vtype, g)
    cap, gap, least = g["slide_cap"], g["slide_gap"], g["slide_min"]
    new_parent: list[int] = []
    new_flow: list[float] = []
    new_pos: list[np.ndarray] = []
    # moved branch -> how to undo the move
    home: dict[int, tuple[str, int, list[int], int]] = {}
    # junction -> its feet on the edge before it
    back_feet: dict[int, list[tuple[int, float]]] = {}
    top_of: dict[int, int] = {}  # junction -> first node of the chain that ends in it
    owner: dict[int, int] = {}  # foot on the edge before a junction -> that junction
    flow_out = flow.copy()

    def where(k: int) -> np.ndarray:
        return mesh[k] if k < n else new_pos[k - n]

    todo = np.flatnonzero(junction)
    for i in todo[np.argsort(depth[todo], kind="stable")]:
        kids = order[start[i] : start[i] + n_children[i]]
        main, sides = int(kids[0]), kids[1:]
        ahead = mesh[main] - mesh[i]
        back = mesh[i] - where(int(parent[i]))
        len_a, len_b = float(np.hypot(*ahead)), float(np.hypot(*back))
        if len_a < 1e-9 or len_b < 1e-9:
            continue
        dir_a, dir_b = ahead / len_a, back / len_b
        t0, t1 = tension[i], tension[main]
        down, up, stay = [], [], []
        for c in sides:
            v = mesh[c] - mesh[i]
            length = float(np.hypot(*v))
            if length < 1e-9:
                continue
            t2 = tension[c]
            # angles of balance of the branch: to the trunk beyond it, and to the trunk
            # before it
            total = np.arccos(
                np.clip((t0 * t0 - t1 * t1 - t2 * t2) / (2 * t1 * t2), -0.9, 0.9)
            )
            lead = np.arccos(
                np.clip((t0 * t0 + t2 * t2 - t1 * t1) / (2 * t0 * t2), -0.9, 0.9)
            )
            cos_a = float(v @ dir_a) / length
            sin_a = float(np.sqrt(max(1.0 - cos_a * cos_a, 0.0)))
            x = length * (cos_a - sin_a / np.tan(total))  # > 0: the foot belongs further on
            cos_b = float(v @ dir_b) / length
            sin_b = float(np.sqrt(max(1.0 - cos_b * cos_b, 0.0)))
            u = length * (sin_b / np.tan(lead) - cos_b)  # > 0: the foot belongs further back
            if x > least:
                down.append([x, int(c)])
            elif u > least and x < 0:
                up.append([u, int(c)])
            else:
                stay.append((cos_a, int(c)))
        if (
            len(stay) >= 2
        ):  # of two branches that stay, the one pointing most forward moves on
            stay.sort()
            down.append([g["stagger"] * len_a, stay.pop()[1]])
        for movers, limit in ((down, cap * len_a), (up, cap * len_b)):
            movers.sort(reverse=True)
            bound = min(limit, g["slide_max"])
            for m in movers:  # keep the feet apart, the furthest first
                m[0] = min(m[0], bound)
                bound = m[0] - gap
        down = [m for m in down if m[0] > least]
        up = [m for m in up if m[0] > least]
        if down:  # chain i -> feet (nearest first) -> main
            down.sort()
            carried = flow[main]
            ids = [n + len(new_parent) + k for k in range(len(down))]
            flows = [0.0] * len(down)
            for k in range(len(down) - 1, -1, -1):
                carried = carried + flow[down[k][1]]
                flows[k] = carried
            for k, (x, c) in enumerate(down):
                new_parent.append(int(i) if k == 0 else ids[k - 1])
                new_flow.append(flows[k])
                new_pos.append(mesh[i] + x * dir_a)
                parent[c] = ids[k]
                home[c] = ("down", int(i), ids, k)
            parent[main] = ids[-1]
        if up:  # chain old parent -> feet (furthest first) -> i
            up.sort()
            ids = [n + len(new_parent) + k for k in range(len(up))]
            carried = flow[i] - sum(flow[c] for _, c in up)
            flow_out[i] = carried
            for k, (u, c) in enumerate(up):
                carried = carried + flow[c]
                new_flow.append(carried)
                new_pos.append(mesh[i] - u * dir_b)
                parent[c] = ids[k]
                home[c] = ("up", int(i), ids, k)
            top = int(parent[i])
            for k in range(len(up)):
                new_parent.append(ids[k + 1] if k + 1 < len(up) else top)
            parent[i] = ids[0]
            top_of[int(i)] = ids[-1]
            owner.update({k: int(i) for k in ids})
            back_feet[int(i)] = [(ids[k], up[k][0] / len_b) for k in range(len(up))]
    if not new_parent:
        return stats
    parent = np.r_[parent, np.array(new_parent, dtype=np.int64)]
    flow_all = np.r_[flow_out, np.array(new_flow)]
    mesh_all = np.vstack([mesh, np.array(new_pos)])
    site_all = np.r_[site, np.full(len(new_parent), -1, dtype=np.int64)]
    moved = np.zeros(len(parent), bool)
    moved[list(home)] = True
    clean = False
    for _ in range(30):  # a moved branch left its plexus edge: it may not cross anything
        ch = np.flatnonzero(parent >= 0)
        pairs = _crossing_pairs(mesh_all[parent[ch]], mesh_all[ch], ch, parent[ch])
        if len(pairs) == 0:
            clean = True
            break
        # the first edge of a branch is the chain of pieces that ends in it
        bad = np.unique([owner.get(int(k), int(k)) for k in ch[pairs.ravel()]])
        bad = bad[bad < n]
        bad = bad[moved[bad]]
        if len(bad) == 0:
            break
        for c in bad:  # back to its site; the feet stay on the trunk as plain nodes
            c = int(c)
            kind, at, ids, k = home[c]
            if kind == "down":
                flow_all[ids[: k + 1]] -= flow[c]
            else:
                flow_all[ids[:k]] += flow[c]
                flow_all[at] += flow[c]
            parent[top_of.get(c, c)] = at
            for foot, share in back_feet.get(c, []):  # its own feet follow its first edge
                mesh_all[foot] = mesh[c] - share * (mesh[c] - mesh[at])
            moved[c] = False
            stats["sent_back"] += 1
    if not clean:
        ch = np.flatnonzero(parent >= 0)
        if len(_crossing_pairs(mesh_all[parent[ch]], mesh_all[ch], ch, parent[ch])):
            # the junctions stay as the plexus has them
            stats["moved"], stats["failed"] = 0, 1
            return stats
    stats["moved"] = int(moved.sum())
    t.update(parent=parent, flow=flow_all, mesh=mesh_all, site=site_all)
    return stats


def _main_child(parent: np.ndarray, flow: np.ndarray) -> np.ndarray:
    """The child that carries the most flow (-1 for a tip)."""
    main = np.full(len(parent), -1, dtype=np.int64)
    has = np.flatnonzero(parent >= 0)
    if len(has) == 0:
        return main
    order = has[np.lexsort((flow[has], parent[has]))]
    last = np.r_[parent[order][1:] != parent[order][:-1], True]
    main[parent[order][last]] = order[last]
    return main


def _subdivide(t: dict[str, Any], longest: float, max_pieces: int) -> dict[str, Any]:
    """Split every segment into equal pieces no longer than ``longest`` (at most
    ``max_pieces``). The inserted nodes come after the given ones and have no site."""
    parent, flow, mesh, site = t["parent"], t["flow"], t["mesh"], t["site"]
    n = len(parent)
    child = np.flatnonzero(parent >= 0)
    par = parent[child]
    length = np.hypot(*(mesh[child] - mesh[par]).T)
    pieces = np.clip(np.ceil(length / longest), 1, max_pieces).astype(np.int64)
    extra = pieces - 1
    total = int(extra.sum())
    first = n + np.cumsum(extra) - extra  # id of the first inserted node of each segment
    seg = np.repeat(np.arange(len(child)), extra)
    j = np.arange(total) - np.repeat(first - n, extra)
    frac = ((j + 1) / pieces[seg])[:, None]
    new_ids = n + np.arange(total)
    parent2 = np.r_[parent, np.where(j == 0, par[seg], new_ids - 1)]
    split = extra > 0
    parent2[child[split]] = first[split] + extra[split] - 1
    return dict(
        parent=parent2,
        flow=np.r_[flow, flow[child][seg]],
        mesh=np.vstack([mesh, mesh[par][seg] * (1 - frac) + mesh[child][seg] * frac]),
        site=np.r_[site, np.full(total, -1, dtype=np.int64)],
    )


def _prepare(
    tree: VascularSystem, pts: np.ndarray, anat: dict[str, Any], g: dict[str, Any], vtype: int
) -> tuple[dict[str, Any], dict[str, Any]]:
    """One system on fine nodes, still on the plexus: vessels selected, feet placed,
    segments subdivided.

    Returns the system and what was done to it. Of its entries, ``mesh`` is the planar
    configuration that every path starts from and ``rest`` the length of the segment
    above each node in it. ``main`` is the child with the most flow: a course is a
    chain of main children, and a side branch is the head of a new course.
    ``foot`` is the node of the trunk on which the course of a node hangs (-1 for the
    course of a root) and ``along`` the distance of the node from that foot.
    """
    disc = np.asarray(anat["disc"], dtype=float)[:2]
    disc_radius = float(anat["disc_radius"])
    t = _select(tree, pts, g)
    stats = {"sites": int(len(t["parent"]))}
    stats.update(_place_junctions(t, disc, 1.05 * disc_radius * g["disc_pin"], g, vtype))
    f = _subdivide(t, g["max_segment"], g["max_pieces"])
    parent, mesh, flow = f["parent"], f["mesh"], f["flow"]
    n = len(parent)
    child = np.flatnonzero(parent >= 0)
    par = parent[child]
    rest = np.zeros(n)
    rest[child] = np.maximum(np.hypot(*(mesh[child] - mesh[par]).T), 1e-5)
    main = _main_child(parent, flow)
    n_children = np.bincount(par, minlength=n)
    is_main = np.zeros(n, bool)
    is_main[child] = main[par] == child
    head = np.where(is_main, parent, np.arange(n))  # ends as the first node of the course
    along = np.where(is_main, rest, 0.0)
    for _ in range(40):
        if np.array_equal(head[head], head):
            break
        along = along + along[head]
        head = head[head]
    foot = parent[head]
    along = along + rest[head]
    straighten, bend = _rod(flow, vtype, g)
    tether = (
        np.bincount(par, 0.5 * rest[child], n) + np.bincount(child, 0.5 * rest[child], n)
    ).astype(float)
    on_disc = np.hypot(*(mesh - disc).T) <= 1.02 * g["disc_pin"] * disc_radius
    f.update(
        rest=rest,
        main=main,
        n_children=n_children,
        is_main=is_main,
        foot=foot,
        along=along,
        straighten=straighten,
        bend=bend,
        tether=tether,
        on_disc=on_disc,
        radius=diameter_um(flow, vtype, g) / 2000.0,
    )
    return f, stats


# ----------------------------------------------------------------------------
# the balance of the rods
# ----------------------------------------------------------------------------
def _energy(
    f: dict[str, Any], g: dict[str, Any], offset: int
) -> tuple[list[np.ndarray], list[np.ndarray], list[np.ndarray], np.ndarray]:
    """The quadratic energy of one system as matrix entries (rows, columns, values) and
    the tether weight of every node.

    With the tether stiffness of the tissue as the unit (1 per mm of vessel), node
    positions x, their places a on the plexus, a parent p and a main child m::

        E = sum over nodes      k |x - a|^2                 tether, k half the length
                                                            of the node's segments
          + sum over segments   s (Ls^2 / l) |x - x_p|^2    tension, l the length of
                                                            the segment on the plexus
          + sum over (p, i, m)  h Lb^4 l |curvature at i|^2 bending along the course

    Ls and Lb are the straightening and the bending length of the vessel
    (:func:`_rod`), and the curvature is the three-point second difference for unequal
    segments. Roots and tips are pinned. A side branch pulls on its trunk with the share
    s of its tension only, and no bending term joins the direction of the trunk to that
    of the branch: it is hinged. Where a side branch leaves, the bending stiffness of
    the trunk is weakened by h, the more the larger the branch. On the nerve head the
    trunks are smooth arcs: branch points are held more firmly, forks are not weakened,
    and the two largest vessels of a root are one rod through the root.
    """
    parent, rest, main = f["parent"], f["rest"], f["main"]
    n = len(parent)
    child = np.flatnonzero(parent >= 0)
    par = parent[child]
    hold = f["tether"].copy()
    hold[f["on_disc"] & (f["n_children"] >= 2)] *= g["disc_hold"]
    hold[(parent < 0) | (f["n_children"] == 0)] = PINNED
    tension = f["straighten"] ** 2
    w = tension[child] / rest[child]
    side = child[~f["is_main"][child]]
    ratio = np.zeros(n)  # caliber of a side branch relative to the continuation of its trunk
    ratio[side] = f["radius"][side] / f["radius"][np.maximum(main[parent[side]], 0)]
    share = np.ones(n)
    share[side] = np.clip(ratio[side] ** g["tension_exponent"], g["side_pull"], 1.0)
    w *= share[child]
    # bending along the course through every inner node, hinged where a side branch leaves
    inner = np.flatnonzero((parent >= 0) & (main >= 0))
    up, down = parent[inner], main[inner]
    lp, lm = rest[inner], rest[down]
    cp, cm = 2.0 / ((lp + lm) * lp), 2.0 / ((lp + lm) * lm)
    ci = -(cp + cm)
    largest = np.zeros(n)
    np.maximum.at(largest, parent[side], ratio[side])
    hinge = np.maximum(
        np.clip(1.0 - g["hinge"] * largest[inner], 0.0, 1.0) ** 3, g["hinge_floor"]
    )
    hinge[f["on_disc"][inner]] = 1.0
    stiff = f["bend"][inner] ** 4 * 0.5 * (lp + lm) * hinge
    roots = np.flatnonzero((parent < 0) & (f["n_children"] >= 2))
    if len(roots):
        second = np.full(n, -1, dtype=np.int64)
        rest_of = child[(main[par] != child) & np.isin(par, roots)]
        order = rest_of[np.argsort(f["flow"][rest_of], kind="stable")]
        second[parent[order]] = order  # the last written is the largest of the others
        roots = roots[second[roots] >= 0]
        r_up, r_down = second[roots], main[roots]
        r_lp, r_lm = rest[r_up], rest[r_down]
        up, inner, down = np.r_[up, r_up], np.r_[inner, roots], np.r_[down, r_down]
        cp = np.r_[cp, 2.0 / ((r_lp + r_lm) * r_lp)]
        cm = np.r_[cm, 2.0 / ((r_lp + r_lm) * r_lm)]
        ci = -(cp + cm)
        stiff = np.r_[
            stiff, np.minimum(f["bend"][r_up], f["bend"][r_down]) ** 4 * 0.5 * (r_lp + r_lm)
        ]
    rows = [np.arange(n), child, par, child, par]
    cols = [np.arange(n), child, par, par, child]
    vals = [hold, w, w, -w, -w]
    index, coef = (up, inner, down), (cp, ci, cm)
    for a in range(3):
        for b in range(3):
            rows.append(index[a])
            cols.append(index[b])
            vals.append(stiff * coef[a] * coef[b])
    return [r + offset for r in rows], [c + offset for c in cols], vals, hold


def _tangent(f: dict[str, Any]) -> np.ndarray:
    """Unit direction of the course of the vessel at every node: its direction on the
    plexus, averaged along the course so that the zigzag of the mesh is not in it."""
    parent, main, mesh = f["parent"], f["main"], f["mesh"]
    here = np.arange(len(parent))
    ahead = np.where(main >= 0, main, here)
    back = np.where(parent >= 0, parent, here)
    d = mesh[ahead] - mesh[back]
    d = d / np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-12)[:, None]
    back = np.where(f["is_main"], back, here)  # the averaging stays on the course
    for _ in range(TANGENT_ROUNDS):
        d = (d + d[back] + d[ahead]) / 3.0
    return d / np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-12)[:, None]


def _couples(fa: dict[str, Any], fv: dict[str, Any], g: dict[str, Any]) -> dict[str, Any]:
    """The tissue between the arteries ``fa`` and the veins ``fv``.

    Every artery node with a vein node beside it is tied to that node by a spring on
    their offset, so that the two rods, each smoothed in its own way, move as one bundle
    and a crossing keeps its place. Where the two run in parallel they are a couple:
    the artery stays on the side of the vein on which the plexus has it, at the distance
    at which the plexus has it times ``couple_spread``, and no closer than the two radii
    and a slit. Side and distance are averaged along the artery, so that a zigzag of the
    plexus does not make a couple cross back and forth; where the plexus really takes
    the artery to the other side, the averaged side passes through zero, the rule lets
    go and the vessels cross once.

    Returns the tied nodes ``a`` and ``v``, the stiffness ``c`` of each tie, the
    ``offset`` it asks for (artery minus vein) and the number ``n_side`` of ties
    between the vessels of a couple.
    """
    empty = dict(
        a=np.zeros(0, np.int64),
        v=np.zeros(0, np.int64),
        c=np.zeros(0),
        offset=np.zeros((0, 2)),
        n_side=0,
    )
    if g["couple"] <= 0:
        return empty
    least = g["couple_min_um"] / 2000.0
    ia, iv = np.flatnonzero(fa["radius"] >= least), np.flatnonzero(fv["radius"] >= least)
    if len(ia) == 0 or len(iv) == 0:
        return empty
    dist, j = cKDTree(fv["mesh"][iv]).query(
        fa["mesh"][ia], distance_upper_bound=g["couple_reach"]
    )
    ok = np.isfinite(dist)
    a, v, dist = ia[ok], iv[j[ok]], dist[ok]
    offset = fa["mesh"][a] - fv["mesh"][v]
    along_vein = _tangent(fv)[v]
    across = np.column_stack([-along_vein[:, 1], along_vein[:, 0]])
    parallel = np.abs((_tangent(fa)[a] * along_vein).sum(1)) > np.cos(
        np.radians(PARALLEL_DEGREES)
    )
    lateral = (offset * across).sum(1)
    na = len(fa["parent"])
    total, apart, weight = np.zeros(na), np.zeros(na), np.zeros(na)
    total[a[parallel]], apart[a[parallel]], weight[a[parallel]] = (
        lateral[parallel],
        dist[parallel],
        1.0,
    )
    up = np.where(fa["parent"] >= 0, fa["parent"], np.arange(na))
    down = np.where(fa["main"] >= 0, fa["main"], np.arange(na))
    for _ in range(COUPLE_ROUNDS):
        total = (total + total[up] + total[down]) / 3.0
        apart = (apart + apart[up] + apart[down]) / 3.0
        weight = (weight + weight[up] + weight[down]) / 3.0
    side = total[a] / np.maximum(weight[a], 1e-9)
    spacing = apart[a] / np.maximum(weight[a], 1e-9)
    need = fa["radius"][a] + fv["radius"][v] + g["slit"]
    coupled = parallel & (weight[a] > 0.5) & (np.abs(side) > 0.35 * need)
    target = np.sign(side) * np.maximum(g["couple_spread"] * spacing, need)
    offset[coupled] = target[coupled, None] * across[coupled]
    c = (
        g["couple"]
        * np.minimum(fa["tether"][a], fv["tether"][v])
        * np.exp(-((dist / g["couple_reach"]) ** 2))
    )
    return dict(a=a, v=v, c=c, offset=offset, n_side=int(coupled.sum()))


def _drag(f: dict[str, Any], shift: np.ndarray, g: dict[str, Any]) -> np.ndarray:
    """Displacement of the tissue around every node caused by the vessels upstream of
    its course: a side branch is carried along by the node of the trunk it hangs on,
    less and less with the distance from its foot. ``shift`` is the displacement of
    every node from its place on the plexus."""
    foot, along = f["foot"], f["along"]
    has = foot >= 0
    safe = np.maximum(foot, 0)
    decay = np.where(
        has, np.exp(-along / np.maximum(g["drag_lengths"] * f["bend"][safe], 1e-6)), 0.0
    )[:, None]
    drag = np.zeros((len(foot), 2))
    for _ in range(60):  # the drag of a trunk reaches the branches of its branches
        new = (shift[safe] + drag[safe]) * decay
        if np.abs(new - drag).max() < 1e-7:
            break
        drag = new
    return drag


def _remove_crossings(
    pos: np.ndarray, safe: np.ndarray, parent: np.ndarray, flow: np.ndarray
) -> int:
    """Undo the balance where it made two vessels of one system cross.

    First the thinner vessel follows the displacement of the larger one: it lies in
    tissue that the larger vessel carried along. If that does not help, the nodes
    involved, then their neighbours in the tree, fall back towards their places on the
    plexus (``safe``), which is planar. ``pos`` is changed in place. Returns the number
    of nodes that were touched.
    """
    n = len(parent)
    child = np.flatnonzero(parent >= 0)
    par = parent[child]
    touched = np.zeros(n, bool)
    for round_ in range(40):
        pairs = _crossing_pairs(pos[par], pos[child], child, par)
        if len(pairs) == 0:
            return int(touched.sum())
        a, b = child[pairs[:, 0]], child[pairs[:, 1]]
        swap = flow[a] > flow[b]
        low, high = np.where(swap, b, a), np.where(swap, a, b)
        if round_ < 4:
            carry = np.zeros((n, 2))
            weight = np.zeros(n)
            shift = pos[high] - safe[high]
            carry[low] = shift
            weight[low] = 1.0
            limit = np.zeros(n)
            limit[low] = flow[high]
            frontier = np.unique(low)
            for fall in (1.0, 0.7, 0.4):  # neighbours along the thinner vessel follow less
                up = parent[frontier]
                ok = (up >= 0) & (weight[np.maximum(up, 0)] == 0)
                ok &= flow[np.maximum(up, 0)] < limit[frontier]
                src_up, up = frontier[ok], up[ok]
                down_mask = (weight[child] == 0) & np.isin(par, frontier)
                down, src_down = child[down_mask], par[down_mask]
                new = np.r_[up, down]
                src = np.r_[src_up, src_down]
                if len(new) == 0:
                    break
                carry[new] = carry[src]
                limit[new] = limit[src]
                weight[new] = fall
                frontier = np.unique(new)
            sel = np.flatnonzero(weight > 0)
            w = weight[sel, None]
            pos[sel] = w * (safe[sel] + carry[sel]) + (1 - w) * pos[sel]
            touched[sel] = True
            continue
        grow = np.zeros(n, bool)
        grow[np.r_[a, b, parent[a], parent[b]]] = True
        for _ in range(min(round_ - 3, 25)):  # widen the neighbourhood that falls back
            up = parent[grow & (parent >= 0)]
            grow[up] = True
            grow[child[grow[par]]] = True
        ring = grow.copy()
        up = parent[ring & (parent >= 0)]
        ring[up] = True
        ring[child[ring[par]]] = True
        ring &= ~grow
        pos[grow] = safe[grow]
        pos[ring] = 0.5 * (pos[ring] + safe[ring])
        touched |= grow | ring
    pos[:] = safe
    return int(n)


def vessel_nodes(state: dict[str, Any], params: dict[str, Any] | None = None) -> pd.DataFrame:
    """The node table (mm) of the arteriole and venule trees as they are in ``state``.

    ``params`` overrides entries of ``GEOMETRY_PARAMS``. The table can be had at any
    step: the root of each system is a row of it from the start. Its
    ``attrs["stats"]`` say what the geometry did: per system the number of vessel
    ``sites``, the feet that were ``moved`` along their trunks and those ``sent_back``,
    the largest displacement from the plexus (``max_shift_mm``) and the nodes that the
    removal of crossings touched (``uncrossed``); for both, the ties between arteries
    and veins (``couples``) and those of them between the vessels of a couple
    (``couples_side_by_side``).
    """
    g = dict(GEOMETRY_PARAMS)
    if params:
        g.update(params)
    pts = np.asarray(state["pts"], dtype=float)
    anat = state["anat"]
    stats: dict[str, Any] = {
        "shared_edges_cut": state.get("shared_edges_cut", 0),
        "step": state.get("step"),
    }
    with np.errstate(all="ignore"):
        systems = {}
        for vtype in (ARTERY, VEIN):
            name = VESSEL_TYPE_NAMES[vtype]
            systems[vtype], stats[name] = _prepare(state["trees"][vtype], pts, anat, g, vtype)
        fa, fv = systems[ARTERY], systems[VEIN]
        na, nv = len(fa["parent"]), len(fv["parent"])
        n = na + nv
        # one linear system: tether, tension and bending of both trees, and the tissue
        # between arteries and veins
        rows_a, cols_a, vals_a, hold_a = _energy(fa, g, 0)
        rows_v, cols_v, vals_v, hold_v = _energy(fv, g, na)
        pair = _couples(fa, fv, g)
        pa, pv, pc = pair["a"], pair["v"] + na, pair["c"]
        rows = np.concatenate(rows_a + rows_v + [pa, pv, pa, pv])
        cols = np.concatenate(cols_a + cols_v + [pa, pv, pv, pa])
        vals = np.concatenate(vals_a + vals_v + [pc, pc, -pc, -pc])
        matrix = sparse.coo_matrix((vals, (rows, cols)), shape=(n, n)).tocsc()
        hold = np.r_[hold_a, hold_v]
        mesh = np.vstack([fa["mesh"], fv["mesh"]])
        pull = np.zeros((n, 2))
        np.add.at(pull, pa, pc[:, None] * pair["offset"])
        np.add.at(pull, pv, -pc[:, None] * pair["offset"])
        solve = splu(matrix).solve
        pos = solve(hold[:, None] * mesh + pull)
        if g["drag_lengths"] > 0:
            # second pass: the tissue of a side branch has moved with its trunk
            shift = pos - mesh
            drag = np.vstack([_drag(fa, shift[:na], g), _drag(fv, shift[na:], g)])
            free = (hold < PINNED)[:, None]
            pos = solve(hold[:, None] * (mesh + np.where(free, drag, 0.0)) + pull)
        stats["couples"] = int(len(pa))
        stats["couples_side_by_side"] = pair["n_side"]
        frames, offset = [], 0
        for vtype, lo, hi in ((ARTERY, 0, na), (VEIN, na, n)):
            f = systems[vtype]
            path = np.ascontiguousarray(pos[lo:hi])
            of_system = stats[VESSEL_TYPE_NAMES[vtype]]
            of_system["max_shift_mm"] = float(np.hypot(*(path - f["mesh"]).T).max())
            of_system["uncrossed"] = _remove_crossings(
                path, f["mesh"], f["parent"], f["flow"]
            )
            frames.append(
                pd.DataFrame(
                    {
                        "x": path[:, 0],
                        "y": path[:, 1],
                        "z": 0.0,
                        "parent": np.where(f["parent"] >= 0, f["parent"] + offset, -1),
                        "radius": f["radius"],
                        "vtype": vtype,
                        "layer": 0,
                        "link": -1,
                        "flow": f["flow"],
                        "site": f["site"],
                    },
                    index=np.arange(offset, offset + hi - lo),
                )
            )
            offset += hi - lo
    nodes = pd.concat(frames)
    nodes.attrs["stats"] = stats
    nodes.attrs["anat"] = {
        "disc": [float(v) for v in np.asarray(anat["disc"]).ravel()[:2]],
        "disc_radius": float(anat["disc_radius"]),
        "fovea": [float(v) for v in np.asarray(anat["fovea"]).ravel()[:2]],
    }
    return nodes
