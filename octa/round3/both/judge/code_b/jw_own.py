"""A count of my own of vessels on no way, blind ends and islands, from the raw tables of a network.

    python jw_own.py NAME PREFIX OUT.json

Second judge of the mended bed (round 3, nfl2). It uses no code of judge B and none of the builder: the tables are read
with the interchange kit, the graph is the graph of PIECES (not of vessels between junctions), and the rule is worked with
networkx on that graph.

Definitions (mine):
- drawn piece: role 0. Everything else is "not drawn" (capillaries of the four beds, vessels between beds, links, ties).
- cut end: a node with one piece that lies within CUT of the edge of what is saved (field and margin) or beyond it.
- blind end: a node with one piece, that piece not drawn, which is no cut end.
- bare tip: a node with one piece, that piece drawn, which is no cut end.
- island: a connected part of the whole graph that holds no drawn piece. Certain when it holds no cut end.
- on no way: a piece that is not drawn and lies on no way without a repeated node from a node of a drawn artery to a node
  of a drawn vein. Worked as: all nodes of drawn arteries are one node S, all nodes of drawn veins one node T; a piece lies
  on such a way if and only if it is in the biconnected part of the graph that holds the tie S-T.
  The rule of the round lets a way pass a node of a drawn vessel (a capillary from one node of a drawn artery to another
  such node, from which a second capillary goes on to a vein, lies on a way): every node of a drawn artery is tied to S and
  every node of a drawn vein to T, as judge B's row has it. A third count is given beside it, "when a way may not pass a
  node of a drawn vessel": all nodes of drawn arteries ARE S and all nodes of drawn veins ARE T, so that a vessel which
  joins two nodes of drawn arteries (or of drawn veins) and nothing else is on no way. That is a stricter rule than the
  round's and is reported as such.
  Two treatments of the cut ends, both given:
    "certain"  every cut end is tied to S and to T (the outside may be either): what is counted is dead whatever lies
               outside what is saved (a lower bound);
    "strict"   a cut end is tied to nothing: what is counted is dead unless the outside helps (an upper bound).
- one-sided part: a connected part of the graph of pieces that are not drawn which touches drawn arteries only, drawn
  veins only, or neither, and holds no cut end.
Counted in three regions by the middle of a piece (by the node for ends): the field proper; what is saved less a rim of
50 um; all that is saved. Lengths are lengths in space (x, y, depth).
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import networkx as nx
import numpy as np

import interchange as ix

CUT = 0.025  # mm
BEDS = {0: "nerve fibre bed", 1: "superficial", 2: "intermediate", 3: "deep", 4: "between beds"}


def count(name: str, prefix: str, nodes, seg, meta: dict) -> dict:
    t0 = time.time()
    roles = meta.get("roles", [])
    x, y, z = nodes["x"].to_numpy(), nodes["y"].to_numpy(), nodes["depth"].to_numpy()
    a, b = seg["a"].to_numpy().astype(np.int64), seg["b"].to_numpy().astype(np.int64)
    kind, bed, role = seg["kind"].to_numpy(), seg["bed"].to_numpy(), seg["role"].to_numpy()
    n, m = len(nodes), len(seg)
    length = np.sqrt((x[a] - x[b]) ** 2 + (y[a] - y[b]) ** 2 + (z[a] - z[b]) ** 2)
    cx, cy = (float(v) for v in meta["field"]["centre"])
    half, margin = float(meta["field"]["side"]) / 2, float(meta["field"].get("margin", 0.0))
    drawn = role == 0
    mx, my = (x[a] + x[b]) / 2, (y[a] + y[b]) / 2

    def inside(px, py, h):
        return (np.abs(px - cx) <= h) & (np.abs(py - cy) <= h)

    regions = {"field proper": half, "saved less a rim of 50 um": half + margin - 0.05, "all that is saved": half + margin + 1.0}
    degree = np.bincount(np.concatenate([a, b]), minlength=n)
    to_edge = np.minimum(half + margin - np.abs(x - cx), half + margin - np.abs(y - cy))
    one = degree == 1
    cut = one & (to_edge <= CUT)
    piece_of = np.full(n, -1)
    piece_of[a] = np.arange(m)
    piece_of[b] = np.arange(m)
    blind = one & ~cut & ~drawn[piece_of]
    tip = one & ~cut & drawn[piece_of]
    art_node = np.zeros(n, bool)
    vein_node = np.zeros(n, bool)
    for arr in (a, b):
        art_node[arr[drawn & (kind == 1)]] = True
        vein_node[arr[drawn & (kind == 2)]] = True
    both = art_node & vein_node

    res: dict = {"network": {"name": name, "prefix": prefix, "field": meta["field"], "pieces": int(m), "nodes": int(n)},
                 "longest_piece_mm": {"drawn": float(length[drawn].max()) if drawn.any() else 0.0, "not drawn": float(length[~drawn].max())},
                 "nodes_with_one_piece": int(one.sum()), "cut_ends": int(cut.sum()),
                 "nodes_of_a_drawn_artery_and_a_drawn_vein_at_once": int(both.sum())}

    # islands: connected parts of the whole graph without a drawn piece
    from scipy import sparse
    from scipy.sparse import csgraph

    g_all = sparse.coo_matrix((np.ones(m, np.int8), (a, b)), shape=(n, n))
    _, comp = csgraph.connected_components(g_all, directed=False)
    used = np.zeros(n, bool)
    used[a] = True
    used[b] = True
    comp_drawn = np.zeros(comp.max() + 1, bool)
    comp_drawn[comp[a[drawn]]] = True
    comp_cut = np.zeros(comp.max() + 1, bool)
    comp_cut[comp[cut]] = True
    piece_comp = comp[a]
    island_piece = ~comp_drawn[piece_comp]
    islands = []
    for c in np.unique(piece_comp[island_piece]):
        sel = piece_comp == c
        islands.append(dict(pieces=int(sel.sum()), mm=float(length[sel].sum()), holds_a_cut_end=bool(comp_cut[c]),
                            in_the_field_proper=bool(inside(mx[sel], my[sel], half).any()),
                            beds={BEDS.get(int(k), str(k)): round(float(length[sel & (bed == k)].sum()), 4) for k in np.unique(bed[sel])},
                            at=[round(float(mx[sel].mean()), 3), round(float(my[sel].mean()), 3)]))
    res["islands"] = dict(certain=sum(1 for i in islands if not i["holds_a_cut_end"]),
                          certain_in_the_field_proper=sum(1 for i in islands if not i["holds_a_cut_end"] and i["in_the_field_proper"]),
                          with_a_cut_end=sum(1 for i in islands if i["holds_a_cut_end"]), their_list=sorted(islands, key=lambda i: -i["mm"])[:12])

    # on no way: the biconnected part of the tie S-T, on the graph of pieces that are not drawn
    S, T = n, n + 1
    nd = np.flatnonzero(~drawn)
    touched_nd = np.zeros(n, bool)
    touched_nd[a[nd]] = True
    touched_nd[b[nd]] = True
    cut_nd = np.flatnonzero(cut & ~art_node & ~vein_node & ~drawn[piece_of])

    def dead(mode: str) -> np.ndarray:
        """mode "round": the rule of the round (a way may pass a node of a drawn vessel; a cut end counts as an artery
        and a vein). "strict_cut": the same, a cut end counts as nothing. "no_drawn_inside": every node of a drawn artery
        is one node and every node of a drawn vein another, so a way may not pass a drawn node on its way (a vessel
        between two nodes of drawn arteries, or of drawn veins, is then on no way); cut ends as in "round"."""
        g = nx.Graph()
        g.add_edge(S, T)
        if mode == "no_drawn_inside":
            pa = np.where(art_node[a[nd]], S, np.where(vein_node[a[nd]], T, a[nd]))
            pb = np.where(art_node[b[nd]], S, np.where(vein_node[b[nd]], T, b[nd]))
        else:
            pa, pb = a[nd].copy(), b[nd].copy()
            g.add_edges_from((S, int(v)) for v in np.flatnonzero(art_node & touched_nd))
            g.add_edges_from((T, int(v)) for v in np.flatnonzero(vein_node & touched_nd))
        loop = pa == pb
        g.add_edges_from(zip(pa[~loop].tolist(), pb[~loop].tolist()))
        if mode != "strict_cut":
            for c in cut_nd.tolist():
                if g.has_node(c):
                    g.add_edge(c, S)
                    g.add_edge(c, T)
        alive_pairs = None
        for block in nx.biconnected_component_edges(g):
            block = list(block)
            if any((u == S and v == T) or (u == T and v == S) for u, v in block):
                alive_pairs = block
                break
        lo = np.minimum(pa, pb)
        hi = np.maximum(pa, pb)
        key = lo * (n + 2) + hi
        if alive_pairs is None:
            alive_keys = np.zeros(0, np.int64)
        else:
            arr = np.array(alive_pairs, np.int64)
            alive_keys = np.minimum(arr[:, 0], arr[:, 1]) * (n + 2) + np.maximum(arr[:, 0], arr[:, 1])
        is_dead = ~np.isin(key, alive_keys) | loop
        full = np.zeros(m, bool)
        full[nd] = is_dead
        return full

    def vessels(mask: np.ndarray) -> int:
        """Connected groups of the pieces of mask (a rough count of 'vessels': runs of dead pieces that hang together)."""
        if not mask.any():
            return 0
        sub = sparse.coo_matrix((np.ones(int(mask.sum()), np.int8), (a[mask], b[mask])), shape=(n, n))
        _, c = csgraph.connected_components(sub, directed=False)
        return int(len(np.unique(c[a[mask]])))

    for label, mode in (("certain (a cut end counts as an artery and a vein)", "round"), ("strict (a cut end counts as nothing)", "strict_cut"),
                        ("when a way may not pass a node of a drawn vessel", "no_drawn_inside")):
        d = dead(mode)
        entry: dict = {}
        for rname, h in regions.items():
            sel = d & inside(mx, my, h)
            entry[rname] = dict(
                pieces=int(sel.sum()), mm=round(float(length[sel].sum()), 4), groups_that_hang_together=vessels(sel),
                by_bed_mm={BEDS.get(int(k), str(k)): round(float(length[sel & (bed == k)].sum()), 4) for k in np.unique(bed[sel])},
                by_role_pieces={(roles[int(k)] if int(k) < len(roles) else str(k)): int((sel & (role == k)).sum()) for k in np.unique(role[sel])},
                of_the_nerve_fibre_bed_and_its_links_and_ties=dict(
                    bed_pieces=int((sel & (role == 9)).sum()), bed_mm=round(float(length[sel & (role == 9)].sum()), 4),
                    link_pieces=int((sel & (role == 11)).sum()), link_mm=round(float(length[sel & (role == 11)].sum()), 4)),
                examples_xy=[[round(float(mx[i]), 3), round(float(my[i]), 3), BEDS.get(int(bed[i]), "?")] for i in np.flatnonzero(sel)[:: max(1, int(sel.sum()) // 6)][:6]])
        res["on no way, " + label] = entry

    # one-sided parts of the graph of pieces that are not drawn
    g_nd = sparse.coo_matrix((np.ones(len(nd), np.int8), (a[nd], b[nd])), shape=(n, n))
    _, c_nd = csgraph.connected_components(g_nd, directed=False)
    k = c_nd.max() + 1
    has_a = np.zeros(k, bool)
    has_v = np.zeros(k, bool)
    has_cut = np.zeros(k, bool)
    has_piece = np.zeros(k, bool)
    has_piece[c_nd[a[nd]]] = True
    touched = np.zeros(n, bool)
    touched[a[nd]] = True
    touched[b[nd]] = True
    has_a[c_nd[touched & art_node]] = True
    has_v[c_nd[touched & vein_node]] = True
    has_cut[c_nd[touched & cut]] = True
    in_field_part = np.zeros(k, bool)
    in_field_part[c_nd[a[nd][inside(mx[nd], my[nd], half)]]] = True
    part_len = np.bincount(c_nd[a[nd]], weights=length[nd], minlength=k)
    one_sided = {}
    for label, sel in (("arteries only", has_a & ~has_v), ("veins only", ~has_a & has_v), ("neither", ~has_a & ~has_v)):
        s2 = sel & has_piece & ~has_cut
        one_sided[label] = dict(parts=int(s2.sum()), in_the_field_proper=int((s2 & in_field_part).sum()), mm=round(float(part_len[s2].sum()), 4))
    res["one-sided parts without a cut end"] = one_sided

    ends = {}
    for rname, h in regions.items():
        ins = inside(x, y, h)
        bl = blind & ins
        ends[rname] = dict(blind_ends=int(bl.sum()),
                           blind_ends_by_bed={BEDS.get(int(k2), str(k2)): int((bl & (bed[piece_of] == k2)).sum()) for k2 in np.unique(bed[piece_of[bl]])} if bl.any() else {},
                           bare_tips_of_drawn_vessels=int((tip & ins).sum()),
                           blind_end_examples=[[round(float(x[i]), 3), round(float(y[i]), 3), BEDS.get(int(bed[piece_of[i]]), "?")] for i in np.flatnonzero(bl)[:6]])
    res["ends"] = ends
    res["seconds"] = round(time.time() - t0, 1)
    return res


def main() -> None:
    name, prefix, out = sys.argv[1:4]
    loaded = ix.load(prefix)
    res = count(name, prefix, loaded[0], loaded[1], loaded[2])
    ends = res["ends"]
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(res, indent=1) + "\n")
    c = res["on no way, certain (a cut end counts as an artery and a vein)"]
    s = res["on no way, strict (a cut end counts as nothing)"]
    print(name, "| mine | field proper: blind ends", ends["field proper"]["blind_ends"], "| bare tips", ends["field proper"]["bare_tips_of_drawn_vessels"],
          "| islands certain", res["islands"]["certain"], "(in field", res["islands"]["certain_in_the_field_proper"], ")",
          "| on no way certain: field", c["field proper"]["pieces"], "pcs", c["field proper"]["mm"], "mm", c["field proper"]["by_bed_mm"],
          "| saved-rim", c["saved less a rim of 50 um"]["pieces"], "pcs", c["saved less a rim of 50 um"]["mm"], "mm", c["saved less a rim of 50 um"]["by_bed_mm"],
          "| strict field", s["field proper"]["pieces"], "pcs", s["field proper"]["mm"], "mm",
          "| no drawn node inside the way: field", res["on no way, when a way may not pass a node of a drawn vessel"]["field proper"]["pieces"], "pcs",
          res["on no way, when a way may not pass a node of a drawn vessel"]["field proper"]["by_bed_mm"], "|", res["seconds"], "s")


if __name__ == "__main__":
    main()
