# Running log: design "fitted" (round 2)

Times are UTC, 3 December 2026, taken from the clock and from the times of the files of each step. Stance: a bed is a random planar graph whose statistics are
measured on real beds and reproduced; structure that a random graph does not give is added
where measurement shows it.

## 08:09 Start
- Folder held only the three coordinator notes (05:55 loss in real pictures; 07:30 slab rule
  and brightness; 07:40 test parts). Read them first. Consequences taken: Giarratano regions
  1 to 30 only (never a glob over 55); ROSE-1 training folders only; compare with real pictures
  after a stated crude loss or on quantities that a loss does not change; no motion lines.
- Read: units/design.md, judging/engineering.md (units section 5), panel.md, the specification
  sections 0, 2, 3, 4, 6, 7, 10, the inventory. Copied units/proto to proto/ (work on the copy).
- First look at the traced regions 1 to 30 (work/look/giarratano_*.png): the traced bed is not
  a honeycomb. Long sub-parallel capillaries run side by side for 200 to 400 um, fork at
  shallow angles, and are tied by short cross pieces; cells are two to four times as long as
  wide and share a direction over a few hundred um; fans leave arterioles at steep angles.

## 08:10 to 08:28 What a traced bed is, in numbers (regions 1 to 30 only)
- Wrote `proto/graphstats.py`: one code for a tracing and for a drawing (binary mask at 9.9 um):
  skeleton, branches, junctions, enclosed loops, direction. Ran it on regions 1 to 30
  (`work/giarratano_dev_stats.json`). 20 regions without a hole of the zone:
  skeleton 29.5 +- 1.4 mm/mm2, vessel fraction 0.47, 140 loops/mm2, loop area mean 2,659 um2,
  median 1,470, CV 1.25; loop elongation (sqrt of the ratio of principal second moments, loops
  of 400 um2 and more) median 1.94, 47 % over 2; neighbouring loops share a direction
  (mean cos 2(angle difference) within 120 um: 0.26 +- 0.17); branch between junctions median
  77 um; tortuosity (40 um and more) median 1.08, 90th percentile 1.41; three-way junctions:
  largest angle median 152, smallest 91 degrees (nearer a T than a Y); 59 free ends/mm2.
- Direction against landmarks: relative to the hole of the zone the thin vessels run ROUND it,
  not towards it: mean cos 2(direction - radial) -0.18 (0 to 60 um), -0.23 (60 to 120),
  -0.12 (120 to 200), -0.08 (200 to 300), -0.06 (300 to 450). Relative to the nearest wide
  vessel: nothing (-0.04, +0.04, +0.03, -0.02 in four bands out to 220 um).
  So: elongated loops with a local direction that is tied to no landmark but the zone.
- Hypothesis H1: a honeycomb whose cell centres keep an elliptical hard core gives such loops.
  Tried (`work/synth_foam.py`, drawn as a tracing with 15 um lines and measured by the same code):
  REFUTED. Stretch 1.6 of the core raises the traced elongation from 1.41 to 1.51 only; even an
  ideal affine stretch of the centres by 2 leaves 35 % of the edge length within 30 degrees of
  the axis (33 % when isotropic): the cells of stretched points zigzag, they do not form rows.
  Chan's two numbers say the same of any honeycomb: length x sqrt(cell area) is 1.92 / 1.94 /
  1.99 in the three beds against 1.86 (regular) to 2.0 (random) for honeycombs.
- H2: merge pairs of cells that lie behind each other along the axis. Elongation 1.70, alignment
  0.11 to 0.16: better, not enough, and the loop areas stay too even (CV 0.7 against 1.25).
- H3 (taken): the islands of tissue between capillaries are long. A cell is the tissue nearer to
  a short straight LINE than to any other line; lines keep a hard core; the foam between lines
  has rows, forks at shallow angles and short cross pieces by itself. Aspect 2: traced
  elongation 2.04 to 2.09 (real 1.94), 53 % over 2 (47 %), alignment 0.47 (0.26: real beds
  are less orderly), largest / smallest angle 143 / 97 (152 / 91). Calibrated islands per
  island asked for and foam length by aspect (`work/calibrate_yield.py`).

## 08:28 to 08:42 The pattern put into the prototype
- `proto/pattern.py` (hash, lattice, hard core of lines, foam, seams, courses, tracing),
  `proto/field.py` rewritten for the three beds and the ring (units' drawn vessels, depths,
  units, nerve-fibre bed kept), `proto/assemble.py` without a solve.
- Drawn vessels in the sheet are seams (empty cells): the bed cannot run over them, and the
  capillaries that reach a vessel enter it (ties). Kept arteries keep an arcade at their
  capillary-free zone. The zone is one empty cell: its border is the terminal ring.
