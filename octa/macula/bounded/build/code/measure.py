"""Everything that is measured on one eye under one variant (items a to h of the task).

    py.sh code/measure.py SEED VARIANT [VARIANT ...] [--force]   -> work/measure/SEED__VARIANT.json

Reads what code/grow.py kept (work/eyes, work/nodes, work/digests). U of the same eye must be there: the
held vessels (c) and the moves of the node table (g) are against the unchanged eye.

Whose code measures what:
  a  invariants                the check's state_checks and table_checks (chk_invariants.py, a copy)
  b  the tail                  `tail` (mine; tested in code/selftest.py and against the check's own numbers
                               work/wide_near_fovea.json on the eyes 6001 to 6008) and the package's anatomy card
                               as the check's card_14.py calls it
  c  held vessels              `held` (mine; tested in code/selftest.py and against the study's table 3.2)
  d  direction of thin rows    the check's strange.from_table (chk_strange.py, a copy)
  e  the drawn macula          the check's strange.from_table (length per area) and voids.measure (chk_voids.py)
  f  what the stage was for    the study's macstats.measure (study_macstats.py, a copy; it counts with the
                               verified counter octa/twigs/verify/code/tree_count.py)
  g  moves of the node table   `table_moves` (the node-table part of the check's `between`, rewritten for two
                               tables; tested in code/selftest.py)
  h  labels                    `labels` (the body of the check's labels.py as a function) beside the study's
                               own count in macstats.measure
"""
from __future__ import annotations

import gzip
import json
import pickle
import sys
from typing import Any

import numpy as np
import pandas as pd

import chk_invariants
import chk_strange
import chk_voids
import study_macstats
from common import WORK
from vivarium_eye_vessels.retina import plexus
from vivarium_eye_vessels.vnv import anatomy

PHOTO = 0.485  # mm2 of flow: the thinnest vessel that a fundus photograph shows (23.5 um)
ROW = 0.07  # mm2 of flow: below it a channel is no row of the node table (geometry q_min)
REACH = 2.4  # mm from the fovea: the reach of the stage
ZONES = ((0.0, 1.5, "within_1.5"), (1.5, 2.4, "1.5_to_2.4"), (2.4, 4.0, "2.4_to_4"), (4.0, 1e9, "beyond_4"))
CARD_KEYS = ("fovea_to_vessel_dfd", "fovea_to_vessel_gt40um_dfd", "fovea_to_vessel_gt60um_dfd")


def load(seed: int, name: str) -> tuple[dict[str, Any], pd.DataFrame, dict[str, Any]]:
    static = dict(np.load(WORK / "eyes" / f"{seed}__static.npz"))
    trees = dict(np.load(WORK / "eyes" / f"{seed}__{name}.npz"))
    with gzip.open(WORK / "nodes" / f"{seed}__{name}.pkl.gz", "rb") as handle:
        nodes = pickle.load(handle)
    meta = json.loads((WORK / "digests" / f"{seed}__{name}__snap.json").read_text())["meta"]
    return {**static, **trees}, nodes, meta


# ---------------------------------------------------------------------------------------------- a
def invariants(eye: dict[str, Any], nodes: pd.DataFrame, meta: dict[str, Any]) -> dict[str, Any]:
    state = chk_invariants.state_checks(eye)
    table = chk_invariants.table_checks(nodes, eye)
    systems = ("a", "v")
    one_tree = all(
        state[s]["roots"] == 1
        and state[s]["root_is_the_root"]
        and state[s]["every_attached_site_reaches_the_root"]
        and state[s]["channels_that_are_no_mesh_edge"] == 0
        and state[s]["unattached_with_parent"] == 0
        and table[s]["roots"] == 1
        and table[s]["rows_that_do_not_reach_the_root"] == 0
        for s in systems
    ) and table["parent_of_other_type"] == 0
    return dict(
        one_tree_one_root=bool(one_tree),
        flow_is_the_hanging_demand_max_rel_error=max(state[s]["flow_max_rel_error"] for s in systems),
        crossings_of_own_type=int(sum(table[s]["proper_crossings_of_own_type"] for s in systems)),
        rows_wider_than_parent=int(table["wider_than_parent"]),
        radius_a_function_of_flow_and_type=bool(
            all(
                table[s]["same_flow_other_radius"] == 0 and table[s]["radius_falls_where_flow_rises"] == 0
                for s in systems
            )
        ),
        site_rows_with_other_flow_than_the_state=int(
            sum(table[s]["site_rows_with_other_flow_than_the_state"] for s in systems)
        ),
        shared_edges_my_count=int(state["shared_edges_my_count"]),
        shared_edges_left_engine=int(meta["shared_edges_left"]),
        rows=int(table["rows"]),
        length_mm=float(table["length_mm"]),
        branch_points=int(table["branch_points"]),
        terminals=int(table["terminals"]),
        holds=bool(
            one_tree
            and max(state[s]["flow_max_rel_error"] for s in systems) < 1e-9
            and sum(table[s]["proper_crossings_of_own_type"] for s in systems) == 0
            and table["wider_than_parent"] == 0
            and all(
                table[s]["same_flow_other_radius"] == 0 and table[s]["radius_falls_where_flow_rises"] == 0
                for s in systems
            )
            and state["shared_edges_my_count"] == meta["shared_edges_left"]
        ),
    )


