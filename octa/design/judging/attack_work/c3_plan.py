"""C3 (S3, S8, S9): the plan of an eye by sections 4, 5.1, 5.2 and 5.4 "per eye", on a real node table.

The lattice of places, the ties to the nearest vessel, the kinds of pathways, collecting
venules, demands, and the pressures of the two trees from the flows of the node table (scaled
to the blood flow of the eye). Within 3.2 mm of the fovea. Usage: c3_plan.py SEED
Places where the text leaves a choice are marked OPEN.
"""
import json, os, sys, time
import numpy as np
from scipy.spatial import cKDTree
import speclib as sl
import hemo
from tissue import hash01

seed = int(sys.argv[1]); t0 = time.time()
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
REACH, PITCH, R_MAX = 0.30, 0.25, 3.2
out = dict(seed=seed, rows=int(n), caliber=float(eye.anat["eye"]["caliber"]))

# ---------------------------------------------------------------- pathways of kind (a): maximal subtrees of pathway vessels
depth = np.zeros(n, np.int64); order = [np.flatnonzero(~has)]
level = np.zeros(n, bool); level[~has] = True
children = [[] for _ in range(n)]
for i in np.flatnonzero(has):
    children[par[i]].append(i)
frontier = list(np.flatnonzero(~has)); bfs = []
while frontier:
    nxt = []
    for p in frontier:
        nxt.extend(children[p])
    bfs.extend(nxt); frontier = nxt
bfs = np.array(bfs)
start = has & ~kept & (kept[safe] | ~has[safe])
label = np.full(n, -1)
label[start] = np.flatnonzero(start)
for i in bfs:
    if has[i] and not kept[i] and label[i] < 0:
        label[i] = label[par[i]]
starts = np.flatnonzero(start)
name = np.full(n, -1)
for s in starts:                      # the tissue site of the first node with a site on its main course
    i = s
    while site[i] < 0 and children[i]:
        i = max(children[i], key=lambda c: flow[c])
    name[s] = site[i]
r_node = np.hypot(xy[:, 0], xy[:, 1])
near_starts = starts[r_node[starts] < R_MAX]
out["pathways_a"] = dict(count_within_3_2_mm=int(len(near_starts)), without_a_site_on_main_course=int((name[near_starts] < 0).sum()),
                         arterial=int((vtype[near_starts] == 1).sum()), venous=int((vtype[near_starts] == 2).sum()))
both = np.intersect1d(name[near_starts][vtype[near_starts] == 1], name[near_starts][vtype[near_starts] == 2])
out["pathways_a"]["site_names_used_by_an_arterial_and_a_venous_pathway"] = int((both >= 0).sum())
u, c = np.unique(name[near_starts][name[near_starts] >= 0] * 4 + vtype[near_starts][name[near_starts] >= 0], return_counts=True)
out["pathways_a"]["same_name_and_type_twice"] = int((c > 1).sum())

# ---------------------------------------------------------------- pieces of 12 um near the fovea
segs = np.flatnonzero(has & ((r_node < R_MAX + 0.6) | (r_node[safe] < R_MAX + 0.6)))
cnt = np.maximum(np.ceil(length[segs] / 0.012).astype(int), 1)
rep = np.repeat(np.arange(len(segs)), cnt); first = np.cumsum(cnt) - cnt
tt = (np.arange(cnt.sum()) - first[rep] + 0.5) / cnt[rep]
prow = segs[rep]
pxy = xy[safe[prow]] + (xy[prow] - xy[safe[prow]]) * tt[:, None]
ptip = tip[prow] & (np.arange(cnt.sum()) - first[rep] == cnt[rep] - 1)       # the last piece of a tip
pkept, ptype = kept[prow], vtype[prow]

def nearest(points, mask, k=6):
    """Nearest piece among those of `mask`, the tip of a vessel counting 40 um nearer (OPEN: the
    reach is tested on the true distance)."""
    idx = np.flatnonzero(mask)
    if len(idx) == 0:
        return np.full(len(points), np.inf), np.full(len(points), -1)
    d, j = cKDTree(pxy[idx]).query(points, k=min(k, len(idx)))
    if d.ndim == 1:
        d, j = d[:, None], j[:, None]
    adj = d - 0.04 * ptip[idx[j]]
    best = np.argmin(adj, axis=1); rows = np.arange(len(points))
    return d[rows, best], idx[j[rows, best]]

