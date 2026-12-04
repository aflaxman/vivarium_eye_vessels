"""check_copy: counters of my own for rule A4 and for the same tissue. Nothing of the stage's or of an earlier judge's code is imported.

"On a way": a piece that is not drawn lies on a way without a repeated node from a drawn artery to a drawn vein. Two methods of my own:
 live_by_blocks: the vessels between junctions as edges, one more node joined to every arterial place, one to every venous place, an edge between
                 the two; alive = in the biconnected part of that edge (networkx on a graph that I build).
 live_by_solve:  the same graph as resistors with random conductances, arterial places at 1 and venous places at 0, one sparse solve; alive =
                 carries a current. No decomposition into blocks; a second opinion on the first."""
import numpy as np
from scipy.sparse import coo_matrix, csr_matrix
from scipy.sparse.csgraph import connected_components


def chain_graph(n, a, b, drawn_node):
    """Vessels between junctions: pieces joined through nodes that have exactly two pieces and are not drawn. Returns the chain of every piece,
    the number of chains, the degree of every node and the two end nodes of every chain (-1, -1 for a ring without a junction)."""
    m = len(a)
    deg = np.bincount(np.r_[a, b], minlength=n)
    through = (deg == 2) & ~drawn_node
    node = np.r_[a, b]
    piece = np.r_[np.arange(m), np.arange(m)]
    sel = through[node]
    order = np.argsort(node[sel], kind="stable")
    pp = piece[sel][order]
    k, label = connected_components(coo_matrix((np.ones(len(pp) // 2, np.int8), (pp[0::2], pp[1::2])), shape=(m, m)), directed=False)
    en, ec = node[~sel], np.r_[label, label][~sel]
    order = np.argsort(ec, kind="stable")
    en, ec = en[order], ec[order]
    cnt = np.bincount(ec, minlength=k)
    assert cnt.max(initial=0) <= 2, "a chain with more than two ends"
    start = np.r_[0, np.cumsum(cnt)[:-1]]
    e1, e2 = np.full(k, -1, np.int64), np.full(k, -1, np.int64)
    e1[cnt >= 1] = en[start[cnt >= 1]]
    e2[cnt == 2] = en[start[cnt == 2] + 1]
    return label, k, deg, e1, e2


def live_by_blocks(n, a, b, drawn_node, node_type, artery, vein):
    """alive per piece (bool), the chain of every piece, the degree of every node."""
    import networkx as nx

    label, k, deg, e1, e2 = chain_graph(n, a, b, drawn_node)
    plain = np.flatnonzero((e1 >= 0) & (e2 >= 0) & (e1 != e2))
    lo, hi = np.minimum(e1[plain], e2[plain]), np.maximum(e1[plain], e2[plain])
    graph = nx.Graph()
    graph.add_edges_from(zip(lo.tolist(), hi.tolist()))
    ends = np.unique(np.r_[lo, hi])
    on_tree = ends[drawn_node[ends]]
    source, sink = n, n + 1
    graph.add_edges_from((source, int(v)) for v in on_tree[node_type[on_tree] == artery])
    graph.add_edges_from((sink, int(v)) for v in on_tree[node_type[on_tree] == vein])
    graph.add_edge(source, sink)
    alive_pairs = set()
    for edges in nx.biconnected_component_edges(graph):
        edges = list(edges)
        if any((u == source and v == sink) or (u == sink and v == source) for u, v in edges):
            alive_pairs = {(u, v) if u < v else (v, u) for u, v in edges}
            break
    chain_alive = np.zeros(k, bool)
    chain_alive[plain] = np.fromiter(((u, v) in alive_pairs for u, v in zip(lo.tolist(), hi.tolist())), bool, len(plain))
    return chain_alive[label], label, deg


def live_by_solve(n, a, b, drawn_node, node_type, artery, vein, seed=7, tol=1e-9):
    """alive per piece (bool) by currents: every vessel between junctions is a resistor with a random conductance; one more node (at 1) is joined
    by a resistor to every arterial place and one more (at 0) to every venous place; the places themselves are unknowns, so a way may pass through a
    place, as it may in the rule of blocks. A vessel is alive when it carries a current. Also the smallest current that counts and the largest that
    does not (relative to the largest)."""
    from scipy.sparse.linalg import spsolve

    label, k, deg, e1, e2 = chain_graph(n, a, b, drawn_node)
    plain = np.flatnonzero((e1 >= 0) & (e2 >= 0) & (e1 != e2))
    u, v = e1[plain], e2[plain]
    rng = np.random.default_rng(seed)
    g = rng.uniform(0.5, 1.5, len(plain))
    nodes = np.unique(np.r_[u, v])
    places = nodes[drawn_node[nodes]]
    art, ven = places[node_type[places] == artery], places[node_type[places] == vein]
    source, sink = n, n + 1
    uu = np.r_[u, np.full(len(art), source), np.full(len(ven), sink)]
    vv = np.r_[v, art, ven]
    gg = np.r_[g, rng.uniform(0.5, 1.5, len(art) + len(ven))]
    fixed = np.zeros(n + 2, bool); fixed[[source, sink]] = True
    value = np.zeros(n + 2); value[source] = 1.0
    index = np.full(n + 2, -1, np.int64)
    index[nodes] = np.arange(len(nodes))
    # the parts that touch neither of the two added nodes are islands: no current, and they are left out of the system
    both = ~fixed[uu] & ~fixed[vv]
    parts, part = connected_components(coo_matrix((np.ones(int(both.sum()), np.int8), (index[uu[both]], index[vv[both]])), shape=(len(nodes), len(nodes))), directed=False)
    touched = np.zeros(parts, bool)
    sel = fixed[uu]
    touched[part[index[vv[sel]]]] = True
    ok = touched[part]
    index2 = np.full(n + 2, -1, np.int64)
    index2[nodes[ok]] = np.arange(int(ok.sum()))
    nu = int(ok.sum())
    rows, cols, vals = [], [], []
    rhs = np.zeros(nu)
    for p, q in ((uu, vv), (vv, uu)):
        ip, iq = index2[p], index2[q]
        sel = ip >= 0
        rows.append(ip[sel]); cols.append(ip[sel]); vals.append(gg[sel])
        inner = sel & (iq >= 0)
        rows.append(ip[inner]); cols.append(iq[inner]); vals.append(-gg[inner])
        outer = sel & fixed[q]
        np.add.at(rhs, ip[outer], gg[outer] * value[q[outer]])
    lap = csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(nu, nu))
    pot = spsolve(lap.tocsc(), rhs) if nu else np.zeros(0)
    pres = np.full(n + 2, np.nan)
    pres[nodes[ok]] = pot
    flow = g * (pres[u] - pres[v])
    flow = np.where(np.isfinite(flow), np.abs(flow), 0.0)
    top = float(flow.max()) if len(flow) else 1.0
    carries = flow > tol * top
    chain_alive = np.zeros(k, bool)
    chain_alive[plain] = carries
    rel = flow / max(top, 1e-300)
    return chain_alive[label], dict(least_current_that_counts=float(rel[carries].min()) if carries.any() else None, largest_that_does_not=float(rel[~carries].max()) if (~carries).any() else None,
                                    between_1e_12_and_1e_6=int(((rel > 1e-12) & (rel < 1e-6)).sum()), chains=int(len(plain)), unknowns=nu)


def in_box(x, y, box, pad=0.0):
    return (x >= box[0] - pad) & (x <= box[2] + pad) & (y >= box[1] - pad) & (y <= box[3] + pad)


def groups(n, a, b, sel):
    """Connected groups of the pieces ``sel`` (by shared nodes): the group of every selected piece, and the number of groups."""
    idx = np.flatnonzero(sel)
    if len(idx) == 0:
        return np.zeros(0, np.int64), 0
    parts, part = connected_components(coo_matrix((np.ones(len(idx), np.int8), (a[idx], b[idx])), shape=(n, n)), directed=False)
    used, inv = np.unique(part[a[idx]], return_inverse=True)
    return inv, len(used)