# ---------------------------------------------------------------------------------------------- b
def tail(nodes: pd.DataFrame) -> dict[str, Any]:
    """Wide rows near the fovea. A row is a segment parent -> node with the lumen of the node (2000 x
    radius, um, the lumen the eye has); its distance from the fovea is that of its nearest point."""
    x, y = nodes["x"].to_numpy(float), nodes["y"].to_numpy(float)
    parent = nodes["parent"].to_numpy().astype(np.int64)
    lumen = 2000.0 * nodes["radius"].to_numpy(float)
    rows = np.flatnonzero(parent >= 0)
    px, py, qx, qy = x[parent[rows]], y[parent[rows]], x[rows], y[rows]
    dx, dy = qx - px, qy - py
    t = np.clip(-(px * dx + py * dy) / np.maximum(dx * dx + dy * dy, 1e-30), 0.0, 1.0)
    nearest = np.hypot(px + t * dx, py + t * dy)
    lum = lumen[rows]
    out: dict[str, Any] = {}
    for cut in (30.0, 40.0, 50.0, 60.0):
        sel = lum >= cut
        out[f"nearest_ge{cut:.0f}_mm"] = float(nearest[sel].min()) if sel.any() else None
    for within in (0.6, 0.8, 1.0):
        sel = nearest <= within
        out[f"widest_within_{within:g}_um"] = float(lum[sel].max()) if sel.any() else 0.0
    n40 = out["nearest_ge40_mm"]
    out["ge40_within_0.6"] = bool(n40 is not None and n40 < 0.6)
    out["ge40_within_0.85"] = bool(n40 is not None and n40 < 0.85)
    n60 = out["nearest_ge60_mm"]
    out["ge60_within_0.85"] = bool(n60 is not None and n60 < 0.85)
    return out


def card(nodes: pd.DataFrame) -> dict[str, Any]:
    """The three distances of the package's anatomy card, in DFD and in tolerances from the target."""
    values = anatomy.anatomy_card(nodes)
    targets = anatomy.targets()
    out: dict[str, Any] = {"dfd_mm": float(values["disc_fovea_distance_mm"])}
    for key in CARD_KEYS:
        target, tolerance = float(targets[key].value), float(targets[key].tolerance)
        value = float(values[key])
        out[key] = value
        out[key + "_mm"] = value * out["dfd_mm"]
        out[key + "_tolerances_from_target"] = (value - target) / tolerance
        out[key + "_more_than_two_tolerances_too_near"] = bool(value < target - 2 * tolerance)
    return out


