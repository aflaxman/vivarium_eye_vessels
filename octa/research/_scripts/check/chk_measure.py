"""Independent measurement of one eye: python chk_measure.py SEED [SEED ...]

Writes out/eye_<seed>.json. Everything is computed from the definitions of the report.
"""

from __future__ import annotations

import json
import sys
import time

import numpy as np
from scipy.spatial import cKDTree

import chk_lib as L
from vivarium_eye_vessels.retina import ARTERY, VEIN, geometry

NAME = {ARTERY: "artery", VEIN: "vein"}
OTHER = {ARTERY: VEIN, VEIN: ARTERY}


def whole_eye(net: L.Net) -> dict:
    return {
        "nodes": int(net.n),
        "length_mm": float(net.seg_len.sum()),
        "terminals_artery": int((net.terminal & (net.vtype == ARTERY)).sum()),
        "terminals_vein": int((net.terminal & (net.vtype == VEIN)).sum()),
        "min_diameter_um": float(net.seg_diam.min()),
        "max_diameter_um": float(net.seg_diam.max()),
        "segment_um_median": float(np.median(net.seg_len) * 1000),
        "segment_um_max": float(net.seg_len.max() * 1000),
        "z_values": sorted(set(np.unique(net.nodes["z"]).tolist())),
        "layer_values": sorted(set(np.unique(net.nodes["layer"]).tolist())),
        "link_values": sorted(set(np.unique(net.nodes["link"]).tolist())),
        "terminals_without_site": int((net.terminal & (net.site < 0)).sum()),
    }


def mesh_hops(state: dict, source: np.ndarray, limit: int = 12) -> np.ndarray:
    """Number of mesh edges from every site to the nearest site of ``source``."""
    nbr = state["mesh"]["nbr"]
    n = len(nbr)
    hops = np.where(source, 0, -1)
    frontier = source.copy()
    for step in range(1, limit + 1):
        reach = np.r_[frontier, False][nbr].any(axis=1) & (hops < 0)
        if not reach.any():
            break
        hops[reach] = step
        frontier = reach
    return hops


def terminals_and_nodes(net: L.Net, state: dict, field) -> dict:
    out: dict = {}
    pts = np.asarray(state["pts"], dtype=float)
    inside = L.in_field(net.xy, field)
    area = (2 * field[2]) ** 2
    out["area_mm2"] = area
    out["nodes_all"] = int(inside.sum())
    drawn_site = {}
    terminal_site = {}
    for v in (ARTERY, VEIN):
        of = net.vtype == v
        d = np.zeros(len(pts), bool)
        d[net.site[of & (net.site >= 0)]] = True
        drawn_site[v] = d
        t = np.zeros(len(pts), bool)
        t[net.site[of & net.terminal & (net.site >= 0)]] = True
        terminal_site[v] = t
    for v in (ARTERY, VEIN):
        name, o = NAME[v], OTHER[v]
        of = net.vtype == v
        term = np.flatnonzero(inside & of & net.terminal)
        out[f"terminals_{name}"] = int(len(term))
        out[f"nodes_{name}"] = int((inside & of).sum())
        out[f"branch_points_{name}"] = int((inside & of & net.branch).sum())
        out[f"terminal_diameter_um_{name}"] = L.pct(net.diam_um[term])
        out[f"terminal_flow_mm2_{name}"] = L.pct(net.flow[term])
        out[f"node_diameter_um_{name}"] = L.pct(net.diam_um[inside & of])
        # to the nearest terminal of the other system, anywhere in the eye
        other_terms = np.flatnonzero((net.vtype == o) & net.terminal)
        d_term = cKDTree(net.xy[other_terms]).query(net.xy[term])[0] * 1000.0
        out[f"{name}_terminal_to_other_terminal_um"] = L.pct(d_term)
        out[f"{name}_terminal_coincident_with_other_terminal_share"] = float((d_term < 1e-3).mean())
        # to the nearest vessel of the other system (exact distance to its segments)
        seg_other = net.seg_type == o
        d_vessel = L.SegmentSet(net.p0[seg_other], net.p1[seg_other]).distance(net.xy[term]) * 1000.0
        out[f"{name}_terminal_to_other_vessel_um"] = L.pct(d_vessel)
        # to the nearest other terminal of its own system
        own_terms = np.flatnonzero(of & net.terminal)
        d_own = cKDTree(net.xy[own_terms]).query(net.xy[term], k=2)[0][:, 1] * 1000.0
        out[f"{name}_terminal_to_own_terminal_um"] = L.pct(d_own)
        # from the growth state: is the site of the terminal a site of a drawn vessel of the other system
        sites = net.site[term]
        ok = sites >= 0
        out[f"{name}_terminal_on_other_vessel_site_share"] = float(drawn_site[o][sites[ok]].mean())
        out[f"{name}_terminal_on_other_terminal_site_share"] = float(terminal_site[o][sites[ok]].mean())
        hops = mesh_hops(state, drawn_site[o])[sites[ok]]
        out[f"{name}_terminal_mesh_hops_to_other_vessel_share"] = {
            str(k): float((hops == k).mean()) for k in range(4)
        }
    out["terminals_per_mm2"] = (out["terminals_artery"] + out["terminals_vein"]) / area
    return out


