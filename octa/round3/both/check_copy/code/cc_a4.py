"""check_copy: rule A4 by counters of my own, on one build (PREFIX_* as saved, and PREFIX.int.npz, the pieces of the built box before the tables).

    cc_a4.py PREFIX [--solve]     prints one JSON row; --solve: the second method (currents) beside the first (blocks), on the built box

What is counted (field proper = the field without its margin; a piece belongs where its middle lies):
 on no way     pieces that are not drawn and lie on no way from a drawn artery to a drawn vein, (i) in the graph of the whole BUILT box as field.build
               leaves it, (ii) in the graph of what is SAVED (there a part that hangs on the cut of the save box is told apart from one that does not)
 blind ends    nodes that are not drawn and have exactly one piece (saved graph)
 islands       connected parts of what is saved that hold no drawn piece and do not come within 0.06 mm of the cut of the save box
 bare tips     ends of drawn vessels (a drawn node with one drawn piece) at which no piece stands that is not drawn (saved graph)"""
import json, sys
import numpy as np
import pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import cc_lib as L

prefix = sys.argv[1]
solve = "--solve" in sys.argv
meta = json.load(open(prefix + ".json"))
cx, cy = meta["field"]["centre"]; side, margin = meta["field"]["side"], meta["field"]["margin"]
proper = (cx - side / 2, cy - side / 2, cx + side / 2, cy + side / 2)
savebox = (proper[0] - margin, proper[1] - margin, proper[2] + margin, proper[3] + margin)
out = dict(prefix=prefix.rsplit("/", 1)[-1], seed=meta["seed"], centre=[cx, cy], side=side)

# ------------------------------------------------------------------ what is saved
nodes = pd.read_parquet(prefix + "_nodes.parquet"); seg = pd.read_parquet(prefix + "_segments.parquet")
x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
a, b, role, kind, bed = (seg[c].to_numpy() for c in ("a", "b", "role", "kind", "bed"))
n = len(nodes)
drawn = role == 0
length = np.hypot(x[a] - x[b], y[a] - y[b])
mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
drawn_node = np.zeros(n, bool); drawn_node[a[drawn]] = True; drawn_node[b[drawn]] = True
node_type = np.zeros(n, np.int64)
node_type[a[drawn]] = kind[drawn]; node_type[b[drawn]] = kind[drawn]
mixed = int(((np.bincount(a[drawn], weights=(kind[drawn] == 1), minlength=n) + np.bincount(b[drawn], weights=(kind[drawn] == 1), minlength=n) > 0)
             & (np.bincount(a[drawn], weights=(kind[drawn] == 2), minlength=n) + np.bincount(b[drawn], weights=(kind[drawn] == 2), minlength=n) > 0)).sum())
o = ~drawn
alive, chain, deg_o = L.live_by_blocks(n, a[o], b[o], drawn_node, node_type, 1, 2)
dead = np.zeros(len(a), bool); dead[np.flatnonzero(o)] = ~alive
in_proper = L.in_box(mx, my, proper)
rim = 0.06
near_cut = ~L.in_box(x, y, savebox, -rim)  # nodes within 0.06 mm of the cut of the save box (or outside it)
grp, ngrp = L.groups(n, a, b, dead)
didx = np.flatnonzero(dead)
touches_cut = np.zeros(ngrp, bool)
if ngrp:
    np.logical_or.at(touches_cut, grp, near_cut[a[didx]] | near_cut[b[didx]])
