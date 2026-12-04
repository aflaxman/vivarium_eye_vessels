"""Flow in a delivered network by the solver and the boundary conditions that the specification
names (capillaries_spec.md, section 5.4; solver design/growth/proto/hemo.py, read, not copied).

    python flow_solve.py DESIGN NAME PREFIX OUT.json [--eye-cache DIR] [--save-flow PATH.npz]

What is taken from the network: geometry, lumens and labels of the vessels that are not drawn, and
the nodes at which they hang on drawn arteries and veins ("roots"). Its own flow, if it has one, is
not used (it is compared at the end where it exists). What is taken from the eye (grown with the
pinned engine, or read from a cache of grown eyes): the node table and the demand of the tissue
sites (`state["mesh"]["weight"]` at `state["pts"]`: what the specification calls `site_demand`).

Law (5.4): Poiseuille in every piece, in vivo viscosity of Pries and Secomb, plasma 1.2 cP,
discharge haematocrit 0.42 in the vessels of the node table and 0.36 in every other vessel, length
in space.

Boundary conditions (5.4)
- Venous roots hold the pressure of the venous tree: Poiseuille along the node table from 18 mmHg
  at the disc, with the flow of every venous segment = its `flow` of the node table scaled so that
  the eye carries its blood flow (the trait `blood_flow_ul_min` of the network; 44 uL/min x
  caliber^3 if the network names none). The pressure of a root between two nodes of the table is
  taken along the segment by its share of the length.
- Arterial roots receive a given inflow: the demand of the tissue. Demand per area: the demands
  of the tissue sites spread with a quartic kernel of 0.35 mm and scaled so that their sum over
  the eye is the blood flow of the eye (5.4, rules 1 and 4). The specification then hands the
  demand of a feeding cell to its roots through its plan of places and ties; a delivered network
  has no such plan, so here every arterial root receives the demand of the tissue that is nearer
  to it than to any other arterial root (on a grid of 20 um over what is saved). That is the one
  reading added by the judge; it is the same for every design.
- The drawn vessels are not part of the solve (their flows follow from the plan), as in 5.4.
- A vessel that runs out of what is saved ends there (no flow through the cut). So numbers are
  read in the middle: within 0.75 mm of the fovea and in the ring of 0.5 to 1.4 mm.

Reported per bed: speed of red cells (`abs(flow) / (pi (radius - 0.9 um)^2)`, the rule of the
exchange format) per vessel between junctions: median, mean, quartiles, SD over mean; the share of
the capillary length that runs below a tenth of the mean speed of its bed, and below 0.1 mm/s;
flow per capillary; pressures at the roots; what could not be solved and why.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import pickle
import time
from pathlib import Path

import numpy as np
from scipy import sparse
from scipy.sparse import csgraph
from scipy.spatial import cKDTree

import netlib as nl
import r2graph as rg
import wiring as wr

OCTA = Path(__file__).resolve().parents[4]
HEMO = OCTA / "design" / "growth" / "proto" / "hemo.py"
KERNEL = 0.35  # mm
GRID = 0.02  # mm
ARTERY_PRESSURE, VEIN_PRESSURE = 62.0, 18.0  # mmHg (appendix of the specification)
H_TREE, H_BED = 0.42, 0.36
CELL_FREE = 0.0009  # mm


def load_hemo():
    spec = importlib.util.spec_from_file_location("hemo_of_the_specification", HEMO)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def grown_eye(seed: int, cache: Path | None):
    if cache is not None and (cache / f"eye{seed}.pkl").exists():
        with open(cache / f"eye{seed}.pkl", "rb") as handle:
            return pickle.load(handle)
    from vivarium_eye_vessels.retina import network, plexus

    state = plexus.run(seed)
    nodes = network.vessel_network(state, seed)
    return state, nodes


def tree_pressures(hemo, table, blood_flow: float) -> tuple[np.ndarray, float]:
    """Pressure (mmHg) at every node of the node table, and mm^3/s per unit of its `flow`."""
    parent = table["parent"].to_numpy().astype(np.int64)
    ids = table.index.to_numpy()
    if not np.array_equal(ids, np.arange(len(ids))):
        raise ValueError("the node table is expected to be indexed 0 .. n-1")
    xy = table[["x", "y"]].to_numpy(float)
    radius = table["radius"].to_numpy(float)
    vtype = table["vtype"].to_numpy()
    flow = table["flow"].to_numpy(float)
    roots = parent < 0
    total = float(flow[roots & (vtype == 1)].sum())
    per_demand = blood_flow / total
    length = np.where(parent >= 0, np.hypot(*(xy - xy[np.maximum(parent, 0)]).T), 0.0)
    conduct = hemo.conductance(radius, np.maximum(length, 1e-5), H_TREE)
    drop = np.where(parent >= 0, flow * per_demand / conduct, 0.0) / hemo.MMHG
    fall = hemo.path_sum(parent, drop)
    return np.where(vtype == 1, ARTERY_PRESSURE - fall, VEIN_PRESSURE + fall), per_demand


def pressure_at(points: np.ndarray, table, pressure: np.ndarray, vtype_wanted: int) -> tuple[np.ndarray, np.ndarray]:
    """Tree pressure at points that lie on drawn vessels of one type: nearest segment of the node
    table of that type, pressure along it by the share of its length. Returns (pressure, distance
    from the point to that segment in mm)."""
    parent = table["parent"].to_numpy().astype(np.int64)
    xy = table[["x", "y"]].to_numpy(float)
    vtype = table["vtype"].to_numpy()
    child = np.flatnonzero((parent >= 0) & (vtype == vtype_wanted))
    a, b = xy[parent[child]], xy[child]
    mid = (a + b) / 2
    half = np.hypot(*(b - a).T) / 2
    tree = cKDTree(mid)
    reach = float(half.max()) + 0.02
    best = np.full(len(points), np.inf)
    value = np.full(len(points), np.nan)
    for i, p in enumerate(points):
        near = tree.query_ball_point(p, reach)
        if not near:
            _, k = tree.query(p)
            near = [int(k)]
        near = np.asarray(near)
        d = b[near] - a[near]
        ll = (d * d).sum(axis=1)
        t = np.clip(((p - a[near]) * d).sum(axis=1) / np.maximum(ll, 1e-18), 0.0, 1.0)
        dist = np.hypot(*(a[near] + t[:, None] * d - p).T)
        k = int(np.argmin(dist))
        best[i] = dist[k]
        c = child[near[k]]
        value[i] = pressure[parent[c]] + t[k] * (pressure[c] - pressure[parent[c]])
    return value, best


def demand_field(state: dict, per_demand: float, box: tuple[float, float, float, float]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Demand per area (mm^3/s per mm^2) on a grid over the box: site demands under the quartic kernel."""
    pts = np.asarray(state["pts"], float)
    weight = np.asarray(state["mesh"]["weight"], float) * per_demand
    x0, y0, x1, y1 = box
    gx = np.arange(x0 + GRID / 2, x1, GRID)
    gy = np.arange(y0 + GRID / 2, y1, GRID)
    X, Y = np.meshgrid(gx, gy)
    grid = np.column_stack([X.ravel(), Y.ravel()])
    near = (pts[:, 0] > x0 - KERNEL) & (pts[:, 0] < x1 + KERNEL) & (pts[:, 1] > y0 - KERNEL) & (pts[:, 1] < y1 + KERNEL)
    d = cKDTree(grid).sparse_distance_matrix(cKDTree(pts[near]), KERNEL, output_type="coo_matrix")
    kernel = 3.0 / (np.pi * KERNEL**2) * (1.0 - (d.data / KERNEL) ** 2) ** 2
    rho = np.bincount(d.row, kernel * weight[near][d.col], len(grid))
    return grid, rho, np.array([len(gx), len(gy)])


