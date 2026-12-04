# COPY for the bounded experiment. Source: octa/macula/engine_verify/code/check_invariants.py; changed: the import of the check's table of eyes and nothing else. Only state_checks, table_checks and proper_crossings are used; `between` reads snapshots of the trees that this experiment keeps in another form (see measure.py: held, table_moves).
"""The invariants of the package on one eye, unchanged and with the closing stage on. My own code.

    pyv.sh code/check_invariants.py EYE [EYE ...]   -> work/invariants/EYE.json

Reads what code/grow_one.py kept (work/eyes/EYE__{base,best}.npz, work/nodes/EYE__{base,best}.pkl, the
digests). For each of the two eyes (base, best):
  state: every system one tree with one root (no cycle, every attached site reaches the root, every channel
  is an edge of the mesh); flow = demand that hangs on the channel (my own sum); venous vessels in the plexus
  edge of an arterial vessel (my own count, against state["shared_edges_left"]);
  node table: one root per system and every row reaches it; no row wider than its parent; the radius a
  function of flow and type alone (one radius per flow, and rising with it); no proper crossing of two
  segments of one type; the rows of sites carry the flow of the state.
Between the two: the trees when _finish begins are the same (development is untouched); the channels that
carry refine_below when the stage begins keep their parent (to the end of the stage, and to the end of
development); what the engine's own closing step moves after the stage; where the farthest site lies whose
parent, flow or lumen changes.
"""
from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

from common import WORK

EYES: dict = {}
from vivarium_eye_vessels.retina import geometry, plexus

Q_VESSEL = plexus.PARAMS["q_vessel"]
REFINE_BELOW = plexus.PARAMS["refine_below"]
REACH = plexus.PARAMS["fine_reach"][1]
SYSTEMS = (("a", 1), ("v", 2))


def depth_of(par: np.ndarray, attached: np.ndarray, root: int) -> tuple[np.ndarray, bool]:
    """Edges from the root for every attached site (-1 where the root is not reached), by walking
    outwards from the root over the children; and whether every attached site was reached."""
    n = len(par)
    depth = np.full(n, -1)
    depth[root] = 0
    order = np.argsort(par, kind="stable")
    sorted_par = par[order]
    frontier = np.array([root])
    level = 0
    while len(frontier):
        level += 1
        lo = np.searchsorted(sorted_par, frontier, "left")
        hi = np.searchsorted(sorted_par, frontier, "right")
        kids = np.concatenate([order[a:b] for a, b in zip(lo, hi)]) if len(lo) else np.array([], int)
        kids = kids[depth[kids] < 0]
        depth[kids] = level
        frontier = kids
    return depth, bool((depth[attached] >= 0).all())


def hanging_demand(par: np.ndarray, attached: np.ndarray, weight: np.ndarray, depth: np.ndarray) -> np.ndarray:
    """Demand of every site and of all that hangs on it, summed from the leaves upwards."""
    flow = np.where(attached, weight, 0.0)
    for level in range(int(depth.max()), 0, -1):
        at = np.flatnonzero(depth == level)
        np.add.at(flow, par[at], flow[at])
    return flow


def state_checks(eye: dict) -> dict:
    out: dict = {}
    n = len(eye["pts"])
    nbr = eye["nbr"]
    for name, _ in SYSTEMS:
        par, flow = eye[f"par_{name}"], eye[f"flow_{name}"]
        attached, root = eye[f"attached_{name}"], int(eye[f"root_{name}"])
        channel = attached & (par >= 0)
        depth, all_reach = depth_of(par, attached, root)
        mine = hanging_demand(par, attached, eye["weight"], depth)
        is_edge = (nbr[np.flatnonzero(channel)] == par[channel][:, None]).any(axis=1)
        out[name] = dict(
            sites=int(n),
            attached=int(attached.sum()),
            roots=int((attached & (par < 0)).sum()),
            root_is_the_root=bool(par[root] < 0 and attached[root]),
            unattached_with_parent=int((~attached & (par >= 0)).sum()),
            every_attached_site_reaches_the_root=all_reach,
            channels_that_are_no_mesh_edge=int((~is_edge).sum()),
            flow_max_abs_error=float(np.abs(mine - flow).max()),
            flow_max_rel_error=float((np.abs(mine - flow) / np.maximum(np.abs(flow), 1e-300))[attached].max()),
            flow_at_root=float(flow[root]),
            unattached_flow_max=float(np.abs(flow[~attached]).max()) if (~attached).any() else 0.0,
            deepest=int(depth.max()),
        )
    # venous vessels in the plexus edge of an arterial vessel
    pa, fa, aa = eye["par_a"], eye["flow_a"], eye["attached_a"]
    pv, fv, av = eye["par_v"], eye["flow_v"], eye["attached_v"]
    ia = np.flatnonzero(aa & (pa >= 0) & (fa >= Q_VESSEL))
    iv = np.flatnonzero(av & (pv >= 0) & (fv >= Q_VESSEL))
    edges_a = {(min(i, p), max(i, p)) for i, p in zip(ia.tolist(), pa[ia].tolist())}
    shared = [i for i, p in zip(iv.tolist(), pv[iv].tolist()) if (min(i, p), max(i, p)) in edges_a]
    out["shared_edges_my_count"] = len(shared)
    out["shared_edge_sites"] = shared[:10]
    return out


