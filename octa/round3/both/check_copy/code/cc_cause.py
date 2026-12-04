"""check_copy, point 4: what the bed leaves on no way under order F, and why. From the dump of one build (the pieces before the removal with the
removal's decision and the flag 'made by the bed'; the pieces of the built box as field.build leaves them), by my own counters:

 - the pieces on no way in the built box at the end, in connected parts; of each part: made by the bed or not; whether a peel of free ends (my own:
   a piece on a node that is not drawn and has no other piece goes, again and again) leaves anything of it (= what the tables can not take);
 - for each part: the pieces that touched it BEFORE the removal and are not of the part: taken by the removal or not, by bed, made by the bed or not;
 - whether the part was on no way already BEFORE the removal (in the graph with everything in it);
 - with --tip X Y: the pieces at the drawn node nearest to (X, Y), before the removal, at the end, and after my peel.

    cc_cause.py PREFIX [--tip X Y]"""
import json, sys
import numpy as np

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import cc_lib as L

prefix = sys.argv[1]
d = np.load(prefix + ".int.npz")
a, b, role, bed, made = d["a"], d["b"], d["role"], d["bed"], d["made"]
x, y = d["x"], d["y"]
n = len(x); tn = int(d["tree_nodes"]); art, vein, tree_role = int(d["artery"]), int(d["vein"]), int(d["tree_role"])
node_type = np.zeros(n, np.int64); node_type[:tn] = d["t_type"]
drawn_node = np.arange(n) < tn
cx, cy = d["centre"]; h = float(d["side"]) / 2
proper = (cx - h, cy - h, cx + h, cy + h)
o = role != tree_role
seg = np.hypot(x[a] - x[b], y[a] - y[b])
mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
alive, _, _ = L.live_by_blocks(n, a[o], b[o], drawn_node, node_type, art, vein)
dead = np.zeros(len(a), bool); dead[np.flatnonzero(o)] = ~alive
# my peel of free ends on the whole built box
keep = np.ones(len(a), bool)
rounds = 0
while True:
    deg = np.bincount(np.r_[a[keep], b[keep]], minlength=n)
    free = (deg == 1) & ~drawn_node
    go = keep & o & (free[a] | free[b])
    if not go.any():
        break
    keep &= ~go
    rounds += 1
peeled = ~keep
# before the removal
ra, rb, rrole, rmade, rdead = d["rec_a"], d["rec_b"], d["rec_role"], d["rec_made0"], d["rec_dead"]
rbed = d["rec_bed"] if "rec_bed" in d.files else 100 + rrole.astype(np.int64)  # (a dump without the beds before the removal: 100 + the role instead)
ro = rrole != tree_role
n0 = int(d["rec_n"])
alive0, _, _ = L.live_by_blocks(n0, ra[ro], rb[ro], np.arange(n0) < tn, node_type[:n0] if n0 <= n else np.r_[node_type, np.zeros(n0 - n, np.int64)], art, vein)
dead0 = np.zeros(len(ra), bool); dead0[np.flatnonzero(ro)] = ~alive0
node_dead0 = np.zeros(max(n, n0), bool)  # nodes that carry a piece that was on no way before the removal
grp, k = L.groups(n, a, b, dead)
idx = np.flatnonzero(dead)
parts = []
node_part = np.full(max(n, n0), -1, np.int64)
node_part[a[idx]] = grp; node_part[b[idx]] = grp
# pieces before the removal, keyed by their two nodes, to find the pieces of a part in the list before the removal
key0 = {}
for i, (u, v) in enumerate(zip(ra.tolist(), rb.tolist())):
    key0[(u, v)] = i
final_keys = set(zip(a.tolist(), b.tolist()))
out_parts = []
for g in range(k):
    sel = idx[grp == g]
    nodes = np.unique(np.r_[a[sel], b[sel]])
    in_part = np.zeros(max(n, n0), bool); in_part[nodes] = True
    # pieces before the removal that touch a node of the part and are not pieces of the part
    own = {(int(u), int(v)) for u, v in zip(a[sel], b[sel])}
    touch = np.flatnonzero(ro & (in_part[ra] | in_part[rb]))
    nb = [i for i in touch if (int(ra[i]), int(rb[i])) not in own]
    nb = np.array(nb, np.int64)
    pre = [key0.get(p) for p in own]
    pre = np.array([i for i in pre if i is not None], np.int64)
    rest = sel[~peeled[sel]]
    rec = dict(pieces=int(len(sel)), mm=round(float(seg[sel].sum()), 4), at=[round(float(mx[sel].mean()), 3), round(float(my[sel].mean()), 3)],
               in_field_proper=int(L.in_box(mx[sel], my[sel], proper).sum()), made_by_the_bed=int(made[sel].sum()),
               by_bed_role={f"{int(u[0])}/{int(u[1])}": int(c) for u, c in zip(*np.unique(np.column_stack([bed[sel], role[sel]]), axis=0, return_counts=True))},
               hangs_on_drawn_nodes=[int(v) for v in nodes[nodes < tn][:4]], kinds_of_these=[int(node_type[v]) for v in nodes[nodes < tn][:4]],
               left_by_my_peel=dict(pieces=int(len(rest)), mm=round(float(seg[rest].sum()), 4), in_field_proper=int(L.in_box(mx[rest], my[rest], proper).sum())),
               found_before_the_removal=int(len(pre)), of_these_on_no_way_already_then=int(dead0[pre].sum()) if len(pre) else 0,
               neighbours_before_the_removal=dict(pieces=int(len(nb)), taken_by_the_removal=int(rdead[nb].sum()) if len(nb) else 0,
                                                  still_standing=int((~rdead[nb]).sum()) if len(nb) else 0,
                                                  taken_by_bed={str(int(u)): int(c) for u, c in zip(*np.unique(rbed[nb][rdead[nb]], return_counts=True))} if len(nb) else {},
                                                  taken_made_by_the_bed=int((rmade[nb] & rdead[nb]).sum()) if len(nb) else 0))
    out_parts.append(rec)