# ---------------------------------------------------------------------------------------------- c
def held(unchanged: dict[str, Any], eye: dict[str, Any]) -> dict[str, Any]:
    """The channels of PHOTO and more of the unchanged eye, one by one, in the variant. A channel is a
    tissue site with the site through which it is perfused; both systems are counted."""
    r = np.hypot(*unchanged["pts"].T)
    out: dict[str, Any] = {}
    names = (
        "channels", "same_parent", "flow_to_the_bit", "flow_within_1e-9", "flow_within_1pct", "flow_within_10pct",
        "below_photo", "below_half", "below_row", "new_photo", "other_parent_all_channels", "other_flow_all_channels",
    )  # fmt: skip
    worst = 0.0
    for lo, hi, key in ZONES + ((0.0, REACH, "within_2.4"), (0.0, 1e9, "whole_eye")):
        out[key] = dict.fromkeys(names, 0)
    least_ratio = 1.0
    for s in ("a", "v"):
        par_u, flow_u, att_u = unchanged[f"par_{s}"], unchanged[f"flow_{s}"], unchanged[f"attached_{s}"]
        par_v, flow_v, att_v = eye[f"par_{s}"], eye[f"flow_{s}"], eye[f"attached_{s}"]
        assert np.array_equal(att_u, att_v)
        photo_u = att_u & (par_u >= 0) & (flow_u >= PHOTO)
        ratio = np.where(photo_u, flow_v / np.where(flow_u > 0, flow_u, 1.0), 1.0)
        off = np.abs(ratio - 1.0)
        worst = max(worst, float(off[photo_u].max())) if photo_u.any() else worst
        for lo, hi, key in ZONES + ((0.0, REACH, "within_2.4"), (0.0, 1e9, "whole_eye")):
            zone = (r >= lo) & (r < hi)
            sel = zone & photo_u
            d = out[key]
            d["channels"] += int(sel.sum())
            d["same_parent"] += int((sel & (par_v == par_u)).sum())
            d["flow_to_the_bit"] += int((sel & (flow_v == flow_u)).sum())
            d["flow_within_1e-9"] += int((sel & (off <= 1e-9)).sum())
            d["flow_within_1pct"] += int((sel & (off <= 0.01)).sum())
            d["flow_within_10pct"] += int((sel & (off <= 0.10)).sum())
            d["below_photo"] += int((sel & (flow_v < PHOTO)).sum())
            d["below_half"] += int((sel & (flow_v < 0.5 * flow_u)).sum())
            d["below_row"] += int((sel & (flow_v < ROW)).sum())
            d["new_photo"] += int((zone & att_v & (par_v >= 0) & ~photo_u & (flow_v >= PHOTO)).sum())
            d["other_parent_all_channels"] += int((zone & att_u & (par_v != par_u)).sum())
            d["other_flow_all_channels"] += int((zone & att_u & (flow_v != flow_u)).sum())
            if key == "within_2.4" and sel.any():
                least_ratio = min(least_ratio, float(ratio[sel].min()))
        moved = att_u & (par_v != par_u)
        out[f"farthest_site_with_other_parent_mm_{s}"] = float(r[moved].max()) if moved.any() else None
        other_flow = att_u & (flow_v != flow_u)
        out[f"farthest_site_with_other_flow_mm_{s}"] = float(r[other_flow].max()) if other_flow.any() else None
        rel = np.abs(flow_v - flow_u) / np.maximum(flow_u, 1e-300)
        big = att_u & (par_u >= 0) & (flow_u >= ROW) & (rel > 0.01)
        out[f"farthest_row_with_flow_off_by_1pct_mm_{s}"] = float(r[big].max()) if big.any() else None
        # the widest channel that became a vessel of a photograph, as a share of... its own flow
        new = att_v & (par_v >= 0) & ~photo_u & (flow_v >= PHOTO)
        out[f"new_photo_largest_flow_{s}"] = float(flow_v[new].max()) if new.any() else None
    out["held_flow_largest_relative_change_whole_eye"] = worst
    out["held_least_flow_ratio_within_2.4"] = least_ratio
    return out


