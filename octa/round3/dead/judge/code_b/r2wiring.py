"""Round 2: wiring checks that need no flow.

- blind end: a node with one segment that is not an end cut by the edge of what is saved (the files
  hold field and margin; a vessel that runs out ends within CUT (25 um) of that edge). Counted in
  the field proper, for vessels that are not drawn and for the tips of drawn vessels apart.
- island: a connected part of the whole graph without a drawn vessel. Certain when it holds no cut
  end (a part that runs out of what is saved may be joined outside).
- not joined to both sides: a vessel that is not drawn and lies on no way from a drawn artery to a
  drawn vein that passes no node twice. Such a vessel carries no blood whatever the pressures are
  (a dead branch, or a loop that hangs on one node). Found exactly on the graph of vessels between
  junctions: a source is tied to every node of a drawn artery that a vessel hangs on, a sink to
  every such node of a drawn vein, source and sink to each other; a vessel lies on such a way if
  and only if it is in the same biconnected part as the tie between source and sink. Cut ends
  count as both an artery and a vein (the outside may be either), so what is reported is certain.
  Also given: the parts of the graph of vessels that are not drawn that touch only arteries, only
  veins or neither.
- crossing without a junction: two segments with no node in common whose centrelines cross en face.
  At one depth: the centres are nearer in depth than the sum of the two radii at the crossing, so
  the lumens run through each other. Given per pair of labels.
"""

from __future__ import annotations

import networkx as nx
import numpy as np
from scipy import sparse
from scipy.sparse import csgraph
from scipy.spatial import cKDTree

import netlib as nl
import r2graph as rg

CUT = 0.025  # mm


