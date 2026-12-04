"""W1: the order of the ties as the answers rewrite it (faults 3, 12, 18, 31), on real node tables.

Order: (0) kept / pathway vessels, pathways of the node table and their kinds; (1) collecting
venules on those pathways alone, the trunk entering at the tip; (2) places of the lattice,
moved out of sleeves; (3) every cell takes a free tip of its side within `tip_reach` (nearest
pairs first), else the nearest piece; (4) a cell on an "I" pathway keeps its place of bed 1,
tied to the nearest kept artery or "SI" pathway; (5) tips that are still bare get a tie.
Counts what the attacker counted for the order as written (c3_plan.py), so that the two can
be laid side by side. Usage: w1_wiring.py SEED [tip_reach] [collecting_apart] [i_share]
"""
import json
import sys
import time

import numpy as np
from scipy.spatial import cKDTree

import rig2
from rig2 import OPT, sl
from tissue import hash01

seed = int(sys.argv[1]); t0 = time.time()
TIP_REACH = float(sys.argv[2]) if len(sys.argv) > 2 else 0.20
APART = float(sys.argv[3]) if len(sys.argv) > 3 else 0.15
I_SHARE = float(sys.argv[4]) if len(sys.argv) > 4 else 0.21
VARIANT = sys.argv[5] if len(sys.argv) > 5 else "takeover"   # takeover | hash
REACH, PITCH, R_MAX, JITTER = 0.30, 0.25, 3.2, 0.2
eye = sl.Eye(seed)
nodes = eye.nodes
n = len(nodes)
xy = nodes[["x", "y"]].to_numpy(float); par = nodes["parent"].to_numpy(); radius = nodes["radius"].to_numpy(float)
vtype = nodes["vtype"].to_numpy(); flow = nodes["flow"].to_numpy(float); site = nodes["site"].to_numpy()
has = par >= 0
safe = np.maximum(par, 0)
length = np.where(has, np.hypot(*(xy - xy[safe]).T), 0.0)
kept = has & (flow >= 0.205)
nchild = np.bincount(par[has], minlength=n)
tip = has & (nchild == 0)
r_node = np.hypot(xy[:, 0], xy[:, 1])
out = dict(seed=seed, tip_reach=TIP_REACH, collecting_apart=APART, i_share=I_SHARE, variant=VARIANT)

# ---------------------------------------------------------------- pathways of the node table (maximal subtrees of pathway vessels)
children = [[] for _ in range(n)]
for i in np.flatnonzero(has):
    children[par[i]].append(i)
frontier = list(np.flatnonzero(~has)); bfs = []
while frontier:
    nxt = []
    for p in frontier:
        nxt.extend(children[p])
    bfs.extend(nxt); frontier = nxt
start = has & ~kept & (kept[safe] | ~has[safe])
label = np.full(n, -1)
label[start] = np.flatnonzero(start)
for i in bfs:
    if has[i] and not kept[i] and label[i] < 0:
        label[i] = label[par[i]]
starts = np.flatnonzero(start)
name = np.full(n, -1)
main_tip = np.full(n, -1)
for s in starts:                      # main course: the child of the larger flow, then of the lower site
    i = s
    while site[i] < 0 and children[i]:
        i = max(children[i], key=lambda c: (flow[c], -site[c]))
    name[s] = site[i]
    i = s
    while children[i]:
        i = max(children[i], key=lambda c: (flow[c], -site[c]))
    main_tip[s] = i
key_of = lambda s: name[s] * 4 + vtype[s]          # (type, site)
art_starts, ven_starts = starts[vtype[starts] == 1], starts[vtype[starts] == 2]
kind_art = np.full(n, "", dtype=object)
kind_art[art_starts] = np.where((hash01(seed, 910, key_of(art_starts)) < I_SHARE) & (VARIANT == "hash"), "I", "SI")
shares = (("S", 0.33), ("SI", 0.25), ("SID", 0.155), ("ID", 0.18), ("I", 0.05), ("D", 0.025), ("SD", 0.01))
edges_ = np.cumsum([s for _, s in shares])
kind_ven = np.full(n, "", dtype=object)
kind_ven[ven_starts] = np.array([k for k, _ in shares], dtype=object)[np.minimum(np.searchsorted(edges_, hash01(seed, 911, key_of(ven_starts)), side="right"), len(shares) - 1)]