def tissue_grid(field, step: float = 0.01) -> np.ndarray:
    cx, cy, half = field
    n = int(round(2 * half / step))
    axis = (np.arange(n) + 0.5) * step - half
    gx, gy = np.meshgrid(cx + axis, cy + axis, indexing="xy")
    return np.column_stack([gx.ravel(), gy.ravel()])


def distance_map(net: L.Net, state: dict, field, sets: dict | None = None) -> dict:
    anat = state["anat"]
    grid = tissue_grid(field)
    disc = np.asarray(anat["disc"], dtype=float)
    on_disc = np.hypot(*(grid - disc).T) < float(anat["disc_radius"])
    in_faz = L.inside_faz(grid, anat["faz"])
    tissue = ~on_disc & ~in_faz
    if sets is None:
        sets = segment_sets(net)
    d_a, s_a = sets[ARTERY].distance(grid, return_segment=True)
    d_v, s_v = sets[VEIN].distance(grid, return_segment=True)
    d_a, d_v = d_a * 1000.0, d_v * 1000.0
    d_any = np.minimum(d_a, d_v)
    # wall: distance to the nearest centreline less the radius of that vessel
    r_a = sets["radius_um"][ARTERY][s_a]
    r_v = sets["radius_um"][VEIN][s_v]
    wall = np.where(d_a <= d_v, d_a - r_a, d_v - r_v)
    true_wall = np.minimum(d_a - r_a, d_v - r_v)
    out = {
        "faz_share_of_field": float(in_faz.mean()),
        "disc_share_of_field": float(on_disc.mean()),
        "tissue": {
            "any": L.pct(d_any[tissue]),
            "artery": L.pct(d_a[tissue]),
            "vein": L.pct(d_v[tissue]),
            "artery_plus_vein": L.pct((d_a + d_v)[tissue]),
            "wall_of_nearest_centreline_median": float(np.median(wall[tissue])),
            "nearest_wall_median": float(np.median(true_wall[tissue])),
            "share_farther_than_um": {
                str(t): float((d_any[tissue] > t).mean()) for t in (25, 50, 75, 100, 150)
            },
        },
        "whole_field": {"any": L.pct(d_any)},
    }
    return out


def segment_sets(net: L.Net) -> dict:
    sets: dict = {"radius_um": {}}
    for v in (ARTERY, VEIN):
        of = net.seg_type == v
        sets[v] = L.SegmentSet(net.p0[of], net.p1[of])
        sets["radius_um"][v] = net.seg_diam[of] / 2.0
    return sets


def length_density(net: L.Net, state: dict, field) -> dict:
    eye = state["anat"]["eye"]
    area = (2 * field[2]) ** 2
    clipped = L.clipped_length(net.p0, net.p1, field)
    by_mid = np.where(L.in_field((net.p0 + net.p1) / 2, field), net.seg_len, 0.0)
    average = net.seg_diam / eye["caliber"] / np.where(net.seg_type == VEIN, eye["vein_to_artery"], 1.0)
    out: dict = {"as_drawn": {}, "average_calibers": {}}
    for name, lo, hi in L.CLASSES:
        cls = (net.seg_diam >= lo) & (net.seg_diam < hi)
        out["as_drawn"][name] = {
            "all": float(clipped[cls].sum() / area),
            "artery": float(clipped[cls & (net.seg_type == ARTERY)].sum() / area),
            "vein": float(clipped[cls & (net.seg_type == VEIN)].sum() / area),
        }
        cls_avg = (average >= lo) & (average < hi)
        out["average_calibers"][name] = float(clipped[cls_avg].sum() / area)
    out["total"] = {
        "all": float(clipped.sum() / area),
        "artery": float(clipped[net.seg_type == ARTERY].sum() / area),
        "vein": float(clipped[net.seg_type == VEIN].sum() / area),
        "all_by_segment_middle": float(by_mid.sum() / area),
    }
    out["lumen_area_share"] = float((clipped * net.seg_diam / 1000.0).sum() / area)
    out["lumen_area_share_average_calibers"] = float((clipped * average / 1000.0).sum() / area)
    return out


