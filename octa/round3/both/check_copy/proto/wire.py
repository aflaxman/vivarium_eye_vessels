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
        if getattr(net, "bed0_made", None) is not None:
            net.bed0_made = np.r_[net.bed0_made, np.zeros(len(add["a"]), bool)]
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


def tree_of_blocks(n: int, a: np.ndarray, b: np.ndarray, use: np.ndarray, tree_nodes: int, t_type: np.ndarray, artery: int, vein: int,
                   x: np.ndarray, y: np.ndarray) -> dict[str, Any]:
    """(Stage "dead".) The graph of ``_no_blood`` of the links ``use`` once more, with its tree of blocks and cut nodes
    kept: for every vessel between junctions its block, whether it is in the live block, and the width of the branch
    of its block (``across``, the number that ``_no_blood`` decides by); for every block its parent, the cut node by
    which it hangs on its parent (``via``), the width of its branch and the block at the top of its branch (``top``:
    the block that hangs on the live block itself); every island as one branch. A property of the graph: nothing in
    it depends on the order of the links or of the nodes."""
    drawn_node = np.arange(n) < tree_nodes
    idx = np.flatnonzero(use)
    ea, eb = a[idx], b[idx]
    chain, count, _, end_a, end_b = SP.chains(n, ea, eb, drawn_node)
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
    blocks = [list(edges) for edges in nx.biconnected_component_edges(graph)]
    block_of_pair: dict[tuple[int, int], int] = {}
    root = -1
    for k, edges in enumerate(blocks):
        for u, v in edges:
            block_of_pair[(u, v) if u < v else (v, u)] = k
            if (u == source and v == sink) or (u == sink and v == source):
                root = k
    m = len(blocks)
    chain_block = np.full(count, -1, np.int64)
    chain_block[plain] = np.fromiter((block_of_pair[pair] for pair in zip(lo.tolist(), hi.tolist())), np.int64, len(plain))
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
    parent = np.full(m, -2, np.int64)  # -2: not reached from the tie (an island); -1: the live block
    via = np.full(m, -1, np.int64)
    top = np.full(m, -1, np.int64)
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
                            via[other] = u
                            top[other] = other if k == root else top[k]
                            order.append(other)
    branch = box.copy()
    for k in reversed(order):
        up = parent[k]
        if up >= 0:
            branch[up, 0], branch[up, 1] = min(branch[up, 0], branch[k, 0]), max(branch[up, 1], branch[k, 1])
            branch[up, 2], branch[up, 3] = min(branch[up, 2], branch[k, 2]), max(branch[up, 3], branch[k, 3])
    island = np.flatnonzero(parent == -2)
    island_of = np.full(m, -1, np.int64)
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
            island_of[members] = part_no
    with np.errstate(invalid="ignore"):
        across_block = np.hypot(branch[:, 1] - branch[:, 0], branch[:, 3] - branch[:, 2])
    across_block = np.where(np.isfinite(across_block), across_block, 0.0)
    across = np.hypot(hi_x - lo_x, hi_y - lo_y)  # a loop on one node or a ring without a junction is a branch by itself
    alive = np.zeros(count, bool)
    across[in_block] = across_block[chain_block[in_block]]
    alive[in_block] = chain_block[in_block] == root
    # the width of the top branch of every block (of the whole island for an island)
    top_width = np.where(top >= 0, across_block[np.maximum(top, 0)], np.where(island_of >= 0, across_block, 0.0))
    return dict(idx=idx, chain=chain, count=count, end_a=end_a, end_b=end_b, alive=alive, across=across, block=chain_block, root=root, source=source, sink=sink,
                parent=parent, via=via, top=top, island_of=island_of, across_block=across_block, top_width=top_width, blocks=blocks, branch_box=branch)


POLICIES: dict[str, dict[str, tuple[tuple[str, ...], ...]]] = {
    # What the joins of a dead branch may lead to, by what the branch hangs on: places of drawn Arteries, places of drawn Veins, One node of its own bed,
    # one node of another bed (X: it hangs by a capillary between beds), nothing (an Island). Every end of the core gets one join of every group, of the
    # first kind of the group for which one of its nodes has a partner.
    "both": dict(A=(("under", "same"), ("bed",)), V=(("under", "same"), ("bed",)), O=(("under", "same"), ("bed", "vein")), X=(("under", "same"), ("bed", "vein")), I=(("under", "same"),)),
    "feed": dict(A=(("bed",),), V=(("artery", "bed"),), O=(("artery",), ("bed",)), X=(("artery",), ("bed",)), I=(("artery",),)),  # (trial) vessels from the drawn artery beside it, and capillaries to another bed
    "lack": dict(A=(("bed", "under", "same"),), V=(("under", "same", "bed"),), O=(("bed", "vein"),), X=(("under", "same"),), I=(("under", "same"),)),  # only the bed that it lacks
    "vein": dict(A=(("bed", "under", "same"),), V=(("under", "same", "bed"),), O=(("vein", "bed"),), X=(("under", "same", "vein"),), I=(("under", "same", "vein"),)),  # (trial) a drawn vein first
    "under": dict(A=(("under", "same", "bed"),), V=(("under", "same", "bed"),), O=(("under", "same"),), X=(("under", "same"),), I=(("under", "same"),)),  # its own bed only
    "sides": dict(A=(("bed",),), V=(("artery", "bed"),), O=(("artery", "vein"),), X=(("artery", "vein"),), I=(("artery", "vein"),)),  # the kind of drawn vessel that it lacks
    "other": dict(A=(("bed",),), V=(("bed",),), O=(("bed",),), X=(("bed",),), I=(("bed",),)),  # a capillary to another bed
}


