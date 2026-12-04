"""Round 2: the deep bed and its collecting venules, what a lobule is in numbers, what feeds the
deep bed, and what the intermediate bed is against the deep one.

No flow is used: round 2 delivered none. Everything is read from labels and geometry, the same
way in every design.

Words
- vessel between beds: a segment with bed == 4 (the format's label for a vessel that connects).
- deep node: a node that a segment of bed 3 (not drawn) touches; intermediate node likewise.
- collecting venule of the deep bed: a vessel between beds labelled vein (kind 2) with a lumen of
  10 um or more that touches a deep node. Its *foot* is that node. Feet nearer than 40 um to each
  other are one venule (a venule may be written as several pieces that touch the bed).
  (Round 1 said "where blood of the deep bed leaves it through a vessel labelled vein of 10 um or
  more"; without flow the place is the same, the blood is not checked.)
- its lumen: the length-weighted mean lumen of the vessel between beds over the first 30 um from
  the foot (sources measure the venule where it crosses the inner nuclear layer).
- converge: (a) segments of the deep bed at the foot; (b) vessels of the deep bed that cross a
  circle of 30, 50, 100, 150 um about the foot; (c) direction of the deep capillaries against the
  direction to the nearest foot, cos^2 in bands of distance (1: all run to it; 0.5: no order);
  (d) the way along the vessels of the deep bed from a place to the nearest foot over the straight
  distance (1: a fan; larger: a detour through a mesh).
- lobule: the part of the deep bed that is nearer along its vessels to one foot than to any other.
  Its size: the capillary length gathered (mm), the area that stands for (length over the bed's
  length per area), the longest way inside it, and the distance between neighbouring feet.
- inlet of the deep bed: a vessel between beds that touches a deep node and is not a collecting
  venule. Sorted by what is at its other end: the intermediate bed, an arteriole between beds
  (kind 1), a drawn artery, a drawn vein, the superficial bed.
- draining place of the intermediate bed: an intermediate node touched by a vessel between beds
  labelled vein, or by a drawn vein.
"""

from __future__ import annotations

import numpy as np
from scipy import sparse
from scipy.sparse import csgraph
from scipy.spatial import cKDTree

import netlib as nl
import r2graph as rg

RING = (0.5, 1.4)  # mm from the fovea: the parafovea of the sources
MERGE = 0.040  # mm


def _cluster(x: np.ndarray, y: np.ndarray, within: float) -> np.ndarray:
    if len(x) == 0:
        return np.zeros(0, int)
    pairs = cKDTree(np.column_stack([x, y])).query_pairs(within, output_type="ndarray")
    graph = sparse.coo_matrix((np.ones(len(pairs), np.int8), (pairs[:, 0], pairs[:, 1])), shape=(len(x), len(x)))
    return csgraph.connected_components(graph, directed=False)[1]


def _touch(net: nl.Net, seg_mask: np.ndarray) -> np.ndarray:
    flag = np.zeros(net.n_nodes, bool)
    flag[net.a[seg_mask]] = True
    flag[net.b[seg_mask]] = True
    return flag


def _walk_lumen(net: nl.Net, inc: rg.Incidence, allowed: np.ndarray, node: int, seg: int, reach: float) -> tuple[float, float, int]:
    """Length-weighted lumen (um) over the first `reach` mm from `node` along `seg` through
    segments of `allowed` (a chain is followed while it does not branch within `allowed`);
    returns (lumen, length walked, last node)."""
    total, weighted = 0.0, 0.0
    here, via = node, seg
    for _ in range(200):
        nxt = int(net.b[via] if net.a[via] == here else net.a[via])
        length = float(net.length3[via])
        total += length
        weighted += length * float(net.diameter_um[via])
        here = nxt
        if total >= reach:
            break
        onward = [int(s) for s in inc.segs(here) if s != via and allowed[s]]
        if len(onward) != 1:
            break
        via = onward[0]
    return (weighted / total if total > 0 else float("nan")), total, here