def choose(points, pathway_mask, kept_mask):
    """A pathway vessel is preferred to a kept vessel when it is no more than 1.5 times as far."""
    dp, jp = nearest(points, pathway_mask); dk, jk = nearest(points, kept_mask)
    use_p = (dp <= REACH) & ((dp <= 1.5 * dk) | (dk > REACH))
    use_k = ~use_p & (dk <= REACH)
    piece = np.where(use_p, jp, np.where(use_k, jk, -1)); dist = np.where(use_p, dp, np.where(use_k, dk, np.inf))
    return piece, dist, use_p, use_k

# ---------------------------------------------------------------- lattice of places (5.1)
angle = 0.5 * np.pi * float(hash01(seed, 900, np.int64(17)))
span = int(R_MAX / PITCH) + 3
i, j = np.meshgrid(np.arange(-span, span), np.arange(-span, span)); i, j = i.ravel(), j.ravel()
rad = 0.2 * PITCH * np.sqrt(hash01(seed, 901, i, j, np.int64(1))); ang = 2 * np.pi * hash01(seed, 901, i, j, np.int64(2))
ax, ay = PITCH * (i + 0.5), PITCH * (j + 0.5)
q = np.column_stack([ax * np.cos(angle) - ay * np.sin(angle) + rad * np.cos(ang), ax * np.sin(angle) + ay * np.cos(angle) + rad * np.sin(ang)])
rq = np.hypot(q[:, 0], q[:, 1])
zone = eye.edge_radius(np.arctan2(q[:, 1], q[:, 0]))
m = (rq < R_MAX) & (rq > zone)
q, i, j, rq = q[m], i[m], j[m], rq[m]
feeding = (i + j) % 2 == 0
g1 = eye.fill_in(1, q[:, 0], q[:, 1]) >= 0.5
g2 = (eye.fill_in(2, q[:, 0], q[:, 1]) >= 0.5) & eye.exists(2, q[:, 0], q[:, 1])
out["lattice"] = dict(cells=int(len(q)), feeding=int(feeding.sum()), bed1_exists=int(g1.sum()), bed2_exists=int(g2.sum()))

# ---------------------------------------------------------------- feeding ties (5.2, item 1)
fq = q[feeding]
piece, dist, on_p, on_k = choose(fq, (ptype == 1) & ~pkept, (ptype == 1) & pkept)
tied = piece >= 0
f_root_row = np.where(tied, prow[np.maximum(piece, 0)], -1)
f_path = np.where(on_p, label[np.maximum(f_root_row, 0)], -1)                      # the pathway (a) of the root, -1 for a tie on a kept vessel
key = np.where(on_p, name[np.maximum(f_path, 0)], -(2 + (i[feeding] * 100003 + j[feeding])))
kind_i = hash01(seed, 910, key) < 0.21
ring = (rq[feeding] > 0.5) & (rq[feeding] < 1.4)
area_ring = np.pi * (1.4**2 - 0.5**2)
out["feeding_ties"] = dict(cells=int(len(fq)), no_arterial_piece_within_reach=int((~tied).sum()), share_failed=float((~tied).mean()),
                           on_pathway_vessel=int(on_p.sum()), on_kept_vessel=int(on_k.sum()),
                           length_um_median_p90_max=[float(1e3 * np.median(dist[tied])), float(1e3 * np.percentile(dist[tied], 90)), float(1e3 * dist[tied].max())],
                           share_of_cells_on_I_pathways=float(kind_i[tied].mean()))
# how many feeding cells hang on one pathway (a), and how the "I" cells clump
upath, ucount = np.unique(f_path[on_p], return_counts=True)
out["feeding_ties"]["cells_per_pathway_a_mean_max"] = [float(ucount.mean()), int(ucount.max())]
arterial_a = near_starts[(vtype[near_starts] == 1)]
out["feeding_ties"]["arterial_pathways_a_without_any_feeding_cell"] = float(1.0 - np.isin(arterial_a, upath).mean())
tree_f = cKDTree(fq)
dnn, jnn = tree_f.query(fq, k=5)
i_cell = kind_i & tied
out["feeding_ties"]["I_cells_with_an_I_cell_among_4_nearest_feeding_cells"] = float(i_cell[jnn[i_cell][:, 1:]].any(axis=1).mean()) if i_cell.any() else None
out["feeding_ties"]["expected_if_independent"] = float(1 - (1 - i_cell.mean()) ** 4)

# ---------------------------------------------------------------- venous kinds, draining ties (5.2, item 2)
shares = (("S", 0.33), ("SI", 0.25), ("SID", 0.155), ("ID", 0.18), ("I", 0.05), ("D", 0.025), ("SD", 0.01))
def venous_kind(keys):
    h = hash01(seed, 911, keys); edges = np.cumsum([s for _, s in shares])
    return np.array([k for k, _ in shares], dtype=object)[np.minimum(np.searchsorted(edges, h, side="right"), len(shares) - 1)]