def proper_crossings(x0: np.ndarray, y0: np.ndarray, x1: np.ndarray, y1: np.ndarray, node: np.ndarray, parent: np.ndarray) -> int:
    """Pairs of segments that cross in their interiors and share no node (orientation test)."""
    if len(x0) < 2:
        return 0
    mid = np.c_[0.5 * (x0 + x1), 0.5 * (y0 + y1)]
    length = np.hypot(x1 - x0, y1 - y0)
    pairs = cKDTree(mid).query_pairs(float(length.max()) + 1e-9, output_type="ndarray")
    i, j = pairs[:, 0], pairs[:, 1]
    apart = (node[i] != parent[j]) & (node[j] != parent[i]) & (parent[i] != parent[j]) & (node[i] != node[j])
    i, j = i[apart], j[apart]

    def side(ax, ay, bx, by, cx, cy):
        return (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)

    d1 = side(x0[i], y0[i], x1[i], y1[i], x0[j], y0[j])
    d2 = side(x0[i], y0[i], x1[i], y1[i], x1[j], y1[j])
    d3 = side(x0[j], y0[j], x1[j], y1[j], x0[i], y0[i])
    d4 = side(x0[j], y0[j], x1[j], y1[j], x1[i], y1[i])
    return int(((d1 * d2 < 0) & (d3 * d4 < 0)).sum())


def table_checks(nodes: pd.DataFrame, eye: dict) -> dict:
    out: dict = {}
    x, y = nodes["x"].to_numpy(float), nodes["y"].to_numpy(float)
    parent = nodes["parent"].to_numpy().astype(np.int64)
    radius = nodes["radius"].to_numpy(float)
    flow = nodes["flow"].to_numpy(float)
    vtype = nodes["vtype"].to_numpy().astype(int)
    site = nodes["site"].to_numpy().astype(np.int64)
    index = nodes.index.to_numpy()
    out["index_is_0_to_n"] = bool((index == np.arange(len(nodes))).all())
    out["arteries_first"] = bool((np.diff(vtype) >= 0).all())
    out["rows"] = int(len(nodes))
    has = parent >= 0
    out["parent_of_other_type"] = int((vtype[has] != vtype[parent[has]]).sum())
    out["wider_than_parent"] = int((radius[has] > radius[parent[has]] * (1 + 1e-12)).sum())
    out["radius_not_finite_or_not_positive"] = int((~np.isfinite(radius) | (radius <= 0)).sum())
    for name, kind in SYSTEMS:
        of = np.flatnonzero(vtype == kind)
        roots = of[parent[of] < 0]
        # every row reaches the root: follow the parents by doubling
        up = np.where(parent >= 0, parent, np.arange(len(parent)))
        for _ in range(int(np.ceil(np.log2(max(len(parent), 2)))) + 1):
            up = up[up]
        f, r = flow[of], radius[of]
        order = np.lexsort((r, f))
        fs, rs = f[order], r[order]
        same_flow = fs[1:] == fs[:-1]
        seg = of[parent[of] >= 0]
        out[name] = dict(
            rows=int(len(of)),
            roots=int(len(roots)),
            rows_that_do_not_reach_the_root=int((up[of] != roots[0]).sum()) if len(roots) == 1 else -1,
            same_flow_other_radius=int((same_flow & (rs[1:] != rs[:-1])).sum()),
            radius_falls_where_flow_rises=int((np.diff(rs) < 0).sum()),
            proper_crossings_of_own_type=proper_crossings(
                x[parent[seg]], y[parent[seg]], x[seg], y[seg], seg, parent[seg]
            ),
            length_mm=float(np.hypot(x[seg] - x[parent[seg]], y[seg] - y[parent[seg]]).sum()),
        )
        # rows of sites carry the flow of the state
        rows = of[site[of] >= 0]
        out[name]["site_rows"] = int(len(rows))
        out[name]["site_rows_with_other_flow_than_the_state"] = int((flow[rows] != eye[f"flow_{name}"][site[rows]]).sum())
        out[name]["site_rows_twice"] = int(len(rows) - len(np.unique(site[rows])))
    kids = np.bincount(parent[has], minlength=len(parent))
    out["branch_points"] = int((kids >= 2).sum())
    out["terminals"] = int(((kids == 0) & has).sum())
    out["length_mm"] = float(np.hypot(x[has] - x[parent[has]], y[has] - y[parent[has]]).sum())
    return out