def _edge_distance(net: nl.Net, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Distance of points inside what is saved from its edge (negative outside), mm."""
    cx, cy = net.centre
    half = net.side / 2 + net.margin
    return np.minimum(half - np.abs(x - cx), half - np.abs(y - cy))


def ends_and_islands(net: nl.Net) -> dict:
    cx, cy = net.centre
    half = net.side / 2
    degree = net.degree()
    on_tree = np.zeros(net.n_nodes, bool)
    on_tree[net.a[net.tree]] = True
    on_tree[net.b[net.tree]] = True
    one = np.flatnonzero(degree == 1)
    to_edge = _edge_distance(net, net.x[one], net.y[one])
    cut = to_edge <= CUT
    in_field = (np.abs(net.x[one] - cx) <= half) & (np.abs(net.y[one] - cy) <= half)
    blind = ~cut
    seg_of = np.full(net.n_nodes, -1)
    seg_of[net.a] = np.arange(net.n_segments)
    seg_of[net.b] = np.arange(net.n_segments)
    s = seg_of[one]
    out: dict = {
        "nodes_with_one_segment": int(len(one)),
        "of_these_cut_by_the_edge_of_what_is_saved": int(cut.sum()),
        "blind_ends_of_vessels_not_drawn_in_what_is_saved": int((blind & ~on_tree[one]).sum()),
        "blind_ends_of_vessels_not_drawn_in_the_field_proper": int((blind & ~on_tree[one] & in_field).sum()),
        "tips_of_drawn_vessels_with_nothing_at_the_tip_in_the_field_proper": int((blind & on_tree[one] & in_field).sum()),
    }
    # drawn vessel beyond its last junction: from each such tip back to the first node with three segments
    inc = rg.Incidence(net)
    stubs = []
    for tip in one[blind & on_tree[one] & in_field]:
        here, via, length = int(tip), -1, 0.0
        for _ in range(2000):
            segs, others = inc.segs(here), inc.others(here)
            k = [i for i in range(len(segs)) if segs[i] != via]
            if len(k) != 1:
                break
            via = int(segs[k[0]])
            length += float(net.length3[via])
            here = int(others[k[0]])
            if degree[here] != 2:
                break
        stubs.append(length)
    out["drawn_vessel_beyond_its_last_junction_mm (sum over those tips)"] = float(np.sum(stubs)) if stubs else 0.0
    out["longest_such_stub_um"] = float(1000 * np.max(stubs)) if stubs else 0.0
    b = blind & ~on_tree[one] & in_field
    if b.any():
        out["blind_ends_by_bed"] = {nl.BEDS[k]: int((net.bed[s][b] == k).sum()) for k in range(5)}
        out["blind_ends_examples_xy_mm"] = np.column_stack([net.x[one][b], net.y[one][b]])[:8].round(4).tolist()
    # islands
    labels = nl.node_components(net)
    comp_of_seg = labels[net.a]
    count = labels.max() + 1
    has_tree = np.zeros(count, bool)
    has_tree[comp_of_seg[net.tree]] = True
    has_cut = np.zeros(count, bool)
    has_cut[labels[one[cut]]] = True
    used = np.zeros(count, bool)
    used[comp_of_seg] = True
    length = np.bincount(comp_of_seg, net.length3, count)
    mx, my = (net.x[net.a] + net.x[net.b]) / 2, (net.y[net.a] + net.y[net.b]) / 2
    seg_field = (np.abs(mx - cx) <= half) & (np.abs(my - cy) <= half)
    length_field = np.bincount(comp_of_seg[seg_field], net.length3[seg_field], count)
    island = used & ~has_tree
    out["connected_parts_of_the_whole_graph"] = int(used.sum())
    out["share_of_all_length_in_the_largest_part"] = float(length.max() / length.sum())
    out["islands (parts without a drawn vessel)"] = {
        "certain (no cut end)": int((island & ~has_cut).sum()),
        "length_mm_certain": float(length[island & ~has_cut].sum()),
        "length_mm_certain_in_the_field_proper": float(length_field[island & ~has_cut].sum()),
        "that_run_out_of_what_is_saved": int((island & has_cut).sum()),
        "length_mm_of_those_in_the_field_proper": float(length_field[island & has_cut].sum()),
    }
    # share of the length of each bed in its largest connected part (the bed's own segments only), field proper
    largest = {}
    for b_ in (1, 2, 3):
        mask = ~net.tree & (net.bed == b_) & seg_field
        if not mask.any():
            continue
        lab = nl.node_components(net, mask)
        sizes = np.bincount(lab[net.a[mask]], net.length3[mask])
        largest[nl.BEDS[b_]] = float(sizes.max() / sizes.sum())
    out["share_of_a_bed_in_its_largest_connected_part (the bed's own vessels, field proper)"] = largest
    return out


def both_sides(net: nl.Net, st: rg.Strands) -> dict:
    """Vessels that are not drawn and lie on no way from a drawn artery to a drawn vein."""
    cx, cy = net.centre
    half = net.side / 2
    n = net.n_nodes
    art = np.zeros(n, bool)
    vein = np.zeros(n, bool)
    m = net.tree & (net.kind == 1)
    art[net.a[m]] = True
    art[net.b[m]] = True
    m = net.tree & (net.kind == 2)
    vein[net.a[m]] = True
    vein[net.b[m]] = True
    degree = net.degree()
    cut = (degree == 1) & (_edge_distance(net, net.x, net.y) <= CUT)
    source, sink = n, n + 1
    graph = nx.Graph()
    rows = np.flatnonzero((st.end_a >= 0) & (st.end_b >= 0))
    loops = rows[st.end_a[rows] == st.end_b[rows]]
    plain = rows[st.end_a[rows] != st.end_b[rows]]
    graph.add_edges_from(zip(st.end_a[plain].tolist(), st.end_b[plain].tolist()))
    nodes = np.unique(np.concatenate([st.end_a[rows], st.end_b[rows]]))
    graph.add_edges_from((source, int(v)) for v in nodes[art[nodes] | cut[nodes]])
    graph.add_edges_from((sink, int(v)) for v in nodes[vein[nodes] | cut[nodes]])
    graph.add_edge(source, sink)
    alive_pairs: set[tuple[int, int]] = set()
    for component in nx.biconnected_component_edges(graph):
        component = list(component)
        if any((u == source and v == sink) or (u == sink and v == source) for u, v in component):
            for u, v in component:
                alive_pairs.add((u, v) if u < v else (v, u))
            break
    lo = np.minimum(st.end_a[plain], st.end_b[plain])
    hi = np.maximum(st.end_a[plain], st.end_b[plain])
    alive = np.array([(int(u), int(v)) in alive_pairs for u, v in zip(lo, hi)], bool)
    dead_rows = np.concatenate([plain[~alive], loops])
    in_field = (np.abs(st.x - cx) <= half) & (np.abs(st.y - cy) <= half)
    dead = np.zeros(len(st.ids), bool)
    dead[dead_rows] = True
    total = float(st.len3[in_field].sum())
    out: dict = {
        "vessels_between_junctions_in_the_field_proper": int(in_field.sum()),
        "on_no_way_from_an_artery_to_a_vein": int((dead & in_field).sum()),
        "their_length_mm": float(st.len3[dead & in_field].sum()),
        "share_of_the_length_not_drawn": float(st.len3[dead & in_field].sum() / max(total, 1e-12)),
        "of_these_loops_on_one_node": int((np.isin(np.arange(len(st.ids)), loops) & in_field).sum()),
        "by_bed_mm": {nl.BEDS[b]: float(st.len3[dead & in_field & (st.bed == b)].sum()) for b in range(5)},
        "longest_um": float(1000 * st.len3[dead & in_field].max()) if (dead & in_field).any() else 0.0,
    }
    if (dead & in_field).any():
        pick = np.flatnonzero(dead & in_field)
        order = pick[np.argsort(-st.len3[pick])][:6]
        out["examples_xy_mm_bed_um"] = [[round(float(st.x[i]), 4), round(float(st.y[i]), 4), int(st.bed[i]), round(float(1000 * st.len3[i]), 1)] for i in order]
    # parts of the graph of vessels that are not drawn, by what they touch
    other = ~net.tree
    lab = nl.node_components(net, other)
    comp = lab[net.a[other]]
    count = lab.max() + 1
    touches_art = np.zeros(count, bool)
    touches_vein = np.zeros(count, bool)
    runs_out = np.zeros(count, bool)
    touched = np.zeros(n, bool)
    touched[net.a[other]] = True
    touched[net.b[other]] = True
    touches_art[lab[touched & art]] = True
    touches_vein[lab[touched & vein]] = True
    runs_out[lab[touched & cut]] = True
    mx, my = (net.x[net.a[other]] + net.x[net.b[other]]) / 2, (net.y[net.a[other]] + net.y[net.b[other]]) / 2
    seg_field = (np.abs(mx - cx) <= half) & (np.abs(my - cy) <= half)
    length = np.bincount(comp[seg_field], net.length3[other][seg_field], count)
    used = np.zeros(count, bool)
    used[comp] = True
    classes = {
        "both an artery and a vein": touches_art & touches_vein,
        "arteries only, certain": touches_art & ~touches_vein & ~runs_out,
        "veins only, certain": ~touches_art & touches_vein & ~runs_out,
        "neither, certain": ~touches_art & ~touches_vein & ~runs_out,
        "one side or none, but runs out of what is saved": ~(touches_art & touches_vein) & runs_out,
    }
    out["parts_of_the_graph_of_vessels_not_drawn"] = {name: {"parts": int((mask & used).sum()), "length_mm_in_the_field_proper": float(length[mask & used].sum())} for name, mask in classes.items()}
    return out


def crossings_without_junction(net: nl.Net, piece: float = 0.012) -> dict:
    """Pairs of segments with no node in common that cross en face, in the field proper."""
    cx, cy = net.centre
    half = net.side / 2
    mx, my = (net.x[net.a] + net.x[net.b]) / 2, (net.y[net.a] + net.y[net.b]) / 2
    near = (np.abs(mx - cx) <= half + 0.05) & (np.abs(my - cy) <= half + 0.05)
    seg = np.flatnonzero(near & (net.length2 > 1e-7))
    # sub-pieces of at most `piece`, so that two pieces that cross have middles within `piece`
    count = np.maximum(1, np.ceil(net.length2[seg] / piece).astype(int))
    owner = np.repeat(seg, count)
    k = np.arange(count.sum()) - np.repeat(np.cumsum(count) - count, count)
    t0, t1 = k / np.repeat(count, count), (k + 1) / np.repeat(count, count)
    xa, ya, za = net.x[net.a[owner]], net.y[net.a[owner]], net.depth[net.a[owner]]
    dx, dy, dz = net.x[net.b[owner]] - xa, net.y[net.b[owner]] - ya, net.depth[net.b[owner]] - za
    p0 = np.column_stack([xa + t0 * dx, ya + t0 * dy, za + t0 * dz])
    p1 = np.column_stack([xa + t1 * dx, ya + t1 * dy, za + t1 * dz])
    mid = (p0[:, :2] + p1[:, :2]) / 2
    pairs = cKDTree(mid).query_pairs(piece * 1.0001, output_type="ndarray")
    i, j = pairs[:, 0], pairs[:, 1]
    si, sj = owner[i], owner[j]
    share = (net.a[si] == net.a[sj]) | (net.a[si] == net.b[sj]) | (net.b[si] == net.a[sj]) | (net.b[si] == net.b[sj]) | (si == sj)
    i, j, si, sj = i[~share], j[~share], si[~share], sj[~share]
    rx, ry = p1[i, 0] - p0[i, 0], p1[i, 1] - p0[i, 1]
    sx, sy = p1[j, 0] - p0[j, 0], p1[j, 1] - p0[j, 1]
    den = rx * sy - ry * sx
    qx, qy = p0[j, 0] - p0[i, 0], p0[j, 1] - p0[i, 1]
    with np.errstate(divide="ignore", invalid="ignore"):
        t = (qx * sy - qy * sx) / den
        u = (qx * ry - qy * rx) / den
    hit = (den != 0) & (t >= 0) & (t < 1) & (u >= 0) & (u < 1)
    i, j, si, sj, t, u = i[hit], j[hit], si[hit], sj[hit], t[hit], u[hit]
    px, py = p0[i, 0] + t * (p1[i, 0] - p0[i, 0]), p0[i, 1] + t * (p1[i, 1] - p0[i, 1])
    zi = p0[i, 2] + t * (p1[i, 2] - p0[i, 2])
    zj = p0[j, 2] + u * (p1[j, 2] - p0[j, 2])
    inside = (np.abs(px - cx) <= half) & (np.abs(py - cy) <= half)
    si, sj, zi, zj, px, py = si[inside], sj[inside], zi[inside], zj[inside], px[inside], py[inside]
    gap = np.abs(zi - zj) - net.radius[si] - net.radius[sj]
    one_depth = gap < 0
    area = net.side**2

    def cls(s: np.ndarray) -> np.ndarray:
        """0 to 3: vessel of that bed, not drawn; 4: between beds; 5: drawn artery; 6: drawn vein."""
        c = net.bed[s].copy()
        c[net.tree[s] & (net.kind[s] == 1)] = 5
        c[net.tree[s] & (net.kind[s] == 2)] = 6
        return c

    names = ["nerve fibre bed", "superficial bed", "intermediate bed", "deep bed", "vessel between beds", "drawn artery", "drawn vein"]
    ci, cj = cls(si), cls(sj)
    lo, hi = np.minimum(ci, cj), np.maximum(ci, cj)
    table = {}
    for p_ in range(7):
        for q_ in range(p_, 7):
            m = (lo == p_) & (hi == q_)
            if not m.any():
                continue
            table[f"{names[p_]} x {names[q_]}"] = {
                "cross_en_face_per_mm2": float(m.sum() / area),
                "at_one_depth_per_mm2": float((m & one_depth).sum() / area),
                "at_one_depth": int((m & one_depth).sum()),
                "depth_between_centres_um_median": float(1000 * np.median(np.abs(zi - zj)[m])),
            }
    not_drawn = (lo <= 4) & (hi <= 4)
    same_bed = (lo == hi) & (lo <= 3)
    out = {
        "pairs": table,
        "vessels_not_drawn_at_one_depth_per_mm2": float((not_drawn & one_depth).sum() / area),
        "same_bed_at_one_depth_per_mm2": float((same_bed & one_depth).sum() / area),
        "same_bed_at_one_depth": int((same_bed & one_depth).sum()),
        "same_bed_cross_en_face_per_mm2": float(same_bed.sum() / area),
        "not_drawn_against_drawn_at_one_depth_per_mm2": float(((lo <= 4) & (hi >= 5) & one_depth).sum() / area),
        "drawn_artery_against_drawn_vein": {"cross": int(((lo == 5) & (hi == 6)).sum()), "lumens_run_through_each_other": int(((lo == 5) & (hi == 6) & one_depth).sum())},
    }
    worst = np.flatnonzero(same_bed & one_depth)
    if len(worst):
        out["same_bed_examples_xy_mm_bed"] = [[round(float(px[q]), 4), round(float(py[q]), 4), int(lo[q])] for q in worst[:8]]
    return out


def lumens_side_by_side(net: nl.Net, st: rg.Strands, step: float = 0.004, excuse: float = 0.020) -> dict:
    """Length of vessel that is not drawn whose centreline lies, in space, nearer to the centreline of
    another vessel than the sum of the two radii: two lumens in one place along their course (what a
    picture shows as one thick line). Not counted: a vessel within `excuse` (20 um) of a junction that
    it shares with the other vessel, or of the node at which it hangs on the drawn vessel in question
    (vessels that meet must come together there). Per mm2 of the field proper, by what the other
    vessel is. Pieces of `step` (4 um)."""
    cx, cy = net.centre
    half = net.side / 2
    mx, my = (net.x[net.a] + net.x[net.b]) / 2, (net.y[net.a] + net.y[net.b]) / 2
    near = (np.abs(mx - cx) <= half + 0.05) & (np.abs(my - cy) <= half + 0.05)
    p = nl.pieces(net, near, step=step)
    pts = np.column_stack([p.x, p.y, p.depth])
    radius = net.radius[p.seg]
    drawn = net.tree[p.seg]
    row = st.row_of_segment[p.seg]
    reach = float(2 * np.quantile(radius[~drawn], 0.999)) if (~drawn).any() else 0.01
    tree = cKDTree(pts)
    # pairs among vessels that are not drawn
    cand = np.flatnonzero(~drawn)
    pairs = cKDTree(pts[cand]).query_pairs(reach, output_type="ndarray")
    i, j = cand[pairs[:, 0]], cand[pairs[:, 1]]
    d = np.linalg.norm(pts[i] - pts[j], axis=1)
    hit = (row[i] != row[j]) & (d < radius[i] + radius[j])
    i, j = i[hit], j[hit]
    ea, eb = st.end_a[row], st.end_b[row]

    def near_shared(u: np.ndarray, v: np.ndarray) -> np.ndarray:
        """Piece u lies within `excuse` of a junction that its vessel shares with the vessel of v."""
        out = np.zeros(len(u), bool)
        for end_u in (ea, eb):
            node = end_u[u]
            shared = (node >= 0) & ((node == ea[v]) | (node == eb[v]))
            safe = np.maximum(node, 0)
            dist = np.sqrt((p.x[u] - net.x[safe]) ** 2 + (p.y[u] - net.y[safe]) ** 2 + (p.depth[u] - net.depth[safe]) ** 2)
            out |= shared & (dist < excuse)
        return out

    flag_same = np.zeros(len(p.x), bool)
    flag_other = np.zeros(len(p.x), bool)
    for u, v in ((i, j), (j, i)):
        bad = ~near_shared(u, v)
        same_bed = net.bed[p.seg[u]] == net.bed[p.seg[v]]
        flag_same[u[bad & same_bed]] = True
        flag_other[u[bad & ~same_bed]] = True
    # against drawn vessels: every piece that is not drawn within the drawn radius plus its own
    flag_drawn = np.zeros(len(p.x), bool)
    d_idx = np.flatnonzero(drawn)
    if len(d_idx):
        on_tree = np.zeros(net.n_nodes, bool)
        on_tree[net.a[net.tree]] = True
        on_tree[net.b[net.tree]] = True
        big = float(radius[d_idx].max()) + reach / 2
        hits = cKDTree(pts[cand]).query_ball_tree(cKDTree(pts[d_idx]), big)
        u = np.repeat(cand, [len(h) for h in hits])
        v = d_idx[np.concatenate([np.asarray(h, int) for h in hits])] if len(u) else np.zeros(0, int)
        dist = np.linalg.norm(pts[u] - pts[v], axis=1)
        inside = dist < radius[u] + radius[v]
        u, v = u[inside], v[inside]
        excused = np.zeros(len(u), bool)
        for end_u in (ea, eb):
            node = end_u[u]
            safe = np.maximum(node, 0)
            hangs = (node >= 0) & on_tree[safe]
            to_node = np.sqrt((p.x[u] - net.x[safe]) ** 2 + (p.y[u] - net.y[safe]) ** 2 + (p.depth[u] - net.depth[safe]) ** 2)
            excused |= hangs & (to_node < excuse + radius[v])
        flag_drawn[u[~excused]] = True
    in_field = (np.abs(p.x - cx) <= half) & (np.abs(p.y - cy) <= half)
    area = net.side**2
    cap = ~drawn & in_field
    total = float(p.len3[cap].sum())
    out = {
        "with_a_vessel_of_the_same_bed_mm_per_mm2": float(p.len3[cap & flag_same].sum() / area),
        "with_a_vessel_of_another_label_mm_per_mm2": float(p.len3[cap & flag_other & ~flag_same].sum() / area),
        "with_a_drawn_vessel_mm_per_mm2": float(p.len3[cap & flag_drawn].sum() / area),
        "share_of_the_length_not_drawn (any of the three)": float(p.len3[cap & (flag_same | flag_other | flag_drawn)].sum() / max(total, 1e-12)),
        "same_bed_by_bed_mm_per_mm2": {nl.BEDS[b]: float(p.len3[cap & flag_same & (net.bed[p.seg] == b)].sum() / area) for b in range(4)},
        "with_a_drawn_vessel_by_its_lumen_mm_per_mm2": {},
    }
    return out