vk = np.full(n, "", dtype=object)
ven_starts = starts[vtype[starts] == 2]
vk[ven_starts] = venous_kind(name[ven_starts])
piece_kind = np.where(label[prow] >= 0, vk[np.maximum(label[prow], 0)], "")
holds = lambda letter: np.array([letter in k for k in piece_kind])
dq = q[~feeding]
drain = {}
for bed, letter, exist in ((1, "S", g1[~feeding]), (2, "I", g2[~feeding])):
    piece_d, dist_d, on_pd, on_kd = choose(dq, (ptype == 2) & ~pkept & holds(letter), (ptype == 2) & pkept)
    piece_any, dist_any, _, _ = choose(dq, (ptype == 2) & ~pkept, (ptype == 2) & pkept)
    widened = (piece_d < 0) & (piece_any >= 0)
    final = np.where(piece_d >= 0, piece_d, piece_any); fdist = np.where(piece_d >= 0, dist_d, dist_any)
    ok = (final >= 0) & exist
    drain[bed] = dict(piece=final, dist=fdist, ok=ok, on_kept=on_kd & (piece_d >= 0))
    out[f"draining_ties_bed{bed}"] = dict(places=int(exist.sum()), tied=int(ok.sum()), no_venous_piece_within_reach=int((exist & (final < 0)).sum()),
                                          kind_widened=int((widened & exist).sum()), on_kept_vein=int((drain[bed]["on_kept"] & exist).sum()),
                                          length_um_median_p90_max=[float(1e3 * np.median(fdist[ok])), float(1e3 * np.percentile(fdist[ok], 90)), float(1e3 * fdist[ok].max())])

# ---------------------------------------------------------------- collecting venules (5.2, item 3)
ven_near = ven_starts[r_node[ven_starts] < R_MAX]
def tip_of(s):
    i_ = s
    while children[i_]:
        i_ = max(children[i_], key=lambda c: flow[c])
    return i_
tips_v = np.array([tip_of(s) for s in ven_near])
has_d = np.array(["D" in k for k in vk[ven_near]])
tree_d = cKDTree(xy[tips_v[has_d]]) if has_d.any() else None
d_cover = tree_d.query(xy[tips_v])[0] if tree_d is not None else np.full(len(ven_near), np.inf)
gets = has_d | (d_cover > 0.45)                 # OPEN: "within 0.45 mm" is measured from tip to tip here
h1, h2 = hash01(seed, 912, name[ven_near], np.int64(1)), hash01(seed, 912, name[ven_near], np.int64(2))
foot = xy[tips_v] + (0.26 * np.sqrt(h1))[:, None] * np.column_stack([np.cos(2 * np.pi * h2), np.sin(2 * np.pi * h2)])
prio = hash01(seed, 912, name[ven_near], np.int64(3))
cand = np.flatnonzero(gets)
keepf = np.ones(len(cand), bool)
if len(cand) > 1:
    for a_, b_ in cKDTree(foot[cand]).query_pairs(float(os.environ.get('COLLECT_APART', '0.25'))):
        if keepf[a_] and keepf[b_]:
            keepf[a_ if prio[cand[a_]] < prio[cand[b_]] else b_] = False       # the higher priority stays (one pass; OPEN: the rule is not said to be iterated)
feet = foot[cand[keepf]]
rf = np.hypot(feet[:, 0], feet[:, 1])
ring_v = (r_node[tips_v] > 0.5) & (r_node[tips_v] < 1.4)
out["collecting_venules"] = dict(venous_pathways_a_per_mm2_ring=float(ring_v.sum() / area_ring), with_D_by_hash=float(has_d[ring_v].mean()),
                                 given_one_by_kind_or_cover=float(gets[ring_v].mean()), feet_per_mm2_ring_0_5_to_1_4=float(((rf > 0.5) & (rf < 1.4)).sum() / area_ring),
                                 dropped_as_nearer_than_0_25=int((~keepf).sum()))

# ---------------------------------------------------------------- E6: pathways per mm2 with something attached (ring 0.5 to 1.4 mm)
lumen = 2e3 * radius
def top20(row):
    """The row at which the part thinner than 20 um that holds `row` leaves a vessel of 20 um or more (or -1)."""
    i_ = row
    if lumen[i_] >= 20.0:
        return -1
    while has[par[i_]] and lumen[par[i_]] < 20.0:
        i_ = par[i_]
    return i_
