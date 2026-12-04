# Round 3 of the capillary beds: the combined prototype measured, and its rules tested (anatomy judge A)

3 December 2026. Prototype: `octa/round3/combined/` (design.md, proto/, networks/ of 14:39 to 14:41, measured.json).
Measured by the code of the round 2 anatomy judge, unchanged in its definitions, so that every number stands
beside the numbers of sprouts, lobules and fitted in `octa/round2/judging/anatomy/report.md`; the rules tested by
running an unchanged copy of the prototype myself, one process at a time. No measuring script of the builder
was used. There is no composite score in this report and none should be made from it: every quantity stands
by itself, the real or target value beside it. No rater took part, and I opened no tracing and no picture.

## 0. In short

**The rules** (section 2 and 3). The prototype keeps every rule in every test I made.

- *The same tissue in every field.* No piece, no lumen and no label differs in 146 comparisons of two fields
  of one eye: fourteen eyes (6001 to 6008, 6101 to 6104, 6201, 6202), each concentric (3 mm in 6 mm), shifted
  (3 mm against 4 mm about (0.5, 0)) and odd (3 mm about (0.137, -0.291) in 6 mm), field proper and saved
  margin, the nerve fibre bed included; 27 fields of 1 mm laid over the 3 mm field of three eyes; two places
  away from the fovea in two eyes (one piece of the nerve fibre bed differs there, 5 um inside a saved edge).
- *The same bytes.* All nine delivered networks came out of my copy byte for byte under ten different
  PYTHONHASHSEED. Nothing new draws from a generator with state; I found no rule that depends on an order.
- *Reach.* Measured, not stated as a bound: in 30 builds with less tissue round them the farthest change lies
  0.80 mm from the edge of a built box for the grown beds and 0.93 mm for round 1's nerve fibre bed; 1.0 mm is
  built. The builder's two numbers reproduce; his "pieces change in one eye only" does not (five of thirteen).
- *Joined to both sides.* No vessel on no way from an artery to a vein, no blind end, no island, no one-sided
  part and no bare tip of a drawn twig in twelve eyes. The removal that achieves this reads the whole built
  graph. It did not change what is saved in any comparison, and by its own check it reaches 0.5 to 0.6 mm in
  the worst of twelve eyes where 1.0 mm is built: a demonstration with room, not a bound.
- *Cost.* 3 mm in 9.5 to 12.4 s and 0.43 GB, 6 mm in 19.4 to 26.0 s and 0.64 GB. *No lumen from a solve*:
  flow=True changes no piece, lumen or label. *Test parts*: no number of the generator leans on one.

**What is repaired of round 2** (section 6). Sprouts' vessels without a way (36 per field) and bare tips are
gone. The superficial bed passes under veins and thin vessels and holds together (0.956 of its length in
one part on the eight eyes; sprouts 0.69). The zone beside arteries of 20 um and more is empty near the wall
(0.05 of the plateau within 20 um) and 30 um wide a side by the specification's measure (25 to 45 asked;
sprouts 10 to 14), without a fence, and there is none beside veins and twigs. The zone of the graph is the
declared outline to 1 % and no vessel lies more than 2 um inside it.

**What is left, and what is new** (section 7; most serious first).

1. *The intermediate bed in two planes is thin and broken in sparse eyes* (new). In the two sparse eyes of
   the eight it has 12.6 and 15.1 mm/mm2 at 2 mm nasal (23.6 published; the mean of eight, 20.6, is 12.7 %
   under; sprouts had 21.1 and 21.4 there), with 0.23 and 0.25 of the window in closed loops.
2. *The two planes leave the bed's layer and run through other beds* (new). A fifth of the bed's length lies
   outside the thickness the layer model gives it, lumens up to 14 um above and 17.5 um below it, a quarter
   beyond the slab border of one instrument preset and an eighth beyond that of another. Its capillaries run
   through capillaries of the deep bed 10.6 times per field (never in round 2). Its loops are closed in
   projection only: each plane alone closes 1 % of the window.
3. *Flow* is where round 2 left it: SD over mean of the speed 1.34 / 1.15 / 1.07 (at most 0.90 / 0.90 / 0.95),
   13 / 11 / 10 % of the length nearly at rest (at most 6 %), speed 0.85 mm/s (1.0 to 1.6), and the solve needs
   67.5 mmHg at the arterial roots where the tree has 47 (sprouts' eye 6001: 58; this prototype's: 64).
4. *The removal has no bound*, and takes out twice what the specification allows (1.1 % of the length not
   drawn in what is saved; H3: 0.5 %).
5. *The superficial bed in one part* meets its 0.95 only on the mean of the eight eyes it was set on; all
   four unseen eyes have 0.93 to 0.94.
