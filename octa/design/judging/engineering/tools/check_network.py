"""Basic sanity of a network in the interchange format, the same checks for every design.

    python check_network.py DESIGN NAME [NAME ...]

reads <design>/networks/NAME and the grown eye of its seed (eyes/eye<seed>_full.pkl) and writes
<design>/logs/NAME.check.json. Checked inside the field proper (the margin is in the files but a
design need not finish it):

* numbers: finite positions, depths and lumens; ids in range; no segment of no length;
* the drawn vessels: every segment that a design labels as a vessel of the node table lies on a
  segment of the node table of its type and has its radius; all of the node table's length in
  the field is there;
* connection: every capillary hangs, through the network, on a drawn artery and on a drawn vein;
  no capillary ends blind;
* the avascular zone: no node inside the outline that the design itself records, none inside
  the zone of the engine;
* depth: nothing above the inner limiting membrane; lumens of a crossing artery and vein apart;
* flow: solved where a capillary is, balanced at the junctions.
"""

from __future__ import annotations

import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

import interchange as ix

HERE = Path(__file__).resolve().parent.parent
ARTERY, VEIN, CAPILLARY = 1, 2, 3
TREE_ROLE = 0  # all three designs give the vessels of the node table role 0
FAZ_LOBE_ORDERS = (3, 4)


def engine_outline(theta: np.ndarray, faz: dict) -> np.ndarray:
    shape = 1.0 + faz["oval"] * np.cos(2 * (theta - faz["axis"]))
    for order, (amplitude, phase) in zip(FAZ_LOBE_ORDERS, faz["lobes"]):
        shape = shape + amplitude * np.cos(order * theta + phase)
    return faz["radius"] * shape


def outline_radius(theta: np.ndarray, deg_mm: list) -> np.ndarray:
    table = np.asarray(deg_mm, dtype=float)
    order = np.argsort(table[:, 0] % 360.0)
    deg, r = table[order, 0] % 360.0, table[order, 1]
    return np.interp(np.degrees(theta) % 360.0, np.r_[deg[-1] - 360.0, deg, deg[0] + 360.0], np.r_[r[-1], r, r[0]])


def point_to_segments(p: np.ndarray, a: np.ndarray, b: np.ndarray) -> np.ndarray:
    ab = b - a
    t = np.clip(((p - a) * ab).sum(axis=1) / np.maximum((ab * ab).sum(axis=1), 1e-30), 0.0, 1.0)
    return np.linalg.norm(p - (a + t[:, None] * ab), axis=1)