# ---------------------------------------------------------------- fields of bed 1 and 2 (kinds with arterial sleeves), bed 3
box = (-R_MAX - 0.5, R_MAX + 0.5, -R_MAX - 0.5, R_MAX + 0.5)
ves = eye.vessel_samples((box[0] - 0.5, box[1] + 0.5, box[2] - 0.5, box[3] + 0.5))
_, _, _, kind1, edge1, target1 = rig2.bed_fields(eye, 1, ves)
_, _, _, kind2, _, target2 = rig2.bed_fields(eye, 2, None)
_, _, _, kind3, _, target3 = rig2.bed_fields(eye, 3, None)

# ---------------------------------------------------------------- (1) collecting venules on the pathways of the node table alone
tips_v = main_tip[ven_starts]
has_d = np.array(["D" in k for k in kind_ven[ven_starts]])
d_cover = cKDTree(xy[tips_v[has_d]]).query(xy[tips_v])[0] if has_d.any() else np.full(len(ven_starts), np.inf)
gets = has_d | (d_cover > 0.45)                       # cover measured from tip to tip
kv = key_of(ven_starts)
h1, h2, prio = hash01(seed, 912, kv, np.int64(1)), hash01(seed, 912, kv, np.int64(2)), hash01(seed, 912, kv, np.int64(3))
foot = xy[tips_v] + (0.26 * np.sqrt(h1))[:, None] * np.column_stack([np.cos(2 * np.pi * h2), np.sin(2 * np.pi * h2)])
gets &= target3(foot) > 0
cand = np.flatnonzero(gets)
pairs = np.array(sorted(cKDTree(foot[cand]).query_pairs(APART))).reshape(-1, 2)
keepf = sl.keep_apart(len(cand), pairs[:, 0], pairs[:, 1], prio[cand], 3) if len(pairs) else np.ones(len(cand), bool)   # as the hard core, three passes
collecting = np.zeros(len(ven_starts), bool); collecting[cand[keepf]] = True
feet = foot[collecting]
rf = np.hypot(feet[:, 0], feet[:, 1])
area_ring = np.pi * (1.4**2 - 0.5**2)
near_v = r_node[tips_v] < R_MAX
ring_v = (r_node[tips_v] > 0.5) & (r_node[tips_v] < 1.4)
out["collecting_venules"] = dict(venous_pathways_per_mm2_ring=float(ring_v.sum() / area_ring), kind_holds_D=float(has_d[ring_v].mean()),
                                 by_kind_or_cover=float(gets[ring_v].mean()), kept_after_apart=float(collecting[ring_v].mean()),
                                 feet_per_mm2_ring_0_5_to_1_4=float(((rf > 0.5) & (rf < 1.4)).sum() / area_ring),
                                 dropped=int((~keepf).sum()), nearest_other_foot_um_p5_median=[float(1e3 * np.percentile(cKDTree(feet).query(feet, k=2)[0][:, 1], q)) for q in (5, 50)])
tip_has_trunk = np.zeros(n, bool); tip_has_trunk[tips_v[collecting]] = True

# ---------------------------------------------------------------- pieces of 12 um
segs = np.flatnonzero(has & ((r_node < R_MAX + 0.6) | (r_node[safe] < R_MAX + 0.6)))
cnt = np.maximum(np.ceil(length[segs] / 0.012).astype(int), 1)
rep = np.repeat(np.arange(len(segs)), cnt); first = np.cumsum(cnt) - cnt
tt = (np.arange(cnt.sum()) - first[rep] + 0.5) / cnt[rep]
prow = segs[rep]
pxy = xy[safe[prow]] + (xy[prow] - xy[safe[prow]]) * tt[:, None]
pkept, ptype = kept[prow], vtype[prow]
plabel = label[prow]