f_rows = f_root_row[tied]
parts_f = np.array([top20(r_) for r_ in f_rows])
direct_f = parts_f < 0                         # the tie itself leaves a vessel of 20 um or more
uf = np.unique(parts_f[~direct_f])
ring_part = lambda rows: ((r_node[rows] > 0.5) & (r_node[rows] < 1.4))
fq_t = fq[tied]
out["E6_feeding"] = dict(node_table_parts_with_a_tie_per_mm2=float(ring_part(uf).sum() / area_ring),
                         ties_on_vessels_of_20_um_or_more_per_mm2=float(((np.hypot(*fq_t[direct_f].T) > 0.5) & (np.hypot(*fq_t[direct_f].T) < 1.4)).sum() / area_ring))
d_rows = np.r_[prow[drain[1]["piece"][drain[1]["ok"]]], prow[drain[2]["piece"][drain[2]["ok"]]]]
d_xy = np.vstack([dq[drain[1]["ok"]], dq[drain[2]["ok"]]])
parts_d = np.array([top20(r_) for r_ in d_rows]); direct_d = parts_d < 0
ud = np.unique(parts_d[~direct_d])
out["E6_draining"] = dict(node_table_parts_with_a_tie_per_mm2=float(ring_part(ud).sum() / area_ring),
                          ties_on_vessels_of_20_um_or_more_per_mm2=float(((np.hypot(*d_xy[direct_d].T) > 0.5) & (np.hypot(*d_xy[direct_d].T) < 1.4)).sum() / area_ring))

# ---------------------------------------------------------------- demand and tree pressures (5.4, per eye)
w, pts = eye.src["weight"], eye.src["pts"]
tree_s = cKDTree(pts)
hk = 0.35
def rho(points):
    out_ = np.zeros(len(points))
    for k_, nb in enumerate(tree_s.query_ball_point(points, hk)):
        if nb:
            d2 = ((pts[nb] - points[k_]) ** 2).sum(1) / hk**2
            out_[k_] = (w[nb] * (1 - d2) ** 2).sum() * 3.0 / (np.pi * hk**2)
    return out_
scale = eye.t["blood_flow_ul_min"] / 60.0 / w.sum()         # mm3/s per mm2 of tissue demand
cell_flow = rho(fq) * 2 * PITCH**2 * scale * 1e6           # pL/s per feeding cell
rfq = rq[feeding]
out["demand"] = dict(blood_flow_ul_min=float(eye.t["blood_flow_ul_min"]), pl_s_per_mm2_of_demand=float(scale * 1e6),
                     per_feeding_cell_pl_s={"within 0.75 mm": float(cell_flow[rfq < 0.75].mean()), "0.75 to 1.5 mm": float(cell_flow[(rfq >= 0.75) & (rfq < 1.5)].mean()),
                                            "1.5 to 3 mm": float(cell_flow[(rfq >= 1.5) & (rfq < 3.0)].mean())},
                     per_area_ul_min_mm2={"within 0.75 mm": float(cell_flow[rfq < 0.75].mean() / 0.125 * 60e-6), "0.75 to 1.5 mm": float(cell_flow[(rfq >= 0.75) & (rfq < 1.5)].mean() / 0.125 * 60e-6)})
q_seg = flow * scale
g_seg = hemo.conductance(radius, np.maximum(length, 1e-6), 0.42)
dp = np.where(has, q_seg / g_seg / hemo.MMHG, 0.0)
# path_sum wants parents as positions with -1 for roots
drop = hemo.path_sum(par.copy(), dp)
pressure = np.where(vtype == 1, 62.0 - drop, 18.0 + drop)
pa = pressure[f_rows]
out["pressure"] = dict(arterial_tree_at_feeding_roots_mmHg_p5_median_p95=[float(np.percentile(pa, 5)), float(np.median(pa)), float(np.percentile(pa, 95))],
                       feeding_roots_below_30_mmHg=float((pa < 30).mean()), feeding_roots_below_18_mmHg=float((pa < 18).mean()))
