"""Stage "dead": the branches that the removal of the pattern sees, one by one.

``branches`` builds the same graph as ``wire._no_blood`` of the prototype (vessels between junctions, a source tied
to every junction on a drawn artery, a sink to every junction on a drawn vein, a tie between the two) and returns
the tree of blocks and cut nodes in a form that can be counted: for every vessel between junctions whether it is in
the live block, the width that the prototype's rule gives it (the diagonal of the box of the branch of its own
block), and the *top branch* it belongs to: a block that hangs directly on the live block, with everything that
hangs on it; or an island. For every top branch: what it hangs on.

Nothing here is part of the pattern; it only reads.
"""

from __future__ import annotations

from typing import Any

import networkx as nx
import numpy as np

import sprout as SP

HANGS = ("one node: a junction of a live vessel", "one node: a place on a drawn artery that live vessels leave too",
         "one node: a place on a drawn vein that live vessels enter too", "one place on a drawn artery (nothing live at it)",
         "one place on a drawn vein (nothing live at it)", "places on drawn arteries only", "places on drawn veins only", "nothing (an island)",
         "a loop on one node", "a ring without a junction")


def branches(n: int, a: np.ndarray, b: np.ndarray, use: np.ndarray, tree_nodes: int, t_type: np.ndarray, artery: int, vein: int,
             x: np.ndarray, y: np.ndarray) -> dict[str, Any]:
    """``use``: the links that make the graph (every link that is not drawn and is not left out)."""
    drawn_node = np.arange(n) < tree_nodes
    idx = np.flatnonzero(use)
    ea, eb = a[idx], b[idx]
    chain, count, _, end_a, end_b = SP.chains(n, ea, eb, drawn_node)
    seg = np.hypot(x[ea] - x[eb], y[ea] - y[eb])
    length = np.bincount(chain, seg, minlength=count)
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
    parent = np.full(m, -2, np.int64)
    via = np.full(m, -1, np.int64)  # the cut node through which a block hangs on its parent
    top = np.full(m, -1, np.int64)  # the top branch of a block (the number of the block that hangs on the live block)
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
    across = np.hypot(hi_x - lo_x, hi_y - lo_y)
    alive = np.zeros(count, bool)
    across[in_block] = across_block[chain_block[in_block]]
    alive[in_block] = chain_block[in_block] == root
    # ---- the top branch of every vessel between junctions: m + k for a loop or a ring that is a branch by itself, 2m + ... no: one numbering
    chain_top = np.full(count, -1, np.int64)
    chain_top[in_block] = np.where(island_of[chain_block[in_block]] >= 0, m + island_of[chain_block[in_block]], top[chain_block[in_block]])
    n_island = int(island_of.max()) + 1 if len(island) else 0
    lone = np.flatnonzero(chain_block < 0)  # loops on one node, rings without a junction
    # a loop on a node of a dead branch belongs to that branch for the count (the prototype's rule gives it its own width)
    node_top: dict[int, int] = {}
    for c in np.flatnonzero((chain_top >= 0) & ~alive):
        for u in (int(end_a[c]), int(end_b[c])):
            node_top.setdefault(u, int(chain_top[c]))
    live_node = np.zeros(n + 2, bool)
    live_c = np.flatnonzero(alive)
    live_node[end_a[live_c]] = True
    live_node[end_b[live_c]] = True
    next_top = m + n_island
    lone_kind: dict[int, str] = {}
    for c in lone:
        u = int(end_a[c])
        if u >= 0 and u in node_top and not live_node[u]:
            chain_top[c] = node_top[u]
        else:
            chain_top[c] = next_top
            lone_kind[next_top] = HANGS[8] if u >= 0 else HANGS[9]
            next_top += 1
    # ---- what every top branch hangs on
    hangs: dict[int, dict[str, Any]] = {}
    for k in np.flatnonzero(parent == root):
        u = int(via[k])
        if u == source or u == sink:
            places = [v for e in blocks[k] for v in e if v not in (source, sink) and (e[0] == u or e[1] == u)]
            which = (3 if len(places) == 1 else 5) + (0 if u == source else 1)
            hangs[int(k)] = dict(what=HANGS[which], nodes=[int(v) for v in places])
        elif u < tree_nodes:
            hangs[int(k)] = dict(what=HANGS[1 if t_type[u] == artery else 2], nodes=[u])
        else:
            hangs[int(k)] = dict(what=HANGS[0], nodes=[u])
    for part_no in range(n_island):
        hangs[m + part_no] = dict(what=HANGS[7], nodes=[])
    for k, what in lone_kind.items():
        c = int(np.flatnonzero(chain_top == k)[0])
        hangs[k] = dict(what=what, nodes=[int(end_a[c])] if end_a[c] >= 0 else [])
    return dict(idx=idx, chain=chain, count=count, end_a=end_a, end_b=end_b, length=length, alive=alive, across=across, chain_top=chain_top,
                hangs=hangs, lo_x=lo_x, hi_x=hi_x, lo_y=lo_y, hi_y=hi_y, seg=seg, tree_nodes=tree_nodes)


