"""Round 3: the two rules that make every vessel of a field lie on a way from a drawn artery to a drawn vein.

``tie_bare_tips``: the tip of a drawn twig at which growth has left no vessel is tied to the nearest node of a
bed (specification 5.2, item 6). ``prune_dead``: what no blood can pass goes: blind ends, loops on one node, and
every vessel between junctions that lies on no way without a repeated node from a drawn artery to a drawn vein.
The second rule reads the whole built graph. Its reach is the size of the parts it takes out (design.md, A3 and
A4): a part of a bed larger than the distance between two places always holds a way.
"""

from __future__ import annotations

from typing import Any

import networkx as nx
import numpy as np

import hashing as H
import sprout as SP


def tie_bare_tips(net: Any, tips: np.ndarray, t_type: np.ndarray, bed_nodes: dict, trees: dict, p: dict[str, Any], lumen: float,
                  bed_label: dict[str, int], roles: dict[str, int]) -> dict[str, int]:
    """After ``prune_dead``. A tip of a drawn vessel with no vessel of a bed at it gets one: to the nearest node that a
    vessel still stands on, of the superficial bed within ``tip_tie_reach`` in the plane, else of the intermediate
    bed, else of the deep bed. Such a tie lies on a way from an artery to a vein because its far end does."""
    tips = np.unique(tips)
    links = net.links
    other = links["role"] != 0
    touched = np.zeros(net.count, bool)
    touched[links["a"][other]] = True
    touched[links["b"][other]] = True
    bare = tips[~touched[tips]]
    add: dict[str, list] = {k: [] for k in links}
    left = 0
    for node in bare:
        q = np.array([net.x[node], net.y[node]])
        done = False
        for name in ("svp", "icp2", "dcp"):
            tree = trees.get(name)
            if tree is None:
                continue
            found = [i for i in tree.query_ball_point(q, p["tip_tie_reach"]) if touched[bed_nodes[name]["id"][i]]]
            if not found:
                continue
            xy = bed_nodes[name]["xy"][found]
            best = min(range(len(found)), key=lambda i: (round(float(np.hypot(*(xy[i] - q))), 9), float(xy[i, 0]), float(xy[i, 1])))
            target = int(bed_nodes[name]["id"][found[best]])
            artery = t_type[node] == roles["ARTERY"]
            if name == "svp":
                kind, role = (roles["ARTERY"], roles["A1"]) if artery else (roles["VEIN"], roles["V1"])
            else:
                kind, role = (roles["ARTERY"], roles["DOWN"]) if artery else (roles["VEIN"], roles["UP"])
            ends = (int(node), target) if artery else (target, int(node))
            values = dict(a=ends[0], b=ends[1], radius=0.5 * lumen * (p["a1"] if artery else p["v1"]), kind=kind, bed=bed_label[name], role=role,
                          unit=-1, before=-1, after=-1, side=0, strand=-1)
            for k in links:
                add[k].append(values[k])
            done = True
            break
        left += 0 if done else 1
    if add["a"]:
        net.links = {k: np.r_[v, np.asarray(add[k], v.dtype)] for k, v in links.items()}
    return dict(tips=int(len(tips)), tips_bare=int(len(bare)), tips_tied=int(len(add["a"])), tips_left_bare=int(left))


def _no_blood(n: int, a: np.ndarray, b: np.ndarray, cand: np.ndarray, stays: np.ndarray, drawn_node: np.ndarray, tree_nodes: int,
              t_type: np.ndarray, artery: int, vein: int) -> tuple[np.ndarray, int, int]:
    """Which of the links ``cand`` (vessels that are not drawn) no blood can pass: blind ends, and every vessel between
    junctions that lies on no way without a repeated node from a drawn artery to a drawn vein. The links ``stays``
    are part of the graph and are never taken out. Returns the links to take out as a mask over all links, the
    number of blind pieces and the number of vessels between junctions on no way."""
    keep = cand | stays
    blind = 0
    while True:
        degree = np.bincount(np.r_[a[keep], b[keep]], minlength=n)
        loose = (degree == 1) & ~drawn_node
        gone = keep & cand & (loose[a] | loose[b])
        if not gone.any():
            break
        keep[gone] = False
        blind += int(gone.sum())
    idx = np.flatnonzero(keep)
    ea, eb = a[idx], b[idx]
    chain, count, _, end_a, end_b = SP.chains(n, ea, eb, drawn_node)
    whole = (end_a >= 0) & (end_b >= 0)
    plain = np.flatnonzero(whole & (end_a != end_b))
    source, sink = n, n + 1
    graph = nx.Graph()
    lo, hi = np.minimum(end_a[plain], end_b[plain]), np.maximum(end_a[plain], end_b[plain])
    graph.add_edges_from(zip(lo.tolist(), hi.tolist()))
    ends = np.unique(np.r_[lo, hi])
    on_tree = ends[ends < tree_nodes]
    graph.add_edges_from((source, int(v)) for v in on_tree[t_type[on_tree] == artery])
    graph.add_edges_from((sink, int(v)) for v in on_tree[t_type[on_tree] == vein])
    graph.add_edge(source, sink)
    alive_pairs: set[tuple[int, int]] = set()
    for component in nx.biconnected_component_edges(graph):
        component = list(component)
        if any((u == source and v == sink) or (u == sink and v == source) for u, v in component):
            alive_pairs = {(u, v) if u < v else (v, u) for u, v in component}
            break
    alive = np.zeros(count, bool)
    alive[plain] = np.fromiter(((u, v) in alive_pairs for u, v in zip(lo.tolist(), hi.tolist())), bool, len(plain))
    dead = cand.copy()
    dead[idx[alive[chain]]] = False
    return dead, blind, int(len(np.unique(chain[dead[idx]])))