for bed in (1, 2):
    ok = drain[bed]["ok"]; rows_d = prow[drain[bed]["piece"][ok]]; pv = pressure[rows_d]; pos = dq[ok]
    tr = cKDTree(pos); dd, jj = tr.query(pos, k=min(5, len(pos)))
    diff = np.abs(pv[jj[:, 1:]] - pv[:, None]); near = dd[:, 1:] < 0.6
    spread = np.array([np.ptp(np.r_[pv[k_], pv[jj[k_, 1:]][near[k_]]]) for k_ in range(len(pos))])
    out["pressure"][f"venous_tree_at_draining_roots_bed{bed}_mmHg_p5_median_p95"] = [float(np.percentile(pv, 5)), float(np.median(pv)), float(np.percentile(pv, 95))]
    out["pressure"][f"bed{bed}_difference_to_the_nearest_draining_root_mmHg_median_p75_p90"] = [float(np.percentile(diff[:, 0], 50)), float(np.percentile(diff[:, 0], 75)), float(np.percentile(diff[:, 0], 90))]
    out["pressure"][f"bed{bed}_range_over_a_root_and_its_4_nearest_mmHg_median_p90"] = [float(np.median(spread)), float(np.percentile(spread, 90))]
    # the head that the trees leave for the bed: arterial pressure at the nearest feeding root less the venous pressure here
    df_, jf_ = cKDTree(fq_t).query(pos)
    head = pa[jf_] - pv
    out["pressure"][f"bed{bed}_arterial_root_less_venous_root_for_neighbours_mmHg_p5_median_p95"] = [float(np.percentile(head, 5)), float(np.median(head)), float(np.percentile(head, 95))]
    out["pressure"][f"bed{bed}_share_of_neighbours_with_less_than_15_mmHg"] = float((head < 15).mean())
    out["pressure"][f"bed{bed}_share_negative"] = float((head < 0).mean())

# ---------------------------------------------------------------- ties as vessels: length per area, the zone
inner = rfq[tied] < 3.0
tie_len_f = dist[tied]
out["ties_as_vessels"] = dict(feeding_arterioles_mm_per_mm2=float(tie_len_f[inner].sum() / (np.pi * 9.0)),
                              draining_bed1_mm_per_mm2=float(drain[1]["dist"][drain[1]["ok"]].sum() / (np.pi * R_MAX**2)),
                              draining_bed2_mm_per_mm2=float(drain[2]["dist"][drain[2]["ok"]].sum() / (np.pi * R_MAX**2)))
def crosses_zone(a, b, samples=40):
    hit = np.zeros(len(a), bool)
    for s in np.linspace(0, 1, samples):
        p_ = a + (b - a) * s
        hit |= np.hypot(p_[:, 0], p_[:, 1]) < eye.edge_radius(np.arctan2(p_[:, 1], p_[:, 0]))
    return hit
out["ties_as_vessels"]["feeding_ties_through_the_avascular_zone"] = int(crosses_zone(pxy[piece[tied]], fq_t).sum())
out["ties_as_vessels"]["draining_ties_bed1_through_the_avascular_zone"] = int(crosses_zone(pxy[drain[1]["piece"][drain[1]["ok"]]], dq[drain[1]["ok"]]).sum())

# ---------------------------------------------------------------- tips (5.2, item 6)
tips_near = np.flatnonzero(tip & (r_node < 3.0))
roots_xy = {1: pxy[piece[tied]], 2: np.vstack([pxy[drain[1]["piece"][drain[1]["ok"]]], pxy[drain[2]["piece"][drain[2]["ok"]]]])}
places_xy = {1: fq_t, 2: np.vstack([dq[drain[1]["ok"]], dq[drain[2]["ok"]]])}
tip_stats = {}
for t, nm in ((1, "arterial"), (2, "venous")):
    tt_ = tips_near[vtype[tips_near] == t]
    d_root = cKDTree(roots_xy[t]).query(xy[tt_])[0]
    bare = d_root > 0.03
    d_place = cKDTree(places_xy[t]).query(xy[tt_][bare])[0]
    tip_stats[nm] = dict(tips=int(len(tt_)), per_mm2=float(len(tt_) / (np.pi * 9.0)), without_a_tie_within_30_um=float(bare.mean()),
                         of_these_no_place_within_reach=float((d_place > REACH).mean()),
                         extra_tie_length_um_median_p90=[float(1e3 * np.median(d_place[d_place <= REACH])), float(1e3 * np.percentile(d_place[d_place <= REACH], 90))],
                         extra_ties_mm_per_mm2=float(d_place[d_place <= REACH].sum() / (np.pi * 9.0)))
out["tips"] = tip_stats
out["seconds"] = round(time.time() - t0, 1)
json.dump(out, open(f"c3_{seed}" + ("" if "COLLECT_APART" not in os.environ else "_apart" + os.environ["COLLECT_APART"]) + ".json", "w"), indent=1)
print(json.dumps(out, indent=1))