def nearest(points, mask, k=1):
    idx = np.flatnonzero(mask)
    if len(idx) == 0 or len(points) == 0:
        return np.full(len(points), np.inf), np.full(len(points), -1)
    d, j = cKDTree(pxy[idx]).query(points)
    return d, idx[j]


def choose(points, pathway_mask, kept_mask):
    """The nearest piece within reach; a pathway vessel is preferred to a kept vessel when it is no more than 1.5 times as far."""
    dp, jp = nearest(points, pathway_mask); dk, jk = nearest(points, kept_mask)
    use_p = (dp <= REACH) & ((dp <= 1.5 * dk) | (dk > REACH))
    use_k = ~use_p & (dk <= REACH)
    return np.where(use_p, jp, np.where(use_k, jk, -1)), np.where(use_p, dp, np.where(use_k, dk, np.inf)), use_p, use_k


def match(place_xy, tip_rows, reach):
    """Nearest pairs first: every place takes at most one tip and every tip at most one place."""
    taken_place = np.full(len(place_xy), -1); taken_tip = np.zeros(len(tip_rows), bool)
    if len(place_xy) == 0 or len(tip_rows) == 0:
        return taken_place
    tree = cKDTree(xy[tip_rows])
    cand_ = tree.query_ball_point(place_xy, reach)
    pr = [(round(float(np.hypot(*(place_xy[a] - xy[tip_rows[b]]))), 9), int(a), int(b)) for a, c in enumerate(cand_) for b in c]
    for d_, a, b in sorted(pr):
        if taken_place[a] < 0 and not taken_tip[b]:
            taken_place[a] = b; taken_tip[b] = True
    return taken_place


# ---------------------------------------------------------------- (2) the lattice and its places
q, ci, cj = rig2.lattice(seed, PITCH, JITTER, box)
rq = np.hypot(q[:, 0], q[:, 1])
m = rq < R_MAX
q, ci, cj, rq = q[m], ci[m], cj[m], rq[m]
feeding = (ci + cj) % 2 == 0
p1, ok1, moved1 = rig2.move_to_kind0(seed, q, ci, cj, kind1, target1, OPT["place_least"])
ang = 2 * np.pi * hash01(seed, 906, ci, cj)
p2 = p1 + 0.020 * np.column_stack([np.cos(ang), np.sin(ang)])
ok2 = target2(p2) > 0
p2b, ok2b, _ = rig2.move_to_kind0(seed, q + 0.020 * np.column_stack([np.cos(ang), np.sin(ang)]), ci, cj, kind2, target2, OPT["place_least"])
p2 = np.where(ok1[:, None], p2, p2b); ok2 = np.where(ok1, ok2, ok2b)
anchor = np.where(ok1[:, None], p1, p2)
exists = ok1 | ok2
out["lattice"] = dict(cells=int(len(q)), feeding=int(feeding.sum()), bed1_place=int(ok1.sum()), bed2_place=int(ok2.sum()), no_place_at_all=int((~exists).sum()),
                      bed1_place_moved=float((moved1[ok1] > 0).mean()))

