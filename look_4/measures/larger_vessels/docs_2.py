import sys; sys.path.insert(0,"/dev/shm/look2")
from docedit import edit
M="docs/model.md"
edit(M,[
# the lines: two new steps and the lumens on the way of an arm
("6. *Lumens.* A line has `line_lumen` capillary lumens in the open and is wider where it stands on a vessel and at the inner edge",
 "6. *Gaps.* Where a round place between the lines stays free that is wider than the share `line_gap` of the distance that the lines have there, a fine capillary crosses it through its middle, from a node beside it to one on the other side, with a bow and a swing of its own (`line_gap_bow`). It crosses nothing that stands. What is left on its two sides is looked at again, a few times. It has `line_gap_lumen` capillary lumens, times a number of its own (`line_gap_lumen_sd`), and the lines keep the lumens that they would have without it. With 0 no gap is crossed: so it is in the superficial and in the intermediate bed.\n\nXX. *Lumens.* A line has `line_lumen` capillary lumens in the open and is wider where it stands on a vessel and at the inner edge"),
])
t=open(M,encoding="utf-8").read()
def ch(a,b):
    global t
    assert t.count(a)==1,(t.count(a),a[:100]); t=t.replace(a,b)
i=t.index("6. *Gaps.*"); j=t.index("XX. *Lumens.*",i)
t=t[:i]+t[i:j].rstrip()+"\n7. *Lumens.*"+t[j+len("XX. *Lumens.*"):]
open(M,"w",encoding="utf-8").write(t)
edit(M,[
("whether a path of capillaries in a retina is of one width all along was not measured here." if False else "Whether a path of capillaries in a retina is of one width all along was not measured here.",
 "Whether a path of capillaries in a retina is of one width all along was not measured here.\n\nNEWPARA"),
])
t=open(M,encoding="utf-8").read()
import textwrap
W=lambda s: "\n".join(textwrap.wrap(" ".join(s.split()),98,break_long_words=False,break_on_hyphens=False))
ch("NEWPARA",W("""**An arm goes on in the lines.** A branch of a vein that ends in a bed with `line_run_on` above 0 does not end among
lines of one width. From its tip the way goes into the strand that leaves it the straightest, and at every junction into the one that does,
while it turns by less than 80 degrees, as far as 0.6 to 1.4 of `line_run_on`, by a hash of the place of the tip. It ends before that at another
vessel, and it does not go through a fine capillary across a gap. The pieces on that way are wider than their line is by up to
`line_run_on_lumen`, whole at the tip and less and less to the end of the way, by the power 0.7 of what is left of it; a piece on two ways has the
larger of the two. No piece is added and none is moved. In the deep bed (`deep_line_run_on`) the arms of the crowns so go on as ever thinner venules,
0.36 to 0.84 mm long, and a crown is a small tree whose twigs are the lines about it; in the two other beds no vessel does. That was chosen by readers
(below): they put beds with such vessels before beds in which a crown ends among lines of one width, and before beds whose lines are the wider the more
of the bed drains through them. How far a venule of a real deep bed can be told from its capillaries was not measured."""))
open(M,"w",encoding="utf-8").write(t)
edit(M,[
("The bed goes up and down in its thickness by a smooth noise of `middle_level_um` and keeps to that thickness less `icp_keep_um` at either limit (12.7).",
 "The bed goes up and down in its thickness by a smooth noise of `middle_level_um` and keeps to that thickness less `icp_keep_um` at either limit (12.7). Its lines are thin (`middle_line_lumen`, 0.585 capillary lumens), and wider or thinner from place to place by a factor whose logarithm is a smooth noise of `middle_patch_sd` with wavelengths of `middle_patch_lengths`, held between the two `middle_patch_lumens`: so the bed comes to the front in some places of a picture of the deep slab and is lost in others. Both were chosen by readers on such pictures (below), and neither is a measurement of the bed: how wide its capillaries are in a retina is not what these numbers say."),
("For an end of the superficial or of the intermediate bed the bed below stands from its inner edge on, and not only from where its lines begin: one that goes down in the strip between the two can find no line there, and is then removed with what is dead.",
 "For an end of the superficial or of the intermediate bed the bed below stands from where its lines begin, which is farther out than its inner edge: an end between the two stays in its own bed."),
("A piece of a crown is a venule of the bed (role 3) and belongs to the pathway of its foot. The venule that goes up from the foot has `crown_venule` capillary lumens.",
 "A piece of a crown is a venule of the bed (role 3) and belongs to the pathway of its foot. The venule that goes up from the foot has `crown_venule` capillary lumens, times `pathway_lumen`, as every vessel between two beds has that share of the lumen that it has in a field without side trees: a vessel that goes down steeply is a bright spot in a picture, and published pictures of the deep slab have few of them."),
("one below three times `side_tree_pull_mm` and 0.067 mm, from as far as which a branch can say where a vessel lies, and one below three times `line_lumen_along` or `deep_line_lumen_along`, from as far along a line as which its lumen can follow;",
 "one below three times `side_tree_pull_mm` and 0.067 mm, from as far as which a branch can say where a vessel lies, one below three times `line_lumen_along` or `deep_line_lumen_along`, from as far along a line as which its lumen can follow, and one below 1.4 times `deep_line_run_on` and `crown_longest`, from as far as which the foot of a crown can say that a line goes on as its arm, or 1.4 times `line_run_on`;"),
("a strand of a line shares the lumens of those that begin within three times `line_lumen_along` of its middle, and which strands those are follows from the lines at their junctions;",
 "a strand of a line shares the lumens of those that begin within three times `line_lumen_along` of its middle, and is wider where the arm of a crown goes on in it, whose tip lies up to 1.4 times `deep_line_run_on` along the lines from it, and which strands those are follows from the lines at their junctions;"),
])
