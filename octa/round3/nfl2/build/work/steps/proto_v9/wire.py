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
        if getattr(net, "left_on_no_way", None) is not None:
            net.left_on_no_way = np.r_[net.left_on_no_way, np.zeros(len(add["a"]), bool)]
    return dict(tips=int(len(tips)), tips_bare=int(len(bare)), tips_tied=int(len(add["a"])), tips_left_bare=int(left))


def _no_blood(n: int, a: np.ndarray, b: np.ndarray, cand: np.ndarray, stays: np.ndarray, drawn_node: np.ndarray, tree_nodes: int,
              t_type: np.ndarray, artery: int, vein: int, x: np.ndarray, y: np.ndarray, reach: float = np.inf) -> tuple[np.ndarray, dict[str, Any]]:
    """Which of the links ``cand`` (vessels that are not drawn) go because no blood can pass them. The links ``stays``
    are part of the graph and are never taken out.

    A vessel between junctions lies on a way without a repeated node from a drawn artery to a drawn vein exactly when
    it is in the biconnected part that holds the tie between all arterial and all venous places. Everything else hangs
    on that part like the branches of a tree (the tree of blocks and cut nodes): a branch is joined to the rest of the
    graph at ONE node, or at places of arteries only, or of veins only, or at nothing (an island); a blind end is the
    smallest branch.

    (Round 3, second version: the bound.) A vessel goes only if the branch that begins with its own block, with
    everything that hangs on it, is at most ``reach`` mm across (the diagonal of the box that holds it). Such a
    branch, the node it hangs on and the fact that nothing else joins it are all within ``reach`` of the vessel, so
    the decision is a function of the tissue within that distance (plus one piece): a box whose edge is farther away
    holds the whole branch and decides the same. A branch that is wider is left standing where it is; what is left is
    counted (``left``). With ``reach`` infinite this is the rule of the first version."""
    keep = cand | stays
    idx = np.flatnonzero(keep)
    ea, eb = a[idx], b[idx]
    chain, count, _, end_a, end_b = SP.chains(n, ea, eb, drawn_node)
    # the box of every vessel between junctions
    lo_x, hi_x, lo_y, hi_y = np.full(count, np.inf), np.full(count, -np.inf), np.full(count, np.inf), np.full(count, -np.inf)
    for ends in (ea, eb):
        np.minimum.at(lo_x, chain, x[ends])
        np.maximum.at(hi_x, chain, x[ends])
        np.minimum.at(lo_y, chain, y[ends])
        np.maximum.at(hi_y, chain, y[ends])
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
    # blocks, and the block of every vessel between junctions
    blocks = [list(edges) for edges in nx.biconnected_component_edges(graph)]
    block_of_pair: dict[tuple[int, int], int] = {}
    root = -1
    for k, edges in enumerate(blocks):
        for u, v in edges:
            block_of_pair[(u, v) if u < v else (v, u)] = k
            if (u == source and v == sink) or (u == sink and v == source):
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
    # the tree of blocks and cut nodes, walked from the block of the tie outward
    blocks_at: dict[int, list[int]] = {}
    nodes_of: list[set[int]] = []
    for k, edges in enumerate(blocks):
        members = {u for u, _ in edges} | {v for _, v in edges}
        nodes_of.append(members)
        for u in members:
            blocks_at.setdefault(u, []).append(k)
    parent = np.full(m, -2, np.int64)  # -2: not reached from the tie (an island); -1: the block of the tie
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
    branch = box.copy()  # the box of a block with everything that hangs on it
    for k in reversed(order):
        up = parent[k]
        if up >= 0:
            branch[up, 0], branch[up, 1] = min(branch[up, 0], branch[k, 0]), max(branch[up, 1], branch[k, 1])
            branch[up, 2], branch[up, 3] = min(branch[up, 2], branch[k, 2]), max(branch[up, 3], branch[k, 3])
    # islands: every connected part that the tie does not reach is one branch
    island = np.flatnonzero(parent == -2)
    if len(island):
        label = {}
        for part_no, part in enumerate(nx.connected_components(graph)):
            if source in part:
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
    # every vessel between junctions: alive, or a branch so wide
    across = np.hypot(hi_x - lo_x, hi_y - lo_y)  # a loop on one node or a ring without a junction is a branch by itself
    in_tie = np.zeros(count, bool)
    across[in_block] = across_block[chain_block[in_block]]
    in_tie[in_block] = chain_block[in_block] == root
    goes = ~in_tie & (across <= reach)
    dead = np.zeros(len(a), bool)
    dead[idx] = goes[chain]
    dead &= cand
    left = np.zeros(len(a), bool)
    left[idx] = (~in_tie & ~goes)[chain]
    left &= cand
    seg = np.hypot(x[a] - x[b], y[a] - y[b])
    taken = np.unique(chain[dead[idx]])
    stats = dict(vessels_taken_out=int(len(taken)), widest_branch_taken_out_mm=float(across[taken].max()) if len(taken) else 0.0,
                 vessels_left_on_no_way=int(len(np.unique(chain[left[idx]]))), left_mm=float(seg[left].sum()), left=left)
    return dead, stats