# ----------------------------------------------------------------------------
# crossings of arterial with venous centrelines
# ----------------------------------------------------------------------------
def proper_crossings(a0, a1, b0, b1):
    """Pairs (i, j) and points where segment a_i and segment b_j cross in their interiors."""
    if len(a0) == 0 or len(b0) == 0:
        return np.zeros(0, int), np.zeros(0, int), np.zeros((0, 2))
    half_a = np.hypot(*(a1 - a0).T) / 2
    half_b = np.hypot(*(b1 - b0).T) / 2
    tree = cKDTree((b0 + b1) / 2)
    near = tree.query_ball_point((a0 + a1) / 2, half_a + half_b.max() + 1e-9)
    i = np.repeat(np.arange(len(a0)), [len(f) for f in near])
    if len(i) == 0:
        return np.zeros(0, int), np.zeros(0, int), np.zeros((0, 2))
    j = np.concatenate([np.asarray(f, dtype=np.int64) for f in near])
    r = a1[i] - a0[i]
    s = b1[j] - b0[j]
    w = b0[j] - a0[i]
    denom = r[:, 0] * s[:, 1] - r[:, 1] * s[:, 0]
    ok = np.abs(denom) > 1e-18
    safe = np.where(ok, denom, 1.0)
    t = (w[:, 0] * s[:, 1] - w[:, 1] * s[:, 0]) / safe
    u = (w[:, 0] * r[:, 1] - w[:, 1] * r[:, 0]) / safe
    hit = ok & (t > 0) & (t < 1) & (u > 0) & (u < 1)
    return i[hit], j[hit], a0[i[hit]] + t[hit, None] * r[hit]


def crossings(net: L.Net, state: dict, fields: dict, rng: np.random.Generator) -> dict:
    a = net.seg_type == ARTERY
    v = net.seg_type == VEIN
    i, j, pts = proper_crossings(net.p0[a], net.p1[a], net.p0[v], net.p1[v])
    da, dv = net.seg_diam[a][i], net.seg_diam[v][j]
    thinner = np.minimum(da, dv)
    out: dict = {"whole_eye_proper": int(len(i))}
    # the same with every node moved by a nanometre in a random direction: a crossing through
    # a shared point is then counted once, a vessel that ends on another one in half the cases
    counts = []
    for _ in range(5):
        jitter = rng.normal(0.0, 1e-6, net.xy.shape)
        xy = net.xy + jitter
        p0, p1 = xy[net.parent[net.seg_node]], xy[net.seg_node]
        counts.append(len(proper_crossings(p0[a], p1[a], p0[v], p1[v])[0]))
    out["whole_eye_jittered_1nm"] = counts
    # coincidences: arterial nodes within 1 nm of a venous node
    an, vn = np.flatnonzero(net.vtype == ARTERY), np.flatnonzero(net.vtype == VEIN)
    d, k = cKDTree(net.xy[vn]).query(net.xy[an])
    close = d < 1e-6
    ta, tv = net.terminal[an[close]], net.terminal[vn[k[close]]]
    out["coincident_nodes"] = {
        "all": int(close.sum()),
        "terminal_on_terminal": int((ta & tv).sum()),
        "terminal_on_passing": int((ta ^ tv).sum()),
        "passing_on_passing": int((~ta & ~tv).sum()),
    }
    out["fields"] = {}
    for name, field in fields.items():
        inside = L.in_field(pts, field)
        area = (2 * field[2]) ** 2
        out["fields"][name] = {
            "crossings_proper": int(inside.sum()),
            "per_mm2": float(inside.sum() / area),
            "thinner_lt15": int((inside & (thinner < 15)).sum()),
            "thinner_15to30": int((inside & (thinner >= 15) & (thinner < 30)).sum()),
            "both_ge30": int((inside & (thinner >= 30)).sum()),
            "both_lt15": int((inside & (np.maximum(da, dv) < 15)).sum()),
        }
    return out