def prune_dead(net: Any, tree_nodes: int, t_type: np.ndarray, artery: int, vein: int, tree_role: int,
               box: tuple[float, float, float, float] | None = None, save_box: tuple[float, float, float, float] | None = None,
               check_shrink: tuple[float, ...] = ()) -> dict[str, Any]:
    """After ``net.finish``. Takes out of ``net.links`` every vessel that is not drawn and that no blood can pass.

    The rule reads the whole built graph. ``check_shrink`` (mm): the rule is run again on the graph of a built box
    that is smaller by each of these on every side, and the links of what is saved (``save_box``) on which the two
    runs disagree are counted: the proof, for this field, that what is saved does not hang on the box."""
    links = net.links
    a, b, role = links["a"], links["b"], links["role"]
    n = net.count
    other = role != tree_role
    drawn_node = np.arange(n) < tree_nodes
    # The bed of the nerve fibre layer (round 1's, long capillaries along the fibres) is part of the graph and is left as
    # it is: a rule on the ways through capillaries that run for millimetres has no reach (with them among what may go,
    # 19 to 102 of their pieces in what is saved were decided otherwise when the box was 0.3 to 0.6 mm smaller).
    stays = other & (links["bed"] == 0)
    other = other & ~stays
    dead, blind, no_way = _no_blood(n, a, b, other, stays, drawn_node, tree_nodes, t_type, artery, vein)
    seg = np.hypot(net.x[a] - net.x[b], net.y[a] - net.y[b])
    bed = links["bed"]
    stats = dict(
        blind_pieces_taken_out=int(blind), vessels_on_no_way_taken_out=int(no_way),
        their_length_mm=float(seg[dead].sum()), share_of_the_length_not_drawn=float(seg[dead].sum() / max(seg[other].sum(), 1e-12)),
        by_bed_mm={str(k): float(seg[dead & (bed == k)].sum()) for k in range(5)},
        ring_pieces_taken_out=int((dead & (role == 4)).sum()),
    )
    if save_box is not None:
        mx, my = 0.5 * (net.x[a] + net.x[b]), 0.5 * (net.y[a] + net.y[b])
        saved = (mx >= save_box[0]) & (mx <= save_box[2]) & (my >= save_box[1]) & (my <= save_box[3])
        stats["taken_out_of_what_is_saved_mm"] = float(seg[dead & saved].sum())
        if dead.any():  # how large the parts are that go from what is saved: the reach of this rule
            from scipy.sparse import coo_matrix
            from scipy.sparse.csgraph import connected_components

            da, db = a[dead], b[dead]
            _, lab = connected_components(coo_matrix((np.ones(len(da)), (da, db)), shape=(n, n)), directed=False)
            part = lab[da]
            touches = np.zeros(lab.max() + 1, bool)
            touches[part[saved[dead]]] = True
            xs, ys = net.x[da], net.y[da]
            widest, longest = 0.0, 0.0
            size = np.bincount(part, seg[dead], minlength=lab.max() + 1)
            for k in np.flatnonzero(touches & (size > 0.1)):
                m = part == k
                widest = max(widest, float(np.hypot(xs[m].max() - xs[m].min(), ys[m].max() - ys[m].min())))
            stats["largest_part_that_touches_what_is_saved_mm_of_vessel"] = float(size[touches].max()) if touches.any() else 0.0
            stats["widest_such_part_mm_across"] = widest
        if box is not None:
            checks = {}
            for shrink in check_shrink:
                inside = ((np.minimum(net.x[a], net.x[b]) >= box[0] + shrink) & (np.maximum(net.x[a], net.x[b]) <= box[2] - shrink)
                          & (np.minimum(net.y[a], net.y[b]) >= box[1] + shrink) & (np.maximum(net.y[a], net.y[b]) <= box[3] - shrink))
                dead_cut, _, _ = _no_blood(n, a, b, other & inside, stays & inside, drawn_node, tree_nodes, t_type, artery, vein)
                differ = other & inside & saved & (dead_cut != dead)
                checks[f"{shrink:g}"] = dict(pieces=int(differ.sum()), mm=float(seg[differ].sum()), by_bed={str(k): int((differ & (bed == k)).sum()) for k in range(5) if (differ & (bed == k)).any()},
                                             where=[[round(float(mx[i]), 3), round(float(my[i]), 3), int(bed[i]), bool(dead[i])] for i in np.flatnonzero(differ)[:: max(1, int(differ.sum()) // 6)]])
            stats["what_is_saved_decided_otherwise_with_a_box_smaller_by_mm"] = checks
    net.links = {k: v[~dead] for k, v in links.items()}
    return stats
