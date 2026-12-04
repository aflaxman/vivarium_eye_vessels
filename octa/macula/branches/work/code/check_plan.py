"""Checks of the branch plan of one eye, against the node table of the eye (nothing of a field is read).

    python check_plan.py SEED OUT.json [PLOT.png]

1. the fundus picture: every row of the node table of 23.5 um of average lumen and more is in the plan with the
   x, y and radius of the node table, to the last bit; a point at which a branch cuts a kept row lies on the row
2. no vessel crosses a vessel of its kind (an exact count over all branch pieces and kept rows of the domain)
3. no vessel is wider than the vessel it leaves
4. what the kept rows carry now against the flow of the node table, and the pressure the trees have where the
   branches leave them, by Poiseuille along the kept rows with the judge's law (hemo.py of the specification):
   with the flows of the node table and with the flows the kept rows carry now
"""
import importlib.util, json, os, sys, time
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
import grow
grow.CACHE = Path(os.environ["BRANCHES_EYES"])
import branches as B
from plan import eye_plan

S = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad")
spec = importlib.util.spec_from_file_location("hemo_of_the_specification", S / "octa/design/growth/proto/hemo.py")
hemo = importlib.util.module_from_spec(spec); spec.loader.exec_module(hemo)

seed = int(sys.argv[1]); out_path = sys.argv[2]; plot = sys.argv[3] if len(sys.argv) > 3 else None
t0 = time.time(); base = eye_plan(seed); t1 = time.time(); plan = B.branch_plan(seed); t2 = time.time()
out = {"seed": seed, "seconds_branch_plan": round(t2 - t1, 2), "plan": plan["branch_stats"]}
p = plan["branch_params"]
X, Y, P, R, K = plan["x"], plan["y"], plan["parent"], plan["radius"], plan["vtype"]
isb, old = plan["is_branch"], plan["old_row"]
bx, by, bp, br, bk, bf = base["x"], base["y"], base["parent"], base["radius"], base["vtype"], base["engine_flow"]
e = plan["state"]["anat"]["eye"]
cal_b = np.where(bk == 2, e["caliber"] * e["vein_to_artery"], e["caliber"])
avg_b = 2000 * br / cal_b
nk = int(plan["branch_stats"]["kept_rows"]); ns = int(plan["branch_stats"]["rows_cut_by_a_branch"])
# 1. the fundus picture
kept_old = old[:nk]
same = bool(np.array_equal(X[:nk], bx[kept_old]) and np.array_equal(Y[:nk], by[kept_old]) and np.array_equal(R[:nk], br[kept_old]) and np.array_equal(K[:nk], bk[kept_old]))
is_kept = np.zeros(len(bx), bool); is_kept[kept_old] = True
fundus = (avg_b >= 23.5) | (bp < 0)
out["fundus"] = {
    "rows_of_the_node_table_of_23.5_um_average_lumen_and_more": int(fundus.sum()),
    "of_them_not_in_the_plan": int((fundus & ~is_kept).sum()),
    "kept_rows_have_x_y_radius_and_kind_of_the_node_table_to_the_last_bit": same,
    "kept_rows_thinner_than_23.5_um_inside_the_domain (should be 0 but for rounding at the cut)": int((is_kept & ~fundus & (np.hypot(bx, by) <= p["domain"])).sum()),
    "thinnest_kept_row_inside_the_domain_um_average": float(avg_b[is_kept & (np.hypot(bx, by) <= p["domain"]) & (bp >= 0)].min()),
}
# the chain of a cut row: parent -> splits -> the row's own node, all on one straight line
if ns:
    rows = old[nk:nk + ns]
    a = np.column_stack([bx[bp[rows]], by[bp[rows]]]); b = np.column_stack([bx[rows], by[rows]]); q = np.column_stack([X[nk:nk + ns], Y[nk:nk + ns]])
    d = b - a; t = ((q - a) * d).sum(1) / (d * d).sum(1)
    off = np.hypot(*(a + t[:, None] * d - q).T)
    out["fundus"]["points_where_a_branch_cuts_a_kept_row"] = int(ns)
    out["fundus"]["their_largest_distance_from_the_row_mm"] = float(off.max())
    out["fundus"]["all_between_the_two_nodes_of_the_row"] = bool(((t > 0) & (t < 1)).all())
    out["fundus"]["all_with_the_radius_of_the_row"] = bool(np.array_equal(R[nk:nk + ns], br[rows]))
