"""Round 2: vessels between junctions, their course, junctions and their angles, vessels that run
straight on through junctions. The judge's own code; it reads a network through netlib only.

Words
- junction: a node at which three or more segments meet, or a node of a drawn vessel at which a
  vessel that is not drawn hangs.
- vessel between junctions ("strand", as in round 1's wiring.py): a chain of segments that are not
  drawn through nodes at which exactly two segments meet. It is *whole* when both of its ends are
  junctions (not an end cut by the saved box, not a blind end).
- course of a strand: its length in space and en face, its chord (the straight line between its two
  ends), length over chord, the farthest point of the strand from the chord, and the sum of the
  turns between successive pieces (all en face).
- branch direction at a junction: from the junction to the point of the branch that lies REACH
  (15 um) along it, or to the end of the branch if it is shorter.
- straight on: two branches of one junction whose directions differ by STRAIGHT (150 degrees) or
  more. A junction of three is then a side branch joining a vessel that runs on; pairs are taken
  greedily from the widest angle.
- through vessel: strands joined into one where they run straight on through junctions: what the
  eye follows as one capillary. Its length, the number of junctions it passes and its length over
  the chord between its two ends say how long and how straight "a capillary" is, apart from how
  many side branches meet it.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

import netlib as nl
import wiring as wr

REACH = 0.015  # mm
STRAIGHT = 150.0  # degrees


class Incidence:
    """For every node its segments and the node at their other end (CSR)."""

    def __init__(self, net: nl.Net, seg_mask: np.ndarray | None = None) -> None:
        index = np.arange(net.n_segments) if seg_mask is None else np.flatnonzero(seg_mask)
        ends = np.concatenate([net.a[index], net.b[index]])
        other = np.concatenate([net.b[index], net.a[index]])
        segs = np.concatenate([index, index])
        order = np.argsort(ends, kind="stable")
        self.seg = segs[order]
        self.other = other[order]
        self.ptr = np.concatenate([[0], np.cumsum(np.bincount(ends, minlength=net.n_nodes))])

    def segs(self, node: int) -> np.ndarray:
        return self.seg[self.ptr[node] : self.ptr[node + 1]]

    def others(self, node: int) -> np.ndarray:
        return self.other[self.ptr[node] : self.ptr[node + 1]]


@dataclass
class Strands:
    """One row per vessel between junctions that is not drawn."""

    ids: np.ndarray  # number of the strand in wiring.strand
    len3: np.ndarray
    len2: np.ndarray
    pieces: np.ndarray
    end_a: np.ndarray  # node, -1 if none
    end_b: np.ndarray
    whole: np.ndarray  # both ends are junctions
    loop: np.ndarray  # both ends are the same node
    chord2: np.ndarray
    chord3: np.ndarray
    sag: np.ndarray  # farthest point from the chord, en face, mm
    turn: np.ndarray  # sum of the turns between successive pieces, degrees, en face
    lumen_um: np.ndarray  # length-weighted mean
    bed: np.ndarray  # label of most of its length
    role: np.ndarray
    kind: np.ndarray
    x: np.ndarray  # middle (length-weighted mean of the middles of its pieces)
    y: np.ndarray
    depth: np.ndarray
    row_of_segment: np.ndarray  # per segment of the network: row here, -1 for a drawn vessel


def _majority(strand: np.ndarray, label: np.ndarray, weight: np.ndarray, count: int, levels: int) -> np.ndarray:
    table = np.zeros((count, levels))
    np.add.at(table, (strand, label), weight)
    return table.argmax(axis=1)


def strand_table(net: nl.Net, w: wr.Wiring, inc: Incidence | None = None) -> Strands:
    other = ~net.tree
    seg = np.flatnonzero(other)
    raw = w.strand[seg]
    ids, row = np.unique(raw, return_inverse=True)
    count = len(ids)
    len3, len2 = net.length3[seg], net.length2[seg]
    s_len3 = np.bincount(row, len3, count)
    s_len2 = np.bincount(row, len2, count)
    pieces = np.bincount(row, minlength=count)
    ends = w.strand_ends[ids]
    end_a, end_b = ends[:, 0], ends[:, 1]
    degree = w.degree
    on_tree = w.tree_degree > 0

    def is_junction(node: np.ndarray) -> np.ndarray:
        ok = node >= 0
        safe = np.maximum(node, 0)
        return ok & ((degree[safe] >= 3) | on_tree[safe])

    whole = is_junction(end_a) & is_junction(end_b)
    loop = whole & (end_a == end_b)
    ax, ay, az = net.x[np.maximum(end_a, 0)], net.y[np.maximum(end_a, 0)], net.depth[np.maximum(end_a, 0)]
    bx, by, bz = net.x[np.maximum(end_b, 0)], net.y[np.maximum(end_b, 0)], net.depth[np.maximum(end_b, 0)]
    chord2 = np.hypot(bx - ax, by - ay)
    chord3 = np.sqrt(chord2**2 + (bz - az) ** 2)
    # farthest point from the chord, en face: over the nodes of the pieces of the strand
    sag = np.zeros(count)
    ok_chord = whole & (chord2 > 1e-9)
    ux = np.where(ok_chord, (bx - ax) / np.maximum(chord2, 1e-12), 0.0)
    uy = np.where(ok_chord, (by - ay) / np.maximum(chord2, 1e-12), 0.0)
    for node in (net.a[seg], net.b[seg]):
        d = np.abs((net.x[node] - ax[row]) * uy[row] - (net.y[node] - ay[row]) * ux[row])
        np.maximum.at(sag, row, np.where(ok_chord[row], d, 0.0))
    # turns at the inner nodes of a strand: nodes with two segments that are not on a drawn vessel
    inc = inc or Incidence(net)
    inner = np.flatnonzero((degree == 2) & ~on_tree)
    first = inc.ptr[inner]
    s1, s2 = inc.seg[first], inc.seg[first + 1]
    o1, o2 = inc.other[first], inc.other[first + 1]
    v1x, v1y = net.x[inner] - net.x[o1], net.y[inner] - net.y[o1]
    v2x, v2y = net.x[o2] - net.x[inner], net.y[o2] - net.y[inner]
    n1, n2 = np.hypot(v1x, v1y), np.hypot(v2x, v2y)
    flat = (n1 > 1e-7) & (n2 > 1e-7)
    angle = np.degrees(np.arctan2(np.abs(v1x * v2y - v1y * v2x), v1x * v2x + v1y * v2y))
    row_of_segment = np.full(net.n_segments, -1)
    row_of_segment[seg] = row
    turn = np.zeros(count)
    use = flat & (row_of_segment[s1] >= 0) & (row_of_segment[s1] == row_of_segment[s2])
    np.add.at(turn, row_of_segment[s1][use], angle[use])
    lumen = np.bincount(row, net.diameter_um[seg] * len3, count) / np.maximum(s_len3, 1e-12)
    mx, my = (net.x[net.a[seg]] + net.x[net.b[seg]]) / 2, (net.y[net.a[seg]] + net.y[net.b[seg]]) / 2
    mz = (net.depth[net.a[seg]] + net.depth[net.b[seg]]) / 2
    weight = np.maximum(len3, 1e-9)
    total = np.bincount(row, weight, count)
    return Strands(
        ids=ids,
        len3=s_len3,
        len2=s_len2,
        pieces=pieces,
        end_a=end_a,
        end_b=end_b,
        whole=whole,
        loop=loop,
        chord2=chord2,
        chord3=chord3,
        sag=sag,
        turn=turn,
        lumen_um=lumen,
        bed=_majority(row, net.bed[seg], weight, count, 5),
        role=_majority(row, np.clip(net.role[seg], 0, 15), weight, count, 16),
        kind=_majority(row, np.clip(net.kind[seg], 0, 3), weight, count, 4),
        x=np.bincount(row, mx * weight, count) / total,
        y=np.bincount(row, my * weight, count) / total,
        depth=np.bincount(row, mz * weight, count) / total,
        row_of_segment=row_of_segment,
    )


@dataclass
class Junctions:
    node: np.ndarray
    degree: np.ndarray
    on_tree: np.ndarray
    largest: np.ndarray  # widest angle between two branches, degrees (en face)
    smallest: np.ndarray
    straight_pairs: np.ndarray  # number of pairs of branches that run straight on
    partner: dict[tuple[int, int], int]  # (node, segment) -> segment that runs straight on from it
    # where a vessel that is not drawn leaves a drawn vessel: angle to the axis of the drawn vessel (0 to 90)
    leave_node: np.ndarray
    leave_angle: np.ndarray
    leave_lumen_um: np.ndarray  # of the drawn vessel there
    leave_kind: np.ndarray  # 1 artery, 2 vein


def _branch_direction(net: nl.Net, inc: Incidence, degree: np.ndarray, on_tree: np.ndarray, node: int, seg: int, other: int, reach: float) -> tuple[float, float]:
    """Unit vector en face from `node` along the branch that starts with `seg` towards `other`."""
    x0, y0 = net.x[node], net.y[node]
    walked = float(np.hypot(net.x[other] - x0, net.y[other] - y0))
    previous, here, via = node, other, seg
    while walked < reach and degree[here] == 2 and not on_tree[here]:
        segs = inc.segs(here)
        others = inc.others(here)
        k = 0 if segs[0] != via else 1
        nxt = int(others[k])
        walked += float(np.hypot(net.x[nxt] - net.x[here], net.y[nxt] - net.y[here]))
        previous, here, via = here, nxt, int(segs[k])
    dx, dy = net.x[here] - x0, net.y[here] - y0
    norm = float(np.hypot(dx, dy))
    if norm < 1e-9:
        return 0.0, 0.0
    return dx / norm, dy / norm


def junction_table(net: nl.Net, w: wr.Wiring, inc: Incidence | None = None, node_mask: np.ndarray | None = None, reach: float = REACH, straight: float = STRAIGHT) -> Junctions:
    """Angles at the junctions of vessels that are not drawn (nodes off the drawn vessels with three or
    more segments), and the angle at which a vessel leaves a drawn vessel."""
    inc = inc or Incidence(net)
    degree, on_tree = w.degree, w.tree_degree > 0
    chosen = (degree >= 3) & ~on_tree
    if node_mask is not None:
        chosen &= node_mask
    nodes = np.flatnonzero(chosen)
    largest = np.full(len(nodes), np.nan)
    smallest = np.full(len(nodes), np.nan)
    pairs_count = np.zeros(len(nodes), int)
    partner: dict[tuple[int, int], int] = {}
    for i, node in enumerate(nodes):
        segs, others = inc.segs(node), inc.others(node)
        d = np.array([_branch_direction(net, inc, degree, on_tree, int(node), int(s), int(o), reach) for s, o in zip(segs, others)])
        ok = np.hypot(d[:, 0], d[:, 1]) > 0.5
        if ok.sum() < 2:
            continue
        cosine = np.clip(d @ d.T, -1.0, 1.0)
        angle = np.degrees(np.arccos(cosine))
        iu, ju = np.triu_indices(len(segs), 1)
        valid = ok[iu] & ok[ju]
        if not valid.any():
            continue
        a = angle[iu, ju][valid]
        largest[i], smallest[i] = a.max(), a.min()
        order = np.argsort(-a)
        used: set[int] = set()
        for k in order:
            if a[k] < straight:
                break
            p, q = int(iu[valid][k]), int(ju[valid][k])
            if p in used or q in used:
                continue
            used.update((p, q))
            partner[(int(node), int(segs[p]))] = int(segs[q])
            partner[(int(node), int(segs[q]))] = int(segs[p])
            pairs_count[i] += 1
    # vessels that leave a drawn vessel
    attach = on_tree & (degree > w.tree_degree)
    if node_mask is not None:
        attach &= node_mask
    leave_node, leave_angle, leave_lumen, leave_kind = [], [], [], []
    for node in np.flatnonzero(attach):
        segs, others = inc.segs(node), inc.others(node)
        drawn = net.tree[segs]
        if not drawn.any():
            continue
        # axis of the drawn vessel at the node: mean direction of its pieces there, without a sense
        t = np.zeros(2)
        for s, o in zip(segs[drawn], others[drawn]):
            v = np.array([net.x[o] - net.x[node], net.y[o] - net.y[node]])
            n = np.hypot(*v)
            if n > 1e-9:
                v = v / n
                t += v if (t @ v) >= 0 else -v
        nt = np.hypot(*t)
        if nt < 1e-9:
            continue
        t = t / nt
        widest = segs[drawn][np.argmax(net.radius[segs[drawn]])]
        for s, o in zip(segs[~drawn], others[~drawn]):
            dx, dy = _branch_direction(net, inc, degree, on_tree, int(node), int(s), int(o), reach)
            if dx == 0.0 and dy == 0.0:
                continue  # it leaves straight down: no direction en face
            cosine = abs(dx * t[0] + dy * t[1])
            leave_node.append(int(node))
            leave_angle.append(float(np.degrees(np.arccos(min(1.0, cosine)))))
            leave_lumen.append(float(net.diameter_um[widest]))
            leave_kind.append(int(net.kind[widest]))
    return Junctions(
        node=nodes,
        degree=degree[nodes],
        on_tree=on_tree[nodes],
        largest=largest,
        smallest=smallest,
        straight_pairs=pairs_count,
        partner=partner,
        leave_node=np.array(leave_node, int),
        leave_angle=np.array(leave_angle, float),
        leave_lumen_um=np.array(leave_lumen, float),
        leave_kind=np.array(leave_kind, int),
    )


@dataclass
class Through:
    """One row per through vessel (strands joined where they run straight on)."""

    len3: np.ndarray
    strands: np.ndarray  # how many strands it is made of
    chord2: np.ndarray  # between its two ends, en face; NaN for a closed circuit
    closed: np.ndarray
    whole: np.ndarray  # every strand of it is whole
    bed: np.ndarray
    lumen_um: np.ndarray
    x: np.ndarray
    y: np.ndarray
    of_strand: np.ndarray  # per row of the strand table: row here


def through_vessels(net: nl.Net, st: Strands, jn: Junctions, inc: Incidence | None = None) -> Through:
    inc = inc or Incidence(net)
    count = len(st.ids)
    # the segment of each strand at each of its two ends
    seg_rows = st.row_of_segment
    end_seg = np.full((count, 2), -1)
    for column, end in enumerate((st.end_a, st.end_b)):
        for row in np.flatnonzero(end >= 0):
            node = int(end[row])
            mine = [int(s) for s in inc.segs(node) if seg_rows[s] == row]
            if not mine:
                continue
            # a loop has both of its end segments at the one node
            end_seg[row, column] = mine[0] if (column == 0 or len(mine) == 1) else mine[1]
    link: dict[tuple[int, int], tuple[int, int]] = {}  # (row, column) -> (row, column) across a junction
    lookup = {(int(end[row]), int(end_seg[row, column])): (int(row), column) for column, end in enumerate((st.end_a, st.end_b)) for row in np.flatnonzero((end >= 0) & (end_seg[:, column] >= 0))}
    for (node, seg), other_seg in jn.partner.items():
        here, there = lookup.get((node, seg)), lookup.get((node, other_seg))
        if here is not None and there is not None:
            link[here] = there
    of_strand = np.full(count, -1)
    rows: list[dict] = []
    for start in range(count):
        if of_strand[start] >= 0:
            continue
        # walk back from end 0 until the vessel ends, then forward to gather it
        row, column = start, 0
        seen = {start}
        closed = False
        while (row, column) in link:
            nxt_row, nxt_column = link[(row, column)]
            if nxt_row in seen:
                closed = True
                break
            seen.add(nxt_row)
            row, column = nxt_row, 1 - nxt_column
        first_row, first_column = row, column  # the free end of the vessel is (first_row, first_column)
        members = [first_row]
        row, column = first_row, 1 - first_column
        while (row, column) in link and not closed:
            nxt_row, nxt_column = link[(row, column)]
            if nxt_row in members:
                break
            members.append(nxt_row)
            row, column = nxt_row, 1 - nxt_column
        if closed:
            members = sorted(seen)
        last_row, last_column = row, column
        index = len(rows)
        of_strand[members] = index
        m = np.array(members)
        length = float(st.len3[m].sum())
        ends_a = (st.end_a, st.end_b)[first_column][first_row]
        ends_b = (st.end_a, st.end_b)[last_column][last_row]
        if closed or ends_a < 0 or ends_b < 0:
            chord = np.nan
        else:
            chord = float(np.hypot(net.x[ends_a] - net.x[ends_b], net.y[ends_a] - net.y[ends_b]))
        weight = np.maximum(st.len3[m], 1e-9)
        rows.append(
            dict(
                len3=length,
                strands=len(m),
                chord2=chord,
                closed=closed,
                whole=bool(st.whole[m].all()),
                bed=int(np.bincount(st.bed[m], weight, 5).argmax()),
                lumen=float(np.average(st.lumen_um[m], weights=weight)),
                x=float(np.average(st.x[m], weights=weight)),
                y=float(np.average(st.y[m], weights=weight)),
            )
        )
    get = lambda key, dtype: np.array([r[key] for r in rows], dtype)  # noqa: E731
    return Through(
        len3=get("len3", float),
        strands=get("strands", int),
        chord2=get("chord2", float),
        closed=get("closed", bool),
        whole=get("whole", bool),
        bed=get("bed", int),
        lumen_um=get("lumen", float),
        x=get("x", float),
        y=get("y", float),
        of_strand=of_strand,
    )


def stats(values: np.ndarray, weights: np.ndarray | None = None) -> dict:
    values = np.asarray(values, float)
    if weights is None:
        weights = np.ones(len(values))
    keep = np.isfinite(values) & (weights > 0)
    if not keep.any():
        return {"n": 0}
    return {"n": int(keep.sum())} | nl.weighted_stats(values[keep], np.asarray(weights, float)[keep])