def prune_dead(net: Any, tree_nodes: int, t_type: np.ndarray, artery: int, vein: int, tree_role: int,
               box: tuple[float, float, float, float] | None = None, save_box: tuple[float, float, float, float] | None = None,
               check_shrink: tuple[float, ...] = (), reach: float = np.inf) -> dict[str, Any]:
    """After ``net.finish``. Takes out of ``net.links`` every vessel that is not drawn, that no blood can pass and whose
    dead branch is at most ``reach`` mm across (``_no_blood``).

    ``check_shrink`` (mm): the rule is run again on the graph of a built box that is smaller by each of these on every
    side, and the links of what is saved (``save_box``) on which the two runs disagree are counted: the check, for this
    field, of what the bound says must hold."""
    links = net.links
    a, b, role = links["a"], links["b"], links["role"]
    n = net.count
    other = role != tree_role
    drawn_node = np.arange(n) < tree_nodes
    # (Round 3, third stage) The bed of the nerve fibre layer is laid AFTER this removal (nfl.lay) and hangs on what stands, so
    # no piece of bed 0 is in the graph here and the three grown beds are decided without it. (In the second version round 1's
    # bed was part of the graph and was never taken out: 428 pieces of the superficial bed of eye 6001 stood only because one of
    # its capillaries joined them.)
    stays = other & (links["bed"] == 0)
    other = other & ~stays
    dead, found = _no_blood(n, a, b, other, stays, drawn_node, tree_nodes, t_type, artery, vein, net.x, net.y, reach)
    left = found.pop("left")
    seg = np.hypot(net.x[a] - net.x[b], net.y[a] - net.y[b])
    bed = links["bed"]
    stats = dict(
        reach_mm=float(reach) if np.isfinite(reach) else None, vessels_on_no_way_taken_out=found["vessels_taken_out"],
        widest_branch_taken_out_mm=found["widest_branch_taken_out_mm"],
        their_length_mm=float(seg[dead].sum()), share_of_the_length_not_drawn=float(seg[dead].sum() / max(seg[other].sum(), 1e-12)),
        by_bed_mm={str(k): float(seg[dead & (bed == k)].sum()) for k in range(5)},
        ring_pieces_taken_out=int((dead & (role == 4)).sum()),
        left_standing_on_no_way_in_the_built_box=dict(vessels=found["vessels_left_on_no_way"], mm=found["left_mm"]),
    )
    if save_box is not None:
        mx, my = 0.5 * (net.x[a] + net.x[b]), 0.5 * (net.y[a] + net.y[b])
        saved = (mx >= save_box[0]) & (mx <= save_box[2]) & (my >= save_box[1]) & (my <= save_box[3])
        stats["taken_out_of_what_is_saved_mm"] = float(seg[dead & saved].sum())
        stats["share_of_the_length_not_drawn_in_what_is_saved"] = float(seg[dead & saved].sum() / max(seg[other & saved].sum(), 1e-12))
        stats["left_standing_on_no_way_in_what_is_saved"] = dict(pieces=int((left & saved).sum()), mm=float(seg[left & saved].sum()),
                                                                 by_bed={str(k): round(float(seg[left & saved & (bed == k)].sum()), 4) for k in range(5) if (left & saved & (bed == k)).any()})
        if box is not None:
            checks = {}
            for shrink in check_shrink:
                inside = ((np.minimum(net.x[a], net.x[b]) >= box[0] + shrink) & (np.maximum(net.x[a], net.x[b]) <= box[2] - shrink)
                          & (np.minimum(net.y[a], net.y[b]) >= box[1] + shrink) & (np.maximum(net.y[a], net.y[b]) <= box[3] - shrink))
                dead_cut, _ = _no_blood(n, a, b, other & inside, stays & inside, drawn_node, tree_nodes, t_type, artery, vein, net.x, net.y, reach)
                differ = other & inside & saved & (dead_cut != dead)
                checks[f"{shrink:g}"] = dict(pieces=int(differ.sum()), mm=float(seg[differ].sum()), by_bed={str(k): int((differ & (bed == k)).sum()) for k in range(5) if (differ & (bed == k)).any()},
                                             where=[[round(float(mx[i]), 3), round(float(my[i]), 3), int(bed[i]), bool(dead[i])] for i in np.flatnonzero(differ)[:: max(1, int(differ.sum()) // 6)]])
            stats["what_is_saved_decided_otherwise_with_a_box_smaller_by_mm"] = checks
    net.links = {k: v[~dead] for k, v in links.items()}
    net.left_on_no_way = left[~dead]  # (round 3, third stage) per link: left standing although on no way; the bed of the nerve fibre layer does not hang on such a vessel
    return stats
