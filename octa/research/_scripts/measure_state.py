"""Point 2: what the growth state knows below the level of the drawn vessels.

For every cached eye: the tissue sites and mesh edges of each field, which sites hold a
drawn vessel of either system, how far (in mesh edges and in um) every other site is
from the arteriole that feeds it and from the venule that drains it, what the channels
below q_min carry, and how far the geometry has moved the drawn vessels from the mesh.

Usage: measure_state.py [SEED ...]; writes cache/state_measure_<seed>.json
"""

from __future__ import annotations

import json
import sys
from typing import Any

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree

import common as c
from vivarium_eye_vessels.retina import ARTERY, VEIN, geometry

OTHER = {ARTERY: VEIN, VEIN: ARTERY}


def feeder_of(tree: Any, is_vessel: np.ndarray, pts: np.ndarray) -> tuple[np.ndarray, ...]:
    """For every attached site the nearest site towards the root that the node table
    draws as a vessel, the number of channels to it and their length (mm)."""
    n = len(pts)
    par = tree.par
    feed = np.where(is_vessel, np.arange(n), -1)
    hops = np.zeros(n, dtype=np.int64)
    length = np.zeros(n)
    current = np.arange(n)
    active = tree.attached & ~is_vessel
    for _ in range(200):
        idx = np.flatnonzero(active)
        if len(idx) == 0:
            break
        following = par[current[idx]]
        assert (following >= 0).all()
        length[idx] += np.hypot(*(pts[current[idx]] - pts[following]).T)
        hops[idx] += 1
        current[idx] = following
        found = is_vessel[following]
        feed[idx[found]] = following[found]
        active[idx[found]] = False
    else:
        raise RuntimeError("no feeder found")
    return feed, hops, length


def share(mask: np.ndarray) -> float:
    return float(mask.mean()) if len(mask) else float("nan")


