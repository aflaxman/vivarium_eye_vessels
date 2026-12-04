"""What a network holds between capillary and arteriole near the macula, read from the network alone.

Every function takes a `mh_net.Net` and returns plain numbers. Nothing here reads the node table of the
eye: a design of this study may draw other vessels than the rows of the node table, so every count is of
what the NETWORK holds (the tests hold the counts against the node table where the two must agree).

slab_lengths   projected length per area in the superficial slab of the ring of 0.5 to 1.4 mm: drawn
               pieces by lumen class, the network's other arterioles and venules, the capillaries of the
               three beds, the bed of the nerve fibre layer (the experiment's `net_calibre.py`, by role).
circle_rows    drawn pieces of the superficial slab that cross circles about the fovea, by the lumen the
               eye has (the verification's `network_circles.py`, with the slab taken by depth).
branching      the vessels of 20 um and more that run into the 3 mm field, and along 1.2 mm of the main
               course of each: forks, side branches per mm, Strahler orders (see `branching`).
labels         kept length, artery-vein crossings and bifurcations among kept vessels, kept vessels
               across the 1.2 mm circle, pathway twigs where they leave a kept vessel (the definitions of
               the thin-twigs `labels.py`, taken from the network instead of the node table).
places         nodes of drawn vessels at which a vessel that is not drawn hangs, by the average lumen of
               the drawn vessel there.
ways           the shortest way through vessels that are not drawn from a drawn artery to a drawn vein
               through each piece of a bed (no flow is solved for it).
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import breadth_first_order, connected_components, dijkstra

import mh_net as N
import mh_paths as P

LUMEN_CLASSES = ((0.0, 12.0), (12.0, 15.0), (15.0, 20.0), (20.0, 25.0), (25.0, 1e9))
CLASS_NAMES = ("under 12", "12 to 15", "15 to 20", "20 to 25", "25 and more")
CIRCLES_MM = (0.45, 0.6, 0.8, 1.0, 1.2)
TRUNK_UM = 20.0  # lumen from which a drawn vessel that runs into the field is a supplying vessel
ENTRY_MM = 1.5  # it runs into the 3 mm field where it crosses this circle about the fovea, towards its tips
ALONG_MM = 1.2  # the length of an arteriole over which Yu 2010 counts generations and orders
RING_AREA = float(np.pi * (N.RING_MM[1] ** 2 - N.RING_MM[0] ** 2))


# ----------------------------------------------------------------------------- lengths in the slab


def slab_lengths(net: N.Net) -> dict:
    pick = net.in_ring & net.superficial
    tree = net.tree
    out: dict = {"drawn_by_lumen_mm_per_mm2": {}}
    for (lo, hi), name in zip(LUMEN_CLASSES, CLASS_NAMES):
        out["drawn_by_lumen_mm_per_mm2"][name] = float(net.len2[pick & tree & (net.lumen_um >= lo) & (net.lumen_um < hi)].sum() / RING_AREA)
    drawn = pick & tree
    out["drawn_mm_per_mm2"] = float(net.len2[drawn].sum() / RING_AREA)
    out["drawn_median_lumen_um"] = float(np.median(net.lumen_um[drawn])) if drawn.any() else float("nan")
    out["drawn_under_15_mm_per_mm2"] = float(net.len2[drawn & (net.lumen_um < 15.0)].sum() / RING_AREA)
    out["drawn_under_20_mm_per_mm2"] = float(net.len2[drawn & (net.lumen_um < 20.0)].sum() / RING_AREA)
    other = pick & ~tree
    nfl = other & (net.bed == 0)
    out["nerve_fibre_bed_mm_per_mm2"] = float(net.len2[nfl].sum() / RING_AREA)
    out["capillaries_mm_per_mm2"] = float(net.len2[other & ~nfl & (net.kind == 3)].sum() / RING_AREA)
    added = other & ~nfl & (net.kind != 3)
    out["other_arterioles_and_venules_mm_per_mm2"] = float(net.len2[added].sum() / RING_AREA)
    out["other_arterioles_and_venules_of_10um_and_more_mm_per_mm2"] = float(net.len2[added & (net.lumen_um >= 10.0)].sum() / RING_AREA)
    out["all_mm_per_mm2"] = float(net.len2[pick].sum() / RING_AREA)
    # the drawn length of the ring that is NOT in the superficial slab (a design that sends vessels down)
    out["drawn_below_the_slab_mm_per_mm2"] = float(net.len2[net.in_ring & ~net.superficial & tree].sum() / RING_AREA)
    return out


# ----------------------------------------------------------------------------- circles


def circle_rows(net: N.Net, circles: tuple = CIRCLES_MM) -> dict:
    r = np.hypot(net.xyz[:, 0], net.xyz[:, 1])
    drawn = net.tree & net.superficial
    out = {}
    for radius in circles:
        cross = drawn & ((r[net.a] - radius) * (r[net.b] - radius) < 0)
        entry = {"all": int(cross.sum())}
        for cut in (15, 20, 25):
            entry[f"of {cut} um and more"] = int((cross & (net.lumen_um >= cut)).sum())
        entry["under 15 um"] = int((cross & (net.lumen_um < 15)).sum())
        entry["kept arteries"] = int((cross & net.kept & (net.kind == 1)).sum())
        entry["kept veins"] = int((cross & net.kept & (net.kind == 2)).sum())
        entry["drawn below the slab"] = int((net.tree & ~net.superficial & ((r[net.a] - radius) * (r[net.b] - radius) < 0)).sum())
        out[f"{radius:.2f}"] = entry
    return out


# ----------------------------------------------------------------------------- the trees in the network


@dataclass
class Forest:
    """The vessels of one kind (1 arteries, 2 veins) of a network as trees: which end of a piece lies
    towards the root. Per piece of the network (-1 where the piece is not of the kind)."""

    kind: int
    up: np.ndarray  # node on the side of the root
    down: np.ndarray  # node on the side of the tips
    child_start: np.ndarray  # per node: where its hanging pieces begin in `child_piece`
    child_piece: np.ndarray  # pieces sorted by their `up` node
    order: np.ndarray  # nodes in breadth-first order from the tops
    arriving: np.ndarray  # per node: the piece that ends in it from the root side (-1: a top or not on the forest)
    tops: np.ndarray  # the node of every tree that lies nearest to the root of the eye's tree
    loops: int  # pieces that close a loop among vessels of the kind (they are in no tree)

    def children(self, node: int) -> np.ndarray:
        return self.child_piece[self.child_start[node] : self.child_start[node + 1]]


def _away_from(net: N.Net, sel: np.ndarray, sources: np.ndarray, closed: np.ndarray, up: np.ndarray, down: np.ndarray, arriving: np.ndarray) -> tuple[np.ndarray, int]:
    """Point the pieces `sel` away from the nodes `sources` (breadth first, from all sources at once); a
    node that is `closed` is never the far end of a piece. Writes `up` and `down` of the pieces that are
    in a tree and, per node reached, the piece that arrives in it. Returns the nodes that a piece arrives
    in, in the order of the search, and the number of pieces that are in no tree (they close a loop, or
    no source is joined to them)."""
    n = len(net.nodes)
    a, b = net.a[sel], net.b[sel]
    graph = coo_matrix((np.ones(2 * len(sel) + 2 * len(sources), np.int8), (np.r_[a, b, np.full(len(sources), n), sources], np.r_[b, a, sources, np.full(len(sources), n)])), shape=(n + 1, n + 1)).tocsr()
    order, before = breadth_first_order(graph, n, directed=False, return_predecessors=True)
    a_up = (before[b] == a) & ~closed[b]
    b_up = (before[a] == b) & ~closed[a] & ~a_up
    piece = np.r_[sel[a_up], sel[b_up]]
    top, tip = np.r_[a[a_up], b[b_up]], np.r_[b[a_up], a[b_up]]
    first = np.unique(tip, return_index=True)[1]  # two pieces between the same two nodes: one is in the tree
    up[piece[first]], down[piece[first]] = top[first], tip[first]
    arriving[tip[first]] = piece[first]
    got = np.zeros(n + 1, bool)
    got[tip[first]] = True
    reached = order[1:]
    return reached[got[reached]], int(len(sel) - len(first))


def forest(net: N.Net, kind: int) -> Forest:
    """Orient the vessels of one kind without the node table, in two steps.

    The drawn pieces of the kind first, by themselves: a connected part of them inside what a network
    saves is a part of a tree of the eye, and its lumen never grows away from the root; so the root side of
    the part is its free end with the widest lumen (between equal lumens the end nearer the edge of what
    is saved: a vessel that the box cuts ends there, a tip ends inside), and every piece points away from
    that end. Then the vessels of the kind that are not drawn (arterioles or venules that the network
    adds): they hang on the drawn ones and point away from them. A vessel that joins two drawn vessels
    closes a loop: one of its pieces is in no tree and is counted in `loops`. The tests hold the first
    step against the parents of the node table."""
    n = len(net.nodes)
    m = len(net.segments)
    up, down, arriving = np.full(m, -1), np.full(m, -1), np.full(n, -1)
    drawn = np.flatnonzero((net.kind == kind) & net.tree)
    a, b = net.a[drawn], net.b[drawn]
    degree = np.bincount(np.r_[a, b], minlength=n)
    widest = np.zeros(n)
    np.maximum.at(widest, a, net.radius[drawn])
    np.maximum.at(widest, b, net.radius[drawn])
    _, part = connected_components(coo_matrix((np.ones(len(drawn), np.int8), (a, b)), shape=(n, n)), directed=False)
    leaves = np.flatnonzero(degree == 1)
    cx, cy = net.centre
    out_there = np.maximum(np.abs(net.xyz[:, 0] - cx), np.abs(net.xyz[:, 1] - cy))
    rank = np.lexsort((-leaves, out_there[leaves], widest[leaves], part[leaves]))  # the last of a part is its top
    sorted_leaves = leaves[rank]
    last = np.r_[part[sorted_leaves][1:] != part[sorted_leaves][:-1], True] if len(leaves) else np.zeros(0, bool)
    tops = sorted_leaves[last]
    order1, loops1 = _away_from(net, drawn, tops, np.zeros(n, bool), up, down, arriving)
    added = np.flatnonzero((net.kind == kind) & ~net.tree)
    on_drawn = np.zeros(n, bool)
    on_drawn[a] = on_drawn[b] = True
    at_added = np.zeros(n, bool)
    at_added[net.a[added]] = at_added[net.b[added]] = True
    order2, loops2 = _away_from(net, added, np.flatnonzero(on_drawn & at_added), on_drawn, up, down, arriving)
    tree_pieces = np.flatnonzero(down >= 0)
    by_up = tree_pieces[np.argsort(up[tree_pieces], kind="stable")]
    child_start = np.searchsorted(up[by_up], np.arange(n + 1))
    return Forest(kind, up, down, child_start, by_up, np.r_[order1, order2], arriving, tops, loops1 + loops2)


def strahler(net: N.Net, f: Forest, pieces: np.ndarray) -> np.ndarray:
    """Horton-Strahler order of every piece of the forest that is among `pieces` (a boolean array over the
    pieces of the network; others 0): 1 where nothing of `pieces` hangs on it, the highest order of what
    hangs on it, and one more where two hanging vessels share that highest order."""
    order = np.zeros(len(net.segments), int)
    for node in f.order[::-1]:
        piece = f.arriving[node]
        if piece < 0 or not pieces[piece]:
            continue
        kids = f.children(node)
        kids = kids[pieces[kids]]
        if len(kids) == 0:
            order[piece] = 1
            continue
        o = np.sort(order[kids])[::-1]
        order[piece] = o[0] + 1 if len(o) > 1 and o[0] == o[1] else o[0]
    return order


def _main_child(net: N.Net, kids: np.ndarray, here: int, f: Forest) -> int:
    """The piece that carries the main course on: the widest of the hanging pieces; between equal lumens
    the one that turns least from the course so far."""
    if len(kids) == 1:
        return int(kids[0])
    widest = net.radius[kids].max()
    best = kids[net.radius[kids] >= widest * (1.0 - 1e-12)]
    if len(best) == 1:
        return int(best[0])
    d0 = net.xyz[f.down[here], :2] - net.xyz[f.up[here], :2]
    d1 = net.xyz[f.down[best], :2] - net.xyz[f.up[best], :2]
    cos = (d1 @ d0) / np.maximum(np.hypot(*d1.T) * max(float(np.hypot(*d0)), 1e-15), 1e-15)
    return int(best[np.lexsort((best, -cos))[0]])


def branching(net: N.Net) -> dict:
    """The vessels that supply the macula, and how they branch (Yu et al. 2010, abstract: about nine pairs
    of arterioles and venules supply the parafovea; each arteriole has about 10 generations and 3.5 orders
    within 1.2 mm of its length. Bonnin et al. 2015, abstract: seven pairs obvious on a 3 x 3 mm scan).
    What the abstract does not say is assumed here, as the verification of the thin-twigs experiment
    assumed it:

    supplying vessel   a drawn vessel of the superficial slab with a lumen of 20 um or more where it crosses
                       the circle of 1.5 mm radius about the fovea towards its tips (it runs into the 3 mm
                       field).
    main course        from there, at every fork the widest hanging drawn piece, for 1.2 mm of projected
                       length or until nothing drawn hangs on it.
    generations        forks passed on that course: nodes at which a side branch leaves. Counted twice:
                       side branches that are drawn vessels; and everything that leaves (a drawn branch, an
                       arteriole or venule that the network adds, a capillary).
    orders             the Horton-Strahler order of the vessel where it enters less its order where the
                       course ends (a vessel on which nothing hangs has order 1): once among the drawn
                       pieces alone, once among all vessels of its kind (drawn ones and the arterioles or
                       venules that the network adds). A tree is known only inside what the network saves
                       (field and margin): a branch that leaves it counts as a tip.
    """
    r = np.hypot(net.xyz[:, 0], net.xyz[:, 1])
    capillary_at = net.degree(net.kind == 3)
    out: dict = {"per_vessel": []}
    for kind, name in ((1, "arterial"), (2, "venous")):
        f = forest(net, kind)
        of_kind = f.down >= 0
        order_drawn = strahler(net, f, of_kind & net.tree)
        order_all = strahler(net, f, of_kind)
        entries = np.flatnonzero(of_kind & net.tree & net.superficial & (net.lumen_um >= TRUNK_UM) & (r[np.maximum(f.up, 0)] > ENTRY_MM) & (r[np.maximum(f.down, 0)] <= ENTRY_MM))
        for entry in entries:
            here, done = int(entry), 0.0
            forks_drawn = forks_any = side_drawn = side_added = side_capillaries = 0
            side_lumens = []
            ended = True
            while True:
                node = f.down[here]
                kids = f.children(node)
                drawn_kids = kids[net.tree[kids]]
                added = len(kids) - len(drawn_kids)
                caps = int(capillary_at[node])
                nxt = _main_child(net, drawn_kids, here, f) if len(drawn_kids) else -1
                sides = [int(k) for k in drawn_kids if k != nxt]
                side_drawn += len(sides)
                side_lumens += [float(net.lumen_um[k]) for k in sides]
                side_added += added
                side_capillaries += caps
                forks_drawn += bool(sides)
                forks_any += bool(sides) or added > 0 or caps > 0
                if nxt < 0:
                    break
                done += float(net.len2[nxt])
                here = nxt
                if done >= ALONG_MM:
                    ended = False
                    break
            out["per_vessel"].append({
                "kind": name, "lumen_at_entry_um": float(net.lumen_um[entry]), "lumen_at_end_um": float(net.lumen_um[here]), "followed_mm": done, "ended_before_1.2mm": bool(ended),
                "forks_drawn": int(forks_drawn), "forks_any": int(forks_any), "side_branches_drawn": int(side_drawn), "side_branches_added_by_the_network": int(side_added), "capillaries_that_leave_it": int(side_capillaries),
                "side_lumen_median_um": float(np.median(side_lumens)) if side_lumens else float("nan"),
                "orders_dropped_drawn": int(order_drawn[entry] - order_drawn[here]), "order_at_entry_drawn": int(order_drawn[entry]),
                "orders_dropped_all_of_the_kind": int(order_all[entry] - order_all[here]), "order_at_entry_all_of_the_kind": int(order_all[entry]),
            })  # fmt: skip
        out[f"{name}_pieces_in_no_tree"] = f.loops
    for name in ("arterial", "venous", "both"):
        rows = [v for v in out["per_vessel"] if name == "both" or v["kind"] == name]
        length = sum(v["followed_mm"] for v in rows)
        block = {"vessels_of_20um_and_more_into_the_field": len(rows)}
        if rows and length > 0:
            block.update({
                "lumen_at_entry_um_median": float(np.median([v["lumen_at_entry_um"] for v in rows])),
                "followed_mm_mean": length / len(rows), "share_that_end_before_1.2mm": float(np.mean([v["ended_before_1.2mm"] for v in rows])),
                "drawn_side_branches_per_mm": sum(v["side_branches_drawn"] for v in rows) / length,
                "all_that_leaves_per_mm": sum(v["side_branches_drawn"] + v["side_branches_added_by_the_network"] + v["capillaries_that_leave_it"] for v in rows) / length,
                "generations_per_1.2mm_drawn_forks": ALONG_MM * sum(v["forks_drawn"] for v in rows) / length,
                "generations_per_1.2mm_any_fork": ALONG_MM * sum(v["forks_any"] for v in rows) / length,
                "orders_dropped_drawn_mean": float(np.mean([v["orders_dropped_drawn"] for v in rows])),
                "orders_dropped_all_of_the_kind_mean": float(np.mean([v["orders_dropped_all_of_the_kind"] for v in rows])),
                "order_at_entry_drawn_mean": float(np.mean([v["order_at_entry_drawn"] for v in rows])),
                "order_at_entry_all_of_the_kind_mean": float(np.mean([v["order_at_entry_all_of_the_kind"] for v in rows])),
                "side_lumen_median_um": float(np.nanmedian([v["side_lumen_median_um"] for v in rows])) if any(np.isfinite(v["side_lumen_median_um"]) for v in rows) else float("nan"),
            })  # fmt: skip
        out[name] = block
    return out


# ----------------------------------------------------------------------------- labels


def labels(net: N.Net) -> dict:
    """The labels of large vessels that a network gives, by the definitions of the thin-twigs `labels.py`
    (its crossing finder is used as it is), read from the network: a kept piece is a drawn piece of
    `LABEL_CUT_UM` (15 um) of average lumen or more without a pathway role, in the superficial slab."""
    lab = P.colleague("labels")
    pa, pb = net.xyz[net.a, :2], net.xyz[net.b, :2]
    surface = net.superficial
    kept = net.kept & surface
    inside = net.in_field
    area = net.side**2
    ka, kv = inside & kept & (net.kind == 1), inside & kept & (net.kind == 2)
    out = {"label_cut_um": N.LABEL_CUT_UM, "crossings_among_kept": int(len(lab._crossings(pa[ka], pb[ka], pa[kv], pb[kv])[0]))}
    da, dv = np.flatnonzero(inside & net.tree & surface & (net.kind == 1)), np.flatnonzero(inside & net.tree & surface & (net.kind == 2))
    i, j, t, u = lab._crossings(pa[da], pb[da], pa[dv], pb[dv])
    z = net.xyz[:, 2]
    za = z[net.a[da[i]]] + t * (z[net.b[da[i]]] - z[net.a[da[i]]])
    zv = z[net.a[dv[j]]] + u * (z[net.b[dv[j]]] - z[net.a[dv[j]]])
    out["crossings_among_all_drawn"] = int(len(i))
    out["crossings_with_lumens_that_overlap"] = int((np.abs(za - zv) - net.radius[da[i]] - net.radius[dv[j]] < 0).sum())
    out["kept_length_mm_per_mm2"] = float(net.len2[inside & kept].sum() / area)
    for cut in (18, 20):
        wide = inside & kept & (net.average_um >= cut)
        out[f"kept_length_at_{cut}um_mm_per_mm2"] = float(net.len2[wide].sum() / area)
        out[f"crossings_among_kept_at_{cut}um"] = int(len(lab._crossings(pa[wide & (net.kind == 1)], pb[wide & (net.kind == 1)], pa[wide & (net.kind == 2)], pb[wide & (net.kind == 2)])[0]))
    out["pathway_length_mm_per_mm2"] = float(net.len2[inside & net.tree & surface & ~net.kept].sum() / area)
    out["drawn_length_below_the_slab_mm_per_mm2"] = float(net.len2[inside & net.tree & ~surface].sum() / area)
    # bifurcations: nodes of the field at which three or more kept pieces meet (every branch kept), and
    # nodes at which three or more drawn pieces meet of which one at least is kept (the parent kept)
    x, y = net.xyz[:, 0], net.xyz[:, 1]
    cx, cy = net.centre
    node_in = (np.abs(x - cx) <= net.side / 2) & (np.abs(y - cy) <= net.side / 2)
    kept_at, drawn_at = net.degree(kept), net.degree(net.tree & surface)
    out["bifurcations_all_branches_kept"] = int(((kept_at >= 3) & node_in).sum())
    out["bifurcations_parent_kept"] = int(((drawn_at >= 3) & (kept_at >= 1) & node_in).sum())
    # pathway twigs where they leave a kept vessel, in the ring, per mm2
    r_node = np.hypot(x, y)
    ring = (r_node >= N.RING_MM[0]) & (r_node <= N.RING_MM[1])
    for kind, name in ((1, "arterial"), (2, "venous")):
        twig = net.tree & ~net.kept & (net.kind == kind)
        twig_at = net.degree(twig)
        kept_kind_at = net.degree(net.kept & (net.kind == kind))
        out[f"pathways_per_mm2_{name}"] = float(twig_at[(kept_kind_at >= 1) & ring].sum() / RING_AREA)
    over = kept & ((r_node[net.a] - 1.2) * (r_node[net.b] - 1.2) < 0)
    out["kept_across_1.2mm_arteries"] = int((over & (net.kind == 1)).sum())
    out["kept_across_1.2mm_veins"] = int((over & (net.kind == 2)).sum())
    return out


# ----------------------------------------------------------------------------- places and ways


def places(net: N.Net) -> dict:
    """Nodes of drawn vessels in the field proper at which a vessel that is not drawn hangs (where the
    beds are fed and drained), by the average lumen of the widest drawn piece at the node."""
    n = len(net.nodes)
    other_at = net.degree(~net.tree)
    lumen_at = np.zeros(n)
    kind_at = np.zeros(n, int)
    t = np.flatnonzero(net.tree)
    for end in (net.a[t], net.b[t]):
        np.maximum.at(lumen_at, end, net.average_um[t])
        kind_at[end] = net.kind[t]
    x, y = net.xyz[:, 0], net.xyz[:, 1]
    cx, cy = net.centre
    place = (net.degree(net.tree) > 0) & (other_at > 0) & (np.abs(x - cx) <= net.side / 2) & (np.abs(y - cy) <= net.side / 2)
    out = {}
    for kind, name in ((1, "arterial"), (2, "venous")):
        p = place & (kind_at == kind)
        count = int(p.sum())
        out[name] = {"places": count, "per_mm2": count / net.side**2, "share_on_drawn_vessels_under_15um": float((p & (lumen_at < 15)).sum() / max(count, 1)), "share_on_drawn_vessels_under_20um": float((p & (lumen_at < 20)).sum() / max(count, 1))}
    return out


def _weighted_quantile(values: np.ndarray, weights: np.ndarray, q: float) -> float:
    order = np.argsort(values)
    cum = np.cumsum(weights[order]) / weights.sum()
    return float(values[order][min(int(np.searchsorted(cum, q)), len(values) - 1)])


def ways(net: N.Net) -> dict:
    """How far the blood of a bed has to run in vessels that are not arterioles or venules, as geometry
    (no flow): for every piece of a bed in the field proper, the shortest way along vessels in space from
    a drawn artery to the piece plus from the piece to a drawn vein (through its two ends, their mean).
    Twice: with every drawn vessel as a start and an end ("capillaries only": the way lies in vessels
    that are not drawn), and with the kept vessels only (15 um of average lumen or more), the drawn
    pieces below the cut being part of the way. The numbers are over the length of the bed: median,
    95th percentile and the longest."""
    n = len(net.nodes)
    out = {}
    for label, wide in (("vessels that are not drawn only", net.tree), ("drawn pieces under 15 um are part of the way", net.kept)):
        thin = ~wide
        ends_of_thin = np.zeros(n, bool)
        ends_of_thin[net.a[thin]] = ends_of_thin[net.b[thin]] = True
        dist = {}
        for kind in (1, 2):
            on = np.zeros(n, bool)
            w = wide & (net.kind == kind)
            on[net.a[w]] = on[net.b[w]] = True
            start = np.flatnonzero(on & ends_of_thin)
            rows = np.r_[net.a[thin], net.b[thin], np.full(len(start), n)]
            cols = np.r_[net.b[thin], net.a[thin], start]
            data = np.r_[np.maximum(net.len3[thin], 1e-12), np.maximum(net.len3[thin], 1e-12), np.full(len(start), 1e-12)]
            dist[kind] = dijkstra(coo_matrix((data, (rows, cols)), shape=(n + 1, n + 1)).tocsr(), directed=False, indices=n)[:n]
        block = {}
        for name, bed in (("superficial bed", net.bed == 1), ("three beds", np.isin(net.bed, (1, 2, 3))), ("everything that is not drawn", np.ones(len(net.segments), bool))):
            pick = ~net.tree & bed & net.in_field
            way = 0.5 * (dist[1][net.a[pick]] + dist[1][net.b[pick]]) + 0.5 * (dist[2][net.a[pick]] + dist[2][net.b[pick]])
            ok = np.isfinite(way)
            weight = net.len3[pick]
            if not ok.any():
                block[name] = {"share_of_length_with_no_such_way": 1.0}
                continue
            block[name] = {
                "median_mm": _weighted_quantile(way[ok], weight[ok], 0.5), "p95_mm": _weighted_quantile(way[ok], weight[ok], 0.95), "longest_mm": float(way[ok].max()),
                "to_an_artery_median_mm": float(np.median(0.5 * (dist[1][net.a[pick]] + dist[1][net.b[pick]])[ok])), "to_a_vein_median_mm": float(np.median(0.5 * (dist[2][net.a[pick]] + dist[2][net.b[pick]])[ok])),
                "share_of_length_with_no_such_way": float(1.0 - weight[ok].sum() / weight.sum()),
            }  # fmt: skip
        out[label] = block
    return out


def measure(net: N.Net) -> dict:
    return {"slab": slab_lengths(net), "circles": circle_rows(net), "branching": branching(net), "labels": labels(net), "places": places(net), "ways": ways(net)}