- First drawing (work/look/lines_r0*.png): bed far too sparse (15 mm/mm2): a seam on the axis
  keeps islands twice the clearance away. Fixed with flank points for wide clearances, vein
  clearance 4 um, all capillaries that reach a twig or a vein enter it.
- Calibrated lengths at 2 mm nasal by the judge's definition (not drawn, lumen under 10 um, by
  bed label, 1 x 1 mm at (2, 0)), four eyes: asked 38 / 24 / 23 gives about 27 / 23.6 / 22.

## 08:43 ROUND 1 of looking (work/look/cmp_r1.png: triton preset, real OCTAGON eyes beside)
What would give it away:
- Superficial: (1) a clean polygon ring with a second row of cells parallel to it: the "second
  concentric ring" the raters named; my edge rule (aspect 2.6, full weight) is far stronger than
  the measured -0.2. (2) closed cells of similar size everywhere; real is finer and patchier.
  (3) the engine's trees (not mine): many straight spokes.
- Deep: still a foam. Two near-isotropic foams (aspect 1.5 and 1.3) over each other read as
  polygons of one size; stems hardly show; no fans; the hollow has a crisp rim and a second
  rim inside (the edges of the intermediate and of the deep bed); density does not vary.
Decisions: deep bed gets its order from the venules over the whole lobule (islands point at the
nearest stem out to 150 um, fading to 300), more and longer stems; the intermediate bed
converges on its draining venules too; edge rule weakened to what was measured; patch noise up.

## 08:46 ROUND 2 of looking (work/look/cmp_r2.png, lines_r2_zoom.png)
Changed before it: hard-core search by classes of reach (9.6 s and 1.1 GB down to 5.9 s and
430 MB for a 3 mm field), edge rule weakened (weight 0.55, aspect 2.0, reach 50 to 250 um),
patch noise per bed, stems with three arms and two branches, islands of the deep bed point at
the nearest stem out to 150 um (fading to 320), the intermediate bed points at its venules.
What would still give it away:
- Deep slab: still read as a net of polygons. The stems are no brighter than capillaries in this
  instrument, the intermediate bed (a foam of aspect 1.5) covers the fans, the hollow keeps a
  crisp scalloped rim.
- Line drawing of the deep bed alone: stems with long curved ribs, "leaf" units: the right
  kind of thing, but ribs 60 to 100 um apart: too coarse.
Then looked at histology of the separate beds (An 2020, Figure 5, lectin, open access; looked
at only): superficial: long gently curved capillaries, long narrow loops; intermediate:
sparse, CURLY strands, large irregular loops, many vessels leaving the plane; deep: five to
eight long capillaries run side by side into each venule from 200 to 300 um away, joining
each other at acute angles on the way; loops three to five times as long as wide, 30 to 50 um
across; no wide stem in the plane.
Decisions: deep islands aspect 4 near a venule; arms shortened so that fans centre on a point;
capillaries widen towards the venule; the intermediate bed loses its convergence and gets
aspect 1.3 and twice the waviness; superficial aspect 2.2 and a smoother course.

## 08:48 ROUND 3 of looking (work/look/cmp_r3.png, lines_r3_zoom.png)
After the histology: deep islands aspect 4 near venules, arms shortened to 40 to 80 um, capillaries
35 % wider at a stem, intermediate bed aspect 1.3 without convergence and 1.9 times the warp.
- Line drawing: the intermediate bed is now sparse and irregular, but its waviness is shaky (short
  waves at twice the amplitude). The deep bed shows fans on short stems.
- Through the instrument the deep slab shows small bright stars: many widened ribs on a short stem
  are the "star nodes with spokes" that gave growth away. Real stems are 150 to 300 um long.
Decisions: arms 70 to 140 um again and two branches, widening 25 % over 100 um, warp wavelengths
60 to 200 um (were 45 to 140), intermediate warp 2.2.

## 08:50 Is a place the same in two fields? (proto/same_place.py)
3 mm field of eye 6001 inside the 6 mm field: 99.91 % of the pieces the same (119,724 of 119,826);
102 pieces differ, all ties of the superficial bed and what hangs on them, up to 0.8 mm inside
the field: not a rim effect. Traced (work/dbg_tie.py): an arterial and a venous twig of the
node table lie on one line there (the engine leaves a venous vessel in the plexus edge of an
arterial one), so two seam points have one place and the triangulation keeps one of them by the
order of its input. Fix: one seam point per place of half a micrometre, the venous one.
After the fix: beds 1, 2, 3 and the vessels between beds 100 % (to 1 nm in x, y and depth, same
lumen, kind, bed, role), both ways; 12 pieces of the nerve-fibre bed differ (units' bed,
unchanged; its seeds are thinned by a rule that reads beyond the field).