def lumen_overlap(net: L.Net, fields: dict) -> dict:
    """Share of the arterial length (inside each field) whose lumen overlaps a venous lumen
    in projection: a point of the arterial centreline is closer to a venous centreline than
    the sum of the two radii."""
    a = np.flatnonzero(net.seg_type == ARTERY)
    v = np.flatnonzero(net.seg_type == VEIN)
    spacing = 0.002
    pieces = np.maximum(np.ceil(net.seg_len[a] / spacing), 1).astype(np.int64)
    seg = np.repeat(np.arange(len(a)), pieces)
    first = np.cumsum(pieces) - pieces
    frac = (np.arange(len(seg)) - first[seg] + 0.5) / pieces[seg]
    pts = net.p0[a][seg] + frac[:, None] * (net.p1[a][seg] - net.p0[a][seg])
    weight = (net.seg_len[a] / pieces)[seg]
    r_a = net.seg_diam[a][seg] / 2000.0
    overlap = np.zeros(len(pts), bool)
    r_v = net.seg_diam[v] / 2000.0
    edges = [0, 0.006, 0.008, 0.011, 0.015, 0.022, 0.035, 0.055, 0.09, 1.0]
    for lo, hi in zip(edges[:-1], edges[1:]):
        cls = (r_v >= lo) & (r_v < hi)
        if not cls.any():
            continue
        s = L.SegmentSet(net.p0[v][cls], net.p1[v][cls])
        d, which = s.distance(pts, return_segment=True)
        overlap |= d < r_a + r_v[cls][which]
    out = {}
    for name, field in fields.items():
        inside = L.in_field(pts, field)
        out[name] = float(weight[inside & overlap].sum() / weight[inside].sum())
    out["whole_eye"] = float(weight[overlap].sum() / weight.sum())
    return out