# ---------------------------------------------------------------- (3), (4) feeding cells
tips_near = np.flatnonzero(tip & (r_node < R_MAX + 0.3))
a_tips = tips_near[vtype[tips_near] == 1]
v_tips = tips_near[vtype[tips_near] == 2]
fc = np.flatnonzero(feeding & exists)
took = match(anchor[fc], a_tips, TIP_REACH)
f_root_row = np.full(len(fc), -1); f_root_xy = np.full((len(fc), 2), np.nan); f_on_tip = took >= 0
f_root_row[f_on_tip] = a_tips[took[f_on_tip]]; f_root_xy[f_on_tip] = xy[a_tips[took[f_on_tip]]]
rest = np.flatnonzero(~f_on_tip)
piece, dist, on_p, on_k = choose(anchor[fc][rest], (ptype == 1) & ~pkept, (ptype == 1) & pkept)
okp = piece >= 0
f_root_row[rest[okp]] = prow[piece[okp]]; f_root_xy[rest[okp]] = pxy[piece[okp]]
tied = f_root_row >= 0
f_len = np.hypot(*(anchor[fc] - f_root_xy).T)
f_pathway = np.where(tied & ~kept[np.maximum(f_root_row, 0)], label[np.maximum(f_root_row, 0)], -1)     # -1: a tie on a kept artery (a pathway of its own, "SI")
f_kind = np.where(f_pathway >= 0, kind_art[np.maximum(f_pathway, 0)], "SI")
i_cell = tied & (f_kind == "I") & ok1[fc] & ok2[fc]
# the place of bed 1 of a cell on an "I" pathway: the nearest kept artery or piece of an "SI" pathway
si_piece = (ptype == 1) & ~pkept & (kind_art[np.maximum(plabel, 0)] == "SI") & (plabel >= 0)
h_piece, h_dist, h_on_p, h_on_k = choose(p1[fc][i_cell], si_piece, (ptype == 1) & pkept)
widened = h_piece < 0
inner = rq[fc] < 3.0
A_in = np.pi * 9.0
out["feeding"] = dict(cells=int(len(fc)), on_a_tip=float(f_on_tip[inner].mean()), on_the_side_of_a_pathway_vessel=float(((f_pathway >= 0) & ~f_on_tip)[inner].mean()),
                      on_a_kept_artery=float((tied & (f_pathway < 0))[inner].mean()), no_artery_within_reach=float((~tied)[inner].mean()),
                      length_um_median_p90_max=[float(1e3 * np.percentile(f_len[tied & inner], x)) for x in (50, 90, 100)],
                      length_on_tip_um_median_p90=[float(1e3 * np.percentile(f_len[f_on_tip & inner], x)) for x in (50, 90)],
                      cells_on_I_pathways=float(i_cell[inner].mean()), their_bed1_place_helper_um_median_p90=[float(1e3 * np.percentile(h_dist[~widened], x)) for x in (50, 90)] if (~widened).any() else None,
                      helper_not_found_kind_widened=int(widened.sum()),
                      ties_mm_per_mm2=float((f_len[tied & inner].sum() + h_dist[~widened & inner[i_cell]].sum()) / A_in))
# arterial tips after the lattice
a_in = a_tips[r_node[a_tips] < 3.0]
tip_tied = np.zeros(n, bool); tip_tied[f_root_row[f_on_tip]] = True
roots_a = np.vstack([f_root_xy[tied], pxy[h_piece[~widened]]]) if (~widened).any() else f_root_xy[tied]
d_root = cKDTree(roots_a).query(xy[a_in])[0]
bare = d_root > 0.03
lab_a = label[a_in]
serves1 = np.where(lab_a >= 0, kind_art[np.maximum(lab_a, 0)] == "SI", True)
takes = np.zeros(len(a_in), bool); take_len = np.zeros(len(a_in))
if VARIANT == "takeover":
    # (5a) a tip that is still bare takes over the place of bed 2 of a feeding cell within reach (nearest pairs first, one tip per place):
    #      the diving arteriole of that cell then comes from the tip, and a pathway all of whose ties are such is of kind "I"
    cells2 = np.flatnonzero(tied & ok2[fc])
    bare_rows = a_in[bare]
    got = match(p2[fc][cells2], bare_rows, REACH)
    hit = got >= 0
    idx_bare = np.flatnonzero(bare)
    takes[idx_bare[got[hit]]] = True
    take_len[idx_bare[got[hit]]] = np.hypot(*(p2[fc][cells2][hit] - xy[bare_rows[got[hit]]]).T)
