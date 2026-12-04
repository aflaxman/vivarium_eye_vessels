## 3. The rules a pattern must keep

Every number here is from a field that this judge built with an unchanged copy of the prototype, one process
at a time, and compared piece by piece with `code/same_tissue.py` (a piece is a row of the segment table; two
pieces are the same when both ends agree to 1 nm in x, y and depth; lumen, kind, bed and role are compared
separately). "Field proper" is the field without its margin; "what the files hold" is field and margin, which
the specification asks to be "complete and the same in every field" (section 1.3). The nerve fibre bed is
round 1's code in every design and is counted apart.

| Rule | Round 1 units | lobules | sprouts | fitted |
|---|---|---|---|---|
| Same bytes from two fresh processes (PYTHONHASHSEED 0 and 4242); the judge's build against the delivered files (3 mm and 6 mm of eye 6001) | same; nothing was delivered | same; byte for byte the delivered files | same; byte for byte | same; byte for byte |
| Generators with state; anything from the engine's generator | `layers.py` (traits), `plan.py` (one number per tissue site), `tissue.py` (points per tile, waves), each seeded with eye and stream or tile; the engine's generator is dropped from the state | only those of units' files; the new pattern is hashes of whole numbers | only those of units' files; hashes of whole numbers | only those of units' files (`tissue.Noise` replaced by hashes); hashes of whole numbers |
| 3 mm field in the 6 mm field, field proper: pieces without the same piece, eyes 6001 / 6101 / 6102 | 35 / 14 / 5 of 79,619 to 94,819, and 34,458 / 27,968 / 31,198 with another lumen | 39 / 85 / 18 of 90,227 to 119,183, all nerve fibre bed; no lumen differs | 0 / 0 / 0 of 76,994 to 94,761 | 0 / 39 / 27 of 100,624 to 132,426, all nerve fibre bed; no lumen differs |
| The same over what the files hold (field and margin) | 19,113 / 17,932 / 17,861 (a tenth of the pieces) | 162 / 303 / 114: nerve fibre bed, and in eye 6101 23 superficial pieces 160 to 220 um inside the saved edge and 3 deep pieces at the edge | 0 / 10 / 0 (the 10: nerve fibre bed, 0.3 mm inside the saved edge) | 2,330 / 2,057 / 3,078 (1 %): its own beds up to 0.27 mm inside the saved edge (deep), 0.23 (between beds), 0.14 (intermediate); nerve fibre bed up to 1.0 mm |
| A field with another centre: 3 mm at the fovea against 4 mm about (0.5, 0), eyes 6001 to 6008, field proper | its beds differ in 6 of 8 eyes (3 to 425 pieces), lumens in 8 of 8 | its own beds differ in 4 of 8 eyes (6001: a descending arteriole lands on another rib, 8 and 13 pieces; 6003: 7 and 10 superficial pieces; 6007: 2; 6008: 27), 0.3 to 0.4 mm inside the field proper; nerve fibre bed in 8 of 8 (10 to 205 pieces) | 0 pieces in 8 of 8 eyes, nerve fibre bed included | its own beds: 0 pieces in 8 of 8 eyes; nerve fibre bed in 7 of 8 (1 to 57 pieces) |
| A field about (0.137, -0.291), 3 mm, eye 6001, in the 6 mm field: field proper; field and margin | 44 pieces and 35,446 lumens; 21,059 | 102 (89 nerve fibre bed, 13 between beds); 269 (35 between beds) | 0 of 94,804; 0 of 156,592 | 0 of 132,729; 1,581 (944 nerve fibre bed, 464 deep, 109 between beds, 64 intermediate) |
| Reach: tissue built beyond what is saved; what a smaller surrounding changes (3 mm field of eye 6001 against the default build) | none built; with a margin of 0.3 instead of 0.6 mm 680 pieces of the field proper and 51,877 lumens change (flow is solved per field) | 0.9 mm built. With 0.6 mm: 407 pieces of what is saved differ, the farthest 0.83 mm inside the saved edge (a vessel between beds), deep bed 0.22 mm, superficial 0.09 mm; with 0.3 mm: 4,110, deep 0.50 mm, intermediate 0.33 mm; with none: 26,307. Dependence at least 1.43 mm, more than is built | 1.0 mm built. With 0.6 mm: 8 pieces (nerve fibre bed) and 46 lumens, the farthest 0.19 mm inside (deep); with 0.3 mm: 675 pieces to 0.26 mm and 519 lumens to 0.40 mm; with none: 7,646 to 0.57 mm, lumens to 0.71 mm. Dependence at least 0.78 mm, less than is built; the field proper is unchanged from 0.3 mm on | 0.3 mm built (a constant, `field.BUILD_PAD`). With none: 22,868 pieces differ, the farthest 0.45 mm inside the saved edge (between beds), deep 0.44, intermediate 0.38, superficial 0.16 mm. Default against the 6 mm field: to 0.27 mm inside. Dependence at least 0.57 mm, more than is built; the margin of 0.6 mm keeps the field proper clear of it |
| Joined to both sides: vessels on no way from a drawn artery to a drawn vein, per 3 mm field (length); parts that touch only one side | 10.9 ± 3.6 (1.4 mm); 0.4 per eye | 1.6 ± 2.5 (0.16 mm; none in 5 of 8 eyes); none | 35.6 ± 23 (3.0 ± 1.9 mm; 11 to 83); 2.5 per eye joined to veins only | 0.5 ± 1.4 (0.03 mm: four vessels in eye 6008, none in the other seven); none |
| Eyes no designer built (6101 to 6104; zones planned at 0.236, 0.070, 0.354, 0.440 mm2) | all built; zone of the graph 0.99 to 1.00 of the declared one; 9 to 22 vessels on no way | all built; zone 1.14, 1.40, 1.14, 1.11 of the declared one (the small zone comes out 40 % too large); ring closed within 30 um in 4 of 4; no blind end, no vessel on no way; 669 to 826 same-bed crossings without a junction per eye | all built; zone 1.15, 1.11, 1.01, 1.12 of the declared one; ring closed in 4 of 4; no blind end; 24, 15, 39 and 107 vessels on no way (2.4, 2.0, 3.1 and 9.3 mm; the last is the eye with the largest zone); superficial bed in its largest part 0.78, 0.75, 0.67, 0.66 | all built; zone 0.99, 0.96, 1.00, 0.99 of the declared polygon, a vessel up to 42 um inside it (eye 6102, the smallest zone); ring closed in 4 of 4; no blind end; 0, 0, 7 and 0 vessels on no way; superficial bed in its largest part 0.33, 0.72, 0.55, 0.54; 229 to 317 same-bed crossings without a junction per eye |
| Cost on the shared machine: 3 mm field; 6 mm field (seconds, peak memory) | 3.6 to 5.4 s, 0.30 to 0.32 GB; 6.8 to 10.3 s, 0.44 GB | 8.7 to 12.7 s, 0.47 to 0.52 GB; 20.7 to 30.2 s, 0.82 GB | 11.2 to 16.5 s, 0.35 to 0.44 GB; 21.7 to 32.7 s, 0.66 GB | 6.0 to 10.4 s, 0.45 to 0.60 GB; 21.1 to 31.5 s, 0.94 to 1.20 GB |
| Flow by the specification's solver and boundary conditions (part F of the table) | solved; nothing unsolved | solved; nothing unsolved | solved; nothing unsolved | solved; nothing unsolved |
| Does a number of the generator lean on a test part? | not judged here (round 1) | one, weakly: "distance along twig / arm / stem that counts 0.6 / 0.4 / 0.5" comes from a look at four traced regions of which one (37) is of the test part; the look was repeated on regions of the development part with the same reading | three were first set with numbers of all 55 regions in view and then set again from other sources (lives of sprouts, band along the zone, pull to the fovea); the pull (0.8) was lowered for a traced number that the development part alone also gives (0.304 against 0.295); a comment in `proto/beds.py` still cites the traced value | none found: every script that opens the tracings names regions 1 to 30 |

