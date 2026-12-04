"""The judge's own count of what lies on no way (stage "dead", judge). No graph library, no code of the prototype.

The graph is that of the BUILT box as the build leaves it (``out["net"]`` after the removal and the ties of bare
tips), cut into the pieces that the tables are made of (``geometry``). The last peel of blind ends is done here as
``assemble.tables`` does it, so that what is counted is what a file can hold. A piece lies on a way when its link is
in the biconnected part of the graph that holds the edge between a source (joined to every node of a drawn artery
that a vessel hangs on) and a sink (the same for drawn veins): found by a search of my own (lowpoints, a stack of
edges, parallel edges told apart by their number), not by networkx.

A piece is counted for a region when its middle lies in it (as the tables are cut): the field proper, what is saved,
the built box. Lengths are in space along the course (the pieces of the file).
"""

from __future__ import annotations

from typing import Any

import numpy as np

TREE = 0
ARTERY, VEIN = 1, 2


def blocks_from(nn: int, a: np.ndarray, b: np.ndarray, start: int) -> np.ndarray:
    """The biconnected part of every edge (a, b) of a multigraph on the nodes 0 .. nn-1 that can be reached from the
    node ``start`` (-1 for an edge that cannot, and for an edge from a node to itself). A search of my own: depth
    first without recursion, low points, a stack of edges; two edges between the same two nodes are told apart by
    their numbers, so they close a ring of two."""
    total = len(a)
    ends = np.concatenate([a, b])
    other = np.concatenate([b, a])
    eid = np.concatenate([np.arange(total), np.arange(total)])
    order = np.argsort(ends, kind="stable")
    nbr = other[order].tolist()
    edge = eid[order].tolist()
    ptr = np.concatenate([[0], np.cumsum(np.bincount(ends, minlength=nn))]).tolist()
    disc = [-1] * nn
    low = [0] * nn
    comp = [-1] * total
    count = 0
    clock = 0
    disc[start] = low[start] = clock
    clock += 1
    stack = [(start, -1, ptr[start])]
    held: list[int] = []
    while stack:
        v, came, i = stack[-1]
        if i < ptr[v + 1]:
            stack[-1] = (v, came, i + 1)
            e = edge[i]
            if e == came:
                continue
            w = nbr[i]
            if disc[w] == -1:
                held.append(e)
                disc[w] = low[w] = clock
                clock += 1
                stack.append((w, e, ptr[w]))
            elif disc[w] < disc[v]:
                held.append(e)
                if disc[w] < low[v]:
                    low[v] = disc[w]
        else:
            stack.pop()
            if stack:
                u = stack[-1][0]
                if low[v] < low[u]:
                    low[u] = low[v]
                if low[v] >= disc[u]:
                    while True:
                        e = held.pop()
                        comp[e] = count
                        if e == came:
                            break
                    count += 1
    return np.asarray(comp, np.int64)


def live_block(n: int, ea: np.ndarray, eb: np.ndarray, src: np.ndarray, snk: np.ndarray) -> np.ndarray:
    """For the edges (ea, eb) of a multigraph on the nodes 0 .. n-1: whether each lies in the same biconnected part
    as the edge between a source joined to the nodes ``src`` and a sink joined to the nodes ``snk``."""
    m = len(ea)
    source, sink = n, n + 1
    a = np.concatenate([ea, np.full(len(src), source), np.full(len(snk), sink), [source]]).astype(np.int64)
    b = np.concatenate([eb, src, snk, [sink]]).astype(np.int64)
    comp = blocks_from(n + 2, a, b, source)
    return (comp[:m] == comp[-1]) & (comp[:m] >= 0)


def peel(n: int, a: np.ndarray, b: np.ndarray, tree: np.ndarray) -> np.ndarray:
    """What hangs on one node that is not of a drawn vessel goes, back to its junction (as assemble.tables)."""
    stay = np.ones(len(a), bool)
    of_tree = np.zeros(n, bool)
    of_tree[a[tree]] = True
    of_tree[b[tree]] = True
    while True:
        degree = np.bincount(np.r_[a[stay], b[stay]], minlength=n)
        loose = (degree == 1) & ~of_tree
        gone = stay & ~tree & (loose[a] | loose[b])
        if not gone.any():
            return stay
        stay &= ~gone


def _components(n: int, a: np.ndarray, b: np.ndarray, split: np.ndarray) -> np.ndarray:
    """Label of the connected part of every edge, where edges are joined at shared nodes that are not ``split``."""
    from scipy import sparse
    from scipy.sparse import csgraph

    m = len(a)
    if m == 0:
        return np.zeros(0, np.int64)
    # a node that splits is given a node of its own for every edge that touches it
    extra = n + np.arange(2 * m)
    ua = np.where(split[a], extra[:m], a)
    ub = np.where(split[b], extra[m:], b)
    size = n + 2 * m
    graph = sparse.coo_matrix((np.ones(m), (ua, ub)), shape=(size, size))
    _, label = csgraph.connected_components(graph, directed=False)
    return label[ua]


