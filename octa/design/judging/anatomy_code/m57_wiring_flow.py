"""Measurements 5 and 7. Wiring and flow, on the 3 x 3 mm fields at the fovea.

Targets (depth_flow_verified.md rows 23 to 29, 33, 37 to 39, N2 to N4; plexuses_verified.md rows
33 to 37, 40, 41): 11 feeding and 11 draining pathways per mm2 in histology (An 2020), 9 +- 3 and
10 +- 3 by OCT (Cabral 2022), parafovea 0.5 to 1.4 mm; 79 % of arterioles reach the superficial
bed first and 21 % the intermediate bed directly, none the deep bed; the deep bed is fed only
from the intermediate bed; draining patterns superficial alone 34 %, with intermediate 19 %,
all three 18 %, intermediate with deep 16 %, intermediate alone 8 %, deep alone 4 %, deep with
superficial 2 % (An 2020), so 35 to 39 % of the draining pathways carry blood of the deep bed;
collecting venules of the deep bed 3 to 9 per mm2 (3.5 in vivo), lumen 18.8 +- 4.0 um; capillary
flow 19.9 pL/s, red-cell speed 1.18 to 1.49 mm/s, SD over mean of speed in a network 0.50, about
2 % of capillaries without red cells, speed in the deep bed 0.7 of that in the two beds above;
pressure drop over the capillaries of the order of 5 to 15 mmHg; way from the feeding arteriole
(first vessel over 8 um) to a capillary 447 um (178 to 817), 6 junctions; capillary between
junctions 230 um (SD 128), length over chord 1.31 (segments chosen for tracking).

Words are defined in wiring.py. Per mm2 means per mm2 of the field (9 mm2) or of the parafoveal
ring of 0.5 to 1.4 mm about the fovea (5.37 mm2), by where the thing is.
"""

from __future__ import annotations

import json
import sys

import numpy as np
from scipy.sparse import csgraph

import flowgraph as fg
import netlib as nl
import wiring as wr
from paths import DESIGNS, WORK

RING = (0.5, 1.4)
BED_NAME = {0: "superficial", 1: "superficial", 2: "intermediate", 3: "deep"}
UL_MIN = 60.0  # mm^3/s -> uL/min


class Incidence:
    def __init__(self, net: nl.Net) -> None:
        ends = np.concatenate([net.a, net.b])
        segs = np.concatenate([np.arange(net.n_segments)] * 2)
        order = np.argsort(ends, kind="stable")
        self.segs = segs[order]
        self.ptr = np.concatenate([[0], np.cumsum(np.bincount(ends, minlength=net.n_nodes))])

    def at(self, node: int) -> np.ndarray:
        return self.segs[self.ptr[node] : self.ptr[node + 1]]


def other_end(net: nl.Net, seg: int, node: int) -> int:
    return int(net.b[seg] if net.a[seg] == node else net.a[seg])


def follow_connection(net: nl.Net, w: wr.Wiring, inc: Incidence, seg: int, node: int) -> str:
    """Where a vessel that leaves a drawn vessel at `node` through `seg` first meets a bed."""
    for _ in range(8):
        if not w.strand_connects[w.strand[seg]]:
            return BED_NAME[int(net.bed[seg])]
        ends = w.strand_ends[w.strand[seg]]
        far = int(ends[1] if ends[0] == node else ends[0])
        if far < 0 or far == node:
            return "nowhere (a loop)"
        if w.tree_degree[far] > 0:
            return "a drawn vessel"
        others = [s for s in inc.at(far) if w.strand[s] != w.strand[seg] and not net.tree[s]]
        if not others:
            return "a blind end"
        beds = [int(net.bed[s]) for s in others if not w.strand_connects[w.strand[s]]]
        if beds:
            names = [BED_NAME[b] for b in beds]
            return max(sorted(set(names)), key=names.count)
        nxt = max(others, key=lambda s: abs(net.flow[s]) if np.isfinite(net.flow[s]) else -1.0)
        seg, node = int(nxt), far
    return "undecided"


def rate(count: float, area: float) -> float:
    return float(count / area)