def lumen_um(flow: np.ndarray, kind: int, nodes: pd.DataFrame) -> np.ndarray:
    g = geometry._of_eye(geometry.parameters(), nodes.attrs["anat"])
    return geometry.diameter_um(flow, kind, g)


def farthest(mask: np.ndarray, r: np.ndarray) -> float | None:
    return float(r[mask].max()) if mask.any() else None


def between(base: dict, best: dict, nodes_base: pd.DataFrame, nodes_best: pd.DataFrame) -> dict:
    out: dict = {}
    r = np.hypot(*base["pts"].T)
    out["sites_equal"] = bool(np.array_equal(base["pts"], best["pts"]) and np.array_equal(base["weight"], best["weight"]))
    out["same_trees_when_finish_begins"] = all(
        np.array_equal(base[f"begin_{q}_{name}"], best[f"begin_{q}_{name}"]) for q in ("par", "flow") for name, _ in SYSTEMS
    )
    held_total = kept_total = kept_stage_total = 0
    for name, kind in SYSTEMS:
        b_par, b_flow = best[f"begin_par_{name}"], best[f"begin_flow_{name}"]
        e_par = best[f"end_par_{name}"]
        f_par, f_flow = best[f"par_{name}"], best[f"flow_{name}"]
        attached, fixed = best[f"attached_{name}"], best[f"fixed_{name}"]
        channel = attached & (b_par >= 0)
        held = channel & (b_flow >= REFINE_BELOW)
        inside = r < REACH
        d: dict = {}
        d["channels_when_the_stage_begins"] = int(channel.sum())
        d["held"] = int(held.sum())
        d["held_within_reach"] = int((held & inside).sum())
        d["held_same_parent_at_end_of_stage"] = int((held & (e_par == b_par)).sum())
        d["held_same_parent_at_end_of_development"] = int((held & (f_par == b_par)).sum())
        d["held_within_reach_same_parent_at_end_of_development"] = int((held & inside & (f_par == b_par)).sum())
        d["held_within_reach_still_refine_below_or_more"] = int((held & inside & (f_flow >= REFINE_BELOW)).sum())
        d["held_within_1.5"] = int((held & (r < 1.5)).sum())
        d["held_within_1.5_still"] = int((held & (r < 1.5) & (f_flow >= REFINE_BELOW)).sum())
        d["held_1.5_to_2.4"] = int((held & (r >= 1.5) & inside).sum())
        d["held_1.5_to_2.4_still"] = int((held & (r >= 1.5) & inside & (f_flow >= REFINE_BELOW)).sum())
        d["held_2.4_to_4"] = int((held & (r >= REACH) & (r < 4)).sum())
        d["held_2.4_to_4_still"] = int((held & (r >= REACH) & (r < 4) & (f_flow >= REFINE_BELOW)).sum())
        d["held_beyond_4"] = int((held & (r >= 4)).sum())
        d["held_beyond_4_still"] = int((held & (r >= 4) & (f_flow >= REFINE_BELOW)).sum())
        d["new_vessels_within_reach"] = int((channel & ~held & inside & (f_flow >= REFINE_BELOW)).sum())
        d["new_vessels_beyond_reach"] = int((channel & ~held & ~inside & (f_flow >= REFINE_BELOW)).sum())
        held_total += d["held"]
        kept_total += d["held_same_parent_at_end_of_development"]
        kept_stage_total += d["held_same_parent_at_end_of_stage"]
        # what the stage moved, and where
        moved_stage = channel & (e_par != b_par)
        d["moved_in_the_stage"] = int(moved_stage.sum())
        d["moved_in_the_stage_beyond_reach"] = int((moved_stage & ~inside).sum())
        d["moved_in_the_stage_fixed"] = int((moved_stage & fixed).sum())
        d["moved_in_the_stage_farthest_mm"] = farthest(moved_stage, r)
        # what the engine's own closing step moved after the stage
        moved_after = channel & (f_par != e_par)
        d["moved_by_the_closing_step_after_the_stage"] = int(moved_after.sum())
        d["of_them_held"] = int((moved_after & held).sum())
        d["of_them_beyond_reach"] = int((moved_after & ~inside).sum())
        # against the unchanged eye at the end of development
        o_par, o_flow = base[f"par_{name}"], base[f"flow_{name}"]
        other_parent = attached & (f_par != o_par)
        d["other_parent_than_unchanged_eye"] = int(other_parent.sum())
        d["other_parent_farthest_mm"] = farthest(other_parent, r)
        d["other_parent_beyond_reach"] = int((other_parent & ~inside).sum())
        other_flow = f_flow != o_flow
        d["other_flow"] = int(other_flow.sum())
        d["other_flow_farthest_mm"] = farthest(other_flow, r)
        d["other_flow_beyond_reach"] = int((other_flow & ~inside).sum())
        d["other_flow_beyond_4mm"] = int((other_flow & (r >= 4)).sum())
        rel = np.abs(f_flow - o_flow) / np.maximum(o_flow, 1e-300)
        vessel_o = attached & (o_par >= 0) & (o_flow >= REFINE_BELOW)
        row_o = attached & (o_par >= 0) & (o_flow >= 0.07)
        lum_o, lum_f = lumen_um(o_flow, kind, nodes_base), lumen_um(f_flow, kind, nodes_best)
        lum_rel = np.abs(lum_f - lum_o) / lum_o
        for lo, hi, key in ((0, 1.5, "within_1.5"), (1.5, REACH, "1.5_to_2.4"), (REACH, 4, "2.4_to_4"), (4, 1e9, "beyond_4")):
            zone = (r >= lo) & (r < hi)
            sel = zone & vessel_o
            d[f"vessels_{key}"] = int(sel.sum())
            d[f"vessels_{key}_same_parent"] = int((sel & (f_par == o_par)).sum())
            d[f"vessels_{key}_still_vessel"] = int((sel & (f_flow >= REFINE_BELOW)).sum())
            d[f"vessels_{key}_same_flow_to_the_bit"] = int((sel & ~other_flow).sum())
            d[f"vessels_{key}_no_row_any_more"] = int((sel & (f_flow < 0.07)).sum())
            d[f"vessels_{key}_under_half_their_flow"] = int((sel & (f_flow < 0.5 * o_flow)).sum())
            d[f"vessels_{key}_least_flow_ratio"] = float((f_flow / o_flow)[sel].min()) if sel.any() else None
            d[f"vessels_{key}_lumen_within_1pct"] = int((sel & (lum_rel <= 0.01)).sum())
            d[f"vessels_{key}_lumen_change_max"] = float(lum_rel[sel].max()) if sel.any() else None
            if sel.any():
                ratio = (lum_f / lum_o)[sel]
                d[f"vessels_{key}_lumen_ratio_p5_p50_p95"] = [float(v) for v in np.percentile(ratio, [5, 50, 95])]
            d[f"new_vessels_{key}"] = int((zone & attached & (f_par >= 0) & ~vessel_o & (f_flow >= REFINE_BELOW)).sum())
            rows_sel = zone & row_o
            d[f"rows_{key}"] = int(rows_sel.sum())
            d[f"rows_{key}_lumen_change_over_1pct"] = int((rows_sel & (lum_rel > 0.01)).sum())
            d[f"rows_{key}_lumen_change_over_10pct"] = int((rows_sel & (lum_rel > 0.10)).sum())
            d[f"rows_{key}_no_row_any_more"] = int((rows_sel & (f_flow < 0.07)).sum())
        for limit in (0.001, 0.01, 0.05, 0.10):
            d[f"lumen_of_a_row_changes_over_{limit}_farthest_mm"] = farthest(row_o & (lum_rel > limit), r)
        d["flow_rel_change_max_beyond_4mm_rows"] = float(rel[row_o & (r >= 4)].max()) if (row_o & (r >= 4)).any() else None
        d["lumen_rel_change_max_beyond_4mm_rows"] = float(lum_rel[row_o & (r >= 4)].max()) if (row_o & (r >= 4)).any() else None
        d["lumen_rel_change_max_beyond_reach_rows"] = float(lum_rel[row_o & ~inside].max()) if (row_o & ~inside).any() else None
        out[name] = d
    out["held_channels_both_systems"] = held_total
    out["held_same_parent_at_end_of_stage"] = kept_stage_total
    out["held_same_parent_at_end_of_development"] = kept_total
    # the node tables beyond the reach: rows of sites, by system and site
    def by_site(nodes: pd.DataFrame) -> pd.DataFrame:
        t = nodes[nodes["site"] >= 0][["vtype", "site", "x", "y", "radius", "flow"]].copy()
        return t.set_index(["vtype", "site"])

    tb, tv = by_site(nodes_base), by_site(nodes_best)
    common = tb.index.intersection(tv.index)
    b, v = tb.loc[common], tv.loc[common]
    rr = np.hypot(b["x"].to_numpy(), b["y"].to_numpy())
    shift = np.hypot(v["x"].to_numpy() - b["x"].to_numpy(), v["y"].to_numpy() - b["y"].to_numpy())
    rad = np.abs(v["radius"].to_numpy() / b["radius"].to_numpy() - 1.0)
    table: dict = dict(site_rows_base=int(len(tb)), site_rows_best=int(len(tv)), in_both=int(len(common)))
    only_b = tb.index.difference(tv.index)
    only_v = tv.index.difference(tb.index)
    rb = np.hypot(tb.loc[only_b, "x"].to_numpy(), tb.loc[only_b, "y"].to_numpy())
    rv = np.hypot(tv.loc[only_v, "x"].to_numpy(), tv.loc[only_v, "y"].to_numpy())
    table["rows_only_unchanged"] = int(len(only_b))
    table["rows_only_unchanged_beyond_reach"] = int((rb >= REACH).sum())
    table["rows_only_unchanged_farthest_mm"] = float(rb.max()) if len(rb) else None
    table["rows_only_best"] = int(len(only_v))
    table["rows_only_best_beyond_reach"] = int((rv >= REACH).sum())
    table["rows_only_best_farthest_mm"] = float(rv.max()) if len(rv) else None
    for lo, hi, key in ((0, 1.5, "within_1.5"), (1.5, REACH, "1.5_to_2.4"), (REACH, 4, "2.4_to_4"), (4, 1e9, "beyond_4")):
        zone = (rr >= lo) & (rr < hi)
        table[f"{key}_rows"] = int(zone.sum())
        table[f"{key}_same_place_to_the_bit"] = int((zone & (shift == 0)).sum())
        table[f"{key}_moved_over_1um"] = int((zone & (shift > 0.001)).sum())
        table[f"{key}_moved_over_10um"] = int((zone & (shift > 0.010)).sum())
        table[f"{key}_shift_max_um"] = float(shift[zone].max() * 1000) if zone.any() else None
        table[f"{key}_same_radius_to_the_bit"] = int((zone & (rad == 0)).sum())
        table[f"{key}_radius_over_1pct"] = int((zone & (rad > 0.01)).sum())
    for limit_um in (0.1, 1.0, 5.0, 10.0):
        m = shift > limit_um / 1000
        table[f"a_site_row_moves_over_{limit_um}um_farthest_mm"] = float(rr[m].max()) if m.any() else None
    out["node_table"] = table
    return out