def count(out: dict[str, Any], geometry: dict[str, np.ndarray], n_saved_rows: int | None = None) -> dict[str, Any]:
    """The count on one build. ``out`` is what ``field.build`` returns, ``geometry`` what ``assemble.courses`` returns."""
    net = out["net"]
    links = net.links
    la, lb, role, bed, kind = links["a"], links["b"], links["role"], links["bed"], links["kind"]
    n = int(net.count)
    tree = role == TREE
    # the last peel, on the links (a link is a chain of pieces: the same links go)
    stay = peel(n, la, lb, tree)
    art = np.zeros(n, bool)
    vein = np.zeros(n, bool)
    art[la[tree & (kind == ARTERY)]] = True
    art[lb[tree & (kind == ARTERY)]] = True
    vein[la[tree & (kind == VEIN)]] = True
    vein[lb[tree & (kind == VEIN)]] = True
    use = np.flatnonzero(stay & ~tree)
    ua, ub = la[use], lb[use]
    touched = np.zeros(n, bool)
    touched[ua] = True
    touched[ub] = True
    alive_use = live_block(n, ua, ub, np.flatnonzero(touched & art), np.flatnonzero(touched & vein))
    alive = np.zeros(len(la), bool)
    alive[use] = alive_use
    dead = stay & ~tree & ~alive
    # pieces as the tables have them
    pa, pb, plink = geometry["a"], geometry["b"], geometry["link"]
    x, y = geometry["x"], geometry["y"]
    plen = geometry["piece_length"]
    mx, my = 0.5 * (x[pa] + x[pb]), 0.5 * (y[pa] + y[pb])
    sx0, sy0, sx1, sy1 = out["save_box"]
    cx, cy = out["centre"]
    half = out["side"] / 2
    saved = (mx >= sx0) & (mx <= sx1) & (my >= sy0) & (my <= sy1)
    field = (np.abs(mx - cx) <= half) & (np.abs(my - cy) <= half)
    p_stay = stay[plink]
    p_dead = dead[plink]
    p_tree = tree[plink]
    p_bed = bed[plink]
    result: dict[str, Any] = {
        "links_not_drawn_in_the_built_box": int((~tree).sum()),
        "links_taken_by_the_last_peel": int((~stay).sum()),
        "pieces_in_what_is_saved": int((p_stay & saved).sum()),
        "pieces_in_what_is_saved_equal_the_rows_of_the_file": None if n_saved_rows is None else bool(int((p_stay & saved).sum()) == int(n_saved_rows)),
    }
    for name, region in (("field_proper", field), ("what_is_saved", saved), ("built_box", np.ones(len(pa), bool))):
        sel = p_dead & region
        result[name] = {
            "pieces_not_drawn": int((p_stay & ~p_tree & region).sum()),
            "length_not_drawn_mm": float(plen[p_stay & ~p_tree & region].sum()),
            "pieces_on_no_way": int(sel.sum()),
            "links_on_no_way": int(len(np.unique(plink[sel]))),
            "mm_on_no_way": float(plen[sel].sum()),
            "by_bed_mm": {str(k): round(float(plen[sel & (p_bed == k)].sum()), 4) for k in range(5) if (sel & (p_bed == k)).any()},
        }
    # the dead parts: dead links joined at nodes that no live link and no drawn vessel touches
    d = np.flatnonzero(dead)
    live_touch = np.zeros(n, bool)
    live_touch[la[alive]] = True
    live_touch[lb[alive]] = True
    on_tree = art | vein
    parts = []
    if len(d):
        label = _components(n, la[d], lb[d], live_touch | on_tree)
        link_mm = np.bincount(plink, plen, minlength=len(la))
        link_mm_field = np.bincount(plink[field], plen[field], minlength=len(la))
        link_mm_saved = np.bincount(plink[saved], plen[saved], minlength=len(la))
        for lab in np.unique(label):
            mine = d[label == lab]
            nodes = np.unique(np.r_[la[mine], lb[mine]])
            xs, ys = net.x[nodes], net.y[nodes]
            hang_live = nodes[live_touch[nodes] & ~on_tree[nodes]]
            hang_art = nodes[art[nodes]]
            hang_vein = nodes[vein[nodes]]
            if len(hang_art) == 0 and len(hang_vein) == 0 and len(hang_live) == 0:
                hangs = "nothing (an island)"
            elif len(hang_live) + len(hang_art) + len(hang_vein) == 1:
                hangs = "one node of a live vessel" if len(hang_live) else ("one place of a drawn artery" if len(hang_art) else "one place of a drawn vein")
            elif len(hang_live) == 0 and len(hang_vein) == 0:
                hangs = f"{len(hang_art)} places of drawn arteries only"
            elif len(hang_live) == 0 and len(hang_art) == 0:
                hangs = f"{len(hang_vein)} places of drawn veins only"
            else:
                hangs = f"{len(hang_live)} live nodes, {len(hang_art)} artery places, {len(hang_vein)} vein places"
            parts.append(
                dict(
                    links=int(len(mine)),
                    box=[round(float(v), 4) for v in (xs.min(), ys.min(), xs.max(), ys.max())],
                    across_mm=round(float(np.hypot(xs.max() - xs.min(), ys.max() - ys.min())), 4),
                    mm=round(float(link_mm[mine].sum()), 4),
                    mm_in_the_field_proper=round(float(link_mm_field[mine].sum()), 4),
                    mm_in_what_is_saved=round(float(link_mm_saved[mine].sum()), 4),
                    by_bed_mm={str(k): round(float(link_mm[mine][bed[mine] == k].sum()), 4) for k in np.unique(bed[mine])},
                    hangs_on=hangs,
                )
            )
    parts.sort(key=lambda q: -q["mm_in_what_is_saved"])
    in_saved = [q for q in parts if q["mm_in_what_is_saved"] > 0]
    result["dead_parts_in_the_built_box"] = len(parts)
    result["dead_parts_with_a_piece_in_what_is_saved"] = in_saved[:40]
    result["widest_dead_part_in_the_built_box"] = max(parts, key=lambda q: q["across_mm"]) if parts else None
    # tips of drawn vessels with nothing at them (a drawn twig that ends and carries nothing on)
    tdeg = np.bincount(np.r_[la[tree], lb[tree]], minlength=n)
    odeg = np.bincount(np.r_[la[stay & ~tree], lb[stay & ~tree]], minlength=n)
    tips = np.flatnonzero((tdeg == 1) & (odeg == 0))
    # a tip at the edge of the built box is where the drawn table is cut, not an end
    bx0, by0, bx1, by1 = out["box"]
    edge = np.minimum.reduce([net.x[tips] - bx0, bx1 - net.x[tips], net.y[tips] - by0, by1 - net.y[tips]])
    tsaved = (net.x[tips] >= sx0) & (net.x[tips] <= sx1) & (net.y[tips] >= sy0) & (net.y[tips] <= sy1)
    tfield = (np.abs(net.x[tips] - cx) <= half) & (np.abs(net.y[tips] - cy) <= half)
    result["drawn_tips_with_nothing_at_them"] = {
        "built_box_more_than_0.1mm_inside": int((edge > 0.1).sum()),
        "what_is_saved": int(tsaved.sum()),
        "field_proper": int(tfield.sum()),
        "examples_xy_in_what_is_saved": [[round(float(net.x[t]), 4), round(float(net.y[t]), 4)] for t in tips[tsaved][:8]],
    }
    return result


