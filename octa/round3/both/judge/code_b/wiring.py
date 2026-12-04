"""The judge's reading of how a network is wired, the same for every design.

Words
- drawn vessel: a piece of the node table (role 0), an artery (kind 1) or a vein (kind 2).
- connection: a vessel that is not drawn and leaves a node of a drawn vessel. It is followed to
  its first junction (a node at which more or fewer than two vessels meet).
- connecting vessel: a vessel between two junctions with a piece labelled bed 4, or whose pieces
  carry the labels of two different beds (the design 'growth' labels each half of a connecting
  vessel with the bed it touches). Its connecting pieces are those labelled 4 and, in a vessel of
  two labels, those in the middle 70 % of its step in depth; every other piece that is not drawn
  belongs to the bed of its label.
- pathway (An 2020: an arteriole or venule of the third order with what hangs on it): a part of
  a drawn tree thinner than a threshold (20 um; 15 and 24 um are also counted) that leaves a
  vessel of the threshold or more. It is counted at the place where it leaves.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy import sparse
from scipy.sparse import csgraph

import netlib as nl



@dataclass
class Wiring:
    degree: np.ndarray  # per node, all segments
    tree_degree: np.ndarray
    node_tree_kind: np.ndarray  # 0 not on a drawn vessel, 1 on an artery, 2 on a vein, 3 on both
    strand: np.ndarray  # per segment: vessel between junctions (drawn vessels and others apart)
    strand_ends: np.ndarray  # (n_strands, 2) nodes, -1 where a strand has no such end
    connector: np.ndarray  # per segment
    bed_eff: np.ndarray  # per segment: bed, 4 for every connecting piece
    strand_connects: np.ndarray  # per vessel between junctions: it connects two beds, or a bed and a drawn vessel


def read(net: nl.Net) -> Wiring:
    n = net.n_nodes
    degree = net.degree()
    tree = net.tree
    tree_degree = np.bincount(np.concatenate([net.a[tree], net.b[tree]]), minlength=n)
    kind_bits = np.zeros(n, int)
    for kind, bit in ((1, 1), (2, 2)):
        m = tree & (net.kind == kind)
        kind_bits[net.a[m]] |= bit
        kind_bits[net.b[m]] |= bit
    on_tree = tree_degree > 0
    # vessels between junctions; a node of a drawn vessel always ends a vessel that is not drawn
    strand = np.full(net.n_segments, -1)
    s_other = nl.strands(net, ~tree, break_nodes=on_tree | (degree != 2))
    strand[~tree] = s_other[~tree]
    offset = strand.max() + 1 if (~tree).any() else 0
    s_tree = nl.strands(net, tree, break_nodes=(degree != 2))
    strand[tree] = s_tree[tree] + offset
    count = strand.max() + 1
    is_end = on_tree | (degree != 2)
    # the (at most two) ends of every vessel: the end nodes of its first and last segment
    s_all = np.concatenate([strand[is_end[net.a]], strand[is_end[net.b]]])
    n_all = np.concatenate([net.a[is_end[net.a]], net.b[is_end[net.b]]])
    order = np.argsort(s_all, kind="stable")
    s_all, n_all = s_all[order], n_all[order]
    first = np.concatenate([[True], s_all[1:] != s_all[:-1]]) if len(s_all) else np.zeros(0, bool)
    rank = np.arange(len(s_all)) - np.maximum.accumulate(np.where(first, np.arange(len(s_all)), 0))
    ends = np.full((count, 2), -1)
    ok = rank < 2
    ends[s_all[ok], rank[ok]] = n_all[ok]
    # a vessel between two junctions whose pieces carry the labels of two beds connects them; of
    # such a vessel the pieces in the middle 70 % of its step in depth are the connecting part
    low = np.full(count, 9)
    high = np.full(count, -1)
    in_bed = ~tree & (net.bed <= 3)
    np.minimum.at(low, strand[in_bed], net.bed[in_bed])
    np.maximum.at(high, strand[in_bed], net.bed[in_bed])
    two_labels = (high > low) & (high >= 0)
    labelled = np.zeros(count, bool)
    labelled[strand[~tree & (net.bed == 4)]] = True
    strand_connects = two_labels | labelled
    both = (ends[:, 0] >= 0) & (ends[:, 1] >= 0)
    z0 = np.where(both, np.minimum(net.depth[ends[:, 0]], net.depth[ends[:, 1]]), 0.0)
    z1 = np.where(both, np.maximum(net.depth[ends[:, 0]], net.depth[ends[:, 1]]), 0.0)
    mid_depth = (net.depth[net.a] + net.depth[net.b]) / 2
    span = (z1 - z0)[strand]
    between = (mid_depth > z0[strand] + 0.15 * span) & (mid_depth < z1[strand] - 0.15 * span)
    connector = ~tree & ((net.bed == 4) | (two_labels[strand] & between))
    bed_eff = np.where(connector, 4, net.bed)
    return Wiring(degree=degree, tree_degree=tree_degree, node_tree_kind=kind_bits, strand=strand, strand_ends=ends, connector=connector, bed_eff=bed_eff, strand_connects=strand_connects)


def thin_subtrees(net: nl.Net, w: Wiring, kind: int, threshold_um: float) -> tuple[np.ndarray, np.ndarray]:
    """Per node: the number of the thin part of the drawn tree of that kind it lies on (-1 if
    none), and the nodes at which thin parts leave a vessel of the threshold or more (one entry
    per thin segment that leaves)."""
    tree = net.tree & (net.kind == kind)
    thin = tree & (net.diameter_um < threshold_um)
    thick = tree & ~thin
    n = net.n_nodes
    graph = sparse.coo_matrix((np.ones(thin.sum(), np.int8), (net.a[thin], net.b[thin])), shape=(n, n))
    labels = csgraph.connected_components(graph, directed=False)[1]
    on_thin = np.zeros(n, bool)
    on_thin[net.a[thin]] = True
    on_thin[net.b[thin]] = True
    part = np.where(on_thin, labels, -1)
    on_thick = np.zeros(n, bool)
    on_thick[net.a[thick]] = True
    on_thick[net.b[thick]] = True
    roots = np.concatenate([net.a[thin][on_thick[net.a[thin]]], net.b[thin][on_thick[net.b[thin]]]])
    return part, roots