## 08:52 ROUND 4 of looking (work/look/cmp_r4.png, lines_r4_fovea.png)
- Fovea, line drawing: the ring is an irregular polygon of arcs with cells of many sizes behind
  it; no second row. The hollows of the intermediate and of the deep bed are ragged.
- Deep slab through the instrument: wavy lines, stems a little brighter and branching, still a
  net of closed cells where real slabs show dotted pieces that converge. With the crude loss
  (0.35) the net opens but the pieces that stay have no order: the loss is blind to the fans.
- Superficial: irregular net, long cells in places; the many straight spokes of the trees and
  the crisp bright capillaries (the instrument) dominate.

## 08:54 Calibration and networks
- Length at 2 mm nasal, eight eyes (work/calibration_2mm_nasal.json): asked 42.5 / 23.2 / 25.7
  gives 26.8 / 23.8 / 22.6 mm/mm2 in beds 1 / 2 / 3 (targets 26.9 / 23.6 / 21.7); between
  eyes the superficial bed runs from 19.9 to 33.6 (the drawn vessels take 5.8 to 8.5 mm/mm2 of
  the window and the bed cannot stand on them). Lumen 6.89 +- 1.01 um (ties of 8 and 9.4 um
  count as capillaries under 10 um). Nerve-fibre bed (units') 25.6 against 21.0.
- Networks: 3 mm fields 4.3 to 5.9 s and 400 to 580 MB; 6 mm 16 s and 924 MB.
- Mistake: my first call of make_networks.py ran units' old list of fields (the new file had
  not been written because the command before it was refused). It built eyes 2001 and 57 at
  five fields, among them the disc field (6.7 s, 641 MB) and the temporal field (2.5 s): they
  ran without an error, which is worth knowing; moved to work/extra_fields/, not deliverables.
- Reference: round 1's units for eye 6001 from an unchanged copy of its files
  (work/units_ref/), 3 mm and 6 mm.

## 08:58 to 09:07 Matched measurement of the whole slab (proto/measure_matched.py)
- TRACINGS. My superficial slab (beds 0 and 1 with the drawn vessels) drawn as a tracer draws
  (binary, 9.9 um, lines of at least 15 um), four windows of 0.9 mm per eye, eight eyes; the
  same for units' network of eye 6001. Against regions 1 to 30:
  skeleton 35.5 (real 29.6; units 29.4), loops/mm2 209 (142; 163), loop area mean 1,500 (2,608;
  1,882), elongation 1.94 (1.94; 1.98), neighbours aligned 0.32 (0.26; 0.27), angles 146 / 94
  (152 / 91; 147 / 94), tortuosity 1.07 (1.08; 1.07), free ends 23 (58; 17).
  FINDING: at this resolution, with two beds and the trees drawn over each other, these
  statistics hardly tell a foam of islands from units' forest: elongation, alignment, angles
  and tortuosity agree with the real tracings for BOTH. What the tracing does say: the real
  slab shows fewer and larger loops and more free ends, that is, less than is there.
- With the crude loss (see.crude_loss; runs of 55 um of capillary dropped by a hash, thin first)
  at 0.4 my drawing has skeleton 30, 133 loops/mm2, loop area mean 2,380, 0.67 of the dark
  ground in loops (real 0.71): one loss brings four numbers home. Left over: median loop area
  980 against 1,470 and CV 2.0 against 1.2 (a random loss leaves the small loops and makes a
  few very large ones), free ends 87 against 58.
- BEDS ALONE at 2 mm nasal (eye 6001, lumens on a 1 um grid): four-way junctions 0.05 / 0.01 /
  0.05 (units 0.16 / 0.10 / 0.11); loop area 1,505 / 5,930 / 3,630 um2 against Chan's 3,954 /
  5,424 / 6,867. The superficial loops are small because the bed reaches Chan's length although
  the drawn vessels (6.6 mm/mm2 in that window) take a quarter of the ground; the deep loops
  are long (elongation 2.8) and a window of 1 mm cuts the long ones off, so the mean of the
  enclosed ones is low.
- PICTURES. OCTAGON deep slabs (36 eyes) against mine through the instrument copy, binarised
  by Otsu: real pictures have 0.14 of the dark ground in closed loops and 0.44 of the skeleton
  in pieces with a free end; mine 0.93 and 0.08 with every capillary drawn. With a crude loss
  of 0.6 (skeleton 17.8 against 18.0): 0.28 and 0.39; neighbours aligned 0.07 to 0.18 over
  the rounds (real 0.17); direction order in windows of 150 um 0.21 (0.27); loop elongation
  1.70 (1.88); patchiness 0.41 (0.53). Units at the same loss: order 0.27, alignment -0.03.
  Superficial pictures cannot be compared this way: Otsu's threshold follows the wide vessels,
  which the instrument copy draws no brighter than capillaries.