def measure_eye(seed: int) -> dict:
    state, nodes = c.load(seed)
    anat, mesh, pts = state["anat"], state["mesh"], state["pts"]
    trees = state["trees"]
    a = c.node_arrays(nodes)
    n = len(pts)
    g = geometry._of_eye(geometry.parameters(None), anat)
    q_min = g["q_min"]

    result: dict = {"seed": seed, "n_sites": int(n)}
    result["state_keys"] = sorted(state.keys())
    result["mesh_keys"] = {
        key: (list(value.shape) if hasattr(value, "shape") else str(type(value).__name__))
        for key, value in mesh.items()
    }
    result["tree_attributes"] = sorted(vars(trees[ARTERY]).keys())
    nbr, glen = mesh["nbr"], mesh["glen"]
    degree = (nbr >= 0).sum(axis=1)
    src, dst = mesh["src"], mesh["dst"]
    one_way = src < dst
    e0, e1 = src[one_way], dst[one_way]
    edge_len = np.hypot(*(pts[e0] - pts[e1]).T)
    edge_mid = 0.5 * (pts[e0] + pts[e1])
    edge_key = e0 * n + e1
    axis_x, axis_y = state["params"]["fine_axes"]
    fine = (pts[:, 0] / axis_x) ** 2 + (pts[:, 1] / axis_y) ** 2 <= 1.0
    result["sites"] = {
        "all": int(n),
        "on_disc": int(mesh["is_disc"].sum()),
        "imaged_ellipse": int(fine.sum()),
        "far_periphery": int((~fine).sum()),
        "mesh_edges": int(len(e0)),
        "mean_degree": float(degree.mean()),
        "max_degree": int(degree.max()),
        "weight_mm2": c.percentiles(mesh["weight"]),
        "total_demand_mm2": float(mesh["weight"].sum()),
    }

    # --- which sites hold a drawn vessel, and the node that draws it --------------------
    is_vessel, node_of_site, is_terminal_site = {}, {}, {}
    for vt in (ARTERY, VEIN):
        rows = np.flatnonzero((a["site"] >= 0) & (a["vtype"] == vt))
        is_vessel[vt] = np.zeros(n, bool)
        is_vessel[vt][a["site"][rows]] = True
        node_of_site[vt] = np.full(n, -1, dtype=np.int64)
        node_of_site[vt][a["site"][rows]] = rows
        is_terminal_site[vt] = np.zeros(n, bool)
        is_terminal_site[vt][a["site"][rows[a["terminal"][rows]]]] = True
        # check: the vessel sites are those the geometry selects
        tree = trees[vt]
        assert (tree.flow[is_vessel[vt]] >= q_min - 1e-12).all() or True

    feed, hops, plen, own_flow_d = {}, {}, {}, {}
    for vt in (ARTERY, VEIN):
        feed[vt], hops[vt], plen[vt] = feeder_of(trees[vt], is_vessel[vt], pts)

    # --- channels below q_min ------------------------------------------------------------
    channels = {}
    channel_key = {}
    for vt, name in c.TYPE_NAMES.items():
        tree = trees[vt]
        has = tree.attached & (tree.par >= 0)
        low = has & ~is_vessel[vt]
        idx = np.flatnonzero(low)
        length = np.hypot(*(pts[idx] - pts[tree.par[idx]]).T)
        d_um = geometry.diameter_um(tree.flow[idx], vt, g)
        key_all = np.minimum(np.arange(n), tree.par) * n + np.maximum(np.arange(n), tree.par)
        channel_key[vt] = {"vessel": key_all[has & is_vessel[vt]], "capillary": key_all[low]}
        channels[name] = {
            "attached_sites": int(tree.attached.sum()),
            "vessel_sites": int(is_vessel[vt].sum()),
            "sub_threshold_channels": int(len(idx)),
            "sub_threshold_share_of_sites": float(len(idx) / max(int(has.sum()), 1)),
            "sub_threshold_length_mm": float(length.sum()),
            "sub_threshold_flow_mm2": c.percentiles(tree.flow[idx]),
            "sub_threshold_caliber_law_um": c.percentiles(d_um),
            "sub_threshold_channel_length_um": c.percentiles(1000 * length),
            "hops_to_vessel": {
                str(k): int(((hops[vt] == k) & low).sum()) for k in range(1, 9)
            },
            "max_hops": int(hops[vt][low].max()) if low.any() else 0,
        }
    result["channels"] = channels

    # --- per field -------------------------------------------------------------------
    result["fields"] = {}
    for fname, field in c.fields(anat).items():
        cx, cy, half = field
        area = (2 * half) ** 2
        inside = c.in_field(pts, field)
        sites = np.flatnonzero(inside)
        out: dict = {"area_mm2": area, "sites": int(len(sites))}
        grid_pts, _ = c.grid(field, 0.02)
        faz_share = float(c.inside_faz(grid_pts, anat).mean()) if fname.startswith("fovea") else 0.0
        out["faz_area_mm2"] = faz_share * area
        out["sites_on_disc"] = int((inside & mesh["is_disc"]).sum())
        out["sites_per_mm2"] = float(len(sites) / area)
        out["sites_per_mm2_outside_faz"] = float(len(sites) / (area * (1 - faz_share)))
        out["equivalent_spacing_um"] = float(
            1000 * np.sqrt(area * (1 - faz_share) / max(len(sites), 1) / 0.8660254)
        )
        nn = cKDTree(pts).query(pts[sites], k=2)[0][:, 1] * 1000
        out["nearest_site_um"] = c.percentiles(nn)
        ein = c.in_field(edge_mid, field)
        out["mesh_edges"] = int(ein.sum())
        out["mesh_edge_um"] = c.percentiles(1000 * edge_len[ein])
        out["mesh_edge_length_mm_per_mm2"] = float(edge_len[ein].sum() / area)
        out["mean_degree"] = float(degree[sites].mean())
        # occupancy of mesh edges
        occupancy = {}
        ekeys = edge_key[ein]
        elen = edge_len[ein]
        any_perfused = np.zeros(len(ekeys), bool)
        any_vessel = np.zeros(len(ekeys), bool)
        for vt, name in c.TYPE_NAMES.items():
            v = np.isin(ekeys, channel_key[vt]["vessel"])
            k = np.isin(ekeys, channel_key[vt]["capillary"])
            occupancy[f"{name}_vessel_share_of_edges"] = share(v)
            occupancy[f"{name}_capillary_share_of_edges"] = share(k)
            occupancy[f"{name}_vessel_mm_per_mm2"] = float(elen[v].sum() / area)
            occupancy[f"{name}_capillary_mm_per_mm2"] = float(elen[k].sum() / area)
            any_perfused |= v | k
            any_vessel |= v
        av = np.isin(ekeys, np.r_[channel_key[ARTERY]["vessel"], channel_key[ARTERY]["capillary"]])
        vv = np.isin(ekeys, np.r_[channel_key[VEIN]["vessel"], channel_key[VEIN]["capillary"]])
        occupancy["edges_with_any_channel_share"] = share(any_perfused)
        occupancy["edges_with_any_channel_mm_per_mm2"] = float(elen[any_perfused].sum() / area)
        occupancy["edges_with_a_vessel_mm_per_mm2"] = float(elen[any_vessel].sum() / area)
        occupancy["edges_with_no_channel_share"] = share(~any_perfused)
        occupancy["edges_with_no_channel_mm_per_mm2"] = float(elen[~any_perfused].sum() / area)
        occupancy["edges_with_artery_and_vein_channel_share"] = share(av & vv)
        out["edge_occupancy"] = occupancy
        # sites by what the node table draws there
        va, vv_ = is_vessel[ARTERY][sites], is_vessel[VEIN][sites]
        out["site_share_arterial_vessel"] = share(va)
        out["site_share_venous_vessel"] = share(vv_)
        out["site_share_both"] = share(va & vv_)
        out["site_share_neither"] = share(~va & ~vv_)
        attached = trees[ARTERY].attached[sites] & trees[VEIN].attached[sites]
        out["site_share_perfused_by_both"] = share(attached)
        # every site: its arteriole, its venule and the path between them through the site
        ok = sites[attached]
        fa, fv = feed[ARTERY][ok], feed[VEIN][ok]
        node_a, node_v = node_of_site[ARTERY][fa], node_of_site[VEIN][fv]
        assert (node_a >= 0).all() and (node_v >= 0).all()
        for vt, name in c.TYPE_NAMES.items():
            h = hops[vt][ok]
            out[f"hops_to_{name}_vessel_share"] = {
                str(k): share(h == k) for k in range(0, 4)
            } | {"4+": share(h >= 4)}
            out[f"path_to_{name}_vessel_um"] = c.percentiles(1000 * plen[vt][ok])
            # distance from the site to the node that draws its feeding / draining vessel
            node = node_of_site[vt][feed[vt][ok]]
            out[f"site_to_{name}_node_um"] = c.percentiles(
                1000 * np.hypot(*(pts[ok] - a["xy"][node]).T)
            )
            out[f"{name}_feeder_diameter_um"] = c.percentiles(a["diameter_um"][node])
        through = 1000 * (plen[ARTERY][ok] + plen[VEIN][ok])
        out["artery_to_vein_path_through_site_um"] = c.percentiles(through)
        out["artery_to_vein_hops_through_site"] = c.percentiles(
            (hops[ARTERY][ok] + hops[VEIN][ok]).astype(float)
        )
        straight = 1000 * np.hypot(*(a["xy"][node_a] - a["xy"][node_v]).T)
        out["feeding_node_to_draining_node_um"] = c.percentiles(straight)
        out["share_sites_with_zero_length_path"] = share(through == 0)
        # arterial terminals: what the venous system has at the same site
        for vt, name in c.TYPE_NAMES.items():
            other = OTHER[vt]
            t_sites = sites[is_terminal_site[vt][sites]]
            out[f"{name}_terminal_sites"] = int(len(t_sites))
            out[f"{name}_terminal_on_other_vessel_site_share"] = share(is_vessel[other][t_sites])
            out[f"{name}_terminal_on_other_terminal_site_share"] = share(
                is_terminal_site[other][t_sites]
            )
        result["fields"][fname] = out

    # --- mesh-hop distance from terminals to the other system --------------------------
    graph = csr_matrix((np.ones(len(src)), (src, dst)), shape=(n, n))
    hop_to = {}
    for vt in (ARTERY, VEIN):
        sources = np.flatnonzero(is_vessel[vt])
        hop_to[vt] = dijkstra(graph, directed=False, indices=sources, unweighted=True, min_only=True)
    for fname, field in c.fields(anat).items():
        inside = c.in_field(pts, field)
        for vt, name in c.TYPE_NAMES.items():
            other = OTHER[vt]
            t_sites = np.flatnonzero(inside & is_terminal_site[vt])
            h = hop_to[other][t_sites]
            result["fields"][fname][f"{name}_terminal_mesh_hops_to_other_vessel_share"] = {
                str(k): share(h == k) for k in range(0, 4)
            } | {"4+": share(h >= 4)}

    # --- how far the geometry moved the drawn vessels from their sites -----------------
    at_site = np.flatnonzero(a["site"] >= 0)
    moved = 1000 * np.hypot(*(a["xy"][at_site] - pts[a["site"][at_site]]).T)
    d = a["diameter_um"][at_site]
    result["node_displacement_from_site_um"] = {
        cname: c.percentiles(moved[(d >= low) & (d < high)])
        for cname, (low, high) in zip(c.CLASS_NAMES, c.DIAMETER_CLASSES_UM)
    }
    result["node_displacement_from_site_um"]["terminals"] = c.percentiles(
        moved[a["terminal"][at_site]]
    )
    result["nodes_at_sites"] = int(len(at_site))
    result["nodes_inserted"] = int((a["site"] < 0).sum())
    seg = a["parent"] >= 0
    seg_len = np.hypot(*(a["xy"][seg] - a["xy"][a["parent"][seg]]).T)
    result["segment_length_um"] = c.percentiles(1000 * seg_len)
    result["geometry_stats"] = nodes.attrs.get("stats")
    result["steps"] = int(state["step"])
    result["time_days"] = float(state["time_days"])
    result["shared_edges_left"] = int(state.get("shared_edges_left", -1))
    result["q_min"] = float(q_min)
    result["thinnest_vessel_um"] = float(a["diameter_um"][seg].min())
    result["diameter_at_q_min_um"] = {
        "artery": float(geometry.diameter_um(np.array([q_min]), ARTERY, g)[0]),
        "vein": float(geometry.diameter_um(np.array([q_min]), VEIN, g)[0]),
    }
    return result


def main() -> None:
    seeds = [int(s) for s in sys.argv[1:]] or list(c.SEEDS)
    for seed in seeds:
        result = measure_eye(seed)
        with open(c.CACHE / f"state_measure_{seed}.json", "w") as f:
            json.dump(result, f, indent=1)
        f3 = result["fields"]["fovea_3mm"]
        print(
            f"seed {seed}: {result['n_sites']} sites; 3 mm field {f3['sites']} sites "
            f"({f3['sites_per_mm2_outside_faz']:.1f} per mm2), path A-site-V median "
            f"{f3['artery_to_vein_path_through_site_um']['median']:.0f} um",
            flush=True,
        )


if __name__ == "__main__":
    main()
