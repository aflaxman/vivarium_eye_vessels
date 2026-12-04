"""Stage "dead", task 2: why a branch has no way. One field, built with the unchanged prototype and its records open.

    python why.py SEED CX CY SIDE OUT_DIR [--least 0.5] [--halo H] [--only-saved]

Nothing of the prototype is changed: its functions are wrapped and what they are given and return is kept
(sprout.grow: every tip and how it ended; sprout.regress: what regression took; field.grow_bed: the places and the
barriers of each bed; wire.prune_dead: the graph before the removal). The graph is read WITHOUT the bed of the nerve
fibre layer. For every top branch at least ``least`` mm across that the removal would leave standing:

- what it hangs on, its beds, places of drawn vessels at it;
- THE SEAM: the plane of the superficial bed is cut into cells by what its tips may not enter (sleeves of arteries,
  the zone, the nerve head): the cells that hold the branch, whether they are closed inside the built box, their
  area, the places of arteries and of veins in them, the live vessels of the bed in them;
- TIPS: tips of the branch's own sprouts by how they ended (fused; ended at a seam or a barrier; life over, left the
  plane; unfused), and of those that left the plane how many got their capillary to the bed below;
- REGRESSION: pieces that growth made and regression took which joined a node of the branch to a node that is
  live now, or to a place;
- TIES: capillaries between beds at the branch, and where they lead (live or dead);
- THE BOX: how far the branch lies from the edge of the built box.

A drawing of each (PNG) and one JSON.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

import bedgrow
import field as F
import sprout as SP
import wire
from beds import ARTERY, BRIDGE, TREE, VEIN

import deadlib as DL

parser = argparse.ArgumentParser()
parser.add_argument("seed", type=int)
parser.add_argument("cx", type=float)
parser.add_argument("cy", type=float)
parser.add_argument("side", type=float)
parser.add_argument("out")
parser.add_argument("--least", type=float, default=0.5)
parser.add_argument("--halo", type=float, default=None)
parser.add_argument("--only-saved", action="store_true", help="only branches that reach what is saved")
parser.add_argument("--inside", type=float, default=None, help="only branches whose box lies at least this far inside the built box")
parser.add_argument("--tag", default="")
parser.add_argument("--box", type=float, nargs=4, default=None, help="only branches whose box meets this box (x0 y0 x1 y1)")
parser.add_argument("--counter", action="store_true", help="build the field three more times: without sleeves, with the prototype's capillaries under arteries, with a halo of 1.5 mm")
args = parser.parse_args()

rec: dict = dict(grow=[], regress=[], beds=[], add=[])
orig_grow, orig_regress, orig_grow_bed, orig_prune = SP.grow, SP.regress, F.grow_bed, wire.prune_dead


def grow_spy(*a, **k):
    g = orig_grow(*a, **k)
    rec["grow"].append(g)
    return g


def regress_spy(x, y, ea, eb, held, fixed_edge, rank_edge, **k):
    stay = orig_regress(x, y, ea, eb, held, fixed_edge, rank_edge, **k)
    rec["regress"].append(dict(x=x.copy(), y=y.copy(), ea=ea.copy(), eb=eb.copy(), held=held.copy(), stay=stay.copy()))
    return stay


def grow_bed_spy(**k):
    ids = orig_grow_bed(**k)
    special = k["special"]
    rec["beds"].append(dict(name=k["name"], label=k["label"], barrier=k["barrier"], stop=k.get("stop"), length_fn=k["length_fn"], ids=ids,
                            sxy=np.array(special.xy, float).reshape(-1, 2), what=np.array(special.what, np.int8), ident=np.array(special.ident, np.int64),
                            nodes=k["out"][k["name"]] if k.get("out") is not None else None))
    return ids


def prune_spy(net, tree_nodes, t_type, artery, vein, tree_role, box=None, save_box=None, check_shrink=(), reach=np.inf):
    rec["pre"] = {k: v.copy() for k, v in net.links.items()}
    rec["prune"] = dict(tree_nodes=tree_nodes, t_type=t_type, box=box, save_box=save_box, reach=reach)
    return orig_prune(net, tree_nodes, t_type, artery, vein, tree_role, box=box, save_box=save_box, check_shrink=check_shrink, reach=reach)


SP.grow, SP.regress, F.grow_bed, wire.prune_dead = grow_spy, regress_spy, grow_bed_spy, prune_spy
out = F.build(args.seed, (args.cx, args.cy), args.side, 0.4, None, args.halo)
net, pre, pa = out["net"], rec["pre"], rec["prune"]
x, y, n = net.x, net.y, net.count
tree_nodes, t_type, box, save_box, reach = pa["tree_nodes"], pa["t_type"], pa["box"], pa["save_box"], pa["reach"]
a, b, bed, role, kind, radius = (pre[k] for k in ("a", "b", "bed", "role", "kind", "radius"))
use = (role != TREE) & (bed != 0)
br = DL.branches(n, a, b, use, tree_nodes, t_type, ARTERY, VEIN, x, y)
half = args.side / 2
field_box = (args.cx - half, args.cy - half, args.cx + half, args.cy + half)
rows = DL.table(br, a, b, bed, x, y, reach, save_box, field_box, box, least=args.least)
rows = [r for r in rows if r["left_mm"] > 0 and (not args.only_saved or r["left_saved_mm"] > 0) and (args.inside is None or r["box_to_the_edge_of_the_built_box_mm"] >= args.inside)]
if args.box is not None:
    rows = [r for r in rows if not (r["box"][2] < args.box[0] or r["box"][0] > args.box[2] or r["box"][3] < args.box[1] or r["box"][1] > args.box[3])]
idx = br["idx"]
alive_link = np.zeros(len(a), bool)
alive_link[idx] = br["alive"][br["chain"]]
top_link = np.full(len(a), -1, np.int64)
top_link[idx] = br["chain_top"][br["chain"]]
across_link = np.zeros(len(a))
across_link[idx] = br["across"][br["chain"]]
live_node = np.zeros(n, bool)
live_node[a[alive_link]] = True
live_node[b[alive_link]] = True
is_tree = role == TREE
t_radius = np.zeros(n)
np.maximum.at(t_radius, a[is_tree], radius[is_tree])
np.maximum.at(t_radius, b[is_tree], radius[is_tree])
svp = next(q for q in rec["beds"] if q["name"] == "svp")
bed_order = [q["name"] for q in rec["beds"]]
p = out["params"]
eye = out["eye"]
out_dir = Path(args.out)
out_dir.mkdir(parents=True, exist_ok=True)
BED_COLOUR = {1: "#d95f02", 2: "#1b9e77", 3: "#7570b3", 4: "#e7298a"}
BED_NAME = {1: "superficial", 2: "intermediate", 3: "deep", 4: "between beds"}
results = []

# the grown nodes of each bed by their place (to find the sprout of a node of the net)
for q, g, rg_ in zip(rec["beds"], rec["grow"], rec["regress"]):
    q["g"], q["rg"] = g, rg_

for row in rows:
    key = row["top"]
    mine = top_link == key
    nodes_b = np.unique(np.r_[a[mine], b[mine]])
    bed_nodes_b = nodes_b[nodes_b >= tree_nodes]
    x0, y0, x1, y1 = row["box"]
    pad = 0.30
    win = (x0 - pad, y0 - pad, x1 + pad, y1 + pad)
    facts: dict = dict(eye=args.seed, field=dict(centre=[args.cx, args.cy], side=args.side), **{k: row[k] for k in (
        "width_mm", "box", "vessels", "length_mm", "by_bed_mm", "hangs_on", "places", "hangs_at", "box_to_the_edge_of_the_built_box_mm", "left_mm", "left_saved_mm", "left_field_mm")})
    # ---- places of drawn vessels at the branch
    drawn_b = nodes_b[nodes_b < tree_nodes]
    facts["drawn_nodes_at_it"] = dict(arteries=int((t_type[drawn_b] == ARTERY).sum()), veins=int((t_type[drawn_b] == VEIN).sum()))
    # ---- ties: links of bed 4 with one end in the branch
    in_b = np.zeros(n, bool)
    in_b[nodes_b] = True
    tie = use & (bed == 4) & (in_b[a] | in_b[b])
    facts["vessels_between_beds_at_it"] = dict(all=int(tie.sum()), in_the_branch=int((tie & mine).sum()), by_role={str(int(r_)): int((tie & (role == r_)).sum()) for r_ in np.unique(role[tie])})
    # ---- the seam: cells of the plane of the superficial bed
    main_bed = max(row["by_bed_mm"], key=lambda k_: row["by_bed_mm"][k_])
    step = 0.004
    gx0, gy0 = win[0] - 0.5, win[1] - 0.5
    gx1, gy1 = win[2] + 0.5, win[3] + 0.5
    xs, ys = np.arange(gx0, gx1, step), np.arange(gy0, gy1, step)
    GX, GY = np.meshgrid(xs, ys)
    which_bed = next((q for q in rec["beds"] if q["label"] == int(main_bed)), svp)
    depth = which_bed["barrier"](GX.ravel(), GY.ravel())[0].reshape(GX.shape)
    barred = depth >= 1.0
    inside_box = (GX >= box[0] - 0.08) & (GX <= box[2] + 0.08) & (GY >= box[1] - 0.08) & (GY <= box[3] + 0.08)
    free = ~barred & inside_box
    lab, count = ndimage.label(free)

    def cell_of(px, py):
        ix = np.clip(((px - gx0) / step).astype(int), 0, len(xs) - 1)
        iy = np.clip(((py - gy0) / step).astype(int), 0, len(ys) - 1)
        return lab[iy, ix]

    own = bed_nodes_b[np.isin(bed_nodes_b, np.unique(np.r_[a[mine & (bed == int(main_bed))], b[mine & (bed == int(main_bed))]]))]
    cells = cell_of(x[own], y[own])
    cell_ids, cell_n = np.unique(cells[cells > 0], return_counts=True)
    edge_labels = np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])
    cell_facts = []
    same_bed = use & (bed == int(main_bed))
    na, nb = a[same_bed], b[same_bed]
    live_same = alive_link[same_bed]
    bed_node_ids = np.unique(np.r_[na, nb])
    bed_node_ids = bed_node_ids[bed_node_ids >= tree_nodes]
    node_cell = cell_of(x[bed_node_ids], y[bed_node_ids])
    live_bed_node = np.zeros(n, bool)
    live_bed_node[na[live_same]] = True
    live_bed_node[nb[live_same]] = True
    sxy, swhat, sident = which_bed["sxy"], which_bed["what"], which_bed["ident"]
    scell = cell_of(sxy[:, 0], sxy[:, 1]) if len(sxy) else np.zeros(0, int)
    for c, cn in zip(cell_ids, cell_n):
        closed = c not in edge_labels
        in_cell = node_cell == c
        touches_box = bool((lab[~inside_box & ndimage.binary_dilation(lab == c, iterations=2)] == 0).any()) if True else False
        at_box_edge = bool((ndimage.binary_dilation(lab == c, iterations=2) & ~inside_box).any())
        cell_facts.append(dict(
            nodes_of_the_branch=int(cn), closed_within_the_window=bool(closed), area_mm2=round(float((lab == c).sum() * step * step), 4) if closed else None,
            reaches_the_edge_of_the_built_box=at_box_edge,
            nodes_of_the_bed_in_it=int(in_cell.sum()), of_these_live=int(live_bed_node[bed_node_ids[in_cell]].sum()),
            places_in_it=dict(source=int(((scell == c) & (swhat == 2) & (sident >= 0)).sum()), drain=int(((scell == c) & (swhat == 1) & (sident >= 0)).sum()),
                              other=int(((scell == c) & (sident < 0)).sum())),
        ))
    facts["bed_of_most_of_it"] = BED_NAME.get(int(main_bed), str(main_bed))
    facts["cells_of_the_plane_between_what_tips_may_not_enter"] = cell_facts
    # the same with ways that have to be wide: the free plane less a rim of 12, 20 and 32 um at every barred place (a way of 24, 40, 64 um)
    wide_cells = {}
    for rim_px, label in ((3, "24 um"), (5, "40 um"), (8, "64 um")):
        narrow = ndimage.binary_erosion(free, iterations=rim_px, border_value=1)  # (the edge of the window is no barred place)
        lab_n, _ = ndimage.label(narrow)
        # every node of the branch belongs to the cell of the nearest free place that is left (within the rim)
        near_lab = ndimage.grey_dilation(lab_n, size=(2 * rim_px + 3, 2 * rim_px + 3))
        ix = np.clip(((x[own] - gx0) / step).astype(int), 0, len(xs) - 1)
        iy = np.clip(((y[own] - gy0) / step).astype(int), 0, len(ys) - 1)
        ids_ = np.unique(near_lab[iy, ix])
        ids_ = ids_[ids_ > 0]
        edge_n = np.unique(np.r_[lab_n[0], lab_n[-1], lab_n[:, 0], lab_n[:, -1]])
        closed_ = [bool(c not in edge_n) for c in ids_]
        areas = [round(float((lab_n == c).sum() * step * step), 4) for c in ids_]
        # live nodes of the bed in those cells
        ixb = np.clip(((x[bed_node_ids] - gx0) / step).astype(int), 0, len(xs) - 1)
        iyb = np.clip(((y[bed_node_ids] - gy0) / step).astype(int), 0, len(ys) - 1)
        in_cells = np.isin(near_lab[iyb, ixb], ids_[np.array(closed_, bool)]) if len(ids_) else np.zeros(len(bed_node_ids), bool)
        wide_cells[label] = dict(cells=int(len(ids_)), closed=int(sum(closed_)), area_mm2_of_the_closed=areas if all(closed_) else [a_ for a_, c_ in zip(areas, closed_) if c_],
                                 live_nodes_of_the_bed_in_the_closed_cells=int(live_bed_node[bed_node_ids[in_cells]].sum()), nodes_of_the_bed_in_the_closed_cells=int(in_cells.sum()))
    facts["cells_when_a_way_has_to_be_this_wide"] = wide_cells
    # how near the bed's own live vessels come, and whether a barred place lies between
    if live_bed_node[bed_node_ids].any() and len(own):
        lv = bed_node_ids[live_bed_node[bed_node_ids]]
        dd_, jj_ = cKDTree(np.column_stack([x[lv], y[lv]])).query(np.column_stack([x[own], y[own]]))
        k_ = int(np.argmin(dd_))
        ts_ = np.linspace(0.0, 1.0, 41)
        lx_, ly_ = x[own[k_]] + ts_ * (x[lv[jj_[k_]]] - x[own[k_]]), y[own[k_]] + ts_ * (y[lv[jj_[k_]]] - y[own[k_]])
        between = which_bed["barrier"](lx_, ly_)[0]
        near_ = np.sort(dd_)[: max(1, len(dd_) // 10)]
        facts["nearest_live_vessel_of_its_own_bed"] = dict(um=round(float(1e3 * dd_.min()), 1), a_barred_place_lies_between=bool((np.asarray(between) >= 1.0).any()),
                                                           um_for_the_nearest_tenth_of_its_nodes=round(float(1e3 * near_.mean()), 1))
    # ---- tips of the branch's sprouts: how they ended
    g, rgs = which_bed["g"], which_bed["rg"]
    # nodes of growth near the branch's own nodes (the grown node of a net node is at the same place)
    gt = cKDTree(np.column_stack([g["x"], g["y"]]))
    d, j = gt.query(np.column_stack([x[own], y[own]]), distance_upper_bound=1e-6)
    grown_of = j[np.isfinite(d)]
    sprouts = np.unique(g["own"][grown_of])
    sprouts = sprouts[sprouts >= 0]
    ended = g["ended"][sprouts]
    names = {0: "alive at the end (never)", 1: "fused with a vessel", 2: "ended at a seam, at a barrier or at the inner edge", 3: "unfused in the last round", 4: "left the plane for the bed below", 5: "went up to the bed above"}
    facts["sprouts_of_the_branch"] = dict(sprouts=int(len(sprouts)), by_end={names[int(k_)]: int((ended == k_).sum()) for k_ in np.unique(ended)})
    # where the sprouts that ended (2) stood: in the sleeve margin of an artery?
    tips2 = sprouts[ended == 2]
    # tip node of a sprout: the node it made with the highest order
    tip_xy = []
    if len(tips2):
        own_all, order_all = g["own"], g["order"]
        for s_ in tips2:
            k_ = np.flatnonzero(own_all == s_)
            if len(k_):
                t_ = k_[np.argmax(order_all[k_])]
                tip_xy.append((g["x"][t_], g["y"][t_]))
            else:
                bn = int(g["born"][s_])
                tip_xy.append((g["x"][bn], g["y"][bn]))
    tip_xy = np.array(tip_xy).reshape(-1, 2)
    if len(tip_xy) and which_bed["stop"] is not None:
        # one step ahead in any direction enters a seam?
        near_seam = np.zeros(len(tip_xy), bool)
        for ang in np.linspace(0, 2 * np.pi, 16, endpoint=False):
            near_seam |= which_bed["stop"](tip_xy[:, 0] + 0.012 * np.cos(ang), tip_xy[:, 1] + 0.012 * np.sin(ang))
        facts["sprouts_of_the_branch"]["of_those_that_ended_within_a_step_of_a_sleeve"] = int(near_seam.sum())
    # dives of the branch and their capillaries
    dn = np.unique(g["dive_node"])
    dive_xy = np.column_stack([g["x"][dn], g["y"][dn]]) if len(dn) else np.zeros((0, 2))
    own_tree = cKDTree(np.column_stack([x[own], y[own]])) if len(own) else None
    if own_tree is not None and len(dive_xy):
        dd, jj = own_tree.query(dive_xy, distance_upper_bound=1e-6)
        at = own[jj[np.isfinite(dd)]]
        has_tie = np.zeros(n, bool)
        t4 = use & (bed == 4)
        has_tie[a[t4]] = True
        has_tie[b[t4]] = True
        facts["tips_that_left_the_plane_at_nodes_of_the_branch"] = dict(tips=int(len(at)), with_their_capillary_to_the_bed_below=int(has_tie[at].sum()))
    # ---- regression: pieces that regression took between a node of the branch and a node that is live now or a place
    gone = ~rgs["stay"]
    rx, ry, rea, reb = rgs["x"], rgs["y"], rgs["ea"], rgs["eb"]
    # walk the graph of what regression took from the nodes of the branch: which live nodes or places does it reach?
    m_r = len(rx)
    rt = cKDTree(np.column_stack([rx, ry]))
    d, j = rt.query(np.column_stack([x[own], y[own]]), distance_upper_bound=1e-6)
    start = np.unique(j[np.isfinite(d)])
    live_xy = np.column_stack([x[bed_node_ids[live_bed_node[bed_node_ids]]], y[bed_node_ids[live_bed_node[bed_node_ids]]]])
    is_live_r = np.zeros(m_r, bool)
    if len(live_xy):
        d2, _ = cKDTree(live_xy).query(np.column_stack([rx, ry]), distance_upper_bound=1e-6)
        is_live_r = np.isfinite(d2)
    is_place_r = rgs["held"].copy()
    if gone.any() and len(start):
        _, comp = connected_components(coo_matrix((np.ones(int(gone.sum())), (rea[gone], reb[gone])), shape=(m_r, m_r)), directed=False)
        touched = np.zeros(m_r, bool)
        touched[rea[gone]] = True
        touched[reb[gone]] = True
        comps = np.unique(comp[start[touched[start]]])
        in_comps = np.isin(comp, comps) & touched
        mine_r = np.zeros(m_r, bool)
        mine_r[start] = True
        facts["regression"] = dict(
            parts_that_regression_took_at_the_branch=int(len(comps)),
            pieces_in_them=int((gone & np.isin(comp[rea], comps)).sum()),
            of_these_parts_that_reached_a_node_that_is_live_now=int(len(np.unique(comp[in_comps & is_live_r & ~mine_r]))),
            of_these_parts_that_reached_a_place=int(len(np.unique(comp[in_comps & is_place_r & ~mine_r]))),
        )
        bridge_pieces = gone & np.isin(comp[rea], np.unique(comp[in_comps & is_live_r & ~mine_r]))
    else:
        facts["regression"] = dict(parts_that_regression_took_at_the_branch=0)
        bridge_pieces = np.zeros(len(rea), bool)
    # ---- the drawing
    fig, ax = plt.subplots(figsize=(11, 11 * (win[3] - win[1]) / (win[2] - win[0]) + 0.6), dpi=110)
    sub = (GX[0] >= win[0]) & (GX[0] <= win[2])
    suby = (GY[:, 0] >= win[1]) & (GY[:, 0] <= win[3])
    ax.imshow(np.where(barred, 1.0, np.nan)[np.ix_(suby, sub)], extent=(xs[sub][0], xs[sub][-1] + step, ys[suby][0], ys[suby][-1] + step), origin="lower", cmap="Reds", vmin=0, vmax=3, alpha=0.9, interpolation="nearest")

    def in_win(mask):
        mxx, myy = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
        return mask & (mxx >= win[0]) & (mxx <= win[2]) & (myy >= win[1]) & (myy <= win[3])

    def lines(mask, colour, width, z, alpha=1.0, style="-"):
        k_ = np.flatnonzero(in_win(mask))
        if len(k_):
            ax.add_collection(LineCollection(np.stack([np.column_stack([x[a[k_]], y[a[k_]]]), np.column_stack([x[b[k_]], y[b[k_]]])], axis=1), colors=colour, linewidths=width, zorder=z, alpha=alpha, linestyles=style))

    for bed_no in (3, 2, 1):
        lines(use & alive_link & (bed == bed_no), BED_COLOUR[bed_no], 0.5, 2, 0.35)
    lines(use & alive_link & (bed == 4), BED_COLOUR[4], 0.6, 2, 0.5)
    other_dead = use & ~alive_link & ~mine
    lines(other_dead, "0.35", 0.9, 3, 0.9, ":")
    for bed_no in (1, 2, 3, 4):
        lines(mine & (bed == bed_no) & (across_link > reach), BED_COLOUR[bed_no], 2.2, 5)
        lines(mine & (bed == bed_no) & (across_link <= reach), BED_COLOUR[bed_no], 1.0, 5, 1.0, "--")
    lines(is_tree & (kind == ARTERY), "#b2182b", 2.6, 4)
    lines(is_tree & (kind == VEIN), "#2166ac", 2.6, 4)
    # pieces that regression took and that would have joined the branch to what is live now
    k_ = np.flatnonzero(bridge_pieces)
    if len(k_):
        ax.add_collection(LineCollection(np.stack([np.column_stack([rx[rea[k_]], ry[rea[k_]]]), np.column_stack([rx[reb[k_]], ry[reb[k_]]])], axis=1), colors="k", linewidths=1.0, zorder=6, linestyles="-."))
    if len(sxy):
        w_ = (sxy[:, 0] >= win[0]) & (sxy[:, 0] <= win[2]) & (sxy[:, 1] >= win[1]) & (sxy[:, 1] <= win[3]) & (sident >= 0)
        ax.scatter(sxy[w_ & (swhat == 2), 0], sxy[w_ & (swhat == 2), 1], marker="^", s=30, c="#b2182b", edgecolors="k", linewidths=0.4, zorder=7)
        ax.scatter(sxy[w_ & (swhat == 1), 0], sxy[w_ & (swhat == 1), 1], marker="v", s=30, c="#2166ac", edgecolors="k", linewidths=0.4, zorder=7)
    if len(tip_xy):
        ax.scatter(tip_xy[:, 0], tip_xy[:, 1], marker="x", s=22, c="k", linewidths=0.8, zorder=8)
    tie_k = np.flatnonzero(tie)
    if len(tie_k):
        ax.scatter(0.5 * (x[a[tie_k]] + x[b[tie_k]]), 0.5 * (y[a[tie_k]] + y[b[tie_k]]), marker="o", s=26, facecolors="none", edgecolors=BED_COLOUR[4], linewidths=1.2, zorder=8)
    for hx_, hy_ in row["hangs_at"]:
        ax.scatter([hx_], [hy_], marker="*", s=160, c="gold", edgecolors="k", linewidths=0.6, zorder=9)
    bx = [box[0], box[2], box[2], box[0], box[0]]
    by = [box[1], box[1], box[3], box[3], box[1]]
    ax.plot(bx, by, "k-", lw=1.5, zorder=3)
    sx_ = [save_box[0], save_box[2], save_box[2], save_box[0], save_box[0]]
    sy_ = [save_box[1], save_box[1], save_box[3], save_box[3], save_box[1]]
    ax.plot(sx_, sy_, "k--", lw=0.8, zorder=3)
    fx_ = [field_box[0], field_box[2], field_box[2], field_box[0], field_box[0]]
    fy_ = [field_box[1], field_box[1], field_box[3], field_box[3], field_box[1]]
    ax.plot(fx_, fy_, "k:", lw=0.8, zorder=3)
    ax.set_xlim(win[0], win[2])
    ax.set_ylim(win[1], win[3])
    ax.set_aspect("equal")
    ax.set_title(f"eye {args.seed}, {args.side:g} mm about ({args.cx:g}, {args.cy:g}): branch {row['width_mm']:.2f} mm across, {row['vessels']} vessels, {row['length_mm']:.2f} mm, mostly {facts['bed_of_most_of_it']}; hangs on {row['hangs_on']}"
                 + (f" x{row['places']}" if row["places"] > 1 else "") + "\n"
                 "thick: left standing (orange superficial, green intermediate, violet deep, pink between beds); dashed: the removal takes it; thin pale: live; dotted grey: other dead\n"
                 "red: drawn artery, shaded: what tips of this bed may not enter; blue: drawn vein; triangles: places (up source, down drain); x: tips that ended; o: vessel between beds; star: where it hangs; -.: regressed",
                 fontsize=7)
    name = f"e{args.seed}_{args.tag or f'{args.side:g}'}_{len(results):02d}_{row['width_mm']:.2f}mm"
    fig.savefig(out_dir / f"{name}.png", bbox_inches="tight")
    plt.close(fig)
    facts["drawing"] = str(out_dir / f"{name}.png")
    results.append(facts)
    print(json.dumps(facts, indent=1))

if args.counter and results:
    def dead_here(params, halo=None):
        """The field built again with ``params``: what lies on no way (without bed 0) in the box of each case."""
        rec["grow"].clear(), rec["regress"].clear(), rec["beds"].clear()
        o = F.build(args.seed, (args.cx, args.cy), args.side, 0.4, params, halo)
        nt, pr, q = o["net"], rec["pre"], rec["prune"]
        a_, b_, bed_, role_ = pr["a"], pr["b"], pr["bed"], pr["role"]
        use_ = (role_ != TREE) & (bed_ != 0)
        br_ = DL.branches(nt.count, a_, b_, use_, q["tree_nodes"], q["t_type"], ARTERY, VEIN, nt.x, nt.y)
        rows_ = DL.table(br_, a_, b_, bed_, nt.x, nt.y, q["reach"], q["save_box"], field_box, q["box"], least=0.0)
        idx_ = br_["idx"]
        dead_ = ~br_["alive"][br_["chain"]]
        mx_, my_ = 0.5 * (nt.x[a_[idx_]] + nt.x[b_[idx_]]), 0.5 * (nt.y[a_[idx_]] + nt.y[b_[idx_]])
        answer = []
        for f_ in results:
            bx = f_["box"]
            inside_ = (mx_ >= bx[0]) & (mx_ <= bx[2]) & (my_ >= bx[1]) & (my_ <= bx[3]) & (bed_[idx_] == 1)
            meet = [r_ for r_ in rows_ if r_["width_mm"] > q["reach"] and r_["left_mm"] > 0 and not (r_["box"][2] < bx[0] or r_["box"][0] > bx[2] or r_["box"][3] < bx[1] or r_["box"][1] > bx[3])]
            answer.append(dict(superficial_mm_in_the_box_of_the_case=round(float(br_["seg"][inside_].sum()), 3), of_it_on_no_way_mm=round(float(br_["seg"][inside_ & dead_].sum()), 3),
                               branches_left_standing_that_meet_the_box=[dict(width_mm=r_["width_mm"], left_mm=r_["left_mm"], hangs_on=r_["hangs_on"]) for r_ in meet]))
        return answer

    for label, params, halo in (("as_delivered (the same count, for comparison)", None, args.halo), ("without_sleeves (sleeve_scale 0)", {"sleeve_scale": 0.0}, args.halo),
                                ("with_the_prototype's_capillaries_under_arteries (under_artery_every 0.8 mm)", {"under_artery_every": 0.8}, args.halo),
                                ("with_a_halo_of_1.5_mm", None, 1.5)):
        for f_, got in zip(results, dead_here(params, halo)):
            f_.setdefault("built_again", {})[label] = got
        print(label, [f_["built_again"][label] for f_ in results])
(out_dir / f"e{args.seed}_{args.tag or f'{args.side:g}'}.json").write_text(json.dumps(results, indent=1) + "\n")
print(len(results), "branches")
