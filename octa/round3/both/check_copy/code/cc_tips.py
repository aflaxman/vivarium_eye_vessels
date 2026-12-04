"""check_copy: why the bed counts fewer bare tips than the pattern's ties left bare (order A). From the dump of one build: the tips handed to the
pattern's ties; those with no piece that is not drawn after the pattern's ties (left bare); of these, those that are an end of a drawn piece of
the list (what the bed reads as a tip) and those that are a node without any drawn piece in the built box; and where they lie."""
import json, sys
import numpy as np

prefix = sys.argv[1]
d = np.load(prefix + ".int.npz"); rec = json.load(open(prefix + ".cc.json"))
a, b, role = d["a"], d["b"], d["role"]; x, y = d["x"], d["y"]; tips = d["tips"]; tree_role = int(d["tree_role"])
m_ties = rec["ties"]["pieces_after"]
o = (role != tree_role) & (np.arange(len(a)) < m_ties)
n = len(x)
touched = np.zeros(n, bool); touched[a[o]] = True; touched[b[o]] = True
drawn_end = np.zeros(n, bool); drawn_end[a[role == tree_role]] = True; drawn_end[b[role == tree_role]] = True
bare = tips[~touched[tips]]
sb = d["save_box"]; bx = d["box"]
dist_save = np.maximum.reduce([sb[0] - x[bare], x[bare] - sb[2], sb[1] - y[bare], y[bare] - sb[3]]) if len(bare) else np.zeros(0)
dist_box = np.maximum.reduce([bx[0] - x[bare], x[bare] - bx[2], bx[1] - y[bare], y[bare] - bx[3]]) if len(bare) else np.zeros(0)
print(json.dumps(dict(prefix=prefix.rsplit("/", 1)[-1], tips=int(len(tips)), left_bare_by_the_pattern=int(len(bare)), record_left_bare=rec["ties"]["result"]["tips_left_bare"],
                      of_these_an_end_of_a_drawn_piece_in_the_list=int(drawn_end[bare].sum()), of_these_a_node_without_a_drawn_piece=int((~drawn_end[bare]).sum()),
                      the_beds_count=rec["nfl"]["tips"]["bare_tips_in_the_built_box"], the_bed_tied=rec["nfl"]["tips"]["tips_given_a_tie"],
                      bare_inside_what_is_saved=int((dist_save <= 0).sum()), nearest_bare_tip_to_what_is_saved_mm=round(float(dist_save.min()), 3) if len(bare) else None,
                      bare_beyond_the_built_box=int((dist_box > 0).sum()),
                      without_drawn_piece_beyond_the_built_box=int(((dist_box > 0) & ~drawn_end[bare]).sum()))))
