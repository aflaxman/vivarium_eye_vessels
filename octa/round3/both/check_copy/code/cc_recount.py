"""check_copy, point 1 (c): wire._bed0_record recounted. From the arguments that the probe handed to its record (caught by my hook: the list of
pieces before the removal, the flag 'made by the bed', what the removal took) I count with my own rule (cc_lib.live_by_blocks on a graph that I
build; --solve: by currents as well): the pieces of the bed, those taken, those of the bed and of the other beds that lie on no way once the
removal has run, the widest such branch (the diagonal of the box of a connected dead part), each also in what is saved.

    cc_recount.py PREFIX [--solve]"""
import json, sys
import numpy as np

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import cc_lib as L

prefix = sys.argv[1]
d = np.load(prefix + ".int.npz")
rec = json.load(open(prefix + ".cc.json"))["bed0_record"]
a, b, role, made0, dead, x, y = d["rec_a"], d["rec_b"], d["rec_role"], d["rec_made0"], d["rec_dead"], d["rec_x"], d["rec_y"]
n = int(d["rec_n"]); tn = int(d["rec_tree_nodes"]); tt = d["rec_t_type"]; art, vein, tree_role = int(d["rec_artery"]), int(d["rec_vein"]), int(d["rec_tree_role"])
sb = d["rec_save_box"]
seg = np.hypot(x[a] - x[b], y[a] - y[b])
other = role != tree_role
left = ~dead
use = other & left
drawn_node = np.arange(n) < tn
node_type = np.zeros(n, np.int64); node_type[:tn] = tt[:tn]
alive, chain, _ = L.live_by_blocks(n, a[use], b[use], drawn_node, node_type, art, vein)
on_no_way = np.zeros(len(a), bool); on_no_way[np.flatnonzero(use)] = ~alive
mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
saved = (mx >= sb[0]) & (mx <= sb[2]) & (my >= sb[1]) & (my <= sb[3])
mine = made0 & left & on_no_way
theirs = ~made0 & other & left & on_no_way


def widest(mask):
    if not mask.any():
        return 0.0
    # the branch of a dead piece is at least its connected dead part: the box of the connected part of ALL dead pieces that holds it
    grp, k = L.groups(n, a, b, on_no_way)
    idx = np.flatnonzero(on_no_way)
    lo_x, hi_x, lo_y, hi_y = (np.full(k, v) for v in (np.inf, -np.inf, np.inf, -np.inf))
    for e in (a[idx], b[idx]):
        np.minimum.at(lo_x, grp, x[e]); np.maximum.at(hi_x, grp, x[e]); np.minimum.at(lo_y, grp, y[e]); np.maximum.at(hi_y, grp, y[e])
    diag = np.hypot(hi_x - lo_x, hi_y - lo_y)
    of = np.zeros(len(a)); of[idx] = diag[grp]
    return float(of[mask].max())


count = dict(pieces_of_the_mended_bed=int(made0.sum()), mm=float(seg[made0].sum()),
             of_these_taken_out=dict(pieces=int((made0 & dead).sum()), mm=float(seg[made0 & dead].sum()), in_what_is_saved=dict(pieces=int((made0 & dead & saved).sum()), mm=float(seg[made0 & dead & saved].sum()))),
             of_the_bed_on_no_way_after_the_removal=dict(pieces=int(mine.sum()), mm=float(seg[mine].sum()), widest_connected_dead_part_mm=widest(mine),
                                                         in_what_is_saved=dict(pieces=int((mine & saved).sum()), mm=float(seg[mine & saved].sum()))),
             of_the_other_beds_on_no_way_after_the_removal=dict(pieces=int(theirs.sum()), mm=float(seg[theirs].sum()), widest_connected_dead_part_mm=widest(theirs),
                                                                in_what_is_saved=dict(pieces=int((theirs & saved).sum()), mm=float(seg[theirs & saved].sum()))))


def close(u, v):
    return abs(u - v) <= 1e-9 * max(1.0, abs(u), abs(v))


agree = True
notes = []
if rec.get("pieces_of_the_mended_bed", 0) == 0:
    agree = count["pieces_of_the_mended_bed"] == 0
else:
    for key in ("of_these_taken_out", "of_the_bed_on_no_way_after_the_removal", "of_the_other_beds_on_no_way_after_the_removal"):
        for sub in (None, "in_what_is_saved"):
            r_ = rec[key] if sub is None else rec[key][sub]
            c_ = count[key] if sub is None else count[key][sub]
            ok = r_["pieces"] == c_["pieces"] and close(r_["mm"], c_["mm"])
            agree &= ok
            if not ok:
                notes.append([key, sub, r_["pieces"], c_["pieces"], r_["mm"], c_["mm"]])
    agree &= rec["pieces_of_the_mended_bed"] == count["pieces_of_the_mended_bed"] and close(rec["mm"], count["mm"])
out = dict(prefix=prefix.rsplit("/", 1)[-1], record_and_recount_agree=bool(agree), differences=notes, recount=count,
           record_widest=[rec.get("of_the_bed_on_no_way_after_the_removal", {}).get("widest_branch_mm"), rec.get("of_the_other_beds_on_no_way_after_the_removal", {}).get("widest_branch_mm")])
if "--solve" in sys.argv:
    salive, info = L.live_by_solve(n, a[use], b[use], drawn_node, node_type, art, vein)
    out["by_currents_decided_otherwise"] = int((salive != alive).sum())
print(json.dumps(out))