def _joins(tree: dict[str, Any], n: int, a: np.ndarray, b: np.ndarray, bed: np.ndarray, tree_nodes: int, t_type: np.ndarray, t_radius: np.ndarray, artery: int, vein: int,
           x: np.ndarray, y: np.ndarray, least: float, most: float, join_reach: float, tie_reach: float, policy: str, seam: dict[str, Any] | None, barriers: dict[int, Any] | None,
           only_box: tuple[float, float, float, float] | None, join_every: float = 0.0) -> list[tuple[str, int, int, int]]:
    """(Stage "dead".) The joins that make dead branches wider than ``least`` and at most ``most`` mm live.

    Such a branch is a tree of blocks of its own. Its blocks whose own branch is wider than ``least`` are what the
    removal with the bound ``least`` would leave standing (the *core*; the rest of the branch are parts of at most
    ``least`` mm that hang on it, which go). Every block of the core on which no other block of the core hangs (an
    *end* of the core) gets ONE join, from one of its nodes. With a join at every end, every vessel of the core
    lies on a way: the join closes a ring through the live block, the node on which the branch hangs and every
    block between.

    The kinds of join, tried in the order that ``POLICIES[policy]`` gives for what the branch hangs on:
    - "under": the prototype's capillary under an artery (field.py, ``under_artery_every``), at a node of a drawn
      artery with a sleeve: the two places ``seam['probe']`` beyond the sleeve on either side of that node are
      looked at; on one side the nearest node of the superficial bed within ``seam['reach']`` is a node of the end
      block, on the other a live node of the superficial bed. The capillary runs from the one to the other through
      a node under the artery. This is the join of a part of the superficial bed that the sleeves cut off.
    - "same": a capillary to the nearest live node of the branch's own bed within ``join_reach`` in the plane, whose
      middle does not lie in what the tips of that bed may not enter.
    - "bed": a capillary to the nearest live node of another bed within ``join_reach`` in the plane.
    - "artery", "vein": a vessel from (to) the node of a drawn artery (vein) whose wall is nearest, within
      ``tie_reach`` of the wall.
    THE NODE OF THE BRANCH: among the nodes of the end block that have a join of the first kind that any of them
    has, the one farthest in the plane from where the block hangs on its parent (from its places on drawn vessels,
    if it hangs on those), so that blood has to cross the block; of equal ones the smaller x, then y. Of equal
    partners the smaller x, then y.

    An island has nothing it hangs on: it gets one join at the node farthest from the middle of its box, and is a
    branch that hangs on that join when the rule is applied again (``_decide`` applies it until no join is made).
    Returns (kind, node of the branch, partner, node of the artery or -1); a partner below ``tree_nodes`` is a node
    of a drawn vessel.
    """
    from scipy.spatial import cKDTree

    idx, chain, block = tree["idx"], tree["chain"], tree["block"]
    parent, via, across_block, top_width, island_of, top = tree["parent"], tree["via"], tree["across_block"], tree["top_width"], tree["island_of"], tree["top"]
    m = len(parent)
    root, source, sink = tree["root"], tree["source"], tree["sink"]
    la, lb = a[idx], b[idx]
    alive_link = tree["alive"][chain]
    node_bed = np.zeros((n, 4), bool)  # the beds that have a piece at a node
    for bed_no in (1, 2, 3):
        sel = bed[idx] == bed_no
        node_bed[la[sel], bed_no] = True
        node_bed[lb[sel], bed_no] = True
    live = np.zeros(n, bool)
    live[la[alive_link]] = True
    live[lb[alive_link]] = True
    live[:tree_nodes] = False
    live &= node_bed.any(axis=1)
    live_ids = np.flatnonzero(live)
    live_tree = cKDTree(np.column_stack([x[live_ids], y[live_ids]])) if len(live_ids) else None
    drawn = {}
    for kind in (artery, vein):
        ids = np.flatnonzero(t_type[:tree_nodes] == kind)
        drawn[kind] = (ids, cKDTree(np.column_stack([x[ids], y[ids]])) if len(ids) else None, float(t_radius[ids].max()) if len(ids) else 0.0)

    wide = (top_width > least) & (top_width <= most) & (np.arange(m) != root)
    core = wide & (across_block > least) & (parent != -2)
    has_core_child = np.zeros(m, bool)
    kids = np.flatnonzero(core & (parent >= 0))
    has_core_child[parent[kids]] = True
    ends = np.flatnonzero(core & ~has_core_child)
    isles = np.unique(island_of[(island_of >= 0) & wide])
    if len(ends) == 0 and len(isles) == 0:
        return []
    link_block = block[chain]
    order = np.argsort(link_block, kind="stable")
    first = np.searchsorted(link_block[order], np.arange(m + 1))

    def nodes_of_block(k: int) -> np.ndarray:
        links = order[first[k] : first[k + 1]]
        nodes = np.unique(np.r_[la[links], lb[links]])
        return nodes[nodes >= tree_nodes]

    def touches(k: int) -> bool:
        """Whether the box of the whole branch of block ``k`` (of its island) meets ``only_box``."""
        if only_box is None:
            return True
        bx = tree["branch_box"][top[k] if top[k] >= 0 else k]
        return not (bx[1] < only_box[0] or bx[0] > only_box[2] or bx[3] < only_box[1] or bx[2] > only_box[3])

    # ---- every branch that is to get joins: the blocks of its core, the ends among them, and what it hangs on
    def anchors_of(k: int) -> np.ndarray:
        """Where block ``k`` hangs on its parent: one node, or its places on drawn vessels."""
        hang = int(via[k])
        if hang == source or hang == sink:
            return np.array(sorted({v for e in tree["blocks"][k] for v in e if v not in (source, sink) and (e[0] == hang or e[1] == hang)}), np.int64)
        return np.array([hang], np.int64)

    wanted: list[dict[str, Any]] = []
    for t in np.unique(top[ends]) if len(ends) else []:
        if not touches(int(t)):
            continue
        members = np.flatnonzero(core & (top == t))
        up = int(via[t])
        hang = anchors_of(int(t))
        blocks_ = [(nodes_of_block(int(k)), anchors_of(int(k))) for k in members[~has_core_child[members]]]
        every = np.unique(np.concatenate([nodes_of_block(int(k)) for k in members]))
        if up == source or up == sink or up < tree_nodes:
            on = "A" if up == source or (up < tree_nodes and t_type[up] == artery) else "V"
        else:  # one node of a bed: of a bed that the core has pieces of (its own), or of another bed (the branch hangs by a capillary between beds)
            links_ = np.concatenate([order[first[k] : first[k + 1]] for k in members])
            length_by_bed = np.bincount(bed[idx][links_], np.hypot(x[la[links_]] - x[lb[links_]], y[la[links_]] - y[lb[links_]]), minlength=5)[1:4]
            own_bed = 1 + int(np.argmax(np.round(length_by_bed, 9)))  # (the bed that holds most of the core; of equal ones the upper)
            on = "O" if node_bed[up, own_bed] else "X"
        wanted.append(dict(on=on, hang=hang, ends=[(nodes[~np.isin(nodes, anchors)], anchors) for nodes, anchors in blocks_], nodes=every[~np.isin(every, hang)], middle=None))
    for part in isles:
        members = np.flatnonzero(island_of == part)
        if not touches(int(members[0])):
            continue
        bx = tree["branch_box"][members[0]]
        wanted.append(dict(on="I", hang=np.zeros(0, np.int64), ends=[], nodes=np.unique(np.concatenate([nodes_of_block(int(k)) for k in members])), middle=(0.5 * (bx[0] + bx[1]), 0.5 * (bx[2] + bx[3]))))
    if not wanted:
        return []

    # ---- "under": at every node of an artery with a sleeve, the nearest node of the superficial bed beyond the sleeve on either side
    under_of: dict[int, list[tuple[int, int]]] = {}  # node of a branch -> (live node on the other side, node of the artery)
    kinds_used = {kind for branch in wanted for group in POLICIES[policy][branch["on"]] for kind in group}
    if "under" in kinds_used and seam is not None and len(seam["nodes"]):
        member = np.zeros(n, bool)  # the nodes of the branches that are to be joined
        for branch in wanted:
            member[branch["nodes"][node_bed[branch["nodes"], 1]]] = True
        stand = np.flatnonzero((live & node_bed[:, 1]) | member)  # what stands of the bed: live nodes, and the nodes of the cores that are to be joined
        if len(stand):
            stand_tree = cKDTree(np.column_stack([x[stand], y[stand]]))
            w = np.asarray(seam["nodes"], np.int64)
            reach_ = seam["zone"][w] + seam["probe"]
            found = []
            for sign in (1.0, -1.0):
                q = np.column_stack([x[w] - sign * reach_ * seam["tan_y"][w], y[w] + sign * reach_ * seam["tan_x"][w]])
                d, j = stand_tree.query(q, distance_upper_bound=seam["reach"])
                found.append(np.where(np.isfinite(d), stand[np.minimum(j, len(stand) - 1)], -1))
            for mine, theirs in ((found[0], found[1]), (found[1], found[0])):
                ok = (mine >= 0) & (theirs >= 0)
                ok &= member[np.maximum(mine, 0)] & live[np.maximum(theirs, 0)] & ~member[np.maximum(theirs, 0)]
                for u, v, node in zip(mine[ok].tolist(), theirs[ok].tolist(), w[ok].tolist()):
                    under_of.setdefault(u, []).append((v, node))

    def partners(nodes: np.ndarray, what: str) -> tuple[np.ndarray, np.ndarray]:
        """For every node: the partner of a join of this kind (-1: none) and the node of the artery it passes under (-1)."""
        mate, through = np.full(len(nodes), -1, np.int64), np.full(len(nodes), -1, np.int64)
        if len(nodes) == 0:
            return mate, through
        if what == "under":
            for i, u in enumerate(nodes.tolist()):
                if u in under_of:  # of several arteries beside one node: the one whose node has the smaller x, then y
                    v, node = min(under_of[u], key=lambda t_: (float(x[t_[1]]), float(y[t_[1]]), float(x[t_[0]]), float(y[t_[0]])))
                    mate[i], through[i] = v, node
        elif what in ("same", "bed") and live_tree is not None:
            for i, hits in enumerate(live_tree.query_ball_point(np.column_stack([x[nodes], y[nodes]]), join_reach)):
                if not hits:
                    continue
                v = live_ids[np.asarray(hits, np.int64)]
                shared = (node_bed[v] & node_bed[nodes[i]]).any(axis=1)
                v = v[shared] if what == "same" else v[~shared]
                if what == "same" and len(v) and barriers is not None:
                    free = np.ones(len(v), bool)
                    for bed_no in (1, 2, 3):
                        q = np.flatnonzero(node_bed[v, bed_no] & node_bed[nodes[i], bed_no])
                        if len(q) and barriers.get(bed_no) is not None:
                            free[q[np.asarray(barriers[bed_no](0.5 * (x[v[q]] + x[nodes[i]]), 0.5 * (y[v[q]] + y[nodes[i]]))[0]) >= 1.0]] = False
                    v = v[free]
                if len(v):
                    d = np.round(np.hypot(x[v] - x[nodes[i]], y[v] - y[nodes[i]]), 9)
                    mate[i] = v[np.lexsort((y[v], x[v], d))[0]]
        elif what in ("artery", "vein"):
            ids, kd, widest = drawn[artery if what == "artery" else vein]
            if kd is not None:
                for i, hits in enumerate(kd.query_ball_point(np.column_stack([x[nodes], y[nodes]]), tie_reach + widest)):
                    if not hits:
                        continue
                    v = ids[np.asarray(hits, np.int64)]
                    d = np.round(np.hypot(x[v] - x[nodes[i]], y[v] - y[nodes[i]]) - t_radius[v], 9)
                    v, d = v[d <= tie_reach], d[d <= tie_reach]
                    if len(v):
                        mate[i] = v[np.lexsort((y[v], x[v], d))[0]]
        return mate, through

    def farthest(cand: np.ndarray, far_from: np.ndarray, middle: tuple[float, float] | None) -> tuple[int, float]:
        """Of the nodes ``cand`` the one farthest in the plane from the nodes ``far_from`` (from ``middle`` if there are none); of equal ones the smaller x, then y."""
        if len(far_from):
            d = np.min(np.hypot(x[cand][:, None] - x[far_from][None, :], y[cand][:, None] - y[far_from][None, :]), axis=1)
        else:
            d = np.hypot(x[cand] - middle[0], y[cand] - middle[1])
        pick = np.lexsort((y[cand], x[cand], -np.round(d, 9)))[0]
        return int(pick), float(d[pick])

    joins: list[tuple[str, int, int, int]] = []
    for branch in wanted:
        nodes = branch["nodes"]
        made: list[tuple[int, str, int, int]] = []  # (index of the node, kind, partner, node of the artery)
        every: dict[int, tuple[str, int, int]] = {}  # the join that a node could have, of the first kind of any group for which it has a partner
        for group in POLICIES[policy][branch["on"]]:
            # the join that every node of the core could have in this group: of its first kind for which the node has a partner
            kind_of = np.full(len(nodes), -1, np.int64)
            mate, through = np.full(len(nodes), -1, np.int64), np.full(len(nodes), -1, np.int64)
            for number, what in enumerate(group):
                open_ = kind_of < 0
                if not open_.any():
                    break
                m_, t_ = partners(nodes[open_], what)
                got = np.flatnonzero(open_)[m_ >= 0]
                kind_of[got], mate[got], through[got] = number, m_[m_ >= 0], t_[m_ >= 0]
            can = np.flatnonzero(kind_of >= 0)
            for i in can.tolist():
                every.setdefault(i, (group[kind_of[i]], int(mate[i]), int(through[i])))
            if len(can) == 0:
                continue
            # one join of the group at every end of the core, at its node farthest from where the end hangs (an island: farthest from the middle of its box)
            picks = []
            for end_nodes, anchors in branch["ends"]:
                mine = can[np.isin(nodes[can], end_nodes)]
                if len(mine):
                    picks.append(int(mine[farthest(nodes[mine], anchors, None)[0]]))
            if not branch["ends"]:
                picks.append(int(can[farthest(nodes[can], branch["hang"], branch["middle"])[0]]))
            made += [(i, group[kind_of[i]], int(mate[i]), int(through[i])) for i in sorted(set(picks))]
        # further joins while a node of the core that could have one is at least ``join_every`` from where the branch hangs and from every join made:
        # the farthest first. No part of what is made live is then farther than that from a way in or out (the margin of what is saved is 0.4 mm).
        chosen = sorted({i for i, _, _, _ in made})
        can_any = np.array(sorted(every), np.int64)
        while join_every and join_every > 0 and len(chosen):
            rest = can_any[~np.isin(can_any, chosen)]
            if len(rest) == 0:
                break
            pick, d = farthest(nodes[rest], np.r_[branch["hang"], nodes[np.array(chosen, np.int64)]], None)
            if d < join_every:
                break
            i = int(rest[pick])
            chosen.append(i)
            made.append((i, *every[i]))
        for i, what, v, node in made:
            joins.append((what, int(nodes[i]), v, node))
    return sorted(set(joins))