# (5b) a tip that is bare even then: a tie to the nearest feeding place of a bed that its pathway serves, sharing its flow
place_pool1 = p1[fc][tied & ok1[fc]]; place_pool2 = p2[fc][tied & ok2[fc]]
d1 = cKDTree(place_pool1).query(xy[a_in])[0]; d2 = cKDTree(place_pool2).query(xy[a_in])[0]
d_extra = np.where(serves1, d1, d2)
extra = bare & ~takes & (d_extra <= REACH)
out["arterial_tips"] = dict(tips_per_mm2=float(len(a_in) / A_in), taken_by_a_cell=float(tip_tied[a_in].mean()), bare_after_the_lattice=float(bare.mean()),
                            take_over_a_place_of_bed_2_per_mm2=float(takes.sum() / A_in),
                            take_over_um_median_p90=[float(1e3 * np.percentile(take_len[takes], x)) for x in (50, 90)] if takes.any() else None,
                            take_over_mm_per_mm2=float(take_len[takes].sum() / A_in),
                            extra_ties_per_mm2=float(extra.sum() / A_in), extra_tie_um_median_p90=[float(1e3 * np.percentile(d_extra[extra], x)) for x in (50, 90)] if extra.any() else None,
                            extra_ties_mm_per_mm2=float(d_extra[extra].sum() / A_in), bare_for_good=float((bare & ~takes & ~extra).mean()))
# pathways with something attached, and the first bed their blood meets (E2)
in3 = lambda rows_: rows_[r_node[np.maximum(rows_, 0)] < 3.0]
cell_in = rq[fc] < 3.0
sel_f = tied & cell_in
used_a = np.unique(f_pathway[sel_f & (f_pathway >= 0)])
take_paths = np.unique(lab_a[takes & (lab_a >= 0)])
extra_paths = np.unique(lab_a[extra & (lab_a >= 0)])
all_used = np.union1d(np.union1d(used_a, take_paths), extra_paths)
n_direct = int((sel_f & (f_pathway < 0)).sum()) + (int(h_on_k.sum()) if VARIANT == "hash" else 0)
if VARIANT == "takeover":
    only_dive = np.setdiff1d(take_paths, np.union1d(used_a, extra_paths[kind_art[extra_paths] == "SI"]))
    n_i = len(only_dive)
    ties_superficial_first = int(sel_f.sum()); ties_intermediate_first = int(takes.sum())
else:
    n_i = int((kind_art[all_used] == "I").sum())
    ties_intermediate_first = int((sel_f & (f_kind == "I")).sum()); ties_superficial_first = int((sel_f & (f_kind != "I")).sum()) + int((~widened).sum())
art_in = art_starts[r_node[main_tip[art_starts]] < 3.0]
out["arterial_pathways"] = dict(node_table_pathways=int(len(art_in)), chosen_by_a_cell=float(np.isin(art_in, used_a).mean()),
                                with_anything_attached=float(np.isin(art_in, all_used).mean()), ties_on_kept_arteries=n_direct,
                                E2_by_pathway_share_intermediate_first=float(n_i / max(len(np.intersect1d(all_used, art_in)) + n_direct, 1)),
                                E2_by_tie_share_intermediate_first=float(ties_intermediate_first / max(ties_intermediate_first + ties_superficial_first, 1)),
                                extra_vessels_per_mm2=float((takes.sum() + extra.sum() + ((~widened).sum() if VARIANT == "hash" else 0)) / A_in),
                                extra_vessels_mm_per_mm2=float((take_len[takes].sum() + d_extra[extra].sum() + (h_dist[~widened].sum() if VARIANT == "hash" else 0.0)) / A_in))

