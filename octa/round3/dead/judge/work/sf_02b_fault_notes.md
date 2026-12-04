### 2.3 What the dead parts are, and a kind that the builder's cases do not have

What stood before the mend, by the count on the built graph, which says what every part hangs on (that count is
of what the OLD rule left, and it splits a part at drawn nodes), and the whole branch by the rule's own measure
(`code/sj_left.py`; parts that share a drawn node are one block there):

| eye | what stood before the mend: mm across, length in what the widest field saves | the whole dead branch by the rule's measure, mm across | hangs on |
|---|---|---|---|
| 6701 | 0.56, 1.54 mm | 0.561 | nothing: an island (in a strip between two arteries that run side by side) |
| 6801 | 0.68, 4.65 mm | 0.683 | one node of a live vessel (a cell between arteries that holds a drawn arterial twig whose vessels go down to the deeper beds only) |
| 6803 | three pieces of 0.48, 0.40 and 0.11, together 5.88 mm | 0.760 | **places of drawn veins only** (12 of them in the graph of the removal; a strip between two arteries in which a drawn vein forks) |
| 6927 | 0.14, 0.34 mm | 0.597 | **places of drawn veins only** (2) |
| 6927 | 0.39, 1.19 mm (in the margin of the 4 mm field, in the field proper at 6 mm) | 0.509 | nothing: an island |
| 6928 | 0.55, 2.73 mm | 0.550 | one node of a live vessel |
| 6928 | 0.48, 2.50 mm | 0.647 | **places of drawn veins only** (4) |
| 6928 (6 mm only) | 0.53, 2.65 mm | 0.533 | nothing: an island |
| 6931 (6 mm only) | 0.72, 3.22 mm, 0.06 mm of it intermediate bed | 0.717 | one node of a live vessel |
| 6935 | 0.73, 4.53 mm, 0.21 mm of it intermediate bed (and 0.19 mm that stood of a second branch) | 0.733 (the second: 0.633) | one node of a live vessel |
| 6802, nasal edge field about (8.8, 0) | 0.86, 2.73 mm | 0.879 | **places of drawn veins only** (7) |

So four of these eleven parts hang on one node of a live vessel, three are islands, and four hang on drawn venules
and on no artery at all. The builder's nine cases have none of that
kind ("no case holds a node of a drawn vein"), and its account of why (the sleeves of arteries cut a piece of the bed
off; "not a missing pathway") was made without them. By the solve such a part is NOT without flow: blood runs from one
venous place to another, in eye 6803 at 0.084 mm/s in the mean where its bed has 1.69, with 90 % of its length below
a tenth of the bed's mean (first judge; 4 mm field). The count "vessels without flow" therefore misses it (0 for eye
6803 in the table above, where the rows have 34 to 77 vessels); the graph rule does not.

Why two parts far under 0.5 mm stood under the old bound (eye 6927: 0.14 and 0.39 mm across): the whole branch was
wider than 0.5 mm (0.60 and 0.51 mm) with the smaller branches and the strands with a free end that hang on it; the
old rule took those and left the rest (section 7.2). The same happens at the new bound, in a halo (section 8).

### 2.4 The count that misleads, and why the three counts differ after the mend

After the mend the rows of the second judge of round 3 find, OVER WHAT IS SAVED, 1 to 18 vessels "on no way" in the
margin of most fields (3 mm: «RIM3»; 4 mm: «RIM4»; 6 mm: «RIM6»), and over what is saved less a rim of 50 um still
some; the count on the built graph finds none in any field. The builder calls the count over the rim "a count that
misleads" and puts it down to the cut of the save box. That is right, and it holds for more than the rim:

- The deepest such vessels lie 0.25 mm inside the saved edge (eye 6921, 4 mm field: four vessels of the deep bed,
  0.70 mm, about (-0.48, -2.25)). The same place lies in the field proper of the 6 mm field of that eye, where the
  rows find nothing on no way, and the two fields hold the same pieces there (A1: 200,350 pieces of what the 4 mm
  field saves, 0 without the same piece). So those vessels lie on a way that leaves what the 4 mm field saves.
- The same holds for the small fields of all 22 eyes: what a 3 mm or a 4 mm field saves lies inside the field proper
  of the 6 mm field, and that holds nothing on no way after the mend in any of the 22 eyes (the pieces of the small
  field were held against those of the 6 mm field for 14 eyes at 3 mm and for 8 at 4 mm: the same, section 3).
- One "certain island" (0.113 mm, a ring) stands in the saved margin of eye 6803's 3 mm field by the rows, before
  and after the mend alike, none in its 6 mm field: a ring whose junction lies just outside what is saved.

So rule A4 is to be tested on the field proper by the rows and, for what is saved, on the built graph before the cut
(the removal's record, or a count like the judge's). The rows over the margin count the cut.

### 2.5 The vessels without flow that are left after the mend are the solve's, not the network's

By the solve, «NOFLOW_AFTER» vessels in the field proper carry nothing after the mend («NOFLOW_WHERE»); they are the
same before it, and the mend took and added nothing in those fields. Looked at in one field (second judge; eye 6931
at 4 mm, `code/sj_roots.py`): both vessels are capillaries of the superficial bed that hang alone on a place of a
drawn artery; the solve of the second judge of round 3 hands the demand of the tissue to the arterial roots on a
grid of 20 um, each point to its nearest root, and these two roots, of 588, receive no point, because another root
lies 9 to 10 um from each (the median root has its nearest neighbour at 23 um). No inflow, no flow. It is the reading
that the judges added to the solve, not a vessel on no way, and not this mend's doing. The other such vessels were not
looked at.