# ---------------------------------------------------------------------------------------------- g
def table_moves(unchanged: pd.DataFrame, nodes: pd.DataFrame) -> dict[str, Any]:
    """Rows of sites (a row of the node table that is a tissue site, by system and site) of the variant
    against the same row of the unchanged eye, by distance of the unchanged row from the fovea."""

    def by_site(table: pd.DataFrame) -> pd.DataFrame:
        t = table[table["site"] >= 0][["vtype", "site", "x", "y", "radius"]]
        return t.set_index(["vtype", "site"])

    tu, tv = by_site(unchanged), by_site(nodes)
    common = tu.index.intersection(tv.index)
    u, v = tu.loc[common], tv.loc[common]
    r = np.hypot(u["x"].to_numpy(), u["y"].to_numpy())
    shift = np.hypot(v["x"].to_numpy() - u["x"].to_numpy(), v["y"].to_numpy() - u["y"].to_numpy())
    lumen = np.abs(v["radius"].to_numpy() / u["radius"].to_numpy() - 1.0)
    only_u, only_v = tu.index.difference(tv.index), tv.index.difference(tu.index)
    ru = np.hypot(tu.loc[only_u, "x"].to_numpy(), tu.loc[only_u, "y"].to_numpy())
    rv = np.hypot(tv.loc[only_v, "x"].to_numpy(), tv.loc[only_v, "y"].to_numpy())
    out: dict[str, Any] = dict(
        rows_all_unchanged=int(len(unchanged)),
        rows_all_variant=int(len(nodes)),
        site_rows_unchanged=int(len(tu)),
        site_rows_variant=int(len(tv)),
        site_rows_in_both=int(len(common)),
        tables_equal_to_the_bit=bool(
            len(unchanged) == len(nodes)
            and all(np.array_equal(unchanged[c].to_numpy(), nodes[c].to_numpy()) for c in unchanged.columns)
        ),
    )
    for lo, hi, key in ZONES:
        zone = (r >= lo) & (r < hi)
        out[key] = dict(
            site_rows=int(zone.sum()),
            same_place_to_the_bit=int((zone & (shift == 0)).sum()),
            moved_over_0p1um=int((zone & (shift > 0.0001)).sum()),
            moved_over_1um=int((zone & (shift > 0.001)).sum()),
            moved_over_10um=int((zone & (shift > 0.010)).sum()),
            largest_move_um=float(shift[zone].max() * 1000) if zone.any() else 0.0,
            same_lumen_to_the_bit=int((zone & (lumen == 0)).sum()),
            lumen_off_over_1e9th=int((zone & (lumen > 1e-9)).sum()),
            lumen_off_over_1pct=int((zone & (lumen > 0.01)).sum()),
            lumen_off_over_10pct=int((zone & (lumen > 0.10)).sum()),
            largest_lumen_change=float(lumen[zone].max()) if zone.any() else 0.0,
            rows_only_unchanged=int(((ru >= lo) & (ru < hi)).sum()),
            rows_only_variant=int(((rv >= lo) & (rv < hi)).sum()),
        )
    for limit_um in (0.1, 1.0, 10.0):
        m = shift > limit_um / 1000
        out[f"farthest_site_row_that_moves_over_{limit_um:g}um_mm"] = float(r[m].max()) if m.any() else None
    return out


# ---------------------------------------------------------------------------------------------- h
def labels(nodes: pd.DataFrame) -> dict[str, Any]:
    """What a label cut at 15 um (20 um) of average lumen keeps in the 3 x 3 mm field at the fovea: kept
    length (mm/mm2) and proper crossings of a kept artery with a kept vein (the check's labels.py)."""
    x, y = nodes["x"].to_numpy(float), nodes["y"].to_numpy(float)
    par = nodes["parent"].to_numpy().astype(int)
    vt = nodes["vtype"].to_numpy().astype(int)
    traits = nodes.attrs["anat"]["eye"]
    average = 2000.0 * nodes["radius"].to_numpy(float) / np.where(vt == 2, traits["caliber"] * traits["vein_to_artery"], traits["caliber"])  # fmt: skip
    rows = np.flatnonzero(par >= 0)
    ax, ay, bx, by = x[par[rows]], y[par[rows]], x[rows], y[rows]
    inside = (np.abs(0.5 * (ax + bx)) <= 1.5) & (np.abs(0.5 * (ay + by)) <= 1.5)
    length = np.hypot(bx - ax, by - ay)
    cell: dict[str, Any] = {}

    def side(px, py, qx, qy, rx, ry):  # noqa: ANN001, ANN202
        return (qx - px) * (ry - py) - (qy - py) * (rx - px)

    for cut in (15.0, 20.0):
        kept = inside & (average[rows] >= cut)
        a = np.flatnonzero(kept & (vt[rows] == 1))
        v = np.flatnonzero(kept & (vt[rows] == 2))
        d1 = side(ax[a][:, None], ay[a][:, None], bx[a][:, None], by[a][:, None], ax[v][None, :], ay[v][None, :])
        d2 = side(ax[a][:, None], ay[a][:, None], bx[a][:, None], by[a][:, None], bx[v][None, :], by[v][None, :])
        d3 = side(ax[v][None, :], ay[v][None, :], bx[v][None, :], by[v][None, :], ax[a][:, None], ay[a][:, None])
        d4 = side(ax[v][None, :], ay[v][None, :], bx[v][None, :], by[v][None, :], bx[a][:, None], by[a][:, None])
        cell[f"kept_mm_per_mm2_{cut:.0f}"] = float(length[kept].sum() / 9.0)
        cell[f"crossings_{cut:.0f}"] = int(((d1 * d2 < 0) & (d3 * d4 < 0)).sum())
    return cell