def check(design: str, name: str) -> dict:
    prefix = HERE / design / "networks" / name
    nodes, segs, meta = ix.load(prefix)
    seed = int(meta["seed"])
    with open(HERE / "eyes" / f"eye{seed}_full.pkl", "rb") as handle:
        state, table = pickle.load(handle)
    (cx, cy), side = meta["field"]["centre"], float(meta["field"]["side"])
    out: dict = dict(design=design, name=name, seed=seed, centre=[cx, cy], side=side, nodes=int(len(nodes)), segments=int(len(segs)))

    x, y, depth = (nodes[k].to_numpy(dtype=float) for k in ("x", "y", "depth"))
    a, b = segs["a"].to_numpy(), segs["b"].to_numpy()
    radius = segs["radius"].to_numpy(dtype=float)
    kind, bed = segs["kind"].to_numpy(), segs["bed"].to_numpy()
    role = segs["role"].to_numpy() if "role" in segs else np.full(len(segs), -1)
    flow = segs["flow"].to_numpy(dtype=float)
    speed = segs["speed"].to_numpy(dtype=float)
    n = len(nodes)
    index_ok = bool(np.array_equal(nodes.index.to_numpy(), np.arange(n)))
    ids_ok = bool((a >= 0).all() and (b >= 0).all() and (a < n).all() and (b < n).all())
    xy = np.column_stack([x, y])
    xyz = np.column_stack([x, y, depth])
    length = np.linalg.norm(xyz[a] - xyz[b], axis=1)
    flat = np.linalg.norm(xy[a] - xy[b], axis=1)
    mid = 0.5 * (xy[a] + xy[b])
    half = side / 2
    in_field = (np.abs(mid[:, 0] - cx) <= half) & (np.abs(mid[:, 1] - cy) <= half)
    node_in_field = (np.abs(x - cx) <= half) & (np.abs(y - cy) <= half)
    inner = half - 0.2  # well inside the field
    in_core = (np.abs(mid[:, 0] - cx) <= inner) & (np.abs(mid[:, 1] - cy) <= inner)
    cap = kind == CAPILLARY
    tree = role == TREE_ROLE

    # ------------------------------------------------------------------ numbers
    pair = np.sort(np.column_stack([a, b]), axis=1)
    key = pair[:, 0].astype(np.int64) * n + pair[:, 1]
    used = np.zeros(n, bool)
    used[a] = True
    used[b] = True
    out["numbers"] = dict(
        node_index_is_0_to_n=index_ok,
        ids_in_range=ids_ok,
        nonfinite_node_values=int((~np.isfinite(xyz)).sum()),
        nonfinite_radius=int((~np.isfinite(radius)).sum()),
        radius_not_positive=int((radius <= 0).sum()),
        kinds=sorted(int(k) for k in np.unique(kind)),
        beds=sorted(int(k) for k in np.unique(bed)),
        self_loops=int((a == b).sum()),
        zero_length_segments=int((length < 1e-9).sum()),
        duplicate_segments=int(len(key) - len(np.unique(key))),
        unused_nodes=int((~used).sum()),
        longest_capillary_piece_um=float(1000 * length[cap].max()) if cap.any() else None,
        median_capillary_piece_um=float(1000 * np.median(length[cap])) if cap.any() else None,
        capillary_lumen_um=dict(zip(("min", "p1", "median", "p99", "max"), (float(v) for v in np.percentile(2000 * radius[cap], [0, 1, 50, 99, 100])))) if cap.any() else None,
        segments_in_field=int(in_field.sum()),
        capillary_length_in_field_mm_per_mm2=float(length[cap & in_field].sum() / side**2),
        length_in_field_by_bed_mm_per_mm2={int(k): float(length[cap & in_field & (bed == k)].sum() / side**2) for k in np.unique(bed)},
        vessel_length_in_field_by_kind_mm_per_mm2={int(k): float(length[in_field & (kind == k)].sum() / side**2) for k in np.unique(kind)},
        capillaries_wider_than_10um_share_of_length=float(length[cap & in_field & (2000 * radius > 10)].sum() / max(length[cap & in_field].sum(), 1e-12)),
        arteries_veins_not_of_node_table_share_of_vessel_length=float(length[in_field & ~cap & ~tree].sum() / max(length[in_field].sum(), 1e-12)),
    )

    # ------------------------------------------------------------------ the drawn vessels
    t_xy = table[["x", "y"]].to_numpy(dtype=float)
    t_parent = table["parent"].to_numpy()
    t_radius = table["radius"].to_numpy(dtype=float)
    t_type = table["vtype"].to_numpy()
    has = t_parent >= 0
    row_of = pd.Series(np.arange(len(table)), index=table.index.to_numpy())
    prow = np.where(has, row_of.reindex(np.where(has, t_parent, table.index[0])).to_numpy(), 0).astype(np.int64)
    child = np.flatnonzero(has)
    seg_a, seg_b = t_xy[prow[child]], t_xy[child]
    seg_mid = 0.5 * (seg_a + seg_b)
    seg_len = np.linalg.norm(seg_a - seg_b, axis=1)
    t_in = (np.abs(seg_mid[:, 0] - cx) <= half) & (np.abs(seg_mid[:, 1] - cy) <= half)
    drawn: dict = {}
    for vt in (ARTERY, VEIN):
        of_type = t_type[child] == vt
        mine = np.flatnonzero(tree & (kind == vt))
        entry = dict(
            node_table_length_in_field_mm=float(seg_len[of_type & t_in].sum()),
            network_length_in_field_mm=float(flat[mine][in_field[mine]].sum()),
            node_table_mean_radius_um=float(1000 * (seg_len * t_radius[child])[of_type & t_in].sum() / max(seg_len[of_type & t_in].sum(), 1e-12)),
            network_mean_radius_um=float(1000 * (flat * radius)[mine][in_field[mine]].sum() / max(flat[mine][in_field[mine]].sum(), 1e-12)),
        )
        if len(mine) and of_type.any():
            # every piece of the network lies on a segment of the node table and has its radius
            pick = np.flatnonzero(of_type)
            samples = cKDTree(seg_mid[pick])
            worst, wrong_radius = 0.0, 0
            for chunk in np.array_split(mine, max(len(mine) // 20000, 1)):
                m = 0.5 * (xy[a[chunk]] + xy[b[chunk]])
                _, near = samples.query(m, k=min(6, len(pick)))
                near = np.atleast_2d(near.T).T if near.ndim == 1 else near
                best = np.full(len(chunk), np.inf)
                best_radius = np.full(len(chunk), np.nan)
                for col in range(near.shape[1]):
                    j = pick[near[:, col]]
                    d = np.maximum.reduce([point_to_segments(p, seg_a[j], seg_b[j]) for p in (xy[a[chunk]], xy[b[chunk]], m)])
                    better = d < best
                    best = np.where(better, d, best)
                    best_radius = np.where(better, t_radius[child[j]], best_radius)
                worst = max(worst, float(best.max()))
                wrong_radius += int((np.abs(best_radius - radius[chunk]) > 1e-12).sum())
            entry["largest_distance_from_node_table_um"] = 1000 * worst
            entry["pieces_with_another_radius"] = wrong_radius
        entry["pieces"] = int(len(mine))
        drawn["artery" if vt == ARTERY else "vein"] = entry
    out["drawn_vessels"] = drawn

    # ------------------------------------------------------------------ connection
    graph = sparse.coo_matrix((np.ones(len(a)), (a, b)), shape=(n, n))
    count, label = connected_components(graph, directed=False)
    has_artery = np.zeros(count, bool)
    has_vein = np.zeros(count, bool)
    has_artery[label[a[tree & (kind == ARTERY)]]] = True
    has_vein[label[a[tree & (kind == VEIN)]]] = True
    seg_label = label[a]
    both = has_artery[seg_label] & has_vein[seg_label]
    one = has_artery[seg_label] ^ has_vein[seg_label]
    none = ~has_artery[seg_label] & ~has_vein[seg_label]
    degree = np.bincount(a, minlength=n) + np.bincount(b, minlength=n)
    blind_node = degree == 1
    cap_node = np.zeros(n, bool)
    cap_node[a[cap]] = True
    cap_node[b[cap]] = True
    tree_node = np.zeros(n, bool)
    tree_node[a[tree]] = True
    tree_node[b[tree]] = True
    node_core = (np.abs(x - cx) <= inner) & (np.abs(y - cy) <= inner)
    blind_cap = blind_node & cap_node & ~tree_node
    capf = cap & in_field
    total = max(float(length[capf].sum()), 1e-12)
    out["connection"] = dict(
        components=int(count),
        components_holding_capillaries_of_the_field=int(len(np.unique(seg_label[capf]))),
        capillary_length_on_artery_and_vein_share=float(length[capf & both].sum() / total),
        capillary_length_on_one_system_only_share=float(length[capf & one].sum() / total),
        capillary_length_on_neither_share=float(length[capf & none].sum() / total),
        capillary_segments_on_neither=int((capf & none).sum()),
        capillary_segments_on_one_only=int((capf & one).sum()),
        the_same_well_inside_the_field=dict(
            on_one_system_only_share=float(length[cap & in_core & one].sum() / max(length[cap & in_core].sum(), 1e-12)),
            on_neither_share=float(length[cap & in_core & none].sum() / max(length[cap & in_core].sum(), 1e-12)),
        ),
        blind_capillary_ends_in_field=int((blind_cap & node_in_field).sum()),
        blind_capillary_ends_well_inside=int((blind_cap & node_core).sum()),
        blind_ends_of_any_vessel_well_inside=int((blind_node & node_core).sum()),
        junction_degrees_of_capillary_nodes_in_field={int(k): int(v) for k, v in zip(*np.unique(degree[cap_node & node_in_field], return_counts=True))},
    )

    # ------------------------------------------------------------------ the avascular zone
    r_node = np.hypot(x, y)
    theta = np.arctan2(y, x)
    zone: dict = {}
    if "avascular_zone_outline_deg_mm" in meta:
        own = outline_radius(theta, meta["avascular_zone_outline_deg_mm"])
        table_ = np.asarray(meta["avascular_zone_outline_deg_mm"], dtype=float)
        th = np.radians(table_[:, 0])
        px, py = table_[:, 1] * np.cos(th), table_[:, 1] * np.sin(th)
        order = np.argsort(table_[:, 0] % 360.0)
        px, py = px[order], py[order]
        zone["outline_area_mm2"] = float(0.5 * abs(np.sum(px * np.roll(py, -1) - py * np.roll(px, -1))))
        zone["outline_mean_radius_mm"] = float(table_[:, 1].mean())
        beyond = r_node - own
        inside = used & (beyond < -0.002)  # more than 2 um inside the recorded outline
        zone["nodes_more_than_2um_inside_own_outline"] = int(inside.sum())
        zone["deepest_inside_own_outline_um"] = float(-1000 * beyond[used].min()) if used.any() else None
        seg_inside = inside[a] | inside[b]
        zone["segments_inside_own_outline_by_kind"] = {int(k): int((seg_inside & (kind == k)).sum()) for k in np.unique(kind)}
        zone["segments_inside_own_outline_by_bed"] = {int(k): int((seg_inside & (bed == k)).sum()) for k in np.unique(bed)}
        near_fovea = used & (r_node < 1.0)
        zone["nearest_node_to_the_fovea_mm"] = float(r_node[near_fovea].min()) if near_fovea.any() else None
        # the ring: how far outside the outline the innermost vessel lies, by direction
        if near_fovea.any():
            sector = np.floor(np.degrees(theta[near_fovea]) % 360.0 / 10.0).astype(int)
            innermost = np.full(36, np.inf)
            np.minimum.at(innermost, sector, beyond[near_fovea])
            zone["innermost_vessel_beyond_own_outline_um_by_10deg"] = dict(
                median=float(1000 * np.median(innermost)), largest=float(1000 * innermost.max()), smallest=float(1000 * innermost.min())
            )
    faz = state["anat"]["faz"]
    engine = engine_outline(theta, faz)
    zone["engine_zone_mean_radius_mm"] = float(faz["radius"])
    zone["nodes_inside_engine_zone_by_what"] = dict(
        drawn=int((used & tree_node & (r_node < engine)).sum()),
        other_arteries_veins=int(np.unique(np.r_[a[~cap & ~tree], b[~cap & ~tree]])[(r_node < engine)[np.unique(np.r_[a[~cap & ~tree], b[~cap & ~tree]])]].size) if (~cap & ~tree).any() else 0,
        capillary=int((used & cap_node & (r_node < engine)).sum()),
    )
    out["avascular_zone"] = zone

    # ------------------------------------------------------------------ depth
    node_radius = np.zeros(n)
    np.maximum.at(node_radius, a, radius)
    np.maximum.at(node_radius, b, radius)
    above = used & (depth - node_radius < 0)
    by_bed = {int(k): dict(zip(("p1", "median", "p99"), (float(1000 * v) for v in np.percentile(depth[np.unique(np.r_[a[cap & (bed == k)], b[cap & (bed == k)]])], [1, 50, 99])))) for k in np.unique(bed[cap])}
    crossings = av_crossings(xy, depth, a, b, radius, kind, tree, in_field)
    out["depth"] = dict(
        depth_range_um=[float(1000 * depth[used].min()), float(1000 * depth[used].max())],
        nodes_whose_lumen_is_above_the_inner_limiting_membrane=int(above.sum()),
        capillary_depth_um_by_bed=by_bed,
        drawn_vessel_depth_um=dict(zip(("p1", "median", "p99"), (float(1000 * v) for v in np.percentile(depth[tree_node], [1, 50, 99])))) if tree_node.any() else None,
        artery_vein_crossings_in_field=crossings,
    )

    # ------------------------------------------------------------------ flow
    finite = np.isfinite(flow)
    signed = np.where(finite, flow, 0.0)
    net = np.zeros(n)
    np.add.at(net, a, -signed)
    np.add.at(net, b, signed)
    through = np.zeros(n)
    np.add.at(through, a, np.abs(signed))
    np.add.at(through, b, np.abs(signed))
    all_solved = np.ones(n, bool)
    all_solved[a[~finite]] = False
    all_solved[b[~finite]] = False
    interior = used & all_solved & ~tree_node & (degree >= 2) & node_core & (through > 0)
    imbalance = np.abs(net[interior]) / np.maximum(0.5 * through[interior], 1e-30)
    expected = np.abs(flow) / (np.pi * radius**2)
    speed_ok = np.isclose(speed, expected, rtol=1e-9, atol=0.0) | (~np.isfinite(speed) & ~np.isfinite(expected))
    red_cell = np.abs(flow) / (np.pi * np.maximum(radius - 0.0009, 0.25 * radius) ** 2)
    capc = cap & in_core & finite
    weights = length[capc]
    out["flow"] = dict(
        capillary_segments_in_field_without_flow_value=int((capf & ~finite).sum()),
        capillary_length_in_field_without_flow_value_share=float(length[capf & ~finite].sum() / total),
        capillary_length_in_field_with_zero_flow_share=float(length[capf & finite & (np.abs(flow) == 0)].sum() / total),
        speed_is_flow_over_lumen_share=float(speed_ok.mean()),
        junctions_checked=int(interior.sum()),
        junction_imbalance_over_throughput=dict(zip(("median", "p99", "max"), (float(v) for v in np.percentile(imbalance, [50, 99, 100])))) if interior.any() else None,
        junctions_out_of_balance_by_more_than_1e_6=int((imbalance > 1e-6).sum()),
        capillary_bulk_speed_mm_s=weighted_summary(speed[capc], weights),
        capillary_red_cell_speed_mm_s=weighted_summary(red_cell[capc], weights),
        capillary_flow_pl_s=weighted_summary(1e6 * np.abs(flow[capc]), weights),
        capillary_length_slower_than_0p05_mm_s_share=float(weights[red_cell[capc] < 0.05].sum() / max(weights.sum(), 1e-12)),
        node_pressure_mmHg=dict(zip(("min", "median", "max"), (float(v) for v in np.nanpercentile(nodes["pressure"].to_numpy(dtype=float), [0, 50, 100])))) if "pressure" in nodes and np.isfinite(nodes["pressure"]).any() else None,
    )
    return out


def weighted_summary(values: np.ndarray, weights: np.ndarray) -> dict | None:
    if len(values) == 0:
        return None
    order = np.argsort(values)
    v, w = values[order], weights[order]
    cum = np.cumsum(w) / w.sum()
    mean = float((v * w).sum() / w.sum())
    sd = float(np.sqrt(((v - mean) ** 2 * w).sum() / w.sum()))
    return dict(mean=mean, sd_over_mean=sd / max(mean, 1e-30), median=float(v[np.searchsorted(cum, 0.5)]), p5=float(v[np.searchsorted(cum, 0.05)]), p95=float(v[min(np.searchsorted(cum, 0.95), len(v) - 1)]))


def av_crossings(xy, depth, a, b, radius, kind, tree, in_field) -> dict:
    """Where a drawn artery crosses a drawn vein in projection: are their lumens apart in depth?"""
    art = np.flatnonzero(tree & (kind == ARTERY) & in_field)
    ven = np.flatnonzero(tree & (kind == VEIN) & in_field)
    if len(art) == 0 or len(ven) == 0:
        return dict(crossings=0)
    a0, a1 = xy[a[art]], xy[b[art]]
    v0, v1 = xy[a[ven]], xy[b[ven]]
    reach = 0.5 * (np.linalg.norm(a1 - a0, axis=1).max() + np.linalg.norm(v1 - v0, axis=1).max()) + 1e-9
    near = cKDTree(0.5 * (v0 + v1)).query_ball_point(0.5 * (a0 + a1), reach)
    ia = np.repeat(np.arange(len(art)), [len(k) for k in near])
    if len(ia) == 0:
        return dict(crossings=0)
    iv = np.concatenate([np.asarray(k, dtype=np.int64) for k in near])
    d1, d2 = a1[ia] - a0[ia], v1[iv] - v0[iv]
    den = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]
    den = np.where(np.abs(den) < 1e-15, np.nan, den)
    w = v0[iv] - a0[ia]
    s = (w[:, 0] * d2[:, 1] - w[:, 1] * d2[:, 0]) / den
    t = (w[:, 0] * d1[:, 1] - w[:, 1] * d1[:, 0]) / den
    hit = (s >= 0) & (s < 1) & (t >= 0) & (t < 1)
    ia, iv, s, t = ia[hit], iv[hit], s[hit], t[hit]
    za = depth[a[art[ia]]] * (1 - s) + depth[b[art[ia]]] * s
    zv = depth[a[ven[iv]]] * (1 - t) + depth[b[ven[iv]]] * t
    ra, rv = radius[art[ia]], radius[ven[iv]]
    gap = np.abs(za - zv) - (ra + rv)
    both_wide = (2000 * ra >= 15) & (2000 * rv >= 15)
    return dict(
        crossings=int(len(ia)),
        between_two_vessels_of_15um_or_more=int(both_wide.sum()),
        artery_on_top_share=float((za < zv).mean()) if len(ia) else None,
        lumens_overlap=int((gap < 0).sum()),
        lumens_overlap_share=float((gap < 0).mean()) if len(ia) else None,
        lumens_overlap_between_two_of_15um_or_more=int((gap[both_wide] < 0).sum()),
        gap_um=dict(zip(("min", "median"), (float(1000 * v) for v in (gap.min(), np.median(gap))))) if len(ia) else None,
        deepest_lower_vessel_um=float(1000 * np.maximum(za + ra, zv + rv).max()) if len(ia) else None,
    )


if __name__ == "__main__":
    design = sys.argv[1]
    for name in sys.argv[2:]:
        result = check(design, name)
        (HERE / design / "logs" / f"{name}.check.json").write_text(json.dumps(result, indent=1, default=float) + "\n")
        print(json.dumps(result, indent=1, default=float))
