"""Is the bed still a ladder? Rows of my own on the network (second judge of the mended bed), none of which the builder had.

    python jw_ladder.py PREFIX OUT.json

The builder's row (the share of the bed's length within 10 degrees of the fibre axis) falls when a whole bundle of capillaries
is bent together, although its capillaries stay parallel to each other at an even pitch. So the ladder is asked here of
NEIGHBOURS, in the field proper, on pieces of the bed (bed label 0, not drawn), each cut to parts of at most 5 um:
- to_axis: share of the length within 10 degrees of the fibre axis (the first judge's own writing of 2.1) and within
  10 degrees of the perpendicular (his rows, as a check of this script against his);
- along: a piece is ALONG when it lies within 45 degrees of the fibre axis (a capillary, mostly), else ACROSS (a join);
- neighbour: for an along piece the nearest along piece that lies to its side (the vector between the two middles makes
  more than 45 degrees with the piece's own direction) between 10 and 80 um away and is not the same course (not within
  60 um along the graph of the bed). Given: the share of the along length that has such a neighbour; the acute angle
  between the two directions (median; share of the length below 3, 5 and 10 degrees); the distance across (median, the
  quartiles, SD over mean): an even pitch has a small spread;
- straight: for every along piece the angle between its direction and the direction of the bed 50 um farther along the
  same course (the turn over 50 um; median and 90th percentile), walking the graph of the bed through points with two
  pieces;
- rungs: the across pieces: share of the bed's length; their angle to the local along direction of the nearest along
  piece (median; share within 10 degrees of the perpendicular).
All of it again for the part of the field where the bed is dense (more than 12 mm/mm2 of bed within 150 um).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy import sparse
from scipy.sparse import csgraph
from scipy.spatial import cKDTree

import jm_bed as B


def acute(a: np.ndarray) -> np.ndarray:
    a = np.abs(a) % np.pi
    return np.degrees(np.minimum(a, np.pi - a))


def wq(v: np.ndarray, w: np.ndarray, q: float) -> float:
    if len(v) == 0:
        return float("nan")
    o = np.argsort(v)
    c = np.cumsum(w[o])
    return float(v[o][np.searchsorted(c, q * c[-1])])


def measure(net: dict, prefix: str = "-") -> dict:
    meta = net["meta"]
    cx, cy = meta["field"]["centre"]
    half = meta["field"]["side"] / 2
    disc = np.asarray(meta["anat"]["disc"], float) if "anat" in meta else np.asarray(meta["traits"]["disc"], float)
    x, y = net["x"], net["y"]
    sel = np.flatnonzero((net["bed"] == 0) & (net["role"] != 0))
    a, b = net["a"][sel], net["b"][sel]
    n = len(x)
    # the graph of the bed, for "the same course"
    length = np.hypot(x[a] - x[b], y[a] - y[b])
    keep = length > 1e-9
    a, b, length = a[keep], b[keep], length[keep]
    mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
    theta = np.arctan2(y[b] - y[a], x[b] - x[a])
    ux, uy = B.fibre_axis(mx, my, disc)
    to_axis = acute(theta - np.arctan2(uy, ux))
    inside = (np.abs(mx - cx) <= half) & (np.abs(my - cy) <= half)
    res: dict = {"prefix": prefix, "field": meta["field"], "pieces_of_the_bed": int(len(a)), "mm_in_the_field_proper": float(length[inside].sum())}
    if inside.sum() < 50:
        return res
    along = to_axis < 45.0
    # density of the bed about every piece (mm/mm2 within 150 um)
    tree_all = cKDTree(np.column_stack([mx, my]))
    near = tree_all.query_ball_point(np.column_stack([mx, my]), 0.15, return_length=False)
    density = np.array([length[k].sum() for k in near]) / (np.pi * 0.15**2)
    # the nearest along piece to the side that is not the same course
    idx_along = np.flatnonzero(along)
    tree = cKDTree(np.column_stack([mx[idx_along], my[idx_along]]))
    bed_nodes, local = np.unique(np.r_[a, b], return_inverse=True)
    la, lb = local[: len(a)], local[len(a) :]
    graph = sparse.coo_matrix((np.r_[length, length], (np.r_[la, lb], np.r_[lb, la])), shape=(len(bed_nodes), len(bed_nodes))).tocsr()
    k = min(24, len(idx_along))
    dist, j = tree.query(np.column_stack([mx[idx_along], my[idx_along]]), k=k, distance_upper_bound=0.08)
    partner = np.full(len(idx_along), -1)
    pdist = np.full(len(idx_along), np.inf)
    # graph distance within 60 um: nodes within 60 um along the bed of the piece's first node
    cand_i, cand_j, cand_d = [], [], []
    for col in range(1, k):
        ok = np.isfinite(dist[:, col]) & (dist[:, col] >= 0.010)
        i_ = np.flatnonzero(ok)
        jj = j[i_, col]
        dx, dy = mx[idx_along[jj]] - mx[idx_along[i_]], my[idx_along[jj]] - my[idx_along[i_]]
        side = acute(np.arctan2(dy, dx) - theta[idx_along[i_]]) > 45.0
        cand_i.append(i_[side]); cand_j.append(jj[side]); cand_d.append(dist[i_[side], col])
    ci, cj, cd = np.concatenate(cand_i), np.concatenate(cand_j), np.concatenate(cand_d)
    order = np.lexsort((cd, ci))
    ci, cj, cd = ci[order], cj[order], cd[order]
    # same course? Dijkstra with a limit from the node a of each piece is too much for all: do it for the sources that have candidates
    from_node, to_node = la[idx_along[ci]], la[idx_along[cj]]
    src_nodes = np.unique(from_node)
    same = np.zeros(len(ci), bool)
    for start in range(0, len(src_nodes), 800):
        chunk = src_nodes[start : start + 800]
        d = csgraph.dijkstra(graph, directed=False, indices=chunk, limit=0.06)
        pos = np.searchsorted(chunk, from_node)
        mine = (pos < len(chunk)) & (chunk[np.minimum(pos, len(chunk) - 1)] == from_node)
        r = np.flatnonzero(mine)
        same[r] = np.isfinite(d[pos[r], to_node[r]])
        del d
    ci, cj, cd = ci[~same], cj[~same], cd[~same]
    first = np.r_[True, ci[1:] != ci[:-1]] if len(ci) else np.zeros(0, bool)
    partner[ci[first]] = cj[first]
    pdist[ci[first]] = cd[first]
    has = partner >= 0
    p_i, p_j = idx_along[has], idx_along[partner[has]]
    rel = acute(theta[p_i] - theta[p_j])
    dx, dy = mx[p_j] - mx[p_i], my[p_j] - my[p_i]
    across = np.abs(-np.sin(theta[p_i]) * dx + np.cos(theta[p_i]) * dy)
    # the turn over 50 um along the course: walk from node b of each along piece through nodes with two pieces of the bed
    deg = np.bincount(np.r_[a, b], minlength=n)
    by_node: dict[int, list[int]] = {}
    for piece, (u, v) in enumerate(zip(a.tolist(), b.tolist())):
        by_node.setdefault(u, []).append(piece)
        by_node.setdefault(v, []).append(piece)
    turn = np.full(len(a), np.nan)
    for piece in np.flatnonzero(along & inside):
        here, at, walked = piece, int(b[piece]), 0.0
        while walked < 0.05 and deg[at] == 2:
            p2 = by_node[at]
            here = p2[0] if p2[1] == here else p2[1]
            at = int(b[here]) if int(a[here]) == at else int(a[here])
            walked += float(length[here])
        if walked >= 0.05:
            turn[piece] = acute(theta[piece] - theta[here])
    # rungs
    rung = ~along
    r_idx = np.flatnonzero(rung & inside)
    rung_angle = np.zeros(0)
    if len(r_idx) and len(idx_along):
        _, nearest = tree.query(np.column_stack([mx[r_idx], my[r_idx]]))
        rung_angle = acute(theta[r_idx] - theta[idx_along[nearest]])

    def block(mask_piece: np.ndarray, label: str) -> dict:
        w = length
        m_all = inside & mask_piece
        m_along = m_all & along
        pm = np.isin(p_i, np.flatnonzero(m_along))
        wl = length[p_i[pm]]
        t = turn[m_along]
        t_w = length[m_along][np.isfinite(t)]
        t = t[np.isfinite(t)]
        rm = np.isin(r_idx, np.flatnonzero(m_all))
        d = dict(
            region=label, bed_mm=float(w[m_all].sum()),
            share_of_length_within_10_deg_of_the_fibre_axis=float(w[m_all & (to_axis < 10)].sum() / max(w[m_all].sum(), 1e-12)),
            share_of_length_within_10_deg_of_the_perpendicular=float(w[m_all & (to_axis > 80)].sum() / max(w[m_all].sum(), 1e-12)),
            along_mm=float(w[m_along].sum()), share_of_the_along_length_with_a_neighbour_to_its_side_within_80_um=float(wl.sum() / max(w[m_along].sum(), 1e-12)),
            angle_between_neighbours_deg=dict(median=wq(rel[pm], wl, 0.5), p90=wq(rel[pm], wl, 0.9), share_below_3=float(wl[rel[pm] < 3].sum() / max(wl.sum(), 1e-12)),
                                              share_below_5=float(wl[rel[pm] < 5].sum() / max(wl.sum(), 1e-12)), share_below_10=float(wl[rel[pm] < 10].sum() / max(wl.sum(), 1e-12))),
            distance_across_to_the_neighbour_um=dict(median=1e3 * wq(across[pm], wl, 0.5), q25=1e3 * wq(across[pm], wl, 0.25), q75=1e3 * wq(across[pm], wl, 0.75),
                                                     sd_over_mean=float(np.sqrt(np.average((across[pm] - np.average(across[pm], weights=wl)) ** 2, weights=wl)) / np.average(across[pm], weights=wl)) if pm.any() else None),
            turn_over_50_um_deg=dict(median=wq(t, t_w, 0.5), p90=wq(t, t_w, 0.9), pieces=int(len(t))),
            rungs=dict(share_of_the_bed_length=float(w[m_all & rung].sum() / max(w[m_all].sum(), 1e-12)), angle_to_the_capillary_beside_deg_median=float(np.median(rung_angle[rm])) if rm.any() else None,
                       share_within_10_deg_of_square=float((rung_angle[rm] > 80).mean()) if rm.any() else None, pieces=int(rm.sum())),
        )
        return d

    res["field proper"] = block(np.ones(len(a), bool), "the field proper")
    res["where the bed is dense"] = block(density > 12.0, "pieces with more than 12 mm/mm2 of bed within 150 um")
    res["dense: share of the bed's length in the field"] = float(length[inside & (density > 12.0)].sum() / max(length[inside].sum(), 1e-12))
    return res


def main() -> None:
    prefix, out = sys.argv[1], Path(sys.argv[2])
    res = measure(B.load(prefix), prefix)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1) + "\n")
    if "field proper" not in res:
        print(prefix, "too little bed")
        return
    f, d = res["field proper"], res["where the bed is dense"]
    print(Path(prefix).name, "| field: axis10", round(f["share_of_length_within_10_deg_of_the_fibre_axis"], 3), "perp10", round(f["share_of_length_within_10_deg_of_the_perpendicular"], 3),
          "| neighbour: has", round(f["share_of_the_along_length_with_a_neighbour_to_its_side_within_80_um"], 3), "angle median", round(f["angle_between_neighbours_deg"]["median"], 2),
          "<5deg", round(f["angle_between_neighbours_deg"]["share_below_5"], 3), "| across um median", round(f["distance_across_to_the_neighbour_um"]["median"], 1), "sd/mean", round(f["distance_across_to_the_neighbour_um"]["sd_over_mean"] or 0, 3),
          "| turn/50um median", round(f["turn_over_50_um_deg"]["median"], 2), "p90", round(f["turn_over_50_um_deg"]["p90"], 2), "| rungs share", round(f["rungs"]["share_of_the_bed_length"], 3), "angle", f["rungs"]["angle_to_the_capillary_beside_deg_median"],
          "| DENSE (", round(res["dense: share of the bed's length in the field"], 2), "): angle median", round(d["angle_between_neighbours_deg"]["median"], 2), "<5deg", round(d["angle_between_neighbours_deg"]["share_below_5"], 3),
          "across sd/mean", round(d["distance_across_to_the_neighbour_um"]["sd_over_mean"] or 0, 3), "median", round(d["distance_across_to_the_neighbour_um"]["median"], 1))


if __name__ == "__main__":
    main()
