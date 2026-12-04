"""Thinning the superficial bed of a network by whole vessels between junctions, so that no blind end is left.

    thin_superficial(net, target, seed)   a copy of the network whose superficial capillaries (bed 1, role
                                          "capillary") hold `target` mm per mm2 in the ring 0.5 to 1.4 mm from the
                                          fovea (length in three dimensions, as the pattern's 33 to 40 is counted)
    run.sh thin.py test                   the planted test (a lattice whose answer is known) -> out/test_thin.json

How: a "vessel between junctions" is a chain of pieces of the superficial bed that follow each other through
nodes with two pieces (counted over the WHOLE network, so that a feeding arteriole or a vessel to another bed
makes a junction). A chain may be taken out only if it ends at two different nodes that both hold three pieces
or more at that moment: both then keep two pieces at least, so neither becomes a blind end; where a node is
left with exactly two pieces its two vessels become one. Chains are taken in a random order, in passes; in one
pass a node gives up one chain at most; after a pass the chains are found again. Chains are taken from the whole
field with the same chance, until the ring's density has come down to the target. Chains that end at a tip, at
a node with a piece of another kind and nothing else, or on themselves (a loop) are never taken.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

RING_MM = (0.5, 1.4)


def chains(a: np.ndarray, b: np.ndarray, keep: np.ndarray, removable: np.ndarray, n_nodes: int) -> tuple:
    """Chains of kept removable pieces: (label per piece, -1 for pieces in no chain; degree of every node over the
    kept pieces; for every chain its two end nodes, -1 where it has none or more than two)."""
    idx = np.nonzero(keep)[0]
    degree = np.bincount(np.r_[a[idx], b[idx]], minlength=n_nodes)
    node = np.r_[a[idx], b[idx]]
    piece = np.r_[idx, idx]
    order = np.argsort(node, kind="stable")
    node_s, piece_s = node[order], piece[order]
    first = np.flatnonzero(np.r_[True, node_s[1:] != node_s[:-1]])
    two = first[degree[node_s[first]] == 2]
    s1, s2 = piece_s[two], piece_s[two + 1]
    both = removable[s1] & removable[s2]
    n = len(a)
    graph = coo_matrix((np.ones(int(both.sum()), dtype=np.int8), (s1[both], s2[both])), shape=(n, n))
    _, raw = connected_components(graph, directed=False)
    rem = idx[removable[idx]]
    label = np.full(n, -1, dtype=np.int64)
    uniq, inverse = np.unique(raw[rem], return_inverse=True)
    label[rem] = inverse
    count = len(uniq)
    # end nodes: the nodes that the pieces of a chain touch once
    pair_chain = np.r_[inverse, inverse]
    pair_node = np.r_[a[rem], b[rem]]
    code = pair_chain.astype(np.int64) * n_nodes + pair_node
    u, c = np.unique(code, return_counts=True)
    once = u[c == 1]
    ch, nd = once // n_nodes, once % n_nodes
    ends = np.full((count, 2), -1, dtype=np.int64)
    per_chain = np.bincount(ch, minlength=count)
    order = np.argsort(ch, kind="stable")
    ch_s, nd_s = ch[order], nd[order]
    start = np.searchsorted(ch_s, np.arange(count))
    good = per_chain == 2
    ends[good, 0] = nd_s[start[good]]
    ends[good, 1] = nd_s[start[good] + 1]
    return label, degree, ends


def thin_graph(a: np.ndarray, b: np.ndarray, removable: np.ndarray, weight: np.ndarray, counted: np.ndarray, target_sum: float, n_nodes: int, seed: int, passes: int = 60) -> tuple[np.ndarray, dict]:
    """`keep` per piece after whole chains were taken until the weight of the kept removable pieces that are
    `counted` is at most `target_sum`. Returns keep and what was done."""
    rng = np.random.default_rng([20261204, int(seed)])
    keep = np.ones(len(a), dtype=bool)
    now = float(weight[removable & counted].sum())
    start = now
    tips_before = np.flatnonzero(np.bincount(np.r_[a, b], minlength=n_nodes) == 1)
    taken = 0
    for _ in range(passes):
        if now <= target_sum:
            break
        label, degree, ends = chains(a, b, keep, removable, n_nodes)
        count = len(ends)
        if count == 0:
            break
        ok = (ends[:, 0] >= 0) & (ends[:, 0] != ends[:, 1])
        ok[ok] &= (degree[ends[ok, 0]] >= 3) & (degree[ends[ok, 1]] >= 3)
        in_chain = label >= 0
        chain_counted = np.bincount(label[in_chain], weights=(weight * counted)[in_chain], minlength=count)
        used = np.zeros(n_nodes, dtype=bool)
        gone = np.zeros(count, dtype=bool)
        any_taken = False
        for k in rng.permutation(np.flatnonzero(ok)):
            e0, e1 = ends[k]
            if used[e0] or used[e1]:
                continue
            used[e0] = used[e1] = True
            gone[k] = True
            any_taken = True
            taken += 1
            now -= chain_counted[k]
            if now <= target_sum:
                break
        if not any_taken:
            break
        keep[in_chain] &= ~gone[label[in_chain]]
    degree = np.bincount(np.r_[a[keep], b[keep]], minlength=n_nodes)
    tips_after = np.flatnonzero(degree == 1)
    info = {"counted_before": start, "counted_after": float(weight[removable & counted & keep].sum()), "target": float(target_sum), "chains_taken": int(taken), "pieces_taken": int((~keep).sum()),
            "tips_before": int(len(tips_before)), "tips_after": int(len(tips_after)), "new_blind_ends": int(len(np.setdiff1d(tips_after, tips_before)))}  # fmt: skip
    return keep, info


def bed_lengths(net, R) -> dict:
    """Per piece: projected and three-dimensional length (mm), distance of its middle from the fovea (mm)."""
    seg, nodes = net.segments, net.nodes
    a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
    x, y, z = nodes["x"].to_numpy(float), nodes["y"].to_numpy(float), nodes["depth"].to_numpy(float)
    centre = net.meta["anat"]["fovea"]
    flat = np.hypot(x[a] - x[b], y[a] - y[b])
    return {"a": a, "b": b, "flat": flat, "full": np.sqrt(flat**2 + (z[a] - z[b]) ** 2), "mx": 0.5 * (x[a] + x[b]), "my": 0.5 * (y[a] + y[b]), "r": np.hypot(0.5 * (x[a] + x[b]) - centre[0], 0.5 * (y[a] + y[b]) - centre[1])}


def superficial_capillaries(net) -> np.ndarray:
    roles = net.meta["roles"]
    return (net.segments["bed"].to_numpy() == 1) & (net.segments["role"].to_numpy() == roles.index("capillary")) & (net.segments["kind"].to_numpy() == 3)


def thin_superficial(net, target_mm_per_mm2: float, seed: int, R) -> tuple:
    """(copy of the network, record). The target is the three-dimensional length of the superficial capillaries
    per mm2 in the ring 0.5 to 1.4 mm from the fovea."""
    g = bed_lengths(net, R)
    removable = superficial_capillaries(net)
    ring = (g["r"] >= RING_MM[0]) & (g["r"] <= RING_MM[1])
    area = np.pi * (RING_MM[1] ** 2 - RING_MM[0] ** 2)
    keep, info = thin_graph(g["a"], g["b"], removable, g["full"], ring, target_mm_per_mm2 * area, len(net.nodes), seed)
    info = {**info, "ring_mm_per_mm2_before_3d": info["counted_before"] / area, "ring_mm_per_mm2_after_3d": info["counted_after"] / area,
            "ring_mm_per_mm2_before_flat": float(g["flat"][removable & ring].sum() / area), "ring_mm_per_mm2_after_flat": float(g["flat"][removable & ring & keep].sum() / area)}  # fmt: skip
    copy = R.Network(net.nodes, net.segments[keep].reset_index(drop=True), net.meta, net.layers, net.prefix, net.coded)
    R.check_network(copy)
    return copy, info


def test() -> dict:
    """Planted: a square lattice of 40 x 40 junctions whose every edge is three pieces long, with twigs of one
    piece of another kind on a tenth of the junctions and 30 blind tips. Asked: half the length. Known: the
    length that must remain, no new blind end, only whole edges gone (no node with one piece that had more)."""
    rng = np.random.default_rng(5)
    side, sub = 40, 3
    node_id = {}
    pieces, removable = [], []

    def node(key):
        return node_id.setdefault(key, len(node_id))

    for i in range(side):
        for j in range(side):
            for di, dj in ((1, 0), (0, 1)):
                if i + di < side and j + dj < side:
                    chain = [node(("j", i, j))] + [node(("m", i, j, di, dj, s)) for s in range(sub - 1)] + [node(("j", i + di, j + dj))]
                    for p, q in zip(chain[:-1], chain[1:]):
                        pieces.append((p, q)), removable.append(True)
    for i in range(side):
        for j in range(side):
            u = rng.random()
            if u < 0.1:
                pieces.append((node(("j", i, j)), node(("twig", i, j)))), removable.append(False)  # a piece of another kind
            elif u < 0.12:
                pieces.append((node(("j", i, j)), node(("tip", i, j)))), removable.append(True)  # a blind capillary tip
    a, b = np.array(pieces).T
    removable = np.array(removable)
    weight = np.ones(len(a))
    out = {}
    for share in (0.85, 0.7, 0.5):
        target = share * weight[removable].sum()
        keep, info = thin_graph(a, b, removable, weight, np.ones(len(a), dtype=bool), target, len(node_id), seed=3)
        degree0 = np.bincount(np.r_[a, b], minlength=len(node_id))
        degree1 = np.bincount(np.r_[a[keep], b[keep]], minlength=len(node_id))
        broken = int(((degree1 == 1) & (degree0 != 1)).sum())
        # whole edges only: of the three pieces of a lattice edge either all or none are kept
        lattice = removable.copy()
        lattice[np.nonzero(removable)[0][3 * (2 * side * (side - 1)) :]] = False
        triples = keep[lattice].reshape(-1, sub)
        partial = int(((triples.sum(axis=1) > 0) & (triples.sum(axis=1) < sub)).sum())
        left = float(weight[removable & keep].sum())
        out[f"share {share}"] = {"asked": target, "left": left, "over_by_pieces": left - target, "new_blind_ends": broken, "edges_cut_in_part": partial, "nonremovable_taken": int((~keep & ~removable).sum()), **info,
                                  "passed": bool(broken == 0 and partial == 0 and (~keep & ~removable).sum() == 0 and -40.0 <= left - target <= 1e-9)}  # fmt: skip
    return out


if __name__ == "__main__":
    if sys.argv[1] == "test":
        result = test()
        out = Path(__file__).resolve().parent.parent / "out" / "test_thin.json"
        out.write_text(json.dumps(result, indent=1) + "\n")
        for k, v in result.items():
            print(k, {x: v[x] for x in ("asked", "left", "new_blind_ends", "edges_cut_in_part", "nonremovable_taken", "chains_taken", "passed")})