# ----------------------------------------------------------------------------
# the growth state
# ----------------------------------------------------------------------------
def state_measures(net: L.Net, state: dict, fields: dict) -> dict:
    pts = np.asarray(state["pts"], dtype=float)
    mesh = state["mesh"]
    n = len(pts)
    anat = state["anat"]
    trees = state["trees"]
    out: dict = {"sites": int(n)}
    ax, ay = state["params"]["fine_axes"]
    in_ellipse = (pts[:, 0] / ax) ** 2 + (pts[:, 1] / ay) ** 2 <= 1.0
    out["sites_in_fine_ellipse"] = int(in_ellipse.sum())
    out["sites_on_nerve_head"] = int(mesh["is_disc"].sum())
    out["nbr_shape"] = list(mesh["nbr"].shape)
    out["neighbours_per_site_mean"] = float((mesh["nbr"] >= 0).sum(axis=1).mean())
    src, dst = mesh["src"], mesh["dst"]
    once = src < dst
    e0, e1 = src[once], dst[once]
    e_len = np.hypot(*(pts[e0] - pts[e1]).T)
    out["mesh_edges"] = int(len(e0))
    out["total_demand_mm2"] = float(mesh["weight"].sum())
    out["weight_values_imaged"] = float(np.median(mesh["weight"][np.hypot(*pts.T) < 7.0]))
    out["all_sites_attached"] = bool(all(trees[v].attached.all() for v in (ARTERY, VEIN)))
    out["state_keys"] = sorted(state.keys())

    drawn = {}
    node_at = {}
    for v in (ARTERY, VEIN):
        of = (net.vtype == v) & (net.site >= 0)
        d = np.zeros(n, bool)
        d[net.site[of]] = True
        drawn[v] = d
        where = np.full(n, -1, dtype=np.int64)
        where[net.site[of]] = np.flatnonzero(of)
        node_at[v] = where
        out[f"sites_drawn_{NAME[v]}"] = int(d.sum())
        out[f"site_nodes_unique_{NAME[v]}"] = bool(len(np.unique(net.site[of])) == of.sum())

    # channels below q_min: perfused channels (par[i], i) that the node table does not draw
    below = {}
    hops_up = {}
    path_up = {}
    feeder = {}
    for v in (ARTERY, VEIN):
        tree = trees[v]
        par = np.asarray(tree.par)
        channel = tree.attached & (par >= 0) & ~drawn[v]
        below[v] = channel
        length = np.where(par >= 0, np.hypot(*(pts - pts[np.maximum(par, 0)]).T), 0.0)
        flow = np.asarray(tree.flow)
        d_um = geometry.diameter_um(flow[channel], v, geometry._of_eye(geometry.parameters(), anat))
        d_avg = geometry.diameter_um(flow[channel], v, geometry.parameters())
        # channels between a site and the first drawn site towards the root
        hops = np.zeros(n, dtype=np.int64)
        dist = np.zeros(n)
        cur = np.arange(n)
        active = ~drawn[v][cur]
        for _ in range(64):
            if not active.any():
                break
            step_len = np.where(active, length[cur], 0.0)
            dist += step_len
            hops += active
            cur = np.where(active, np.maximum(par[cur], 0), cur)
            active = active & ~drawn[v][cur] & (par[cur] >= 0)
            # a site whose walk has arrived at a drawn site stops
            active &= ~drawn[v][cur]
        hops_up[v], path_up[v], feeder[v] = hops, dist, cur
        behind = hops[np.maximum(par, 0)][channel]  # channels between the upstream end and a vessel
        out[f"channels_below_q_min_{NAME[v]}"] = {
            "count": int(channel.sum()),
            "share_of_sites": float(channel.mean()),
            "length_mm": float(length[channel].sum()),
            "flow_mm2": {
                "min": float(flow[channel].min()),
                "median": float(np.median(flow[channel])),
                "max": float(flow[channel].max()),
            },
            "diameter_um_this_eye": {
                "min": float(d_um.min()),
                "median": float(np.median(d_um)),
                "max": float(d_um.max()),
            },
            "diameter_um_average_eye_median": float(np.median(d_avg)),
            "length_um": {
                "p10": float(np.percentile(length[channel], 10) * 1000),
                "median": float(np.median(length[channel]) * 1000),
                "p90": float(np.percentile(length[channel], 90) * 1000),
            },
            "hang_directly_on_vessel_share": float((behind == 0).mean()),
            "behind_one_channel_share": float((behind == 1).mean()),
            "further_back_share": float((behind >= 2).mean()),
            "max_channels_to_vessel": int(hops.max()),
        }

    # edges: which hold what
    key = e0.astype(np.int64) * n + e1

    def edge_flag(sel: np.ndarray, par: np.ndarray) -> np.ndarray:
        i = np.flatnonzero(sel)
        k = np.minimum(i, par[i]).astype(np.int64) * n + np.maximum(i, par[i])
        return np.isin(key, k)

    holds = {}
    for v in (ARTERY, VEIN):
        par = np.asarray(trees[v].par)
        holds[(v, "vessel")] = edge_flag(trees[v].attached & (par >= 0) & drawn[v], par)
        holds[(v, "below")] = edge_flag(below[v], par)
    any_vessel = holds[(ARTERY, "vessel")] | holds[(VEIN, "vessel")]
    any_channel = any_vessel | holds[(ARTERY, "below")] | holds[(VEIN, "below")]
    both = (holds[(ARTERY, "vessel")] | holds[(ARTERY, "below")]) & (
        holds[(VEIN, "vessel")] | holds[(VEIN, "below")]
    )

    faz_area = L.faz_area(anat["faz"])
    out["fields"] = {}
    for name, field in fields.items():
        area = (2 * field[2]) ** 2
        inside = L.in_field(pts, field)
        f: dict = {"sites": int(inside.sum()), "sites_on_disc": int((inside & mesh["is_disc"]).sum())}
        faz_in = faz_area if name.startswith("fovea") else 0.0
        f["sites_per_mm2_outside_faz"] = float(inside.sum() / (area - faz_in))
        rho = f["sites_per_mm2_outside_faz"]
        f["lattice_spacing_um"] = float(np.sqrt(2.0 / (np.sqrt(3.0) * rho)) * 1000)
        nearest = cKDTree(pts).query(pts[inside], k=2)[0][:, 1]
        f["nearest_site_um_median"] = float(np.median(nearest) * 1000)
        mid_in = L.in_field((pts[e0] + pts[e1]) / 2, field)
        f["mesh_edges"] = int(mid_in.sum())
        f["mesh_edge_um"] = {
            "p10": float(np.percentile(e_len[mid_in], 10) * 1000),
            "median": float(np.median(e_len[mid_in]) * 1000),
            "p90": float(np.percentile(e_len[mid_in], 90) * 1000),
        }
        f["all_edges_mm_per_mm2"] = float(e_len[mid_in].sum() / area)
        f["all_edges_mm_per_mm2_outside_faz"] = float(e_len[mid_in].sum() / (area - faz_in))
        f["vessel_edges_mm_per_mm2"] = float(e_len[mid_in & any_vessel].sum() / area)
        f["channel_edges_mm_per_mm2"] = float(e_len[mid_in & any_channel].sum() / area)
        f["share_of_edges_with_channel"] = float(any_channel[mid_in].mean())
        f["share_of_edges_both_systems"] = float(both[mid_in].mean())
        f["share_of_edges_without_channel"] = float((~any_channel)[mid_in].mean())
        for v in (ARTERY, VEIN):
            f[f"share_edges_{NAME[v]}_vessel"] = float(holds[(v, "vessel")][mid_in].mean())
            f[f"share_edges_{NAME[v]}_below"] = float(holds[(v, "below")][mid_in].mean())
            f[f"sites_on_drawn_{NAME[v]}_share"] = float(drawn[v][inside].mean())
            f[f"channels_to_{NAME[v]}_share"] = {
                str(k): float((hops_up[v][inside] == k).mean()) for k in range(4)
            }
            f[f"feeder_diameter_um_{NAME[v]}"] = {
                "median": float(np.median(net.diam_um[node_at[v][feeder[v][inside]]])),
                "p90": float(np.percentile(net.diam_um[node_at[v][feeder[v][inside]]], 90)),
            }
        f["sites_on_both_share"] = float((drawn[ARTERY] & drawn[VEIN])[inside].mean())
        f["sites_on_neither_share"] = float((~drawn[ARTERY] & ~drawn[VEIN])[inside].mean())
        path = (path_up[ARTERY] + path_up[VEIN])[inside] * 1000
        f["arteriole_site_venule_path_um"] = L.pct(path)
        na = node_at[ARTERY][feeder[ARTERY][inside]]
        nv = node_at[VEIN][feeder[VEIN][inside]]
        straight = np.hypot(*(net.xy[na] - net.xy[nv]).T) * 1000
        f["feeding_to_draining_node_um"] = L.pct(straight)
        out["fields"][name] = f

    # displacement of the drawn nodes from their tissue sites
    at_site = net.site >= 0
    shift = np.hypot(*(net.xy[at_site] - pts[net.site[at_site]]).T) * 1000
    diam = net.diam_um[at_site]
    out["nodes_at_sites"] = int(at_site.sum())
    out["nodes_inserted"] = int((~at_site).sum())
    out["displacement_um"] = {}
    for name, lo, hi in L.CLASSES:
        cls = (diam >= lo) & (diam < hi)
        out["displacement_um"][name] = {
            "median": float(np.median(shift[cls])),
            "p90": float(np.percentile(shift[cls], 90)),
            "max": float(shift[cls].max()),
            "n": int(cls.sum()),
        }
    term = net.terminal[at_site]
    out["terminals_off_site_gt_1um"] = int((shift[term] > 1.0).sum())
    out["terminals_off_site_max_um"] = float(shift[term].max())
    return out


