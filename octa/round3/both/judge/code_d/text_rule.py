"""The amended step 11 of section 3.2 ("What lies on no way goes, by a rule with a bound"), written by the judge from
the amended TEXT (octa/round3/dead/build/spec_step11_amended.md) and from the specification's words for a junction
and a strand (3.1, step e: "A junction is a node with other than two pieces, or a held node; a strand is the chain
of pieces between two junctions"; step 11: "A node of a drawn vessel is a junction"). None of the prototype's code is
called, and no graph library: the blocks are found by the judge's own search (own.blocks_from).

The signature is the one of specification 9.2:

    dead_branches(n, a, b, may_go, stays, drawn_node, vtype, x, y, reach) -> (goes, record)

ONE PLACE WHERE THE TEXT CAN BE READ TWO WAYS, and both are built here (``free_end``):
- "edge": a node with one piece is "a node with other than two pieces", so a junction; a strand with a free end is
  then a strand "with two different junctions" and an edge of the graph. It is a block of one edge whose branch is
  itself, and it widens the box of the branch that it hangs on.
- "alone": the sentence the amendment added: "A strand that is a loop on one node, a ring without a junction, or a
  strand with a free end is a branch by itself, with the box of its own nodes", read as the two other kinds in that
  sentence are: such a strand is not an edge of the graph, and its nodes do not count for the box of anything else.
"""

from __future__ import annotations

from typing import Any

import numpy as np
from scipy import sparse
from scipy.sparse import csgraph

import own

ARTERY, VEIN = 1, 2


