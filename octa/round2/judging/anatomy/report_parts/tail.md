## 6. The intermediate bed against what is published

The coordinator's question: both designers say that the fans of the deep bed vanish when the intermediate bed
lies in the same slab; is the intermediate bed of the designs what is published (is it sparser, is it ordered
round the same venules)?

| | Published | units | lobules | sprouts | fitted |
|---|---|---|---|---|---|
| Length of capillaries: intermediate over superficial / over deep | 0.88 / 1.09 at 2 mm nasal (Chan 2012: 23.6 against 26.9 and 21.7 mm/mm2); by device 0.95 / 1.44 (Lavia 2019) | @@I_LEN@@ |
| Venules that drain it, over those of the deep bed; share of the deep bed's collecting venules that drain it too | 1.53 (An 2020: 181 against 118); 85 % (An 2020) to 97 % (Cabral 2022) | @@I_DRAIN@@ |
| Order round the venules of the deep bed (cos^2 of its capillaries to the direction of the nearest foot, within 150 um; 0.5 is none) | none described: 80 % of its venules form from two capillaries, where a deep venule collects a vortex (Cabral 2022) | @@I_ORDER@@ |
| The same for the deep bed, 15 to 50 um from the foot | above 0.5 (a vortex; no number) | @@D_ORDER@@ |
| Is it a plane? Mean inclination of its capillaries (degrees), beside the superficial and the deep bed | "the most three-dimensional and the most tortuous; vertical and oblique segments, irregular loops, few closed loops within the plane" (Chan 2012, An 2020); the deep bed planar | @@I_PLANE@@ |
| Share of the window at 2 mm nasal inside loops that its own vessels close in the plane; mean loop area (um2) | few closed loops; 5,424 um2 for the loops that could be measured (Chan 2012) | @@I_LOOPS@@ |

What the numbers say. The intermediate bed of every design is as long as the deep bed and a little shorter than
the superficial one, as published; it is not sparser than published and should not be made sparser to let the
fans show. It is drained at one and a half times as many places as the deep bed, most of them the same
venules, as published (this is units' plan, kept by all three designs). Its capillaries have no order towards
those venules (0.51 to 0.53), and that too agrees with what is published: no source describes a vortex in the
intermediate bed. So a slab that holds both beds is, by anatomy, half fan and half not: with the two lengths
about equal, the order of the two together is the mean of the two rows (about 0.60 in lobules, 0.54 in
sprouts and 0.61 in fitted close to a foot, by my arithmetic from the rows, not a measurement of a slab). Giving the
intermediate bed the lobules of the deep bed, which the lobules designer proposes, would leave what is
published.

Where the designs do differ from the published intermediate bed is its third dimension. It is described as
the bed with the most vessels out of the plane and the fewest loops closed within it; in every design it is a
flat mesh, inclined by 5 to 9 degrees (less than the designs' superficial bed), closed over 0.96 to 1.00 of the
window, with loops a third to a half larger than the ones Chan measured. A real slab cut by depth would hold of such a
bed short pieces seen from above and broken loops, not a second closed net of one line width over the fans.
That is a reading for the designers and for the instrument judge to test; I measured graphs, not slabs. One
more number bears on the same question: the fans themselves are weak. The way along the vessels from a place
of the deep bed to its venule is 1.25 (lobules) to 1.46 (units) times the straight distance, where a fan of
straight ribs has 1 and a honeycomb 1.2 to 1.3, and close to a foot cos^2 is 0.57 to 0.72 where a star has 1.

## 7. What this judging does not cover

- Eight eyes for anatomy, one eye (6001) for flow and for reach, ten eyes for "same tissue" (three pairs of
  fields with one centre, eight pairs with two centres, one field with an odd centre). Spreads between eyes
  are given; a difference between two designs smaller than the SD of a row is not a difference.
- Nothing was measured on real pictures or tracings, and no rater saw anything for this report. Where real
  values of tracings appear they are the designers' own, by their codes, and marked.
- The flow rests on the specification's boundary conditions as I read them (section 1). With the other
  reading (case B: the roots of one thin arterial part share a pressure) the spread over the three beds falls
  from 1.2 to 1.4 to 1.1 to 1.2 in the three designs and the share nearly at rest stays at 9 to 11 %: lower,
  and still above what is asked. No design was asked to solve flow, and none is judged on it against the
  others beyond what the rows say.
- "On no way from an artery to a vein" is a lower bound (ends cut by the edge of a field count as open).
  "At one depth" for crossings is by the radii as saved; a design that set its depths to avoid such crossings
  by a micrometre would pass it.
- For lobules I show that two fields differ and name the rules that take things in order; I did not trace the
  chain from the edge of a field to the vessel that differs.
- The design fitted was delivered while this judging ran. It went through the same code without a change to
  the measures; the pipeline was made general for it (a prototype without a halo parameter), and the same
  commands run on any further design (`code/README.md`).
- Timings are from a machine that other jobs shared; two runs of one field differ by up to a quarter.
- Things all designs inherit from units and that are not the designers' to answer in this round, but that a
  reader of the table should know: the nerve fibre bed is 18 to 23 % over its target at 2 mm nasal (24.8 to
  25.8 against 21.0 mm/mm2) and is not the same in two fields; drawn arteries pass through drawn veins in 6 of
  623 crossings; 17 vessels per mm2 that are not drawn pass through the lumen of a drawn vessel; the lumen of
  units' collecting venules (13.6 um) is below the target, which the three designs corrected.

## 8. Files

All under `round2/judging/anatomy/`.

- `report.md`, `report.json` (every row of the table as text, the rules with the numbers behind them).
- `log.md`: the running log, with times, hypotheses, what was run and what came out, mistakes included.
- `code/`: the judge's code. `README.md` says how to run it on another design; `selftest_r2.py` and
  `selftest_flow.py` are the checks on synthetic networks.
- `work/m/<design>/<network>.json`: every measurement of every network; `work/flow/`: the solves;
  `work/rules/`: the comparisons piece by piece; `work/table.json`, `work/rules.json`: what the report is made
  from; `work/look/`: two pictures of crossings in lobules (no real data in them).
- `nets/<design>/`: the fields built by the judge, with what each cost (`*.build.json`); `build/<design>/proto`:
  the unchanged copies of the prototypes.
- `work/md5_delivered_*.txt`: checksums of what the designers delivered, taken before and after.