def selftest() -> None:
    """A graph drawn by hand whose answer is known."""
    # nodes: 0 artery place, 1 vein place, 2..: bed nodes
    #   0 - 2 - 3 - 1   a way (three edges alive)
    #   3 - 4, 4 - 5, 5 - 4 (parallel): a stalk with a two-edge loop: dead
    #   2 - 6 - 7 - 2: a loop on node 2 through two nodes: dead
    #   8 - 9: an island: dead
    #   11 - 10 - 12 with 11 and 12 places of arteries at which nothing else hangs: a part between arteries only: dead
    #   2 - 13 - 3: a second way between 2 and 3: alive
    #   0 - 14 - 15 with 15 a second place of an artery: ALIVE by the rule (a way 15 - 14 - 0 - 2 - 3 - 1 passes the drawn node 0)
    ea = np.array([0, 2, 3, 3, 4, 4, 2, 6, 7, 8, 11, 10, 2, 13, 0, 14])
    eb = np.array([2, 3, 1, 4, 5, 5, 6, 7, 2, 9, 10, 12, 13, 3, 14, 15])
    want = np.array([1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1], bool)
    got = live_block(16, ea, eb, np.array([0, 11, 12, 15]), np.array([1]))
    assert (got == want).all(), (got, want)
    # a way that has to pass a drawn node in its middle: 0(A) - 2 - 1(V) - 3 - 14(V)
    ea = np.array([0, 2, 1, 3])
    eb = np.array([2, 1, 3, 4])
    got = live_block(5, ea, eb, np.array([0]), np.array([1, 4]))
    assert got.all(), got
    # two artery places joined by a strand, no vein: dead; with a vein place on a side twig: the twig and both arms alive
    got = live_block(3, np.array([0, 1]), np.array([1, 2]), np.array([0, 2]), np.array([], np.int64))
    assert not got.any()
    got = live_block(4, np.array([0, 1, 1]), np.array([1, 2, 3]), np.array([0, 2]), np.array([3]))
    assert got.all()
    print("own.selftest: passed")


if __name__ == "__main__":
    selftest()