# ----------------------------------------------------------------------------
# the avascular zone and the profiles round the fovea
# ----------------------------------------------------------------------------
def faz_measures(net: L.Net, state: dict, sets: dict) -> dict:
    anat = state["anat"]
    faz = anat["faz"]
    pts = np.asarray(state["pts"], dtype=float)
    out: dict = {
        "radius_trait_mm": float(anat["eye"]["faz_radius"]),
        "planned_area_mm2": L.faz_area(faz),
    }
    theta = np.linspace(0, 2 * np.pi, 7200, endpoint=False)
    outline = L.faz_radius_at(theta, faz)
    out["outline_radius_min_mm"] = float(outline.min())
    out["outline_radius_max_mm"] = float(outline.max())
    # sites
    r_site = np.hypot(*pts.T)
    beyond = r_site - L.plexus._faz_outline(pts, faz)
    near = r_site < 3.0
    out["sites_within_100um_outside_outline"] = int(((beyond >= 0) & (beyond <= 0.1)).sum())
    out["sites_inside_outline"] = int((beyond < 0).sum())
    out["nearest_site_beyond_outline_um"] = float(beyond[near].min() * 1000)
    # fovea to the nearest vessel (exact)
    origin = np.zeros((1, 2))
    d_a = float(sets[ARTERY].distance(origin, k=32)[0] * 1000)
    d_v = float(sets[VEIN].distance(origin, k=32)[0] * 1000)
    out["fovea_to_nearest_um"] = {"any": min(d_a, d_v), "artery": d_a, "vein": d_v}
    for limit in (23.5, 40.0):
        cls = net.seg_diam >= limit
        d = L.SegmentSet(net.p0[cls], net.p1[cls]).distance(origin, k=32)[0]
        out["fovea_to_nearest_um"][f"ge_{limit:g}um"] = float(d * 1000)
    # points along every centreline near the fovea, 1 um apart
    close = (np.hypot(*net.p0.T) < 2.5) | (np.hypot(*net.p1.T) < 2.5)
    p0, p1, length = net.p0[close], net.p1[close], net.seg_len[close]
    pieces = np.maximum(np.ceil(length / 0.001), 1).astype(np.int64)
    seg = np.repeat(np.arange(len(p0)), pieces)
    first = np.cumsum(pieces) - pieces
    frac = (np.arange(len(seg)) - first[seg] + 0.5) / pieces[seg]
    v_pts = p0[seg] + frac[:, None] * (p1[seg] - p0[seg])
    v_w = (length / pieces)[seg]
    v_r = np.hypot(*v_pts.T)
    v_theta = np.mod(np.arctan2(v_pts[:, 1], v_pts[:, 0]), 2 * np.pi)
    v_beyond = v_r - L.plexus._faz_outline(v_pts, faz)
    out["vessel_inside_outline_mm"] = float(v_w[v_beyond < 0].sum())
    # 36 sectors of 10 degrees: the innermost point of a vessel in each
    sector = np.minimum((v_theta / (2 * np.pi) * 36).astype(int), 35)
    inner_r = np.full(36, np.nan)
    inner_beyond = np.full(36, np.nan)
    for s in range(36):
        of = sector == s
        if of.any():
            inner_r[s] = v_r[of].min()
            inner_beyond[s] = v_beyond[of].min()
    out["sectors_10deg"] = {
        "innermost_vessel_beyond_outline_um": {
            "median": float(np.nanmedian(inner_beyond) * 1000),
            "p90": float(np.nanpercentile(inner_beyond, 90) * 1000),
            "p10": float(np.nanpercentile(inner_beyond, 10) * 1000),
            "min": float(np.nanmin(inner_beyond) * 1000),
        },
        "innermost_radius_minus_outline_mean_um": None,
        "area_inside_innermost_vessels_mm2": float(0.5 * (inner_r**2).sum() * (2 * np.pi / 36)),
    }
    out["sectors_10deg"]["equivalent_radius_mm"] = float(
        np.sqrt(out["sectors_10deg"]["area_inside_innermost_vessels_mm2"] / np.pi)
    )
    # terminals within 250 um outside the outline
    t_xy = net.xy[net.terminal]
    t_beyond = np.hypot(*t_xy.T) - L.plexus._faz_outline(t_xy, faz)
    t_near = (t_beyond >= 0) & (t_beyond <= 0.25)
    t_type = net.vtype[net.terminal]
    out["terminals_within_250um_outside_outline"] = {
        "artery": int((t_near & (t_type == ARTERY)).sum()),
        "vein": int((t_near & (t_type == VEIN)).sum()),
    }
    # eight directions
    s_theta = np.mod(np.arctan2(pts[:, 1], pts[:, 0]), 2 * np.pi)
    out["directions"] = {}
    for deg in range(0, 360, 45):
        th = np.radians(deg)
        planned = float(L.faz_radius_at(np.array([th]), faz)[0])
        r = np.arange(0.0, 3.0 + 1e-9, 0.002)
        ray = np.column_stack([r * np.cos(th), r * np.sin(th)])
        d = np.minimum(sets[ARTERY].distance(ray), sets[VEIN].distance(ray)) * 1000
        within = np.flatnonzero(d <= 20.0)
        on_outline = np.array([[planned * np.cos(th), planned * np.sin(th)]])
        d_outline = float(
            min(sets[ARTERY].distance(on_outline, k=32)[0], sets[VEIN].distance(on_outline, k=32)[0]) * 1000
        )
        band = (r >= 0.7) & (r <= 1.5)

        def off(angle: np.ndarray) -> np.ndarray:
            return np.abs(np.mod(angle - th + np.pi, 2 * np.pi) - np.pi)

        s_in = (off(s_theta) <= np.radians(22.5)) & near
        v_in = off(v_theta) <= np.radians(22.5)
        out["directions"][str(deg)] = {
            "planned_radius_mm": planned,
            "innermost_site_beyond_outline_um": float(beyond[s_in].min() * 1000),
            "innermost_vessel_beyond_outline_um": float(v_beyond[v_in].min() * 1000),
            "ray_first_within_20um_mm": float(r[within[0]]) if len(within) else float("nan"),
            "distance_on_outline_um": d_outline,
            "median_distance_0p7_to_1p5mm_um": float(np.median(d[band])),
        }
    return out