# ---------------------------------------------------------------- draining cells
dc = np.flatnonzero(~feeding & exists)
holds = lambda rows_, letter: np.array([letter in k for k in kind_ven[np.maximum(label[rows_], 0)]]) & (label[rows_] >= 0)
piece_holds = {L_: np.array([L_ in k for k in kind_ven[np.maximum(plabel, 0)]]) & (plabel >= 0) for L_ in "SID"}
drain = {}
free_tip = ~tip_has_trunk[v_tips]                     # a tip that carries the trunk of a collecting venule is tied already
tips_of = {1: v_tips[holds(v_tips, "S")], 2: v_tips[holds(v_tips, "I")]}
tip_used = np.zeros(n, bool)
for bed, letter, okb, pos in ((1, "S", ok1[dc], p1[dc]), (2, "I", ok2[dc], p2[dc])):
    sel = np.flatnonzero(okb)
    took_d = match(pos[sel], tips_of[bed], TIP_REACH)
    root_row = np.full(len(sel), -1); root_xy = np.full((len(sel), 2), np.nan); on_tip = took_d >= 0
    root_row[on_tip] = tips_of[bed][took_d[on_tip]]; root_xy[on_tip] = xy[tips_of[bed][took_d[on_tip]]]
    tip_used[root_row[on_tip]] = True
    rest_d = np.flatnonzero(~on_tip)
    pd_, dd_, onp_, onk_ = choose(pos[sel][rest_d], (ptype == 2) & ~pkept & piece_holds[letter], (ptype == 2) & pkept)
    pa_, da_, _, _ = choose(pos[sel][rest_d], (ptype == 2) & ~pkept, (ptype == 2) & pkept)
    wid = (pd_ < 0) & (pa_ >= 0)
    fin = np.where(pd_ >= 0, pd_, pa_)
    good = fin >= 0
    root_row[rest_d[good]] = prow[fin[good]]; root_xy[rest_d[good]] = pxy[fin[good]]
    tied_d = root_row >= 0
    ln = np.hypot(*(pos[sel] - root_xy).T)
    inn = np.hypot(*pos[sel].T) < 3.0
    drain[bed] = dict(root_row=root_row, root_xy=root_xy, tied=tied_d, pos=pos[sel], len=ln, on_kept=tied_d & kept[np.maximum(root_row, 0)])
    out[f"draining_bed{bed}"] = dict(places=int(len(sel)), on_a_tip=float(on_tip[inn].mean()), on_a_kept_vein=float(drain[bed]["on_kept"][inn].mean()),
                                     no_vein_within_reach=float((~tied_d)[inn].mean()), kind_widened=int(wid.sum()),
                                     length_um_median_p90_max=[float(1e3 * np.percentile(ln[tied_d & inn], x)) for x in (50, 90, 100)],
                                     ties_mm_per_mm2=float(ln[tied_d & inn].sum() / A_in))
v_in = v_tips[r_node[v_tips] < 3.0]
roots_v = np.vstack([drain[1]["root_xy"][drain[1]["tied"]], drain[2]["root_xy"][drain[2]["tied"]], xy[tips_v[collecting]]])
bare_v = cKDTree(roots_v).query(xy[v_in])[0] > 0.03
kv_in = np.where(label[v_in] >= 0, kind_ven[np.maximum(label[v_in], 0)], "SI")
pool = {1: drain[1]["pos"][drain[1]["tied"]], 2: drain[2]["pos"][drain[2]["tied"]]}
dv1 = cKDTree(pool[1]).query(xy[v_in])[0]; dv2 = cKDTree(pool[2]).query(xy[v_in])[0]
s_ok = np.array(["S" in k for k in kv_in]); i_ok = np.array(["I" in k for k in kv_in])
d_ev = np.where(s_ok & i_ok, np.minimum(dv1, dv2), np.where(s_ok, dv1, np.where(i_ok, dv2, np.inf)))
extra_v = bare_v & (d_ev <= REACH)
out["venous_tips"] = dict(tips_per_mm2=float(len(v_in) / A_in), with_the_trunk_of_a_collecting_venule=float(tip_has_trunk[v_in].mean()), taken_by_a_place=float(tip_used[v_in].mean()),
                          bare_after_the_lattice=float(bare_v.mean()), extra_ties_per_mm2=float(extra_v.sum() / A_in),
                          extra_tie_um_median_p90=[float(1e3 * np.percentile(d_ev[extra_v], x)) for x in (50, 90)] if extra_v.any() else None,
                          extra_ties_mm_per_mm2=float(d_ev[extra_v].sum() / A_in), bare_for_good=float((bare_v & ~extra_v).mean()),
                          bare_for_good_kinds=sorted(set(kv_in[bare_v & ~extra_v])))
