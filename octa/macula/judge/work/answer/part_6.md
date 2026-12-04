## 10. Verdict

**One of the two, in part: the drawn table of dissolve (its cut and its stems) is what section 4 should hold now.
Not branches. Of dissolve's changes to the parameters of the beds the evidence carries the need (the beds have to
be set again when the thin rows go), not the numbers. And neither design makes pictures, labels, branching and
flow right together: on these trees no rule of the network that keeps the fundus picture has been shown to, and
section 4 has to say so.**

Why dissolve's drawn table:

1. *It is the one that moves the rows at equal length of line, on both devices.* The links at the real value
   (0.332 and 0.335 against 0.312 and 0.311) and the closed share half-way (and at 0.139 against 0.089 +- 0.035
   in eye 6001 once the generator's nerve fibre bed, which is nobody's here, is left out of the drawing): in
   both rows it is the nearest of the three in every one of the six eyes on both devices. The largest piece at
   the real value and the strands no longer across each other: nearest in five or six eyes of six. Branches
   leaves three of these four rows where the network as specified has them. The order of the three columns in
   the closed share, the links and the alignment is the same under an overlap constant of 0.24, 0.32 and 0.40
   (section 3.1) and in both readings of the closed share (section 2.3).
2. *On courses and counts on circles the two do not differ* (spokes 6.2 and 7.7 against 5.2 and 6.9 on the outer
   circles; real 2.7 and 4.0), and most of what is left there is the kept vessels of the node table in both
   (section 3.1).
3. *It adds nothing that the eye does not have.* Every stem lies on a row of the node table and is never wider;
   the kept rows carry the node table's blood; no lattice, no new course, no crossing to test; one second per
   eye. Branches gives the kept vessels of the macula 1.4 times the blood their lumens stand for, puts a lattice
   into the ends of drawn vessels, grows the bed beyond what the study allows in five eyes of six (dissolve in
   one of seven, with a number of the bed that was set on one eye), differs between two fields in a margin of
   eye 6101, and is the one design whose field proper changes under a quarter of the halo.
4. *The fundus picture and the rules hold for both* (sections 4 and 5); they do not decide.

What speaks for branches, and why it does not carry the verdict: it is nearer on the labels (crossings 10.5
against 6.5; bifurcations 83 against 32, where 80.5 are marked), on the vessels that leave a labelled one (9.8 and
10.3 per mm2, inside the published range; dissolve 6.1 and 6.0, under the tolerance), on the side branches of a
supplying arteriole (5.5 against 3.8 per mm), on the pressure the solve needs (5.9 against 17.5 mmHg more than the
tree has), on F6, and, by my eye, on how much middling vessel a field holds. But it buys all of that with 4 mm/mm2
of unbroken line of 10 to 17 um, and the picture rows say that this is what a real slab does not show: with its
branches drawn the bright line set is as linked as with the node table's own thin rows (0.41 against 0.31), and
twenty pieces under 20 um cross the outer circle where a real picture shows four to six thin vessels that stand
out. The one picture row in which it is nearer, the length of line at half of white, hangs on the overlap
constant: at 0.24 dissolve is the nearer one (7.1 against 9.1 mm/mm2; real 7.6). If the fit of the instrument
(E23) ends with vessels of 10 to 18 um drawn as dim as the bed, this judgement has to be made again: branches is
the design that such an instrument would favour, and its anatomy (many short side branches, at the published
density of 9 to 11.6 per mm2) is nearer the histology, as the specification cites it, than stubs are.

What the verdict does not say:

- *That dissolve is realistic.* It has too little bright vessel (labels 2.79 mm/mm2 and 6.5 crossings; the line at
  half of white 5.5 against 7.6 on the AngioVue at the chain's start values), its trunks carry almost nothing by
  eye, and its stems end bluntly. A real slab has more bright line than dissolve and its bright lines hang
  together less than those of branches: it has a few long, crooked side branches, which the node tables do not
  have and no rule of the network can lay without changing what the kept vessels carry. That is the growth
  engine's part; the engine study (`octa/macula/engine/`) is about it, and I did not judge it.
- *That its numbers are fitted.* The radii of the cut (0.8 and 1.2 mm), 1.2 mm2 per mm and the tip share of 0.5
  rest on one acquisition of four eyes or fewer by its builder; I measured the delivered values only. They are
  start values.
- *That its parameters of the beds are settled.* Dissolve changes six numbers of the generator with its drawn
  table. Built without them (eyes 6001 and 6103; the table in section 9) the pictures are the same, so the
  verdict on the drawn table does not hang on them. But the slab then holds 1.8 mm/mm2 more capillary than as
  specified, which the study does not allow, and the solve needs 13 to 15 mmHg more than with them, 12 to 18
  more than as specified. So two requirements are carried, on two eyes: the superficial bed has to be set
  again against its length when the thin rows go (the builder lowers the drive of its growth from 1.30 to
  1.04, and that number alone holds the length), and the blood of a stem needs more legs into the deeper beds
  than a twig's did (the builder's entries alone win 14 to 17 mmHg back). The numbers are not carried: with up
  to six landings and six, five and three short vessels, three to four times as many arterial pieces lie in
  loops among the short arterioles (1,157 and 854 against 290 and 297), the capillaries near the fovea run
  slower (1.12 and 0.82 mm/s against 1.55 and 1.14; the tolerance begins at 1.0), and F6 is out of tolerance in
  every eye with them and in both eyes without. Sections 3.2 and 5.2 have to keep the requirements and leave
  the numbers to the refined generator.

## 11. What section 4 and the sections it touches should say

Rule by rule, in the specification's terms. "Measured" without a name: this study, six eyes (6001 to 6004, 6103,
6104), the prototype `octa/macula/dissolve/proto` on the snapshot of the bed generator, numbers of sections 3 to
5 above. "Builder": the builder of dissolve, not checked by me. Nothing of this has run in the rig of the
specification or on the second version of the generator.

### Section 4, new: "What the network draws of the node table" (in the place of "The thinnest drawn twigs")

**Decision.**

1. **The drawn table.** Once per eye, from the node table and the two calibre traits alone, a second table is
   made (`fields.BedFields`, before any field is laid; one second per eye): the drawn table. Everything the network
   knows of the trees it reads from that table. The node table is read and not changed; no row of it is moved.
2. **Kept segments** (role 0). A segment is kept when its `flow` is at least `keep_cut(r)` and its parent is kept
   (roots are kept); r is the distance of its node from the fovea. `keep_cut(r)` is the flow that the engine's law
   of calibre gives a lumen of `keep_um(r)` in an eye of average calibre, with `keep_um` = 15 um for r <= 0.8 mm,
   23.5 um for r >= 1.2 mm and linear between (`keep_um` = (15, 23.5), `keep_radii` = (0.8, 1.2) mm): 0.205 mm2 of
   tissue inside (the `twig_cut` of version 2), 0.485 mm2 outside (the anchor `twig` of
   `geometry.GEOMETRY_PARAMS`). The cut is on flow, as version 2's was, so that it means the same vessels in an
   eye of thin and of wide calibres (the prototype compares the lumen over the calibre traits with `keep_um`,
   which is the same thing: in the eyes I looked at a row has 23.5 um or more of it exactly from 0.485 mm2, and
   15 um exactly from 0.205 mm2). A kept segment keeps course, lumen, type and flow of the node table.
   - *Why 0.485 mm2 outside*: it is the thinnest twig that a fundus photograph shows, so it is the highest cut
     that leaves every fundus drawing of an eye as it is. Measured: all 25,628 to 26,149 such rows of an eye are
     in the drawn table bit for bit, every one inside a field is in the network over its whole length, and a
     drawing at 5.2 um per pixel differs in no pixel. A lower cut outside keeps the long straight rows of 15 to
     23.5 um, which are what pictures do not show (thin-twigs experiment and its verification; continuity
     experiment; here: 31.3 drawn pieces under 20 um cross the 1.2 mm circle in version 2 where a real picture
     shows 13.7 to 15.5 vessels that stand out in all).
   - *Why 0.205 mm2 inside 0.8 mm*: real pictures show 5.3 +- 2.3 and 10.1 +- 2.8 vessels that stand out on the
     circles of 0.6 and 0.8 mm (ROSE-1 training; OCTAGON 4.5 and 8.9); the node tables hold 3.7 and 9.8 rows of
     15 um and more there and 1.3 and 4.2 of 20 um and more (measured); with this cut the rendered networks show
     5.4 and 13.1 (AngioVue) and 4.3 and 13.2 (Triton). With only the rows of 0.485 mm2 and more drawn, the bright
     lines of the inner circles are too few (2 / 4 / 6 at 0.60 of the plateau on 0.6 / 0.8 / 1.0 mm against 5.6 /
     10.4 / 12.7; eye 6001, a probe). The cost: the rows kept inside are straight, and the 0.8 mm circle has 3.3
     spokes where real pictures have 1.7 (AngioVue; Triton 2.8 against 2.2). The two radii are the builder's, set
     on four eyes; not varied here.
