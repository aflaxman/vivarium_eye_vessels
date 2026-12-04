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


## 2. The rules

| Rule | What I found | Kept |
|---|---|---|
| A1 the same tissue in every field (field proper and saved margin; concentric, shifted, odd) | Kept in every test. Fourteen eyes (6001 to 6008, 6101 to 6104, 6201, 6202), each with 3 mm in 6 mm, 3 mm against 4 mm about (0.5, 0) and 3 mm about (0.137, -0.291) in 6 mm, field proper and what is saved: 84 comparisons of 69,405 to 155,340 pieces, in none a piece, a lumen or a label that differs, the nerve fibre bed included. 27 fields of 1 mm at nine centres over the 3 mm field of eyes 6001, 6102 and 6104: 0 in 54 comparisons. Two places away from the fovea in eyes 6001 and 6101 (towards the nerve head; the temporal field): 0 in the field proper; in what is saved one piece of the nerve fibre bed 5 um inside the saved edge. | yes |
| A2 randomness fixed in the tissue; the same bytes from fresh processes | Kept. The eight delivered 3 mm fields and the delivered 6 mm field came out of an unchanged copy of the prototype byte for byte (node table, segment table, layer file), each in a fresh process under another PYTHONHASHSEED (0, 86 to 92, 4242, 225). No generator with state is added (only units' layers.py, plan.py, tissue.py, seeded by eye, stream and tile, as in every round 2 design); no hash() or id() of Python; no rule found that takes things in turn (the removal works on sets, ties take the nearest and then the smaller coordinates). | yes |
| A3 a bounded reach, stated, measured with a smaller halo, built with room to spare | Kept as sprouts kept it: measured, not stated as a bound. 30 builds with less tissue (halo 0.6 mm in 13 eyes, 0.3 mm in 5, none in 12): the farthest change of a grown bed lies 0.80 mm from the edge of a built box (lumens of the deep bed, eye 6001), of the nerve fibre bed (round 1's) 0.93 mm; 1.0 mm is built: 0.2 mm of room for the grown beds, next to none for the nerve fibre bed. With a halo of 0.6 mm the field proper is unchanged in 13 of 13 eyes; with 0.3 mm in 4 of 5 (eye 6201: 17 pieces of the nerve fibre bed). | yes |
| A4 joined to both sides, by a rule with a bounded reach or shown not to change with the box | Kept as a demonstration, not as a bound. Twelve eyes, field proper: 0 vessels on no way from a drawn artery to a drawn vein, 0 blind ends, 0 islands, 0 parts joined to one side, 0 tips of drawn vessels with nothing; by the flow solve (eyes 6001, 6006) no vessel of a grown bed is without flow (four capillaries of the nerve fibre bed cut by the saved edge are). The removal reads the whole built graph; what is saved did not change with the box in any of 146 comparisons, and the prototype's own check (cut 0.7 mm outside the saved edge) finds 0 pieces in all 74 default builds. Run with nearer cuts on twelve eyes it decides pieces of what is saved otherwise from a cut 0.5 mm outside the saved edge (one eye), 0.4 mm (three eyes), 0.3 mm (seven): the removal alone reaches 0.5 to 0.6 mm, the halo is 1.0 mm. | yes |
| A5 cost: 3 mm in at most 20 s and 1 GB, 6 mm in at most 60 s and 2 GB | Kept. 3 mm at the fovea 9.5 to 12.4 s (median 10.2; 15 fields) and 0.35 to 0.43 GB; 4 mm 12.6 to 15.0 s and up to 0.49 GB; 6 mm 19.4 to 26.0 s (14 fields) and 0.56 to 0.64 GB; flow=True adds 2 s. Load of the other jobs 3 to 4.5 throughout. | yes |
| Unseen eyes 6101 to 6104 (declared zones 0.236, 0.070, 0.354, 0.440 mm2) | All built. Zone of the graph over the declared outline 1.008, 1.018, 1.006, 1.005; deepest vessel inside the outline 0.4 to 1.9 um; ring one closed chain in 4 of 4; no vessel on no way, no blind end, no bare tip; same-bed crossings at one depth 7, 8, 6, 9. Superficial bed in its largest part 0.929, 0.942, 0.937, 0.933: all four under the 0.95 asked. | yes |
| C3 no lumen, place or vessel from a flow solve of one field | Kept. No solve runs in a build. Eyes 6001 and 6006 built with flow=True against the build without: 0 pieces, 0 lumens, 0 labels differ in field and margin, the arrays of radius and of both ends are identical; flow and speed are written for every piece and a pressure for every junction (in eye 6001, 26,216 nodes of two segments along vessels carry none). | yes |
| No number of the generator leans on a test part | None found. The one script that opens tracings (measure/ringdir.py) names regions 1 to 30 one by one; work/look.py and work/probe_look.py open OCTAGON and AROMA (in no test); no script of the builder opens ROSE or OCTA-500. A leftover of round 1 in proto/ (rose_sheet.py, unchanged, called by nothing, not run in round 3) names the test folder of ROSE-1 and should not travel with the prototype. | yes |

## 3. The rules, with the numbers behind them

Every number here is from a field that I built with an unchanged copy of the prototype
(`build/combined/proto`), one process at a time, each in a fresh process under its own PYTHONHASHSEED, and
compared piece by piece with the round 2 judge's `same_tissue.py`. "Field proper" is the field without its
margin; "what is saved" is field and margin (0.4 mm); the halo (1.0 mm by default) is built and not saved.

**The same tissue in two fields** (`work/rules/same_*`, `shift_*`, `odd_*`, `box_*`, `far_*`; `work/rules3.json`).

| Comparison | Eyes | Pieces without the same piece, other lumens, other labels (both ways; field proper / what is saved) |
|---|---|---|
| 3 mm at the fovea in 6 mm at the fovea | 6001 to 6008, 6101 to 6104, 6201, 6202 | 0, 0, 0 / 0, 0, 0 in 14 of 14 |
| 3 mm at the fovea against 4 mm about (0.5, 0) | the same fourteen | 0, 0, 0 / 0, 0, 0 in 14 of 14 |
| 3 mm about (0.137, -0.291) in 6 mm at the fovea | the same fourteen | 0, 0, 0 / 0, 0, 0 in 14 of 14 |
| Nine fields of 1 mm, centres (-0.937, 0.041, 0.913) x (-0.889, 0.067, 0.951), against the 3 mm field | 6001, 6102, 6104 | 0, 0, 0 / 0, 0, 0 in 27 of 27 |
| 3 mm about (2.4, 0.3) in 4 mm about (2.7, 0): towards the nerve head, where the nerve fibre bed is thick | 6001, 6101 | 0, 0, 0 / 0, 0, 0 but for one piece of the nerve fibre bed of the larger field of eye 6001, 5 um inside the saved edge |
| 3 mm about (-4.24, 4.24) in 4 mm about (-4.0, 4.5): the specification's temporal field | 6001, 6101 | 0, 0, 0 / 0, 0, 0 |

The builder had the shifted comparison for fourteen eyes, the concentric one for one and the odd one for
three; the small fields and the fields away from the fovea are new. The small fields are there because of
the removal: the four edges of their built boxes fall on 36 other lines per eye, inside and round its 3 mm field, and a rule
that hangs on where the box ends would show there. It does not.

**Reach** (`work/rules/reach_*`, `work/reach/`, `work/q3_reach.out`, `work/q3_reach0.out`).

| Tissue built beyond what is saved | Eyes | Field proper | What is saved: grown beds and vessels between beds | What is saved: nerve fibre bed (round 1's) |
|---|---|---|---|---|
| 0.6 mm | 6001 to 6008, 6101 to 6104, 6201 | unchanged in 13 of 13 | pieces change in 5 eyes (6003: 24 / 44 both ways, 6007: 39 / 77, 6008: 0 / 6, 6102: 21 / 0, 6201: 12 / 9; deep bed and vessels between beds), lumens in 9 eyes (1 to 26, by up to 1.5 um), one label (6104); farthest 0.198 mm inside the saved edge (eye 6001): 0.80 mm | pieces change in 5 eyes (6003, 6007, 6101, 6103, 6201); farthest 0.327 mm inside (6101): 0.93 mm |
| 0.3 mm | 6001, 6101, 6102, 6104, 6201 | unchanged in 4; eye 6201: 17 pieces of the nerve fibre bed, up to 0.14 mm inside the field proper | 228 to 872 pieces and 149 to 308 lumens per eye; farthest 0.31 mm inside: 0.61 mm | farthest 0.54 mm inside (6201): 0.84 mm |
| none | 6001 to 6008, 6101 to 6104 | changed in every eye | pieces without a partner by distance from the edge of the built box, twelve eyes together, in steps of 0.1 mm: 67,345 / 34,807 / 15,550 / 5,925 / 1,626 / 258 / 32 / 0 beyond 0.7 mm; farthest 0.69 mm; lumens to 0.67 mm, labels to 0.45 mm | 9,675 / 4,510 / 1,720 / 626 / 266 / 100 / 55 / 25 / 0 beyond 0.8 mm; farthest 0.78 mm |

So the farthest change found is 0.80 mm from the edge of a built box for the grown beds and 0.93 mm for the
nerve fibre bed, with 1.0 mm built. Most of the far changes lie at the nasal edge of the field, towards the nerve
head (eyes 6003, 6101, 6102, and the nerve fibre bed of 6201), and they are longer in the builds with a halo of 0.6 mm (edge of the
box 2.5 mm from the fovea) than in those with none (1.9 mm): how far a rule reaches depends on what lies at
the edge, not only on the distance. No drawn piece changes in any build. The prototype states no bound
("the strict bound of the growth rules is far above what is built"), as sprouts did not; what stands is the
measurement and the comparisons above, in which the default build was right in what it saves every time.

**The removal of vessels on no way** (`wire.prune_dead`; `work/prune_reach.json`, `work/removal_share.json`). It
takes blind ends and every vessel between junctions that is not in the biconnected part that ties all
arterial places to all venous places, on the whole built graph; the nerve fibre bed is part of the graph
and is never taken out. An end at the edge of the built box is a blind end like any other, so near that
edge the rule decides what a larger box would not. The prototype's own check runs the rule again on the built
graph cut 0.3 mm smaller (0.7 mm outside the saved edge) and counts the pieces of what is saved that are
then decided otherwise: 0 in all 74 default builds of mine. The check cuts a graph; it does not grow the beds
again in the smaller box, so it is weaker than a comparison of two builds, and the comparisons above are
builds. To see how much room the rule has I ran the same check with nearer cuts on the default 3 mm field
of twelve eyes:

| Cut outside the saved edge (mm) | 0.7 | 0.6 | 0.5 | 0.4 | 0.3 | 0.2 | 0.1 | 0.05 |
|---|---|---|---|---|---|---|---|---|
| Eyes of twelve in which a piece of what is saved is decided otherwise | 0 | 0 | 1 | 3 | 7 | 12 | 12 | 12 |
| Pieces decided otherwise, least to most over the eyes | 0 | 0 | 0 to 10 | 0 to 26 | 0 to 55 | 18 to 147 | 287 to 619 | 1,251 to 1,696 |

By itself the removal reaches 0.5 to 0.6 mm in the worst of twelve eyes (6102, the smallest zone), half of
what is built. What it takes out: 1.07 % of the length that is not drawn in what is saved (0.53 to 1.63 % in
twelve 3 mm fields), 1.9 to 4.2 % of the built box (the halo holds what the box itself cut off), 4.2 to 7.1 %
in the temporal field; about half of it is intermediate bed; the widest part taken out that touches what is
saved is 0.18 to 0.63 mm across in 32 default fields. The specification's H3 allows 0.5 % for small parts and
parts without a way together. In the files no tip of a drawn vessel is bare (my count on three networks);
the description's "tips left bare" (0 to 28 per build) are in the halo.

**Joined to both sides, by the solve** (`work/flow/combined_*_dead_against_flow.out`, `code/r3still.py`). In
eye 6001 four vessels between junctions in the field proper carry no blood in the judge's solve, 4.3 mm
together. All four are capillaries of the nerve fibre bed, 0.9 to 1.3 mm long, that run out of what is saved;
the solve lets nothing through a cut. In eye 6006 none. No vessel of a grown bed is without flow.

**What shaped the generator** (design.md sections 4 and 5, log.md, and every script under `combined/` that
names a data set). The tracings are opened by one script, `measure/ringdir.py`, through a tuple that names
regions 1 to 30 one by one; `measure/sheet_lines.py` shows regions 1 and 2; `work/scan_rim.py` set the pull
along the edge of the zone with it on eye 6001. `work/look.py` and `work/probe_look.py` open OCTAGON and the
training folders of AROMA, which are in no test. No script of the builder opens ROSE or OCTA-500; nothing
was written under `octa/restricted/_sheets/` after 09:33. The numbers from the training folder of ROSE-1 in
the coordinator's note of 13:45 shaped the variant with longer strands only, which is not delivered. Round
2's reservation about sprouts (the pull to the fovea and the band along the zone were first set with test
regions in view) no longer applies: both were set again on regions 1 to 30. One thing to clear away: the copy
of sprouts brought round 1's `proto/rose_sheet.py` with it, which reads the TEST folder of ROSE-1; it is
unchanged, called by nothing and was not run.


## 4. The table

How to read it. Rows 1 to 85 are the rows of the round 2 table, made by its `collect.py` (unchanged) from
the measurements; the cells of sprouts, lobules and fitted are those of the round 2 report (round 1's units is
in `report.json`; this table leaves it out for width). A cell is the mean ± SD over the eight eyes
6001 to 6008 (SD: spread between eyes) unless the row says otherwise; three numbers with slashes are
superficial / intermediate / deep bed. Rows 86 to 99 are new in round 3 (section G); rows 100 to 106 give
the flow of combined over eight eyes (section H; the round 2 designs were solved for eye 6001 only). The last column is my
reading of where combined stands against the target of the row: "inside the target", "near" (outside by less
than the spread between eyes, or inside on the mean and outside in single eyes, or one of several numbers
outside), "outside", or "no target" where the row has no number to hold against; a few words say why. It
replaces round 2's column "nearest". No count or sum of these readings is made and none should be: the rows
are not of one weight, and several are of one construction that every design shares (the outline of the
zone, the drawn vessels, the plan of the units and the nerve fibre bed are units' in every design).


### A. The beds: length, lumen, loops

| # | Quantity | Target or real value (source) | combined | sprouts | lobules | fitted | combined against the target |
|---|---|---|---|---|---|---|---|
| 1 | Capillary length per area at 2 mm nasal, superficial / intermediate / deep (mm/mm2; window of 1 x 1 mm at (2, 0); vessels not drawn with a lumen under 10 um, by bed label): the 6 mm field of eye 6001 *(one eye; eye 6001 is a dense eye, its density trait is 1.16, so it is not held against the target of the mean)* | 26.9 / 23.6 / 21.7, ± 12 % each for the mean of eight eyes (Chan 2012, area fraction over 8.3 um: a derived anchor; spec A1) | 30.8 / 24.9 / 26.1; nerve fibre bed 32.5 | 31.4 / 26 / 25.2; nerve fibre bed 34.6 | 30.4 / 25.8 / 24.9; nerve fibre bed 34.4 | 33.6 / 25.9 / 25.9; nerve fibre bed 34.6 | no target: one dense eye, not held against the target of the mean |
| 2 | The same window in eight eyes (4 mm fields at (0.5, 0) built by the judge with the design's prototype), mean ± SD between eyes | 26.9 / 23.6 / 21.7 ± 12 % (as above); nerve fibre bed 21.0 | 27.6 ± 4.2 / 20.6 ± 4.9 / 22.4 ± 3.6; nerve fibre bed 24 ± 6.1 | 27.4 ± 4.5 / 24.2 ± 2.1 / 22.5 ± 3.6; nerve fibre bed 25.1 ± 6.6 | 26.8 ± 3.6 / 23.1 ± 2.2 / 21.9 ± 1.7; nerve fibre bed 25.8 ± 6.4 | 26.8 ± 5 / 23.8 ± 2.3 / 23.9 ± 3.9; nerve fibre bed 25.6 ± 6.4 | near: superficial and deep inside; intermediate 12.7 % under (12 % allowed), 12.6 and 15.1 in the two sparse eyes; nerve fibre bed 14 % over (round 1's bed) |
| 3 | The same by label of kind (kind 3) where it differs from the calibre rule, eight eyes | as above | 27.5 ± 4.1 / 18.8 ± 4.6 / 20.4 ± 3.2 | 26.9 ± 4.2 / 22.3 ± 1.9 / 20.7 ± 3.3 | 26.8 ± 3.6 / 21.8 ± 1.8 / 20.7 ± 1.1 | 27.5 ± 4.5 / 23.9 ± 2.1 / 24.8 ± 3.4 | outside: by label of kind the intermediate bed is 20 % under |
| 4 | Capillary length per area in the parafoveal ring 0.5 to 1.4 mm, superficial / intermediate / deep (3 mm fields, eight eyes) | no number of its own for the ring; Chan's values hold at 2 mm | 26.9 ± 2.9 / 24.4 ± 4.1 / 22.3 ± 2.7; all four beds 78.9 ± 9 | 28.7 ± 2.3 / 25.3 ± 1.9 / 22.1 ± 2.8; all four beds 81.6 ± 6.9 | 26 ± 2.2 / 23.1 ± 2.5 / 22.8 ± 2.6; all four beds 77.5 ± 6.8 | 26.1 ± 3.4 / 24.8 ± 2.2 / 22.5 ± 5; all four beds 78.9 ± 9.6 | no target |
| 5 | Capillary length per area against distance from the foveal centre: rings 300-400 / 400-500 / 500-600 / 600-800 / 800-1000 / 1000-1200 / 1200-1400 um (mm/mm2, mean of eight eyes), superficial; intermediate; deep | flat from about 400 um outside the margin of the zone (device density in 200 um rings from the margin: 0.78, 0.95, 1.00, 1.00, 0.99, 0.99, 0.97 of the plateau, Rosen 2019; no fall between 1 and 2 mm in any slab, Lavia 2020) | 24 / 29 / 31.4 / 29.3 / 26.6 / 25.7 / 25.7; 6.06 / 19.1 / 26.1 / 27.1 / 23.9 / 24.6 / 22.9; 2.87 / 11.8 / 19.4 / 22.5 / 22.4 / 22.5 / 22.6 | 20.4 / 27.2 / 30.6 / 30.1 / 29 / 28.8 / 27.2; 5.66 / 15.5 / 23.5 / 25.6 / 25.6 / 25.5 / 25; 2.3 / 10.5 / 18 / 22.4 / 22 / 22.6 / 22.4 | 17.6 / 23.8 / 28.7 / 27.6 / 25.8 / 25.2 / 25.4; 7.58 / 16.7 / 22.1 / 22.4 / 23.4 / 23.2 / 23.3; 5.38 / 14.5 / 21.5 / 23 / 23 / 23.2 / 22.6 | 25.7 / 30.1 / 30.5 / 27.2 / 26.1 / 25.6 / 24.9; 9.09 / 18.1 / 24.3 / 25.2 / 25.5 / 24.5 / 24.6; 4.66 / 13.6 / 18.5 / 22.1 / 22.8 / 22.4 / 23.4 | no target: no tolerance; the superficial bed has a hump at 500 to 600 um (31.4 against 25.7 at 1.0 to 1.4 mm), the intermediate one at 600 to 800 um |
| 6 | Spread between eight eyes of that length (SD over mean): superficial, intermediate, deep; the sum of the beds *(the eight eyes share their traits between designs, so this row compares how strongly a pattern follows the density trait)* | 0.10 in vivo (Pinhas 2014, 16 eyes); 0.19 to 0.24 per network and 0.16 for the sum are upper bounds (Chan 2012, one field per eye); device density 0.06 / 0.09 / 0.14 (Lavia 2019) | 0.11, 0.17, 0.12; 0.11 | 0.082, 0.075, 0.13; 0.084 | 0.085, 0.11, 0.12; 0.087 | 0.13, 0.09, 0.22; 0.12 | inside the target: under the upper bounds; the intermediate bed follows the density of the eye twice as strongly as in sprouts |
| 7 | Variation of length per area over tiles of 0.3 mm inside one field (SD over mean; tiles farther than 0.55 mm from the centre): superficial / intermediate / deep capillaries; the three beds together; a superficial slab (beds 0, 1 and drawn vessels) | no anatomical number in the verified tables (a tracing or a device shows what survives; the designers' 0.07 and 0.09 are of tracings by their own codes) | 0.32 ± 0.042 / 0.31 ± 0.052 / 0.14 ± 0.034; 0.17 ± 0.015; 0.26 ± 0.019 | 0.24 ± 0.026 / 0.097 ± 0.016 / 0.15 ± 0.033; 0.1 ± 0.011; 0.21 ± 0.01 | 0.21 ± 0.033 / 0.17 ± 0.027 / 0.16 ± 0.034; 0.11 ± 0.016; 0.23 ± 0.011 | 0.31 ± 0.037 / 0.096 ± 0.014 / 0.26 ± 0.069; 0.14 ± 0.022; 0.24 ± 0.021 | no target: the intermediate bed is three times as uneven over tiles of 0.3 mm as in sprouts (0.31 against 0.10) |
| 8 | Lumen of the capillaries, length-weighted mean; SD within the ring (um; superficial / intermediate / deep, eight eyes) | 6.5 ± 0.4; SD 0.9 ± 0.3 (spec A5); 6.9 ± 0.9 in fixed tissue (An 2020); 4.3 to 7.3 in vivo by instrument | 6.48 ± 0.32 / 6.71 ± 0.32 / 6.74 ± 0.29; SD 0.95 / 1.1 / 1.2 | 6.53 ± 0.32 / 6.71 ± 0.3 / 6.71 ± 0.31; SD 0.98 / 1.1 / 1.1 | 6.79 ± 0.36 / 6.94 ± 0.33 / 6.92 ± 0.34; SD 0.87 / 1 / 0.99 | 7.19 ± 0.23 / 6.92 ± 0.32 / 7 ± 0.22; SD 1.2 / 1 / 1.1 | inside the target: SD of the deep bed at the upper edge |
| 9 | Lumen along one vessel between junctions: share of vessels with one lumen throughout; SD within a vessel over SD between vessels (um) | a living capillary varies along its course (no number in the tables) | 0.26 ± 0.02; 0.64 / 0.88 | 0.17 ± 0.014; 0.63 / 0.88 | 0.95 ± 0.0049; 0.26 / 0.93 | 0.82 ± 0.014; 0.67 / 1 | no target |
| 10 | What lies between capillary and drawn twig in calibre: share of the length that is not drawn with a lumen of 8 to 10 / 10 to 12 / 12 to 15 / 15 to 20 um; thinnest drawn vessels in the ring (mm/mm2 of 10 to 12 / 12 to 15 um) | a1 8.4 ± 0.8, a2 10.9 ± 1.6, v1 9.8 ± 0.9, v2 12.1 ± 1.4 um (An 2020): two orders between capillary and the third-order vessels of 18 um | 0.11 / 0.028 / 0.0082 / 0.012; 1.9 / 1.6 | 0.11 / 0.027 / 0.0086 / 0.012; 1.9 / 1.6 | 0.13 / 0.024 / 0.0091 / 0.0088; 1.9 / 1.6 | 0.17 / 0.063 / 0.012 / 0.011; 1.9 / 1.6 | no target |
| 11 | Loop area wall to wall at 2 mm nasal, mean (um2; superficial with the drawn vessels (in brackets the bed's own vessels alone) / intermediate / deep; padded raster, so that no loop is lost at the edge of the window; eight eyes) | 3,954 / 5,424 / 6,867 ± 25 % (Chan 2012: enclosed loops chosen by eye, 6 to 9 per specimen; spec A3) | 3,183 ± 546 (4,024 ± 514) / 5,557 ± 1,625 / 8,895 ± 2,198 | 3,559 ± 797 (3,211 ± 618) / 8,001 ± 1,668 / 9,868 ± 3,105 | 3,721 ± 649 (4,759 ± 882) / 8,313 ± 1,398 / 8,462 ± 1,372 | 2,570 ± 562 (1,856 ± 458) / 7,352 ± 1,559 / 5,995 ± 1,756 | near: superficial and intermediate inside; deep 30 % over (25 % allowed) |
| 12 | The same by round 1's rule, which the designers calibrated on (the window alone rasterised, so loops cut by its edge are lost; each bed's own vessels): superficial (in brackets with the drawn vessels) / intermediate / deep | as above | 3,665 ± 501 (2,684 ± 394) / 3,927 ± 410 / 7,009 ± 935 | 2,846 ± 469 (2,888 ± 315) / 6,584 ± 1,260 / 7,677 ± 1,430 | 4,088 ± 607 (3,103 ± 384) / 7,007 ± 1,396 / 7,275 ± 1,320 | 1,739 ± 329 (2,306 ± 483) / 7,184 ± 1,568 / 5,618 ± 1,676 | near: by round 1's rule the intermediate loop is 28 % under |
| 13 | Slivers: enclosed loops under 100 um2 between centrelines per mm2 (a loop that no lumen leaves open), superficial with the drawn vessels / intermediate / deep | 0 (a mesh smaller than a capillary's own width is two vessels in one place) | 71.1 ± 21 / 92.6 ± 36 / 9.88 ± 4.6 | 35.2 ± 20 / 8.25 ± 1.7 / 11.5 ± 7.5 | 164 ± 38 / 65.2 ± 23 / 40.5 ± 11 | 31.1 ± 17 / 44.1 ± 9.3 / 10.4 ± 5.2 | outside: for the intermediate bed these are its two planes and the steep capillaries between them seen in projection, not two vessels in one place; superficial with the drawn vessels 71 against 35 in sprouts (the bed now passes under drawn vessels; the cause was not looked at) |
| 14 | Loop area wall to wall, median (um2; same loops) | not given by the source | 1,904 ± 302 / 1,758 ± 395 / 4,272 ± 602 | 2,131 ± 365 / 5,130 ± 927 / 5,162 ± 974 | 2,216 ± 525 / 4,988 ± 934 / 6,141 ± 1,220 | 1,754 ± 371 / 6,803 ± 1,532 / 4,650 ± 1,765 | no target |
| 15 | Shape of the loops between centrelines: length over width, median; share longer than twice their width (bed's own vessels; superficial / intermediate / deep; eight eyes at 2 mm nasal) | no anatomical number in the verified tables; Chan's pictures show loops of mixed shape; (designers' tracing numbers: 1.99 to 2.17 and 0.46, by their own codes on what a device showed) | 2.37 ± 0.15 / 1.89 ± 0.16 / 2.07 ± 0.14; 0.64 / 0.46 / 0.53 | 2.21 ± 0.13 / 1.94 ± 0.074 / 2.45 ± 0.15; 0.6 / 0.47 / 0.7 | 2.01 ± 0.091 / 1.87 ± 0.11 / 2.07 ± 0.14; 0.51 / 0.44 / 0.52 | 1.88 ± 0.13 / 1.53 ± 0.047 / 2.27 ± 0.16; 0.43 / 0.17 / 0.63 | no target |
| 16 | How closed a bed is: share of the window at 2 mm nasal inside enclosed loops, padded raster, no correction (superficial with the drawn vessels / superficial alone / intermediate / deep; eight eyes) | 1 (the source shows and measures closed loops; spec A4 asks at least 0.85 of round 1's number below) | 0.89 ± 0.14 / 0.64 ± 0.11 / 0.62 ± 0.28 / 0.9 ± 0.073 | 0.88 ± 0.13 / 0.55 ± 0.13 / 0.96 ± 0.039 / 0.94 ± 0.061 | 0.94 ± 0.086 / 0.71 ± 0.095 / 0.99 ± 0.0099 / 0.96 ± 0.1 | 0.93 ± 0.087 / 0.37 ± 0.13 / 1 ± 7.1e-06 / 0.99 ± 0.013 | near: superficial with the drawn vessels and deep about 0.9; the intermediate bed 0.62 (0.23 to 0.94 by eye), which round 3 asked to be the least closed |
| 17 | Round 1's 'closedness' (window alone, share over 1 - 2 w): superficial with the drawn vessels / intermediate / deep | at least 0.85 (spec A4) | 0.72 ± 0.13 / 0.44 ± 0.19 / 0.73 ± 0.13 | 0.67 ± 0.14 / 0.79 ± 0.12 / 0.74 ± 0.13 | 0.77 ± 0.11 / 0.85 ± 0.071 / 0.81 ± 0.087 | 0.8 ± 0.088 / 0.94 ± 0.031 / 0.9 ± 0.044 | outside: all three beds under 0.85, as in sprouts; the intermediate bed 0.44 |

### B. The course of a capillary, junctions, directions (parafoveal ring 0.5 to 1.4 mm, eight eyes)

| # | Quantity | Target or real value (source) | combined | sprouts | lobules | fitted | combined against the target |
|---|---|---|---|---|---|---|---|
| 18 | Capillary between two junctions: length, mean (median), um; superficial / intermediate / deep | between 40 um (every projected loop closed by junctions) and 230 ± 128 um (Neriyanuri 2023: 46 segments chosen for tracking, an upper guide) | 67.2 ± 4.2 (56.9) / 56.2 ± 5.5 (36.5) / 73.4 ± 4.7 (60.7) | 65.6 ± 4.6 (56.7) / 66.4 ± 4.5 (56.2) / 75 ± 4.2 (61.9) | 56.7 ± 3.1 (52) / 67.2 ± 5.6 (61) / 71 ± 5.8 (65.5) | 46.8 ± 3.2 (37.2) / 60.1 ± 6.3 (53.7) / 65.3 ± 12 (52.6) | inside the target: means inside; the median of the intermediate bed is 36.5 um (pairs of junctions at the steep capillaries) |
| 19 | How far it bends: length over chord in space, mean per vessel (round 1's number); farthest point from the chord over the chord, median | at least 1.10 (spec A7); 1.31 ± 0.40 on chosen segments (Neriyanuri 2023) | 1.17 ± 0.018 / 1.13 ± 0.029 / 1.12 ± 0.021; 0.094 / 0.082 / 0.11 | 1.19 ± 0.01 / 1.09 ± 0.0063 / 1.09 ± 0.012; 0.12 / 0.099 / 0.096 | 1.09 ± 0.0057 / 1.11 ± 0.0087 / 1.07 ± 0.0041; 0.092 / 0.11 / 0.095 | 1.07 ± 0.0069 / 1.1 ± 0.018 / 1.04 ± 0.0088; 0.053 / 0.11 / 0.066 | inside the target |
| 20 | The vessel the eye follows: vessels joined where they run straight on through a junction (150 degrees or more). Length of the through vessel that a random place lies on, mean (um); share of the bed's length in through vessels longer than 200 um; their length over chord, median | no number; real slabs are described as long smooth rows (superficial) and stems with ribs (deep) | 190 ± 14; 0.37; 1.22 / 252 ± 30; 0.51; 1.23 / 243 ± 24; 0.51; 1.11 | 181 ± 12; 0.34; 1.26 / 225 ± 18; 0.47; 1.12 / 263 ± 20; 0.56; 1.09 | 228 ± 15; 0.52; 1.14 / 276 ± 24; 0.56; 1.13 / 329 ± 15; 0.65; 1.1 | 99.5 ± 8.3; 0.054; 1.09 / 162 ± 16; 0.25; 1.1 / 172 ± 23; 0.3; 1.04 | no target: superficial 190 um: sprouts' 181 within the spread, not lobules' 228 |
| 21 | Junctions of four or more vessels, share of all junctions off the drawn vessels; by bed superficial / intermediate / deep; where labels meet | at most 0.10 (spec A6; capillary junctions are three-way in the sources) | 0.049 ± 0.0051; 0 / 0.035 / 0.015; 0.29 | 0.037 ± 0.0041; 0 / 0 / 0.023; 0.23 | 0.02 ± 0.002; 0.00098 / 8.7e-05 / 0.00019; 0.16 | 0.11 ± 0.0068; 0.014 / 0 / 0.031; 0.53 | inside the target |
| 22 | The same at 2 mm nasal (window of 1 mm, eight eyes): share of junctions with four or more vessels; capillary between junctions, mean length (um) and length over chord, superficial / intermediate / deep | at most 0.10; 40 to 230 um; at least 1.10 (spec A6, A7) | 0.055 ± 0.011; 58.3 / 60 / 73.9; 1.12 / 1.14 / 1.13 | 0.041 ± 0.0053; 55.7 / 68.2 / 77; 1.14 / 1.09 / 1.08 | 0.013 ± 0.0041; 48.1 / 66.2 / 73; 1.08 / 1.09 / 1.07 | 0.11 ± 0.018; 42.2 / 63.1 / 60.2; 1.05 / 1.1 / 1.03 | inside the target |
| 23 | Junctions per mm2 of the ring (all beds together; superficial / intermediate / deep) | not measured | 850 ± 140; 261 / 301 / 193 | 819 ± 102; 290 / 232 / 183 | 807 ± 112; 295 / 210 / 208 | 989 ± 179; 364 / 224 / 222 | no target |
| 24 | Angles at junctions of three: share with two branches straight on (150 degrees or more) / share like a Y (no angle above 150, none below 60) / smallest angle, median (degrees); all beds | no anatomical number (branching of arterioles of 20 to 100 um: 78 ± 18 degrees, Luo 2017); a honeycomb has 0 / 1 / 120 | 0.79 ± 0.012 / 0.13 ± 0.007 / 65.4 ± 0.68 | 0.79 ± 0.011 / 0.15 ± 0.0061 / 68.8 ± 0.47 | 0.89 ± 0.0075 / 0.055 ± 0.0054 / 58.3 ± 0.68 | 0.56 ± 0.021 / 0.41 ± 0.025 / 84.2 ± 1.4 | no target |
| 25 | Angle at which a vessel leaves a drawn artery under 15 um / a drawn vein under 15 um (to the axis, median, degrees); such vessels per mm2 (arteries / veins, all calibres) | side branches leave at about 78 degrees in larger vessels (Luo 2017); no number for capillaries | 66.1 ± 1.3 / 65.9 ± 1.8; 63.9 / 60.5 | 66.5 ± 1.2 / 65.3 ± 2.5; 59.1 / 64.7 | 56.4 ± 3.2 / 61.6 ± 1.5; 33.7 / 42.7 | 74 ± 2.4 / 76.8 ± 1.1; 62.8 / 91.7 | no target |
| 26 | Direction to the radius from the foveal centre (cos^2, 0.5 without order) in the ring 0.5 to 1.4 mm: superficial / intermediate / deep | no number for the bed; Henle's fibres and the arcades give real beds a weak radial order near the fovea | 0.48 ± 0.0067 / 0.47 ± 0.0032 / 0.48 ± 0.0096 | 0.55 ± 0.012 / 0.46 ± 0.0058 / 0.48 ± 0.018 | 0.51 ± 0.0051 / 0.5 ± 0.005 / 0.49 ± 0.011 | 0.48 ± 0.0056 / 0.5 ± 0.0031 / 0.5 ± 0.014 | no target: sprouts' radial order of the superficial bed (0.55) is gone |
| 27 | Direction of the superficial capillaries to the radius 30 to 300 um outside the edge of the zone (cos^2) | below 0.5: thin vessels run round the zone there (on the tracings of regions 1 to 30 the sprouts designer measured 0.30 and the fitted designer 0.39 to 0.46 in four bands, each with his own code on drawings; not repeated by the judge) | 0.47 ± 0.024 | 0.58 ± 0.024 | 0.51 ± 0.018 | 0.48 ± 0.021 | near: below 0.5 as asked, above what the designers read from tracings (0.30; 0.39 to 0.46) |
| 28 | Direction to the way from the nearest drawn artery to the nearest drawn vein (cos^2; pieces that lie between such a pair, both within 0.3 mm): superficial / intermediate / deep; superficial where the pair is 60 to 250 um apart | above 0.5 in the superficial bed (capillaries run from arteriole to venule: Balaratnasingam 2018, An 2020; no number); the deeper beds are not ordered by the superficial vessels | 0.66 ± 0.0042 / 0.55 ± 0.0035 / 0.51 ± 0.011; 0.67 ± 0.0054 | 0.63 ± 0.0066 / 0.56 ± 0.0053 / 0.51 ± 0.008; 0.63 ± 0.0074 | 0.5 ± 0.0091 / 0.51 ± 0.0043 / 0.51 ± 0.0057; 0.5 ± 0.011 | 0.5 ± 0.0057 / 0.5 ± 0.0064 / 0.51 ± 0.0053; 0.5 ± 0.0055 | inside the target: sprouts' direction kept |
| 29 | Superficial capillaries beside drawn arteries of 15 um and more: cos^2 to the axis of the artery within 30 um of the wall / 30 to 60 um / 60 to 120 um | 0.5 without order; above 0.5: a capillary runs along the artery (a 'tram line'), below: it stands across | 0.51 ± 0.024 / 0.54 ± 0.022 / 0.49 ± 0.015 | 0.63 ± 0.025 / 0.55 ± 0.023 / 0.5 ± 0.014 | 0.63 ± 0.15 / 0.73 ± 0.026 / 0.48 ± 0.012 | 0.74 ± 0.08 / 0.6 ± 0.039 / 0.48 ± 0.01 | no target: no capillary along the artery any more (sprouts 0.63 within 30 um) |
| 30 | Rows: neighbours side by side 20 to 60 um apart, mean cos 2 (difference of directions) (1 parallel rows, 0 none): superficial / intermediate / deep | positive in the superficial bed ('parallel rows of capillaries between an arteriole and a venule'); no number | 0.092 ± 0.015 / -0.045 ± 0.0056 / 0.021 ± 0.015 | 0.087 ± 0.0099 / -0.018 ± 0.014 / 0.08 ± 0.024 | -0.0043 ± 0.02 / -0.068 ± 0.022 / -0.011 ± 0.044 | 0.092 ± 0.019 / -0.2 ± 0.037 / 0.11 ± 0.028 | inside the target: weakly positive, as sprouts |
| 31 | Alignment in blocks of 300 um (0 none, 1 one direction), and its floor when whole vessels are turned at random: superficial / intermediate / deep | no anatomical number | 0.19 (floor 0.12) / 0.14 (floor 0.12) / 0.18 (floor 0.13) | 0.17 (floor 0.1) / 0.17 (floor 0.12) / 0.23 (floor 0.14) | 0.16 (floor 0.12) / 0.11 (floor 0.12) / 0.17 (floor 0.14) | 0.24 (floor 0.11) / 0.096 (floor 0.12) / 0.22 (floor 0.15) | no target |

### C. The avascular zone and its ring (3 mm fields, eight eyes)

| # | Quantity | Target or real value (source) | combined | sprouts | lobules | fitted | combined against the target |
|---|---|---|---|---|---|---|---|
| 32 | Area, all vessels projected (mm2) | 0.278 ± 0.101 (Linderman 2018, 350 eyes); eight eyes cannot test a distribution, and the outline is units' in every design | 0.282 ± 0.086 | 0.293 ± 0.099 | 0.316 ± 0.091 | 0.288 ± 0.09 | inside the target: units' outline, as in every design |
| 33 | Zone of the graph over the outline that the network declares (area ratio) | 1 (the declared outline is the label of the zone) | 1.01 ± 0.0018 | 1.04 ± 0.063 | 1.14 ± 0.058 | 0.992 ± 0.0069 | inside the target |
| 34 | Acircularity of the outline followed at 10 um (and at 2 um); axis ratio | 1.13 to 1.19, tolerance 1.10 to 1.22; 1.19 ± 0.12, tolerance 1.12 to 1.24 (Linderman 2018; spec D2) | 1.1 ± 0.022 (1.11 ± 0.028); 1.19 ± 0.085 | 1.13 ± 0.042 (1.19 ± 0.051); 1.2 ± 0.1 | 1.12 ± 0.043 (1.17 ± 0.061); 1.18 ± 0.084 | 1.09 ± 0.022 (1.14 ± 0.024); 1.2 ± 0.091 | near: acircularity 1.097 at 10 um, 5 of 8 eyes under the tolerance of 1.10: the ring is the smooth outline itself |
| 35 | Deepest point of a vessel inside the declared outline (um); vessel length more than 3 um inside (mm) | 0; at most 3 um (spec D3) | 0.964 ± 0.62; 0 ± 0 | 11.1 ± 6.4; 0.48 ± 0.18 | 0.0901 ± 0.25; 0 ± 0 | 15.6 ± 17; 0.048 ± 0.054 | inside the target |
| 36 | Largest circle that fits the zone of each bed label, superficial / intermediate / deep (um) | 515 / 522 / 740 ± 120 (Bonnin 2024, 10 eyes, SD 184 to 240; spec D5: weigh lightly) | 497 ± 81 / 657 ± 84 / 726 ± 69 | 504 ± 80 / 680 ± 84 / 754 ± 108 | 527 ± 83 / 625 ± 72 / 647 ± 81 | 502 ± 71 / 671 ± 123 / 688 ± 107 | near: intermediate 657 against 522 +- 120 (weigh lightly) |
| 37 | Edge of the zones of the deeper beds: acircularity at 10 um of the zone of the intermediate / of the deep label | no number; real deeper slabs thin out towards the fovea without a drawn edge | 1.47 ± 0.1 / 1.56 ± 0.16 | 1.5 ± 0.18 / 1.53 ± 0.14 | 1.69 ± 0.2 / 1.34 ± 0.082 | 1.19 ± 0.045 / 1.36 ± 0.15 | no target |
| 38 | Is the ring closed by junctions? Eyes in which the vessels of the superficial slab that touch the zone (within 4 um) are one connected chain round it; the same for the vessels within 30 um; within 60 um | every eye (spec D6: the terminal ring is one closed chain of capillaries) | 8 of 8; 8 of 8; 8 of 8 | 8 of 8; 8 of 8; 8 of 8 | 4 of 8; 8 of 8; 8 of 8 | 8 of 8; 8 of 8; 8 of 8 | inside the target |
| 39 | The outline of the projection of all vessels: share of its length that is superficial bed; that is a vessel of a deeper bed or between beds | one layer of capillaries at the edge (Chui 2014) | 1 ± 0; 0 | 0.98 ± 0.028; 0.022 | 0.91 ± 0.065; 0.087 | 0.96 ± 0.032; 0.035 | inside the target |
| 40 | The ring in numbers: its sides (vessels between junctions on it): count; length mean (um); longest (um); sides longer than 100 um | 'a polygon of a few longer segments with gaps and stubs' (what the raters of round 1 saw in real pictures; no count) | 26.6 ± 5.5; 79.7 ± 9.7; 281 ± 81; 7 ± 1.7 | 25.1 ± 8.1; 98.8 ± 14; 290 ± 87; 9.9 ± 3.8 | 36.6 ± 11; 67.1 ± 9.4; 249 ± 64; 7.1 ± 1.7 | 23.8 ± 3.7; 91.4 ± 5.8; 175 ± 43; 8.1 ± 2.6 | no target |
| 41 | Vessels that leave the ring outward (spokes) per mm of ring; free ends within 150 um of the edge; lumen of the ring: mean, SD over its sides (um) | about 2.9 arterioles feed the ring (Yu 2010); real rings show stubs (free ends in a picture); no count | 10.4 ± 0.69; 0 ± 0; 6.43, 0.43 | 8.27 ± 1.3; 0 ± 0; 6.49, 0.61 | 9.47 ± 1.9; 0.38 ± 0.52; 6.69, 0.73 | 7.6 ± 1.3; 0.12 ± 0.35; 6.76, 0.9 | no target: the most even ring of all designs (SD of the lumen over its sides 0.43 um) |
| 42 | The outline as a polygon (8 um tolerance): corners; corners that turn more than 30 degrees; longest side (um) | no count in the sources | 24.1 ± 5.1; 13.5 ± 4.6; 202 ± 65 | 29 ± 8.9; 16.1 ± 6.7; 165 ± 32 | 28.8 ± 3.9; 17.1 ± 3.4; 160 ± 34 | 22.9 ± 4.5; 12.4 ± 3.4; 206 ± 88 | no target |
| 43 | Behind the ring: direction of the superficial capillaries to the radius (cos^2) 10 to 30 / 30 to 60 / 60 to 100 / 100 to 150 um outside the edge | about 0.4 by the designers' measurements of tracings (0.40 and 0.41 within 60 um of the border; their codes); a second ring concentric with the first (named by the raters of round 1 as a tell) shows as a band well below that, spokes standing on the ring as a band above 0.5 | 0.65 / 0.52 / 0.43 / 0.42 | 0.32 / 0.36 / 0.38 / 0.48 | 0.57 / 0.66 / 0.57 / 0.48 | 0.66 / 0.38 / 0.47 / 0.5 | outside: 0.65 and 0.52 in the first 60 um: vessels stand on the ring like spokes (lobules' fault; the task names it); 0.43 and 0.42 beyond |
| 44 | Loops that touch the ring: per mm of ring; median area (um2); share with the long axis along the ring | no number | 11.6 ± 1.5; 5,326 ± 561; 0.37 ± 0.15 | 7.73 ± 1.9; 5,289 ± 1,433; 0.75 ± 0.18 | 9.25 ± 1.1; 9,539 ± 2,381; 0.4 ± 0.18 | 10.3 ± 0.41; 4,415 ± 423; 0.65 ± 0.13 | no target |
| 45 | Density just outside: superficial capillary length in the band of 45 um outside the outline of the zone (mm/mm2) | 30.3 to 34.0 (Tam 2010, one layer); tolerance 28 to 37 (spec B1) | 38.3 ± 2.2 (all beds 41.1 ± 2.7) | 35.6 ± 2.2 (all beds 39.7 ± 3) | 36.8 ± 2.3 (all beds 50.9 ± 8.6) | 38.2 ± 2.6 (all beds 44.1 ± 4.5) | near: 1.3 over the tolerance; 57 % of that length is the ring itself |
| 46 | Beds 1 and 2 together: first 200 um outside the outline over the plateau at 400 to 1000 um | 0.78 ± 0.08 (Rosen 2019; spec B2) | 0.88 ± 0.083 | 0.76 ± 0.038 | 0.83 ± 0.11 | 0.95 ± 0.11 | near: 0.02 over the tolerance, on the full side (sprouts 0.76) |
| 47 | Beds 1 and 2 together in the rings 300 to 400 and 400 to 800 um from the centre (mm/mm2) | 35; 46, ± 20 % (Pinhas 2014, one superficial focus; spec B3) | 30.1 ± 8; 55.1 ± 5.5 | 26 ± 8; 52.9 ± 4 | 25.2 ± 8; 48.5 ± 3.6 | 34.8 ± 14; 52.2 ± 5.6 | inside the target: the second number at the very top of its tolerance (55.1 of 55.2) |

### D. The deep bed, the intermediate bed against it, the capillary-free zone

| # | Quantity | Target or real value (source) | combined | sprouts | lobules | fitted | combined against the target |
|---|---|---|---|---|---|---|---|
| 48 | Collecting venules of the deep bed per mm2 of the ring 0.5 to 1.4 mm; their lumen (um) | 3.5 to 4.3, tolerance 3 to 5; 18.8 ± 4.0, tolerance 15 to 21 (An 2020, Cabral 2022; spec E4) | 4.33 ± 0.69; 19.1 ± 1 | 4.33 ± 0.69; 19.4 ± 0.96 | 4.37 ± 0.77; 18.1 ± 0.97 | 4.28 ± 0.81; 18.1 ± 0.94 | inside the target |
| 49 | Capillaries that converge on one: segments of the deep bed at its foot; vessels of the deep bed across a circle of 50 um / of 100 um about it | not measured in humans (the lobules designer counted six to ten capillaries reaching a centre in OCTAGON pictures; a rater's reading) | 3.71 ± 0.097; 6.69 ± 0.57 / 11 ± 0.77 | 2.08 ± 0.14; 5.92 ± 0.53 / 10.3 ± 1.1 | 2.79 ± 0.084; 6.61 ± 0.62 / 10.1 ± 1.1 | 3.34 ± 0.33; 5.11 ± 0.74 / 9.87 ± 1.9 | no target |
| 50 | Do capillaries run to the collecting venule? cos^2 of deep capillaries to the direction of the nearest foot, 15 to 50 / 50 to 100 / 100 to 150 / 150 to 250 um from it | above 0.5 (vortices: Xu 2019; no number); 1 would be a star | 0.66 ± 0.082 / 0.62 ± 0.019 / 0.6 ± 0.011 / 0.6 ± 0.0092 | 0.57 ± 0.019 / 0.59 ± 0.018 / 0.6 ± 0.008 / 0.61 ± 0.012 | 0.69 ± 0.036 / 0.65 ± 0.013 / 0.62 ± 0.01 / 0.62 ± 0.012 | 0.72 ± 0.025 / 0.59 ± 0.015 / 0.57 ± 0.014 / 0.54 ± 0.015 | inside the target: above 0.5; lobules' level at the foot only (B9 asked for lobules' 0.69 / 0.65 / 0.62 / 0.62) |
| 51 | The same for the capillaries of the intermediate bed (to the feet of the deep bed, en face), 15 to 150 um / beyond; and of the superficial bed, 15 to 150 um | not known; if the two deeper beds share their venules but not their order, a slab of both hides the fans | 0.51 ± 0.0083 / 0.5 ± 0.009; 0.51 ± 0.014 | 0.51 ± 0.0082 / 0.51 ± 0.0086; 0.51 ± 0.0094 | 0.52 ± 0.0068 / 0.51 ± 0.0069; 0.5 ± 0.012 | 0.51 ± 0.01 / 0.5 ± 0.0065; 0.5 ± 0.0048 | no target |
| 52 | Size of a lobule: distance from a collecting venule to the nearest other, mean ± SD between eyes (SD within an eye) (um); diameter of the circle whose area its gathered length stands for (um) | not measured in humans; 3.5 to 4.3 per mm2 mean about 0.5 mm between neighbours; pig 0.3 to 0.6 mm | 317 ± 40 (119); 577 ± 37 | 317 ± 40 (119); 577 ± 39 | 318 ± 39 (121); 575 ± 39 | 317 ± 39 (120); 591 ± 36 | no target |
| 53 | A fan or a mesh? Way along the vessels of the deep bed from a place to its venule over the straight distance, mean; longest way inside a lobule (um) | 1 for a fan of straight ribs; a honeycomb gives about 1.2 to 1.3 | 1.31 ± 0.015; 675 ± 50 | 1.4 ± 0.039; 679 ± 40 | 1.25 ± 0.014; 581 ± 44 | 1.29 ± 0.019; 599 ± 43 | no target |
| 54 | What feeds the deep bed: inlets per mm2 (per collecting venule); of these from the intermediate bed / by an arteriole between beds or a drawn artery / from the superficial bed; drawn arteries that touch the deep bed | only from the intermediate bed (An 2020, Cabral 2022, Bonnin 2024; spec E3: at most 1 % otherwise); no count of inlets | 40.8 ± 2.2 (9.7); 40.5 / 0.19 / 0.35; 0 | 44.2 ± 4.4 (10); 43.8 / 0.19 / 0.42; 0 | 18.5 ± 1.8 (4.3); 18.4 / 0.074 / 0; 0 | 59.8 ± 19 (14); 59.7 / 0.56 / 0; 0 | near: 1.3 % of the inlets do not come from the intermediate bed (1 % allowed; sprouts 1.4 %) |
| 55 | Where the inlets land: distance from an inlet to the nearest collecting venule, mean (um), beside the same distance for a random place of the bed | blood enters at the rim of a lobule and leaves at its centre (vortex; no number) | 242 ± 16 beside 211 ± 18 | 245 ± 18 beside 214 ± 17 | 270 ± 21 beside 213 ± 17 | 253 ± 25 beside 221 ± 17 | no target |
| 56 | Is the intermediate bed sparser? Its capillary length over that of the superficial bed / over that of the deep bed (ring) | 0.88 / 1.09 (Chan 2012: 23.6 against 26.9 and 21.7); device density 0.95 / 1.44 (Lavia 2019: 45.4 against 47.8 and 31.6 %) | 0.911 / 1.09 | 0.883 / 1.15 | 0.889 / 1.01 | 0.962 / 1.14 | inside the target |
| 57 | Is it drained by the same venules? Draining places of the intermediate bed per mm2; over the collecting venules of the deep bed; share of the deep bed's collecting venules with one within 60 um | 1.53 times as many venules drain the intermediate as the deep bed (An 2020: 181 against 118 of 518); 85 % (An 2020) to 97 % (Cabral 2022) of the venules that drain the deep bed drain the intermediate bed too | 6.7 ± 1; 1.56 ± 0.23; 0.87 ± 0.11 | 6.63 ± 1; 1.55 ± 0.23; 0.87 ± 0.11 | 6.52 ± 0.97; 1.51 ± 0.2; 0.86 ± 0.11 | 6.7 ± 1.1; 1.59 ± 0.24; 0.8 ± 0.11 | inside the target |
| 58 | Is it a plane? Mean inclination of its capillaries to the plane (degrees) and SD of their depth (um): superficial / intermediate / deep | the intermediate network is three-dimensional with oblique segments, the deep one planar (Chan 2012, description); no number | 22 and 15 / 17 and 19 / 4.2 and 15 | 21 and 15 / 9.3 and 15 / 4.2 and 15 | 16 and 14 / 7.3 and 15 / 3.7 and 16 | 21 and 16 / 7.4 and 15 / 4.2 and 15 | no target: the intermediate bed 17 degrees (sprouts 9), below the superficial sheet's 22 in this ring |
| 59 | Beside drawn arteries of 15 to 20 / 20 to 30 / 30 to 45 / 45 to 70 um: distance from the wall at which the superficial capillary length per area reaches half of its plateau (um; the eight 3 mm fields added) | about 30 to 50 a side (histology, Balaratnasingam 2018); not dependent on calibre; 'not as pronounced' beside arterioles | 10 / 35 / 30 / n/a (6 mm field of eye 6001: 15 / 35 / 45 / 45) | 10 / 20 / 20 / n/a (6 mm field of eye 6001: 15 / 20 / 20 / 20) | 25 / 30 / 25 / n/a (6 mm field of eye 6001: 20 / 25 / 25 / 30) | 20 / 30 / 25 / n/a (6 mm field of eye 6001: 20 / 25 / 25 / 25) | inside the target |
| 60 | The same arteries: width of the zone by the length that is missing below the plateau (um a side) | 36 to 39 (Tang 2021, by area), tolerance 25 to 45 for arteries of 20 to 70 um, spread between classes at most 8 um (spec I2) | 14.2 / 29.6 / 26 / n/a (6 mm field of eye 6001: 14.5 / 28.5 / 31.8 / 33) | 9.62 / 14.2 / 10.7 / n/a (6 mm field of eye 6001: 7.83 / 15.5 / 14.3 / 17.5) | 10.7 / 13.1 / 8.44 / n/a (6 mm field of eye 6001: 4 / 7.51 / 9.39 / 11.9) | 16.4 / 22.7 / 20.3 / n/a (6 mm field of eye 6001: 16.4 / 20.7 / 20.9 / 21.7) | inside the target: inside the tolerance of 25 to 45, below the published 36 to 39; 28.5 / 31.8 / 33 in the 6 mm field |
| 61 | The same arteries: superficial capillary length within 20 um of the wall over the plateau; under the lumen over the plateau | near 0; at most 0.10 for arteries of 20 to 70 um (spec I1); no capillary of the superficial bed crosses an artery in its plane | 0.48 / 0.048 / 0.057 / n/a (6 mm field of eye 6001: 0.46 / 0.05 / 0.04 / 0.017); under the lumen 0.36 / 0.0036 / 0.0072 / n/a | 0.41 / 0.18 / 0.15 / n/a (6 mm field of eye 6001: 0.36 / 0.12 / 0.09 / 0.14); under the lumen 0.1 / 0.022 / 0.037 / n/a | 0.14 / 0.005 / 0.012 / n/a (6 mm field of eye 6001: 0.2 / 0.0074 / 0.0098 / 0.0081); under the lumen 0.1 / 0.0029 / 0.0068 / n/a | 0.11 / 0.023 / 0 / n/a (6 mm field of eye 6001: 0.095 / 0.019 / 0.018 / 0); under the lumen 0.025 / 0.0086 / 0 / n/a | inside the target |
| 62 | Beside drawn arteries under 12 um / of 12 to 15 um (twigs): half-plateau distance (um); density within 20 um over plateau | 0: a twig that feeds the bed has no zone (spec I3, at most 5 um) | 0; 0.82 / 0; 0.76 | 5; 0.73 / 10; 0.59 | 0; 0.81 / 0; 0.95 | 20; 0.43 / 20; 0.36 | inside the target |
| 63 | Beside drawn veins of 15 to 20 / 20 to 30 / 30 to 45 um: half-plateau distance (um); density within 20 um of the wall over plateau | 0, at most 5 um (no zone beside veins under 45 um: Balaratnasingam 2018; spec I4) | 0; 0.87 / 0; 1 / 0; 0.82 | 5; 0.79 / 5; 0.88 / 5; 0.88 | 0; 0.9 / 0; 1 / 0; 1 | 30; 0.25 / 30; 0.26 / 25; 0.37 | inside the target |

### E. Wiring (3 mm fields, field proper; sums or means over the eight eyes)

| # | Quantity | Target or real value (source) | combined | sprouts | lobules | fitted | combined against the target |
|---|---|---|---|---|---|---|---|
| 64 | Blind ends of vessels that are not drawn (sum over eight eyes); islands (parts of the graph without a drawn vessel, certain) | 0; 0 | 0; 0 | 0; 1 | 0; 0 | 0; 0 | inside the target |
| 65 | Vessels on no way from a drawn artery to a drawn vein (a dead branch or a loop on one node: no blood whatever the pressures): number per eye; their length (mm per eye); share of the length that is not drawn; of these loops on one node (per eye) | 0 (every capillary joined to both sides) | 0 ± 0; 0 ± 0; 0; 0 | 35.6 ± 23; 3 ± 1.9; 0.0038; 6.2 | 1.62 ± 2.5; 0.16 ± 0.24; 0.00023; 0.5 | 0.5 ± 1.4; 0.034 ± 0.096; 4.1e-05; 0 | inside the target |
| 66 | Parts of the graph of vessels that are not drawn that touch only veins or only arteries, certain (per eye; mm in the field proper) | 0 | 0; 0 | 2.5; 0.2 | 0; 0 | 0; 0 | inside the target |
| 67 | Share of the superficial bed in its largest connected part (its own vessels alone) / intermediate / deep | at least 0.95 for the superficial bed in a 3 mm field at the fovea (spec H5) | 0.96 ± 0.019 / 0.97 ± 0.026 / 0.99 ± 0.0042 | 0.69 ± 0.15 / 1 ± 0.0012 / 1 ± 0.0017 | 0.96 ± 0.065 / 1 ± 0.0014 / 1 ± 0.00072 | 0.55 ± 0.068 / 1 ± 0.00031 / 1 ± 0.00082 | near: 0.956 on the eight eyes (two under 0.95); 0.935 on the four unseen eyes (all under) |
| 68 | Tips of drawn vessels with nothing at the tip (per eye); drawn vessel beyond its last junction (mm per eye; longest stub, um) | 0 (the end of a twig beyond its last capillary carries no blood) | 0 ± 0; 0 ± 0 (0) | 2.38 ± 1.4; 0.14 ± 0.1 (210) | 12.8 ± 2.8; 0.78 ± 0.18 (659) | 8 ± 2.8; 1 ± 0.4 (470) | inside the target |
| 69 | Two vessels of one bed that cross without a junction at one depth (lumens run through each other), per mm2: superficial / intermediate / deep; all three per eye | 0 (two capillaries of one plane that cross are joined) | 0.181 ± 0.19 / 0.153 ± 0.2 / 0.306 ± 0.17; 4.38 | 0.431 ± 0.15 / 0.289 ± 0.13 / 0.178 ± 0.061; 6.5 | 32.5 ± 5.9 / 34.6 ± 3.8 / 18.4 ± 3.3; 769 | 4.65 ± 1 / 25.3 ± 3.2 / 3.01 ± 1; 297 | inside the target: inside round 3's allowance of 10 per field on the mean (eye 6002 has 13; unseen eyes 7, 8, 6, 9) |
| 70 | Two lumens in one place along their course: length of vessel that is not drawn whose centre lies inside the lumen of another vessel of its bed, more than 20 um from a junction they share (mm per mm2: superficial / intermediate / deep); the same inside the lumen of a drawn vessel (mm per mm2); share of the length that is not drawn that lies inside any other lumen (of its bed, of another label or drawn) | 0 (spec H1 for drawn vessels) | 0.19 / 0.12 / 0.18; 0.49 ± 0.16; 0.029 | 0.2 / 0.086 / 0.14; 0.54 ± 0.19; 0.025 | 1.3 / 1.1 / 0.81; 0.53 ± 0.19; 0.06 | 0.76 / 0.19 / 0.55; 0.45 ± 0.15; 0.037 | outside: as every design (round 1's nerve fibre bed and the drawn trees have most of it) |
| 71 | The same as a share of the junctions of the three beds (a crossing without a node is a junction of four that the graph does not have) | 0 | 0.00067 | 0.0011 | 0.12 | 0.042 | near |
| 72 | Capillaries of the nerve fibre bed against those of the superficial bed: crossings en face per mm2; of these at one depth | the two lie in different layers where the nerve fibre layer is thick; in the macula they are one slab | 113 ± 49; 1.26 ± 0.77 | 131 ± 49; 1.89 ± 0.66 | 129 ± 52; 4.04 ± 1.6 | 125 ± 49; 2.94 ± 1.2 | no target |
| 73 | Vessels that are not drawn through the lumen of a drawn vessel (crossings at one depth per mm2); drawn arteries through drawn veins (crossings with lumens through each other, sum of eight eyes, of crossings) | 0 (spec H1); 0 (spec G4) | 15.9 ± 4.9; 6 of 623 | 17.2 ± 5.8; 6 of 623 | 17.3 ± 5.7; 6 of 623 | 16 ± 5.4; 6 of 623 | outside: inherited from units in every design |

### F. Flow, solved by the judge with the specification's solver and boundary conditions (3 mm field of eye 6001; ring 0.5 to 1.4 mm unless said)

| # | Quantity | Target or real value (source) | combined | sprouts | lobules | fitted | combined against the target |
|---|---|---|---|---|---|---|---|
| 74 | Could it be solved? Share of the length that is not drawn without a pressure; largest imbalance at a node over its throughput | 0; conserved | 0; 8.2e-10 | 0; 2.4e-09 | 0; 5e-10 | 0; 2e-09 | inside the target |
| 75 | Speed of red cells in capillaries, median (quartiles); mean (mm/s), three beds | 1.0 to 1.6 (cycle means 1.18 to 1.49 in five studies; spec F3) | 0.58 (0.25 to 1.2); 0.99 | 0.59 (0.25 to 1.2); 0.939 | 0.67 (0.27 to 1.4); 1.08 | 0.41 (0.17 to 0.86); 0.707 | near: eye 6001; eight eyes in section 5 |
| 76 | The same within 0.75 mm of the fovea: median; mean; flow per capillary (pL/s) | 1.18 to 1.49 mm/s; 19.9 pL/s ± 25 % (Ding 2026; spec F3) | 0.53; 0.883; 15.3 | 0.52; 0.823; 15.2 | 0.6; 0.995; 19.3 | 0.34; 0.572; 11.7 | near: speed under the range, flow per capillary inside |
| 77 | Spread: SD over mean of the speed per vessel, superficial / intermediate / deep | 0.50 ± 0.056 measured (Bedggood and Metha 2012); at most 0.90 / 0.90 / 0.95 (spec F4) | 1.4 / 1.1 / 0.97 | 1.3 / 1.1 / 0.9 | 1.4 / 1.1 / 1 | 1.3 / 1.1 / 1 | outside |
| 78 | Nearly at rest: share of the capillary length of a bed below a tenth of its mean speed, superficial / intermediate / deep; share of the length of the three beds with red cells below 0.1 mm/s | about 2 % of capillaries without red cells (Ding 2026, a lower bound); at most 6 % (spec F5) | 0.11 / 0.11 / 0.077; 0.11 | 0.13 / 0.088 / 0.094; 0.12 | 0.12 / 0.096 / 0.089; 0.11 | 0.094 / 0.085 / 0.074; 0.16 | outside |
| 79 | Speed in the deep bed over that in the two beds above | 0.7 ± 0.15 (Hwang 2023; spec F6) | 0.68 | 0.64 | 0.63 | 0.38 | inside the target |
| 80 | Pressure that the solve needs at the arterial roots (mmHg, weighted by inflow: mean; highest) beside the pressure of the arterial tree there; share of roots whose tree pressure lies below the solved one | order of 5 to 15 mmHg from arteriole to venule; no measurement in man (spec F7: reported) | 64; 235 beside 46.1; 0.64 | 58.4; 206 beside 46; 0.63 | 62.8; 333 beside 45.8; 0.58 | 46.2; 245 beside 46.2; 0.26 | no target: reported: 64 mmHg needed where the tree has 46 (sprouts 58) |
| 81 | Venous roots that give blood to the beds (share); arterial / venous roots per mm2 of what is saved | at most 1 % (spec F8) | 0.032; 40.2 / 38.7 | 0.054; 35.9 / 40.9 | 0.049; 29.8 / 46.8 | 0.13; 40.2 / 83.4 | outside |
| 82 | Does the answer hang on the judge's reading of the roots? Case B (roots of one thin arterial part share one pressure): median; mean; SD over mean (three beds); share below a tenth of the mean | as above | 0.55; 0.894; 1.16; 0.1 | 0.55; 0.842; 1.16; 0.11 | 0.64; 1; 1.09; 0.11 | 0.4; 0.626; 1.11; 0.091 | outside: the other reading of the roots does not make the flow even |
| 83 | The pattern alone: case C (every vessel that is not drawn 6.5 um): median; mean; SD over mean (three beds); share below a tenth; deep over the two beds above | as above; with one lumen everywhere the three patterns of round 1 gave SD over mean 1.2 to 1.4 and 8 to 13 % | 0.58; 1.05; 1.31; 0.13; 0.33 | 0.59; 1.06; 1.29; 0.13; 0.3 | 0.7; 1.27; 1.28; 0.13; 0.25 | 0.46; 0.876; 1.41; 0.15; 0.19 | outside: with one lumen everywhere the spread stays: it is the pattern and its places |
| 84 | Blood of the deep bed in the solve (case A, field proper): share of its inflow through vessels between beds labelled capillary / artery / vein, straight from a drawn artery; share of its outflow through veins of 10 um and more between beds (collecting venules) / through capillaries between beds | supplied only from the intermediate bed, drained by collecting venules (An 2020, Cabral 2022, Bonnin 2024: anatomy, not flow); the specification counts the inflow that does not come through a diving arteriole (E3: at most 1 %) | 0.28 / 0.72 / 0, 0; 0.87 / 0.12 | 0.34 / 0.66 / 0, 0; 0.9 / 0.085 | 0.14 / 0.86 / 0, 0; 0.96 / 0.038 | 0.36 / 0.63 / 0.0092, 0; 0.75 / 0.23 | no target |
| 85 | The flow that the network itself carries in its files, where its maker solved one (same vessels, same rule for red cells): median; mean (mm/s); SD over mean; share of length below a tenth of the mean | as above (round 2 asked no flow of the designs; units wrote its lumens with its own solve, which is why its saved flow is even and the judge's solve of the same lumens is not: spec experiment E4) | none saved | none saved | none saved | none saved | no target |

### G. Round 3: the third dimension of each bed, crossings between beds, the removal (judge A's measures r3third.py and r3planes.py on the eight 3 mm fields of each design; units not run)

| # | Quantity | Target or real value (source) | combined | sprouts | lobules | fitted | combined against the target |
|---|---|---|---|---|---|---|---|
| 86 | Two capillaries of one bed that cross en face without a node in common, per mm2 of the field proper: superficial / intermediate / deep (at any depth) | round 3 allows them for capillaries at different depths inside the thickness the layer model gives the bed (B2); a planar bed has none | 0.931 ± 0.49 / 76.8 ± 24 / 0.153 ± 0.2 | 1.1 ± 0.23 / 0.181 ± 0.18 / 0.111 ± 0.1 | 39.8 ± 6.7 / 36.2 ± 4.1 / 18.4 ± 3.3 | 4.81 ± 1.1 / 28.1 ± 3.4 / 3.01 ± 1 | no target: the two planes of the intermediate bed cross about 690 times per 3 mm field |
| 87 | Of these, lumens that overlap, per 3 mm field, superficial / intermediate / deep: in depth at the crossing point (round 2's count); in space (least distance of the two pieces less the radii); walls nearer than 2 um in space without overlapping | 0: 'their lumens must then not overlap in depth' (round 3, B2); at most 10 per field for one bed at one depth | 1.62 / 1.38 / 1.38; 2.75 / 2.12 / 1.38; 0.25 / 8.12 / 0 | 3.88 / 1.62 / 1; 5 / 1.62 / 1; 0.25 / 0 / 0 | 292 / 311 / 166; 300 / 313 / 166; 16.2 / 6.75 / 0.125 | 41.9 / 228 / 27.1; 42.8 / 233 / 27.1; 0.25 / 10.5 / 0 | near: of about 690 crossings of the two planes per field 1.4 overlap in depth, 2.1 in space, 8.1 more pass within 2 um |
| 88 | Intermediate bed: gap between the two walls in depth at a crossing of two of its capillaries, 5 % point and median (um); distance of the centres, median (um) | above 0 (no overlap); the prototype states at least 13 um between the centres of its two planes | 6.9 ± 0.65; 14.1 ± 0.44; 20.9 ± 0.24 | -6.24 ± 1.8; -5.14 ± 1.9; 1.57 ± 1.7 | -7.55 ± 0.39; -5.37 ± 0.38; 1.48 ± 0.21 | -7.18 ± 0.58; -4.53 ± 0.38; 2.36 ± 0.21 | inside the target: for the round 2 designs the few crossings of this bed are at one depth (negative gaps) |
| 89 | Is the intermediate bed inside the thickness the layer model gives it (z_gcl_ipl + 0.6 ipl to z_ipl_inl + 0.45 inl; specification 2.2)? 1.5 mm and more from the foveal centre: thickness allowed (um); share of its capillary length with the centre outside; with the lumen reaching outside; farthest a lumen reaches outside, above / below (um) | inside (round 3, B2: 'inside the thickness the layer model gives the bed'); about 30 um | 31 ± 1.8; 0.187 (0.127 to 0.245); 0.377 ± 0.052; 14.3 / 17.5 | 31 ± 1.8; 0.001 (0 to 0.002); 0.02 ± 0.01; 2.9 / 4.5 | 31 ± 1.8; 0 (0 to 0); 0.014 ± 0.007; 1.8 / 3.9 | 31 ± 1.7; 0 (0 to 0.001); 0.013 ± 0.005; 2.7 / 3.9 | outside: the planes stand 6.5 to 14.5 um to either side of a sheet that is itself held inside the limits; they are not held inside again (field.depth_icp_plane) |
| 90 | The same in the window at 2 mm nasal (eight 4 mm fields; combined only): share with the centre outside; with the lumen reaching outside; depth about z_ipl_inl at 1 / 5 / 25 / 50 / 75 / 95 / 99 % of the length (um) | inside; units' sheet lies at z_ipl_inl + 1.5 +- 5 um | 0.221 (0.149 to 0.295); 0.404 ± 0.056; -20.3 / -15.9 / -8.3 / 2 / 11.6 / 19.1 / 22.9 | not built here (in its 3 mm fields beyond 1.5 mm: -9.8 / -6.5 / -1.9 / 1.5 / 4.9 / 9.5 / 12.8) | not built here | not built here | outside |
| 91 | Share of the intermediate bed's capillary length on the far side of two slab borders of the specification's table for K1, 1.5 mm and more from the centre: above z_ipl_inl - 9 um (Optovue: in the superficial slab) / below z_ipl_inl + 15.6 um (Topcon: in the deep slab) | no target (the specification reports the slab of the intermediate bed: deep complex of Optovue, superficial slab of Topcon) | 0.248 (0.213 to 0.267) / 0.12 (0.107 to 0.134) | 0.015 (0.01 to 0.02) / 0 (0 to 0.001) | 0.012 (0.006 to 0.018) / 0 (0 to 0.001) | 0.01 (0.007 to 0.015) / 0 (0 to 0.002) | no target: a quarter of the bed now lies in the other slab of one preset and an eighth in the other slab of the second: for the instrument judge |
| 92 | Capillaries of two DIFFERENT beds that cross with their lumens through each other (round 2's rule), per 3 mm field: superficial against intermediate / intermediate against deep / superficial against deep; where the first two lie (sum of eight fields in rings 0-0.5 / 0.5-0.75 / 0.75-1 / 1-1.5 / beyond 1.5 mm from the centre) | 0 (two lumens in one place without a junction) | 3.88 (1 to 9) / 10.6 (2 to 21) / 0 (0 to 0); [29, 2, 0, 0, 0] and [20, 9, 0, 22, 34] | 0.875 (0 to 4) / 0 (0 to 0) / 0 (0 to 0); [7, 0, 0, 0, 0] and [0, 0, 0, 0, 0] | 4.75 (1 to 17) / 0.125 (0 to 1) / 0.375 (0 to 2); [38, 0, 0, 0, 0] and [1, 0, 0, 0, 0] | 3.5 (0 to 9) / 0 (0 to 0) / 0 (0 to 0); [28, 0, 0, 0, 0] and [0, 0, 0, 0, 0] | outside: new with the two planes: the lower plane meets the deep bed, 10.6 times per field, near the fovea and beyond 1 mm |
| 93 | A capillary of a bed against a vessel between beds, lumens through each other, per 3 mm field: superficial / intermediate / deep | 0 (specification H1 speaks of drawn vessels; the same holds here) | 15.9 / 46.8 / 25.5 | 12.1 / 28.5 / 23.1 | 19.1 / 38.1 / 33.4 | 20.1 / 73.8 / 35.4 | outside: 88 per field against 64 in sprouts; the rise is in the intermediate bed (47 against 28.5) |
| 94 | Inclination of the capillaries in the ring 0.5 to 1.4 mm, superficial / intermediate / deep: mean (degrees, round 2's number); share of the length steeper than 45 degrees; SD of depth about the local sheet (um) | the intermediate bed the most three-dimensional (Chan 2012, An 2020; no number); the builder's first number for B10: the largest inclination of the three | 21.9 ± 1.4 / 17.1 ± 0.7 / 4.2 ± 0.3; 0.162 / 0.071 / 0; 9.5 / 9.3 / 1.7 | 21.3 ± 1.3 / 9.3 ± 0.7 / 4.2 ± 0.2; 0.15 / 0.001 / 0; 9.3 / 3.9 / 1.7 | 15.8 ± 0.9 / 7.3 ± 0.5 / 3.7 ± 0.3; 0.086 / 0 / 0; 7.8 / 3.3 / 1.5 | 21 ± 1.7 / 7.4 ± 0.4 / 4.2 ± 0.3; 0.149 / 0.003 / 0; 9.3 / 3.3 / 1.7 | near: 17 degrees where it had 9; the superficial sheet has 22 in this ring because it dives along the foveal slope |
| 95 | The same at 2 mm nasal, where the foveal slope no longer acts (eight 4 mm fields; combined only): mean inclination superficial / intermediate / deep (degrees) | as above | 16 ± 1.9 / 16.6 ± 0.5 / 3.6 ± 0.2 | not built here | not built here | not built here | near: there the intermediate bed is as inclined as the superficial one (16.6 against 16.0, inside the spread of 1.9) |
| 96 | Loops of the intermediate bed plane by plane at 2 mm nasal (combined only; r3planes.py with round 2's raster): share of the window in closed loops for both planes projected together (round 2's number) / the part above the local middle alone / the part below alone | 'few closed loops within the plane' (Chan 2012, An 2020, as the round 2 judge quotes them; no number); the builder's second number for B10: the smallest closed share of the three beds | 0.62 ± 0.28 (0.23 to 0.94) / 0.012 / 0.006 | one plane: 0.96 ± 0.04 | one plane: 0.99 ± 0.01 | one plane: 1.00 | no target: each plane alone closes 1 % of the window; what the projection shows as loops is closed by vessels that pass over each other; the number swings with the density of the eye |
| 97 | Length taken out as vessels on no way from an artery to a vein, over the length that is not drawn (combined: twelve 3 mm fields; the others: what the judge still finds in the field proper): of what is saved / of the built box | 0; at most 0.5 % (specification H3, for small parts and parts without a way together) | 1.07 % (0.53 to 1.63) / 3.0 % (1.9 to 3.8) | not removed: 0.38 % of the length still there | not removed: 0.02 % still there | removed by its own rule (share not recorded): 0.004 % still there | outside: the growth makes twice as much dead length as the specification allows to be taken out; the intermediate bed loses most (5 to 7 % of its length in the built box) |
| 98 | Superficial bed in its largest connected part, eye by eye: 6001 to 6008; unseen 6101 to 6104 | at least 0.95 (specification H5) | 0.988 / 0.964 / 0.955 / 0.964 / 0.949 / 0.955 / 0.952 / 0.921; 0.929 / 0.942 / 0.937 / 0.933 | 0.78 / 0.80 / 0.47 / 0.87 / 0.59 / 0.80 / 0.52 / 0.71; 0.78 / 0.75 / 0.67 / 0.66 | 0.99 / 0.80 / 0.96 / 0.98 / 0.99 / 0.96 / 0.99 / 0.99; 0.98 / 0.95 / 0.94 / 0.94 | 0.56 / 0.64 / 0.47 / 0.65 / 0.55 / 0.46 / 0.54 / 0.54; 0.33 / 0.72 / 0.55 / 0.54 | near: 6 of 12 eyes under 0.95, none under 0.92 |
| 99 | Intermediate bed at 2 mm nasal, eye by eye (mm/mm2, eyes 6001 to 6008; the density trait of the eyes is 1.16, 1.08, 1.05, 0.97, 0.97, 0.85, 0.90, 1.05) | 23.6 ± 12 % for the mean of eight eyes | 24.9 / 23.5 / 19.1 / 21.6 / 20.7 / 12.6 / 15.1 / 27.3 | 26.0 / 25.4 / 24.5 / 23.6 / 24.3 / 21.1 / 21.4 / 26.8 | 25.8 / 25.0 / 24.2 / 21.6 / 21.7 / 21.1 / 20.1 / 25.4 | 25.9 / 25.2 / 25.2 / 23.9 / 22.7 / 20.7 / 20.5 / 26.1 | near: from 27.3 down to 12.6 where sprouts runs from 26.8 to 21.1: two half-dense planes do not fill in sparse eyes |

### H. Flow over the eight eyes of combined (the judge's solve, case A), beside eye 6001 of the round 2 designs

| # | Quantity | Target or real value (source) | combined | sprouts | lobules | fitted | combined against the target |
|---|---|---|---|---|---|---|---|
| 100 | F3: red-cell speed within 0.75 mm of the fovea, mean per vessel (mm/s), mean ± SD of eight eyes (least to most) | 1.0 to 1.6 (specification F3) | 0.851 ± 0.26 (0.463 to 1.28) | eye 6001: 0.823 | eye 6001: 0.995 | eye 6001: 0.572 | near: two of eight eyes inside (1.28, 1.01), three just under (0.88 to 0.96), three under 0.7 |
| 101 | F3: flow per capillary within 0.75 mm (pL/s) | 19.9 ± 25 % (14.9 to 24.9) | 15.9 ± 4.5 (10.6 to 21.1) | eye 6001: 15.2 | eye 6001: 19.3 | eye 6001: 11.7 | inside the target: inside on the mean; three eyes at 10.6 to 11.3 |
| 102 | F4: SD over mean of the speed per vessel, superficial / intermediate / deep | at most 0.90 / 0.90 / 0.95 | 1.34 ± 0.11 (1.28 to 1.6) / 1.15 ± 0.053 (1.09 to 1.25) / 1.07 ± 0.078 (0.972 to 1.17) | eye 6001: 1.29 / 1.05 / 0.899 | eye 6001: 1.4 / 1.06 / 1.04 | eye 6001: 1.28 / 1.06 / 1.02 | outside: in no eye and no bed |
| 103 | F5: share of the length of a bed below a tenth of its mean speed, superficial / intermediate / deep | at most 0.06 | 0.129 ± 0.013 (0.107 to 0.146) / 0.109 ± 0.011 (0.0908 to 0.128) / 0.0975 ± 0.012 (0.0775 to 0.114) | eye 6001: 0.126 / 0.0882 / 0.094 | eye 6001: 0.121 / 0.0965 / 0.0895 | eye 6001: 0.0942 / 0.0846 / 0.0741 | outside: in no eye and no bed |
| 104 | F6: speed in the deep bed over that in the two beds above | 0.7 ± 0.15 | 0.639 ± 0.075 (0.505 to 0.72) | eye 6001: 0.644 | eye 6001: 0.633 | eye 6001: 0.379 | inside the target: one eye at 0.50 |
| 105 | F7: pressure the solve needs at the arterial roots, weighted by inflow (mmHg); the pressure of the tree there; the highest single root | reported (order of 5 to 15 mmHg from arteriole to venule; no measurement in man) | 67.5 ± 16 (38.3 to 93.6); 46.8 ± 2.9 (41.9 to 52.1); 431 ± 2.7e+02 (108 to 840) | eye 6001: 58.4; 46; 206 | eye 6001: 62.8; 45.8; 333 | eye 6001: 46.2; 46.2; 245 | no target: eye 6001 of combined: 64 where sprouts needs 58.4 |
| 106 | F8: share of the venous roots that give blood to the beds | at most 0.01 | 0.0392 ± 0.016 (0.0172 to 0.0646) | eye 6001: 0.0541 | eye 6001: 0.0488 | eye 6001: 0.128 | outside |


## 5. Flow, eye by eye (the judge's solve of round 2, unchanged: the specification's solver and boundary conditions, case A)

| Eye | F3 speed within 0.75 mm, mean (median), mm/s | F3 flow per capillary, pL/s | F4 SD over mean, superficial / intermediate / deep | F5 share of length below a tenth of the mean | F6 deep over upper | F7 pressure needed, mean (median; highest root) beside the tree, mmHg | F8 venous roots that give blood |
|---|---|---|---|---|---|---|---|
| combined 6001 | 0.88 (0.53) | 15.3 | 1.35 / 1.14 / 0.97 | 0.107 / 0.113 / 0.077 | 0.68 | 64.0 (52.5; 235) beside 46.1 | 0.032 |
| combined 6002 | 0.64 (0.36) | 11.0 | 1.60 / 1.14 / 1.07 | 0.146 / 0.108 / 0.101 | 0.66 | 76.4 (55.3; 719) beside 47.5 | 0.046 |
| combined 6003 | 1.28 (0.76) | 21.1 | 1.29 / 1.14 / 1.16 | 0.131 / 0.091 / 0.088 | 0.50 | 93.6 (70.3; 840) beside 41.9 | 0.031 |
| combined 6004 | 0.66 (0.35) | 11.3 | 1.31 / 1.21 / 1.17 | 0.131 / 0.113 / 0.112 | 0.63 | 77.2 (52.0; 663) beside 47.7 | 0.059 |
| combined 6005 | 0.46 (0.29) | 10.6 | 1.28 / 1.09 / 1.07 | 0.118 / 0.105 / 0.102 | 0.56 | 38.3 (33.7; 108) beside 52.1 | 0.017 |
| combined 6006 | 1.01 (0.65) | 20.5 | 1.29 / 1.11 / 0.99 | 0.122 / 0.112 / 0.092 | 0.65 | 63.1 (49.6; 341) beside 45.9 | 0.065 |
| combined 6007 | 0.96 (0.49) | 19.5 | 1.28 / 1.25 / 1.13 | 0.137 / 0.128 / 0.114 | 0.72 | 62.3 (51.9; 268) beside 45.0 | 0.033 |
| combined 6008 | 0.92 (0.54) | 18.2 | 1.30 / 1.14 / 1.00 | 0.138 / 0.099 / 0.094 | 0.72 | 65.1 (52.9; 277) beside 48.1 | 0.031 |
| sprouts 6001 (round 2) | 0.82 (0.52) | 15.2 | 1.29 / 1.05 / 0.90 | 0.126 / 0.088 / 0.094 | 0.64 | 58.4 (50.4; 206) beside 46.0 | 0.054 |
| lobules 6001 (round 2) | 1.00 (0.60) | 19.3 | 1.40 / 1.06 / 1.04 | 0.121 / 0.096 / 0.089 | 0.63 | 62.8 (52.4; 333) beside 45.8 | 0.049 |
| fitted 6001 (round 2) | 0.57 (0.34) | 11.7 | 1.28 / 1.06 / 1.02 | 0.094 / 0.085 / 0.074 | 0.38 | 46.2 (39.6; 245) beside 46.2 | 0.128 |
| units 6001 (round 2) | 0.59 (0.36) | 12.8 | 1.31 / 1.19 / 1.08 | 0.146 / 0.116 / 0.106 | 0.46 | 43.8 (38.1; 622) beside 46.0 | 0.043 |
| target | 1.0 to 1.6 | 19.9 ± 25 % | at most 0.90 / 0.90 / 0.95 | at most 0.06 | 0.7 ± 0.15 | reported | at most 0.01 |

Over the eight eyes of combined: speed within 0.75 mm 0.85 ± 0.26 mm/s, 15.9 ± 4.5 pL/s per capillary; SD over
mean 1.34 ± 0.11 / 1.15 ± 0.05 / 1.07 ± 0.08; below a tenth of the mean 12.9 / 10.9 / 9.8 % of the length; deep
over upper 0.64 ± 0.08; pressure needed 67.5 ± 16 mmHg beside 46.8 ± 2.9 of the tree; highest single root 108
to 840 mmHg; venous roots that give blood 3.9 ± 1.6 %. These are the builder's numbers to the digit (he ran
the same code on the same networks); the solve itself took 1 to 3 s per eye. Three things the table shows
that a mean hides. The speed differs between eyes by a factor of 2.8 (0.46 to 1.28 mm/s) and the pressure
needed by 2.4 (38 to 94 mmHg; in eye 6005 the tree has more than the solve needs, in eye 6003 95 % of the
roots have less). In no eye is F4 or F5 met in any bed. And with the other reading of the roots (case B, the
roots of one thin arterial part share a pressure; table, row 82) eye 6001 needs 49.7 mmHg on average and 67 at
most instead of 64 and 235, while the spread (1.16) and the share nearly at rest (0.10) stay: the high
pressures of case A are single thin twigs that are asked to carry more than their capillaries take, the
unevenness is the bed's. No lumen and no vessel of the networks comes from a solve (section 2, C3).


## 6. Faults of round 2 that are repaired

- Sprouts 1, vessels that no blood can pass (36 per field, 107 in an unseen eye; parts joined to veins only): none in twelve eyes by the graph; by the solve no vessel of a grown bed without flow (eyes 6001, 6006). The price: the removal takes 1.1 % of the length that is not drawn out of what is saved (0.5 to 1.6 %).
- Sprouts 2, the superficial bed in pieces (0.69): 0.956 +- 0.019 on the eight eyes, 0.935 on four unseen eyes. Repaired in kind (the bed passes under veins and thin vessels: 0.79 to 1.03 of the plateau within 20 um of a vein, 0.74 to 1.0 under its lumen); the 0.95 asked is met on the mean of the eight eyes only (see what is left).
- Sprouts 3, the leaking and narrow zone beside arteries (0.18 of the plateau within 20 um; 10 to 14 um a side): 0.048 within 20 um of arteries of 20 to 30 um and 29.6 um a side by the missing length (28.5 / 31.8 / 33 um for 20-30 / 30-45 / 45-70 um in the 6 mm field), inside the tolerance of 25 to 45 and under the published 36 to 39. No fence at its edge (lobules' fault): the profile rises without a peak. No lane beside veins or twigs (fitted's fault): half of the plateau at 0 um.
- Sprouts 4, the band of capillaries round the fovea behind the ring (cos^2 to the radius 0.32 / 0.36 / 0.38): gone (0.65 / 0.52 / 0.43), replaced by the opposite fault in the first 60 um (see what is left).
- The zone: graph over declared outline 1.008 +- 0.002 (sprouts 1.04 +- 0.06; unseen eyes 1.005 to 1.018 where sprouts had 1.01 to 1.15), deepest vessel inside the outline 1.0 um, most 1.95 (sprouts 11 um, fitted 16), ring one closed chain in 12 of 12 eyes.
- Tips of drawn twigs with nothing at the tip (lobules 12.8, fitted 8, sprouts 2.4 per field): none in twelve eyes.
- A capillary that runs along the artery (cos^2 to its axis within 30 um: sprouts 0.63, fitted 0.74): 0.51.
- Sprouts 5, beds 1 and 2 thin at 300 to 400 um (26 mm/mm2): 30.1 +- 8, inside 35 +- 20 %.
- The intermediate bed as a flat closed net (inclination 7 to 9 degrees, 0.96 to 1.00 of the window in closed loops): 17 degrees and 0.62 in projection, with the two planes crossing 77 times per mm2 at a median gap of 14 um between the walls. Repaired in kind only: see the first two faults of section 7.
- Length over chord of the two deeper beds (sprouts 1.09 / 1.09, just under 1.10): 1.13 / 1.12.
- The deep bed at the foot of a collecting venule: 3.7 segments at a foot (sprouts 2.1), order towards the foot at 15 to 50 um 0.66 (sprouts 0.57, lobules 0.69).

## 7. Faults that are left, and faults that are new (most serious first; no sum is made of them)

The order is mine: first what is new with this prototype and changes what a picture of some eyes shows, then what round 2 left, then what is a risk and has not shown, then what every design inherits.

1. The intermediate bed is thin and broken in sparse eyes (new; B4, B10). At 2 mm nasal 24.9, 23.5, 19.1, 21.6, 20.7, 12.6, 15.1, 27.3 mm/mm2 in the eight eyes (target 23.6 +- 12 %; mean 20.6, 12.7 % under; sprouts 26.0 to 21.1), share of the window in closed loops 0.23 to 0.94, SD over mean over tiles of 0.3 mm 0.31 (sprouts 0.10). Where from: each plane is grown with half the length (field.py, the loop over icp_names with plateau = 0.5 length; beds.py drive 0.48): a quarter to a third of the sprouts of a plane end without meeting a vessel (the growth record's 'unfused': 26 to 33 %), and the removal then takes 5 to 7 % of what is left of this bed in the built box.

2. The two planes are not inside the thickness the layer model gives the bed, and their lumens run through other beds (new; B2). 19 % of the bed's capillary length has its centre outside z_gcl_ipl + 0.6 ipl to z_ipl_inl + 0.45 inl (13 to 25 % by eye; 22 % at 2 mm nasal) and 38 % has its lumen reaching outside, by up to 14 um above and 17.5 um below (sprouts 0.1 % and 2 %); 25 % lies above z_ipl_inl - 9 um and 12 % below z_ipl_inl + 15.6 um, the slab borders of two instrument presets (sprouts 1.5 % and 0). Capillaries of the intermediate and the deep bed cross with their lumens through each other 10.6 times per field (2 to 21; none in any round 2 design), intermediate and superficial 3.9 times (sprouts 0.9), a capillary of the intermediate bed and a vessel between beds 47 times (sprouts 28.5). Where from: field.depth_icp_plane (field.py lines 243 to 254) puts the planes 6.5 to 14.5 um to either side of units' sheet, which is clipped to the limits, and does not clip them again; beds.py line 513 says they stay inside.

3. Flow is as uneven as in round 2 and needs more pressure (left; C1, C2). Eight eyes by the judge's solve: SD over mean of the speed per vessel 1.34 / 1.15 / 1.07 (at most 0.90 / 0.90 / 0.95), 12.9 / 10.9 / 9.8 % of the length below a tenth of the mean speed (at most 6 %), 3.9 % of the venous roots give blood (at most 1 %), red-cell speed within 0.75 mm 0.85 +- 0.26 mm/s (1.0 to 1.6; by eye 0.46 to 1.28), pressure needed at the arterial roots 67.5 +- 16 mmHg (38 to 94) where the tree has 46.8, single roots 108 to 840 mmHg (eye 6001: 64 against sprouts' 58). With every lumen 6.5 um the spread stays (1.31). Where from: the design takes none of the specification's places, pathways, ties and lumens (5.1 to 5.3; design.md section 1, 'not taken'); places are where growth happens to meet a twig.

4. The removal of vessels on no way has no bound (new; A4, C3 in the coordinator's words). It is shown not to change what is saved in every field built (146 comparisons, 74 own checks), and measured by its own check it reaches 0.5 to 0.6 mm in the worst of twelve eyes where 1.0 mm is built; the widest part it takes out that touches what is saved is 0.18 to 0.63 mm across in 32 default fields (the builder: at most 0.2 to 0.4). It takes 1.1 % of the length not drawn out of what is saved (specification H3: at most 0.5 %), 1.9 to 4.2 % of the built box, 4.2 to 7.1 % in the temporal field. Where from: wire.prune_dead / wire._no_blood on the whole built graph; a growth that leaves that much dead length (sprouts had 0.4 % and left it in).

5. All rules together reach 0.80 mm (grown beds) and 0.93 mm (nerve fibre bed) of the 1.0 mm built (left from sprouts, which measured 0.78). Most of the far changes lie at the nasal edge of a field, towards the nerve head. No strict bound is stated. The nerve fibre bed is round 1's code (unchanged; the note of 13:45 hands it to the refiner): 14 % over its target at 2 mm nasal (24.0 against 21.0), 166 crossings with lumens through each other per field involve it.

6. The superficial bed holds together just at the mark (left in part; B1). 0.956 on the eight eyes the numbers were set on (0.949 and 0.921 in two of them), 0.929 to 0.942 in the four unseen eyes: six of twelve eyes under 0.95. Where from: nothing crosses the sleeve of a kept artery (field.py svp_stop, sleeve_barrier; depth_svp_clear lowers the sheet under every other drawn vessel only), so what lies behind an artery that leaves the field falls off.

7. Round the zone: spokes on the ring and an edge that is too full (new; B7, B4). cos^2 of the superficial capillaries to the radius 0.65 at 10 to 30 um and 0.52 at 30 to 60 um behind the ring (about 0.4 asked; lobules' fault of round 2 was 0.57 / 0.66): 10.4 vessels per mm leave the ring, each within 35 degrees of the radius by rule (sprouts 8.3 per mm). The 45 um band outside the outline holds 38.3 mm/mm2 of superficial capillary (tolerance 28 to 37; the ring itself is 58 % of that length, as in the round 2 designs). Beds 1 and 2 in the first 200 um over the plateau 0.88 +- 0.08 (0.78 +- 0.08; sprouts 0.76); the superficial bed has a hump at 500 to 600 um (31.4 against 25.7 mm/mm2 at 1.0 to 1.4 mm); beds 1 and 2 at 400 to 800 um 55.1 (tolerance up to 55.2). The ring is the smooth outline: acircularity 1.097 (tolerance from 1.10), SD of the lumen over its sides 0.43 um, the most even of all designs. Where from: field.py lines 611 to 631 (chain on the outline, spokes by ring_spoke_every 70 um and ring_spoke_dev_deg 35) and the foveal_rise, rise_power and edge_band values set on eye 6001.

8. Lumens through lumens off the drawn vessels (left and worse): a capillary of a bed against a vessel between beds 88 per field (sprouts 64, lobules 91, fitted 129); same-bed crossings at one depth 4.4 per field on the mean but 13 in eye 6002 (10 allowed); of the 690 crossings of the two planes per field 1.4 overlap in depth, 2.1 in space and 8 more pass within 2 um.

9. Deep bed (left; B5, B9): loop area 8,895 um2, 30 % over 6,867 (25 % allowed; sprouts 9,868); the order towards the foot beyond 50 um is sprouts' (0.62 / 0.60 / 0.60 against lobules' 0.65 / 0.62 / 0.62).

10. No gain in rows and in vessels that run on (left; B8): a random place lies on a through vessel of 190 +- 14 um (sprouts 181 +- 12, lobules 228), neighbours side by side 0.092 (sprouts 0.087). The direction from artery to vein is kept (0.66).

11. Inherited from units in every design and still there: 15.9 vessels per mm2 that are not drawn pass through the lumen of a drawn vessel, drawn arteries through drawn veins in 6 of 623 crossings, 2.9 % of the length not drawn lies inside another lumen.

12. proto/rose_sheet.py (round 1's, unused) names the test folder of ROSE-1; it was not run, and it should not go into the package with the prototype.


## 8. Claims of the builder that I could not reproduce

1. design.md, B4: 'first 200 um over plateau 0.70 +- 0.07' against the target 0.78 +- 0.08. The target and the judge's row are for beds 1 and 2 together, and there the eight eyes have 0.88 +- 0.08 (0.76 to 0.98 by eye): outside the tolerance, on the full side. 0.70 is the judge's key for all beds together.
2. design.md section 2 and proto/beds.py line 513: 'the two planes stay within the 29 um the layer model allows the bed'. 19 % of the bed's length has its centre outside those limits (13 to 25 % by eye) and 38 % its lumen, by up to 14 um above and 17.5 um below (22 % and 40 % at 2 mm nasal).
3. design.md, A3: 'with a halo of 0.6 mm the pieces of the grown beds change in eye 6201 only'. In 13 eyes they change in five (6003, 6007, 6008, 6102, 6201) and lumens in nine; and 'with 0.3 mm the field proper is unchanged' holds in four of five eyes (eye 6201: 17 pieces of the nerve fibre bed inside the field proper). His two reach numbers, 0.80 and 0.93 mm, reproduce.
4. design.md section 3: 'the parts the rule takes out of what is saved are at most 0.2 to 0.4 mm across'. 0.18 to 0.63 mm in 32 default fields (0.56 mm in the delivered eye 6006).
5. design.md, B7 'meets' behind the ring. By the judge's bands the first 60 um behind the ring are spokes (0.65 / 0.52; about 0.4 asked, and the task names spokes on the ring as lobules' fault). The builder's 0.277 against 0.255 for tracings is by his own code, which draws the stroke of the ring into its first band; I opened no tracing and did not repeat it.
6. design.md, B2: the planes 'cross in projection ... at least 13 um apart in depth'. True of the two planes as sheets (distance of the centres at a crossing: median 20.9 um; gap between the walls: 5 % point 6.9 um, median 14.1 um); not of every crossing: 1.4 per field have lumens that overlap in depth, 2.1 in space, and 8 more pass within 2 um (the steep capillaries between the planes and what they pass).
7. design.md, B10 (2), 'closed share 0.62, met by 0.02'. The number reproduces (0.62 +- 0.28), but it is the smallest of the three beds in five of eight eyes only (0.23 to 0.94 by eye), and it is a projection: each plane alone closes 1 % of the window.
8. design.md, C2 and section 6: the pressure is worse than sprouts' 'because the sleeve takes every place off the arteries of 20 um and more'. The counts do not carry that: 1.6 vessels per mm2 leave arteries of 15 um and more where sprouts had 2.6, of about 60; 97.5 % leave arteries under 15 um against 95.6 % in sprouts. Not tested further.
9. Not repeated, so neither confirmed nor contradicted (none is by the judge's code): the bright centres of a deep slab (B9: 25 per mm2 against 39 real, by the sprouts designer's counter), the evenness of the bed and the probe of the note of 14:21 (the twig experiment's counter), the places and ways of section 9 (his own code), the looks on the sheets, and everything measured on tracings or pictures.

## 9. Verdict

No composite score. The combined prototype keeps every rule in every test I could make: the same tissue in 146 comparisons of two fields on fourteen eyes (concentric, shifted, odd, small fields, away from the fovea), the same bytes, no lumen from a solve, cost. Two things about the rules are demonstrations and not bounds, which the builder says himself: the removal of vessels on no way reads the whole built graph (it has not changed what is saved in any field; by its own check it reaches 0.5 to 0.6 mm where 1.0 mm is built), and all rules together reach 0.80 mm, the nerve fibre bed of round 1 0.93 mm. It repairs what round 2 found wrong in sprouts' wiring: no vessel without a way, no bare tip, a superficial bed that passes under veins, an empty zone of 30 um beside arteries without a fence and none beside veins, a ring that is the declared outline. The superficial bed holds together for 0.956 of its length on the eight eyes it was set on and for 0.935 on four unseen eyes, so the 0.95 asked is met only just and not everywhere. It does not repair flow, which is where round 2 left it and needs more pressure. And the way it gives the intermediate bed a third dimension brings faults that no round 2 design had: the bed has half to two thirds of the published density in the two sparse eyes of the eight, a fifth of it lies outside the thickness the layer model gives it and a quarter beyond a slab border, and its capillaries run through those of the deep bed ten times per field. Round the zone it trades sprouts' second ring for spokes on the ring and an edge that is too full. In plain words: the wiring and the superficial and deep beds can go on from here; the two planes of the intermediate bed, the bound of the removal and flow are the refiner's work, and three of the builder's sentences (first 200 um 0.70, planes inside the 29 um, B7 meets) should not be passed on as they stand.

## 10. What this judging does not cover

- No tracing and no picture was opened. Everything in the builder's design that holds a network against
  tracings or pictures (B7 by `measure/ringdir.py`, the bright centres of B9, the evenness of the bed, the
  probe of the note of 14:21, the looks on the sheets) is his, by codes that are not the judge's, and is
  passed on here as not checked. No rater saw anything for this report.
- The variant with longer strands (`combined/variant_longer_strands/`) is not delivered and was not measured.
- Eight eyes for anatomy, four more for the wiring of unseen eyes, eight for flow, fourteen for "the same
  tissue", up to thirteen for reach. A difference between two designs smaller than the SD of a row is not a
  difference. Fields away from the fovea were tested for the rules only (two eyes, two places), not measured.
- The 6 mm field of eye 6001 was measured for the parts the round 2 table reads from it (basic, nasal, free).
- Reach and the removal are measured, not proved: a default build was right in what it saves in every
  comparison made, and the tail of the changes ends 0.2 mm (grown beds) and 0.07 mm (nerve fibre bed) short
  of the halo in the 30 builds with less tissue. A rarer case can lie beyond.
- "On no way from an artery to a vein" is a lower bound (ends cut by the edge of a field count as open).
  "At one depth" is by the radii as saved, at the crossing point; the count in space is beside it in row 87.
- The flow rests on the specification's boundary conditions as the round 2 judge read them; case B is in
  the table.
- The coordinator's notes of 13:11, 13:45, 14:21 and 15:04 were read; what they rest on (the twig and the
  continuity experiments) is other colleagues' work and is not verified here. The switch `drawn_rule` of the
  prototype is the identity and was not exercised.
- Timings are from a machine that three to four other jobs shared.

## 11. Files

All under `octa/round3/judging/anatomy_a/`.

- `report.md`, `report.json` (the rules, every row of the table with all five designs, flow eye by eye, the
  third dimension, the numbers eye by eye, the faults, the claims, the verdict).
- `log.md`: the running log with times, hypotheses, what was run and what came out, my mistakes included.
- `code/`: the round 2 judge's code (copied; what was changed is in section 1) and this judge's additions
  (`r3*.py`, `selftest_r3.py`, `q3_*.sh`).
- `work/m/combined/`: every measurement of every network (`work/m/units`, `lobules`, `sprouts`, `fitted` are
  links to the round 2 judge's files, read only); `work/flow/`: the solves; `work/rules/`, `work/reach/`: the
  comparisons piece by piece; `work/third/`, `work/planes/`: the third dimension; `work/table3.json`,
  `work/table3.md`, `work/rules3.json`, `work/flow3.json`, `work/third3.json`, `work/extra3.json`,
  `work/prune_reach.json`, `work/removal_share.json`, `work/cost3.json`: what the report is made from.
- `nets/combined/`: for each of the 124 fields I built its record of cost and checksums (`*.build.json`) and
  its description (`*.json`, with what the removal did). The tables themselves are deleted to save disk (265
  MB), as is my cache of grown eyes (153 MB): `code/build.sh` builds a field again when its files are gone, the
  eye is grown again in 6 s, and the prototype gives the same bytes. `build/combined/proto`: the unchanged
  copy of the prototype. The folder holds 26 MB.
- `work/md5_delivered_combined_before.txt` and `_after.txt`: checksums of the builder's networks, prototype,
  design.md and measured.json before and after my work (the same); `work/md5_round2_code.txt`: checksums of
  the round 2 judge's code (five files differ in my copy, the ones named in section 1).