## 09:07 ROUND 5 (fitted on the picture statistics)
Deep pictures say: more direction and more patchiness. Intermediate aspect 1.3 to 1.6, deep
aspect away from venules 1.5 to 1.8, deep patch noise 0.22 to 0.30. Calibration unchanged
(26.8 / 23.8 / 22.7). Effect on the deep picture at loss 0.6: order 0.22 to 0.21, elongation
1.68 to 1.70: nothing to speak of. The order of a real deep slab is not reached by turning
these knobs; what is missing is which capillaries a device shows (those that converge).

## 09:14 ROUND 6 (found by measuring, not by looking)
- The ring as written lay 30 um (median; up to 104) outside the planned outline, the zone was
  0.348 +- 0.092 mm2 against 0.278 +- 0.101, and the first 45 um held 20 mm/mm2 against 30 to
  34: the first islands stand where the bed is sparsest, so the border fell half way to them.
- Pieces of the deep bed lay up to 60 um inside the planned outline of the superficial zone:
  the empty islands inside the edge of a bed were as sparse as the bed is at its edge.
Fixes: a row of cells of the bed on the outline (straight sides of 45 to 100 um, 12 um apart,
14 to 31 um outside the line of the zone cell), so that the ring is a polygon on the planned
outline; empty islands inside an edge at the full density; edge weight 0.55 to 0.4.
After: ring within 3 um (median) of the outline, 90th percentile 18 um; where a straight side
cuts a bump of the outline it lies up to 50 um inside it. Zone 0.290 +- 0.083 mm2; first 45 um
30.1 +- 2.2 mm/mm2; first 200 um over the plateau 0.90 +- 0.11 (target 0.78: too full).

## 09:22 ROUND 7 of looking (sheets/slabs_6001.png before this round: look/cmp_r6.png)
- Deep slab: small bright stars. Three arms, two branches and ribs a quarter wider make a star of
  100 um at 9.4 um per pixel: the fault that gave growth away. Stems now have two arms of 80 to
  160 um and one branch, and capillaries widen by 12 % over the last 60 um only.
- Superficial slab: patches of very fine mesh where the patch noise and a long aspect meet.
  Left as it is; named in design.md.

## 09:30 to 09:37 Last run, and what is delivered
- Round 7 as built: stems with two arms (three under a 60 um line) of 80 to 160 um and one
  branch; an arm or branch whose tip would lie in the hollow of the deep bed is left out (after
  the first build of round 7 a stem reached 23 um inside the planned outline of the zone).
  Looked at sheets/slabs_6001.png (round 6 state) and at sheets/rounds.png: the deep slab keeps
  its net; stems are short Y shapes.
- Everything that depends on the pattern was made again in one run (work/final_run.sh):
  calibration at 2 mm nasal (26.8 / 23.8 / 23.9; the deep bed rose from 22.7 because shorter
  stems leave more of its length under 10 um; left at +10 %, inside the tolerance of 12 %),
  nine networks, same-place test (132,426 of 132,426 pieces, every bed), tracings, bed
  statistics, pictures, sheets, measured.json, work/table.md.
- Times of the last run on the shared machine: 3 mm fields 4.2 to 9.1 s, 406 to 581 MB; the
  6 mm field 25 s (16 and 19 s in the two runs before), 945 MB.
- design.md: 2,976 words (tokens that hold a letter or a digit; the bars of the tables are not
  counted).

## What I did not do
- No flow, by the task. No look through the corrected instrument chain (coordinator's note of
  07:30): one copy of the export prototype only, slabs cut by bed label, no motion lines.
- AROMA (Zeiss) and the 6 mm OCTAGON slabs were not compared; one figure of An 2020 was looked at.
- ROSE was not opened. Giarratano regions 31 to 55 were never read.
- Units' nerve-fibre bed, crossing order and plan were left as they are, with their
  floating-point hashes and seeded generators.
- The join shares (every capillary that reaches a twig or a vein enters it) and the stems were
  set by assumption and by eye; pathway counts were not measured.

## Files I would have deleted and could not (a removal with a wildcard was refused; I did not retry it)
- work/extra_fields/ (67 MB): five networks of eyes 2001 and 57 built by mistake (see 08:54).
- work/n6001_3*, work/n6001_6* (test networks of intermediate rounds), cache/eye2001.pkl,
  cache/eye57.pkl, proto/__pycache__.