# 2. crossings within a kind (exact), whole domain
has = P >= 0
cross = {}
for kind, name in ((1, "arterial"), (2, "venous")):
    s = np.flatnonzero(has & (K == kind) & (np.hypot(X, Y) < p["domain"] + 1.0))
    a0 = np.column_stack([X[P[s]], Y[P[s]]]); a1 = np.column_stack([X[s], Y[s]])
    mid = 0.5 * (a0 + a1); half = 0.5 * np.hypot(*(a1 - a0).T)
    # long kept rows are cut into short pieces for the search
    n = np.maximum(1, np.ceil(2 * half / 0.012).astype(int)); rep = np.repeat(np.arange(len(s)), n)
    i = np.arange(len(rep)) - (np.cumsum(n) - n)[rep]
    c0 = a0[rep] + (i / n[rep])[:, None] * (a1 - a0)[rep]; c1 = a0[rep] + ((i + 1) / n[rep])[:, None] * (a1 - a0)[rep]
    owner = s[rep]
    m2 = 0.5 * (c0 + c1)
    pairs = cKDTree(m2).query_pairs(0.0125 + 1e-9, output_type="ndarray")
    ia, ib = pairs[:, 0], pairs[:, 1]
    na, nb = owner[ia], owner[ib]
    touch = (na == nb) | (P[na] == nb) | (na == P[nb]) | (P[na] == P[nb])
    ia, ib = ia[~touch], ib[~touch]
    def orient(u, v, w):
        return (v[:, 0] - u[:, 0]) * (w[:, 1] - u[:, 1]) - (v[:, 1] - u[:, 1]) * (w[:, 0] - u[:, 0])
    hit = (orient(c0[ia], c1[ia], c0[ib]) * orient(c0[ia], c1[ia], c1[ib]) < 0) & (orient(c0[ib], c1[ib], c0[ia]) * orient(c0[ib], c1[ib], c1[ia]) < 0)
    na, nb = owner[ia[hit]], owner[ib[hit]]
    cross[name] = {"pieces_searched": int(len(s)), "crossings": int(hit.sum()), "a_branch_with_a_branch": int((isb[na] & isb[nb]).sum()), "a_branch_with_a_kept_vessel": int((isb[na] ^ isb[nb]).sum()),
                   "kept_with_kept (the node table's own)": int((~isb[na] & ~isb[nb]).sum())}
out["crossings_within_a_kind"] = cross
# 3. lumens and ways
out["rows_wider_than_the_vessel_they_leave"] = int((has & (R > R[np.maximum(P, 0)] * (1 + 1e-12))).sum())
term = plan["terminals"]
out["tips"] = {"all": int(len(term)), "branch_tips": int(isb[term].sum()), "kept_tips_without_a_branch": int((~isb[term]).sum())}
# 4. flows and pressures of the kept rows
tf = plan["table_flow"]; nf = plan["engine_flow"]
kk = np.isfinite(tf) & has
r_f = np.hypot(X, Y)
blood = plan["traits"]["blood_flow_ul_min"] / 60.0
total = float(bf[(bp < 0) & (bk == 1)].sum())
per = blood / total
length = np.where(has, np.hypot(X - X[np.maximum(P, 0)], Y - Y[np.maximum(P, 0)]), 0.0)
kept_all = ~isb
def pressures(flow):
    cond = hemo.conductance(R[kept_all], np.maximum(length[kept_all], 1e-5), 0.42)
    drop = np.where(P[kept_all] >= 0, flow[kept_all] * per / cond, 0.0) / hemo.MMHG
    fall = hemo.path_sum(P[kept_all], drop)   # the kept rows and the points that cut them are the first rows of the plan, their parents among them
    return np.where(K[kept_all] == 1, 62.0 - fall, 18.0 + fall)