def prune_dead_as_delivered(net: Any, tree_nodes: int, t_type: np.ndarray, artery: int, vein: int, tree_role: int,
               box: tuple[float, float, float, float] | None = None, save_box: tuple[float, float, float, float] | None = None,
               check_shrink: tuple[float, ...] = (), reach: float = np.inf, bed0_made: np.ndarray | None = None, bed0_in_graph: str = "stays") -> dict[str, Any]:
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
    # (stage "both", the judge's probe) the pieces that the mended bed made (its links and ties carry the label "between beds", not bed 0):
    # "stays": all of them are in the graph and never go; "may_go": they are decided like every other piece. Round 1's bed (bed 0, not flagged) stays.
    made0 = np.zeros(len(a), bool) if bed0_made is None else np.asarray(bed0_made, bool)
    stays = other & ((links["bed"] == 0) | made0) if bed0_in_graph == "stays" else other & (links["bed"] == 0) & ~made0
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
    net.bed0_made = made0[~dead]
    stats["bed0_in_the_graph"] = _bed0_record(n, a, b, role, tree_role, made0, stays, dead, seg, save_box, net.x, net.y, tree_nodes, t_type, artery, vein)
    return stats


def _decide(n: int, a: np.ndarray, b: np.ndarray, bed: np.ndarray, may_go: np.ndarray, stays: np.ndarray, tree_nodes: int, t_type: np.ndarray, t_radius: np.ndarray, artery: int, vein: int,
            x: np.ndarray, y: np.ndarray, reach: float, wide: str, wide_reach: float, join_reach: float, tie_reach: float, policy: str, seam: dict[str, Any] | None,
            barriers: dict[int, Any] | None, only_box: tuple[float, float, float, float] | None, join_every: float = 0.0) -> dict[str, Any]:
    """(Stage "dead".) The mended rule on one graph: which links go, which are left standing, which joins are made.

    1. (``wide`` "join") Joins for the dead branches wider than ``reach`` and at most ``wide_reach`` (``_joins``); the
       graph with the joins is read again and the same is done, until no join is made (an island is a hanging branch
       after its first join; at most four times).
    2. On the graph with the joins: a vessel that is not in the live block goes when the branch of its block is at
       most ``wide_reach`` mm across (``reach`` with ``wide`` "leave", which is the prototype's rule). A wider branch
       is left standing and counted.

    A join is one piece between its two nodes, or two pieces through a new node under an artery ("under"); the new
    nodes are numbered from ``n`` on in the order of the joins. Returned for the links given: ``goes``, ``left``,
    ``made_live`` (on no way without the joins, on a way with them); the joins (kind, node of the branch, partner,
    node of the artery) and for each whether it goes all the same.
    """
    use = may_go | stays
    bound = reach if wide == "leave" else wide_reach
    made: list[tuple[str, int, int, int]] = []
    m0 = len(a)
    first = tree = tree_of_blocks(n, a, b, use, tree_nodes, t_type, artery, vein, x, y)
    rounds = 0
    piece_join = np.zeros(0, np.int64)  # the join of every piece that was added
    a2, b2, bed2, use2, x2, y2 = a, b, bed, use, x, y
    if wide == "join":
        for rounds in range(1, 5):
            have = set(made)
            new = [j for j in _joins(tree, len(x2), a2, b2, bed2, tree_nodes, t_type, t_radius, artery, vein, x2, y2, reach, wide_reach, join_reach, tie_reach, policy, seam, barriers, only_box,
                                     join_every) if j not in have]
            if not new:
                rounds -= 1
                break
            made += new
            ja, jb, owner, mid_x, mid_y = [], [], [], [], []
            for number, (what, u, v, node) in enumerate(made):
                if what == "under":  # two pieces through a new node at the place of the node of the artery
                    mid = n + len(mid_x)
                    mid_x.append(float(x[node]))
                    mid_y.append(float(y[node]))
                    ja += [u, mid]
                    jb += [mid, v]
                    owner += [number, number]
                else:
                    ja.append(u)
                    jb.append(v)
                    owner.append(number)
            piece_join = np.array(owner, np.int64)
            x2, y2 = np.r_[x, np.array(mid_x)], np.r_[y, np.array(mid_y)]
            a2, b2 = np.r_[a, np.array(ja, np.int64)], np.r_[b, np.array(jb, np.int64)]
            bed2 = np.r_[bed, np.full(len(ja), 4, bed.dtype)]  # (a join counts for no bed when the beds of a node are read)
            use2 = np.r_[use, np.ones(len(ja), bool)]
            tree = tree_of_blocks(len(x2), a2, b2, use2, tree_nodes, t_type, artery, vein, x2, y2)
    dead_chain = ~tree["alive"]
    goes_chain = dead_chain & (tree["across"] <= bound)
    left_chain = dead_chain & ~goes_chain
    total = m0 + len(piece_join)
    goes, left, alive = (np.zeros(total, bool) for _ in range(3))
    goes[tree["idx"]] = goes_chain[tree["chain"]]
    left[tree["idx"]] = left_chain[tree["chain"]]
    alive[tree["idx"]] = tree["alive"][tree["chain"]]
    was_alive, was_across = np.zeros(m0, bool), np.zeros(m0)
    was_alive[first["idx"]] = first["alive"][first["chain"]]
    was_across[first["idx"]] = first["across"][first["chain"]]
    join_goes = np.zeros(len(made), bool)
    if len(made):
        join_goes[piece_join[goes[m0:]]] = True  # a join whose branch is dead all the same goes with it
    return dict(goes=goes[:m0] & may_go, left=left[:m0] & may_go, made_live=alive[:m0] & ~was_alive & may_go, was_across=was_across, joins=made, join_goes=join_goes,
                rounds=rounds, first=first)


