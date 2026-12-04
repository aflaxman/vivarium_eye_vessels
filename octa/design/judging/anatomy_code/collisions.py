"""Do lumens run through each other in space? Three questions per network:

1. Capillaries inside the lumen of a drawn vessel: length of the centrelines of vessels that are
   not drawn whose distance in space to the axis of a drawn vessel is less than its radius. A vessel
   that leaves a drawn vessel starts on its axis, so its first stretch (as far along the graph
   from the place where it leaves as 1.2 radii and 5 um) is not counted.
2. Drawn arteries and drawn veins where they cross in projection: least distance in space between
   the two axes less the two radii (negative: the lumens run through each other).
3. Lumen above the inner limiting membrane, and vessels below the outer border of the inner retina
   of the design's own layer model (outer border of the outer plexiform layer).

collisions.py [DESIGN ...] writes anatomy_work/collisions.json."""

from __future__ import annotations

import json
import sys

import numpy as np
from scipy import sparse
from scipy.sparse import csgraph
from scipy.spatial import cKDTree

import crossings as cr
import design_layers
import netlib as nl
from paths import DESIGNS, WORK

CLASSES = [(0, 15), (15, 25), (25, 40), (40, 70), (70, 120), (120, 400)]
FIELDS = ("fovea3_2001", "fovea6_2001", "temporal_2001", "disc_57")


def axis_distance(p1: np.ndarray, p2: np.ndarray, q1: np.ndarray, q2: np.ndarray) -> np.ndarray:
    """Least distance between segments p1-p2 and q1-q2 (rows), in space."""
    d1, d2, r = p2 - p1, q2 - q1, p1 - q1
    a, e, f = (d1 * d1).sum(1), (d2 * d2).sum(1), (d2 * r).sum(1)
    b, c = (d1 * d2).sum(1), (d1 * r).sum(1)
    den = a * e - b * b
    s = np.clip(np.where(den > 1e-18, (b * f - c * e) / np.maximum(den, 1e-18), 0.0), 0, 1)
    t = np.clip((b * s + f) / np.maximum(e, 1e-18), 0, 1)
    s = np.clip((b * t - c) / np.maximum(a, 1e-18), 0, 1)
    return np.linalg.norm((p1 + d1 * s[:, None]) - (q1 + d2 * t[:, None]), axis=1)