ven_in = ven_starts[r_node[tips_v] < 3.0]
d1ok = drain[1]["tied"] & (np.hypot(*drain[1]["pos"].T) < 3.0); d2ok = drain[2]["tied"] & (np.hypot(*drain[2]["pos"].T) < 3.0)
lab_v = label[v_in]
used_v = np.unique(np.r_[label[drain[1]["root_row"][d1ok & ~drain[1]["on_kept"]]], label[drain[2]["root_row"][d2ok & ~drain[2]["on_kept"]]],
                         ven_in[collecting[r_node[tips_v] < 3.0]], lab_v[extra_v & (lab_v >= 0)]])
used_v = np.intersect1d(used_v, ven_in)
n_direct_v = int((d1ok & drain[1]["on_kept"]).sum() + (d2ok & drain[2]["on_kept"]).sum())
coll_in = collecting[r_node[tips_v] < 3.0]
out["venous_pathways"] = dict(node_table_pathways=int(len(ven_in)), with_anything_attached=float(np.isin(ven_in, used_v).mean()),
                              ties_on_kept_veins=n_direct_v, collecting_venules=int(coll_in.sum()),
                              E5_share_with_a_collecting_venule_among_node_table_pathways_with_a_tie=float(coll_in.sum() / max(len(used_v), 1)),
                              E5_share_among_all_with_a_tie_each_tie_on_a_kept_vein_counted_as_one=float(coll_in.sum() / max(len(used_v) + n_direct_v, 1)))

# ---------------------------------------------------------------- E6: parts thinner than 20 um that leave a vessel of 20 um or more, with something attached (ring 0.5 to 1.4 mm)
lumen = 2e3 * radius


def top20(row):
    i_ = row
    if lumen[i_] >= 20.0:
        return -1
    while has[par[i_]] and lumen[par[i_]] < 20.0:
        i_ = par[i_]
    return i_


def e6(rows_, places_):
    parts = np.array([top20(r_) for r_ in rows_]); direct = parts < 0
    u = np.unique(parts[~direct])
    rp = np.hypot(*places_[direct].T)
    return float(((r_node[u] > 0.5) & (r_node[u] < 1.4)).sum() / area_ring), float(((rp > 0.5) & (rp < 1.4)).sum() / area_ring)


fa = e6(np.r_[f_root_row[tied], a_in[extra | takes]], np.vstack([anchor[fc][tied], xy[a_in[extra | takes]]]))
fv = e6(np.r_[drain[1]["root_row"][drain[1]["tied"]], drain[2]["root_row"][drain[2]["tied"]], tips_v[collecting], v_in[extra_v]],
        np.vstack([drain[1]["pos"][drain[1]["tied"]], drain[2]["pos"][drain[2]["tied"]], xy[tips_v[collecting]], xy[v_in[extra_v]]]))
out["E6_pathways_per_mm2"] = dict(feeding_parts_of_the_node_table=fa[0], feeding_ties_on_vessels_of_20_um_or_more=fa[1], feeding_total=fa[0] + fa[1],
                                  draining_parts_of_the_node_table=fv[0], draining_ties_on_vessels_of_20_um_or_more=fv[1], draining_total=fv[0] + fv[1])
out["seconds"] = round(time.time() - t0, 1)
json.dump(out, open(f"w1_{seed}_{VARIANT}_tip{TIP_REACH}_apart{APART}.json", "w"), indent=1)
print(json.dumps(out, indent=1))