# ----------------------------------------------------------------------------
# every channel drawn
# ----------------------------------------------------------------------------
def all_channels(state: dict, fields: dict) -> dict:
    t0 = time.perf_counter()
    nodes = geometry.vessel_nodes(state, {"q_min": 0.0})
    seconds = time.perf_counter() - t0
    net = L.Net(nodes)
    out = {
        "geometry_seconds": seconds,
        "nodes": int(net.n),
        "length_mm": float(net.seg_len.sum()),
        "terminals": int(net.terminal.sum()),
        "min_diameter_um": float(net.seg_diam.min()),
        "roots": int((net.parent < 0).sum()),
    }
    same = 0
    for v in (ARTERY, VEIN):
        of = np.flatnonzero(net.seg_type == v)
        i, j, _ = proper_crossings(net.p0[of], net.p1[of], net.p0[of], net.p1[of])
        ni, nj = net.seg_node[of][i], net.seg_node[of][j]
        apart = (net.parent[ni] != nj) & (net.parent[nj] != ni) & (net.parent[ni] != net.parent[nj]) & (ni < nj)
        same += int(apart.sum())
    out["same_type_crossings"] = same
    sets = segment_sets(net)
    out["fields"] = {}
    for name, field in fields.items():
        area = (2 * field[2]) ** 2
        clipped = L.clipped_length(net.p0, net.p1, field)
        inside = L.in_field(net.xy, field)
        dm = distance_map(net, state, field, sets)["tissue"]
        out["fields"][name] = {
            "length_mm_per_mm2": float(clipped.sum() / area),
            "length_lt15_mm_per_mm2": float(clipped[net.seg_diam < 15].sum() / area),
            "terminals_per_mm2": float((inside & net.terminal).sum() / area),
            "tissue_any": dm["any"],
            "share_farther_than_50um": dm["share_farther_than_um"]["50"],
        }
    return out