3. **Stems** (role 1, "stem", in the place of "pathway vessel of the node table"). A segment below the cut whose
   parent is kept begins a stem at the node of its parent, with the flow F0 that the segment has in the node
   table.
   - It follows the course of the node table.
   - Along it the blood left falls by `stem_give` = 1.2 mm2 of tissue per mm, and is never more than the flow of
     the node table's row there.
   - Its lumen at a point is the eye's own law of lumen against flow at the blood left there (the lumens of the
     node table against their flows, per type, times the traits of the eye; below the thinnest row of the table,
     which carries the engine's `q_min` of 0.07 mm2 and has 8.6 um in an eye of average calibre, the cube root
     of the flow, down to the capillary lumen of the eye). It is never wider than the row of the node table it
     lies on, nor than the piece it hangs on. (Down to 0.07 mm2 this is the engine's `geometry.diameter_um`;
     below, the engine's power of 0.52 thins faster than the cube root. The prototype's form is the one that
     was measured; a stem's blood never falls below 0.035 mm2.)
   - At a fork of the node table the blood left, and the amount at which the stem is to end, are shared among
     the children as the node table shares its flow; each child goes on as a branch of the stem.
   - It ends where the blood left is `stem_tip_share` = 0.5 of its share of F0, inside a segment if need be, or
     at a tip of the node table; a branch shorter than 8 um is not drawn.
   Measured: 3,121 to 3,253 stems per eye; from foot to farthest tip 71 um in the median, nine in ten under 156
   to 159 um, the longest 202 um; 300 to 309 mm of stem per eye where 2,091 to 2,124 mm of rows are no longer
   drawn (my count, eyes 6001, 6002 and 6103); 4.8 to 7.6 arterial and 6.1 to 7.1 venous stems per mm2 of the
   ring of 0.5 to 1.4 mm where they leave a kept vessel (the same three eyes); lumens from 7 to 23 um; 1.1 mm/mm2
   of stem in a 3 mm field, a quarter of it at 18 um and more (six eyes). Source of 1.2 and 0.5: the builder's
   trials on one or two eyes (0.6 and 2.4 mm2 per mm; tip shares 0.2 and 0.7), not repeated here: start values.
4. **What is not drawn.** The rows of the node table beyond the end of a stem are no part of the network; their
   tissue is supplied through the beds. No row is replaced by a vessel that the node table does not have.
5. **Labels.** The label cut stays at `twig_cut` = 0.205 mm2 (15 um in an eye of average calibre). A kept
   segment, and a piece of a stem whose blood left is 0.205 mm2 or more, is an arteriole or venule in the labels
   of large vessels, crossings and bifurcations; the thinner part of a stem is a pathway vessel and is not. A
   stem below that cut differs from a kept segment as a pathway vessel did: it has no capillary-free zone, it is
   no arteriole or venule of the labels, and its tip is what the cells of the lattice take first (5.2).
6. **Held by tests** (section 8 of the specification): every segment of 0.485 mm2 and more of the node table
   that lies inside field and margin is in the network over its whole length with place, lumen and type, and no
   stem piece is of 23.5 um or more or wider than its row; no drawn piece crosses a drawn piece of its kind;
   two fields of an eye hold the same pieces (3 mm at the fovea, 4 mm about (0.5, 0), 3 mm about (0.137, -0.291),
   3 mm in 6 mm, fresh processes, other hash seeds): all measured here at 0, the first on six eyes, the fields
   on eyes 6001, 6103 and 6101 (the width of a stem against its row at the scale of a fundus pixel only: a drawing of
   every drawn vessel of eye 6001 adds no pixel to the node table's).

**Why, in numbers** (six eyes; version 2 -> this rule; real beside): closed share at the cut that leaves 15
mm/mm2 of line 0.295 -> 0.196 (0.089 +- 0.035) on the AngioVue and 0.298 -> 0.219 (0.158 +- 0.045) on Triton;
share of the line in links 0.429 -> 0.332 (0.312) and 0.437 -> 0.335 (0.311); largest piece 0.170 -> 0.102 (0.110)
and 0.199 -> 0.106 (0.096); alignment between strands -0.17 -> +0.04 (+0.19) and -0.17 -> -0.06 (+0.09); spokes on
the circles of 1.0 and 1.2 mm 9.8 and 11.7 -> 6.2 and 7.7 (2.7 +- 1.9 and 4.0 +- 2.0); drawn length of the slab in
the ring 7.5 -> 3.5 mm/mm2.

**What the rule does not do, declared.**
- *The labels of large vessels.* 2.79 +- 0.12 mm/mm2 (version 2: 4.04; graders: 4.4 on ROSE-O for vessels drawn
  3 pixels or wider, 2.8 on OCTA-500) and 6.5 +- 3.2 artery-vein crossings (1 to 9; version 2: 20.0 +- 5.9;
  graders 17.2 +- 8.4). The sentence of version 2 "at 15 um three of the four numbers are met" goes: the rows of
  15 to 23.5 um that carry the crossings are the long straight vessels that pictures do not show, and no cut by
  calibre on these trees has both. The labels of a network are exact for its picture; what is short is the eye.
- *The bright end.* The line at half of white is 5.5 mm/mm2 where a real AngioVue picture has 7.6 +- 1.3 (Triton
  5.7 against 6.5), at the chain's start values; at an overlap constant of 0.24 it is 7.1 in eye 6001.
- *The trunks.* Spokes at about twice the real number on the outer circles, and 14.2 kept pieces of 20 um and
  more across the 1.2 mm circle where a real picture shows 13.7 to 15.5 vessels that stand out in all: the node
  table's, kept by any rule that keeps the fundus picture. On the 0.8 mm circle the surplus of spokes (3.3
  against 1.7) is the rule's own: the rows of 15 to 23.5 um that it keeps inside 1.2 mm.
- *The number of pathways* (E6): 6.1 and 6.0 per mm2 where 9 to 11.6 and 10 to 11 are published and 7 to 13
  tolerated: a stem stands for a small tree of twigs of the node table.

**Why not the two other things.**
- *Every row drawn, with a label cut (version 2)*: the numbers above, and the two experiments of 3 December.
- *Side branches of the network's own on a lattice (the design "branches")*: measured on the same six eyes. It
  takes as many spokes (5.2 and 6.9) and meets what the rule above misses in labels and anatomy (bifurcations 83,
  pathways 9.8 and 10.3 per mm2, crossings 10.5, pressure needed 5.9 mmHg above what the tree has). But the
  bright lines stay as linked as in version 2 (0.413; largest piece 0.226; alignment -0.21), the closed share
  falls by a quarter of its excess only (0.241), the kept vessels of the macula carry 1.4 times the blood of the
  node table with its lumens, the slab holds more capillary than version 2 in five eyes of six, and the ends of
  its branches keep 0.5 to 0.67 of a perfect lattice. It is the candidate to take up again if the fitted
  instrument draws vessels of 10 to 18 um as dim as the bed, or as the form a change of the growth engine would
  give the same anatomy without its costs.

### 1.3 (exchange format) and 6 (independence of the field)

- Role 1 is "stem". `tree_segment` of a stem piece names the segment of the node table on which it lies;
  `tree_node` of a stem node that is not a node of the node table is -1, and it carries the distance from the foot
  of its stem. The description carries `keep_um`, `keep_radii`, `stem_give`, `stem_tip_share` and the number of
  stems of the eye.
- 6.2: the drawn table is one more thing that is made per eye and read by every field. The prototype uses no
  random number for it.
- **A name that has to change**: the prototype's generator keys the kind of a pathway by the tissue site of its
  tip row, or by the row number modulo the number of sites where a row has no site; a stem that ends inside a
  segment has none. The key of a stem's tip is the segment of the node table on which the tip lies.

### 3.2 (step 3), 3.3 and 3.4

- 3.2, step 3, and 3.3: the rule of the sleeve is not changed. It reads the lumen of the nearest piece of a
  kept artery; "kept artery" now means a kept segment or the part of a stem whose blood left is 0.205 mm2 or
  more, and the thinner part of a stem has no sleeve, as a pathway vessel had none. (The prototype's generator
  treats a stem as a drawn vessel of its lumen in every one of its rules. The targets I1 to I4 were not
  measured in this study. In the prototype all places of the beds on arteries stand on pieces under 20 um, 73 %
  of them under 15 um.)
- 3.2, the length of the superficial bed: **the bed fills the room that the thin rows leave, and its length has
  to be set again with the drawn table.** With the generator's own parameters the slab of the ring holds 41.4
  and 30.1 mm/mm2 of capillary in eyes 6001 and 6103 where version 2 has 39.6 and 28.3; the prototype lowers
  the drive of the growth of the superficial bed from 1.30 to 1.04 and then holds 37.8 and 28.1 (37.4 and 27.3
  with that change alone; 31.9 +- 3.4 against 32.7 +- 3.8 over six eyes, lower in every one; in a seventh, eye
  6101, 30.1 against 28.4: one number set on one eye does not hold the length in every eye). The number is the
  round 3 generator's; the targets that hold it are A1 and B1, and the rule of the study that the slab holds no
  more capillary than before.
- 3.4, item 1: "Every kept segment and every stem of the drawn table is cut into pieces of at most 12 um on its
  straight line" (the prototype lays the nodes of a stem at most 25 um apart before that). Items 2 to 7 hold for
  stems as for any thin drawn vessel: at the top of the ganglion cell layer, arterioles in front of venules;
  **nothing dives** (drawn length of the ring below the superficial slab: 0.00 mm/mm2 in all 18 networks). Item 3:
  the crossings of an arterial and a venous piece are those of kept segments and stems: 10 +- 3 per 3 mm field
  where version 2 has 72 +- 10; pairs whose lumens overlap in depth: 0 in five eyes, 1 in eye 6104, in version 2
  and under this rule alike (the generator's).

### 5.1 (places) and 5.2 (pathways, ties)

- 5.1 keeps its lattice. What has to be measured again in the rig is the sentence of version 2's section 4 that
  "the twigs below the cut are what makes the wiring work: 58 to 66 % of the feeding cells end on the tip of
  one": it was counted with 8.4 twigs per mm2, and there are 5 to 8 stems. In the prototype (the bed generator's
  own wiring, not the lattice of 5.1) the beds hang on drawn arteries at 10.8 +- 1.4 places per mm2, 73 % of them
  on pieces under 15 um and none on a kept artery of 20 um or more, where version 2 has 36.3; on drawn veins
  14.4 +- 2.4 (32.9); no length of the beds is left without a pressure in any of six eyes; 4 to 8 tips of drawn
  vessels per 3 mm field find no vessel of a bed within the generator's reach (version 2: 0 to 8).
- 5.2, pathways: "(a) a stem with its branches; its name is the segment of the node table with which it begins;
  the tip of a pathway is the tip at the end of its main course". Kinds, `tip_reach`, `tie_reach` and the rule
  that a piece of a pathway vessel is preferred hold for stems as they held for pathway vessels. A tie on a kept
  vessel stays a pathway of its own.
- 5.2, entries: **a stem stands for a small tree of twigs of the node table (its foot carries up to 0.485 mm2
  where a pathway vessel of version 2 carried under 0.205), and the number of legs by which its blood enters
  the two deeper beds has to go with that blood.** That is a requirement; its numbers are open. With the
  generator's own entries the solve needs 35.4 and 18.0 mmHg more than the tree has in eyes 6001 and 6103
  (version 2: 17.9 and 6.4). The prototype's entries (one landing in the deep bed per 80 pL/s up to six, where
  the generator has one per 600 up to two; six, five and three short vessels at a hub, at a venule's begin and
  at a landing) bring that to 20.3 and 4.7 (six eyes: 17.5 +- 11.3 against 24.8 +- 15.8), and put 1,157 and 854
  arterial pieces of a field into loops among the short arterioles where the generator's own leave 290 and 297
  (version 2: 172 and 244). They also slow the capillaries near the fovea (F3: 1.12 and 0.82 mm/s where the
  generator's own entries give 1.55 and 1.16, inside the tolerance; version 2: 0.88 and 0.90). The lower drive
  of 3.2 changes none of this (37.2 and 18.5 mmHg, 278 and 302 pieces with it alone). F6 is out of tolerance
  with either (1.16 and 1.19; 1.04 and 1.16; version 2: 0.68 and 0.65). To be set on the refined generator,
  with F3, F6, F7 and the pieces in no tree as what is watched.

### 5.4 (flow), touched

- The stems are part of the solve; the roots (rule 5) are the feet of the stems on kept vessels and the places
  that remain on kept vessels (together 5.1 arterial roots per mm2 of what is saved in the prototype, where
  version 2 has 34.7); the pressure of the trees is read there, with the node table's flows, which the kept
  segments still carry.
- A capillary of the targets F3 to F6 is a piece of a capillary role (1.3 and 7), not "a vessel under 10 um that is no
  segment of the node table": the judge's solve of round 2 counts the thin ends of stems as capillaries and reads
  1.74 for the unevenness of the superficial bed where the capillaries have 1.35 (section 2.3 above).

### 7, the targets G and H (and the rows of E and F that the rule moves)

| # | Quantity | Target | Tolerance | Stands (six eyes, prototype) |
|---|---|---|---|---|
| G1 | 3 mm at the fovea: artery-vein crossings among labelled vessels (kept segments and pieces of stems of 0.205 mm2 and more) | 17.2 +- 8.4 marked (ROSE-O) | 10 to 28 | **declared miss**: 6.5 +- 3.2 (1 to 9); version 2 on the same eyes: 20.0 +- 5.9 |
| G2 | Same field: crossings between any two vessels of kinds 1 and 2 with lumens of 15 um or more | same | 10 to 28 | declared miss with G1: not counted apart here; between 6.5 (labelled) and 10 +- 3 (any drawn artery with any drawn vein) |
| G3 | Labelled arterioles and venules across the 1.2 mm circle | 9 pairs; 7 on OCTA (neither is a count on a circle) | reported | 9.5 +- 2.1 and 9.2 +- 1.9 (version 2: 14.8 and 13.3; its declared miss of 14 pairs is gone) |
| G4 | Pairs of a drawn artery and a drawn vein whose lumens overlap in space | 0 | 0 | 0 in five eyes, 1 in one (as in version 2: the generator's) |
| G5 (new) | Segments of the node table of 0.485 mm2 and more inside field and margin that are not in the network over their whole length with place, lumen and type; pieces of stems of 23.5 um and more | 0; 0 | 0; 0 | 0 of 736 to 941 per 3 mm field, 0 of 3,013 in a 6 mm field; 0 |
| G6 (new) | Pairs of drawn pieces of one kind that cross | 0 | 0 | 0 |
| G7 (new) | Labelled length in the field | 4.4 mm/mm2 (ROSE-O, drawn 3 px or wider); 2.8 (OCTA-500) | reported | 2.79 +- 0.12: OCTA-500's; a declared miss against ROSE-O |
| G8 (new) | Drawn pieces of the superficial slab across the 1.2 mm circle: of 20 um and more; under 20 um | real pictures show 13.7 to 15.5 vessels that stand out in all, 9.6 of them 26 um or wider | reported | 14.2 +- 1.3 and 7.6 (version 2: 16.2 and 31.3) |
| E6 | Pathways per mm2: parts thinner than 20 um that leave a vessel of 20 um or more, with something attached; feeding, draining (unchanged) | 9 to 11.6; 10 to 11 | 7 to 13 | **expected miss**: not measured by the judge's definition here. By the harness's count (thin drawn vessels where they leave a labelled one, ring of 0.5 to 1.4 mm) 6.1 +- 0.9 and 6.0 +- 1.0 where version 2 has 8.3 and 8.7 on the same eyes; stems at their feet: 4.8 to 7.6 and 6.1 to 7.1 (three eyes) |
| J1 | Two fields of one eye (unchanged) | 0; 0; at most 0.1 % | as stated | pieces and lumens: 0 and 0 in field and margin, eyes 6001, 6103 and 6101, three or four fields each; flow not compared. With half the halo 65 and 108 pieces of the margin differ (the generator alone: 28 and 30) |
| F3 | Flow per capillary within 0.75 mm of the fovea; speed of red cells there (unchanged; capillaries by role) | 19.9 pL/s; 1.18 to 1.49 mm/s | +- 25 %; 1.0 to 1.6 | 19.5 +- 3.7 pL/s and 1.02 +- 0.21 mm/s with the prototype's entries, two eyes of six inside in the speed (version 2: 15.8 and 0.86, one eye); with the generator's own entries 1.55 and 1.16 in two eyes |
| F4, F5 | unchanged | at most 0.90, 0.90, 0.95; at most 6 % | | not moved by the rule and met by neither: 1.35 / 1.20 / 1.20 and 11.9 / 11.4 / 10.6 % (version 2 here: 1.33 / 1.16 / 1.09 and 12.7 / 10.8 / 9.8 %) |
| F6 | Speed in bed 3 over that in beds 1 and 2 | 0.7 | +- 0.15 | **out**: 1.14 +- 0.14 with the prototype's entries, 1.04 and 1.16 in two eyes with the generator's own (version 2 here: 0.64): open with 5.2 |
| F7 | Pressure from the arterial roots to the venous roots, flow-weighted; share of arterial roots whose tree pressure lies below the solved one (unchanged) | order of 5 to 15 mmHg | reported, with the highest node pressure | 40.0 +- 8.6 mmHg (version 2: 40.9 +- 12.2); 0.79 of the roots (0.61). The solve needs 66.4 mmHg at the arterial roots where the tree has 48.9: 17.5 +- 11.3 more (version 2: 24.8 +- 15.8); the highest root 163 (476) |
| F8 | Ties on veins that give blood to the beds | 0 | at most 1 % | 0.5 % (version 2: 4.2 %) |
| H1 | Capillary length inside the lumen of a kept segment or a stem | 0 | 0 | not measured in this study |
| H2 | Length of kept segments and stems whose wall is below z_inl_opl | 0 | 0 | not measured in this study |
| H3 to H5 | unchanged | | | the generator's; not measured here |
| H6 (new) | Tips of stems in the field with no vessel of a bed within reach (E1 for the tips of the drawn table) | 0 | 0 | 4 to 8 per 3 mm field (version 2: 0 to 8): the generator's reach |

Beside the targets of the graph, the validation of the instrument should carry the picture rows that a change
of this section is held to, each by itself and by one code for real and rendered pictures: the closed share, the
links and the largest piece at equal length of line, the alignment between strands, and the spokes and straight
radial lines on the circles of 1.0 and 1.2 mm (real values in the harness's `real_reference.json`).

## 12. What is still needed

1. **The same table on the refined generator** (second version, with a nerve fibre bed by the specification's rule
   3.6): eight eyes, two acquisitions each, both devices; with the rule test of section 4 here, the smaller halo
   among it. In eye 6001 the snapshot's nerve fibre bed is about half of what is left of the closed share over
   the real value.
2. **The length of the superficial bed beside the drawn table** (3.2) by a rule that holds it in every eye, and
   **the entries of a stem to the deeper beds** (5.2) with F3, F6, F7 and the loops among the short arterioles
   as what is watched; and the flow rows with a capillary defined by role. Why the deep bed runs as fast as the
   two above it once the thin rows are gone is not known.
3. **The start values of the rule** (the radii 0.8 and 1.2 mm, 1.2 mm2 per mm, tip share 0.5) on more than four
   eyes; the blunt end of a stem; the name of a stem's tip.
4. **The instrument** (E23): the brightness and the apparent width of the bed and of lumens of 10 to 30 um
   (section 6.4). The verdict rests on rows that did not move with the overlap constant; the bright end and the
   count of vessels that stand out do move, and branches' case stands or falls with how a lumen of 10 to 18 um
   is drawn.
5. **The growth engine**: fewer, more crooked trunks with a few long side branches of 15 to 25 um that run across
   are what the labels, the bright end and the spokes still ask for; no rule of the network gives them. What that
   would gain and cost is the engine study's to say; this judgement only shows what a network-level rule leaves.
6. **A look by people**: every judgement by eye here is an AI model's, on one eye and one device.

## 13. Limits of this judgement

- Six eyes; one acquisition per eye and device except eye 6001 (two); one field (3 mm at the fovea) except for
  the rule tests. The SD between eyes is in every cell; "nearest" uses twice the standard error of the paired
  difference over six eyes.
- The probes (without the nerve fibre bed, without the designs' own pieces, with only the rows of 23.5 um and
  more) and the other overlap constants are of eye 6001 on the AngioVue alone. A probe is no network.
- The instrument is the chain at its start values; Triton's coefficient of variation of a look is not fitted, so
  a Triton row other than the alignment is weak evidence about a network (the harness's own limit).
- The flow rows are one reading of the specification's boundary conditions (the round 2 judge's case A).
- The label rows are a cut of calibre beside what graders marked: not one code for both sides.
- I measured the designs as delivered. No variant of either was built, except dissolve without its parameters
  of the beds, and with the lower drive of the superficial bed alone, on two eyes.
- Eye 6101 was built for the network part and the rule test only.
- Published numbers are as the harness and the specification cite them; I read no paper.

## 14. Files

```
judge_answer.md                 this document
log.md                          the running log
code/                           build_any.py (a field by a prototype's make; halo, flow, hash seed), compare_fields.py,
                                own_rows.py and own_checks.py (three rows of the harness by my own code), own_extra.py
                                (crossings within a kind, stems), fundus.py, lattice.py, reach_branches.py,
                                instrument.py and counterfactual.py (section 6), probe_own.py, sheet.py, look_big.py,
                                summary.py and tables_extra.py (the tables), peek.py, assemble_answer.py
harness/                        the harness's code with two changes (section 2.4); tests_orig/ its tests
protos/                         spec (the snapshot), dissolve, branches: the prototypes as built here
out/                            <design>_<seed>.json and .md (18 networks; eye 6001 also as probes and at other overlap
                                constants; *_6103__two; *_6101; dissolveplain_*, dissolvedrive_*), summary.md and
                                summary.json, tables_extra.md, own_checks.json, own_checks_plain.json, own_checks_drive.json,
                                own_extra.json, fundus.json, rules_6001.json, rules_6103.json, rules_6101.json,
                                lattice.json, instrument_synth.json, widths_real.json, widths_rendered*.json,
                                counterfactual.json, flow/ (the solves), pictures/ (first acquisitions)
sheets/                         look_eye6001_triton_both.png (and _triton, _triton_middle, look_big_*),
                                fundus_scale_eye6001.png
networks/                       eye 6001: the three networks (the others were deleted when measured; work/queue/020 and
                                040 build them again, byte for byte)
work/                           runner.sh, queue/ (every job and its log), synth/ (the straight lumens), answer/
```