**Same tissue in two fields.** The comparison every designer ran, a 3 mm field inside the 6 mm field with the
same centre, is passed by all three new designs in the field proper (the differing pieces are of round 1's
nerve fibre bed). It is not a sufficient test. Two fields with the same centre have built boxes whose corners
differ by 1.5 mm on every side, so anything that hangs on the box in a regular way repeats; and a rule that
works through its objects in order can agree by chance. I therefore built two more kinds of field: 4 mm about
(0.5, 0) for all eight eyes (the fields of the window at 2 mm nasal, which hold the whole 3 mm field), and
3 mm about (0.137, -0.291).

- *sprouts* is the same in every comparison made: no piece of any bed, no lumen and no label differs in the
  field proper of ten eyes, in the fields with another centre, or in the margin (but for ten pieces of the
  nerve fibre bed in the margin of eye 6101).
- *lobules* is not a function of the tissue alone. In four of eight eyes a vessel of its own beds inside the
  field proper is another vessel when the field has another centre: in eye 6001 the descending arteriole of
  one pathway lands at (-1.16, 0.55) in the delivered 3 mm and 6 mm fields and at (-1.19, 0.55), with an extra
  capillary between beds, in the 4 mm field, in the field about (0.137, -0.291) and in every build with a
  smaller halo; in eye 6003 a superficial capillary of 53 um at (0.83, 1.13) is a capillary of 65 um beside
  it. Both places lie more than 1.6 mm from the nearest place where the two built boxes differ. The cause, as
  far as I read it (`proto/field.py`, lines 692 to 714, and the laying of strands in `proto/strands.py`): rules
  that work through pathways and strands in order, each taking what the ones before left (the set
  `used_seeds`; "a strand ends where a strand that goes before it comes closer"). Such a rule has no reach to
  state; what is built round a field decides only how often it shows.