def table(br: dict[str, Any], a: np.ndarray, b: np.ndarray, bed: np.ndarray, x: np.ndarray, y: np.ndarray, reach: float,
          save_box: tuple[float, float, float, float], field_box: tuple[float, float, float, float], built_box: tuple[float, float, float, float],
          least: float = 0.0, may_go: np.ndarray | None = None) -> list[dict[str, Any]]:
    """One row per top branch that is at least ``least`` mm across: its width (the diagonal of the box of all its
    vessels), its vessels and length, by bed, what it hangs on, and what the rule with ``reach`` leaves standing of it
    (the vessels whose own branch is wider than the reach), in the built box, in what is saved and in the field proper."""
    idx, chain, count = br["idx"], br["chain"], br["count"]
    dead = ~br["alive"]
    tops = br["chain_top"]
    la, lb = a[idx], b[idx]
    mx, my = 0.5 * (x[la] + x[lb]), 0.5 * (y[la] + y[lb])
    seg = br["seg"]

    def inside(box):
        return (mx >= box[0]) & (mx <= box[2]) & (my >= box[1]) & (my <= box[3])

    saved, in_field = inside(save_box), inside(field_box)
    link_bed = bed[idx]
    ok = np.ones(len(idx), bool) if may_go is None else may_go[idx]  # the links that the rule may take out (the others are never counted as left)
    left_chain = dead & (br["across"] > reach) & (np.bincount(chain, ok, minlength=count) > 0)
    rows = []
    order = np.argsort(tops, kind="stable")
    keys, first = np.unique(tops[order], return_index=True)
    bounds = np.r_[first, len(order)]
    link_order = np.argsort(chain, kind="stable")
    link_first = np.searchsorted(chain[link_order], np.arange(count + 1))
    for k, key in enumerate(keys):
        if key < 0:
            continue
        chains = order[bounds[k] : bounds[k + 1]]
        x0, x1, y0, y1 = br["lo_x"][chains].min(), br["hi_x"][chains].max(), br["lo_y"][chains].min(), br["hi_y"][chains].max()
        width = float(np.hypot(x1 - x0, y1 - y0))
        if width < least:
            continue
        links = np.concatenate([link_order[link_first[c] : link_first[c + 1]] for c in chains])
        left_links = np.concatenate([link_order[link_first[c] : link_first[c + 1]] for c in chains[left_chain[chains]]]) if left_chain[chains].any() else np.zeros(0, np.int64)
        left_links = left_links[ok[left_links]]
        by_bed = {int(v): round(float(seg[links][link_bed[links] == v].sum()), 4) for v in np.unique(link_bed[links])}
        hang = br["hangs"].get(int(key), dict(what="?", nodes=[]))
        to_edge = float(min(x0 - built_box[0], built_box[2] - x1, y0 - built_box[1], built_box[3] - y1))
        rows.append(dict(
            top=int(key), width_mm=round(width, 4), box=[round(float(v), 4) for v in (x0, y0, x1, y1)], vessels=int(len(chains)), length_mm=round(float(br["length"][chains].sum()), 4),
            by_bed_mm=by_bed, hangs_on=hang["what"], places=len(hang["nodes"]),
            hangs_at=[[round(float(x[v]), 4), round(float(y[v]), 4)] for v in hang["nodes"][:12]],
            box_to_the_edge_of_the_built_box_mm=round(to_edge, 4),
            left_vessels=int(left_chain[chains].sum()), left_mm=round(float(seg[left_links].sum()), 4), left_pieces=int(len(left_links)),
            left_saved_vessels=int(sum(1 for c in chains[left_chain[chains]] if saved[link_order[link_first[c] : link_first[c + 1]]].any())),
            left_saved_mm=round(float(seg[left_links][saved[left_links]].sum()), 4), left_saved_pieces=int(saved[left_links].sum()),
            left_field_mm=round(float(seg[left_links][in_field[left_links]].sum()), 4), left_field_pieces=int(in_field[left_links].sum()),
            left_by_bed_mm={int(v): round(float(seg[left_links][link_bed[left_links] == v].sum()), 4) for v in np.unique(link_bed[left_links])} if len(left_links) else {},
            mm_saved=round(float(seg[links][saved[links]].sum()), 4), mm_field=round(float(seg[links][in_field[links]].sum()), 4),
        ))
    return rows


def decided(br: dict[str, Any], reach: float) -> tuple[np.ndarray, np.ndarray]:
    """Per link of the graph (``br['idx']``): goes, left standing, by the prototype's rule with ``reach``."""
    dead = ~br["alive"]
    goes = dead & (br["across"] <= reach)
    left = dead & ~goes
    return goes[br["chain"]], left[br["chain"]]