def measure(seed: int) -> dict:
    state, nodes = L.grow(seed)
    net = L.Net(nodes)
    fields = L.fields_of(state)
    eye = state["anat"]["eye"]
    out: dict = {
        "seed": seed,
        "eye": {k: float(v) for k, v in eye.items()},
        "disc": [float(v) for v in state["anat"]["disc"]],
        "disc_radius": float(state["anat"]["disc_radius"]),
        "steps": int(state["step"]),
        "shared_edges_left": int(state.get("shared_edges_left", -1)),
        "whole_eye": whole_eye(net),
        "fields": {},
    }
    sets = segment_sets(net)
    for name, field in fields.items():
        f = terminals_and_nodes(net, state, field)
        f["distance_um"] = distance_map(net, state, field, sets)
        f["length_mm_per_mm2"] = length_density(net, state, field)
        out["fields"][name] = f
    out["crossings"] = crossings(net, state, fields, np.random.default_rng(12345))
    out["lumen_overlap_share_of_arterial_length"] = lumen_overlap(net, fields)
    out["state"] = state_measures(net, state, fields)
    out["faz"] = faz_measures(net, state, sets)
    out["all_channels"] = all_channels(state, fields)
    return out


if __name__ == "__main__":
    L.OUT.mkdir(exist_ok=True)
    for seed in [int(s) for s in sys.argv[1:]]:
        t0 = time.perf_counter()
        result = measure(seed)
        with open(L.OUT / f"eye_{seed}.json", "w") as f:
            json.dump(result, f, indent=1)
        print(f"seed {seed}: measured in {time.perf_counter() - t0:.1f} s", flush=True)