- *fitted* is the same in the field proper in every comparison made (its own beds; round 1's nerve fibre bed
  differs in the field proper of the unseen eyes, as it does in lobules). Its files are not the same in every
  field: it saves a margin of 0.6 mm and builds 0.3 mm beyond it, while its own rules reach 0.45 to 0.57 mm
  by measurement (its design states 0.5 mm for a vertex and 0.42 + 0.32 mm for the stems), so the outer 0.3 mm
  of the saved margin holds pieces, about 1 % of all, that another field does not have. That is a matter of one constant (or of saving less),
  not of the pattern.
- *units* (round 1): a third of the lumens of a place differ between two fields, as round 1 found; it is the
  reference, not a candidate.

**Reach.** Sprouts builds more than it needs by measurement (0.78 mm needed, 1.0 mm built) though its own
strict bound for the deep bed is 2.9 mm, which it says. Fitted needs at least 0.57 mm and builds 0.3 mm beyond
a margin of 0.6 mm; the field proper is safe, the margin is not. Lobules cannot be given a number: with a
halo of 0.6 mm a vessel 0.83 mm inside the saved edge changes, and with the default halo vessels change in
fields with another centre.

**What shaped the patterns.** No design reads ROSE or OCTA-500 (searched in every script of the three folders),
and no generator reads a data file. Lobules and sprouts both looked at traced regions of the test part early on
and say so; what remains of that is small and is in the last row of the table. I did not find a number in
either generator that would change if regions 31 to 55 had never been seen, with one reservation for each:
lobules' three weights for the distance along twig, arm and stem rest on a reading ("barbs") first made on a
sheet that held test region 37, and sprouts' pull to the fovea was tuned to a number of all 55 regions before
it was confirmed on regions 1 to 30. Fitted read regions 1 to 30 only, from its first script on.
