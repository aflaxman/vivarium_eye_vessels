"""Blood as a directed graph: every segment with a solved, non-zero flow points from its
upstream to its downstream node. Tools to order the nodes along the flow and to follow blood
through the network by mixing at nodes (what share of the blood at a place has passed a vessel
of some class; how far it has come since it left a vessel of some class).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

import netlib as nl


@dataclass
class Directed:
    seg: np.ndarray  # index of the segment of each edge
    tail: np.ndarray
    head: np.ndarray
    q: np.ndarray  # mm^3/s, positive
    levels: list[np.ndarray]  # nodes in an order along the flow, level by level
    in_cycle: np.ndarray  # nodes that no order reaches: they lie on, or behind, a closed circuit of flow
    in_start: np.ndarray  # per node: first edge (in `by_head`) that arrives at it
    in_count: np.ndarray
    by_head: np.ndarray  # edges sorted by head


def direct(net: nl.Net, seg_mask: np.ndarray | None = None) -> Directed:
    use = np.isfinite(net.flow) & (net.flow != 0)
    if seg_mask is not None:
        use &= seg_mask
    seg = np.flatnonzero(use)
    forward = net.flow[seg] > 0
    tail = np.where(forward, net.a[seg], net.b[seg])
    head = np.where(forward, net.b[seg], net.a[seg])
    q = np.abs(net.flow[seg])
    n = net.n_nodes
    in_count = np.bincount(head, minlength=n)
    out_count = np.bincount(tail, minlength=n)
    by_head = np.argsort(head, kind="stable")
    in_start = np.concatenate([[0], np.cumsum(in_count)])[:-1]
    by_tail = np.argsort(tail, kind="stable")
    out_start = np.concatenate([[0], np.cumsum(out_count)])[:-1]
    remaining = in_count.copy()
    touched = (in_count + out_count) > 0
    frontier = np.flatnonzero(touched & (remaining == 0))
    done = np.zeros(n, bool)
    levels = []
    while len(frontier):
        levels.append(frontier)
        done[frontier] = True
        counts = out_count[frontier]
        if counts.sum() == 0:
            break
        starts = np.repeat(out_start[frontier], counts)
        offsets = np.arange(counts.sum()) - np.repeat(np.cumsum(counts) - counts, counts)
        edges = by_tail[starts + offsets]
        heads = head[edges]
        np.subtract.at(remaining, heads, 1)
        candidates = np.unique(heads)
        frontier = candidates[(remaining[candidates] == 0) & ~done[candidates]]
    return Directed(seg=seg, tail=tail, head=head, q=q, levels=levels, in_cycle=np.flatnonzero(touched & ~done), in_start=in_start, in_count=in_count, by_head=by_head)


def propagate(
    net: nl.Net,
    d: Directed,
    add: np.ndarray,
    keep: np.ndarray,
    start: np.ndarray | float = 0.0,
    inject_q: np.ndarray | None = None,
    inject_value: np.ndarray | float = 0.0,
) -> np.ndarray:
    """Value at every node by mixing along the flow.

    The blood that arrives through edge e carries add[e] + keep[e] * value(tail of e). Blood that
    enters the graph at a node from outside (inject_q per node, mm^3/s: what leaves the node
    beyond what arrives) carries inject_value. The value of a node is the flow-weighted mean of
    all of these; a node at which nothing arrives and nothing enters has `start`.
    """
    n = net.n_nodes
    value = np.broadcast_to(np.asarray(start, float), (n,)).copy()
    inject = np.zeros(n) if inject_q is None else np.asarray(inject_q, float)
    carried_in = np.broadcast_to(np.asarray(inject_value, float), (n,))
    for nodes in d.levels:
        counts = d.in_count[nodes]
        lone = nodes[(counts == 0) & (inject[nodes] > 0)]
        value[lone] = carried_in[lone]
        has = counts > 0
        if not has.any():
            continue
        nodes, counts = nodes[has], counts[has]
        starts = np.repeat(d.in_start[nodes], counts)
        offsets = np.arange(counts.sum()) - np.repeat(np.cumsum(counts) - counts, counts)
        edges = d.by_head[starts + offsets]
        carried = add[edges] + keep[edges] * value[d.tail[edges]]
        weight = d.q[edges]
        owner = np.repeat(np.arange(len(nodes)), counts)
        total = np.bincount(owner, weights=weight, minlength=len(nodes)) + inject[nodes]
        value[nodes] = (np.bincount(owner, weights=weight * carried, minlength=len(nodes)) + inject[nodes] * carried_in[nodes]) / total
    return value


def passed(net: nl.Net, d: Directed, through_segment: np.ndarray, reset_segment: np.ndarray | None = None, inject_q: np.ndarray | None = None) -> np.ndarray:
    """Per node: the share of its blood that has run through a segment of the class since it last
    ran through a segment of the reset class (never, if none is given). Blood that enters the
    graph from outside has run through nothing."""
    add = through_segment[d.seg].astype(float)
    keep = 1.0 - add
    if reset_segment is not None:
        keep = np.where(reset_segment[d.seg], 0.0, keep)
    return propagate(net, d, add, keep, inject_q=inject_q)


def net_entry(net: nl.Net, d: Directed) -> np.ndarray:
    """Per node: the blood that enters the graph there from outside (what leaves the node along
    the edges beyond what arrives along them), mm^3/s; 0 where more arrives than leaves."""
    n = net.n_nodes
    return np.maximum(np.bincount(d.tail, weights=d.q, minlength=n) - np.bincount(d.head, weights=d.q, minlength=n), 0.0)


def edge_value(d: Directed, node_value: np.ndarray, add: np.ndarray, keep: np.ndarray) -> np.ndarray:
    """What the blood carries at the downstream end of each edge."""
    return add + keep * node_value[d.tail]