tf_all = np.where(np.isfinite(tf), tf, 0.0)
p_table, p_now = pressures(tf_all), pressures(nf)
flows = {}
for name, sel in (("3 mm field at the fovea", (np.abs(X) < 1.5) & (np.abs(Y) < 1.5)), ("6 mm field at the fovea", (np.abs(X) < 3.0) & (np.abs(Y) < 3.0)), ("inside the domain", r_f < p["domain"]), ("the whole eye", np.ones(len(X), bool))):
    block = {}
    for kind, kname in ((1, "arterial"), (2, "venous")):
        s = kk & sel & (K == kind)
        ratio = nf[s] / tf[s]
        block[kname] = {"kept_rows": int(s.sum()), "flow_now_over_flow_of_the_node_table: p5, p25, median, p75, p95": np.round(np.quantile(ratio, [0.05, 0.25, 0.5, 0.75, 0.95]), 3).tolist(),
                        "share_of_rows_within_25_percent": float((np.abs(ratio - 1) <= 0.25).mean()), "sum_of_flow_times_length_now_over_table": float((nf[s] * length[s]).sum() / (tf[s] * length[s]).sum())}
        # where branches leave the kept vessels: the roots of the branches
        roots = np.flatnonzero(isb & has & ~isb[np.maximum(P, 0)] & (K == kind) & sel)
        at = P[roots]; w = nf[roots]
        if len(roots):
            block[kname]["branches_that_leave_kept_vessels"] = int(len(roots))
            block[kname]["tree_pressure_where_they_leave_mmHg, weighted by their flow: with the flows of the node table; with the flows the kept rows carry now"] = [float(np.average(p_table[at], weights=w)), float(np.average(p_now[at], weights=w))]
            dp = p_now[at] - p_table[at]
            block[kname]["change_of_that_pressure_mmHg: p5, median, p95, largest fall or rise"] = [float(np.quantile(dp, 0.05)), float(np.median(dp)), float(np.quantile(dp, 0.95)), float(dp[np.argmax(np.abs(dp))])]
    flows[name] = block
out["kept_rows_flow_and_pressure"] = flows
out["roots_carry_the_blood_of_the_eye: arterial, venous, node table"] = [float(nf[~has & (K == 1)].sum()), float(nf[~has & (K == 2)].sum()), total]
# the branches themselves, 3 mm field
inf = (np.abs(X) < 1.5) & (np.abs(Y) < 1.5)
cal = np.where(K == 2, e["caliber"] * e["vein_to_artery"], e["caliber"]); avg = 2000 * R / cal
br_stats = {}
for kind, kname in ((1, "arterial"), (2, "venous")):
    t_ = term[(K[term] == kind) & inf[term] & isb[term]]
    twl = np.array([length[plan["twigs"][int(t)]].sum() for t in t_])
    s = isb & inf & (K == kind)
    br_stats[kname] = {"tips_per_mm2": float(len(t_) / 9.0), "last_unbranched_stretch_mm: median, p90, longest": [float(np.median(twl)), float(np.quantile(twl, 0.9)), float(twl.max())],
                       "flow_of_a_tip_units: p10, median, p90": np.round(np.quantile(nf[t_], [0.1, 0.5, 0.9]), 3).tolist(),
                       "branch_length_mm_per_mm2": float(length[s].sum() / 9.0),
                       "of_it_by_average_lumen: under 12, 12 to 15, 15 to 18.1 um": [float(length[s & (avg < 12)].sum() / 9.0), float(length[s & (avg >= 12) & (avg < 15)].sum() / 9.0), float(length[s & (avg >= 15)].sum() / 9.0)],
                       "widest_branch_piece_um_average": float(avg[s].max()), "thinnest": float(avg[s].min())}
out["branches_in_the_3_mm_field"] = br_stats
out["seconds_checks"] = round(time.time() - t2, 1)
Path(out_path).write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps(out, indent=1))
if plot:
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection
    fig, axes = plt.subplots(1, 2, figsize=(20, 10.4), dpi=110)
    for ax, (xx, yy, pp, rr, kk_, ttl) in zip(axes, ((bx, by, bp, br, bk, "the node table (drawn as specified: every row)"), (X, Y, P, R, K, "design 'branches': rows of 23.5 um and more, and the branches"))):
        s = np.flatnonzero((pp >= 0) & (np.abs(xx) < 1.7) & (np.abs(yy) < 1.7))
        segs = np.stack([np.column_stack([xx[pp[s]], yy[pp[s]]]), np.column_stack([xx[s], yy[s]])], 1)
        ax.add_collection(LineCollection(segs, colors=np.where(kk_[s] == 1, "#c0392b", "#2c5aa0"), linewidths=np.clip(2000 * rr[s] / 6.0, 0.6, 8)))
        ax.set_xlim(-1.5, 1.5); ax.set_ylim(-1.5, 1.5); ax.set_aspect("equal"); ax.set_title(f"eye {seed}, 3 mm at the fovea: {ttl}\n(arteries red, veins blue; line width by lumen; circles of 0.6, 0.8, 1.0, 1.2 mm)", fontsize=10)
        for rc in (0.6, 0.8, 1.0, 1.2):
            ax.add_patch(plt.Circle((0, 0), rc, fill=False, color="0.75", lw=0.5))
    fig.tight_layout(); fig.savefig(plot); print("drawn", plot)