def collecting_venules(net: nl.Net, inc: rg.Incidence | None = None, least_um: float = 10.0) -> dict:
    """Feet of the collecting venules of the deep bed (arrays over venules)."""
    inc = inc or rg.Incidence(net)
    other = ~net.tree
    deep_node = _touch(net, other & (net.bed == 3))
    rising = other & (net.bed == 4) & (net.kind == 2) & (net.diameter_um >= least_um)
    between_any = other & (net.bed == 4)
    feet, lumens = [], []
    for end, far in ((net.a, net.b), (net.b, net.a)):
        for s in np.flatnonzero(rising & deep_node[end]):
            node = int(end[s])
            lumen, _, _ = _walk_lumen(net, inc, between_any, node, int(s), 0.030)
            feet.append(node)
            lumens.append(lumen)
    feet = np.array(feet, int)
    lumens = np.array(lumens, float)
    if len(feet) == 0:
        return dict(x=np.zeros(0), y=np.zeros(0), node=np.zeros(0, int), lumen_um=np.zeros(0), pieces=np.zeros(0, int))
    group = _cluster(net.x[feet], net.y[feet], MERGE)
    count = group.max() + 1
    x = np.bincount(group, net.x[feet], count) / np.bincount(group, minlength=count)
    y = np.bincount(group, net.y[feet], count) / np.bincount(group, minlength=count)
    lumen = np.array([lumens[group == g].max() for g in range(count)])
    node = np.array([feet[group == g][0] for g in range(count)])
    return dict(x=x, y=y, node=node, lumen_um=lumen, pieces=np.bincount(group, minlength=count), all_feet=feet, group=group)


def _circle_crossings(net: nl.Net, seg: np.ndarray, cx: float, cy: float, radius: float) -> int:
    ra = np.hypot(net.x[net.a[seg]] - cx, net.y[net.a[seg]] - cy)
    rb = np.hypot(net.x[net.b[seg]] - cx, net.y[net.b[seg]] - cy)
    return int(((ra < radius) != (rb < radius)).sum())


