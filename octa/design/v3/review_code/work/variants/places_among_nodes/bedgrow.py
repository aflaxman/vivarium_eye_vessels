"""One bed of one field, grown by sprouts and written into the graph of the field.

``grow_bed`` takes what the field knows of a bed (how much capillary it should hold at a place,
its depth, what sprouts may not enter, the axis they lean to, and the places where the units of
the eye meet the bed) and returns the bed as nodes and vessels of the field's ``Net``.
"""

from __future__ import annotations

from typing import Any, Callable

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components, dijkstra
from scipy.spatial import cKDTree

import hashing as H
import sprout as SP


class LatticeField:
    """Values of a function of the place on a square lattice at absolute coordinates, read at
    the lattice site of a place: the same number for a place in every field that holds it."""

    def __init__(self, box: tuple[float, float, float, float], pitch: float, fn: Callable):
        self.pitch = pitch
        self.i0, self.j0 = int(np.floor(box[0] / pitch)) - 1, int(np.floor(box[1] / pitch)) - 1
        self.nx, self.ny = int(np.floor(box[2] / pitch)) + 2 - self.i0, int(np.floor(box[3] / pitch)) + 2 - self.j0
        gx, gy = np.meshgrid((self.i0 + np.arange(self.nx) + 0.5) * pitch, (self.j0 + np.arange(self.ny) + 0.5) * pitch)
        self.values = [np.asarray(v).reshape(self.ny, self.nx) for v in fn(gx.ravel(), gy.ravel())]

    def __call__(self, x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, ...]:
        ix = np.clip(np.floor(np.asarray(x) / self.pitch).astype(np.int64) - self.i0, 0, self.nx - 1)
        iy = np.clip(np.floor(np.asarray(y) / self.pitch).astype(np.int64) - self.j0, 0, self.ny - 1)
        return tuple(v[iy, ix] for v in self.values)