def summary(values: np.ndarray, weights: np.ndarray | None = None) -> dict:
    return rg.stats(values, weights)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("design")
    parser.add_argument("name")
    parser.add_argument("prefix")
    parser.add_argument("out")
    parser.add_argument("--eye-cache", default=None)
    parser.add_argument("--save-flow", default=None)
    args = parser.parse_args()
    start = time.time()
    hemo = load_hemo()
    net = nl.load(args.design, args.name, args.prefix)
    seed = int(net.meta["seed"])
    state, table = grown_eye(seed, Path(args.eye_cache) if args.eye_cache else None)
    traits = net.meta.get("traits") or {}
    if "blood_flow_ul_min" in traits:
        blood_flow = float(traits["blood_flow_ul_min"]) / 60.0
        flow_source = "trait blood_flow_ul_min of the network"
    else:
        blood_flow = 44.0 / 60.0 * float(state["anat"]["eye"]["caliber"]) ** 3
        flow_source = "44 uL/min x caliber^3 (the network names no blood flow)"
    tree_p, per_demand = tree_pressures(hemo, table, blood_flow)
    out: dict = {
        "network": {"design": args.design, "name": args.name, "prefix": str(args.prefix), "seed": seed},
        "blood_flow_of_the_eye_ul_min": 60 * blood_flow,
        "blood_flow_from": flow_source,
        "tree_pressures_mmhg": {
            "arterial_nodes_in_the_field_p5_median_p95": None,
            "venous_nodes_in_the_field_p5_median_p95": None,
        },
    }
    cx, cy = net.centre
    half = net.side / 2
    saved = half + net.margin
    tx, ty = table["x"].to_numpy(float), table["y"].to_numpy(float)
    t_in = (np.abs(tx - cx) <= half) & (np.abs(ty - cy) <= half)
    vt = table["vtype"].to_numpy()
    for name, k in (("arterial_nodes_in_the_field_p5_median_p95", 1), ("venous_nodes_in_the_field_p5_median_p95", 2)):
        if (t_in & (vt == k)).any():
            out["tree_pressures_mmhg"][name] = np.quantile(tree_p[t_in & (vt == k)], [0.05, 0.5, 0.95]).round(2).tolist()
    # ------------------------------------------------------------------ the graph of the solve
    w = wr.read(net)
    other = ~net.tree
    seg = np.flatnonzero(other)
    n = net.n_nodes
    touched = np.zeros(n, bool)
    touched[net.a[seg]] = True
    touched[net.b[seg]] = True
    on_art = (w.node_tree_kind & 1) > 0
    on_vein = (w.node_tree_kind & 2) > 0
    art_root = touched & on_art & ~on_vein
    vein_root = touched & on_vein
    out["roots"] = {
        "arterial": int(art_root.sum()),
        "venous": int(vein_root.sum()),
        "nodes_on_both_an_artery_and_a_vein": int((touched & on_art & on_vein).sum()),
        "arterial_per_mm2_of_what_is_saved": float(art_root.sum() / (2 * saved) ** 2),
        "venous_per_mm2_of_what_is_saved": float(vein_root.sum() / (2 * saved) ** 2),
    }
    # venous pressures
    v_nodes = np.flatnonzero(vein_root)
    v_pressure, v_dist = pressure_at(np.column_stack([net.x[v_nodes], net.y[v_nodes]]), table, tree_p, 2)
    a_nodes = np.flatnonzero(art_root)
    a_tree_pressure, a_dist = pressure_at(np.column_stack([net.x[a_nodes], net.y[a_nodes]]), table, tree_p, 1)
    out["roots"]["distance_of_roots_from_the_node_table_um_max (venous, arterial)"] = [float(1000 * v_dist.max()), float(1000 * a_dist.max())]
    # demand of the tissue to the arterial roots
    box = (cx - saved, cy - saved, cx + saved, cy + saved)
    grid, rho, _ = demand_field(state, per_demand, box)
    _, nearest = cKDTree(np.column_stack([net.x[a_nodes], net.y[a_nodes]])).query(grid)
    inflow_roots = np.bincount(nearest, rho * GRID * GRID, len(a_nodes))
    source = np.zeros(n)
    source[a_nodes] = inflow_roots
    in_field_grid = (np.abs(grid[:, 0] - cx) <= half) & (np.abs(grid[:, 1] - cy) <= half)
    ring_grid = (np.hypot(grid[:, 0], grid[:, 1]) >= 0.5) & (np.hypot(grid[:, 0], grid[:, 1]) < 1.4)
    out["demand"] = {
        "perfusion_ul_min_per_mm2: field proper, mean": float(60 * rho[in_field_grid].mean()),
        "perfusion_ul_min_per_mm2: ring 0.5 to 1.4 mm, mean": float(60 * rho[ring_grid].mean()) if ring_grid.any() else None,
        "inflow_per_arterial_root_pl_s": summary(1e6 * inflow_roots),
        "total_inflow_ul_min": float(60 * inflow_roots.sum()),
    }
    fixed = np.zeros(n, bool)
    fixed[v_nodes] = True
    fixed_value = np.zeros(n)
    fixed_value[v_nodes] = v_pressure
    a, b = net.a[seg], net.b[seg]
    length = np.maximum(net.length3[seg], 1e-6)
    mx, my = (net.x[a] + net.x[b]) / 2, (net.y[a] + net.y[b]) / 2
    seg_field = (np.abs(mx - cx) <= half) & (np.abs(my - cy) <= half)
    st = rg.strand_table(net, w)
    row = st.row_of_segment[seg]
    count = len(st.ids)
    r_strand = np.hypot(st.x, st.y)
    regions = {"within 0.75 mm of the fovea": r_strand < 0.75, "ring 0.5 to 1.4 mm": (r_strand >= 0.5) & (r_strand < 1.4)}
    # thin parts of the arterial tree (under 20 um): for the second case their roots share one pressure
    part, _ = wr.thin_subtrees(net, w, 1, 20.0)
    merged = np.arange(n)
    labels = part[a_nodes]
    for label in np.unique(labels[labels >= 0]):
        members = a_nodes[labels == label]
        merged[members] = members[0]

    def case(radius: np.ndarray, node_map: np.ndarray) -> tuple[dict, np.ndarray, np.ndarray]:
        block: dict = {}
        a2, b2 = node_map[a], node_map[b]
        source2 = np.bincount(node_map, source, n)
        g = hemo.conductance(radius, length, H_BED) * hemo.MMHG  # mm^3/s per mmHg
        pressure2, solved = hemo.solve(n, a2, b2, g, source2, fixed, fixed_value)
        pressure = pressure2[node_map]
        q = g * (pressure[a] - pressure[b])  # mm^3/s from a to b; NaN where not solved
        ok = np.isfinite(q)
        lost_inflow = float(source[art_root & ~np.isfinite(pressure)].sum())
        block["not_solved"] = {
            "share_of_the_length_not_drawn_in_the_field_proper": float(length[seg_field & ~ok].sum() / max(length[seg_field].sum(), 1e-12)),
            "length_mm": float(length[seg_field & ~ok].sum()),
            "arterial_roots_in_such_parts": int((art_root & ~np.isfinite(pressure)).sum()),
            "their_inflow_share": float(lost_inflow / max(source.sum(), 1e-30)),
        }
        # conservation at the free nodes of the solve
        net_out = np.bincount(a2[ok], q[ok], n) - np.bincount(b2[ok], q[ok], n)
        through = np.bincount(a2[ok], np.abs(q[ok]), n) + np.bincount(b2[ok], np.abs(q[ok]), n)
        free = solved & ~fixed
        busy = free & (through > 1e-12)
        block["conservation"] = {"largest_imbalance_over_throughput_at_a_free_node": float((np.abs(net_out[busy] - source2[busy]) / through[busy]).max()) if busy.any() else 0.0}
        taken = -net_out[v_nodes]  # what each venous root takes; negative: it gives blood to the bed
        inflow_solved = float(source2[solved].sum())
        block["venous_roots"] = {
            "delivered_to_the_veins_over_inflow": float(taken.sum() / max(inflow_solved, 1e-30)),
            "share_that_give_blood_to_the_bed": float((taken < -1e-9 * np.abs(taken).max()).mean()),
            "blood_given_by_veins_over_inflow": float(-taken[taken < 0].sum() / max(inflow_solved, 1e-30)),
        }
        pa = pressure[a_nodes]
        oka = np.isfinite(pa)
        # the venous pressure that a root drains to: that of the nearest venous root
        _, nearest_v = cKDTree(np.column_stack([net.x[v_nodes], net.y[v_nodes]])).query(np.column_stack([net.x[a_nodes], net.y[a_nodes]]))
        drop = pa - v_pressure[nearest_v]
        block["arterial_roots"] = {
            "solved_pressure_mmhg (weighted by inflow)": summary(pa[oka], inflow_roots[oka]),
            "highest_solved_pressure_mmhg": float(pa[oka].max()),
            "tree_pressure_there_mmhg (weighted by inflow)": summary(a_tree_pressure[oka], inflow_roots[oka]),
            "share_of_roots_whose_tree_pressure_lies_below_the_solved_one": float((a_tree_pressure[oka] < pa[oka]).mean()),
            "share_of_inflow_at_such_roots": float(inflow_roots[oka][a_tree_pressure[oka] < pa[oka]].sum() / max(inflow_roots[oka].sum(), 1e-30)),
            "solved_pressure_above_the_nearest_venous_root_mmhg (weighted by inflow)": summary(drop[oka], inflow_roots[oka]),
            "what_the_trees_leave_there_mmhg: tree pressure less the nearest venous root (weighted by inflow)": summary((a_tree_pressure - v_pressure[nearest_v])[oka], inflow_roots[oka]),
        }
        v_mean = np.abs(q) / (np.pi * radius**2)
        v_rbc = np.abs(q) / (np.pi * np.maximum(radius - CELL_FREE, 0.25 * radius) ** 2)
        weight = np.where(ok, length, 0.0)
        s_len = np.bincount(row, weight, count)
        s_q = np.bincount(row, np.where(ok, np.abs(q) * length, 0.0), count) / np.maximum(s_len, 1e-12)
        s_v = np.bincount(row, np.where(ok, v_mean * length, 0.0), count) / np.maximum(s_len, 1e-12)
        s_rbc = np.bincount(row, np.where(ok, v_rbc * length, 0.0), count) / np.maximum(s_len, 1e-12)
        s_lumen = 2000 * np.bincount(row, radius * length, count) / np.maximum(np.bincount(row, length, count), 1e-12)
        s_solved = s_len >= 0.999 * st.len3
        capillary = (st.lumen_um < 10.0) & s_solved & st.whole
        result: dict = {}
        for rname, rmask in regions.items():
            rows: dict = {}
            for bname, bmask in (("superficial", st.bed == 1), ("intermediate", st.bed == 2), ("deep", st.bed == 3), ("nerve fibre layer", st.bed == 0), ("three beds of the inner retina", np.isin(st.bed, (1, 2, 3))), ("all capillaries", np.ones(count, bool))):
                sel = capillary & rmask & bmask
                if sel.sum() < 20:
                    rows[bname] = {"vessels": int(sel.sum())}
                    continue
                v, L, qq, vm = s_rbc[sel], st.len3[sel], s_q[sel], s_v[sel]
                mean_lw = float(np.average(v, weights=L))
                rows[bname] = {
                    "vessels": int(sel.sum()),
                    "red_cell_speed_mm_s (per vessel)": summary(v),
                    "red_cell_speed_mm_s (by length)": summary(v, L),
                    "sd_over_mean_of_speed_per_vessel": float(v.std() / v.mean()),
                    "sd_over_mean_of_speed_by_length": float(np.sqrt(np.average((v - mean_lw) ** 2, weights=L)) / mean_lw),
                    "share_of_length_below_a_tenth_of_the_mean_speed": float(L[v < 0.1 * mean_lw].sum() / L.sum()),
                    "share_of_length_below_a_quarter_of_the_mean_speed": float(L[v < 0.25 * mean_lw].sum() / L.sum()),
                    "share_of_length_with_red_cells_below_0.1_mm_s": float(L[v < 0.1].sum() / L.sum()),
                    "share_of_length_with_red_cells_below_0.3_mm_s": float(L[v < 0.3].sum() / L.sum()),
                    "share_of_length_with_red_cells_above_3_mm_s": float(L[v > 3.0].sum() / L.sum()),
                    "speed_mean_over_the_lumen_mm_s (per vessel, mean)": float(vm.mean()),
                    "flow_pl_s (per vessel)": summary(1e6 * qq),
                    "lumen_um_mean": float(np.average(s_lumen[sel], weights=L)),
                }
            both = capillary & rmask & np.isin(st.bed, (1, 2))
            deep = capillary & rmask & (st.bed == 3)
            if both.sum() >= 20 and deep.sum() >= 20:
                rows["speed_in_the_deep_bed_over_that_in_the_two_beds_above (means by length)"] = float(np.average(s_rbc[deep], weights=st.len3[deep]) / np.average(s_rbc[both], weights=st.len3[both]))
            result[rname] = rows
        block["capillaries"] = result
        # what feeds and what drains the deep bed: flows through the vessels between beds at its nodes
        bed_s, kind_s, diam_s = net.bed[seg], net.kind[seg], 2000 * radius
        deep_node = np.zeros(n, bool)
        deep_node[a[bed_s == 3]] = True
        deep_node[b[bed_s == 3]] = True
        between = (bed_s == 4) & ok & seg_field
        into = np.concatenate([np.where(between & deep_node[a] & ~deep_node[b], -q, 0.0), np.where(between & deep_node[b] & ~deep_node[a], q, 0.0)])
        kind2 = np.concatenate([kind_s, kind_s])
        diam2 = np.concatenate([diam_s, diam_s])
        inflow = np.maximum(into, 0.0)
        outflow = np.maximum(-into, 0.0)
        direct = float(source[deep_node & art_root].sum())
        total_in = float(inflow.sum()) + direct
        if total_in > 0:
            block["deep_bed"] = {
                "inflow_share_through_vessels_between_beds_labelled_artery": float(inflow[kind2 == 1].sum() / total_in),
                "inflow_share_through_vessels_between_beds_labelled_capillary": float(inflow[kind2 == 3].sum() / total_in),
                "inflow_share_through_vessels_between_beds_labelled_vein": float(inflow[kind2 == 2].sum() / total_in),
                "inflow_share_straight_from_a_drawn_artery": direct / total_in,
                "outflow_share_through_veins_of_10um_and_more_between_beds (collecting venules)": float(outflow[(kind2 == 2) & (diam2 >= 10)].sum() / max(outflow.sum(), 1e-30)),
                "outflow_share_through_capillaries_between_beds": float(outflow[kind2 == 3].sum() / max(outflow.sum(), 1e-30)),
                "outflow_share_through_vessels_labelled_artery": float(outflow[kind2 == 1].sum() / max(outflow.sum(), 1e-30)),
                "inflow_ul_min_per_mm2_of_field": float(60 * total_in / net.side**2),
            }
        return block, q, pressure

    cases = {
        "A: the specification (inflow given at every arterial root; lumens as saved)": (net.radius[seg], np.arange(n)),
        "B: as A, but the roots of one thin part of the arterial tree (under 20 um) share one pressure": (net.radius[seg], merged),
        "C: as A, every vessel that is not drawn 6.5 um wide (the pattern alone)": (np.full(len(seg), 0.00325), np.arange(n)),
    }
    out["cases"] = {}
    q = pressure = None
    for name, (radius, node_map) in cases.items():
        block, q_case, p_case = case(radius, node_map)
        out["cases"][name] = block
        if q is None:
            q, pressure = q_case, p_case
    out["not_solved_why"] = "a part of the graph of vessels that are not drawn that touches no venous root has no pressure to stand on (5.4 fixes pressure only at venous roots)"
    out["seconds"] = round(time.time() - start, 1)
    # the network's own flow, where it has one
    own = net.flow[seg]
    if np.isfinite(own).any():
        own_s = np.bincount(row, np.where(np.isfinite(own), np.abs(own) * length, 0.0), count) / np.maximum(st.len3, 1e-12)
        own_rbc = own_s / (np.pi * np.maximum(st.lumen_um / 2000 - CELL_FREE, 0.25 * st.lumen_um / 2000) ** 2)
        sel = (st.lumen_um < 10.0) & st.whole & regions["ring 0.5 to 1.4 mm"] & np.isin(st.bed, (1, 2, 3))
        out["the_network's_own_flow (as saved by its maker)"] = {
            "red_cell_speed_mm_s (per vessel, ring, three beds)": summary(own_rbc[sel]),
            "sd_over_mean": float(own_rbc[sel].std() / own_rbc[sel].mean()),
            "share_of_length_below_a_tenth_of_the_mean_speed": float(st.len3[sel][own_rbc[sel] < 0.1 * np.average(own_rbc[sel], weights=st.len3[sel])].sum() / st.len3[sel].sum()),
            "flow_pl_s": summary(1e6 * own_s[sel]),
        }
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(nl.rounded(out, 5), indent=1) + "\n")
    if args.save_flow:
        np.savez_compressed(args.save_flow, segment=seg, flow=q, pressure=pressure)
    for name, block in out["cases"].items():
        ring3 = block["capillaries"]["ring 0.5 to 1.4 mm"].get("three beds of the inner retina", {})
        speed = ring3.get("red_cell_speed_mm_s (per vessel)", {})
        print(args.design, args.name, name[:1], "not solved", round(block["not_solved"]["share_of_the_length_not_drawn_in_the_field_proper"], 4), "| ring, three beds: red cells median", speed.get("median"), "mean", speed.get("mean"), "SD/mean", ring3.get("sd_over_mean_of_speed_per_vessel"), "below a tenth", ring3.get("share_of_length_below_a_tenth_of_the_mean_speed"), "flow pL/s", ring3.get("flow_pl_s (per vessel)", {}).get("mean"), "| root p", block["arterial_roots"]["solved_pressure_mmhg (weighted by inflow)"].get("mean"), "max", block["arterial_roots"]["highest_solved_pressure_mmhg"])
    print(out["seconds"], "s")


if __name__ == "__main__":
    main()
