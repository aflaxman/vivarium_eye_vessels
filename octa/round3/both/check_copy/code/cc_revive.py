"""check_copy, point 5 and point 1: the sentence about 'revive', and the probe's own line that sets the flag 'left standing' in the mended removal.
Two builds of one field under order A with a LOW bound of the removal (so that dead parts are left standing and flagged), the bed with revive off
and on. From the dumps (the pieces of the built box at the end of field.build; the bed's pieces are the last appended):

 1. the flag against my own count: a piece that is not the bed's and not a tie of the pattern is flagged exactly when it lies on no way in the graph
    of what the removal left (my blocks); a flag on a live piece or a dead piece without flag would show a flag that does not follow its piece;
 2. the bed's links (role 11): the node of the link that stood before the bed was laid, is it a node of a flagged piece? (revive off: never);
 3. the bed's own record: pieces left standing that were handed to the ears.

    cc_revive.py PREFIX_OFF PREFIX_ON"""
import json, sys
import numpy as np

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import cc_lib as L

out = {}
for name, prefix in (("revive_off", sys.argv[1]), ("revive_on", sys.argv[2])):
    d = np.load(prefix + ".int.npz")
    rec = json.load(open(prefix + ".cc.json"))
    a, b, role, bed, made, left = d["a"], d["b"], d["role"], d["bed"], d["made"], d["left"]
    x, y = d["x"], d["y"]
    n = len(x); tn = int(d["tree_nodes"]); art, vein, tree_role = int(d["artery"]), int(d["vein"]), int(d["tree_role"])
    node_type = np.zeros(n, np.int64); node_type[:tn] = d["t_type"]
    drawn_node = np.arange(n) < tn
    m_removal = rec["removal"]["pieces_after"]; m_ties = rec["ties"]["pieces_after"]; n_before_lay = rec["lay"]["nodes_before"]
    assert rec["order"] == ["removal", "ties", "lay"] and rec["lay"]["pieces_before"] == m_ties and made[m_ties:].all() and not made[:m_ties].any()
    # 1. the graph that the removal left (before the pattern's ties): rows [0, m_removal)
    o = (role != tree_role) & (np.arange(len(a)) < m_removal)
    alive, _, _ = L.live_by_blocks(n, a[o], b[o], drawn_node, node_type, art, vein)
    dead = np.zeros(len(a), bool); dead[np.flatnonzero(o)] = ~alive
    flag = left.astype(bool)
    seg = np.hypot(x[a] - x[b], y[a] - y[b])
    r1 = dict(pieces_the_removal_left=int(o.sum()), flagged=int(flag[:m_removal].sum()), on_no_way_by_my_count=int(dead.sum()), flagged_mm=round(float(seg[flag].sum()), 3),
              flagged_and_on_a_way=int((flag & o & ~dead).sum()), on_no_way_and_not_flagged=int((dead & ~flag).sum()), flags_on_ties_or_on_the_bed=int(flag[m_removal:].sum()),
              record_of_the_removal_left=rec["removal_stats"].get("left_standing_on_no_way_in_the_built_box"))
    # 2. landings of the bed's links
    link = made & (role == 11)
    flag_node = np.zeros(n, bool)
    flag_node[a[flag]] = True; flag_node[b[flag]] = True
    old_a, old_b = a[link] < n_before_lay, b[link] < n_before_lay
    landing = np.where(old_a, a[link], np.where(old_b, b[link], -1))
    has = landing >= 0
    r2 = dict(links=int(link.sum()), with_one_node_that_stood_before=int(has.sum()), with_two=int((old_a & old_b).sum()), landing_on_a_node_of_a_flagged_piece=int(flag_node[landing[has]].sum()),
              pieces_of_the_bed=int(made.sum()), bed_pieces_touching_a_flagged_node=int((made & (flag_node[a] | flag_node[b])).sum()))
    ears = (rec.get("nfl") or {}).get("ears") or {}
    r3 = {k: ears.get(k) for k in ("pieces_left_standing_by_the_other_beds", "of_these_brought_onto_an_ear", "their_length_mm")}
    out[name] = dict(the_flag=r1, the_links=r2, the_beds_record=r3, md5=rec["md5"], segments=rec["segments"])
print(json.dumps(out))