def main(eyes: list[str]) -> None:
    (WORK / "invariants").mkdir(exist_ok=True)
    for key in eyes:
        result: dict = {"eye": key, "seed": EYES[key][0]}
        loaded = {}
        for mode in ("base", "best"):
            eye = dict(np.load(WORK / "eyes" / f"{key}__{mode}.npz"))
            nodes = pd.read_pickle(WORK / "nodes" / f"{key}__{mode}.pkl")
            meta = json.loads((WORK / "digests" / f"{key}__{mode}.json").read_text())["meta"]
            loaded[mode] = (eye, nodes)
            result[mode] = dict(meta=meta, state=state_checks(eye), table=table_checks(nodes, eye))
        result["between"] = between(loaded["base"][0], loaded["best"][0], loaded["base"][1], loaded["best"][1])
        (WORK / "invariants" / f"{key}.json").write_text(json.dumps(result, indent=1))
        s, t = result["best"]["state"], result["best"]["table"]
        bt = result["between"]
        print(
            f"{key}: best: roots a/v {s['a']['roots']}/{s['v']['roots']}, flow err {s['a']['flow_max_rel_error']:.1e}/{s['v']['flow_max_rel_error']:.1e}, "
            f"shared mine {s['shared_edges_my_count']} engine {result['best']['meta']['shared_edges_left']}, wider {t['wider_than_parent']}, "
            f"crossings a/v {t['a']['proper_crossings_of_own_type']}/{t['v']['proper_crossings_of_own_type']}, "
            f"held {bt['held_same_parent_at_end_of_development']}/{bt['held_channels_both_systems']}, "
            f"farthest other parent a/v {bt['a']['other_parent_farthest_mm']}/{bt['v']['other_parent_farthest_mm']}",
            flush=True,
        )


if __name__ == "__main__":
    main(sys.argv[1:])