# ---------------------------------------------------------------------------------------------- all
def built_for(nodes: pd.DataFrame) -> dict[str, Any]:
    """The study's own numbers of one eye (macstats.measure), reduced to what the tables need."""
    m = study_macstats.measure(nodes)
    sup = m["supplying"]
    out: dict[str, Any] = dict(
        supplying=int(m["supplying_n"]),
        supplying_arterial=int(m["supplying_arterial"]),
        side_branches=int(sum(r["side_branches"] for r in sup)),
        supplying_length_mm=float(sum(r["length_followed"] for r in sup)),
        orders_dropped=[int(r["orders_dropped"]) for r in sup],
        supplying_lumen_start=[float(r["lumen_start"]) for r in sup],
    )
    out["side_branches_per_mm"] = out["side_branches"] / max(out["supplying_length_mm"], 1e-9)
    for key in ("0.6", "0.8", "1.0", "1.2"):
        out[f"rows_on_{key}"] = int(m[f"rows_on_{key}"])
        for cut in ("15", "20", "25"):
            out[f"rows_on_{key}_ge{cut}"] = int(m[f"rows_on_{key}_ge{cut}"])
        out[f"straight_radial_on_{key}"] = int(m[f"straight_radial_on_{key}"])
        out[f"straight_radial_on_{key}_ge15"] = int(m[f"straight_radial_on_{key}_ge15"])
    for name in ("lt15", "15to20", "20to25", "ge25"):
        values = np.asarray(m[f"rms_um_{name}"], float)
        out[f"rms_um_{name}"] = [round(float(v), 3) for v in values]
        out[f"rms_um_{name}_median"] = float(np.median(values)) if len(values) else None
    for key in ("wide_on_circles_n", "wide_on_circles_radial_n", "wide_on_circles_followed_n", "wide_on_circles_straight_n",
                "rows_on_0.45", "rows_on_0.45_ge25", "kept_mm_per_mm2_cut15", "av_crossings_cut15", "kept_mm_per_mm2_cut20",
                "av_crossings_cut20", "length_mm_per_mm2_3mm_all", "round_mm_within_0.8_ge20", "all_mm_within_0.8_ge20",
                "round_mm_0.8_to_1.5_ge20", "all_mm_0.8_to_1.5_ge20", "nearest_ge30_mm"):  # fmt: skip
        out[key] = m[key]
    return out