dead_inner = np.zeros(len(a), bool); dead_inner[didx] = ~touches_cut[grp]
dead_cut = dead & ~dead_inner
deg_all = np.bincount(np.r_[a, b], minlength=n)
deg_drawn = np.bincount(np.r_[a[drawn], b[drawn]], minlength=n)
deg_other = deg_all - deg_drawn
blind = (deg_all == 1) & ~drawn_node
tip = drawn_node & (deg_drawn == 1)
bare = tip & (deg_other == 0)
node_proper = L.in_box(x, y, proper)
# islands
parts, part = connected_components(coo_matrix((np.ones(len(a), np.int8), (a, b)), shape=(n, n)), directed=False)
has_drawn = np.zeros(parts, bool); has_drawn[part[drawn_node]] = True
at_cut = np.zeros(parts, bool); at_cut[part[near_cut]] = True
used = np.zeros(parts, bool); used[part[a]] = True
isl = used & ~has_drawn & ~at_cut
piece_isl = isl[part[a]]
isl_list = []
for p in np.flatnonzero(isl):
    s = part[a] == p
    if (s & in_proper).any():
        isl_list.append(dict(mm=round(float(length[s].sum()), 4), pieces=int(s.sum()), at=[round(float(mx[s].mean()), 3), round(float(my[s].mean()), 3)],
                             by_bed_role={f"{int(k[0])}/{int(k[1])}": int(c) for k, c in zip(*np.unique(np.column_stack([bed[s], role[s]]), axis=0, return_counts=True))}))
out["saved"] = dict(
    segments=int(len(a)), not_drawn=int(o.sum()), drawn_nodes_of_both_kinds=mixed,
    on_no_way_in_field_proper=dict(pieces=int((dead & in_proper).sum()), mm=round(float(length[dead & in_proper].sum()), 4),
                                   not_hanging_on_the_cut=dict(pieces=int((dead_inner & in_proper).sum()), mm=round(float(length[dead_inner & in_proper].sum()), 4),
                                                               by_bed={str(k): int((dead_inner & in_proper & (bed == k)).sum()) for k in range(5) if (dead_inner & in_proper & (bed == k)).any()},
                                                               where=[[round(float(mx[i]), 3), round(float(my[i]), 3), int(bed[i]), int(role[i])] for i in np.flatnonzero(dead_inner & in_proper)[:8]]),
                                   hanging_on_the_cut=dict(pieces=int((dead_cut & in_proper).sum()), mm=round(float(length[dead_cut & in_proper].sum()), 4))),
    on_no_way_in_what_is_saved_not_hanging_on_the_cut=dict(pieces=int(dead_inner.sum()), mm=round(float(length[dead_inner].sum()), 4)),
    blind_ends_in_field_proper=int((blind & node_proper).sum()), blind_ends_where=[[round(float(x[i]), 3), round(float(y[i]), 3)] for i in np.flatnonzero(blind & node_proper)[:8]],
    blind_ends_in_what_is_saved_off_the_cut=int((blind & ~near_cut).sum()),
    islands_in_field_proper=isl_list, islands_in_what_is_saved=int(isl.sum()),
    drawn_tips_in_field_proper=int((tip & node_proper).sum()), bare_tips_in_field_proper=int((bare & node_proper).sum()),
    bare_tips_where=[[round(float(x[i]), 4), round(float(y[i]), 4), int(node_type[i]), round(float(2e3 * seg["radius"].to_numpy()[drawn & ((a == i) | (b == i))].max()), 2)] for i in np.flatnonzero(bare & node_proper)[:12]],
)

# ------------------------------------------------------------------ the built box, as field.build leaves it
try:
    d = np.load(prefix + ".int.npz")
except FileNotFoundError:
    d = None