def measure(net: nl.Net, bounds) -> dict:
    cx, cy = net.centre
    half = net.side / 2
    p = nl.pieces(net)
    in_field = (np.abs(p.x - cx) <= half) & (np.abs(p.y - cy) <= half)
    tree_piece = net.tree[p.seg]
    out: dict = {}
    # ---------------------------------------------------------------- 1. inside the lumen of a drawn vessel
    # distance along the vessels that are not drawn from the nearest place where one leaves a drawn vessel
    n = net.n_nodes
    idx = np.flatnonzero(~net.tree)
    graph = sparse.coo_matrix((net.length3[idx] + 1e-9, (net.a[idx], net.b[idx])), shape=(n, n)).tocsr()
    on_tree = np.zeros(n, bool)
    on_tree[net.a[net.tree]] = True
    on_tree[net.b[net.tree]] = True
    sources = np.flatnonzero(on_tree & (np.asarray(graph.sum(axis=0)).ravel() + np.asarray(graph.sum(axis=1)).ravel() > 0))
    if len(sources):
        dist_nodes = csgraph.dijkstra(graph, directed=False, indices=sources, min_only=True, limit=0.5)
    else:
        dist_nodes = np.full(n, np.inf)
    along = np.minimum(dist_nodes[net.a[p.seg]], dist_nodes[net.b[p.seg]])
    cand = in_field & ~tree_piece
    pts = np.column_stack([p.x[cand], p.y[cand], p.depth[cand]])
    inside = np.zeros(len(pts), bool)
    deepest = np.zeros(len(pts))
    host = np.zeros(len(pts))
    diam = net.diameter_um[p.seg]
    for lo, hi in CLASSES:
        pick = tree_piece & (diam >= lo) & (diam < hi)
        if not pick.any():
            continue
        tree = cKDTree(np.column_stack([p.x[pick], p.y[pick], p.depth[pick]]))
        dist, j = tree.query(pts, distance_upper_bound=0.21)
        ok = np.isfinite(dist)
        radius = np.zeros(len(pts))
        radius[ok] = net.radius[p.seg][pick][j[ok]]
        hit = ok & (dist < radius) & (along[cand] > 1.2 * radius + 0.005)
        deeper = hit & (radius - dist > deepest)
        deepest[deeper] = (radius - dist)[deeper]
        host[deeper] = 2000 * radius[deeper]
        inside |= hit
    length = p.len3[cand]
    cap = net.capillary[p.seg][cand]
    bed = net.bed[p.seg][cand]
    area = net.side**2
    out["vessels_not_drawn_inside_a_drawn_lumen"] = {
        "length_mm": float(length[inside].sum()),
        "per_mm2_of_field": float(length[inside].sum() / area),
        "share_of_length_not_drawn": float(length[inside].sum() / max(length.sum(), 1e-12)),
        "capillaries_by_calibre_length_mm": float(length[inside & cap].sum()),
        "by_bed_mm": {nl.BEDS[b]: float(length[inside & (bed == b)].sum()) for b in range(5)},
        "by_lumen_of_the_drawn_vessel_mm": {f"{lo}-{hi}um": float(length[inside & (host >= lo) & (host < hi)].sum()) for lo, hi in CLASSES},
        "deepest_inside_um": float(1000 * deepest.max(initial=0.0)),
        "length_more_than_3um_inside_mm": float(length[inside & (deepest > 0.003)].sum()),
    }
    # the same per length of wide drawn vessel in the field
    wide_len = float(p.len2[in_field & tree_piece & (diam >= 40)].sum())
    out["vessels_not_drawn_inside_a_drawn_lumen"]["drawn_vessels_of_40um_or_more_in_field_mm"] = wide_len
    out["vessels_not_drawn_inside_a_drawn_lumen"]["length_inside_lumens_of_40um_or_more_per_mm_of_them"] = float(length[inside & (host >= 40)].sum() / wide_len) if wide_len > 0 else None
    # ---------------------------------------------------------------- 2. drawn arteries against drawn veins
    A = np.flatnonzero(net.tree & (net.kind == 1))
    V = np.flatnonzero(net.tree & (net.kind == 2))
    if len(A) and len(V):
        i, j, t, u, px, py = cr.cross_points(net.x[net.a[A]], net.y[net.a[A]], net.x[net.b[A]], net.y[net.b[A]], net.x[net.a[V]], net.y[net.a[V]], net.x[net.b[V]], net.y[net.b[V]])
        ok = (np.abs(px - cx) <= half) & (np.abs(py - cy) <= half)
        i, j, t, u = i[ok], j[ok], t[ok], u[ok]
        sa, sv = A[i], V[j]
        P = lambda s, end: np.column_stack([net.x[end[s]], net.y[end[s]], net.depth[end[s]]])  # noqa: E731
        gap = axis_distance(P(sa, net.a), P(sa, net.b), P(sv, net.a), P(sv, net.b)) - net.radius[sa] - net.radius[sv]
        za = net.depth[net.a[sa]] + t * (net.depth[net.b[sa]] - net.depth[net.a[sa]])
        zv = net.depth[net.a[sv]] + u * (net.depth[net.b[sv]] - net.depth[net.a[sv]])
        thin = np.minimum(net.diameter_um[sa], net.diameter_um[sv])
        out["drawn_artery_against_drawn_vein"] = {
            "segment_pairs_that_cross_in_projection": int(len(gap)),
            "lumens_run_through_each_other": int((gap < 0).sum()),
            "share": float((gap < 0).mean()) if len(gap) else None,
            "by_more_than_2um": int((gap < -0.002).sum()),
            "worst_um": float(1000 * gap.min()) if len(gap) else None,
            "of_those_with_both_15um_or_more": {"pairs": int((thin >= 15).sum()), "run_through": int(((gap < 0) & (thin >= 15)).sum())},
            "artery_on_top_share": float((za < zv).mean()) if len(gap) else None,
            "artery_on_top_share_both_15um_or_more": float((za < zv)[thin >= 15].mean()) if (thin >= 15).any() else None,
        }
    # ---------------------------------------------------------------- 3. above the membrane, below the inner retina
    top = p.depth - net.radius[p.seg]
    # the nerve head is left out of this part: the layers end at its margin and depth has no meaning on it
    disc = (net.meta.get("anat") or {}).get("disc")
    off_head = np.ones(len(p.x), bool)
    if disc is not None:
        off_head = np.hypot(p.x - disc[0], p.y - disc[1]) > float(net.meta["anat"]["disc_radius"]) + 0.35
    in_field = in_field & off_head
    b = bounds(p.x[in_field], p.y[in_field])
    bottom = p.depth[in_field] + net.radius[p.seg][in_field]
    lowered = net.extra.get("node_lowered")
    if lowered is not None:
        bottom = bottom - ((lowered[net.a] + lowered[net.b]) / 2)[p.seg][in_field]
    below = bottom > b["opl"]
    centre_below = (bottom - net.radius[p.seg][in_field]) > b["opl"]
    l3 = p.len3[in_field]
    t_in = tree_piece[in_field]
    out["above_and_below"] = {
        "lumen_above_the_inner_limiting_membrane_mm": float(p.len3[in_field & (top < 0)].sum()),
        "least_cover_of_a_lumen_um": float(1000 * top[in_field].min()),
        "drawn_vessels_wall_below_the_inner_retina_mm": float(l3[below & t_in].sum()),
        "drawn_vessels_axis_below_the_inner_retina_mm": float(l3[centre_below & t_in].sum()),
        "share_of_drawn_length_with_the_wall_below": float(l3[below & t_in].sum() / max(l3[t_in].sum(), 1e-12)),
        "vessels_not_drawn_axis_below_the_inner_retina_mm": float(l3[centre_below & ~t_in].sum()),
        "deepest_wall_below_the_inner_retina_um": float(1000 * np.nanmax(bottom - b["opl"])),
        "note": "the inner retina ends at the outer border of the outer plexiform layer of the design's layer model; for 'growth' the declared lowering under wide vessels is taken off first; the nerve head and 0.35 mm about it are left out",
    }
    return out


def main() -> None:
    path = WORK / "collisions.json"
    result = json.loads(path.read_text()) if path.exists() else {}
    for design in [a for a in sys.argv[1:] if a in DESIGNS] or DESIGNS:
        result.setdefault(design, {})
        for name in [a for a in sys.argv[1:] if a in FIELDS] or FIELDS:
            net = nl.load(design, name)
            result[design][name] = measure(net, design_layers.boundaries(design, name))
            r = result[design][name]
            v = r["vessels_not_drawn_inside_a_drawn_lumen"]
            print(design, name, "inside a drawn lumen: mm", round(v["length_mm"], 2), "per mm2", round(v["per_mm2_of_field"], 3), "by bed", {k: round(x, 2) for k, x in v["by_bed_mm"].items()}, "deepest um", round(v["deepest_inside_um"], 1), "per mm of wide vessel", v["length_inside_lumens_of_40um_or_more_per_mm_of_them"])
            print("    crossings:", r.get("drawn_artery_against_drawn_vein"))
            print("    above/below:", {k: (round(x, 3) if isinstance(x, float) else x) for k, x in r["above_and_below"].items() if k != "note"})
            path.write_text(json.dumps(nl.rounded(result), indent=1) + "\n")


if __name__ == "__main__":
    main()