def prune_dead(net: Any, tree_nodes: int, t_type: np.ndarray, artery: int, vein: int, tree_role: int,
               box: tuple[float, float, float, float] | None = None, save_box: tuple[float, float, float, float] | None = None,
               check_shrink: tuple[float, ...] = (), reach: float = np.inf, wide: str = "leave", wide_reach: float = 1.0, join_reach: float = 0.045,
               tie_reach: float = 0.08, policy: str = "lack", t_radius: np.ndarray | None = None, lumen_at: Any = None, tie_radius: tuple[float, float] = (0.0, 0.0),
               labels: dict[str, int] | None = None, only_saved: float | None = None, seam: dict[str, Any] | None = None, barriers: dict[int, Any] | None = None,
               join_every: float = 0.0, bed0_made: np.ndarray | None = None, bed0_in_graph: str = "stays") -> dict[str, Any]:
    """(Stage "dead": the mended step 11.) After ``net.finish``.

    ``wide`` "leave": the prototype's rule, by the prototype's code (``prune_dead_as_delivered``): a vessel on no way
    goes when its dead branch is at most ``reach`` mm across, a wider branch is left standing.
    ``wide`` "remove": the same rule with the bound ``wide_reach``.
    ``wide`` "join": a dead branch wider than ``reach`` and at most ``wide_reach`` is made live by a join at every end
    of its core (``_joins``); what is on no way after that goes when its branch is at most ``wide_reach`` across.
    ``only_saved`` (mm, with "join"): joins are made only for branches whose box comes within this distance of what
    is saved (None: for all of the built box).
    ``labels``: the numbers of CAPILLARY, CONNECTING, BRIDGE and MESH. ``lumen_at(x, y, salt)``: the lumen of a
    capillary named by the 1 um cell of a place. ``net.mended`` (per link that is left, for the tables): 1 a vessel
    that only a join made live, 2 a join."""
    if wide == "leave":
        stats = prune_dead_as_delivered(net, tree_nodes, t_type, artery, vein, tree_role, box=box, save_box=save_box, check_shrink=check_shrink, reach=reach,
                                        bed0_made=bed0_made, bed0_in_graph=bed0_in_graph)
        net.mended = np.zeros(len(net.links["a"]), np.int8)
        return stats
    links = net.links
    a, b, role, bed = links["a"], links["b"], links["role"], links["bed"]
    n = net.count
    x, y = net.x, net.y
    other = role != tree_role
    # (stage "both", the judge's probe) as in prune_dead_as_delivered: what the mended bed made stays in the graph, or may go
    made0 = np.zeros(len(a), bool) if bed0_made is None else np.asarray(bed0_made, bool)
    stays = other & ((bed == 0) | made0) if bed0_in_graph == "stays" else other & (bed == 0) & ~made0
    may_go = other & ~stays
    only_box = None
    if only_saved is not None and save_box is not None:
        only_box = (save_box[0] - only_saved, save_box[1] - only_saved, save_box[2] + only_saved, save_box[3] + only_saved)
    found = _decide(n, a, b, bed, may_go, stays, tree_nodes, t_type, t_radius, artery, vein, x, y, reach, wide, wide_reach, join_reach, tie_reach, policy, seam, barriers, only_box, join_every)
    dead, left, made_live = found["goes"], found["left"], found["made_live"]
    joins = found["joins"]
    keep_join = ~found["join_goes"]
    ja, jb = np.array([j[1] for j in joins], np.int64), np.array([j[2] for j in joins], np.int64)
    jw = np.array([j[3] for j in joins], np.int64)
    jkind = np.array([j[0] for j in joins], object)
    seg = np.hypot(x[a] - x[b], y[a] - y[b])
    small = dead & (found["was_across"] <= reach)
    chain_of = np.full(len(a), -1, np.int64)
    chain_of[found["first"]["idx"]] = found["first"]["chain"]

    def vessels(mask: np.ndarray) -> int:
        return int(len(np.unique(chain_of[mask & (chain_of >= 0)])))

    def by_bed(mask: np.ndarray) -> dict[str, float]:
        return {str(k): round(float(seg[mask & (bed == k)].sum()), 4) for k in range(5) if (mask & (bed == k)).any()}

    jlen = np.where(jw >= 0, np.hypot(x[ja] - x[np.maximum(jw, 0)], y[ja] - y[np.maximum(jw, 0)]) + np.hypot(x[jb] - x[np.maximum(jw, 0)], y[jb] - y[np.maximum(jw, 0)]), np.hypot(x[ja] - x[jb], y[ja] - y[jb]))
    stats: dict[str, Any] = dict(
        rule=wide, reach_mm=float(reach), wide_reach_mm=float(wide_reach), join_reach_mm=float(join_reach), join_policy=policy, join_every_mm=float(join_every), rounds_of_joins=int(found["rounds"]),
        vessels_on_no_way_taken_out=vessels(dead), their_length_mm=float(seg[dead].sum()), share_of_the_length_not_drawn=float(seg[dead].sum() / max(seg[may_go].sum(), 1e-12)),
        by_bed_mm={str(k): float(seg[dead & (bed == k)].sum()) for k in range(5)},
        of_these_as_the_prototype_takes_them=dict(vessels=vessels(small), mm=float(seg[small].sum())),
        of_these_on_a_branch_wider_than_the_reach=dict(vessels=vessels(dead & ~small), mm=float(seg[(dead & ~small)].sum()), by_bed=by_bed(dead & ~small)),
        ring_pieces_taken_out=int((dead & (role == 4)).sum()),
        joins=dict(made=int(keep_join.sum()), taken_out_again_with_their_branch=int((~keep_join).sum()), length_mm=float(jlen[keep_join].sum()),
                   longest_mm=float(jlen[keep_join].max()) if keep_join.any() else 0.0, by_kind={str(k): int((keep_join & (jkind == k)).sum()) for k in sorted(set(jkind.tolist()))}),
        made_live_by_a_join=dict(vessels=vessels(made_live), pieces=int(made_live.sum()), mm=float(seg[made_live].sum()), by_bed=by_bed(made_live)),
        left_standing_on_no_way_in_the_built_box=dict(vessels=vessels(left), mm=float(seg[left].sum())),
    )
    mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
    if save_box is not None:
        saved = (mx >= save_box[0]) & (mx <= save_box[2]) & (my >= save_box[1]) & (my <= save_box[3])
        jmx, jmy = np.where(jw >= 0, x[np.maximum(jw, 0)], 0.5 * (x[ja] + x[jb])), np.where(jw >= 0, y[np.maximum(jw, 0)], 0.5 * (y[ja] + y[jb]))
        jsaved = (jmx >= save_box[0]) & (jmx <= save_box[2]) & (jmy >= save_box[1]) & (jmy <= save_box[3])
        stats["taken_out_of_what_is_saved_mm"] = float(seg[dead & saved].sum())
        stats["share_of_the_length_not_drawn_in_what_is_saved"] = float(seg[dead & saved].sum() / max(seg[may_go & saved].sum(), 1e-12))
        stats["taken_out_of_what_is_saved_on_a_branch_wider_than_the_reach"] = dict(pieces=int((dead & ~small & saved).sum()), mm=float(seg[dead & ~small & saved].sum()), by_bed=by_bed(dead & ~small & saved))
        stats["joins_in_what_is_saved"] = dict(made=int((keep_join & jsaved).sum()), where=[[str(k), round(float(x[u]), 4), round(float(y[u]), 4), round(float(x[v]), 4), round(float(y[v]), 4)]
                                                                                             for k, u, v in zip(jkind[keep_join & jsaved], ja[keep_join & jsaved], jb[keep_join & jsaved])])
        stats["made_live_in_what_is_saved"] = dict(pieces=int((made_live & saved).sum()), mm=float(seg[made_live & saved].sum()), by_bed=by_bed(made_live & saved))
        stats["left_standing_on_no_way_in_what_is_saved"] = dict(pieces=int((left & saved).sum()), mm=float(seg[left & saved].sum()),
                                                                 by_bed={str(k): round(float(seg[left & saved & (bed == k)].sum()), 4) for k in range(5) if (left & saved & (bed == k)).any()})
        if box is not None:
            checks = {}
            for shrink in check_shrink:
                inside = ((np.minimum(x[a], x[b]) >= box[0] + shrink) & (np.maximum(x[a], x[b]) <= box[2] - shrink)
                          & (np.minimum(y[a], y[b]) >= box[1] + shrink) & (np.maximum(y[a], y[b]) <= box[3] - shrink))
                cut = _decide(n, a[inside], b[inside], bed[inside], may_go[inside], stays[inside], tree_nodes, t_type, t_radius, artery, vein, x, y, reach, wide, wide_reach, join_reach, tie_reach, policy,
                              seam, barriers, only_box, join_every)
                dead_cut = np.zeros(len(a), bool)
                dead_cut[np.flatnonzero(inside)] = cut["goes"]
                differ = may_go & inside & saved & (dead_cut != dead)
                mine = {j for j, ok, s_ in zip(joins, keep_join, jsaved) if ok and s_}
                theirs = set()
                for j, gone in zip(cut["joins"], cut["join_goes"]):
                    qx, qy = (x[j[3]], y[j[3]]) if j[3] >= 0 else (0.5 * (x[j[1]] + x[j[2]]), 0.5 * (y[j[1]] + y[j[2]]))
                    if not gone and save_box[0] <= qx <= save_box[2] and save_box[1] <= qy <= save_box[3]:
                        theirs.add(j)
                checks[f"{shrink:g}"] = dict(pieces=int(differ.sum()), mm=float(seg[differ].sum()), by_bed={str(k): int((differ & (bed == k)).sum()) for k in range(5) if (differ & (bed == k)).any()},
                                             joins_in_what_is_saved_made_in_one_and_not_in_the_other=len(mine ^ theirs),
                                             where=[[round(float(mx[i]), 3), round(float(my[i]), 3), int(bed[i]), bool(dead[i])] for i in np.flatnonzero(differ)[:: max(1, int(differ.sum()) // 6)]])
            stats["what_is_saved_decided_otherwise_with_a_box_smaller_by_mm"] = checks
    # ---- the links that are left, and the joins
    keep = ~dead
    mended = np.where(made_live, 1, 0).astype(np.int8)[keep]
    new_links = {k: v[keep] for k, v in links.items()}
    if keep_join.any():
        u, v, w, what = ja[keep_join], jb[keep_join], jw[keep_join], jkind[keep_join]
        node_bed = np.full(n, 9, np.int64)  # the bed of a node: the least label of the grown beds that have a piece at it
        for bed_no in (3, 2, 1):
            sel = may_go & (bed == bed_no)
            node_bed[a[sel]] = np.minimum(node_bed[a[sel]], bed_no)
            node_bed[b[sel]] = np.minimum(node_bed[b[sel]], bed_no)
        on_tree = v < tree_nodes
        from_artery = on_tree & (t_type[np.minimum(v, tree_nodes - 1)] == artery)
        to_vein = on_tree & ~from_artery
        under = w >= 0
        bu, bv = node_bed[u], np.where(on_tree, 0, node_bed[v])
        inside = ~on_tree & (bu == bv)  # a join inside one bed ("under", "same"): a capillary of that bed
        upper_first = ~on_tree & (bv < bu)  # between beds: the node of the upper bed first, as the prototype's capillaries between beds
        # blood runs from the first node to the second: from the artery to the branch, from the branch to the vein (as the ties of bare tips);
        # inside a bed the node of the branch is the first (a property of the graph, not of an order)
        first_node = np.where(from_artery | upper_first, v, u)
        second_node = np.where(from_artery | upper_first, u, v)
        superficial = bu == labels["SUPERFICIAL"]
        wx, wy = np.where(under, x[np.maximum(w, 0)], 0.5 * (x[u] + x[v])), np.where(under, y[np.maximum(w, 0)], 0.5 * (y[u] + y[v]))
        # the lumen: of a tie to a drawn vessel that of the ties of bare tips; of a capillary under an artery the prototype's (salt 19, the 1 um cell
        # of the node of the artery); of every other join a hash of the 1 um cell of its middle (salt 23)
        radius = np.where(from_artery, tie_radius[0], np.where(to_vein, tie_radius[1], np.where(under, lumen_at(wx, wy, 19), lumen_at(wx, wy, 23))))
        kind = np.where(from_artery, artery, np.where(to_vein, vein, labels["CAPILLARY"]))
        join_bed = np.where(inside, bu, np.where(on_tree & superficial, labels["SUPERFICIAL"], labels["CONNECTING"]))
        join_role = np.where(from_artery, np.where(superficial, labels["A1"], labels["DOWN"]), np.where(to_vein, np.where(superficial, labels["V1"], labels["UP"]),
                                                                                                           np.where(inside, labels["MESH"], labels["BRIDGE"])))
        # the nodes under the arteries: new nodes of the net, in the order of the joins that are kept
        mids = np.full(len(u), -1, np.int64)
        if under.any():
            mids[under] = net.count + np.arange(int(under.sum()))
            net.x, net.y = np.r_[net.x, x[w[under]]], np.r_[net.y, y[w[under]]]
            net.z = np.r_[net.z, seam["depth"](w[under])]
            net.warp = np.r_[net.warp, np.full(int(under.sum()), seam["warp"])]
            net.count += int(under.sum())
        one = ~under
        pa = np.r_[first_node[one], first_node[under], mids[under]]
        pb = np.r_[second_node[one], mids[under], second_node[under]]
        which = np.r_[np.flatnonzero(one), np.flatnonzero(under), np.flatnonzero(under)]
        values = dict(a=pa, b=pb, radius=radius[which], kind=kind[which], bed=join_bed[which], role=join_role[which], unit=np.full(len(pa), -1), before=np.full(len(pa), -1),
                      after=np.full(len(pa), -1), side=np.zeros(len(pa), np.int64), strand=np.full(len(pa), -1))
        new_links = {k: np.r_[q, np.asarray(values[k], q.dtype)] for k, q in new_links.items()}
        mended = np.r_[mended, np.full(len(pa), 2, np.int8)]
        stats["joins"].update(by_bed_of_the_branch={str(k): int((bu == k).sum()) for k in np.unique(bu)},
                              where=[[str(k), round(float(x[i]), 4), round(float(y[i]), 4), round(float(x[j]), 4), round(float(y[j]), 4)] for k, i, j in zip(what, u, v)][:40])
    net.links = new_links
    net.mended = mended
    # (stage "both", the judge's probe) what the bed of the nerve fibre layer reads when it is laid afterwards, and the flag of its own pieces
    extra = len(new_links["a"]) - int(keep.sum())
    net.left_on_no_way = np.r_[left[keep], np.zeros(extra, bool)]
    net.bed0_made = np.r_[made0[keep], np.zeros(extra, bool)]
    stats["bed0_in_the_graph"] = _bed0_record(n, a, b, role, tree_role, made0, stays, dead, seg, save_box, x, y, tree_nodes, t_type, artery, vein)
    return stats


def _bed0_record(n: int, a: np.ndarray, b: np.ndarray, role: np.ndarray, tree_role: int, made0: np.ndarray, stays: np.ndarray, dead: np.ndarray, seg: np.ndarray,
                 save_box: tuple[float, float, float, float] | None, x: np.ndarray, y: np.ndarray, tree_nodes: int, t_type: np.ndarray, artery: int, vein: int) -> dict[str, Any]:
    """(Stage "both", the judge's probe; a record, nothing is decided by it.) With the mended bed in the graph of the removal: how many of its pieces
    went (they can go only with bed0_in_graph "may_go"), and how many of those that stand are on no way once the removal has run, by the rule of the
    removal without a bound, on the graph of every piece that is left (``tree_of_blocks``)."""
    if not made0.any():
        return dict(pieces_of_the_mended_bed=0)
    left = ~dead
    other = role != tree_role
    tree = tree_of_blocks(n, a, b, other & left, tree_nodes, t_type, artery, vein, x, y)
    on_no_way = np.zeros(len(a), bool)
    on_no_way[tree["idx"]] = ~tree["alive"][tree["chain"]]
    width = np.zeros(len(a))
    width[tree["idx"]] = tree["across"][tree["chain"]]
    mine = made0 & left & on_no_way
    theirs = ~made0 & other & left & on_no_way
    out = dict(pieces_of_the_mended_bed=int(made0.sum()), mm=float(seg[made0].sum()), of_these_taken_out=dict(pieces=int((made0 & dead).sum()), mm=float(seg[made0 & dead].sum())),
               of_the_bed_on_no_way_after_the_removal=dict(pieces=int(mine.sum()), mm=float(seg[mine].sum()), widest_branch_mm=float(width[mine].max()) if mine.any() else 0.0),
               of_the_other_beds_on_no_way_after_the_removal=dict(pieces=int(theirs.sum()), mm=float(seg[theirs].sum()), widest_branch_mm=float(width[theirs].max()) if theirs.any() else 0.0))
    if save_box is not None:
        mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
        saved = (mx >= save_box[0]) & (mx <= save_box[2]) & (my >= save_box[1]) & (my <= save_box[3])
        out["of_the_bed_on_no_way_after_the_removal"]["in_what_is_saved"] = dict(pieces=int((mine & saved).sum()), mm=float(seg[mine & saved].sum()))
        out["of_the_other_beds_on_no_way_after_the_removal"]["in_what_is_saved"] = dict(pieces=int((theirs & saved).sum()), mm=float(seg[theirs & saved].sum()))
        out["of_these_taken_out"]["in_what_is_saved"] = dict(pieces=int((made0 & dead & saved).sum()), mm=float(seg[made0 & dead & saved].sum()))
    return out