if d is not None:
    ia, ib, irole, ibed = d["a"], d["b"], d["role"], d["bed"]
    ix, iy = d["x"], d["y"]
    tn = int(d["tree_nodes"]); tt = d["t_type"]; art, vein, tree_role = int(d["artery"]), int(d["vein"]), int(d["tree_role"])
    nn = len(ix)
    idrawn_node = np.arange(nn) < tn
    itype = np.zeros(nn, np.int64); itype[:tn] = tt
    io = irole != tree_role
    ilen = np.hypot(ix[ia] - ix[ib], iy[ia] - iy[ib])
    imx, imy = 0.5 * (ix[ia] + ix[ib]), 0.5 * (iy[ia] + iy[ib])
    ialive, ichain, _ = L.live_by_blocks(nn, ia[io], ib[io], idrawn_node, itype, art, vein)
    idead = np.zeros(len(ia), bool); idead[np.flatnonzero(io)] = ~ialive
    ip = L.in_box(imx, imy, proper); isv = L.in_box(imx, imy, tuple(d["save_box"]))
    made = d["made"]; left = d["left"]
    # blind ends and islands in the built box
    ideg = np.bincount(np.r_[ia, ib], minlength=nn)
    iblind = (ideg == 1) & ~idrawn_node
    inode_p = L.in_box(ix, iy, proper)
    parts, part = connected_components(coo_matrix((np.ones(int(io.sum()), np.int8), (ia[io], ib[io])), shape=(nn, nn)), directed=False)
    hd = np.zeros(parts, bool); hd[part[:tn]] = True
    piece_island = np.zeros(len(ia), bool); piece_island[np.flatnonzero(io)] = ~hd[part[ia[io]]]
    tips = d["tips"]
    touched = np.zeros(nn, bool); touched[ia[io]] = True; touched[ib[io]] = True
    bare_i = tips[~touched[tips]] if len(tips) else np.zeros(0, np.int64)
    bare_p = bare_i[inode_p[bare_i]] if len(bare_i) else bare_i
    # pieces of the dump whose middle lies in what is saved, against the saved table (does the last peel take anything there?)
    out["built"] = dict(
        pieces=int(len(ia)), not_drawn=int(io.sum()), made_by_the_bed=int(made.sum()), flagged_left_standing=int(left.sum()),
        save_box_of_the_dump=[round(float(v), 4) for v in d["save_box"]], save_box_of_the_description=[round(float(v), 4) for v in savebox],
        on_no_way=dict(pieces=int(idead.sum()), mm=round(float(ilen[idead].sum()), 4)),
        on_no_way_in_what_is_saved=dict(pieces=int((idead & isv).sum()), mm=round(float(ilen[idead & isv].sum()), 4), of_the_bed=int((idead & isv & made).sum()),
                                        by_bed={str(k): int((idead & isv & (ibed == k)).sum()) for k in range(5) if (idead & isv & (ibed == k)).any()}),
        on_no_way_in_field_proper=dict(pieces=int((idead & ip).sum()), mm=round(float(ilen[idead & ip].sum()), 4), of_the_bed=int((idead & ip & made).sum()),
                                       by_bed={str(k): int((idead & ip & (ibed == k)).sum()) for k in range(5) if (idead & ip & (ibed == k)).any()},
                                       where=[[round(float(imx[i]), 3), round(float(imy[i]), 3), int(ibed[i]), int(irole[i]), bool(made[i])] for i in np.flatnonzero(idead & ip)[:8]]),
        blind_ends_in_the_built_box=int(iblind.sum()), blind_ends_in_field_proper=int((iblind & inode_p).sum()), island_pieces_in_field_proper=int((piece_island & ip).sum()),
        island_mm_in_field_proper=round(float(ilen[piece_island & ip].sum()), 4),
        tips_given_to_the_ties=int(len(tips)), bare_tips_in_field_proper=int(len(bare_p)),
        bare_tips_where=[[round(float(ix[i]), 4), round(float(iy[i]), 4), int(itype[i])] for i in bare_p[:12]],
        not_drawn_with_middle_in_what_is_saved=int((io & isv).sum()), not_drawn_saved=int(o.sum()), not_drawn_fewer_in_the_tables=int((io & isv).sum()) - int(o.sum()),
        flagged_left_standing_in_what_is_saved=int((left & isv).sum()),
    )
    if solve:
        salive, info = L.live_by_solve(nn, ia[io], ib[io], idrawn_node, itype, art, vein)
        out["built"]["second_method"] = dict(pieces_that_the_two_methods_decide_otherwise=int((salive != ialive).sum()), **info)
print(json.dumps(out))