def blend_axes(parts: list[tuple[np.ndarray, np.ndarray, np.ndarray]]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Weighted mean of axes (unit vectors whose sign does not matter), as vectors of the doubled
    angle. Returns the unit vector of the mean axis and its coherence (0 none, 1 all agree)."""
    cx = sum(w * (ux * ux - uy * uy) for ux, uy, w in parts)
    cy = sum(w * (2 * ux * uy) for ux, uy, w in parts)
    total = sum(w for _, _, w in parts)
    angle = 0.5 * np.arctan2(cy, cx)
    coherence = np.hypot(cx, cy) / np.maximum(total, 1e-9) * np.minimum(total, 1.0)
    return np.cos(angle), np.sin(angle), np.clip(coherence, 0.0, 1.0)


def _ways(n: int, a: np.ndarray, b: np.ndarray, weight: np.ndarray, roots: np.ndarray, reach: float = np.inf):
    """Shortest way along the vessels from every node to one of ``roots``: its length and the
    next node on it (-1 at a root and where there is none).

    (Round 3) A way longer than ``reach`` is none: the node has no way (cost inf, next node -1). A way of at most
    ``reach`` lies within ``reach`` of its node, so it and its length are fixed by the tissue within that distance;
    without the limit the way of a node far from every root, and with it the direction in which its vessel is
    written, hung on what the built box held (found with the two planes of the intermediate bed, whose places
    are far apart: 17 pieces of a field proper differed between two fields)."""
    if len(roots) == 0:
        return np.full(n, np.inf), np.full(n, -1, np.int64)
    rows, cols = np.r_[a, b, np.full(len(roots), n)], np.r_[b, a, roots]
    graph = coo_matrix((np.r_[weight, weight, np.full(len(roots), 1e-9)], (rows, cols)), shape=(n + 1, n + 1)).tocsr()
    cost, parent = dijkstra(graph, indices=n, return_predecessors=True, limit=reach + 1e-6)
    cost, parent = cost[:n], parent[:n].astype(np.int64)
    parent = np.where((parent < 0) | (parent == n) | ~np.isfinite(cost), -1, parent)
    parent[roots] = -1
    return cost, parent


def _gathered(parent: np.ndarray, cost: np.ndarray, reach: float = np.inf) -> np.ndarray:
    """Number of nodes whose way passes through each node (itself included); a node whose way is
    longer than ``reach`` is not counted, so that the number is fixed by the tissue within reach."""
    n = len(parent)
    hops = np.zeros(n, np.int32)
    walker = np.flatnonzero(parent >= 0)
    at = parent[walker]
    while len(walker):  # every node walks its way to the root and counts its steps
        hops[walker] += 1
        at = parent[at]
        on = at >= 0
        walker, at = walker[on], at[on]
    size = (np.isfinite(cost) & (cost <= reach)).astype(np.int64)
    order = np.argsort(-hops, kind="stable")
    level = hops[order]
    bounds = np.flatnonzero(np.r_[True, level[1:] != level[:-1], True])
    for k in range(len(bounds) - 1):  # from the far ends inward, one level of the ways at a time
        if level[bounds[k]] == 0:
            break
        nodes = order[bounds[k] : bounds[k + 1]]
        np.add.at(size, parent[nodes], size[nodes])
    return size


def grow_bed(
    *, key: np.uint64, net: Any, name: str, label: int, box: tuple[float, float, float, float], length_fn: Callable,
    depth_fn: Callable, barrier: Callable, axis: Callable, special: Any, p: dict[str, Any], lumen: float, roles: dict[str, int],
    centre: tuple[float, float] | None = None, stats: dict | None = None, out: dict | None = None, inner_limit: Callable | None = None,
    can_dive: Callable | None = None, rim: Callable | None = None, rim_sites: dict | None = None, rise: Callable | None = None,
    sub: int = 0, store: str | None = None, plateau: float | None = None, stop: Callable | None = None, warp_fn: Callable | None = None,
    depth_nodes: Callable | None = None,
) -> np.ndarray:
    """Grow the bed ``name`` and add it to ``net``. Returns the node of every special point (-1
    where no vessel came to it); ``out[name]`` gets what later steps need of the bed's nodes."""
    G = {**SP.GROW, **p["grow"]["all"], **p["grow"][name]}
    s = G["step"]
    # (round 3) ``sub``: the sub-plane of a bed that is grown in two planes (each has its own names for every hash);
    # ``store``: the name under which its nodes and numbers are kept; ``plateau``: the length it holds where complete;
    # ``stop``: the seam (sprout.grow); ``warp_fn(x, y)``: the share of the waviness of the tissue that a node takes
    bkey = H.hash_u64(key, 777, label) if sub == 0 else H.hash_u64(key, 777, label, sub)
    store = name if store is None else store
    stream = H.STREAMS["seeds_" + name]
    # ---------------------------------------------------------------- what stands before growth
    sxy = np.array(special.xy, float).reshape(-1, 2)
    n_sp = len(sxy)
    what = np.array(special.what, np.int8)
    # ---------------------------------------------------------------- lattice seeds
    # What growth is driven by. The length that growth leaves follows the length it is driven for by a
    # power below one (measured: 0.55, design.md section 3), so the drive is the wanted length raised by the inverse.
    plateau = p["length"][name] if plateau is None else plateau

    def drive(px, py):
        return G["drive"] * plateau * (np.maximum(length_fn(px, py), 1e-6) / plateau) ** (1.0 / G["response"])

    seeds = SP.matern_seeds(bkey, stream, box, G["lattice"], lambda x, y: G["seed_c"] * drive(x, y) ** 2, G["hard"])
    depth_s, _, _ = barrier(seeds["x"], seeds["y"])
    keep = (depth_s < 0.3) & (length_fn(seeds["x"], seeds["y"]) >= G["least_length"])
    if n_sp:  # no seed on top of a place
        d, _ = cKDTree(sxy).query(np.column_stack([seeds["x"], seeds["y"]]), distance_upper_bound=0.05)
        keep &= ~(d < 0.016)
    lx, ly, li, lj = seeds["x"][keep], seeds["y"][keep], seeds["i"][keep], seeds["j"][keep]
    n_lat = len(lx)
    ux, uy, coh = axis(lx, ly)
    spread = np.deg2rad(G["seed_dev_deg"]) * (1.0 - G["seed_dev_tight"] * coh)
    hx, hy = SP._rotate(ux, uy, spread * H.hash_normal(bkey, stream, li, lj, 5))
    third = H.hash01(bkey, stream, li, lj, 6) < G["third"]
    side = np.where(H.hash01(bkey, stream, li, lj, 7) < 0.5, 1.0, -1.0)
    lo, hi = G["third_angle_deg"]
    tx, ty = SP._rotate(hx, hy, side * np.deg2rad(lo + (hi - lo) * H.hash01(bkey, stream, li, lj, 8)))
    lat = np.arange(n_lat)
    node = np.r_[lat, lat, lat[third]] + n_sp
    arm_no = np.r_[np.zeros(n_lat, np.int64), np.ones(n_lat, np.int64), np.full(int(third.sum()), 2)]
    which = np.r_[lat, lat, lat[third]]
    skey = H.hash_u64(bkey, stream, li[which], lj[which], 10 + arm_no)
    s_hx, s_hy = np.r_[hx, -hx, tx[third]], np.r_[hy, -hy, ty[third]]
    s_start = np.floor(H.hash01(skey, H.STREAMS["branch"], 99) * (G["start_spread"] + 0.999)).astype(np.int64)
    s_cross = arm_no == 2
    n_arm = len(node)
    # ---------------------------------------------------------------- sprouts of the places
    sp = special.sprouts
    if len(sp):
        rows = np.array([q[0] for q in sp], np.int64)
        ang = np.array([q[1] for q in sp], float)
        free = np.array([q[2] for q in sp], np.int64)
        arm_steps = np.array([q[3] for q in sp], np.int64)
        arm_attr = np.array([q[4] for q in sp], np.int64)
        number = np.array([q[5] for q in sp], np.int64)
        stays = np.array([q[6] for q in sp], bool)
        ci, cj = H.cell_names(sxy[rows, 0], sxy[rows, 1])
        pkey = H.hash_u64(bkey, H.STREAMS["place"], ci, cj, number)
        node = np.r_[node, rows]
        skey = np.r_[skey, pkey]
        s_hx, s_hy = np.r_[s_hx, np.cos(ang)], np.r_[s_hy, np.sin(ang)]
        s_start = np.r_[s_start, np.zeros(len(rows), np.int64)]
        s_cross = np.r_[s_cross, np.zeros(len(rows), bool)]
    else:
        free, arm_steps, arm_attr, stays = np.zeros(0, np.int64), np.zeros(0, np.int64), np.zeros(0, np.int64), np.zeros(0, bool)
    s_free = np.r_[np.zeros(n_arm, np.int64), free]
    s_armsteps = np.r_[np.zeros(n_arm, np.int64), arm_steps]
    s_attr = np.r_[np.full(n_arm, -1, np.int64), arm_attr]
    links = special.links
    fixed = dict(
        x=np.r_[sxy[:, 0], lx], y=np.r_[sxy[:, 1], ly],
        capture=np.r_[np.array(special.capture, bool), np.ones(n_lat, bool)], port=np.r_[np.array(special.port, bool), np.zeros(n_lat, bool)],
        ea=np.array([q[0] for q in links], np.int64), eb=np.array([q[1] for q in links], np.int64),
    )
    sd = dict(node=node, hx=s_hx, hy=s_hy, key=skey, start=s_start, cross=s_cross, free=s_free, arm=s_armsteps, stays=np.r_[np.zeros(n_arm, bool), stays])
    # ---------------------------------------------------------------- places of the second wave
    sites = SP.lattice_sites(bkey, H.STREAMS["wave2"], box, G["lattice"])
    depth_2, _, _ = barrier(sites["x"], sites["y"])
    length_2 = length_fn(sites["x"], sites["y"])
    ok = (depth_2 <= 0.0) & (length_2 >= G["least_length"])
    wx, wy, wi, wj = sites["x"][ok], sites["y"][ok], sites["i"][ok], sites["j"][ok]
    u2x, u2y, coh2 = axis(wx, wy)
    turn2 = np.deg2rad(G["second_dev_deg"]) * H.hash_normal(bkey, H.STREAMS["wave2"], wi, wj, 5) + np.deg2rad(G["second_turn_deg"])
    h2x, h2y = SP._rotate(u2x, u2y, turn2)
    # (round 3, second version) ``far_even``: 0: tissue sends out a sprout of the second wave when it is farther from every vessel than ``far``
    # over the length asked for at the place (sprouts; v1). With a share q the distance is far / (length ** (1 - q) * plateau ** q): where
    # less is asked for (a sparse eye, a thin patch) the holes that are filled are not as much wider as before. In the sparse eye 6006 the
    # deep bed closed 0.70 of the window at 2 mm nasal and its mean loop was 17,000 um2 (log.md 17:10).
    far_at = G["far"] / (length_2[ok] ** (1.0 - G["far_even"]) * plateau ** G["far_even"])
    second = dict(x=wx, y=wy, far=far_at, rank=sites["rank"][ok], key=H.hash_u64(bkey, H.STREAMS["wave2"], wi, wj, 9), hx=h2x, hy=h2y)
    if G["far"] <= 0:
        second = None
    if rim_sites is not None and len(rim_sites["x"]):  # places on the inner edge of the bed (they outrank the places of the lattice)
        ri, rj = H.cell_names(rim_sites["x"], rim_sites["y"])
        edge = dict(x=rim_sites["x"], y=rim_sites["y"], far=np.full(len(ri), G["rim_far"]), rank=1.0 + H.hash01(bkey, H.STREAMS["wave2"], ri, rj, 21),
                    key=H.hash_u64(bkey, H.STREAMS["wave2"], ri, rj, 22), hx=rim_sites["hx"], hy=rim_sites["hy"])
        if second is None:
            second = dict(edge, rim=np.ones(len(ri), bool))
        else:
            n_lattice = len(second["x"])
            second = {k: np.r_[second[k], edge[k]] for k in edge}
            second["rim"] = np.r_[np.zeros(n_lattice, bool), np.ones(len(ri), bool)]
    # ---------------------------------------------------------------- growth
    g = SP.grow(bkey, box, fixed, sd, axis, barrier, G, second, side_room=lambda px, py: G["room"] / drive(px, py), can_dive=can_dive, rim=rim, rise=rise, stop=stop)
    # two tips that left one node and turned to the same vessel have made the same step: their nodes are one node
    cells = np.column_stack([np.round(g["x"] * 1e7), np.round(g["y"] * 1e7)]).astype(np.int64)
    _, first, inverse = np.unique(cells, axis=0, return_index=True, return_inverse=True)
    same = first[np.ravel(inverse)]
    g["dive_node"], g["rise_node"] = same[g["dive_node"]], same[g["rise_node"]]
    ea, eb, es, earm = SP.unique_edges(same[g["ea"]], same[g["eb"]], g["es"], g["earm"])
    apart = ea != eb
    ea, eb, es, earm = ea[apart], eb[apart], es[apart], earm[apart]
    n_links = len(links)
    is_link = np.zeros(len(ea), bool)
    link_of = np.full(len(ea), -1, np.int64)
    if n_links:  # the vessels of the units come first in the list of growth and stay first
        pair = np.minimum(fixed["ea"], fixed["eb"]) * (len(g["x"]) + 1) + np.maximum(fixed["ea"], fixed["eb"])
        mine = np.minimum(ea, eb) * (len(g["x"]) + 1) + np.maximum(ea, eb)
        order = np.argsort(pair)
        pos = np.clip(np.searchsorted(pair[order], mine), 0, n_links - 1)
        hit = (pair[order][pos] == mine) & (es < 0)
        is_link[hit] = True
        link_of[hit] = order[pos[hit]]
    x, y, ea, eb, origin, crossings = SP.resolve_crossings(g["x"], g["y"], ea, eb)
    es, earm, is_link, link_of = es[origin], earm[origin], is_link[origin], link_of[origin]
    n = len(x)
    held = np.zeros(n, bool)
    held[:n_sp] = True
    held[g["dive_node"]] = True  # the end of a sprout that leaves the plane is not a blind end
    held[g["rise_node"]] = True
    ci, cj = H.cell_names(0.5 * (x[ea] + x[eb]), 0.5 * (y[ea] + y[eb]))
    rank_edge = H.hash01(bkey, H.STREAMS["prune"], ci, cj)
    stay = SP.regress(x, y, ea, eb, held, is_link, rank_edge, tiny=G["tiny"])
    # a part of the bed that no draining place holds goes
    idx = np.flatnonzero(stay)
    _, comp = connected_components(coo_matrix((np.ones(len(idx)), (ea[idx], eb[idx])), shape=(n, n)), directed=False)
    drains = np.flatnonzero(what == 1)
    has_drain = np.zeros(comp.max() + 1, bool)
    has_drain[comp[drains]] = True
    if p["drop_undrained"]:  # (round 3: off; what lies on no way from an artery to a vein goes at the end, on the whole graph: wire.py)
        stay &= has_drain[comp[ea]]
    ea, eb, es, earm, is_link, link_of = ea[stay], eb[stay], es[stay], earm[stay], is_link[stay], link_of[stay]
    # a junction joins three vessels: where four or more meet, one is moved a few micrometres along its neighbour
    exempt = np.zeros(n, bool)
    exempt[:n_sp] = True
    x, y, ea, eb, origin, split = SP.split_junctions(x, y, ea, eb, exempt)
    es, earm, is_link, link_of = es[origin], earm[origin], is_link[origin], link_of[origin]
    n = len(x)
    held = np.r_[held, np.zeros(n - len(held), bool)]
    seg = np.hypot(x[ea] - x[eb], y[ea] - y[eb])
    degree = np.bincount(np.r_[ea, eb], minlength=n)
    used = degree > 0
    # ---------------------------------------------------------------- the way of the blood, from geometry
    cost_v, par_v = _ways(n, ea, eb, seg, drains, G["gather_reach"])
    sources = np.flatnonzero(what == 2)
    cost_a, par_a = _ways(n, ea, eb, seg, sources, G["gather_reach"])
    through_v = _gathered(par_v, cost_v, G["gather_reach"])
    through_a = _gathered(par_a, cost_a, G["gather_reach"])
    # a vessel on the way to a venule (from an arteriole) is wider by what it gathers (hands on)
    on_v = (par_v[ea] == eb) | (par_v[eb] == ea)
    on_a = (par_a[ea] == eb) | (par_a[eb] == ea)
    child_v = np.where(par_v[ea] == eb, ea, eb)
    child_a = np.where(par_a[ea] == eb, ea, eb)  # the node farther from the arteriole
    gather = G["gather"] / s  # nodes that one capillary serves
    wide_v = np.where(on_v, np.clip((through_v[child_v] / gather) ** G["gather_power"], 1.0, G["widest_venous"]), 1.0)
    wide_a = np.where(on_a, np.clip((through_a[child_a] / gather) ** G["gather_power"], 1.0, G["widest_arterial"]), 1.0)
    # ---------------------------------------------------------------- lumens: one number per vessel between junctions, a ripple along it
    chain, n_chain, _, chain_end_a, chain_end_b = SP.chains(n, ea, eb, held)
    name_i, name_j = H.cell_names(0.5 * (x[ea] + x[eb]), 0.5 * (y[ea] + y[eb]))
    piece_hash = H.hash_u64(bkey, H.STREAMS["lumen"], name_i, name_j)
    chain_hash = np.full(n_chain, np.iinfo(np.uint64).max, np.uint64)
    np.minimum.at(chain_hash, chain, piece_hash)
    own_lumen = np.clip(np.exp(G.get("lumen_sd", p["lumen_sd"]) * H.normal(H.mix(chain_hash)[chain])), 0.62, 1.45)  # (the least hash of a vessel names it; mixed again it is its number)
    ripple = H.Noise(bkey, H.STREAMS["lumen_noise"], tuple(G["ripple_lengths"]))
    own_lumen = own_lumen * np.exp(G["ripple"] * np.clip(ripple(0.5 * (x[ea] + x[eb]), 0.5 * (y[ea] + y[eb])), -2.0, 2.0))
    radius = 0.5 * lumen * G["lumen_base"] * own_lumen * np.maximum(wide_v, wide_a)
    artery, vein, capillary = roles["ARTERY"], roles["VEIN"], roles["CAPILLARY"]
    kind = np.full(len(ea), capillary, np.int64)
    role = np.full(len(ea), roles["MESH"], np.int64)
    unit = np.full(len(ea), -1, np.int64)
    is_a1 = (wide_a >= p["a1"] * 0.98) & (wide_a >= wide_v)
    is_v1 = (wide_v >= p["a1"] * 0.98) & ~is_a1
    kind[is_a1], role[is_a1] = artery, roles["A1"]
    kind[is_v1], role[is_v1] = vein, roles["V1"]
    # the first steps of a sprout that leaves a unit are the vessel of that unit
    attrs = special.arm_attrs
    armed = earm & (es >= 0) & (es < len(s_attr))
    armed &= s_attr[np.clip(es, 0, max(len(s_attr) - 1, 0))] >= 0 if len(s_attr) else False
    if armed.any():
        which_attr = s_attr[es[armed]]
        table = np.array([[q[0], q[1], q[2], q[3]] for q in attrs], float)
        radius[armed] = np.maximum(radius[armed], table[which_attr, 0])
        kind[armed] = table[which_attr, 1].astype(np.int64)
        role[armed] = table[which_attr, 2].astype(np.int64)
        unit[armed] = table[which_attr, 3].astype(np.int64)
    if n_links:
        k = np.flatnonzero(is_link)
        table = np.array([[q[2], q[3], q[5], q[6]] for q in links], float)
        radius[k] = table[link_of[k], 0]
        kind[k] = table[link_of[k], 1].astype(np.int64)
        role[k] = table[link_of[k], 2].astype(np.int64)
        unit[k] = table[link_of[k], 3].astype(np.int64)
    # ---------------------------------------------------------------- the innermost vessels: the ring (the border of a deeper bed)
    inner_polygon = np.zeros((0, 2))
    ring_node = np.zeros(n, bool)
    if centre is not None and inner_limit is not None and len(ea):
        # along every ray from the centre the first vessel of the bed, if it lies near the inner edge
        bins = 720
        ts = np.array([0.0, 0.25, 0.5, 0.75, 1.0])
        sx = (x[ea][:, None] * (1 - ts) + x[eb][:, None] * ts - centre[0]).ravel()
        sy = (y[ea][:, None] * (1 - ts) + y[eb][:, None] * ts - centre[1]).ravel()
        piece = np.repeat(np.arange(len(ea)), len(ts))
        sr, sa = np.hypot(sx, sy), np.arctan2(sy, sx)
        close = sr < inner_limit(sa) + G["ring_depth"]
        sr, sa, piece = sr[close], sa[close], piece[close]
        which = np.floor((sa + np.pi) / (2 * np.pi) * bins).astype(np.int64) % bins
        order = np.lexsort((sr, which))
        first = order[np.r_[True, which[order][1:] != which[order][:-1]]] if len(order) else order
        ring_piece = np.zeros(len(ea), bool)
        ring_piece[piece[first]] = True
        role[ring_piece & (role == roles["MESH"])] = roles["RING"] if name == "svp" else roles["BORDER"]
        ring_node[ea[ring_piece]] = True
        ring_node[eb[ring_piece]] = True
        inner_polygon = np.column_stack([centre[0] + sr[first] * np.cos(sa[first]), centre[1] + sr[first] * np.sin(sa[first])])
    # ---------------------------------------------------------------- into the graph of the field
    ids = np.full(n, -1, np.int64)
    ident = np.array(special.ident, np.int64)
    given = np.flatnonzero(ident >= 0)
    ids[given] = ident[given]
    new = used & (ids < 0)
    # (round 3) ``depth_nodes``: the depth of every node from the graph of the bed (the vessel between junctions that it lies on), not from its place alone
    depth_new = depth_fn(x[new], y[new]) if depth_nodes is None else depth_nodes(x, y, ea, eb, chain, chain_hash, chain_end_a, chain_end_b, held)[new]
    ids[new] = net.add_nodes(x[new], y[new], depth_new, np.where(ring_node[new], p["ring_warp"], 1.0) if warp_fn is None else warp_fn(x[new], y[new]))
    side = np.where(on_a, 1, np.where(on_v, 2, 0))
    # blood runs from a to b: towards the venule on a way to one, away from the arteriole else
    flip = np.where(on_v, par_v[eb] == ea, np.where(on_a, par_a[ea] == eb, False))
    fa, fb = np.where(flip, eb, ea), np.where(flip, ea, eb)
    net.add_links(ids[fa], ids[fb], radius, kind, label, role, unit, -1, -1, side, strand=net.strands + chain)
    net.strands += n_chain
    special_ids = np.where(used[:n_sp], ids[:n_sp], -1)
    mesh = used.copy()  # VARIANT C8: places are not taken out
    with np.errstate(invalid="ignore"):
        lean = np.where(np.isfinite(cost_a) & np.isfinite(cost_v), cost_v - cost_a, 0.0)
    dn = g["dive_node"]
    alive_dive = used[dn]
    dives = dict(x=x[dn][alive_dive], y=y[dn][alive_dive], hx=g["dive_hx"][alive_dive], hy=g["dive_hy"][alive_dive], id=ids[dn][alive_dive])
    rn = g["rise_node"][used[g["rise_node"]]]
    nodes = dict(xy=np.column_stack([x[mesh], y[mesh]]), id=ids[mesh], chain=ring_node[mesh], lean=lean[mesh], dives=dives, rises=dict(x=x[rn], y=y[rn], id=ids[rn]),
                 outer=(through_v[mesh] <= 1), cost=cost_v[mesh], inner_polygon=inner_polygon)
    if stats is not None:
        length = seg.sum()
        stats[store] = dict(
            lattice_seeds=int(n_lat), sprouts=int(g["sprouts"]), second_wave_places=int(g["second_made"]), crossings_made_junctions=int(crossings),
            fused=int((g["ended"] == 1).sum()), barred=int((g["ended"] == 2).sum()), unfused=int((g["ended"] == 3).sum()), left_the_plane=int(alive_dive.sum()), joined_the_bed_above=int(len(rn)),
            pieces_grown=int(len(g["ea"])), pieces_kept=int(len(ea)), length_mm=float(length), junctions_split=int(split),
            junctions_three=int((degree == 3).sum()), junctions_four_or_more=int((degree >= 4).sum()),
        )
    if out is not None:
        out[store] = nodes
    return special_ids