def measure(net: nl.Net) -> dict:
    w = wr.read(net)
    inc = Incidence(net)
    d = fg.direct(net, ~net.tree)  # the vessels that are not drawn: blood enters and leaves at nodes
    d_all = fg.direct(net)
    entry = fg.net_entry(net, d)
    tree = net.tree
    n, m = net.n_nodes, net.n_segments
    cx, cy = net.centre
    half = net.side / 2
    area_field = net.side**2
    area_ring = np.pi * (RING[1] ** 2 - RING[0] ** 2)
    node_field = (np.abs(net.x - cx) <= half) & (np.abs(net.y - cy) <= half)
    r_node = np.hypot(net.x, net.y)
    node_ring = (r_node >= RING[0]) & (r_node < RING[1])
    seg_mid_x, seg_mid_y = (net.x[net.a] + net.x[net.b]) / 2, (net.y[net.a] + net.y[net.b]) / 2
    seg_field = (np.abs(seg_mid_x - cx) <= half) & (np.abs(seg_mid_y - cy) <= half)
    seg_ring = (np.hypot(seg_mid_x, seg_mid_y) >= RING[0]) & (np.hypot(seg_mid_x, seg_mid_y) < RING[1])
    len3, len2, diam = net.length3, net.length2, net.diameter_um
    out: dict = {"segments": m, "nodes": n}
    out["labels"] = {
        "connecting_vessel_length_mm_by_label_in_field": {nl.BEDS[b]: float(len3[seg_field & w.connector & (net.bed == b)].sum()) for b in range(5)},
        "note": "pieces counted as connecting vessels although labelled with a bed are halves of vessels between two beds",
    }

    # ------------------------------------------------------------- connections to the drawn trees
    att_node = (w.tree_degree > 0) & (w.degree > w.tree_degree)
    rows = []
    for end in (net.a, net.b):
        for s in np.flatnonzero(~tree & att_node[end]):
            node = int(end[s])
            outward = net.flow[s] if net.a[s] == node else -net.flow[s]
            rows.append((int(s), node, int(w.node_tree_kind[node]), float(outward), follow_connection(net, w, inc, int(s), node)))
    conn_seg = np.array([r[0] for r in rows], int)
    conn_node = np.array([r[1] for r in rows], int)
    conn_kind = np.array([r[2] for r in rows], int)
    conn_out = np.array([r[3] for r in rows], float)
    conn_to = np.array([r[4] for r in rows], object)
    connections: dict = {}
    for kind, name in ((1, "arteries"), (2, "veins")):
        mine = conn_kind == kind
        row: dict = {}
        for region, node_in, area in (("field", node_field, area_field), ("parafoveal_ring", node_ring, area_ring)):
            here = mine & node_in[conn_node]
            targets = {t: int((conn_to[here] == t).sum()) for t in sorted(set(conn_to[here]))}
            flow_sign = conn_out[here]
            row[region] = {
                "connections_per_mm2": rate(here.sum(), area),
                "places_per_mm2 (distinct nodes of drawn vessels)": rate(len(np.unique(conn_node[here])), area),
                "connections": int(here.sum()),
                "first_bed_met": targets,
                "share_first_bed_met": {t: c / max(here.sum(), 1) for t, c in targets.items()},
                "share_of_flow_by_first_bed": {t: float(np.abs(flow_sign[conn_to[here] == t]).sum() / max(np.abs(flow_sign).sum(), 1e-30)) for t in targets},
                "lumen_um_of_the_connection": nl.weighted_stats(diam[conn_seg[here]], np.ones(here.sum())) if here.any() else None,
                "lumen_um_of_the_drawn_vessel_at_the_place": None,
                "blood_leaves_the_drawn_vessel_share": float((flow_sign > 0).mean()) if here.any() else None,
                "blood_enters_the_drawn_vessel_share": float((flow_sign < 0).mean()) if here.any() else None,
                "no_flow_share": float(((flow_sign == 0) | ~np.isfinite(flow_sign)).mean()) if here.any() else None,
                "flow_out_of_the_drawn_vessels_ul_min_per_mm2": float(UL_MIN * flow_sign[flow_sign > 0].sum() / area),
                "flow_into_the_drawn_vessels_ul_min_per_mm2": float(-UL_MIN * flow_sign[flow_sign < 0].sum() / area),
            }
            # lumen of the drawn vessel at each place: the thinnest drawn segment at the node
            if here.any():
                thin = []
                for node in np.unique(conn_node[here]):
                    segs = inc.at(node)
                    thin.append(diam[segs[tree[segs]]].min())
                thin = np.array(thin)
                row[region]["lumen_um_of_the_drawn_vessel_at_the_place"] = {"median": float(np.median(thin)), "p10": float(np.quantile(thin, 0.1)), "p90": float(np.quantile(thin, 0.9)), "share_20um_or_more": float((thin >= 20).mean()), "share_under_15um": float((thin < 15).mean())}
        connections[name] = row
    both = conn_kind == 3
    connections["at_nodes_shared_by_an_artery_and_a_vein"] = int(both.sum())
    out["connections_to_the_drawn_trees"] = connections

    # ------------------------------------------------------------- pathways
    seg_to_edge = np.full(m, -1)
    seg_to_edge[d.seg] = np.arange(len(d.seg))
    bed_vessel = ~tree & ~w.connector
    bed_s, bed_i, bed_d = bed_vessel & (w.bed_eff <= 1), bed_vessel & (w.bed_eff == 2), bed_vessel & (w.bed_eff == 3)
    last = {
        "S": fg.passed(net, d, bed_s, bed_i | bed_d, inject_q=entry),
        "I": fg.passed(net, d, bed_i, bed_s | bed_d, inject_q=entry),
        "D": fg.passed(net, d, bed_d, bed_s | bed_i, inject_q=entry),
    }

    def last_bed_at_arrival(s: int) -> dict[str, float]:
        e = seg_to_edge[s]
        if e < 0:
            return {"S": 0.0, "I": 0.0, "D": 0.0}
        result = {}
        for key, mask, others in (("S", bed_s, bed_i | bed_d), ("I", bed_i, bed_s | bed_d), ("D", bed_d, bed_s | bed_i)):
            result[key] = 1.0 if mask[s] else (0.0 if others[s] else float(last[key][d.tail[e]]))
        return result

    pathways: dict = {}
    for threshold in (20.0, 15.0, 24.0):
        per_threshold: dict = {}
        for kind, name in ((1, "feeding"), (2, "draining")):
            thin = tree & (net.kind == kind) & (diam < threshold)
            thick = tree & (net.kind == kind) & ~thin
            on_thick = np.zeros(n, bool)
            on_thick[net.a[thick]] = True
            on_thick[net.b[thick]] = True
            idx = np.flatnonzero(thin)
            # a thin part is cut from the thick vessel it leaves: each thin segment at a thick node is a root of its own
            pa, pb = net.a[idx].copy(), net.b[idx].copy()
            ra, rb = on_thick[pa], on_thick[pb]
            virtual = n + np.arange(len(idx))
            pa2 = np.where(ra, virtual, pa)
            pb2 = np.where(rb, virtual, pb)
            from scipy import sparse

            graph = sparse.coo_matrix((np.ones(len(idx), np.int8), (pa2, pb2)), shape=(n + len(idx), n + len(idx)))
            labels = csgraph.connected_components(graph, directed=False)[1]
            part_of_seg = labels[pa2]
            root_node = np.where(ra, pa, np.where(rb, pb, -1))
            rooted = root_node >= 0
            parts = part_of_seg[rooted]
            roots = root_node[rooted]
            part_of_node = np.full(n, -1)
            free_a, free_b = ~ra, ~rb
            part_of_node[pa[free_a]] = part_of_seg[free_a]
            part_of_node[pb[free_b]] = part_of_seg[free_b]
            mine = conn_kind == kind
            conn_part = np.where(mine & ~on_thick[conn_node], part_of_node[conn_node], -1)
            row: dict = {}
            for region, node_in, area in (("field", node_field, area_field), ("parafoveal_ring", node_ring, area_ring)):
                in_region = node_in[roots]
                region_parts = parts[in_region]
                classes: dict[str, int] = {}
                n_conn = []
                for part in region_parts:
                    c = np.flatnonzero(conn_part == part)
                    n_conn.append(len(c))
                    if kind == 1:
                        tos = set(conn_to[c]) & {"superficial", "intermediate", "deep"}
                        if not len(c):
                            label = "no connection"
                        elif "superficial" in tos:
                            label = "superficial (alone or with others)"
                        elif tos == {"intermediate"} or tos == {"intermediate", "deep"}:
                            label = "intermediate without superficial"
                        elif tos == {"deep"}:
                            label = "deep alone"
                        else:
                            label = "other"
                    else:
                        total = {"S": 0.0, "I": 0.0, "D": 0.0}
                        arriving = 0.0
                        for k in c:
                            q_in = -conn_out[k]
                            if not np.isfinite(q_in) or q_in <= 0:
                                continue
                            arriving += q_in
                            comp = last_bed_at_arrival(int(conn_seg[k]))
                            for key in total:
                                total[key] += q_in * comp[key]
                        if not len(c):
                            label = "no connection"
                        elif arriving <= 0:
                            label = "no blood arrives"
                        else:
                            label = "+".join(key for key in ("S", "I", "D") if total[key] >= 0.05 * arriving) or "blood of no bed"
                    classes[label] = classes.get(label, 0) + 1
                connected = sum(v for k, v in classes.items() if k != "no connection")
                row[region] = {
                    "pathways_per_mm2 (thin parts of the drawn trees, counted where they leave)": rate(len(region_parts), area),
                    "with_a_connection_per_mm2": rate(connected, area),
                    "pathways": int(len(region_parts)),
                    "by_class": classes,
                    "share_of_those_with_a_connection": {k: v / max(connected, 1) for k, v in classes.items() if k != "no connection"},
                    "connections_per_pathway_median": float(np.median(n_conn)) if n_conn else None,
                }
                on_thick_conn = mine & node_in[conn_node] & on_thick[conn_node]
                row[region]["connections_on_vessels_of_the_threshold_or_more_per_mm2"] = rate(on_thick_conn.sum(), area)
                unrooted = mine & node_in[conn_node] & ~on_thick[conn_node] & ~np.isin(conn_part, parts)
                row[region]["connections_on_thin_parts_whose_root_is_outside_the_network_per_mm2"] = rate(unrooted.sum(), area)
            if kind == 2:
                carried = [k for k in row["parafoveal_ring"]["by_class"] if "D" in k.split("+")]
                tot = sum(v for k, v in row["parafoveal_ring"]["by_class"].items() if k not in ("no connection", "no blood arrives"))
                row["parafoveal_ring"]["share_that_carries_blood_of_the_deep_bed"] = sum(row["parafoveal_ring"]["by_class"][k] for k in carried) / max(tot, 1)
            per_threshold[name] = row
        pathways[f"thinner_than_{threshold:g}um"] = per_threshold
    out["pathways"] = pathways

    # blood that reaches the veins, by the last bed it ran through
    venous = (conn_kind == 2) & node_field[conn_node] & (conn_out < 0)
    tot = {"S": 0.0, "I": 0.0, "D": 0.0}
    arriving = 0.0
    for k in np.flatnonzero(venous):
        q_in = -conn_out[k]
        comp = last_bed_at_arrival(int(conn_seg[k]))
        arriving += q_in
        for key in tot:
            tot[key] += q_in * comp[key]
    out["blood_reaching_the_drawn_veins_by_last_bed"] = {"superficial": tot["S"] / max(arriving, 1e-30), "intermediate": tot["I"] / max(arriving, 1e-30), "deep": tot["D"] / max(arriving, 1e-30), "through_no_bed": 1 - sum(tot.values()) / max(arriving, 1e-30)}

    # ------------------------------------------------------------- where blood enters the vessels that are not drawn
    q_in_node = np.bincount(d.head, weights=d.q, minlength=n)
    q_out_node = np.bincount(d.tail, weights=d.q, minlength=n)
    leave = np.maximum(q_in_node - q_out_node, 0.0)
    bed_at = np.full(n, -1)
    for b in (4, 0, 1, 2, 3):
        mb = ~tree & (w.bed_eff == b)
        bed_at[net.a[mb]] = b
        bed_at[net.b[mb]] = b
    art_node = (w.node_tree_kind & 1) > 0
    ven_node = (w.node_tree_kind & 2) > 0
    cut_end = (w.tree_degree == 0) & (w.degree == 1)
    off = (w.tree_degree == 0) & ~cut_end
    total_in = float(entry[node_field].sum())
    total_out = float(leave[node_field].sum())
    tiny = 1e-9  # mm^3/s = 0.001 pL/s
    out["where_blood_enters_and_leaves_the_vessels_that_are_not_drawn"] = {
        "entering_ul_min_per_mm2": UL_MIN * total_in / area_field,
        "share_entering_at_drawn_arteries": float(entry[node_field & art_node].sum() / max(total_in, 1e-30)),
        "share_entering_at_drawn_veins": float(entry[node_field & ven_node & ~art_node].sum() / max(total_in, 1e-30)),
        "share_appearing_at_nodes_off_the_drawn_vessels": float(entry[node_field & off].sum() / max(total_in, 1e-30)),
        "places_where_blood_appears_off_the_drawn_vessels": int((node_field & off & (entry > tiny)).sum()),
        "such_places_per_mm2": rate((node_field & off & (entry > tiny)).sum(), area_field),
        "appearing_by_bed_of_the_place": {nl.BEDS[b]: float(entry[node_field & off & (bed_at == b)].sum() / max(total_in, 1e-30)) for b in range(5)},
        "leaving_ul_min_per_mm2": UL_MIN * total_out / area_field,
        "share_leaving_at_drawn_veins": float(leave[node_field & ven_node].sum() / max(total_out, 1e-30)),
        "share_leaving_at_drawn_arteries": float(leave[node_field & art_node & ~ven_node].sum() / max(total_out, 1e-30)),
        "share_vanishing_at_nodes_off_the_drawn_vessels": float(leave[node_field & off].sum() / max(total_out, 1e-30)),
        "places_where_blood_vanishes_off_the_drawn_vessels": int((node_field & off & (leave > tiny)).sum()),
    }

    # ------------------------------------------------------------- supply of the deep bed
    e_seg = d.seg
    e3 = bed_d[e_seg]
    eI, eS = bed_i[e_seg], bed_s[e_seg]
    touch_i = np.zeros(n, bool)
    touch_i[net.a[bed_i]] = True
    touch_i[net.b[bed_i]] = True
    in_total = np.bincount(d.head, weights=d.q, minlength=n)
    out_total = np.bincount(d.tail, weights=d.q, minlength=n)
    in_non3 = np.bincount(d.head[~e3], weights=d.q[~e3], minlength=n)
    out3 = np.bincount(d.tail[e3], weights=d.q[e3], minlength=n)
    entering = np.where(in_total > 0, out3 * in_non3 / np.maximum(in_total, 1e-300), 0.0)
    p_icp_node = fg.passed(net, d, bed_i, inject_q=entry)
    add_level = touch_i[d.tail].astype(float)
    p_level_node = fg.propagate(net, d, add_level, 1.0 - add_level, inject_q=entry)
    add_z = np.where(touch_i[d.tail], 0.0, eS.astype(float))
    keep_z = np.where(touch_i[d.tail] | eS, 0.0, 1.0)
    z_node = fg.propagate(net, d, add_z, keep_z, inject_q=entry)
    off_tree_entry = (w.tree_degree == 0) & (entry > 0)
    from_nowhere_node = fg.propagate(net, d, np.zeros(len(d.seg)), np.ones(len(d.seg)), inject_q=entry, inject_value=off_tree_entry.astype(float))
    edge_icp = np.where(eI, 1.0, p_icp_node[d.tail])
    edge_level = np.where(touch_i[d.tail], 1.0, p_level_node[d.tail])
    edge_z = add_z + keep_z * z_node[d.tail]

    def arriving_mean(values: np.ndarray) -> np.ndarray:
        return np.bincount(d.head[~e3], weights=(d.q * values)[~e3], minlength=n) / np.maximum(in_non3, 1e-300)

    c_icp = arriving_mean(edge_icp)
    c_level = np.maximum(arriving_mean(edge_level), touch_i.astype(float))
    c_level = np.maximum(c_level, c_icp)
    c_z = arriving_mean(edge_z) * (1.0 - touch_i)
    c_direct = np.clip(1.0 - c_level - c_z, 0.0, 1.0)
    c_nowhere = arriving_mean(from_nowhere_node[d.tail])
    appearing = np.where(off_tree_entry & (out_total > 0), entry * out3 / np.maximum(out_total, 1e-300), 0.0)
    pick = node_field & (entering > 0)
    total_entering = entering[pick].sum()
    by_vessel = {}
    edge_class = np.where(tree[e_seg], "a drawn vessel", np.where(eI, "a vessel of the intermediate bed", np.where(eS, "a vessel of the superficial bed", np.where(net.kind[e_seg] == 3, "a connecting capillary", np.where(net.kind[e_seg] == 1, "a connecting arteriole", "a connecting venule")))))
    share_in = np.where(in_total > 0, out3 / np.maximum(in_total, 1e-300), 0.0)
    for label in np.unique(edge_class[~e3]):
        sel = ~e3 & (edge_class == label) & node_field[d.head]
        by_vessel[str(label)] = float((d.q[sel] * share_in[d.head[sel]]).sum() / max(total_entering, 1e-30))
    appearing_total = float(appearing[node_field].sum())
    out["supply_of_the_deep_bed"] = {
        "entering_through_vessels_ul_min_per_mm2": float(UL_MIN * total_entering / area_field),
        "appearing_in_the_deep_bed_at_nodes_that_no_vessel_feeds_ul_min_per_mm2": float(UL_MIN * appearing_total / area_field),
        "share_of_its_blood_that_appears_in_the_deep_bed_itself": appearing_total / max(appearing_total + total_entering, 1e-30),
        "share_of_the_blood_entering_through_vessels_that_appeared_at_a_node_off_the_drawn_vessels": float((entering[pick] * c_nowhere[pick]).sum() / max(total_entering, 1e-30)),
        "places_where_blood_appears_in_the_deep_bed_per_mm2": rate((node_field & (appearing > 1e-9)).sum(), area_field),
        "places_where_blood_enters_per_mm2": rate(pick.sum(), area_field),
        "share_through_vessels_of_the_intermediate_bed": float((entering[pick] * c_icp[pick]).sum() / max(total_entering, 1e-30)),
        "share_past_a_branch_point_at_the_level_of_the_intermediate_bed_only": float((entering[pick] * (c_level[pick] - c_icp[pick])).sum() / max(total_entering, 1e-30)),
        "share_from_the_superficial_bed_without_touching_the_intermediate": float((entering[pick] * c_z[pick]).sum() / max(total_entering, 1e-30)),
        "share_straight_from_a_drawn_vessel": float((entering[pick] * c_direct[pick]).sum() / max(total_entering, 1e-30)),
        "share_by_the_vessel_that_brings_it": by_vessel,
        "places_fed_mainly_straight_from_a_drawn_vessel_per_mm2": rate((pick & (c_direct > 0.5)).sum(), area_field),
        "places_fed_mainly_from_the_superficial_bed_per_mm2": rate((pick & (c_z > 0.5)).sum(), area_field),
    }

    # ------------------------------------------------------------- collecting venules of the deep bed
    in3 = np.bincount(d.head[e3], weights=d.q[e3], minlength=n)
    out_non3 = np.bincount(d.tail[~e3], weights=d.q[~e3], minlength=n)
    leaving = np.where(out_total > 0, in3 * out_non3 / np.maximum(out_total, 1e-300), 0.0)
    exit_lumen = np.zeros(n)
    np.maximum.at(exit_lumen, d.tail[~e3], diam[e_seg][~e3])
    exit_vein = np.zeros(n, bool)
    exit_vein[d.tail[~e3 & (net.kind[e_seg] == 2)]] = True
    exit_tree = np.zeros(n, bool)
    exit_tree[d.tail[~e3 & tree[e_seg]]] = True
    exits = leaving > 0
    venule = exits & exit_vein & (exit_lumen >= 10.0)
    total_leaving = leaving[node_field & exits].sum()
    deep_cap_len_field = float(len2[seg_field & bed_d].sum())
    collecting: dict = {
        "places_where_blood_leaves_the_deep_bed_per_mm2": rate((node_field & exits).sum(), area_field),
        "collecting_venules_per_mm2 (leaves through a vessel labelled vein of 10 um or more)": {"field": rate((node_field & venule).sum(), area_field), "parafoveal_ring": rate((node_ring & venule).sum(), area_ring)},
        "of_which_a_drawn_vein_directly_per_mm2": rate((node_field & venule & exit_tree).sum(), area_field),
        "per_mm2_by_lumen_of_the_leaving_vessel": {
            "under_10um": rate((node_field & exits & (exit_lumen < 10)).sum(), area_field),
            "10_to_14um": rate((node_field & exits & (exit_lumen >= 10) & (exit_lumen < 14)).sum(), area_field),
            "14um_or_more": rate((node_field & exits & (exit_lumen >= 14)).sum(), area_field),
        },
        "share_of_the_blood_leaving_through_collecting_venules": float(leaving[node_field & venule].sum() / max(total_leaving, 1e-30)),
        "share_leaving_through_vessels_under_10um": float(leaving[node_field & exits & (exit_lumen < 10)].sum() / max(total_leaving, 1e-30)),
        "lumen_um_of_collecting_venules": nl.weighted_stats(exit_lumen[node_field & venule], np.ones((node_field & venule).sum())) if (node_field & venule).any() else None,
        "deep_bed_length_per_collecting_venule_mm": deep_cap_len_field / max((node_field & venule).sum(), 1),
    }
    # how many vessels of the deep bed meet at the foot, and how many capillaries its converging venules gather
    in_start, in_count, by_head = d.in_start, d.in_count, d.by_head
    meet, gathered, tree_len, spokes_50 = [], [], [], []
    for foot in np.flatnonzero(node_field & venule):
        edges = by_head[in_start[foot] : in_start[foot] + in_count[foot]]
        meet.append(int(e3[edges].sum()))
        seen = {int(foot)}
        stack = [int(foot)]
        caps = 0
        length = 0.0
        while stack:
            node = stack.pop()
            edges = by_head[in_start[node] : in_start[node] + in_count[node]]
            for e in edges:
                if not e3[e]:
                    continue
                if net.kind[e_seg[e]] == 2:
                    length += len3[e_seg[e]]
                    t = int(d.tail[e])
                    if t not in seen:
                        seen.add(t)
                        stack.append(t)
                else:
                    caps += 1
        gathered.append(caps)
        tree_len.append(length)
        # vessels of the deep bed that cross a circle of 50 um about the foot
        ra = np.hypot(net.x[net.a] - net.x[foot], net.y[net.a] - net.y[foot])
        rb = np.hypot(net.x[net.b] - net.x[foot], net.y[net.b] - net.y[foot])
        spokes_50.append(int((bed_d & (np.minimum(ra, rb) < 0.05) & (np.maximum(ra, rb) >= 0.05)).sum()))
    if meet:
        collecting["vessels_of_the_deep_bed_that_meet_at_the_foot"] = {"mean": float(np.mean(meet)), "median": float(np.median(meet)), "min": int(np.min(meet)), "max": int(np.max(meet))}
        collecting["capillaries_gathered_by_the_venules_labelled_vein_that_run_to_the_foot"] = {"mean": float(np.mean(gathered)), "median": float(np.median(gathered)), "min": int(np.min(gathered)), "max": int(np.max(gathered))}
        collecting["length_of_those_venules_mm"] = {"mean": float(np.mean(tree_len)), "median": float(np.median(tree_len))}
        collecting["deep_vessels_crossing_a_circle_of_50um_about_the_foot"] = {"mean": float(np.mean(spokes_50)), "median": float(np.median(spokes_50))}
    # distance between neighbouring collecting venules
    feet = np.flatnonzero(node_field & venule)
    if len(feet) > 3:
        from scipy.spatial import cKDTree

        pts = np.column_stack([net.x[feet], net.y[feet]])
        dist, _ = cKDTree(pts).query(pts, k=2)
        collecting["nearest_neighbour_mm"] = {"mean": float(dist[:, 1].mean()), "median": float(np.median(dist[:, 1])), "cv": float(dist[:, 1].std() / dist[:, 1].mean())}
        collecting["share_within_60um_of_another"] = float((dist[:, 1] < 0.06).mean())
    out["collecting_venules_of_the_deep_bed"] = collecting

    # ------------------------------------------------------------- dead ends and components
    inner = (np.abs(net.x - cx) <= half - 0.02) & (np.abs(net.y - cy) <= half - 0.02)
    deg1 = w.degree == 1
    single = np.zeros(n, int) - 1
    single[net.a] = np.arange(m)
    single[net.b] = np.arange(m)
    blind = inner & deg1 & ~tree[single]
    tip_bare = inner & deg1 & tree[single]
    tips = inner & (w.tree_degree == 1)
    comp = csgraph.connected_components(nl.adjacency(net), directed=False)[1]
    has_a = np.zeros(comp.max() + 1, bool)
    has_v = np.zeros(comp.max() + 1, bool)
    has_a[comp[net.a[tree & (net.kind == 1)]]] = True
    has_v[comp[net.a[tree & (net.kind == 2)]]] = True
    seg_comp = comp[net.a]
    lacking = ~tree & seg_field & ~(has_a[seg_comp] & has_v[seg_comp])
    nothing = ~tree & seg_field & ~has_a[seg_comp] & ~has_v[seg_comp]
    lacking_components = np.unique(seg_comp[lacking])
    unsolved = ~tree & seg_field & (~np.isfinite(net.flow) | (net.flow == 0))
    out["dead_ends_and_components"] = {
        "blind_ends_of_vessels_not_drawn": int(blind.sum()),
        "blind_ends_per_mm2": rate(blind.sum(), area_field),
        "blind_ends_by_bed": {nl.BEDS[b]: int((blind & (net.bed[single] == b)).sum()) for b in range(5)},
        "tips_of_drawn_vessels_in_field": int(tips.sum()),
        "tips_of_drawn_vessels_with_nothing_attached": int(tip_bare.sum()),
        "share_of_tips_with_nothing_attached": float(tip_bare.sum() / max(tips.sum(), 1)),
        "isolated_nodes_in_table": int((w.degree == 0).sum()),
        "components": int(comp.max() + 1 - (w.degree == 0).sum()),
        "not_drawn_length_in_field_mm": float(len3[~tree & seg_field].sum()),
        "length_in_components_without_an_artery_or_without_a_vein_mm": float(len3[lacking].sum()),
        "share_of_length_in_such_components": float(len3[lacking].sum() / max(len3[~tree & seg_field].sum(), 1e-30)),
        "such_components": int(len(lacking_components)),
        "length_in_components_with_neither_mm": float(len3[nothing].sum()),
        "length_without_solved_flow_or_with_none_mm": float(len3[unsolved].sum()),
        "share_without_flow": float(len3[unsolved].sum() / max(len3[~tree & seg_field].sum(), 1e-30)),
    }

    # ------------------------------------------------------------- flow
    finite = np.isfinite(net.flow)
    net_flow = np.zeros(n)
    through = np.zeros(n)
    np.add.at(net_flow, net.b[finite], net.flow[finite])
    np.add.at(net_flow, net.a[finite], -net.flow[finite])
    np.add.at(through, net.b[finite], np.abs(net.flow[finite]))
    np.add.at(through, net.a[finite], np.abs(net.flow[finite]))
    unsolved_at = np.zeros(n, bool)
    unsolved_at[net.a[~finite]] = True
    unsolved_at[net.b[~finite]] = True
    rel = np.where(through > 0, np.abs(net_flow) / np.maximum(through / 2, 1e-300), 0.0)
    classes = {
        "junctions_and_bends_off_the_drawn_vessels": inner & (w.tree_degree == 0) & (w.degree >= 2) & ~unsolved_at & (through > 4e-9),
        "nodes_where_a_vessel_leaves_a_drawn_vessel": inner & att_node & ~unsolved_at & (through > 4e-9),
        "nodes_of_drawn_vessels_alone": inner & (w.tree_degree > 0) & ~att_node & (w.degree >= 2) & (through > 4e-9),
    }
    conservation = {}
    for name, sel in classes.items():
        conservation[name] = {
            "nodes": int(sel.sum()),
            "share_out_of_balance_by_more_than_1e-6": float((rel[sel] > 1e-6).mean()) if sel.any() else None,
            "share_out_of_balance_by_more_than_1_percent": float((rel[sel] > 0.01).mean()) if sel.any() else None,
            "share_out_of_balance_by_more_than_20_percent": float((rel[sel] > 0.2).mean()) if sel.any() else None,
            "largest": float(rel[sel].max()) if sel.any() else None,
            "median": float(np.median(rel[sel])) if sel.any() else None,
        }
    conservation["nodes_off_the_drawn_vessels_with_an_unsolved_vessel"] = int((inner & (w.tree_degree == 0) & unsolved_at).sum())
    out["conservation_at_nodes"] = conservation

    cap = net.capillary & ~w.connector & seg_field & finite
    speed = net.speed
    strand_ids, strand_inverse = np.unique(w.strand[cap], return_inverse=True)
    s_len = np.bincount(strand_inverse, weights=len3[cap])
    s_speed = np.bincount(strand_inverse, weights=(len3 * speed)[cap]) / s_len
    s_flow = np.bincount(strand_inverse, weights=(len3 * np.abs(net.flow))[cap]) / s_len
    s_diam = np.bincount(strand_inverse, weights=(len3 * diam)[cap]) / s_len
    s_bed = np.zeros(len(strand_ids), int)
    s_bed[strand_inverse] = w.bed_eff[cap]

    def speed_block(sel: np.ndarray) -> dict:
        if not sel.any():
            return {}
        v, length, q = s_speed[sel], s_len[sel], s_flow[sel]
        return {
            "vessels_between_junctions": int(sel.sum()),
            "speed_mm_s_mean_over_vessels": float(v.mean()),
            "speed_mm_s_median": float(np.median(v)),
            "sd_over_mean_of_speed": float(v.std() / v.mean()),
            "speed_mm_s_mean_by_length": float(np.average(v, weights=length)),
            "sd_over_mean_by_length": float(np.sqrt(np.average((v - np.average(v, weights=length)) ** 2, weights=length)) / np.average(v, weights=length)),
            "share_of_length_slower_than_mm_s": {str(t): float(length[v < t].sum() / length.sum()) for t in (0.01, 0.02, 0.05, 0.1)},
            "share_of_vessels_slower_than_mm_s": {str(t): float((v < t).mean()) for t in (0.01, 0.02, 0.05, 0.1)},
            "flow_pl_s_mean": float(1e6 * q.mean()),
            "flow_pl_s_median": float(1e6 * np.median(q)),
            "flow_pl_s_mean_by_length": float(1e6 * np.average(q, weights=length)),
            "transit_of_one_vessel_ms_median": float(1000 * np.median(length[v > 0] / v[v > 0])),
            "lumen_um_mean": float(np.average(s_diam[sel], weights=length)),
            "red_cell_speed_if_cells_fill_4p6um_mm_s_mean": float(np.mean(q / (np.pi * 0.0023**2))),
            "red_cell_speed_with_a_cell_free_layer_of_0p9um_mm_s_mean": float(np.mean(q / (np.pi * np.maximum(s_diam[sel] / 2000 - 0.0009, 0.0005) ** 2))),
            "share_of_length_with_that_red_cell_speed_under_0p05_mm_s": float(length[q / (np.pi * np.maximum(s_diam[sel] / 2000 - 0.0009, 0.0005) ** 2) < 0.05].sum() / length.sum()),
        }

    flow_out = {"capillaries_all_beds": speed_block(np.ones(len(strand_ids), bool))}
    for name, sel in (("superficial_and_nerve_fibre", s_bed <= 1), ("intermediate", s_bed == 2), ("deep", s_bed == 3)):
        flow_out[name] = speed_block(sel)
    upper = s_bed <= 2
    lower = s_bed == 3
    if upper.any() and lower.any():
        flow_out["speed_deep_over_superficial_and_intermediate"] = {
            "mean_over_vessels": float(s_speed[lower].mean() / s_speed[upper].mean()),
            "by_length": float(np.average(s_speed[lower], weights=s_len[lower]) / np.average(s_speed[upper], weights=s_len[upper])),
            "median": float(np.median(s_speed[lower]) / np.median(s_speed[upper])),
        }
    # near the fovea, where the sources measured (within 0.75 mm of the centre)
    r_seg = np.hypot(seg_mid_x, seg_mid_y)
    near = np.zeros(len(strand_ids), bool)
    near_mask = cap & (r_seg < 0.75)
    near[np.unique(strand_inverse[near_mask[cap]])] = True
    flow_out["capillaries_within_0.75mm_of_the_fovea"] = speed_block(near)
    out["capillary_flow"] = flow_out

    # the same statistics over every vessel labelled capillary (kind 3), connecting ones included
    lab = (net.kind == 3) & seg_field & finite
    if lab.any():
        v, length = speed[lab], len3[lab]
        out["capillaries_by_label_segments"] = {
            "speed_mm_s_mean_by_length": float(np.average(v, weights=length)),
            "speed_mm_s_median_by_length": float(nl.weighted_quantile(v, length, 0.5)[0]),
            "flow_pl_s_mean_by_length": float(1e6 * np.average(np.abs(net.flow[lab]), weights=length)),
            "share_of_length_slower_than_0.05": float(length[v < 0.05].sum() / length.sum()),
        }

    # pressure
    if net.pressure is not None:
        pr = net.pressure
        feed = (conn_kind == 1) & node_field[conn_node] & (conn_out > 0) & np.isfinite(pr[conn_node])
        drain = (conn_kind == 2) & node_field[conn_node] & (conn_out < 0) & np.isfinite(pr[conn_node])
        p_in = float(np.average(pr[conn_node[feed]], weights=conn_out[feed])) if feed.any() else None
        p_out = float(np.average(pr[conn_node[drain]], weights=-conn_out[drain])) if drain.any() else None
        cap_nodes = np.zeros(n, bool)
        cap_nodes[net.a[cap]] = True
        cap_nodes[net.b[cap]] = True
        cap_p = pr[cap_nodes & np.isfinite(pr)]
        downhill = np.isfinite(pr[net.a]) & np.isfinite(pr[net.b]) & finite & (net.flow != 0) & ~tree & seg_field
        against = downhill & (np.sign(net.flow) != np.sign(pr[net.a] - pr[net.b])) & (pr[net.a] != pr[net.b])
        out["pressure"] = {
            "at_the_places_where_blood_leaves_the_arteries_mmhg (flow-weighted)": p_in,
            "at_the_places_where_blood_enters_the_veins_mmhg (flow-weighted)": p_out,
            "drop_over_the_beds_mmhg": (p_in - p_out) if p_in is not None and p_out is not None else None,
            "arterial_places_mmhg_p5_p50_p95": np.quantile(pr[conn_node[feed]], [0.05, 0.5, 0.95]).tolist() if feed.any() else None,
            "venous_places_mmhg_p5_p50_p95": np.quantile(pr[conn_node[drain]], [0.05, 0.5, 0.95]).tolist() if drain.any() else None,
            "capillary_nodes_with_a_pressure_share": float(np.isfinite(pr[cap_nodes]).mean()),
            "capillary_nodes_mmhg_p5_p50_p95": np.quantile(cap_p, [0.05, 0.5, 0.95]).tolist() if len(cap_p) else None,
            "segments_checked_for_direction": int(downhill.sum()),
            "share_that_run_against_the_pressures_given": float(against.sum() / max(downhill.sum(), 1)),
        }

    # direction: does blood run from arteries to veins everywhere
    art = (conn_kind == 1) & node_field[conn_node]
    ven = (conn_kind == 2) & node_field[conn_node]
    kind_e = net.kind[e_seg]
    non_tree_e = ~tree[e_seg]
    # blood that passes from a vessel labelled vein into a vessel labelled capillary or artery, at nodes in the field
    in_vein = np.bincount(d.head[non_tree_e & (kind_e == 2)], weights=d.q[non_tree_e & (kind_e == 2)], minlength=n)
    out_not_vein = np.bincount(d.tail[non_tree_e & (kind_e != 2)], weights=d.q[non_tree_e & (kind_e != 2)], minlength=n)
    back = np.where(out_total > 0, in_vein * out_not_vein / np.maximum(out_total, 1e-300), 0.0)
    in_cap = np.bincount(d.head[non_tree_e & (kind_e == 3)], weights=d.q[non_tree_e & (kind_e == 3)], minlength=n)
    out_art = np.bincount(d.tail[non_tree_e & (kind_e == 1)], weights=d.q[non_tree_e & (kind_e == 1)], minlength=n)
    cap_to_art = np.where(out_total > 0, in_cap * out_art / np.maximum(out_total, 1e-300), 0.0)
    arterial_inflow = conn_out[art & (conn_out > 0)].sum()
    out["direction"] = {
        "nodes_on_or_behind_a_closed_circuit_of_flow (vessels that are not drawn)": int(len(d.in_cycle)),
        "nodes_on_or_behind_a_closed_circuit_of_flow (with the flows given to the drawn vessels)": int(len(d_all.in_cycle)),
        "connections_on_arteries_that_take_blood_from_the_bed": int((art & (conn_out < 0)).sum()),
        "their_share_of_connections_on_arteries": float((art & (conn_out < 0)).sum() / max(art.sum(), 1)),
        "their_flow_over_the_arterial_inflow": float(-conn_out[art & (conn_out < 0)].sum() / max(arterial_inflow, 1e-30)),
        "connections_on_veins_that_give_blood_to_the_bed": int((ven & (conn_out > 0)).sum()),
        "their_share_of_connections_on_veins": float((ven & (conn_out > 0)).sum() / max(ven.sum(), 1)),
        "their_flow_over_the_arterial_inflow": float(conn_out[ven & (conn_out > 0)].sum() / max(arterial_inflow, 1e-30)),
        "flow_from_vessels_labelled_vein_into_vessels_labelled_capillary_or_artery_over_inflow": float(back[node_field].sum() / max(arterial_inflow, 1e-30)),
        "flow_from_vessels_labelled_capillary_into_vessels_labelled_artery_over_inflow": float(cap_to_art[node_field].sum() / max(arterial_inflow, 1e-30)),
        "arterial_inflow_ul_min_per_mm2": float(UL_MIN * arterial_inflow / area_field),
        "venous_outflow_ul_min_per_mm2": float(-UL_MIN * conn_out[ven & (conn_out < 0)].sum() / area_field),
    }

    # way from the last vessel wider than 8 um, and junctions passed
    e_d = diam[e_seg]
    small = (e_d <= 8.0) & non_tree_e
    out_deg = np.bincount(d.tail, minlength=n)
    way_node = fg.propagate(net, d, np.where(small, len3[e_seg], 0.0), small.astype(float), inject_q=entry)
    junction_node = fg.propagate(net, d, np.where(small, (out_deg[d.tail] >= 2).astype(float), 0.0), small.astype(float), inject_q=entry)
    cap_e = small & cap[e_seg] & (r_seg[e_seg] < 0.75)
    cap_e_field = small & cap[e_seg]
    way_mid = way_node[d.tail] + 0.5 * len3[e_seg]
    junctions_mid = junction_node[d.tail] + (out_deg[d.tail] >= 2)
    # only capillaries on the arteriolar half of their way are comparable with a measurement from the arteriole: all are reported
    def way_block(sel: np.ndarray) -> dict:
        if not sel.any():
            return {}
        wts = len3[e_seg][sel]
        q5, q50, q95 = nl.weighted_quantile(1000 * way_mid[sel], wts, [0.05, 0.5, 0.95])
        return {"way_um_mean": float(np.average(1000 * way_mid[sel], weights=wts)), "way_um_median": float(q50), "way_um_p5": float(q5), "way_um_p95": float(q95), "junctions_passed_mean": float(np.average(junctions_mid[sel], weights=wts)), "junctions_passed_median": float(nl.weighted_quantile(junctions_mid[sel], wts, 0.5)[0])}

    out["way_from_the_last_vessel_wider_than_8um"] = {"capillaries_of_8um_or_less_within_0.75mm_of_the_fovea": way_block(cap_e), "in_the_field": way_block(cap_e_field)}
    # how much of the capillary length carries blood that came through a wider vessel, and total way in vessels of 8 um or less until the veins
    # vessels between junctions: length and length over chord
    both_ends = (w.strand_ends[strand_ids, 0] >= 0) & (w.strand_ends[strand_ids, 1] >= 0) & (w.strand_ends[strand_ids, 0] != w.strand_ends[strand_ids, 1])
    e0, e1 = w.strand_ends[strand_ids[both_ends], 0], w.strand_ends[strand_ids[both_ends], 1]
    whole = np.bincount(w.strand[~tree], weights=len3[~tree], minlength=w.strand.max() + 1)[strand_ids[both_ends]]
    chord = np.sqrt((net.x[e0] - net.x[e1]) ** 2 + (net.y[e0] - net.y[e1]) ** 2 + (net.depth[e0] - net.depth[e1]) ** 2)
    ok = chord > 0.005
    out["capillaries_between_junctions"] = {
        "vessels": int(both_ends.sum()),
        "length_um_mean": float(1000 * whole.mean()),
        "length_um_median": float(1000 * np.median(whole)),
        "length_um_sd": float(1000 * whole.std()),
        "length_um_p5_p95": (1000 * np.quantile(whole, [0.05, 0.95])).tolist(),
        "length_over_chord_mean": float((whole[ok] / chord[ok]).mean()),
        "length_over_chord_median": float(np.median(whole[ok] / chord[ok])),
        "share_longer_than_150um": float((whole > 0.15).mean()),
        "junctions_per_mm2_of_field (nodes where three or more vessels meet, not on drawn vessels)": rate((node_field & (w.degree >= 3) & (w.tree_degree == 0)).sum(), area_field),
        "share_of_junctions_with_four_or_more_vessels": float((node_field & (w.degree >= 4) & (w.tree_degree == 0)).sum() / max((node_field & (w.degree >= 3) & (w.tree_degree == 0)).sum(), 1)),
    }
    # flow division at junctions where one capillary feeds two (N2: 2.13 +- 1.13)
    in_deg = np.bincount(d.head, minlength=n)
    div = node_field & (in_deg == 1) & (out_deg == 2) & (w.tree_degree == 0)
    if div.any():
        order = np.argsort(d.tail, kind="stable")
        tails = d.tail[order]
        first = np.searchsorted(tails, np.flatnonzero(div))
        qa, qb = d.q[order][first], d.q[order][first + 1]
        small_parent = np.ones(len(first), bool)
        ratio = np.maximum(qa, qb) / np.maximum(np.minimum(qa, qb), 1e-300)
        da, db = diam[e_seg][order][first], diam[e_seg][order][first + 1]
        capj = (da < 10) & (db < 10)
        out["division_of_flow_where_one_vessel_feeds_two"] = {"junctions": int(capj.sum()), "larger_over_smaller_median": float(np.median(ratio[capj])), "larger_over_smaller_mean_of_those_under_20": float(ratio[capj & (ratio < 20)].mean()), "share_above_5": float((ratio[capj] > 5).mean())}
        del small_parent
    return out


def main() -> None:
    path = WORK / "m57.json"
    result = json.loads(path.read_text()) if path.exists() else {}
    names = [a for a in sys.argv[1:] if a.startswith("fovea") or a.startswith("disc") or a.startswith("temporal")] or ["fovea3_2001", "fovea3_57"]
    for design in [a for a in sys.argv[1:] if a in DESIGNS] or DESIGNS:
        result.setdefault(design, {})
        for name in names:
            net = nl.load(design, name)
            result[design][name] = measure(net)
            print(design, name, "done")
    path.write_text(json.dumps(nl.rounded(result), indent=1) + "\n")


if __name__ == "__main__":
    main()