def measure(seed: int, name: str) -> dict[str, Any]:
    eye, nodes, meta = load(seed, name)
    unchanged_eye, unchanged_nodes, _ = (eye, nodes, meta) if name == "U" else load(seed, "U")
    anat = plexus.anatomy(np.random.default_rng(seed), plexus.parameters())
    traits = nodes.attrs["anat"]["eye"]
    assert abs(traits["faz_radius"] - anat["eye"]["faz_radius"]) < 1e-12
    strange = {**chk_strange.from_trees(eye), **chk_strange.from_table(nodes)}
    voids = chk_voids.measure(nodes, anat["faz"])
    moved = meta.get("refine_moved")
    stage: dict[str, Any] = {"seconds_closing": meta["seconds_closing"]}
    if moved:
        total = [a + v for a, v in zip(moved["1"], moved["2"])]
        stage["moved_first_round"] = int(total[0])
        stage["moved_all_rounds"] = int(sum(total))
        stage["last_round_with_a_move"] = int(max([i for i, m in enumerate(total) if m > 0], default=-1) + 1)
        stage["moved_per_round"] = total
        back = meta.get("refine_taken_back")
        if back:
            stage["taken_back_all_rounds"] = int(sum(back["1"]) + sum(back["2"]))
            stage["taken_back_per_round"] = [a + v for a, v in zip(back["1"], back["2"])]
        stage["new_vessels_in_shared_edges"] = meta.get("refine_new_vessels_in_shared_edges")
    return dict(
        seed=seed,
        variant=name,
        params=meta["params"],
        traits={k: float(v) for k, v in traits.items() if isinstance(v, (int, float))},
        steps=meta["steps"],
        nodes=meta["nodes"],
        stage=stage,
        invariants=invariants(eye, nodes, meta),
        tail=tail(nodes),
        card=card(nodes),
        held=held(unchanged_eye, eye),
        thin_directions={
            "within_30_deg_of_the_radius_0.8_to_1.5": strange["thin_radial_share_0.8_to_1.5"],
            "more_than_60_deg_off_the_radius_0.8_to_1.5": strange["thin_round_share_0.8_to_1.5"],
            "within_30_deg_of_the_radius_1.5_to_2": strange["thin_radial_share_1.5_to_2"],
            "more_than_60_deg_off_the_radius_1.5_to_2": strange["thin_round_share_1.5_to_2"],
            "within_30_deg_of_the_radius_0_to_0.8": strange["thin_radial_share_0_to_0.8"],
            "more_than_60_deg_off_the_radius_0_to_0.8": strange["thin_round_share_0_to_0.8"],
        },
        density={
            "mm_per_mm2_0.8_to_1.5": strange["mm_per_mm2_0.8_to_1.5"],
            "mm_per_mm2_1.5_to_2": strange["mm_per_mm2_1.5_to_2"],
            "mm_per_mm2_0_to_0.8": strange["mm_per_mm2_0_to_0.8"],
            "mm_per_mm2_2_to_2.4": strange["mm_per_mm2_2_to_2.4"],
            "mm_per_mm2_lt15_0.8_to_1.5": strange["mm_per_mm2_lt15_0.8_to_1.5"],
            "mm_per_mm2_ge20_0.8_to_1.5": strange["mm_per_mm2_ge20_0.8_to_1.5"],
            "mm_per_mm2_ge20_1.5_to_2": strange["mm_per_mm2_ge20_1.5_to_2"],
            "tissue_farther_than_150um_0.8_to_1.5": voids["void_share_over_0.15_all_0.8_to_1.5"],
            "tissue_farther_than_150um_1.5_to_2": voids["void_share_over_0.15_all_1.5_to_2"],
            "tissue_farther_than_150um_0_to_0.8": voids["void_share_over_0.15_all_0_to_0.8"],
            "largest_void_mm_0.8_to_1.5": voids["void_max_all_0.8_to_1.5"],
            "free_radius_mean_mm": voids["free_radius_mean"],
            "planned_radius_mean_mm": voids["planned_radius_mean"],
            "gap_max_mm": voids["gap_max"],
        },
        strange={k: strange[k] for k in strange if k.startswith(("side_by_side_mm_", "doubling_back_mm_", "widest_end_um_", "along_zone_mm_", "near_zone_mm_", "wide_round_share_", "edges_both_")) and ("0_to_0.8" in k or "0.8_to_1.5" in k or "1.5_to_2" in k or "zone" in k or "edges_both" in k)},  # fmt: skip
        built_for=built_for(nodes),
        table_moves=table_moves(unchanged_nodes, nodes),
        labels=labels(nodes),
    )


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    seed = int(args[0])
    (WORK / "measure").mkdir(exist_ok=True)
    for variant_name in args[1:]:
        out = WORK / "measure" / f"{seed}__{variant_name}.json"
        if out.exists() and "--force" not in sys.argv:
            continue
        result = measure(seed, variant_name)
        tmp = out.with_suffix(".tmp")
        tmp.write_text(json.dumps(result, indent=1, default=lambda v: v.tolist() if hasattr(v, "tolist") else float(v)))
        tmp.rename(out)
        t, h, b = result["tail"], result["held"]["within_2.4"], result["built_for"]
        print(
            f"{seed} {variant_name}: invariants {'hold' if result['invariants']['holds'] else 'FAIL'}; nearest 40 um "
            f"{t['nearest_ge40_mm']}, 60 um {t['nearest_ge60_mm']}, widest within 0.8 mm {t['widest_within_0.8_um']:.1f}; held "
            f"{h['same_parent']}/{h['channels']} parent, {h['flow_within_1pct']} flow 1 %, below photo {h['below_photo']}, "
            f"below row {h['below_row']}, new {h['new_photo']}; supplying {b['supplying']}, branches/mm "
            f"{b['side_branches_per_mm']:.2f}, rows on 1.2 mm {b['rows_on_1.2']} (15+: {b['rows_on_1.2_ge15']}), straight "
            f"{b['straight_radial_on_1.2']}; thin round {result['thin_directions']['more_than_60_deg_off_the_radius_0.8_to_1.5']:.2f}; "
            f"crossings {result['labels']['crossings_15']}",
            flush=True,
        )