def measure(net: nl.Net, st: rg.Strands | None = None, inc: rg.Incidence | None = None) -> dict:
    inc = inc or rg.Incidence(net)
    out: dict = {}
    cx, cy = net.centre
    half = net.side / 2
    other = ~net.tree
    deep_seg = other & (net.bed == 3)
    mid_seg = other & (net.bed == 2)
    cv = collecting_venules(net, inc)
    r_foot = np.hypot(cv["x"], cv["y"])
    in_field = (np.abs(cv["x"] - cx) <= half) & (np.abs(cv["y"] - cy) <= half)
    in_ring = (r_foot >= RING[0]) & (r_foot < RING[1]) & in_field
    area_ring = np.pi * (RING[1] ** 2 - RING[0] ** 2)
    # the ring 0.5 to 1.4 mm lies in a 3 mm field at the fovea entirely
    out["collecting_venules"] = {
        "in_field_proper": int(in_field.sum()),
        "per_mm2_of_field": float(in_field.sum() / net.side**2),
        "per_mm2_of_the_ring_0.5_to_1.4mm": float(in_ring.sum() / area_ring),
        "lumen_um": rg.stats(cv["lumen_um"][in_field]),
        "pieces_that_touch_the_bed_per_venule_mean": float(cv["pieces"][in_field].mean()) if in_field.any() else None,
    }
    if in_field.sum() < 3:
        return out
    feet_xy = np.column_stack([cv["x"], cv["y"]])
    tree = cKDTree(feet_xy)
    # neighbours: the distance to the nearest other foot, for feet at least 0.3 mm inside the saved edge
    d2, _ = tree.query(feet_xy, k=2)
    inner = (np.abs(cv["x"] - cx) <= half) & (np.abs(cv["y"] - cy) <= half)
    out["lobule"] = {
        "distance_to_the_nearest_other_collecting_venule_um": rg.stats(1000 * d2[inner, 1]),
        "spacing_from_the_density_um (1 / sqrt(per mm2 of the ring))": float(1000 / np.sqrt(max(in_ring.sum() / area_ring, 1e-9))),
    }
    # ---------------------------------------------------------------- convergence at the feet
    seg_deep = np.flatnonzero(deep_seg)
    deg_deep = np.bincount(np.concatenate([net.a[seg_deep], net.b[seg_deep]]), minlength=net.n_nodes)
    at_foot = np.array([deg_deep[cv["all_feet"][cv["group"] == g]].sum() for g in range(len(cv["x"]))])
    crossings = {radius: np.array([_circle_crossings(net, seg_deep, x, y, radius / 1000) for x, y in feet_xy[in_field]]) for radius in (30, 50, 100, 150)}
    out["convergence"] = {
        "segments_of_the_deep_bed_at_the_foot": rg.stats(at_foot[in_field]),
        "vessels_of_the_deep_bed_across_a_circle_about_the_foot": {f"{radius}um": rg.stats(v) for radius, v in crossings.items()},
    }
    # direction of the capillaries of a bed against the direction to the nearest foot of the deep bed
    def to_feet(seg_mask: np.ndarray) -> dict:
        seg = np.flatnonzero(seg_mask & (net.diameter_um < 10))
        xa, ya, xb, yb = net.x[net.a[seg]], net.y[net.a[seg]], net.x[net.b[seg]], net.y[net.b[seg]]
        length = np.hypot(xb - xa, yb - ya)
        mx, my = (xa + xb) / 2, (ya + yb) / 2
        good = (length > 1e-7) & (np.abs(mx - cx) <= half) & (np.abs(my - cy) <= half) & (np.hypot(mx, my) >= 0.45)
        dist, j = tree.query(np.column_stack([mx, my]))
        fx, fy = feet_xy[j, 0] - mx, feet_xy[j, 1] - my
        c2 = ((xb - xa) * fx + (yb - ya) * fy) ** 2 / np.maximum(length, 1e-12) ** 2 / np.maximum(dist, 1e-9) ** 2
        rows = {}
        for lo, hi in ((15, 50), (50, 100), (100, 150), (150, 250), (250, 1000), (15, 150)):
            pick = good & (1000 * dist > lo) & (1000 * dist <= hi)
            rows[f"{lo}-{hi}um"] = {"length_mm": float(length[pick].sum()), "cos2": float(np.average(c2[pick], weights=length[pick])) if pick.any() else None}
        rows["distance_to_the_nearest_foot_um"] = rg.stats(1000 * dist[good], length[good])
        return rows

    out["direction_to_the_nearest_collecting_venule_of_the_deep_bed"] = {"deep bed": to_feet(deep_seg), "intermediate bed": to_feet(mid_seg), "superficial bed": to_feet(other & (net.bed == 1))}
    # ---------------------------------------------------------------- lobules along the vessels
    n = net.n_nodes
    graph = sparse.coo_matrix((net.length3[seg_deep] + 1e-9, (net.a[seg_deep], net.b[seg_deep])), shape=(n, n)).tocsr()
    sources = np.unique(cv["all_feet"])
    dist_nodes, _, source_of = csgraph.dijkstra(graph, directed=False, indices=sources, min_only=True, return_predecessors=True)
    group_of_node = np.full(n, -1)
    group_of_node[cv["all_feet"]] = cv["group"]
    seg_way = np.minimum(dist_nodes[net.a[seg_deep]], dist_nodes[net.b[seg_deep]]) + net.length3[seg_deep] / 2
    reached = np.isfinite(seg_way)
    src = np.where(dist_nodes[net.a[seg_deep]] <= dist_nodes[net.b[seg_deep]], source_of[net.a[seg_deep]], source_of[net.b[seg_deep]])
    lobule = np.where(reached, group_of_node[np.maximum(src, 0)], -1)
    mxs, mys = (net.x[net.a[seg_deep]] + net.x[net.b[seg_deep]]) / 2, (net.y[net.a[seg_deep]] + net.y[net.b[seg_deep]]) / 2
    seg_in = (np.abs(mxs - cx) <= half) & (np.abs(mys - cy) <= half)
    count = len(cv["x"])
    gathered = np.bincount(lobule[reached], net.length2[seg_deep][reached], count)
    longest = np.zeros(count)
    np.maximum.at(longest, lobule[reached], seg_way[reached])
    straight = np.hypot(mxs - cv["x"][np.maximum(lobule, 0)], mys - cv["y"][np.maximum(lobule, 0)])
    detour_ok = reached & seg_in & (straight > 0.03)
    # lobules wholly inside: feet at least 0.35 mm from the edge of what is saved (so that their neighbours are there)
    saved_half = half + net.margin
    whole = (np.abs(cv["x"] - cx) <= saved_half - 0.35) & (np.abs(cv["y"] - cy) <= saved_half - 0.35) & (r_foot >= 0.6)
    ring_seg = seg_in & (np.hypot(mxs, mys) >= RING[0]) & (np.hypot(mxs, mys) < RING[1])
    density_deep = float(net.length2[seg_deep][ring_seg].sum() / area_ring)
    out["lobule"] |= {
        "lobules_measured (feet at least 0.35 mm inside what is saved, 0.6 mm from the fovea)": int(whole.sum()),
        "length_of_deep_bed_gathered_mm": rg.stats(gathered[whole]),
        "area_that_stands_for_mm2 (gathered length over the bed's length per area)": rg.stats(gathered[whole] / max(density_deep, 1e-9)),
        "equivalent_diameter_um": rg.stats(2000 * np.sqrt(gathered[whole] / max(density_deep, 1e-9) / np.pi)),
        "longest_way_inside_um": rg.stats(1000 * longest[whole]),
        "way_along_the_vessels_to_the_foot_um": rg.stats(1000 * seg_way[detour_ok], net.length2[seg_deep][detour_ok]),
        "way_over_straight_distance": rg.stats(seg_way[detour_ok] / straight[detour_ok], net.length2[seg_deep][detour_ok]),
        "share_of_deep_bed_length_with_no_way_to_a_foot_inside_the_bed": float(net.length2[seg_deep][seg_in & ~reached].sum() / max(net.length2[seg_deep][seg_in].sum(), 1e-12)),
        "deep_bed_length_per_area_in_the_ring_mm_per_mm2 (all its vessels that are not drawn)": density_deep,
    }
    # ---------------------------------------------------------------- what feeds the deep bed
    deep_node = _touch(net, deep_seg)
    mid_node = _touch(net, mid_seg)
    sup_node = _touch(net, other & (net.bed == 1))
    art_tree = _touch(net, net.tree & (net.kind == 1))
    vein_tree = _touch(net, net.tree & (net.kind == 2))
    between = other & (net.bed == 4)
    rising_vein = between & (net.kind == 2) & (net.diameter_um >= 10)
    inlets: list[dict] = []
    foot_set = set(int(v) for v in cv["all_feet"])
    for end in (net.a, net.b):
        for s in np.flatnonzero(between & deep_node[end] & ~rising_vein):
            node = int(end[s])
            # follow the vessel between beds to where it ends or branches
            here, via, length = node, int(s), 0.0
            kinds = set()
            for _ in range(400):
                nxt = int(net.b[via] if net.a[via] == here else net.a[via])
                length += float(net.length3[via])
                kinds.add(int(net.kind[via]))
                here = nxt
                onward = [int(q) for q in inc.segs(here) if q != via]
                if len(onward) != 1 or not between[onward[0]]:
                    break
                via = onward[0]
            if deep_node[here] and here != node:
                where = "the deep bed again"
            elif art_tree[here]:
                where = "a drawn artery"
            elif vein_tree[here]:
                where = "a drawn vein"
            elif mid_node[here]:
                where = "the intermediate bed"
            elif sup_node[here]:
                where = "the superficial bed"
            else:
                onward = [int(q) for q in inc.segs(here) if q != via]
                k = [int(net.kind[q]) for q in onward if between[q]]
                where = "an arteriole between beds" if 1 in k else ("a venule between beds" if 2 in k else ("a capillary between beds" if k else "nowhere (cut or blind)"))
            inlets.append(dict(node=node, x=float(net.x[node]), y=float(net.y[node]), where=where, lumen=float(net.diameter_um[s]), kind=int(net.kind[s]), length=length, at_a_foot=node in foot_set))
    ix_ = np.array([q["x"] for q in inlets])
    iy_ = np.array([q["y"] for q in inlets])
    i_ring = (np.hypot(ix_, iy_) >= RING[0]) & (np.hypot(ix_, iy_) < RING[1]) if len(inlets) else np.zeros(0, bool)
    kinds = sorted(set(q["where"] for q in inlets))
    feed: dict = {"inlets_per_mm2_of_the_ring": float(i_ring.sum() / area_ring), "inlets_per_collecting_venule": float(i_ring.sum() / max(in_ring.sum(), 1))}
    feed["by_what_is_at_the_other_end_per_mm2"] = {k: float(sum(1 for q, r_ in zip(inlets, i_ring) if r_ and q["where"] == k) / area_ring) for k in kinds}
    feed["by_label_of_the_inlet_per_mm2"] = {name: float(sum(1 for q, r_ in zip(inlets, i_ring) if r_ and q["kind"] == kind) / area_ring) for kind, name in ((1, "labelled artery"), (2, "labelled vein (under 10 um)"), (3, "labelled capillary"))}
    if len(inlets):
        d_in, _ = tree.query(np.column_stack([ix_, iy_]))
        feed["distance_from_an_inlet_to_the_nearest_collecting_venule_um"] = rg.stats(1000 * d_in[i_ring])
        feed["share_of_inlets_within_50um_of_a_collecting_venule"] = float((d_in[i_ring] < 0.05).mean()) if i_ring.any() else None
        # a random place of the deep bed, for comparison: distance of the bed's own length to the nearest foot
        d_bed, _ = tree.query(np.column_stack([mxs[ring_seg], mys[ring_seg]]))
        feed["distance_of_the_deep_bed_itself_to_the_nearest_collecting_venule_um"] = rg.stats(1000 * d_bed, net.length2[seg_deep][ring_seg])
        feed["lumen_um_of_the_inlets"] = rg.stats(np.array([q["lumen"] for q in inlets])[i_ring])
    feed["drawn_arteries_that_touch_the_deep_bed_directly (nodes)"] = int((deep_node & art_tree).sum())
    feed["drawn_veins_that_touch_the_deep_bed_directly (nodes)"] = int((deep_node & vein_tree).sum())
    out["what_feeds_the_deep_bed"] = feed
    # ---------------------------------------------------------------- the intermediate bed against the deep one
    mid: dict = {}
    r_mid = np.hypot((net.x[net.a] + net.x[net.b]) / 2, (net.y[net.a] + net.y[net.b]) / 2)
    seg_ring_all = (r_mid >= RING[0]) & (r_mid < RING[1])
    for name, mask in (("superficial", other & (net.bed == 1)), ("intermediate", mid_seg), ("deep", deep_seg)):
        pick = mask & seg_ring_all
        cap = pick & (net.diameter_um < 10)
        dz = np.abs(net.depth[net.a] - net.depth[net.b])[cap]
        incl = np.degrees(np.arctan2(dz, np.maximum(net.length2[cap], 1e-9)))
        mid[name] = {
            "capillary_length_per_area_mm_per_mm2 (en face)": float(net.length2[cap].sum() / area_ring),
            "all_vessels_not_drawn_mm_per_mm2": float(net.length2[pick].sum() / area_ring),
            "inclination_to_the_plane_deg_mean (length-weighted)": float(np.average(incl, weights=net.length3[cap])) if cap.any() else None,
            "share_of_length_steeper_than_20deg": float(net.length3[cap][incl > 20].sum() / max(net.length3[cap].sum(), 1e-12)),
            "depth_um_sd_within_the_bed": float(1000 * np.sqrt(np.average((((net.depth[net.a] + net.depth[net.b]) / 2)[cap] - np.average(((net.depth[net.a] + net.depth[net.b]) / 2)[cap], weights=net.length3[cap])) ** 2, weights=net.length3[cap]))) if cap.any() else None,
        }
    # draining places of the intermediate bed
    vein_between = between & (net.kind == 2)
    vb_node = _touch(net, vein_between)
    drain_nodes = np.flatnonzero(mid_node & (vb_node | vein_tree))
    if len(drain_nodes):
        g = _cluster(net.x[drain_nodes], net.y[drain_nodes], MERGE)
        k = g.max() + 1
        dx_ = np.bincount(g, net.x[drain_nodes], k) / np.bincount(g, minlength=k)
        dy_ = np.bincount(g, net.y[drain_nodes], k) / np.bincount(g, minlength=k)
        rr = np.hypot(dx_, dy_)
        d_ring = (rr >= RING[0]) & (rr < RING[1])
        dd, _ = tree.query(np.column_stack([dx_, dy_]))
        mid["draining_places_of_the_intermediate_bed_per_mm2_of_the_ring"] = float(d_ring.sum() / area_ring)
        mid["over_collecting_venules_of_the_deep_bed"] = float(d_ring.sum() / max(in_ring.sum(), 1))
        mid["share_of_them_within_60um_of_a_collecting_venule_of_the_deep_bed (en face)"] = float((dd[d_ring] < 0.06).mean()) if d_ring.any() else None
        mid["distance_to_the_nearest_collecting_venule_of_the_deep_bed_um"] = rg.stats(1000 * dd[d_ring])
        # the other way round: collecting venules of the deep bed with a draining place of the intermediate bed within 60 um
        dtree = cKDTree(np.column_stack([dx_, dy_]))
        back, _ = dtree.query(feet_xy[in_ring])
        mid["share_of_collecting_venules_of_the_deep_bed_with_a_draining_place_of_the_intermediate_bed_within_60um"] = float((back < 0.06).mean()) if in_ring.any() else None
    # feeding places of the intermediate bed: arterioles between beds or drawn arteries on its nodes
    art_between = _touch(net, between & (net.kind == 1))
    feed_nodes = np.flatnonzero(mid_node & (art_between | art_tree))
    if len(feed_nodes):
        g = _cluster(net.x[feed_nodes], net.y[feed_nodes], MERGE)
        k = g.max() + 1
        fx_ = np.bincount(g, net.x[feed_nodes], k) / np.bincount(g, minlength=k)
        fy_ = np.bincount(g, net.y[feed_nodes], k) / np.bincount(g, minlength=k)
        rr = np.hypot(fx_, fy_)
        mid["feeding_places_of_the_intermediate_bed_per_mm2_of_the_ring"] = float(((rr >= RING[0]) & (rr < RING[1])).sum() / area_ring)
    out["intermediate_bed_against_the_deep_bed"] = mid
    return out