6. *Round the zone* sprouts' second ring is replaced by spokes on the ring (cos^2 to the radius 0.65 and
   0.52 in the first 60 um; lobules' fault of round 2), and the edge is too full (beds 1 and 2 in the first
   200 um at 0.88 of the plateau; 0.78 +- 0.08 asked).

**Claims of the builder I could not reproduce** (section 8): "first 200 um over plateau 0.70" (0.88 by the
row the target is for); "the two planes stay within the 29 um of the layer model" (19 % of the length does
not); "pieces change in one eye only with a halo of 0.6 mm" (five of thirteen); "parts taken out at most 0.2
to 0.4 mm across" (to 0.63 mm); and B7 "meets" behind the ring (spokes by the judge's bands).

## 1. What was measured, on what, and how

**Networks.**

| | Where from | What for |
|---|---|---|
| Eyes 6001 to 6008 at 3 mm, eye 6001 at 6 mm | the delivered files (`combined/networks/`); each built again by me and found the same byte for byte | every row of the round 2 table; flow; the third dimension |
| 4 mm about (0.5, 0), fourteen eyes | built by me | the window at 2 mm nasal (eight eyes); shifted comparison |
| 6 mm at the fovea and 3 mm about (0.137, -0.291), fourteen eyes | built by me, compared, then the tables deleted (description, cost and checksums kept) | concentric and odd comparison |
| 3 mm at the fovea of 6101 to 6104, 6201, 6202 | built by me (6101 to 6104 measured as the unseen eyes) | unseen eyes; comparisons |
| 3 mm with a halo of 0.6 mm (13 eyes), 0.3 mm (5), none (12) | built by me, compared, deleted | reach |
| 27 fields of 1 mm at nine centres (eyes 6001, 6102, 6104) | built by me, compared, deleted | does what is saved change with the box? |
| 3 mm in 4 mm towards the nerve head and in the temporal field (eyes 6001, 6101) | built by me, compared, deleted | the same tissue away from the fovea |
| 3 mm with flow=True (eyes 6001, 6006) | built by me | requirement C3 |

The builder's folder was not written to (checksums of its networks, prototype, design.md and measured.json
taken before: `work/md5_delivered_combined_before.txt`). Every eye was grown again by me with the pinned
engine; the builder's cache of grown eyes was not used.

**Code.** `code/` is the round 2 judge's code, copied file by file. Its self-tests pass in the copy
(`selftest_r2.py`, `selftest_flow.py`). Run through `collect.py` with the round 2 judge's stored measurements
it gives every one of the 340 cells of units, lobules, sprouts and fitted as the round 2 table has them, so
the columns of the three designs below are the round 2 report's. Changed in the copy, none of it a definition
of a measure: `env.sh` (this folder; a wait for the load of the other jobs), `run1.sh`, `build.sh`,
`manifest.py` (the folder of combined), `build_one.py` (an option to build with flow=True). New files of mine:
`r3third.py` (the third dimension, with `selftest_r3.py`), `r3planes.py`, `r3reach_depth.py`,
`r3prune_reach.py`, `r3still.py`, the summaries `r3rules_summary.py`, `r3extra.py`, `r3flow_summary.py`,
`r3third_summary.py`, `r3table.py`, `r3report.py`, and the queues `q3_*.sh`.

**Faults and limits found in the round 2 code.** None that changes a cell of the round 2 table. Four things
a reader of round 2's numbers should know:

1. "At one depth" for a crossing is judged at the crossing point (distance of the centres in depth less the
   two radii). A steep vessel passes nearer in space than that says. By the least distance of the two pieces
   in space (`r3third.py`) the same-bed count of round 2 would be 7.6 instead of 6.5 per field for sprouts, 779
   instead of 769 for lobules, 303 instead of 297 for fitted (and 6.3 instead of 4.4 for combined).
2. The key `same_bed_at_one_depth` that `r2wiring.py` writes counts the nerve fibre bed with the three beds
   (43 in eye 6001 where the row of the table has 1). The table is built from the pairs and is right.
3. The rows of slivers and of the share of the window in closed loops rasterise a projection. For a bed in two
   planes they count vessels that pass over each other as closing a loop; rows 13, 16 and 17 are to be read
   with row 96.
4. The flow solve lets nothing through an end cut by the saved edge, so a long capillary that runs out of
   what is saved is without flow in the field proper (four capillaries of the nerve fibre bed in eye 6001).

**Definitions** are round 2's (its report, section 1): capillary = a vessel that is not drawn with a lumen
under 10 um; junction = a node off the drawn vessels with three or more segments; "on no way" = on no simple
path from a drawn artery to a drawn vein, ends cut by the edge counted as open to both; a crossing "at one
depth" as above; parafoveal ring 0.5 to 1.4 mm; window at 2 mm nasal 1 x 1 mm at (2, 0). A piece is a row of
the segment table; two pieces are the same when both ends agree to 1 nm in x, y and depth.