out_parts.sort(key=lambda r: -r["left_by_my_peel"]["mm"])
left_total = dead & ~peeled
out = dict(prefix=prefix.rsplit("/", 1)[-1], on_no_way_at_the_end=dict(pieces=int(dead.sum()), mm=round(float(seg[dead].sum()), 4), parts=k, made_by_the_bed=int((dead & made).sum())),
           my_peel=dict(rounds=rounds, pieces=int(peeled.sum()), mm=round(float(seg[peeled].sum()), 4), of_these_on_a_way=int((peeled & ~dead).sum()),
                        made_by_the_bed=int((peeled & made).sum())),
           on_no_way_after_my_peel=dict(pieces=int(left_total.sum()), mm=round(float(seg[left_total].sum()), 4),
                                        in_field_proper=dict(pieces=int((left_total & L.in_box(mx, my, proper)).sum()), mm=round(float(seg[left_total & L.in_box(mx, my, proper)].sum()), 4))),
           summary=dict(parts_all_made_by_the_bed=int(sum(r["made_by_the_bed"] == r["pieces"] for r in out_parts)), parts=len(out_parts),
                        parts_on_no_way_before_the_removal_too=int(sum(r["of_these_on_no_way_already_then"] == r["found_before_the_removal"] for r in out_parts)),
                        parts_with_a_neighbour_taken=int(sum(r["neighbours_before_the_removal"]["taken_by_the_removal"] > 0 for r in out_parts)),
                        parts_with_a_neighbour_standing=int(sum(r["neighbours_before_the_removal"]["still_standing"] > 0 for r in out_parts)),
                        neighbours_taken_by_bed={}, neighbours_taken_made_by_the_bed=int(sum(r["neighbours_before_the_removal"]["taken_made_by_the_bed"] for r in out_parts))),
           parts_that_my_peel_can_not_take=[r for r in out_parts if r["left_by_my_peel"]["pieces"] > 0][:12])
tot = {}
for r in out_parts:
    for kk, vv in r["neighbours_before_the_removal"]["taken_by_bed"].items():
        tot[kk] = tot.get(kk, 0) + vv
out["summary"]["neighbours_taken_by_bed"] = tot
if "--tip" in sys.argv:
    i = sys.argv.index("--tip"); qx, qy = float(sys.argv[i + 1]), float(sys.argv[i + 2])
    t = int(np.argmin(np.hypot(x[:tn] - qx, y[:tn] - qy)))
    at = np.flatnonzero((a == t) | (b == t))
    at0 = np.flatnonzero((ra == t) | (rb == t))
    out["tip"] = dict(node=t, xy=[round(float(x[t]), 4), round(float(y[t]), 4)], kind=int(node_type[t]),
                      before_the_removal=[dict(role=int(rrole[i]), bed=int(rbed[i]), made_by_the_bed=bool(rmade[i]), taken=bool(rdead[i]), on_no_way_then=bool(dead0[i])) for i in at0],
                      at_the_end=[dict(role=int(role[i]), bed=int(bed[i]), made_by_the_bed=bool(made[i]), on_no_way=bool(dead[i]), taken_by_my_peel=bool(peeled[i]),
                                       its_part=int(node_part[a[i]] if dead[i] else -1)) for i in at])
    # the part that the tie of the tip belongs to
    for i in at:
        if dead[i]:
            g = int(grp[np.searchsorted(idx, i)])
            sel = idx[grp == g]
            nodes = np.unique(np.r_[a[sel], b[sel]])
            in_part = np.zeros(max(n, n0), bool); in_part[nodes] = True
            own = {(int(u), int(v)) for u, v in zip(a[sel], b[sel])}
            touch = [j for j in np.flatnonzero(ro & (in_part[ra] | in_part[rb])) if (int(ra[j]), int(rb[j])) not in own]
            touch = np.array(touch, np.int64)
            out["tip"]["the_part_of_its_tie"] = dict(pieces=int(len(sel)), mm=round(float(seg[sel].sum()), 4), made_by_the_bed=int(made[sel].sum()),
                                                     by_bed_role={f"{int(u[0])}/{int(u[1])}": int(c) for u, c in zip(*np.unique(np.column_stack([bed[sel], role[sel]]), axis=0, return_counts=True))},
                                                     drawn_nodes_it_touches=[[int(v), int(node_type[v])] for v in nodes[nodes < tn]],
                                                     all_taken_by_my_peel=bool(peeled[sel].all()),
                                                     neighbours_before_the_removal=dict(pieces=int(len(touch)), taken=int(rdead[touch].sum()) if len(touch) else 0,
                                                                                        taken_by_bed={str(int(u)): int(c) for u, c in zip(*np.unique(rbed[touch][rdead[touch]], return_counts=True))} if len(touch) else {}))
print(json.dumps(out))