def dead_branches(n: int, a: np.ndarray, b: np.ndarray, may_go: np.ndarray, stays: np.ndarray, drawn_node: np.ndarray, vtype: np.ndarray,
                  x: np.ndarray, y: np.ndarray, reach: float, free_end: str = "edge") -> tuple[np.ndarray, dict[str, Any]]:
    in_graph = may_go | stays
    idx = np.flatnonzero(in_graph)
    pa, pb = a[idx], b[idx]
    m = len(idx)
    degree = np.bincount(np.r_[pa, pb], minlength=n)
    junction = (degree != 2) | drawn_node
    # strands: the chains of pieces between junctions (two pieces that meet at a node that is no junction are one strand)
    inc_node = np.r_[pa, pb]
    inc_piece = np.r_[np.arange(m), np.arange(m)]
    through = ~junction[inc_node]
    order = np.argsort(inc_node[through], kind="stable")
    pair = inc_piece[through][order]
    graph = sparse.coo_matrix((np.ones(len(pair) // 2), (pair[0::2], pair[1::2])), shape=(m, m))
    count, strand = csgraph.connected_components(graph, directed=False)
    # the junctions at the ends of every strand (none: a ring; the same twice: a loop on one node)
    at = junction[inc_node]
    s_of, node_of = strand[inc_piece[at]], inc_node[at]
    order = np.argsort(s_of, kind="stable")
    s_of, node_of = s_of[order], node_of[order]
    ends = np.bincount(s_of, minlength=count)
    if (ends > 2).any():
        raise ValueError("a strand with more than two ends")
    first = np.r_[True, s_of[1:] != s_of[:-1]] if len(s_of) else np.zeros(0, bool)
    end_a = np.full(count, -1, np.int64)
    end_b = np.full(count, -1, np.int64)
    end_a[s_of[first]] = node_of[first]
    end_b[s_of[~first]] = node_of[~first]
    # the box of every strand: the nodes of its pieces
    lo_x, hi_x, lo_y, hi_y = (np.full(count, v) for v in (np.inf, -np.inf, np.inf, -np.inf))
    for node in (pa, pb):
        np.minimum.at(lo_x, strand, x[node])
        np.maximum.at(hi_x, strand, x[node])
        np.minimum.at(lo_y, strand, y[node])
        np.maximum.at(hi_y, strand, y[node])
    is_edge = (ends == 2) & (end_a != end_b)
    if free_end == "alone":
        free = (degree == 1) & ~drawn_node
        is_edge &= ~(free[np.maximum(end_a, 0)] | free[np.maximum(end_b, 0)])
    elif free_end != "edge":
        raise ValueError(free_end)
    edges = np.flatnonzero(is_edge)
    ea, eb = end_a[edges], end_b[edges]
    k = len(edges)
    source, sink = n, n + 1
    touched = np.unique(np.r_[ea, eb])
    on_drawn = touched[drawn_node[touched]]
    arteries = on_drawn[vtype[on_drawn] == ARTERY]
    veins = on_drawn[vtype[on_drawn] == VEIN]
    ga = np.concatenate([ea, np.full(len(arteries), source), np.full(len(veins), sink), [source]]).astype(np.int64)
    gb = np.concatenate([eb, arteries, veins, [sink]]).astype(np.int64)
    block = own.blocks_from(n + 2, ga, gb, source)
    live = int(block[-1])
    reached = block >= 0
    blocks = int(block.max()) + 1
    # the box of every block: the nodes of its strands
    box = np.column_stack([np.full(blocks, np.inf), np.full(blocks, -np.inf), np.full(blocks, np.inf), np.full(blocks, -np.inf)])
    sel = np.flatnonzero(reached[:k])
    np.minimum.at(box[:, 0], block[sel], lo_x[edges[sel]])
    np.maximum.at(box[:, 1], block[sel], hi_x[edges[sel]])
    np.minimum.at(box[:, 2], block[sel], lo_y[edges[sel]])
    np.maximum.at(box[:, 3], block[sel], hi_y[edges[sel]])
    # the tree of blocks and cut nodes, seen from the live block: a block hangs on the block through which it is reached
    g_sel = np.flatnonzero(reached)
    pairs = np.unique(np.column_stack([np.r_[ga[g_sel], gb[g_sel]], np.r_[block[g_sel], block[g_sel]]]), axis=0)  # (node, block)
    by_node: dict[int, list[int]] = {}
    by_block: dict[int, list[int]] = {}
    for node, blk in pairs.tolist():
        by_node.setdefault(node, []).append(blk)
        by_block.setdefault(blk, []).append(node)
    parent = np.full(blocks, -2, np.int64)
    parent[live] = -1
    walk = [live]
    at_ = 0
    while at_ < len(walk):
        here = walk[at_]
        at_ += 1
        for node in by_block.get(here, ()):
            found = by_node[node]
            if len(found) > 1:
                for other in found:
                    if parent[other] == -2:
                        parent[other] = here
                        walk.append(other)
    branch = box.copy()
    for blk in reversed(walk):
        up = parent[blk]
        if up >= 0:
            branch[up, 0], branch[up, 1] = min(branch[up, 0], branch[blk, 0]), max(branch[up, 1], branch[blk, 1])
            branch[up, 2], branch[up, 3] = min(branch[up, 2], branch[blk, 2]), max(branch[up, 3], branch[blk, 3])
    with np.errstate(invalid="ignore"):
        across_block = np.hypot(branch[:, 1] - branch[:, 0], branch[:, 3] - branch[:, 2])
    across_block = np.where(np.isfinite(across_block), across_block, 0.0)
    # every strand: live, or how far across its branch is
    across = np.hypot(hi_x - lo_x, hi_y - lo_y)  # a branch by itself: the box of its own nodes
    alive = np.zeros(count, bool)
    in_tree = edges[sel]
    across[in_tree] = across_block[block[sel]]
    alive[in_tree] = block[sel] == live
    # islands: the edges that the live block does not reach; the branch of each is the whole island
    out = edges[~reached[:k]]
    if len(out):
        nodes = np.unique(np.r_[end_a[out], end_b[out]])
        local = np.searchsorted(nodes, np.r_[end_a[out], end_b[out]])
        graph = sparse.coo_matrix((np.ones(len(out)), (local[: len(out)], local[len(out):])), shape=(len(nodes), len(nodes)))
        parts, label = csgraph.connected_components(graph, directed=False)
        of = label[local[: len(out)]]
        ix0, ix1, iy0, iy1 = (np.full(parts, v) for v in (np.inf, -np.inf, np.inf, -np.inf))
        np.minimum.at(ix0, of, lo_x[out])
        np.maximum.at(ix1, of, hi_x[out])
        np.minimum.at(iy0, of, lo_y[out])
        np.maximum.at(iy1, of, hi_y[out])
        across[out] = np.hypot(ix1 - ix0, iy1 - iy0)[of]
    goes_strand = ~alive & (across <= reach)
    left_strand = ~alive & ~goes_strand
    goes = np.zeros(len(a), bool)
    goes[idx] = goes_strand[strand]
    goes &= may_go
    left = np.zeros(len(a), bool)
    left[idx] = left_strand[strand]
    left &= may_go
    seg = np.hypot(x[a] - x[b], y[a] - y[b])
    taken = np.unique(strand[goes[idx]])
    record = dict(strands=int(len(taken)), widest_branch_mm=float(across[taken].max()) if len(taken) else 0.0, left=left, left_length_mm=float(seg[left].sum()))
    return goes, record


def selftest() -> None:
    """The hand-made graphs of test 31 as amended (8.3): a net of 0.8 mm that hangs on one node goes whole; a net of
    1.2 mm that hangs on one node stays, less the parts of at most 1.0 mm that hang on it; and the old cases."""
    # nodes 0 (artery) and 1 (vein) are drawn; a way 0 - 2 - 3 - 1 and a second strand 2 - 4 - 3 (a loop between an artery and a vein)
    xs = [0.0, 1.0, 0.3, 0.7, 0.5]
    ys = [0.0, 0.0, 0.0, 0.0, 0.1]
    aa = [0, 2, 3, 2, 4]
    bb = [2, 3, 1, 4, 3]

    def add_net(at: int, x0: float, y0: float, size: float) -> list[int]:
        """A square mesh of 3 x 3 nodes of ``size`` across that hangs on node ``at`` by one piece."""
        first = len(xs)
        for j in range(3):
            for i in range(3):
                xs.append(x0 + i * size / 2)
                ys.append(y0 + j * size / 2)
        pieces = []
        for j in range(3):
            for i in range(3):
                q = first + 3 * j + i
                if i < 2:
                    aa.append(q), bb.append(q + 1), pieces.append(len(aa) - 1)
                if j < 2:
                    aa.append(q), bb.append(q + 3), pieces.append(len(aa) - 1)
        aa.append(at), bb.append(first), pieces.append(len(aa) - 1)
        return pieces

    side8 = 0.8 / np.sqrt(2.0) * 0.99  # a net whose box is just under 0.8 mm across, with its stalk
    net8 = add_net(2, 0.30, 0.02, side8)
    side12 = 1.2 / np.sqrt(2.0)
    net12 = add_net(3, 0.7, -0.05 - side12, side12)
    small = add_net(len(xs) - 1, xs[-1] + 0.01, ys[-1] + 0.01, 0.1)  # a small net on the far corner of the wide one
    x, y = np.array(xs), np.array(ys)
    a, b = np.array(aa), np.array(bb)
    n = len(x)
    drawn = np.zeros(n, bool)
    drawn[:2] = True
    vtype = np.zeros(n, np.int64)
    vtype[0], vtype[1] = ARTERY, VEIN
    may_go = np.ones(len(a), bool)
    stays = np.zeros(len(a), bool)
    for reading in ("edge", "alone"):
        goes, record = dead_branches(n, a, b, may_go, stays, drawn, vtype, x, y, 1.0, reading)
        assert not goes[:5].any(), "the loop between an artery and a vein stays"
        assert goes[net8].all(), "a net of 0.8 mm on one node goes whole"
        assert not goes[net12].any(), "a net of 1.2 mm on one node stays"
        assert record["left"][net12].all()
        assert goes[small].all(), "the part of at most 1.0 mm that hangs on it goes"
        old, _ = dead_branches(n, a, b, may_go, stays, drawn, vtype, x, y, 0.5, reading)
        assert not old[net8[:-1]].any(), "with 0.5 mm the net of 0.8 mm stays"
    print("text_rule.selftest: passed")


if __name__ == "__main__":
    selftest()
