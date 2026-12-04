# Running log: the spokes of the superficial slab (thin twigs of the trees)

Kept by the agent of this task. Times are UTC on 2026-12-03, read from the clock. Newest entries at the
bottom. Each entry: what was looked at or run, the hypothesis (H), what came out (R), what follows.
Everything written by this task is under `octa/twigs/` (code in `code/`, scripts and numbers in `work/`,
sheets in `sheets/`, tiles in `tiles/`, the key in `key/`); a picture that shows a ROSE image goes under
`octa/restricted/_sheets/twigs/` and nowhere else. `OCTA/` stands for
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/`.
Python: `twigs/run.sh SCRIPT` (pinned engine, kit and `code/` on the path, one thread, no window).

## 10:20 Start: what is on disk, and three things found while reading

Read: the task; `design/capillaries_spec.md` sections 0, 1.2, 1.3, 4, 5.4; `design/judging/spec_log.md` E5
with `spec_work/e5_twig_cut.py` and its JSON; `research/plexuses_verified.md` (table of targets) and
`research/plexuses.md` section E; `data/inventory_checked.md` (OCTAGON, AROMA); `restricted/README.txt`;
`eval/splits.json`; the three design documents and prototype READMEs of round 2 and `design/units/design.md`;
`design/judging_instrument/measure_code/measures.py`, `realdata.py`; `spec_work/LOG.md` (E3 to E6) and
`scripts/e6_slab_rule_display.py`; `design/growth/proto/hemo.py`; `round2/judging/render/README.md` and
`LOG.md` (to its entry of 10:07); the sheets `fitted/sheets/slabs_6001.png`, `lobules/sheets/slabs_6001_triton.png`,
`sprouts/sheets/eye6001_slabs_beside_real.png`.

Found:

1. **The circle of the quoted counts has a radius of 1.2 mm, not a diameter.** The task says "the circle of
   1.2 mm diameter"; `e5_twig_cut.py` counts on `radius in (1.2, 0.6)` and the numbers quoted (25.6 and 23.2
   without a cut, 14.4 and 14.0 at 15 um, 9.0 and 8.9 at 20 um) are those of the radius 1.2 mm
   (`e5_twig_cut.json`, `kept_across_circle_1.2`). On the radius 0.6 mm the same eyes have 6.0 and 7.1 without
   a cut, 1.6 and 3.5 at 15 um, 1.0 and 1.5 at 20 um. The research table (row 38) also says "a circle of 1.2 mm
   radius" for the 9 pairs of histology. So this task counts on 0.3 to 1.0 mm as asked and adds 1.2 mm for the
   comparison with E5.
2. **The networks of round 2 are version 0 of the format** (the kit's, with `role`, `unit`, `link` added by
   "units"): role 0 is "drawn vessel" for every row of the node table, there is no pathway role, no
   `tree_segment`, no `strand`. The cut of section 4 exists in two of the three designs only as a rule of the
   bed ("twigs below 15 um" feed and drain; arteries of 15 um and more have a wall or a free zone). A rule of
   this task therefore finds the pathway twigs itself: by the lumen of a drawn piece against the lumen that the
   flow of the cut has in this eye (the lumen of a row of the node table is a function of its flow and its type
   alone, an invariant of the engine: `geometry.diameter_um`), 15.03 um x the eye's `caliber` (x
   `vein_to_artery` for a vein).
3. In these files a drawn piece runs from the child towards the parent (`a` is on the side of the tip): every
   node is `a` of at most one drawn piece. Version 1 of the format says the opposite. The code finds the sense
   from the table (which of `a`, `b` no node carries twice) and does not assume one.
4. Within the 3 mm field the thinnest drawn vessel of eye 6001 has 10.1 um (the whole eye: 8.2 um): in the
   macula a drawn vessel carries at least three tissue sites.
5. The pathway counts of histology that the specification compares its twigs with (9 to 11.6 and 10 to 11 per
   mm2) are counts of third-order vessels in the research table (a3 17.9 +- 4.2 um, "arteriole leaving the
   artery"; row 37 "count a3 and v3 segments per area"); the lumens the task names (10.9 and 12.1 um) are those
   of the second order. The twigs below the cut (10.5 to 15 um in an eye of average calibre) lie between the
   two. Kept in mind for rule T1.

Renderer: `round2/judging/render/README.md` exists (10:15), `report.md` does not; the module is still being
calibrated (its log, 10:07). Decision deferred to the moment the first render is needed.

## 10:25 to 10:50 The counter (`code/spokes.py`), built against synthetic pictures (`code/synth.py`, `code/test_spokes.py`)

What it does is written at the top of `code/spokes.py` (centre, circles, crossing, course, cross-section,
brightness, width, local bed, stands out, straightness, angle, spoke, direction). Plateau V, vessel mask
and zone are the judge's (`measures.py`), unchanged. How it came to its present form:

- H: "a vessel stands out when its brightness or its width is 3 robust SDs above the crossings about it".
  R: refuted on synthetic pictures three times over (`work/try2.py` to `try9.py`).
  1. Width from the mean cross-section over 100 um is 2 to 8 um too wide in a bed, because capillaries join the
     side of a vessel; the median of three thirds no better; the pointwise median of all profiles worse (+5 to
     +10 um: in a dense bed the ground beside a vessel is a shoulder without a minimum). The least of three
     thirds is within 3.6 um (SD 3 to 4.5 um) for lumens of 20 to 60 um. Taken, for brightness too.
  2. Where vessels converge on the zone they are a third of the crossings and hide each other: 2 to 8 of 12
     known vessels found on the two inner circles. Clipping the bed statistics at 2.5 SD and taking the
     crossings that stand out from the bed (four rounds) gives 12, 12, 12.8, 14.1, 11.9 on five circles.
  3. A bed alone (log-normal brightness per capillary, spread as measured on OCTAGON: 0.09 to 0.12 V) gave 2.5
     alarms per circle with "either excess at least 3". The rule taken, "the excesses of brightness and of
     width, negative ones as nothing, add up to at least 4", gives 1.1 per circle and finds 5.97 of 6 known
     vessels of 26 to 60 um; a sum of 5 gives 0.4 and loses a third of the vessels of 20 to 26 um.
- H: "the thin straight twigs of the tell stand out by brightness." R: refuted before any render was made.
  Thirty straight radial lines of 14 um that read 0.70 V in a bed that reads 0.47 +- 0.08 V: 4 of 30 stand out
  per circle by any rule tried. A capillary bed is that uneven (real Triton: SD 0.11 to 0.15 V between
  crossings). What gives such lines away is that they are straight and point at the zone. So a second
  quantity was added: a **spoke** is a crossing whose course is straight over 200 um (length over chord at
  most 1.03) and within 20 degrees of the radius, counted among all crossings whether they stand out or not.
  The same thirty lines give 22.7 spokes per circle; a bed alone 0.5.
- Found while testing the direction of a bed: a line is the more likely to cross a circle the nearer it runs
  to the radius (as the cosine), so a bed without any direction has 0.34 of its crossings within 20 degrees
  of the radius and a mean cos 2(angle) of +0.33, not 0.22 and 0. Measured on such a bed: 0.42 and +0.41 (the
  peak finder adds a little). Every direction number of this task is to be read against that.

`code/test_spokes.py` (40 s; `work/test_spokes.json`, `work/test_spokes.log`), ten tests, all pass:

| Test | Known | Measured |
|---|---|---|
| A centre | four zones up to 400 um off the middle | 6 to 10 um off |
| B width, brightness | vessels of 20 to 60 um alone and in a bed | mean width within 2.2 um alone, 3.6 um in a bed (SD 3 to 4.5); brightness within 0.05 V |
| C count | six vessels of 26 to 60 um on five circles, six pictures | 5.97 of 6 found; 0.77 more per circle stand out |
| D alarms | a bed without vessels | 1.13 per circle stand out (most 4) |
| E angle | straight vessels at 0 to 90 degrees to the radius | mean absolute error 3.7 degrees, largest 9.7; a radial vessel reads 4 |
| F straightness | straight, arcs of 300 and 150 um, waves | length over chord within 0.022 up to 1.05; 1.15 reads 1.08 to 1.11 |
| G partial circle | twelve vessels, zone 0.85 mm off the middle | 12.0, 12.0, 12.8, 14.1, 11.9 per whole circle |
| H thin lines | 12 um, reading 0.55 to 0.95 V on a bed of 0.47 +- 0.08 V | stand out 0.31, 0.44, 0.38, 0.56, 0.88; counted as spokes 0.31, 0.62, 0.69, 1.00, 0.94 |
| I direction | a bed without direction; the same with thirty radial twigs | 0.42 within 20 degrees, 0.5 spokes per circle; 0.75 and 22.7 spokes (30 are there), 4.2 stand out |

So the numbers of this task carry these errors: a count of vessels that stand out has about one alarm per
circle in it and misses about 1 in 10 vessels of 20 to 26 um; a spoke count sees 7 of 10 thin straight radial
lines that are a little brighter than the bed and nearly all that are clearly brighter.

10:50 `work/measure_real.py` started on the real superficial slabs (OCTAGON 36, AROMA graded Good 109, ROSE-1
training folder 30: numbers only, no places, no names).

## 10:55 Real slabs measured (`work/real_spokes.json`; table by `code/tables.py`)

OCTAGON 36 eyes (Triton 3 mm), AROMA 109 scans graded Good (PLEX Elite 3 mm), ROSE-1 training folder 30
scans (AngioVue 3 mm; kept as numbers without places or names). 1 s a picture. Mean ± SD between pictures:

| Circle (mm) | Vessels that stand out (Triton / PLEX / AngioVue) | Their width (um) | Their length over chord | Straight | Within 20 degrees | Spokes among all crossings | All crossings | All crossings within 20 degrees |
|---|---|---|---|---|---|---|---|---|
| 0.30 | 0.2 / 0.2 / 0.1 | - | - | - | - | 0.0 / 0.0 / 0.0 | 7 / 9 / 3 | 0.13 / 0.18 / 0.20 |
| 0.45 | 1.9 ± 1.6 / 2.0 ± 1.6 / 1.7 ± 1.5 | 24 / 25 / 25 | 1.13 / 1.11 / 1.07 | 0.20 / 0.24 / 0.31 | 0.20 / 0.33 / 0.19 | 0.2 / 0.4 / 0.2 | 20 / 21 / 15 | 0.23 / 0.27 / 0.25 |
| 0.60 | 4.5 ± 1.5 / 5.1 ± 2.1 / 5.3 ± 2.3 | 24 / 25 / 24 | 1.07 / 1.06 / 1.06 | 0.26 / 0.36 / 0.34 | 0.47 / 0.39 / 0.36 | 0.8 / 1.1 / 0.8 | 29 / 30 / 28 | 0.32 / 0.28 / 0.28 |
| 0.80 | 8.9 ± 2.3 / 9.2 ± 2.2 / 10.1 ± 2.8 | 25 / 26 / 25 | 1.04 / 1.04 / 1.03 | 0.49 / 0.45 / 0.50 | 0.40 / 0.40 / 0.34 | 2.2 / 2.0 / 1.7 | 43 / 42 / 42 | 0.32 / 0.32 / 0.30 |
| 1.00 | 11.9 ± 2.5 / 12.6 ± 2.5 / 12.4 ± 3.1 | 27 / 27 / 27 | 1.03 / 1.03 / 1.02 | 0.53 / 0.53 / 0.62 | 0.40 / 0.39 / 0.34 | 3.2 / 3.0 / 2.7 | 54 / 53 / 52 | 0.33 / 0.32 / 0.27 |
| 1.20 | 15.5 ± 2.6 / 15.5 ± 2.9 / 13.7 ± 2.9 | 28 / 28 / 28 | 1.03 / 1.03 / 1.02 | 0.57 / 0.56 / 0.63 | 0.38 / 0.34 / 0.39 | 3.6 / 3.3 / 4.0 | 66 / 63 / 61 | 0.32 / 0.32 / 0.31 |

R: three devices and three sets agree to within their spread. Read against what is known:
- On the circle of 1.2 mm radius 14 to 16 vessels stand out: the 7 pairs that are "obvious" on a 3 mm scan
  (Bonnin 2015) to the 9 pairs of histology (Yu 2010). The counter was not tuned to this.
- The vessels that stand out are thin in the picture: 24 to 28 um apparent width (about 18 to 22 um of lumen
  by Mo's +5.7 um), 0.65 to 0.85 V; fewer than one in eight is 35 um wide.
- They are not straight near the zone (length over chord 1.07 at 0.6 mm, a quarter straight) and straighter
  outside (1.03 at 1.2 mm, over half straight), and they do not point at the zone more than a bed without
  direction does (0.34 to 0.47 within 20 degrees against 0.34).
- The bed itself runs round the zone at 0.3 to 0.45 mm (0.13 to 0.27 within 20 degrees; mean cos 2(angle)
  -0.30 to +0.11 against +0.33 for no direction), as the designer of "fitted" found on tracings.
- Bed: 0.38 V on the least-of-thirds reading, spread 0.08 V between crossings, width 19 to 21 um.

## 10:58 What the trees hold on the same circles (`code/treestats.py`, `work/tree_counts_6001_6008.json`)

Node tables of the eyes 6001 to 6008 (grown with the pinned engine, kept under `work/eyes/`; calibre trait
0.905 to 1.039, engine zone radius 0.37 to 0.51 mm). Rows whose segment crosses a circle, by the lumen the
row would have in an eye of average calibre (mean ± SD of eight eyes, range):

| Circle (mm) | All | under 12 | 12 to 15 | 15 to 18 | 18 to 20 | 20 to 25 | 25 and more | kept at 15 | kept at 18 | kept at 20 | real: stand out |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.45 | 4.5 ± 2.3 (0 to 7) | 1.6 | 1.1 | 0.5 | 0.4 | 0.1 | 0.8 | 1.8 ± 1.5 | 1.2 ± 1.2 | 0.9 ± 1.0 | 1.7 to 2.0 |
| 0.60 | 15.4 ± 3.0 (9 to 18) | 5.9 | 4.0 | 2.6 | 1.1 | 0.8 | 1.0 | 5.5 ± 1.8 (2 to 8) | 2.9 ± 1.6 | 1.8 ± 1.2 | 4.5 to 5.3 |
| 0.80 | 31.5 ± 1.8 (29 to 34) | 6.9 | 9.9 | 6.6 | 2.9 | 2.6 | 2.6 | 14.8 ± 2.1 (12 to 18) | 8.1 ± 2.0 | 5.2 ± 2.2 | 8.9 to 10.1 |
| 1.00 | 37.5 ± 2.7 (33 to 41) | 6.8 | 8.2 | 6.4 | 3.2 | 6.5 | 6.4 | 22.5 ± 3.3 (19 to 27) | 16.1 ± 3.0 | 12.9 ± 1.8 | 11.9 to 12.6 |
| 1.20 | 48.0 ± 3.6 (42 to 53) | 8.4 | 12.0 | 6.9 | 2.9 | 7.2 | 10.6 | 27.6 ± 2.3 (23 to 30) | 20.8 ± 1.5 | 17.9 ± 1.6 (15 to 20) | 13.7 to 15.5 |

On 1.2 mm these eyes have 23.6 arteries and 24.4 veins (E5's eight eyes: 25.6 and 23.2), 27.6 kept at 15 um
(E5: 14.4 + 14.0 = 28.4) and 17.9 at 20 um (E5: 17.9). So the eyes of this task are average eyes in this
respect, and one eye differs from another by 2 to 4 vessels per circle.

Direction and straightness of the rows themselves, from the node table (length over chord over 200 um along
the tree; mean of the eight eyes):

| Circle (mm) | kept at 15: within 20 degrees / straight / median angle | below 15: within 20 degrees / straight / end within 100 um |
|---|---|---|
| 0.60 | 0.32 / 0.66 / 30 | 0.41 / 0.61 / 0.65 |
| 0.80 | 0.43 / 0.74 / 23 | 0.45 / 0.66 / 0.41 |
| 1.00 | 0.50 / 0.81 / 20 | 0.35 / 0.69 / 0.52 |
| 1.20 | 0.47 / 0.75 / 22 | 0.42 / 0.53 / 0.46 |

R, and it changes how the tell is to be read:
- H (the task's wording): "too many straight thin vessels running toward the fovea". The trees are not much
  more radial than real vessels: 0.32 to 0.50 of the rows within 20 degrees where real vessels that stand out
  have 0.34 to 0.47. They are **more numerous** (all rows: 3 times the real count of vessels that stand out on
  every circle from 0.6 mm; kept at 15 um: 1.2, 1.6, 1.8 and 1.8 times on 0.6, 0.8, 1.0, 1.2 mm) and
  **straighter** (two thirds to four fifths straight over 200 um; real: a quarter at 0.6 mm, half at 1 mm).
  A third of a large number of straight lines within 20 degrees of the radius is what reads as spokes.
- The count that real pictures show on 1.0 and 1.2 mm is what the trees keep at 20 um (12.9 and 17.9 against
  12 and 15), on 0.6 and 0.8 mm what they keep at 15 to 18 um (5.5 and 14.8, 2.9 and 8.1, against 5 and 9.5).
  No single cut gives the real count on every circle: outside 0.8 mm the trees hold too many vessels of 15 to
  20 um, inside they are short of nothing.

## 11:05 The rules as functions (`code/twigs.py`), the flow (`code/flow.py`), and the renderer

- `twigs.py`: `tree_of(eye, cut)`, `drawn_of(net, eye, cut)` (every drawn piece is put on its row of the node
  table by the place of its middle: all 10,966 pieces of lobules 6001 lie on a row to 3e-16 mm, with the row's
  lumen exactly), `t0`, `t1_lumen` (taper, cap), `t2_course`, `t3_depth`, `apply(net, "T1+T2+T3@20")`.
  0.4 to 1.0 s per 3 mm network.
- Eye 6001, 3 mm with margin: 241 twigs below 15 um, one tip each, 177 um long in the median (a tenth over
  322 um, the longest 509 um), 3.25 mm/mm2 in the field (kept: 4.18). Patterns of their units: 23 % feed or
  drain no superficial bed (26 arterial "I"; 29 venous "ID", "I", "D").
- H: T3 can be applied wherever the unit says so. R: no. In lobules and sprouts nothing superficial hangs on
  those 55 twigs; in fitted a superficial tie hangs on 61 of its 68 (the design ties its bed to every twig
  whatever the unit says). So T3 takes a twig only if nothing of beds 0 or 1 hangs on it in the network
  (`only_free`); in fitted that leaves 7.
- `flow.py`: everything that is not a drawn piece of 20 um or more is solved (the same set for every rule);
  inflow of the node table at the arterial inlets, the pressure of the venous tree at the drains
  (section 5.4). Lobules 6001 as delivered: 114 inlets, 232 drain nodes, 1.1 s; pressure needed at the
  inlets 47.7 mmHg in the mean (33.9 to 74.0) where the arterial tree has 49.2 (38.7 to 56.3); capillary
  speed of bed 1: mean 0.34 mm/s, median 0.20, SD over mean 1.22, 11.8 % of the length below a tenth of the
  mean (the known faults of all designs; here only the change by a rule matters).
- Renderer: `round2/judging/render/README.md` is there; its log (10:44) says that the harness refuses a file
  named `report.md` from a subagent, so that file will never exist; the calibration of Triton was running at
  11:07. The same refusal met this task at 11:10 ("Subagents should return findings as text, not write report
  files"): the report of this task is therefore the closing part of this log and the answer returned, and
  no file `report.md` is written.
- The prototypes are run from byte copies under `work/protos/` (their eye caches fill there, the design
  folders are not written to). Check: the copy of lobules builds eye 6001 with the same nodes, segments and
  layer file as delivered, byte for byte. 11:12 the 24 networks of the panel started (`work/build_panel.sh`:
  seeds 6401 to 6424, odd lobules, even fitted).
- A removal that I asked for (four check files under `work/nets/check/`, 9 MB) was refused by the shell's
  safety check. They stay; nothing of this task deletes files.

## 11:20 The 24 networks of the panel are built; how the designs' capillaries wave (`code/bedwave.py`)

`work/nets/panel/`: lobules for the odd seeds 6401 to 6423, fitted for the even ones 6402 to 6424 (20 to 40 s
each on the busy machine, 0.5 to 0.6 GB).

Superficial capillaries of eye 6001 (`work/bedwave_6001.json`):

| | lobules | fitted | sprouts |
|---|---|---|---|
| strand between two junctions: median length (um) | 39 | 28 | 39 |
| strands of 60 um and more: rms distance from the chord (um); length over chord; wavelength (um) | 5.8; 1.07; 129 | 5.5; 1.04; 133 | 8.3; 1.13; 131 |
| a path of 200 um through the bed (least turn at every junction): length over chord; rms from a straight line (um); share straight | 1.22; 10.7; 0.03 | 1.58; 14.8; 0.002 | 1.57; 13.1; 0.001 |
| real vessels that stand out, same two numbers by spokes.py (Triton / PLEX / AngioVue) | 1.03 / 1.03 / 1.03; 5.6 / 5.6 / 4.8 um | | |

- T2 takes its numbers from the second row: a wave of 6 um (rms) at 70 to 170 um (`twigs.T2_DEFAULTS`).
- **T4 is dropped, for three reasons.** (1) What it would look like is the third row: a chain of bed capillaries
  over 200 um has a length over chord of 1.22 to 1.58 and lies 11 to 15 um (rms) off a straight line; real
  vessels that stand out have 1.02 to 1.04 and 5 to 6 um (measured, noise of the picture included). A twig laid
  on such a chain would be three to ten times as crooked as any real vessel of its calibre. (2) It is a rule of
  one design, not of the trees: in lobules capillaries leave a twig over its last 0.3 mm, in sprouts at a few
  places, in fitted a tie hangs on every twig all along and the nearest chain is the border of the twig's own
  empty cell, parallel to it at 10 to 20 um: there T4 would draw the same straight line again, beside the old
  one. The specification's own bed has no prototype to try it on. (3) Its purpose, a course that is not
  straight, is served without the bed graph by a wave of the twig itself (T2, T6), which has no flow cost.
- T6 (not in the task) is the same wave with what real vessels show: 8 um (rms) at 150 to 400 um to begin
  with (`twigs.T6_DEFAULTS`); to be set on the measured straightness of real vessels.
- Real vessels that stand out, by apparent width (Triton; the other two devices alike): under 22 um length
  over chord 1.043 and 36 % straight; 22 to 30 um 1.036 and 46 %; 30 um and more 1.017 and 68 %. By circle:
  1.08 at 0.45 mm, 1.05 at 0.6 mm, 1.03 from 0.8 mm. The bed followed the same way: 1.17.

## 11:22 The flow of eye 6001 before and after each rule (`code/flow_rules.py`, `work/flow/*.json`)

70 arterial twigs below 15 um with base and tip in the field. "Given": the inflows of the node table at the
114 inlets. "Held": the inlets held at the pressures that T0 needed. Lobules (fitted in brackets):

| Rule | Fall of pressure along an arterial twig, median; 90th percentile (mmHg) | Pressure needed at the inlets, mean (the tree has 49.2) | Held: inflow against T0 | Held: capillary speed, bed 1 median; beds 2 and 3 mean, against T0 |
|---|---|---|---|---|
| T0 | 3.6; 7.0 (3.8; 7.0) | 47.8 (38.4) | 1 | 1; 1; 1 |
| T1 taper | 7.1; 12.4 (6.8; 10.5) | 51.7 (40.9) | 0.87 (0.84) | 0.91; 0.81; 0.80 (0.91; 0.79; 0.79) |
| T1 cap | 5.5; 10.5 (5.6; 8.7) | 49.8 (40.1) | 0.92 (0.88) | 0.94; 0.91; 0.90 (0.92; 0.89; 0.90) |
| T1 taper and cap | 8.3; 14.4 | 52.7 | 0.84 | 0.87; 0.78; 0.77 |
| T2 | 3.8; 7.1 (3.9; 7.1) | 48.1 (38.6) | 0.99 (0.99) | 0.99; 0.99; 0.98 |
| T3 | 3.7; 7.3 (3.8; 7.0) | 47.8 (38.4) | 1.00 (1.00) | 1.00; 0.99; 1.00 |
| T6 | 3.8; 7.1 (3.9; 7.2) | 48.0 (38.5) | 0.99 (0.99) | 0.99; 0.99; 0.99 |
| T1 + T6 + T3 | 7.4; 14.4 (6.9; 10.7) | 52.2 (41.1) | 0.86 (0.83) | 0.90; 0.80; 0.79 |
| T1, cut at 20 um | 6.0; 14.2 (6.0; 10.0) | 52.4 (41.7) | 0.84 (0.80) | 0.88; 0.80; 0.78 (0.88; 0.77; 0.78) |

With the inflows given, the capillary speeds do not move (bed 1: median 0.217 to 0.228 mm/s, SD over mean 1.22
to 1.23, slow share 0.120 to 0.124 under every rule): what a rule costs shows in the pressure, or in the flow
when the pressure is held.

R: course and depth cost nothing (1 % of the flow at most). **The taper costs 4 mmHg at the inlets (8 % of
what they need), or 13 to 16 % of the flow at held pressure, and a fifth of the flow of the two deeper beds**,
which hang on the tip of the twig, where the taper is narrowest. The reason is in the networks: the vessel
between beds that hangs on a tip has 10.4 or 14.4 um (arteriolar; units' second and third order) and the taper
ends at 8.0 um above it, so the blood passes through a neck. By Murray's law (lumen^3 of a vessel = sum of
lumen^3 of what leaves it) a twig that carries one such vessel and five capillaries would have 16 um: the twigs
of the node table (10 to 14 um here) are not too wide for what hangs on them. A taper to the first order is
therefore not "what a vessel is"; it is a thinning for the picture's sake, with that price.

## 11:23 The same tissue in two fields (`code/same_tissue.py`, `work/same_tissue_6001.json`)

Eye 6001, the 3 mm field against the 6 mm field, each transformed by the rule on its own; pieces with their
middle in the 3 mm field proper, looked up by both ends to 1 nm (depth too), lumen to 1e-12 mm, kind, bed, role.
Rules T0, T1, T1cap, T2, T3, T6, T1+T6, T1+T6+T3, T1@20, T1+T6+T3@20:

- drawn pieces (6,453 to 6,458): 0 missing, 0 different, either way, in both designs, under every rule;
- other pieces: fitted 125,970, 0 missing, 0 different; lobules 112,727, 39 missing and 36 the other way, the
  same 39 and 36 as in the networks as delivered (its nerve fibre bed, known to its designer), none added.
- Cost: 0.4 to 1.0 s for a 3 mm network, 0.5 to 1.4 s for a 6 mm network, 0.7 GB at most (both networks in
  memory); the node table of the eye is read from `work/eyes/` (grown once: 7 to 11 s).

This holds because a rule takes everything from the node table and the place of a node (where along which
row, how far from base and tip), never from what the box of a field happens to hold. One exception by
construction: T3 looks in the network whether something superficial hangs on a twig (`only_free`); a twig cut
by the box could be judged differently in two fields. It did not happen here; in the package the plan of the
eye should say it, not the network.

## 11:25 The renderer, and the first picture through it

The renderer of round 2 will never have a `report.md` (11:05). Its chain was final at 10:15 (port to the final
specification), its Triton calibration finished at 11:15, AngioVue at 10:57; the numbers were not yet written
into its module (that waits for PLEX, which this task does not need). Taken: a frozen copy
(`work/renderer/octa_render.py`, md5 06a3fe0e...; `SNAPSHOT.txt`) with the calibrated numbers of the two
devices put in as its own `apply_calibration.py` does (`work/renderer/calibrated.py`): Triton B 0.50, speckle
0.30, white per picture, loss number 0.286; AngioVue B 0.32, speckle 0.45, white 1.243, loss number 0.653.
Mode "judging", form "loss" (the renderer's own graded loss of capillaries), no motion. Every picture of this
task comes from this copy. The noise seed of a picture is its eye, so two rules on one eye differ in the rule
alone. `code/render_rules.py` renders, measures and puts every crossing on the drawn piece under it (kept or
pathway, lumen class).

First picture: lobules 6001, Triton, T0 (`work/look/first_render_lobules6001_T0_beside_real.png`, beside
OCTAGON 20-29_2_R). 50 s.

| Circle (mm) | Stand out (real mean) | of them on: 25 um and more / 20 to 25 / 15 to 20 / below 15 / the bed | Spokes among all crossings (real) |
|---|---|---|---|
| 0.60 | 7 (4.5) | 1 / 1 / 2 / 1 / 2 | 1 (0.8) |
| 0.80 | 16 (8.9) | 2 / 3 / 6 / 4 / 1 | 4 (2.2) |
| 1.00 | 18 (11.9) | 5 / 7 / 2 / 3 / 1 | 7 (3.2) |
| 1.20 | 26 (15.5) | 10 / 9 / 3 / 4 / 0 | 12 (3.6) |

Crossings on twigs below 15 um (55): brightness 0.56 V, width 18.9 um; the bed about them 0.42 ± 0.08 V and
17.9 um; 22 % stand out, 5 % are spokes. Crossings on kept vessels (65): 0.81 V, 22.8 um; 83 % stand out, 32 %
are spokes.

R, against the wording of the task: **through this renderer the twigs below the cut are not what stands
out.** They read a sixth of the plateau above the bed, less than two of its SDs. What fills the picture is the
kept vessels of 15 to 25 um: nearly every one stands out, and there are 1.5 to 1.8 times as many as a real
picture shows. (The designers' sheets were made with their own copies of an instrument prototype, in which
every drawn vessel is near white.) To be confirmed on eight eyes and two designs (batch started 11:27).

## 11:34 The renderer wrote its calibrated numbers into its module; the frozen copy agrees with it

At 11:31 `round2/judging/render/work/apply_calibration.py` ran. The DEVICES entries of Triton and AngioVue in
its `octa_render.py` now hold the numbers that `work/renderer/calibrated.py` of this task puts into the frozen
copy, digit for digit (white 1.243; noise zones; residue 0.48; loss numbers 0.6525 and 0.2859). The other
differences between the two files are a comment, a line of a docstring and the loss in mode "experiment"
(not used here). So the pictures of this task are those of the renderer as it stood at 11:34.

## 11:48 Part 1 done: the tell in numbers, eight eyes, two designs, two devices (`work/renders/*.jsonl`)

Eyes 6001 to 6008 of lobules and of fitted as delivered (T0), Triton 3 mm and AngioVue 3 mm, after the
renderer's loss, 35 to 55 s a picture. Mean ± SD between pictures, per whole circle.

| Quantity | Set | 0.45 mm | 0.60 mm | 0.80 mm | 1.00 mm | 1.20 mm |
|---|---|---|---|---|---|---|
| vessels that stand out | real Triton (36) | 1.9 ± 1.6 | 4.5 ± 1.5 | 8.9 ± 2.3 | 11.9 ± 2.5 | 15.5 ± 2.6 |
| | lobules, Triton | 4.1 ± 2.6 | 6.0 ± 3.1 | 13.6 ± 3.1 | 20.0 ± 3.4 | 25.8 ± 3.7 |
| | fitted, Triton | 3.8 ± 2.4 | 9.6 ± 1.8 | 17.0 ± 3.9 | 24.4 ± 4.4 | 32.8 ± 4.5 |
| | real AngioVue (ROSE-1 training, 30) | 1.7 ± 1.5 | 5.3 ± 2.3 | 10.1 ± 2.8 | 12.4 ± 3.1 | 13.7 ± 2.9 |
| | lobules, AngioVue | 3.4 ± 2.1 | 6.5 ± 2.9 | 13.2 ± 3.8 | 19.8 ± 7.6 | 26.8 ± 10.3 |
| | fitted, AngioVue | 4.0 ± 2.8 | 9.0 ± 3.0 | 16.8 ± 5.7 | 25.1 ± 6.7 | 34.4 ± 7.1 |
| spokes among all crossings | real Triton | 0.2 ± 0.4 | 0.8 ± 1.0 | 2.2 ± 1.2 | 3.2 ± 1.7 | 3.6 ± 1.6 |
| | lobules, Triton | 0.0 | 2.8 ± 1.9 | 7.1 ± 2.5 | 10.2 ± 4.7 | 12.4 ± 3.4 |
| | fitted, Triton | 0.1 ± 0.4 | 2.4 ± 1.6 | 7.4 ± 3.0 | 10.2 ± 2.8 | 13.0 ± 2.0 |
| | real AngioVue | 0.2 ± 0.5 | 0.8 ± 0.8 | 1.7 ± 1.3 | 2.7 ± 1.9 | 4.0 ± 2.0 |
| | lobules, AngioVue | 0.1 ± 0.4 | 2.8 ± 1.2 | 7.8 ± 3.2 | 10.1 ± 4.4 | 13.4 ± 2.2 |
| | fitted, AngioVue | 0.4 ± 0.5 | 2.8 ± 1.8 | 7.5 ± 2.6 | 10.4 ± 4.0 | 12.6 ± 1.8 |
| of the vessels that stand out: straight over 200 um | real Triton / AngioVue | 0.20 / 0.31 | 0.26 / 0.34 | 0.49 / 0.50 | 0.53 / 0.62 | 0.57 / 0.63 |
| | lobules / fitted, Triton | 0.37 / 0.28 | 0.44 / 0.48 | 0.55 / 0.56 | 0.70 / 0.66 | 0.66 / 0.60 |
| their length over chord | real Triton / AngioVue | 1.13 / 1.07 | 1.07 / 1.06 | 1.04 / 1.03 | 1.03 / 1.02 | 1.03 / 1.02 |
| | lobules / fitted, Triton | 1.08 / - | 1.04 / - | 1.03 / - | 1.02 / - | 1.02 / - |
| within 20 degrees of the radius | real Triton / AngioVue | 0.20 / 0.19 | 0.47 / 0.36 | 0.40 / 0.34 | 0.40 / 0.34 | 0.38 / 0.39 |
| | lobules, Triton / AngioVue | 0.14 / 0.05 | 0.34 / 0.52 | 0.42 / 0.43 | 0.46 / 0.49 | 0.53 / 0.52 |
| their apparent width (um) | real Triton / AngioVue | 24 / 25 | 24 / 24 | 25 / 25 | 27 / 27 | 28 / 28 |
| | lobules / fitted, Triton | 23 / 23 | 23 / 22 | 23 / 21 | 24 / 23 | 25 / 23 |
| all crossings within 20 degrees (no direction: 0.34) | real Triton / AngioVue | 0.23 / 0.25 | 0.32 / 0.28 | 0.32 / 0.30 | 0.33 / 0.27 | 0.32 / 0.31 |
| | lobules / fitted, Triton | 0.31 / - | 0.41 / - | 0.42 / - | 0.41 / - | 0.44 / - |
| the bed: brightness; spread between crossings (V) | real Triton; AngioVue | 0.38; 0.078 and 0.41; 0.097 on every circle | | | | |
| | lobules; fitted, Triton | 0.41; 0.085 and 0.39; 0.055 | | | | |

Vessels that stand out by class of apparent width (um), per circle:

| Circle | Set | under 22 | 22 to 26 | 26 to 30 | 30 to 36 | 36 and more |
|---|---|---|---|---|---|---|
| 0.80 mm | real Triton / AngioVue | 2.0 / 1.7 | 3.9 / 4.3 | 2.1 / 3.4 | 0.5 / 0.7 | 0.4 / 0.2 |
| | lobules / fitted, Triton | 6.1 / 10.6 | 4.4 / 4.1 | 2.6 / 2.0 | 0.2 / 0.0 | 0.2 / 0.2 |
| 1.20 mm | real Triton / AngioVue | 1.5 / 0.8 | 4.4 / 3.2 | 4.6 / 5.0 | 3.3 / 3.6 | 1.7 / 1.1 |
| | lobules / fitted, Triton | 5.8 / 12.8 | 10.1 / 11.0 | 6.5 / 6.5 | 2.6 / 1.9 | 0.8 / 0.6 |

Where the crossings of a rendered picture lie in the network (mean of the circles 0.6 to 1.2 mm, Triton;
AngioVue within 0.1 of every share):

| On | Crossings per circle | Stand out (lobules / fitted) | Spokes | Brightness (V) | Width (um) | Straight | rms from a line (um) |
|---|---|---|---|---|---|---|---|
| drawn vessel of 20 um and more | 8.9 | 0.99 / 0.99 | 0.41 | 0.86 | 25.6 | 0.76 | 3.4 |
| drawn vessel of 15 to 20 um | 6.9 | 0.64 / 0.86 | 0.33 / 0.30 | 0.69 | 20.3 | 0.61 | 4.9 |
| twig below 15 um | 12.5 | 0.19 / 0.41 | 0.14 / 0.18 | 0.55 | 18.7 | 0.28 | 7.0 |
| bed | 25.8 | 0.03 / 0.04 | 0.02 / 0.00 | 0.39 | 17.7 | 0.03 | 11.2 |
| real: vessels that stand out | 10.2 | | 2.45 (all crossings) | 0.65 to 0.85 | 24 to 28 | 0.26 to 0.57 | 4.8 to 7.0 |

R: the tell, measured.
1. **Spokes** (straight over 200 um and within 20 degrees of the radius): 3.1 to 4.6 times the real number on
   every circle from 0.6 mm, the same in both designs and on both devices (the trees are the same). Of the 8.2
   per circle, 3.7 are drawn vessels of 20 um and more, 2.2 vessels of 15 to 20 um, 1.8 to 2.2 twigs below
   15 um, under 0.5 the bed. The real total is 2.45: the vessels of 20 um and more alone exceed it.
2. **Vessels that stand out**: 1.3 to 1.7 times the real number in lobules, 1.8 to 2.5 times in fitted. The
   difference between the designs is the bed, not the trees: fitted's bed is more even than a real one (spread
   0.055 V against 0.078), so twice as many twigs below 15 um stand out from it (0.41 against 0.19).
3. **Too many thin ones, too few wide ones**: on 1.2 mm a real picture has 5.9 vessels that stand out under
   26 um of apparent width and 5.0 of 30 um and more; lobules has 15.9 and 3.4, fitted 23.8 and 2.5.
4. They are **not more radial** than real vessels by much (0.34 to 0.53 within 20 degrees against 0.34 to 0.47)
   and only somewhat straighter (half to two thirds straight against a quarter to three fifths); the kept
   vessels of 20 um and more are straighter than anything real of their width (rms 3.4 um from a line against
   4.4 to 5.7 um; 76 % straight against 51 to 69 %).
5. Twigs below the cut of 15 um are a fifth to a third of the tell (2.4 to 5.1 of 16 to 21 vessels that stand
   out per circle; 1.8 to 2.2 of 8 spokes). The vessels between 15 and 20 um, which the specification keeps,
   are as large a part (4.4 to 6.0; 2.1 to 2.3). **A rule for the twigs below 15 um cannot remove more than a
   third of the tell; with the cut at 20 um, a half.**

11:48 second batch started (`work/batch2.sh`): flow of the rules with a cap and at the cut of 20 um; screening
of ten rules on lobules 6001 and 6002, Triton.

## 11:50 Flow of the rules with a cap, and of the rules at the cut of 20 um (`work/flow/*_more.json`)

Eye 6001, lobules (fitted in brackets); as at 11:22.

| Rule | Pressure needed at the inlets against T0 (mmHg) | Inlets that need more than the arterial tree has | Held: inflow against T0 | Held: bed 1 median speed; beds 2 and 3 mean |
|---|---|---|---|---|
| T0 | 47.8 (38.4) | 0.45 (0.10) | 1 | 1; 1; 1 |
| T6 + T3, cut 20 | +0.3 (+0.2) | 0.46 (0.11) | 0.99 (0.99) | 0.99; 1.00; 1.01 (1.00; 0.99; 0.99) |
| T1 taper, cut 18 | +4.4 (+3.1) | 0.55 (0.19) | 0.85 (0.81) | 0.90; 0.81; 0.79 (0.89; 0.78; 0.78) |
| T1 cap, cut 18 | +6.4 (+6.1) | 0.64 (0.34) | 0.77 (0.68) | 0.79; 0.80; 0.76 (0.76; 0.75; 0.80) |
| T1 cap, cut 20 | +9.2 (+8.9) | 0.66 (0.40) | 0.71 (0.61) | 0.71; 0.73; 0.69 (0.67; 0.69; 0.76) |
| T1 cap + T6 + T3, cut 20 | +10.0 (+9.3) | 0.67 (0.40) | 0.69 (0.60) | 0.70; 0.72; 0.67 (0.66; 0.68; 0.76) |

R: a cap at the second-order lumen for everything below 18 or 20 um takes a quarter to two fifths of the
blood at held pressure, or asks 6 to 10 mmHg more than the trees were asked before, at two inlets of three
more than the arterial tree has. **That starves the beds: the cap at a higher cut is rejected whatever it does
to the picture.** It also has no anatomy behind it: the vessels between 15 and 20 um are the third order of
histology (17.9 ± 4.2 um), not the second.

## 11:53 Screening started; T3 looked at in both slabs

`work/look/t3_lobules6001.png`: lobules 6001 under T0 and T3, superficial and deep slab. In the superficial
slab 1,021 pixels change by more than 40 grey (the 55 twigs that dive are gone from it; crossings found on
twigs below 15 um fall from 12.8 to 9.0 per circle); in the deep slab 1,223 pixels get brighter by as much:
the same twigs, now thin lines among the capillaries of the intermediate bed. At the scale of the picture the
deep slab looks as before: no spokes appear in it.

Kept for the full runs (eyes 6001 to 6004, both designs, both devices; queued 11:53 behind the screening):
T1 (taper, cut 15), T6 + T3 (cut 15), T6 + T3 (cut 20), T1 + T6 + T3 (cut 20).

## 11:58 Screening of ten rules (lobules, eyes 6001 and 6002, Triton; `code/screen.py`)

Per circle, mean of the circles 0.6 to 1.2 mm and of the two pictures; split by where the crossing lies in the
network (drawn vessel of 20 um and more / of 15 to 20 um / twig below 15 um / bed). One picture more or less
changes a count by 1 to 2: read differences under 1.5 as nothing.

| Rule | Stand out | on 20+ / 15 to 20 / below 15 / bed | Spokes among all crossings | on 20+ / 15 to 20 / below 15 / bed | Brightness on 15 to 20 / below 15 (V) |
|---|---|---|---|---|---|
| T0 | 15.6 | 8.4 / 3.6 / 1.9 / 1.8 | 6.6 | 3.5 / 1.6 / 1.1 / 0.4 | 0.68 / 0.56 |
| T1 taper | 16.4 | 8.8 / 4.1 / 1.2 / 2.2 | 6.2 | 3.6 / 1.5 / 0.8 / 0.4 | 0.68 / 0.53 |
| T1 cap | 14.1 | 8.4 / 3.0 / 1.8 / 1.0 | 6.6 | 3.4 / 2.0 / 0.9 / 0.4 | 0.68 / 0.53 |
| T2 | 16.0 | 8.1 / 3.5 / 2.8 / 1.6 | 6.5 | 3.4 / 1.6 / 1.0 / 0.5 | 0.68 / 0.56 |
| T6 | 15.0 | 8.2 / 3.1 / 2.2 / 1.4 | 6.2 | 3.5 / 1.8 / 0.6 / 0.4 | 0.68 / 0.56 |
| T3 | 16.8 | 8.6 / 4.2 / 1.1 / 2.8 | 6.6 | 3.8 / 1.4 / 1.0 / 0.5 | 0.68 / 0.54 |
| T1 + T6 + T3 | 16.5 | 8.1 / 4.6 / 1.4 / 2.4 | 5.9 | 3.4 / 1.4 / 0.4 / 0.8 | 0.68 / 0.51 |
| T6 + T3, cut 18 | 17.5 | 7.9 / 4.2 / 2.9 / 2.5 | 5.5 | 3.2 / 0.8 / 0.8 / 0.8 | 0.69 / 0.55 |
| T6 + T3, cut 20 | 16.6 | 8.0 / 3.5 / 2.9 / 2.2 | 5.6 | 3.2 / 0.8 / 1.0 / 0.6 | 0.67 / 0.55 |
| T1 + T6 + T3, cut 20 | 14.2 | 8.8 / 1.8 / 1.5 / 2.2 | 5.2 | 3.5 / 0.5 / 0.6 / 0.6 | 0.61 / 0.53 |
| T1 cap + T6 + T3, cut 20 (rejected by its flow) | 13.0 | 8.6 / 0.6 / 1.8 / 2.0 | 5.1 | 3.4 / 0.6 / 0.5 / 0.6 | 0.53 / 0.53 |
| real, Triton | 10.2 | | 2.45 | | |

R:
- H: "a taper makes the twigs sink into the bed." Refuted for the cut of 15 um: the twigs below it read 0.56 V
  before and 0.53 V after, the bed 0.41 ± 0.08 V; the number that stands out does not move (16.4 against
  15.6). There was little to sink: four in five did not stand out before.
- H: "the fine waviness of the capillaries (T2) breaks the straight line." Not seen: spokes on twigs 1.0
  against 1.1. A wave of 6 um on a line that the picture shows 19 um wide at 9.4 um a pixel is not resolved.
  T6 (8 um at 150 to 400 um) halves them (0.6), which is half a spoke per circle.
- T3 takes a quarter of the twig crossings out of the slab (12.8 to 9.2 per circle) and neither count moves,
  because those crossings seldom stood out or were followed as straight lines.
- With the cut at 18 or 20 um the course rule reaches the vessels of 15 to 20 um: their spokes halve (1.6 to
  0.8); the total falls from 6.6 to 5.6. Only a lumen rule at that cut lowers the number that stands out
  (15.6 to 14.2 with the taper, to 13.0 with the cap that the flow rejects).
- **No rule comes near the real numbers, and none can**: the drawn vessels of 20 um and more, which no rule
  touches, alone give 8.4 to 8.8 vessels that stand out (a real picture: 10.2, of which about one is an
  alarm of the counter) and 3.2 to 3.8 spokes (a real picture: 2.45 in all).

Dropped after the screening: T2 (no effect that T6 does not have more of), T1 cap at the cut of 15 um (no
effect on the picture, 8 to 12 % of the flow), every cap at a higher cut (flow). T4 was dropped at 11:20.
Kept for the full runs: T1; T6 + T3; T6 + T3 at 20 um; T1 + T6 + T3 at 20 um (running since 11:58).
Queued behind them (12:00): labels and section 4 numbers per rule (`work/label_counts.py`), the tiles of the
panel with rule A = T6 + T3 at 20 um and rule B = T1 + T6 + T3 at 20 um, the sheets.

## 12:12 What the screening pictures say about the course rule, and a third cut

Crossings on drawn vessels of 15 to 20 um, lobules 6001 and 6002, Triton: under T0 length over chord 1.021,
62 % straight, 4.4 um (rms) off a line; under T6 + T3 at the cut of 20 um 1.046, 33 %, 7.6 um. Real vessels of
that apparent width (under 22 um): 1.04, 36 to 44 %, 6.2 um; of 22 to 26 um: 1.03, 46 to 49 %, 5.5 to 5.8 um.
So T6 as set (8 um at 150 to 400 um) puts these vessels where real ones are, a little on the wavy side; 7 um
would be nearer. Left at 8 um: the full runs were under way, and the difference is inside the real quartiles.

Real vessels are that wavy at every width (36 um and more: 4.5 to 6.1 um off a line, half to two thirds
straight), and the drawn vessels of 20 um and more are not (3.4 um, 76 %): they are the largest single source
of spokes (3.5 of 6.6 per circle) and no rule of this task may touch them, with one exception that can be
argued:

H: the right cut for the *course* of a vessel is not 15 or 20 um but the lumen below which a fundus photograph
shows no vessel: 23.5 um in an eye of average calibre, the engine's own anchor ("the thinnest twig that a
fundus photograph shows", `geometry.GEOMETRY_PARAMS["twig"]`). Above it the course of a vessel is what the
fundus validation rests on, and a network that moved it would no longer lie on the fundus picture of the same
eye. Below it nothing was ever validated and nothing can be seen to disagree. Lumen and labels are another
matter (the label cut stays at 15 um). Queued behind the full runs (`work/batch4a.sh`): T6 + T3 at 23.5 um on
four eyes, its flow, its same-tissue check, and the labels of every kept rule, now with a count of crossings
whose two lumens overlap in depth (a course rule moves a vessel and must not push it into the one it crosses).

## 12:14 Does a waved twig run into the capillaries beside it?

H: a course rule moves a twig sideways by up to about 16 um and may push its lumen into a capillary of the bed
that it did not touch before (a false junction in a 3-D rendering, a merged vessel in a label).
Ran `work/touch_bed.py` on eye 6001 (3 mm): share of the length below the cut whose lumen meets the lumen of a
capillary that is not attached to it, before and after the rule.

| Rule | lobules, before | after | fitted, before | after |
|---|---|---|---|---|
| T6 + T3, cut 15 | 0.068 | 0.069 | 0.072 | 0.089 |
| T6 + T3, cut 20 | 0.081 | 0.083 | 0.096 | 0.122 |
| T6 + T3, cut 23.5 | 0.086 | 0.089 | 0.108 | 0.132 |

R: the designs already let 7 to 11 % of that length touch a capillary that is not attached (their capillaries
were laid without keeping clear of the drawn vessels by more than their own rule). The rule adds nothing in
lobules (0.2 points) and 2 to 3 points in fitted, whose capillaries run along the twigs. Not a new kind of
fault; noted as a cost of the rule in fitted. A design that adopts the rule should apply it before it lays its
capillaries (the rule is a function of the node table alone, so it can).

## 12:24 A name clash, fixed

`code/closing.py` failed with "module 'tables' has no attribute 'records'": `spokes.py` puts the judge's
`measure_code` folder first on the path, and that folder has a `tables.py` of its own. My module is now
`code/twigtables.py` (`code/tables.py` is left as it was: nothing of this task deletes or renames a file);
`closing.py` imports the new name; README says so.

## 12:30 The full runs are done (`work/renders/*.jsonl`, tables by `code/closing.py` in `work/closing_full.md`)

Eyes 6001 to 6004 of lobules and of fitted, Triton 3 mm and AngioVue 3 mm, superficial slab after the
renderer's loss, noise seed = eye: 8 pictures per device and rule. 58 pictures rendered in this batch, no
error. The table real beside each rule is in the closing section of this log. Difference of each rule from T0
on the same eye and design, mean of the circles of 0.6, 0.8, 1.0 and 1.2 mm (mean ± standard error of 8 pairs):

| Rule | Triton: vessels that stand out | Triton: spokes | AngioVue: vessels that stand out | AngioVue: spokes |
|---|---|---|---|---|
| T0 itself (mean of the four circles) | 17.9 | 7.5 | 18.3 | 7.7 |
| real (the same mean) | 10.2 | 2.45 | 10.4 | 2.3 |
| T1 (taper, cut 15) | -0.75 ± 0.79 | -0.28 ± 0.14 | -1.56 ± 0.92 | -0.09 ± 0.09 |
| T6 + T3 (cut 15) | +0.47 ± 1.13 | -0.72 ± 0.13 | -0.56 ± 0.52 | -0.62 ± 0.23 |
| T6 + T3, cut 20 | +0.94 ± 0.50 | -1.44 ± 0.16 | +1.22 ± 1.99 | -1.38 ± 0.26 |
| T1 + T6 + T3, cut 20 | -1.66 ± 0.70 | -1.78 ± 0.19 | -1.38 ± 2.18 | -1.62 ± 0.25 |

By where the crossing lies in the network (both devices, both designs, 16 pictures per rule; per circle):

| Rule | Stand out | on 20+ / 15 to 20 / below 15 / bed | Spokes | on 20+ / 15 to 20 / below 15 / bed | Straight on 20+ / 15 to 20 / below 15 | Brightness 15 to 20 / below 15 (V) |
|---|---|---|---|---|---|---|
| T0 | 18.1 | 8.4 / 4.7 / 4.0 / 1.0 | 7.6 | 3.6 / 2.0 / 1.9 / 0.2 | 0.76 / 0.59 / 0.32 | 0.68 / 0.55 |
| T1 | 16.9 | 8.5 / 4.7 / 2.7 / 1.0 | 7.4 | 3.6 / 1.9 / 1.8 / 0.2 | 0.77 / 0.58 / 0.30 | 0.68 / 0.52 |
| T6 + T3 | 18.0 | 8.4 / 4.9 / 3.7 / 1.0 | 6.9 | 3.5 / 1.8 / 1.2 / 0.3 | 0.76 / 0.56 / 0.21 | 0.67 / 0.54 |
| T6 + T3, cut 20 | 19.2 | 8.6 / 4.9 / 4.4 / 1.2 | 6.2 | 3.6 / 1.1 / 1.2 / 0.3 | 0.77 / 0.40 / 0.21 | 0.67 / 0.55 |
| T1 + T6 + T3, cut 20 | 16.6 | 8.6 / 3.7 / 3.1 / 1.2 | 5.9 | 3.5 / 1.0 / 1.0 / 0.3 | 0.77 / 0.37 / 0.19 | 0.63 / 0.53 |

R:
- The screening on two eyes held on eight pictures per device. The course rule takes spokes away where it
  acts and nowhere else: -0.7 per circle at the cut of 15 um, -1.4 at 20 um, on both devices, with standard
  errors of 0.13 to 0.26. Of the excess of T0 over real (5.1 on Triton, 5.4 on AngioVue) that is a quarter.
- It does not lower the number of vessels that stand out (+0.9 ± 0.5, +1.2 ± 2.0): a waved vessel stands out
  as a straight one does. Only the taper at the cut of 20 um lowers it (-1.7 ± 0.7 and -1.4 ± 2.2 of an
  excess of 7.7 and 7.9): it takes one in five of the vessels of 15 to 20 um under the counter's threshold.
- What the course rule does put right is how straight the vessels that stand out are. Triton, T0 against
  T6 + T3 at 20 um against real, on 0.6 / 0.8 / 1.0 / 1.2 mm: share straight 0.41 / 0.53 / 0.66 / 0.58 against
  0.29 / 0.42 / 0.58 / 0.54 against 0.26 / 0.49 / 0.53 / 0.57; length over chord 1.056 / 1.031 / 1.017 / 1.023
  against 1.074 / 1.045 / 1.025 / 1.029 against 1.068 / 1.039 / 1.030 / 1.028. AngioVue the same: share
  straight 0.46 / 0.59 / 0.70 / 0.60 against 0.33 / 0.43 / 0.60 / 0.55 against 0.34 / 0.50 / 0.62 / 0.63.
- Nothing moves the apparent width (21 to 24 um in every rule, real 24 to 28 um) or the direction (0.42 to
  0.47 within 20 degrees on 0.8 to 1.2 mm in every rule; real 0.38 to 0.40 on Triton, 0.34 to 0.39 on AngioVue).
- The vessels of 20 um and more, which no rule touches, give 8.4 to 8.6 vessels that stand out and 3.5 to
  3.6 spokes per circle in every row: more spokes than a real picture has in all.

## 12:35 The course cut at 23.5 um (`work/renders/lobules__triton_3mm.jsonl`, `work/flow/*_23.log`, `work/same_tissue_23_*.log`)

H (12:12): waving every vessel that a fundus photograph does not show (below 23.5 um) takes more spokes away
than waving those below 20 um. Lobules, eyes 6001 to 6004, Triton, differences on the same eye (mean of the
four circles, 4 pairs): spokes -1.81 ± 0.44 against T0, -0.44 ± 0.19 against the cut of 20 um; vessels that
stand out +0.19 ± 0.43 against the cut of 20 um. Flow as at 20 um (inflow at held pressures 0.99 of T0 in both
designs, twig fall +0.1 mmHg). Same tissue in two fields: 0 pieces missing, 0 different. Cost in labels
(12:41): crossings of drawn vessels whose lumens overlap in depth 2.9 to 3.0 per eye where the cut of 20 um
has 1.3 to 1.5 and T0 0.8.
R: half a spoke per circle more (a tenth of the excess) for twice the faulty crossings, on vessels at the
limit of what a fundus photograph of the same eye shows. Not taken. It stays an option for a design that
separates its crossings after the rule.

## 12:41 Labels and the numbers of the table of section 4 (`code/labels.py`, `work/label_counts2.json`)

Eyes 6001 to 6008, 3 mm field, mean ± SD between eyes. The label cut is 15 um in every row but two: which
pieces are drawn arterioles and venules in the labels does not depend on what a rule treats. "Superficial"
counts only what has the label of the superficial bed after the rule (a row of the node table on which a twig
dives is out). Where lobules and fitted differ both are given (lobules / fitted); they differ only through T3,
which acts on a quarter of the twigs in lobules and on almost none in fitted.

| Quantity (specification, section 4, at 15 um; measured) | T0 | T1 | T6 + T3 | T6 + T3, cut 20 (and T1 + T6 + T3, cut 20) | T0 with the label cut at 18 | at 20 |
|---|---|---|---|---|---|---|
| Artery-vein crossings among kept vessels, superficial (20.5 ± 3.8; 17.2 ± 8.4 marked in ROSE-O) | 20.8 ± 5.1 | 20.8 | 20.8 | 17.3 ± 3.2 / 20.6 ± 3.9 | 8.0 ± 2.5 | 4.0 ± 2.3 |
| Kept length, superficial, mm/mm2 (4.2; 4.4) | 4.12 ± 0.17 | 4.12 | 4.12 | 3.80 ± 0.21 / 4.15 ± 0.18 | 2.90 | 2.42 |
| Kept arterioles and venules across the 1.2 mm circle, superficial (14.4 and 14.0; 9 pairs, 7) | 14.3 and 13.4 | same | same | 13.8 and 12.0 / 14.3 and 13.4 | 10.6 and 10.1 | 9.4 and 8.5 |
| Twigs below the label cut where they leave a kept vessel, per mm2 (8.4, 8.5; 9 to 11.6, 10 to 11) | 8.45, 8.31 | same | same | same | 7.38, 7.26 | 6.54, 6.26 |
| Bifurcations with every branch kept, superficial | 37.8 ± 6.3 | 37.8 | 37.8 | 32.0 ± 5.9 / 37.4 ± 6.3 | 21.9 | 14.6 |
| Length below the label cut in the superficial bed, mm/mm2 | 3.18 | 3.18 | 2.49 / 3.18 | 2.65 / 3.22 | 4.40 | 4.88 |
| Drawn length that dived, mm/mm2 | 0 | 0 | 0.77 / 0.07 | 0.97 / 0.05 | 0 | 0 |
| Crossings of all drawn arteries with all drawn veins, superficial | 77.8 ± 11.3 | 77.8 | 67.4 / 82.1 | 65.5 / 85.5 | 77.8 | 77.8 |
| of them with lumens that overlap in depth | 0.75 ± 1.16 | 0.62 | 0.75 / 0.88 | 1.25 / 1.50 (with the taper 1.00 / 1.25) | 0.75 | 0.75 |

R:
- T0 reproduces the specification's row for 15 um (20.5, 14.4 and 14.0, 4.2, 8.4 and 8.5), so the counting is
  the specification's.
- T1 and every rule at the cut of 15 um leave the labels of large vessels, crossings and bifurcations and all
  four targets exactly where they are: they touch only pieces that are no drawn arterioles and venules.
- A rule at the cut of 20 um with the labels left at 15 um costs the labels nothing in fitted and, in lobules,
  what dives: 3.5 of 20.8 crossings, 0.32 of 4.12 mm/mm2, 5.8 of 37.8 bifurcations, 1.9 of 27.6 vessels across
  the circle. All four targets stay inside what was measured (17.3 crossings against 17.2 ± 8.4 marked; 3.8
  against 4.4 mm/mm2; 13.8 and 12.0 across the circle, nearer the 9 pairs than before).
- If the label cut itself went to 20 um, the table of section 4 would lose what the specification refused to
  lose: 4 crossings and 2.4 mm/mm2 are left. So the two cuts must be two numbers.
- A course rule makes crossings: in fitted 78 become 82 (cut 15) and 86 (cut 20), because a waved vessel that
  ran beside another now crosses it twice, and 0.5 to 0.75 per eye more have lumens that run through each
  other, because the designs separated the crossings where the straight vessels cross. In lobules the dive
  removes more crossings than the wave makes.

## 12:44 Two cuts in `twigs.apply`

Until now `apply(net, "T6+T3@20")` also gave the role "pathway vessel" to everything below 20 um, which would
have moved the labels with it. Changed: `apply(net, rule, eye=None, label_cut_um=15.0, **options)`: the number
after "@" says what the rule treats, `label_cut_um` which pieces get the role (15 um unless said; `None` moves
the labels with the rule). `meta["twig_rule"]` records both. The renderer does not read `role` (no line of
`work/renderer/octa_render.py` names it), so no picture of this task depends on the change.

## 12:45 The two rules of the panel, and what is queued

Rule A (recommended) = T6 + T3 with the course cut at 20 um, labels at 15 um. Rule B (second) = the same with
the taper T1. Reasons in the closing section. `work/batch4b.sh "T6+T3@20" "T1+T6+T3@20"` started 12:42 (24
tiles, then the sheets); `work/after_panel.sh` behind it (flow of rule B itself, which was only solved in its
parts so far; the renderer as it stands now against the frozen copy).

Found while waiting: `round2/judging/render/octa_render.py` changed at 12:09 and has a README.md since 12:05
(no report.md). Against the frozen copy 29 lines differ: the calibrated numbers of the three devices are now
in its table (what `work/renderer/calibrated.py` puts into the frozen copy from the calibration files), the
width of the stroke of capillary labels (1.66 to 1.60 pixels; labels only, no picture of this task uses them),
and the loss number of the mode "experiment" (not used here). Whether the calibrated numbers of Triton and
AngioVue are the same field by field is checked by `work/compare_devices.py` after the panel.

## 12:58 The panel is made (`code/make_panel.py`, `tiles/`, `key/key.json`; checked by `work/check_tiles.py`)

32 tiles: 8 real (OCTAGON, Triton 3 mm, superficial, the right eyes of 8 persons), 8 as specified (seeds 6401
to 6408), 8 under rule A = T6 + T3 at 20 um (6409 to 6416), 8 under rule B = T1 + T6 + T3 at 20 um (6417 to
6424); odd seeds lobules, even seeds fitted, so four of each design in every group. Frozen renderer, Triton
3 mm, judging mode, the renderer's loss with its calibrated number (0.2859), no motion, noise seed = seed of
the eye. A simulated field is moved off the fovea by the offset that the zone of one of the eligible real
right eyes has (by a hash of the seed), because a real scan is never centred and a simulated one always would
be; the margin said to the renderer is smaller by the move (lobules has 0.4 mm, fitted 0.6 mm, the largest
move is 0.3 mm). Order of the tiles from the operating system's randomness.

What lies on disk: `tiles/` holds `tile_001.png` to `tile_032.png` and `manifest.json` ({"tiles": [32 names]});
`key/` holds `key.json` and nothing else. Every tile: PNG, mode L, 8 bit, 320 x 320, chunks IHDR, IDAT, IDAT,
IEND (no text, no time), written by one call.

| Group | File bytes | Mean grey | SD of grey | Median | 99th percentile | Share of 0 / of 255 | Zone off the middle (um) | Zone found off the asked place (um) |
|---|---|---|---|---|---|---|---|---|
| real | 90,576 ± 1,531 | 75.1 ± 1.6 | 53.6 ± 1.0 | 64.0 ± 1.9 | 238.8 ± 2.0 | 0.0169 / 0.0020 | 143 ± 78 | - |
| T0 | 89,530 ± 368 | 75.2 ± 2.5 | 55.5 ± 1.1 | 62.1 ± 4.0 | 239.5 ± 0.5 | 0.0123 / 0.0030 | 131 ± 78 | 27 ± 20 |
| rule A | 89,573 ± 1,050 | 75.0 ± 6.5 | 55.1 ± 1.0 | 61.8 ± 10.4 | 239.2 ± 0.5 | 0.0127 / 0.0032 | 157 ± 38 | 32 ± 20 |
| rule B | 89,624 ± 1,151 | 74.9 ± 6.3 | 54.2 ± 0.8 | 62.6 ± 9.9 | 239.3 ± 0.5 | 0.0120 / 0.0032 | 115 ± 61 | 37 ± 35 |

Reported, not equalised (equalising would mean changing pixels of real pictures or of what the renderer gave):
- Size, bit depth, mode and the mean grey per group are the same. File size: real tiles are 1 kB (1.1 %)
  larger than simulated ones; the three simulated groups are within 0.1 kB of each other.
- Real tiles have more black pixels (1.7 % against 1.2 to 1.3 %) and fewer white ones (0.20 % against 0.30 to
  0.32 %): the renderer's display, the same in all three simulated groups.
- The mean grey spreads more in the groups A and B (6.5 and 6.3 against 2.5 and 1.6). Looked into: it is the
  eyes, not the rule. On the same eye the rule moves the mean grey of a picture by +0.3 at most in fitted and
  by -0.8 to -2.0 in lobules (the twigs that dive; eyes 6001 to 6004). Three tiles have a mean grey of 83.5 to
  88.7, above every real tile (71.9 to 76.8) and every T0 tile (71.0 to 77.6): the fitted eyes 6416 (group A),
  6418 and 6424 (group B), whose density trait is 1.17, 1.17 and 1.07 (superficial capillary length 33.5, 31.3
  and 28.2 mm/mm2; the four fitted eyes of group T0 have 23.0 to 27.4). A judge who calls bright tiles
  simulated will find one in A and two in B and none in T0: a difference between the groups that the rules did
  not make. With seeds fixed by the task it cannot be removed; it is in the key (design and seed of every tile).
- `work/panel/` (the renders by seed) and `work/panel_check.json` give the groups away too; a judge gets
  `tiles/` only.

The counter of part 1 on the tiles themselves (other eyes than the full runs, fields off the centre, 8 tiles
per group, not paired; mean of the circles 0.6 to 1.2 mm ± standard error):

| Group | Vessels that stand out | Spokes among all crossings | On 0.6 / 0.8 / 1.0 / 1.2 mm: stand out | spokes |
|---|---|---|---|---|
| real | 10.5 ± 0.4 | 2.6 ± 0.4 | 4.9 / 9.5 / 12.2 / 15.4 | 0.8 / 2.5 / 3.0 / 4.0 |
| T0 | 21.8 ± 1.3 | 7.5 ± 0.5 | 10.4 / 18.2 / 24.0 / 34.8 | 1.2 / 7.1 / 10.2 / 11.4 |
| rule A | 19.9 ± 1.2 | 5.6 ± 0.4 | 9.4 / 16.2 / 23.4 / 30.6 | 1.2 / 3.5 / 6.9 / 10.9 |
| rule B | 17.5 ± 1.3 | 6.0 ± 0.3 | 6.6 / 14.5 / 21.2 / 27.5 | 0.5 / 3.2 / 9.1 / 11.2 |

R: on 24 eyes that no rule was looked at on, the two rules do what they did on the eyes 6001 to 6004: 1.5 to
1.9 spokes per circle fewer (full runs: 1.4 and 1.8), and only the taper lowers the number that stands out.
The panel itself is not judged here.

## 12:59 Sheets, the flow of rule B, the renderer once more

Sheets (`code/make_sheets.py`), a real slab beside T0, T1, T6 + T3, T6 + T3 at 20 um and T1 + T6 + T3 at 20 um,
upper row the 3 mm picture, lower row the middle 1.2 mm: `sheets/lobules_6001_triton_3mm.png` and
`..._marked.png` (circles and the vessels that stand out drawn in), `sheets/fitted_6002_triton_3mm.png` and
`..._marked.png`, `sheets/lobules_6001_angiovue_3mm.png`, `sheets/fitted_6002_angiovue_3mm.png`. The real
picture is an OCTAGON left eye in all of them (20-29_2_L, 50-59_1_L): a Triton picture also beside the
AngioVue renders, said in its caption, because the real AngioVue pictures at hand are ROSE; and a left eye so
that no tile of the panel (right eyes) stands on a sheet. No sheet with a ROSE image was made.

Flow of rule B itself (`work/flow/*_6001_B.log`; it was also in the batch of 11:22, with the same numbers to
the last digit, but the table there did not show it), eye 6001, lobules
(fitted): twig fall 6.4 (6.1) mmHg where T0 has 3.6 (3.8); the inlets need 52.8 (42.0) mmHg for the inflows
of the node table where T0 needs 47.8 (38.4) and the arterial tree has 49.2 (49.4) there; with the inlets
held at the pressures of T0 the inflow is 0.83 (0.79) of T0, the mean speed in the intermediate bed 0.80
(0.76) and in the deep bed 0.78 (0.77). With the inflows given the speeds of the superficial capillaries do
not move (SD over mean 1.23 (1.21), share of slow ones 0.123 (0.126)).

The renderer (`work/compare_devices.py`, 12:58): the device records of Triton 3 mm and AngioVue 3 mm of the
frozen copy with the calibration put in, and of `round2/judging/render/octa_render.py` as it stands now (file
time 12:09, md5 11dfbbeb...): 31 fields each, none differs. The 29 lines by which the two files differ are the
table of devices, the stroke of capillary labels and the loss number of the mode "experiment". So every
picture of this task is what the renderer of the judging gives today, in judging mode, for these two devices.
Its `report.md` does not exist; its README.md (12:05) does.

## 13:01 A fault of mine in `twigs.apply`, found by running the call that the README gives, and fixed

Ran the call of the README on lobules 6001 and counted the roles: 6,779 pieces had the role "pathway vessel",
those below 20 um, not the 4,332 below 15 um. The change of 12:44 set the role by the label cut first, and
every rule function then set it again by its own cut. Fixed: the role is set last. Checked on the files the
call writes (`work/applied/lobules_6001_fovea3mm*`): same rows and columns and types as the delivered network;
changed are `bed` of 1,206 pieces and `depth` of 1,543 nodes (68 twigs dive, 3 of them to the deep bed), `x`
and `y` of 6,534 nodes (at most 19.5 um, 7.6 um rms), `role` of 4,332 pieces, exactly those below 15 um. With
`label_cut_um=None` 6,779 pieces get the role; under T0 4,332. The renderer's own check of the network passes.
No picture, flow or count of this task read the role, so nothing measured changes.

Same tissue in two fields with the final code (`work/same_tissue_AB2_*.log`), eye 6001, 3 mm field inside the
6 mm field, both rules of the panel, both designs: of 6,458 drawn pieces in the field proper 0 are missing in
the other field and 0 differ (ends to 1 nm in x, y and depth; lumen to 1e-12 mm; kind, bed, role), both ways;
the other pieces are as delivered (fitted 0 missing; lobules its own 39 and 36 pieces of the bed of the nerve
fibre layer, which the rule does not touch). 1.0 to 1.3 s for the 3 mm network, 1.4 to 2.0 s for the 6 mm
network, 0.6 GB.

# 13:06 Closing: what was asked, what came out

The harness of this session refuses a file named `report.md` from a subagent (11:05). This section is the
report; the same findings are in the answer that the task returns. Everything measured is above, with the
time it was measured; this section only gathers it.

## A. The tell in numbers

**The counter** (`code/spokes.py`; one code for real and rendered pictures, which it cannot tell apart). The
centre is the centroid of the avascular zone that the judge's `measures.py` finds. On circles of 0.30, 0.45,
0.60, 0.80, 1.00 (and 1.20) mm about it every local maximum of the grey along the circle is a *crossing*
(rise of at least 0.06 of the plateau grey V above its saddle, top at least 0.25 V): capillaries too. From a
crossing the bright line is followed 100 um each way. Its *brightness* and its *apparent width* (full width at
half height between its top and the gap beside it) are read on the mean profile across each third of that
course, and the least of the three thirds is taken. The *local bed* of a crossing is all other crossings within
400 um (at least 15): the median and the robust SD of their brightness and of their width, values more than
2.5 SDs above the median left out, and the crossings that stand out left out in turn. A crossing *stands out*
when its excess of brightness and its excess of width over the local bed, in bed SDs, a negative one counted
as nothing, add up to at least 4. *Straight*: length of the followed 200 um over its chord at most 1.03.
*Angle*: between the course within 50 um of the crossing and the radius. A *spoke* is a crossing that is
straight and within 20 degrees of the radius, counted among all crossings, because a thin straight line need
not stand out to be seen as a line. A bed without any direction gives 0.34 of its crossings within 20 degrees
(a line crosses a circle the more likely the nearer it runs to the radius).

**Tested on synthetic pictures whose answer is known** (`code/synth.py`, `code/test_spokes.py`, ten tests, all
pass; 10:25): centre 6 to 10 um off; width within 2.2 um alone and 3.6 um in a bed; brightness within 0.05 V;
5.97 of 6 known vessels found and 0.8 too many per circle; a bed alone gives 1.1 alarms per circle; angle 3.7
degrees off in the mean (9.7 at most); length over chord within 0.02 up to 1.05, and 1.15 reads 1.08 to 1.11;
on a circle half outside the picture 12.0 to 14.1 of 12; thin lines of 12 um that read 0.55, 0.65, 0.75, 0.85
and 0.95 V on a bed of 0.47 ± 0.08 V stand out in 0.31, 0.44, 0.38, 0.56 and 0.88 of the cases and count as
spokes in 0.31 to 1.00; a bed without direction has 0.42 within 20 degrees and half a spoke per circle. So a
difference of less than 1.5 vessels per circle between two pictures is nothing, and the counter misses dim
thin spokes rather than invents them.

**Real** (10:55): OCTAGON, 36 healthy eyes, Triton 3 mm; AROMA, 109 scans graded Good, PLEX Elite 3 mm; ROSE-1,
the 30 pictures of the training folder, AngioVue 3 mm, as numbers only (Ma et al. 2021). **Rendered** (11:48):
eyes 6001 to 6008 of the designs lobules and fitted as delivered, frozen renderer, judging mode, after its
loss, no motion. Mean per whole circle ± SD between pictures:

| Quantity | Set | 0.30 mm | 0.45 mm | 0.60 mm | 0.80 mm | 1.00 mm | 1.20 mm |
|---|---|---|---|---|---|---|---|
| Vessels that stand out | real: Triton / PLEX / AngioVue | 0.2 / 0.2 / 0.1 | 1.9 ± 1.6 / 2.0 / 1.7 | 4.5 ± 1.5 / 5.1 / 5.3 | 8.9 ± 2.3 / 9.2 / 10.1 | 11.9 ± 2.5 / 12.6 / 12.4 | 15.5 ± 2.6 / 15.5 / 13.7 |
| | as specified, Triton: lobules / fitted | 0.1 / 0.0 | 4.1 ± 2.6 / 3.8 ± 2.4 | 6.0 ± 3.1 / 9.6 ± 1.8 | 13.6 ± 3.1 / 17.0 ± 3.9 | 20.0 ± 3.4 / 24.4 ± 4.4 | 25.8 ± 3.7 / 32.8 ± 4.5 |
| | as specified, AngioVue: lobules / fitted | 0.1 / 0.1 | 3.4 / 4.0 | 6.5 / 9.0 | 13.2 / 16.8 | 19.8 / 25.1 | 26.8 / 34.4 |
| Spokes among all crossings | real: Triton / PLEX / AngioVue | 0 | 0.2 / 0.4 / 0.2 | 0.8 / 1.1 / 0.8 | 2.2 / 2.0 / 1.7 | 3.2 / 3.0 / 2.7 | 3.6 / 3.3 / 4.0 |
| | as specified, Triton: lobules / fitted | 0 | 0.0 / 0.1 | 2.8 / 2.4 | 7.1 / 7.4 | 10.2 / 10.2 | 12.4 / 13.0 |
| | as specified, AngioVue: lobules / fitted | 0 | 0.1 / 0.4 | 2.8 / 2.8 | 7.8 / 7.5 | 10.1 / 10.4 | 13.4 / 12.6 |
| Apparent width of those that stand out (um) | real: Triton / AngioVue | - | 24 / 25 | 24 / 24 | 25 / 25 | 27 / 27 | 28 / 28 |
| | as specified, Triton: lobules / fitted | - | 23 / 23 | 23 / 22 | 23 / 21 | 24 / 23 | 25 / 23 |
| Share of them straight over 200 um | real: Triton / AngioVue | - | 0.20 / 0.31 | 0.26 / 0.34 | 0.49 / 0.50 | 0.53 / 0.62 | 0.57 / 0.63 |
| | as specified, Triton: lobules / fitted | - | 0.37 / 0.28 | 0.44 / 0.48 | 0.55 / 0.56 | 0.70 / 0.66 | 0.66 / 0.60 |
| Their length over chord | real: Triton / AngioVue | - | 1.13 / 1.07 | 1.07 / 1.06 | 1.04 / 1.03 | 1.03 / 1.02 | 1.03 / 1.02 |
| | as specified, Triton, lobules | - | 1.08 | 1.04 | 1.03 | 1.02 | 1.02 |
| Share of them within 20 degrees of the radius | real: Triton / AngioVue | - | 0.20 / 0.19 | 0.47 / 0.36 | 0.40 / 0.34 | 0.40 / 0.34 | 0.38 / 0.39 |
| | as specified, lobules: Triton / AngioVue | - | 0.14 / 0.05 | 0.34 / 0.52 | 0.42 / 0.43 | 0.46 / 0.49 | 0.53 / 0.52 |

Their brightness: real 0.65 to 0.85 V on a bed of 0.38 ± 0.078 V (Triton) and 0.41 ± 0.097 V (AngioVue);
rendered 0.86 V on drawn vessels of 20 um and more, 0.69 V on those of 15 to 20 um, 0.55 V on twigs below
15 um, on a bed of 0.41 ± 0.085 V (lobules) and 0.39 ± 0.055 V (fitted). By class of apparent width on the
1.2 mm circle (under 22 / 22 to 26 / 26 to 30 / 30 to 36 / 36 um and more): real Triton 1.5 / 4.4 / 4.6 / 3.3
/ 1.7; lobules 5.8 / 10.1 / 6.5 / 2.6 / 0.8; fitted 12.8 / 11.0 / 6.5 / 1.9 / 0.6.

**From the networks** (10:58; node tables of the eyes 6001 to 6008, rows whose segment crosses the circle, by
the lumen that the row has in an eye of average calibre; mean ± SD between eyes): no row crosses 0.30 mm (the
nearest node to the fovea lies at 0.35 to 0.47 mm);

| Circle (mm) | All | under 12 | 12 to 15 | 15 to 18 | 18 to 20 | 20 to 25 | 25 and more | kept at 15 um | at 18 um | at 20 um | Real pictures: stand out |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.45 | 4.5 ± 2.3 | 1.6 | 1.1 | 0.5 | 0.4 | 0.1 | 0.8 | 1.8 ± 1.5 | 1.2 ± 1.2 | 0.9 ± 1.0 | 1.7 to 2.0 |
| 0.60 | 15.4 ± 3.0 | 5.9 | 4.0 | 2.6 | 1.1 | 0.8 | 1.0 | 5.5 ± 1.8 | 2.9 ± 1.6 | 1.8 ± 1.2 | 4.5 to 5.3 |
| 0.80 | 31.5 ± 1.8 | 6.9 | 9.9 | 6.6 | 2.9 | 2.6 | 2.6 | 14.8 ± 2.1 | 8.1 ± 2.0 | 5.2 ± 2.2 | 8.9 to 10.1 |
| 1.00 | 37.5 ± 2.7 | 6.8 | 8.2 | 6.4 | 3.2 | 6.5 | 6.4 | 22.5 ± 3.3 | 16.1 ± 3.0 | 12.9 ± 1.8 | 11.9 to 12.6 |
| 1.20 | 48.0 ± 3.6 | 8.4 | 12.0 | 6.9 | 2.9 | 7.2 | 10.6 | 27.6 ± 2.3 | 20.8 ± 1.5 | 17.9 ± 1.6 | 13.7 to 15.5 |

(The "circle of 1.2 mm" of the task is a circle of 1.2 mm radius: 23.6 arteries and 24.4 veins cross it in
these eyes, 27.6 kept at 15 um, 17.9 at 20 um; E5 had 25.6 and 23.2, 28.4, 17.9.)

**Where the tell lies in a rendered picture** (11:48; per circle, mean of 0.6 to 1.2 mm, Triton):

| The crossing lies on | Crossings | Share that stands out (lobules / fitted) | Share that is a spoke | Brightness (V) | Width (um) | Straight | rms from a line (um) |
|---|---|---|---|---|---|---|---|
| a drawn vessel of 20 um and more | 8.9 | 0.99 / 0.99 | 0.41 | 0.86 | 25.6 | 0.76 | 3.4 |
| a drawn vessel of 15 to 20 um | 6.9 | 0.64 / 0.86 | 0.33 / 0.30 | 0.69 | 20.3 | 0.61 | 4.9 |
| a twig below 15 um | 12.5 | 0.19 / 0.41 | 0.14 / 0.18 | 0.55 | 18.7 | 0.28 | 7.0 |
| the bed | 25.8 | 0.03 / 0.04 | 0.02 / 0.00 | 0.39 | 17.7 | 0.03 | 11.2 |
| real: vessels that stand out | 10.2 | | 2.45 spokes in all | 0.65 to 0.85 | 24 to 28 | 0.26 to 0.57 | 4.8 to 7.0 |

In words: a rendered slab has 3 to 4.6 times the spokes of a real one on every circle from 0.6 mm, and more
vessels that stand out (Triton: 1.3 to 1.7 times in lobules, 1.9 to 2.1 times in fitted; AngioVue: 1.2 to 2.0
and 1.7 to 2.5 times), and they are thinner (on the 1.2 mm circle 2.7 and 4.0 times the real number under
26 um of apparent width, two thirds and half of the real number at 30 um and more). They are not
much more radial than real vessels and only somewhat straighter. The twigs below 15 um are a fifth to a third
of it; the vessels of 15 to 20 um as much; the vessels of 20 um and more alone give more spokes (3.7 per
circle) than a real picture has in all (2.45).

## B. The rules

Words: a *drawn piece* is a row of the segment table with the role "drawn vessel" (a part of at most 12 um of
a row of the node table). Its *average lumen* is its lumen over the calibre trait of the eye (a vein's also
over the vein-to-artery trait). It is *below the cut* when its average lumen is below it (15 um is the cut of
the specification, 0.205 mm2 of flow). A *twig* is a subtree of pieces below the cut, from its *base*, where
it leaves a vessel above the cut, to its tips; `s` is the length along the tree from the base, `to_tip` the
length to the farthest tip beyond. All of this is read from the node table of the eye, which no rule changes;
a rule changes columns of the network of a field and keeps its rows.

| Rule | Definition | Kept? |
|---|---|---|
| T0 | As specified: course, lumen, depth as in the node table; pieces below the label cut get the role "pathway vessel". | the reference |
| T1 (taper) | Lumen of a piece below the cut = tip + (base - tip) x to_tip / (s + to_tip), never wider than the node table; base = the lumen of the node table where the twig leaves its vessel; tip = the first-order lumen of An 2020 (8.4 um arterial, 9.8 um venous) over their capillary (6.9 um) times the capillary lumen of the eye. | kept, cut 15 um; and as rule B at 20 um |
| T1 (cap) | Lumen at most the second-order lumen (10.9 and 12.1 um, scaled the same way). | dropped: no effect on the picture at 15 um (14.1 against 15.6 stand out, 6.6 against 6.6 spokes), 8 to 12 % of the flow; at 18 and 20 um 23 to 39 % of the flow and 6 to 9 mmHg at the inlets |
| T2 (course, bed's waviness) | Every node of a twig moves across its row by amplitude x ease x w(s): w the sum of three sines of s with unit rms, wavelengths spread in the logarithm between two bounds, wavelength and phase hashes of (eye, vessel type, tissue site that names the twig, wave number); ease = min(1, s / 40 um) x min(1, to_tip / 40 um), so base and tips stay. 6 um rms at 70 to 170 um: measured on the capillaries of the three designs (strands of 60 um and more: 5.5 to 8.3 um from the chord, wavelength about 130 um). | dropped: not resolved by the picture (spokes on twigs 1.0 against 1.1); T6 does what it was meant to |
| T6 (course, real vessels' waviness; not in the task) | T2 with 8 um rms at 150 to 400 um, chosen from what real small vessels show and then checked: under it the vessels of 15 to 20 um read a length over chord of 1.046, 33 % straight, 7.6 um from a line, where real vessels of their apparent width read 1.04, 36 to 44 %, 6.2 um (7 um would be nearer; 8 um was left). No node moves more than 19.6 um. | kept |
| T3 (depth) | A twig whose unit feeds or drains no superficial bed, and on which nothing superficial hangs in the network, descends over its first 60 um (smooth step in s) to the plane of the bed it serves (1.5 um below the IPL/INL border with an intermediate part, 1 um above the INL/OPL border otherwise); its pieces get the label "between beds" while descending and the label of that bed after; what hangs on it follows. | kept with T6: takes a quarter of the twig crossings out of the slab in lobules (12.8 to 9.2 per circle); in fitted only 7 of the 68 twigs without a superficial unit are free to dive; by itself it moves neither count |
| T4 (re-routing through the bed's chain) | not built | dropped at 11:20: a 200 um chain of bed capillaries has a length over chord of 1.22 to 1.58 and lies 11 to 15 um off a line (real vessels: 1.03, 5 to 6 um); it depends on the design (in fitted the nearest chain runs parallel to the twig at 10 to 20 um); its purpose is served by T6 |
| T5 (the cut at 18 and 20 um) | The number after "@": what a rule treats. Kept apart from the label cut (which pieces are drawn arterioles and venules in the labels), which stays at 15 um. | kept at 20 um for T6 + T3 (18 um gives the same within the noise: 5.5 and 5.6 spokes); a label cut at 18 or 20 um is refused by the table of section 4 (8.0 and 4.0 crossings left of 20.8) |
| the cut at 23.5 um for the course (not in the task) | The thinnest twig that a fundus photograph shows (`geometry.GEOMETRY_PARAMS["twig"]`): below it no validated course is moved. | dropped: -0.44 ± 0.19 spokes per circle against 20 um, for twice the crossings with lumens that overlap (2.9 against 1.3 per eye) |

## C. Real beside each rule

Eyes 6001 to 6004 of lobules and of fitted (8 pictures per device and rule), superficial slab after the
renderer's loss, noise seed = eye. Mean ± SD between pictures, per whole circle; then the difference from T0
on the same eye and design.
### triton_3mm: pictures per set {'real Triton (OCTAGON, 36)': 36, 'T0': 8, 'T1': 8, 'T6+T3': 8, 'T6+T3@20': 8, 'T1+T6+T3@20': 8}

| quantity | set | 0.60 mm | 0.80 mm | 1.00 mm | 1.20 mm |
|---|---|---|---|---|---|
| vessels that stand out | real Triton (OCTAGON, 36) | 4.5 ± 1.5 | 8.9 ± 2.3 | 11.9 ± 2.5 | 15.5 ± 2.6 |
| vessels that stand out | T0 | 6.6 ± 3.2 | 15.1 ± 4.3 | 20.9 ± 5.3 | 29.1 ± 5.4 |
| vessels that stand out | T1 | 6.0 ± 2.7 | 14.8 ± 3.0 | 20.4 ± 4.2 | 27.6 ± 3.2 |
| vessels that stand out | T6+T3 | 7.1 ± 2.5 | 15.0 ± 2.1 | 22.9 ± 4.5 | 28.6 ± 3.2 |
| vessels that stand out | T6+T3@20 | 7.5 ± 2.9 | 16.4 ± 2.6 | 22.2 ± 6.2 | 29.4 ± 5.0 |
| vessels that stand out | T1+T6+T3@20 | 6.6 ± 2.9 | 14.1 ± 2.7 | 18.1 ± 4.9 | 26.2 ± 4.4 |
| of them under 26 um wide | real Triton (OCTAGON, 36) | 3.3 ± 1.8 | 5.9 ± 3.1 | 6.4 ± 3.7 | 5.9 ± 3.2 |
| of them under 26 um wide | T0 | 5.8 ± 3.2 | 13.0 ± 4.4 | 17.2 ± 5.6 | 20.8 ± 6.5 |
| of them under 26 um wide | T1 | 5.2 ± 2.8 | 12.6 ± 3.2 | 16.6 ± 4.3 | 20.0 ± 4.1 |
| of them under 26 um wide | T6+T3 | 6.0 ± 2.7 | 12.8 ± 2.2 | 18.9 ± 4.4 | 21.0 ± 2.9 |
| of them under 26 um wide | T6+T3@20 | 6.8 ± 2.8 | 14.5 ± 2.8 | 18.0 ± 6.3 | 21.6 ± 5.2 |
| of them under 26 um wide | T1+T6+T3@20 | 5.6 ± 2.6 | 11.6 ± 3.2 | 14.8 ± 4.8 | 18.8 ± 4.4 |
| spokes among all crossings | real Triton (OCTAGON, 36) | 0.8 ± 1.0 | 2.2 ± 1.2 | 3.2 ± 1.7 | 3.6 ± 1.6 |
| spokes among all crossings | T0 | 2.1 ± 1.6 | 5.8 ± 2.3 | 10.1 ± 2.1 | 12.1 ± 2.2 |
| spokes among all crossings | T1 | 2.1 ± 1.6 | 5.5 ± 2.4 | 10.1 ± 2.2 | 11.2 ± 2.1 |
| spokes among all crossings | T6+T3 | 1.4 ± 1.1 | 5.5 ± 2.3 | 9.5 ± 2.7 | 10.9 ± 2.0 |
| spokes among all crossings | T6+T3@20 | 1.5 ± 1.4 | 3.9 ± 3.0 | 9.1 ± 2.6 | 9.9 ± 2.0 |
| spokes among all crossings | T1+T6+T3@20 | 1.1 ± 1.1 | 3.8 ± 2.0 | 8.8 ± 2.5 | 9.4 ± 1.9 |
| vessels that stand out: share straight | real Triton (OCTAGON, 36) | 0.26 ± 0.20 | 0.49 ± 0.17 | 0.53 ± 0.15 | 0.57 ± 0.16 |
| vessels that stand out: share straight | T0 | 0.41 ± 0.22 | 0.53 ± 0.10 | 0.66 ± 0.08 | 0.58 ± 0.09 |
| vessels that stand out: share straight | T1 | 0.48 ± 0.18 | 0.53 ± 0.18 | 0.68 ± 0.12 | 0.59 ± 0.11 |
| vessels that stand out: share straight | T6+T3 | 0.35 ± 0.17 | 0.52 ± 0.15 | 0.65 ± 0.11 | 0.59 ± 0.12 |
| vessels that stand out: share straight | T6+T3@20 | 0.29 ± 0.18 | 0.42 ± 0.18 | 0.58 ± 0.09 | 0.54 ± 0.16 |
| vessels that stand out: share straight | T1+T6+T3@20 | 0.26 ± 0.15 | 0.39 ± 0.15 | 0.66 ± 0.10 | 0.56 ± 0.15 |
| their length over chord | real Triton (OCTAGON, 36) | 1.068 ± 0.043 | 1.039 ± 0.022 | 1.030 ± 0.014 | 1.028 ± 0.016 |
| their length over chord | T0 | 1.056 ± 0.038 | 1.031 ± 0.014 | 1.017 ± 0.005 | 1.023 ± 0.010 |
| their length over chord | T1 | 1.043 ± 0.036 | 1.034 ± 0.020 | 1.016 ± 0.006 | 1.023 ± 0.012 |
| their length over chord | T6+T3 | 1.057 ± 0.028 | 1.038 ± 0.025 | 1.019 ± 0.006 | 1.022 ± 0.009 |
| their length over chord | T6+T3@20 | 1.074 ± 0.064 | 1.045 ± 0.019 | 1.025 ± 0.007 | 1.029 ± 0.014 |
| their length over chord | T1+T6+T3@20 | 1.071 ± 0.065 | 1.054 ± 0.034 | 1.019 ± 0.005 | 1.027 ± 0.012 |
| their apparent width (um) | real Triton (OCTAGON, 36) | 24.0 ± 3.5 | 25.4 ± 3.8 | 27.0 ± 4.5 | 28.4 ± 3.9 |
| their apparent width (um) | T0 | 21.4 ± 1.2 | 21.3 ± 1.3 | 22.5 ± 0.9 | 23.4 ± 1.4 |
| their apparent width (um) | T1 | 22.0 ± 1.5 | 21.6 ± 1.4 | 22.5 ± 0.8 | 23.9 ± 1.0 |
| their apparent width (um) | T6+T3 | 21.9 ± 1.4 | 21.4 ± 1.3 | 22.2 ± 0.8 | 23.3 ± 0.9 |
| their apparent width (um) | T6+T3@20 | 21.7 ± 0.9 | 22.0 ± 1.6 | 22.6 ± 0.8 | 23.6 ± 1.1 |
| their apparent width (um) | T1+T6+T3@20 | 21.8 ± 1.0 | 22.6 ± 1.8 | 23.0 ± 1.1 | 24.2 ± 0.9 |
| share within 20 degrees of the radius | real Triton (OCTAGON, 36) | 0.47 ± 0.28 | 0.40 ± 0.18 | 0.40 ± 0.16 | 0.38 ± 0.12 |
| share within 20 degrees of the radius | T0 | 0.33 ± 0.17 | 0.43 ± 0.11 | 0.45 ± 0.10 | 0.45 ± 0.06 |
| share within 20 degrees of the radius | T1 | 0.31 ± 0.16 | 0.41 ± 0.17 | 0.46 ± 0.10 | 0.43 ± 0.08 |
| share within 20 degrees of the radius | T6+T3 | 0.38 ± 0.10 | 0.42 ± 0.13 | 0.48 ± 0.11 | 0.46 ± 0.08 |
| share within 20 degrees of the radius | T6+T3@20 | 0.29 ± 0.11 | 0.42 ± 0.14 | 0.47 ± 0.11 | 0.45 ± 0.04 |
| share within 20 degrees of the radius | T1+T6+T3@20 | 0.28 ± 0.11 | 0.42 ± 0.10 | 0.46 ± 0.07 | 0.44 ± 0.05 |

Difference from T0 on the same eye and design (mean ± standard error of the pairs):

| quantity | rule | 0.60 mm | 0.80 mm | 1.00 mm | 1.20 mm | mean of the four circles |
|---|---|---|---|---|---|---|
| vessels that stand out | T1 | -0.6 ± 0.6 | -0.4 ± 1.1 | -0.5 ± 1.0 | -1.5 ± 1.1 | -0.75 ± 0.79 (8 pairs) |
| vessels that stand out | T6+T3 | +0.5 ± 0.4 | -0.1 ± 1.7 | +2.0 ± 1.7 | -0.5 ± 1.6 | +0.47 ± 1.13 (8 pairs) |
| vessels that stand out | T6+T3@20 | +0.9 ± 0.8 | +1.2 ± 1.0 | +1.4 ± 0.8 | +0.2 ± 1.1 | +0.94 ± 0.50 (8 pairs) |
| vessels that stand out | T1+T6+T3@20 | +0.0 ± 0.6 | -1.0 ± 1.5 | -2.8 ± 0.7 | -2.9 ± 0.9 | -1.66 ± 0.70 (8 pairs) |
| of them under 26 um wide | T1 | -0.5 ± 0.5 | -0.4 ± 1.0 | -0.6 ± 1.1 | -0.8 ± 1.1 | -0.56 ± 0.75 (8 pairs) |
| of them under 26 um wide | T6+T3 | +0.2 ± 0.5 | -0.2 ± 1.7 | +1.6 ± 1.8 | +0.2 ± 1.6 | +0.47 ± 1.24 (8 pairs) |
| of them under 26 um wide | T6+T3@20 | +1.0 ± 0.7 | +1.5 ± 1.3 | +0.8 ± 0.9 | +0.9 ± 1.5 | +1.03 ± 0.66 (8 pairs) |
| of them under 26 um wide | T1+T6+T3@20 | -0.1 ± 0.5 | -1.4 ± 1.3 | -2.5 ± 0.9 | -2.0 ± 1.2 | -1.50 ± 0.77 (8 pairs) |
| spokes among all crossings | T1 | +0.0 ± 0.2 | -0.2 ± 0.3 | +0.0 ± 0.2 | -0.9 ± 0.4 | -0.28 ± 0.14 (8 pairs) |
| spokes among all crossings | T6+T3 | -0.8 ± 0.2 | -0.2 ± 0.2 | -0.6 ± 0.5 | -1.2 ± 0.4 | -0.72 ± 0.13 (8 pairs) |
| spokes among all crossings | T6+T3@20 | -0.6 ± 0.7 | -1.9 ± 0.5 | -1.0 ± 0.6 | -2.2 ± 0.3 | -1.44 ± 0.16 (8 pairs) |
| spokes among all crossings | T1+T6+T3@20 | -1.0 ± 0.6 | -2.0 ± 0.3 | -1.4 ± 0.7 | -2.8 ± 0.4 | -1.78 ± 0.19 (8 pairs) |


### angiovue_3mm: pictures per set {'real AngioVue (ROSE-1 training, 30)': 30, 'T0': 8, 'T1': 8, 'T6+T3': 8, 'T6+T3@20': 8, 'T1+T6+T3@20': 8}

| quantity | set | 0.60 mm | 0.80 mm | 1.00 mm | 1.20 mm |
|---|---|---|---|---|---|
| vessels that stand out | real AngioVue (ROSE-1 training, 30) | 5.3 ± 2.3 | 10.1 ± 2.8 | 12.4 ± 3.1 | 13.7 ± 2.9 |
| vessels that stand out | T0 | 6.9 ± 2.5 | 15.2 ± 5.9 | 20.8 ± 7.5 | 30.1 ± 10.8 |
| vessels that stand out | T1 | 6.8 ± 1.5 | 13.8 ± 3.8 | 19.1 ± 5.7 | 27.1 ± 7.3 |
| vessels that stand out | T6+T3 | 6.8 ± 2.7 | 14.0 ± 6.1 | 20.8 ± 7.1 | 29.2 ± 10.8 |
| vessels that stand out | T6+T3@20 | 7.4 ± 3.6 | 17.5 ± 4.7 | 23.1 ± 5.4 | 29.9 ± 4.3 |
| vessels that stand out | T1+T6+T3@20 | 6.1 ± 3.1 | 15.1 ± 4.9 | 19.5 ± 6.0 | 26.8 ± 3.6 |
| of them under 26 um wide | real AngioVue (ROSE-1 training, 30) | 4.0 ± 2.4 | 5.9 ± 2.7 | 5.4 ± 2.9 | 4.1 ± 2.7 |
| of them under 26 um wide | T0 | 5.6 ± 2.4 | 12.8 ± 5.5 | 15.1 ± 7.8 | 19.2 ± 11.6 |
| of them under 26 um wide | T1 | 5.6 ± 1.6 | 11.4 ± 4.0 | 13.2 ± 6.0 | 16.6 ± 7.9 |
| of them under 26 um wide | T6+T3 | 5.6 ± 2.2 | 11.2 ± 5.6 | 14.9 ± 7.6 | 18.9 ± 11.3 |
| of them under 26 um wide | T6+T3@20 | 6.1 ± 3.2 | 14.1 ± 5.0 | 17.4 ± 6.8 | 18.2 ± 6.6 |
| of them under 26 um wide | T1+T6+T3@20 | 5.0 ± 2.8 | 12.0 ± 5.3 | 13.6 ± 7.3 | 15.8 ± 5.9 |
| spokes among all crossings | real AngioVue (ROSE-1 training, 30) | 0.8 ± 0.8 | 1.7 ± 1.3 | 2.7 ± 1.9 | 4.0 ± 2.0 |
| spokes among all crossings | T0 | 2.9 ± 1.7 | 6.2 ± 2.8 | 9.4 ± 2.7 | 12.2 ± 1.4 |
| spokes among all crossings | T1 | 2.6 ± 1.6 | 6.0 ± 2.4 | 9.2 ± 2.9 | 12.5 ± 1.4 |
| spokes among all crossings | T6+T3 | 2.4 ± 1.2 | 5.5 ± 3.0 | 8.9 ± 2.7 | 11.5 ± 1.2 |
| spokes among all crossings | T6+T3@20 | 1.1 ± 1.2 | 4.4 ± 2.6 | 9.0 ± 2.4 | 10.8 ± 2.6 |
| spokes among all crossings | T1+T6+T3@20 | 1.0 ± 1.1 | 4.2 ± 2.4 | 8.8 ± 2.3 | 10.2 ± 1.9 |
| vessels that stand out: share straight | real AngioVue (ROSE-1 training, 30) | 0.34 ± 0.22 | 0.50 ± 0.17 | 0.62 ± 0.14 | 0.63 ± 0.15 |
| vessels that stand out: share straight | T0 | 0.46 ± 0.15 | 0.59 ± 0.17 | 0.70 ± 0.07 | 0.60 ± 0.08 |
| vessels that stand out: share straight | T1 | 0.49 ± 0.22 | 0.61 ± 0.14 | 0.72 ± 0.07 | 0.63 ± 0.11 |
| vessels that stand out: share straight | T6+T3 | 0.52 ± 0.09 | 0.54 ± 0.17 | 0.67 ± 0.12 | 0.60 ± 0.10 |
| vessels that stand out: share straight | T6+T3@20 | 0.33 ± 0.33 | 0.43 ± 0.14 | 0.60 ± 0.10 | 0.55 ± 0.10 |
| vessels that stand out: share straight | T1+T6+T3@20 | 0.36 ± 0.33 | 0.44 ± 0.13 | 0.68 ± 0.13 | 0.58 ± 0.10 |
| their length over chord | real AngioVue (ROSE-1 training, 30) | 1.056 ± 0.035 | 1.034 ± 0.023 | 1.022 ± 0.010 | 1.021 ± 0.012 |
| their length over chord | T0 | 1.038 ± 0.020 | 1.030 ± 0.018 | 1.016 ± 0.005 | 1.022 ± 0.007 |
| their length over chord | T1 | 1.035 ± 0.023 | 1.031 ± 0.019 | 1.014 ± 0.003 | 1.020 ± 0.007 |
| their length over chord | T6+T3 | 1.033 ± 0.016 | 1.035 ± 0.024 | 1.019 ± 0.004 | 1.023 ± 0.010 |
| their length over chord | T6+T3@20 | 1.065 ± 0.036 | 1.047 ± 0.023 | 1.022 ± 0.006 | 1.026 ± 0.007 |
| their length over chord | T1+T6+T3@20 | 1.065 ± 0.041 | 1.045 ± 0.025 | 1.018 ± 0.005 | 1.023 ± 0.008 |
| their apparent width (um) | real AngioVue (ROSE-1 training, 30) | 24.4 ± 2.1 | 25.1 ± 1.5 | 26.7 ± 1.7 | 28.3 ± 2.0 |
| their apparent width (um) | T0 | 22.3 ± 1.5 | 22.5 ± 1.6 | 24.2 ± 1.6 | 24.9 ± 2.0 |
| their apparent width (um) | T1 | 22.1 ± 1.4 | 22.7 ± 1.4 | 24.5 ± 1.4 | 25.2 ± 1.2 |
| their apparent width (um) | T6+T3 | 22.2 ± 1.3 | 22.6 ± 1.1 | 24.3 ± 1.6 | 24.8 ± 1.9 |
| their apparent width (um) | T6+T3@20 | 22.0 ± 1.0 | 22.8 ± 1.4 | 23.7 ± 1.2 | 24.6 ± 1.8 |
| their apparent width (um) | T1+T6+T3@20 | 23.0 ± 1.8 | 23.0 ± 1.6 | 24.3 ± 1.5 | 25.1 ± 1.7 |
| share within 20 degrees of the radius | real AngioVue (ROSE-1 training, 30) | 0.36 ± 0.27 | 0.34 ± 0.15 | 0.34 ± 0.16 | 0.39 ± 0.13 |
| share within 20 degrees of the radius | T0 | 0.52 ± 0.17 | 0.44 ± 0.16 | 0.50 ± 0.12 | 0.48 ± 0.06 |
| share within 20 degrees of the radius | T1 | 0.45 ± 0.17 | 0.40 ± 0.15 | 0.51 ± 0.13 | 0.48 ± 0.05 |
| share within 20 degrees of the radius | T6+T3 | 0.50 ± 0.28 | 0.42 ± 0.14 | 0.46 ± 0.10 | 0.47 ± 0.08 |
| share within 20 degrees of the radius | T6+T3@20 | 0.35 ± 0.19 | 0.43 ± 0.15 | 0.49 ± 0.11 | 0.46 ± 0.06 |
| share within 20 degrees of the radius | T1+T6+T3@20 | 0.30 ± 0.19 | 0.40 ± 0.13 | 0.49 ± 0.14 | 0.46 ± 0.04 |

Difference from T0 on the same eye and design (mean ± standard error of the pairs):

| quantity | rule | 0.60 mm | 0.80 mm | 1.00 mm | 1.20 mm | mean of the four circles |
|---|---|---|---|---|---|---|
| vessels that stand out | T1 | -0.1 ± 0.4 | -1.5 ± 1.1 | -1.6 ± 1.0 | -3.0 ± 1.5 | -1.56 ± 0.92 (8 pairs) |
| vessels that stand out | T6+T3 | -0.1 ± 0.7 | -1.2 ± 1.2 | +0.0 ± 1.0 | -0.9 ± 1.3 | -0.56 ± 0.52 (8 pairs) |
| vessels that stand out | T6+T3@20 | +0.5 ± 1.1 | +2.2 ± 1.3 | +2.4 ± 3.2 | -0.2 ± 2.9 | +1.22 ± 1.99 (8 pairs) |
| vessels that stand out | T1+T6+T3@20 | -0.8 ± 1.0 | -0.1 ± 1.3 | -1.2 ± 3.4 | -3.4 ± 3.5 | -1.38 ± 2.18 (8 pairs) |
| of them under 26 um wide | T1 | +0.0 ± 0.4 | -1.4 ± 1.0 | -1.9 ± 1.0 | -2.6 ± 1.6 | -1.47 ± 0.90 (8 pairs) |
| of them under 26 um wide | T6+T3 | +0.0 ± 0.6 | -1.5 ± 0.9 | -0.2 ± 1.0 | -0.4 ± 0.9 | -0.53 ± 0.47 (8 pairs) |
| of them under 26 um wide | T6+T3@20 | +0.5 ± 0.9 | +1.4 ± 1.0 | +2.2 ± 3.3 | -1.0 ± 2.7 | +0.78 ± 1.89 (8 pairs) |
| of them under 26 um wide | T1+T6+T3@20 | -0.6 ± 0.9 | -0.8 ± 1.2 | -1.5 ± 3.6 | -3.5 ± 3.2 | -1.59 ± 2.11 (8 pairs) |
| spokes among all crossings | T1 | -0.2 ± 0.2 | -0.2 ± 0.2 | -0.1 ± 0.1 | +0.2 ± 0.2 | -0.09 ± 0.09 (8 pairs) |
| spokes among all crossings | T6+T3 | -0.5 ± 0.3 | -0.8 ± 0.7 | -0.5 ± 0.5 | -0.8 ± 0.5 | -0.62 ± 0.23 (8 pairs) |
| spokes among all crossings | T6+T3@20 | -1.8 ± 0.5 | -1.9 ± 0.4 | -0.4 ± 0.5 | -1.5 ± 0.6 | -1.38 ± 0.26 (8 pairs) |
| spokes among all crossings | T1+T6+T3@20 | -1.9 ± 0.5 | -2.0 ± 0.4 | -0.6 ± 0.7 | -2.0 ± 0.3 | -1.62 ± 0.25 (8 pairs) |

## D. Each rule that was kept: picture, flow, same tissue, cost, labels

Picture: difference from T0 on the same eye, mean of the circles 0.6 to 1.2 mm, Triton (AngioVue), 8 pairs;
T0 itself has 17.9 (18.3) vessels that stand out and 7.5 (7.7) spokes, a real picture 10.2 (10.4) and 2.45
(2.3). Flow: eye 6001, lobules (fitted); everything that is no drawn piece of 20 um or more is solved, the
inflows of the node table at the 114 arterial inlets, the pressure of the venous tree at the drains; "held" =
the inlets held at the pressures that T0 needed. Same tissue: the 3 mm field inside the 6 mm field of eye
6001, both designs, piece by piece (ends to 1 nm, lumen, kind, bed, role). Labels: label cut 15 um, eyes 6001
to 6008, lobules / fitted where they differ.

| | T0 | T1 (taper, 15 um) | T6 + T3 (15 um) | T6 + T3 at 20 um (rule A) | T1 + T6 + T3 at 20 um (rule B) |
|---|---|---|---|---|---|
| Vessels that stand out | 17.9 (18.3) | -0.75 ± 0.79 (-1.56 ± 0.92) | +0.47 ± 1.13 (-0.56 ± 0.52) | +0.94 ± 0.50 (+1.22 ± 1.99) | -1.66 ± 0.70 (-1.38 ± 2.18) |
| Spokes among all crossings | 7.5 (7.7) | -0.28 ± 0.14 (-0.09 ± 0.09) | -0.72 ± 0.13 (-0.62 ± 0.23) | -1.44 ± 0.16 (-1.38 ± 0.26) | -1.78 ± 0.19 (-1.62 ± 0.25) |
| Share of those that stand out that is straight, on 0.6 / 0.8 / 1.0 / 1.2 mm, Triton (real 0.26 / 0.49 / 0.53 / 0.57) | 0.41 / 0.53 / 0.66 / 0.58 | 0.48 / 0.53 / 0.68 / 0.59 | 0.35 / 0.52 / 0.65 / 0.59 | 0.29 / 0.42 / 0.58 / 0.54 | 0.26 / 0.39 / 0.66 / 0.56 |
| Their apparent width, um (real 24.0 / 25.4 / 27.0 / 28.4) | 21.4 / 21.3 / 22.5 / 23.4 | 22.0 / 21.6 / 22.5 / 23.9 | 21.9 / 21.4 / 22.2 / 23.3 | 21.7 / 22.0 / 22.6 / 23.6 | 21.8 / 22.6 / 23.0 / 24.2 |
| Fall of pressure along an arterial twig below 15 um, median (mmHg) | 3.6 (3.8) | 7.1 (6.8) | 3.8 (3.9) for T6, 3.7 (3.8) for T3 | 3.8 (3.9) | 6.4 (6.1) |
| Pressure the inlets need for the inflows of the node table (the tree has 49.2 (49.4)) | 47.8 (38.4) | 51.7 (40.9) | 48.0 (38.5) | 48.0 (38.5) | 52.8 (42.0) |
| Held: inflow against T0 | 1 | 0.87 (0.84) | 0.99 (0.99) | 0.99 (0.99) | 0.83 (0.79) |
| Held: mean speed in the intermediate and the deep bed against T0 | 1 | 0.81, 0.80 (0.79, 0.79) | 0.99, 0.99 | 1.00, 1.01 (0.99, 0.99) | 0.80, 0.78 (0.76, 0.77) |
| Capillary speed of the superficial bed with the inflows given: median mm/s; SD over mean | 0.217; 1.23 (0.180; 1.20) | 0.226; 1.23 (0.194; 1.22) | T6 0.217; 1.22 (0.181; 1.19), T3 0.215; 1.23 (0.180; 1.20) | 0.215; 1.22 (0.182; 1.19) | 0.227; 1.23 (0.197; 1.21) |
| Same tissue in two fields: drawn pieces missing / different | 0 / 0 | 0 / 0 | 0 / 0 (T6 and T3 each, and T1 + T6 + T3) | 0 / 0 | 0 / 0 |
| Cost per network, 3 mm; 6 mm | - | 0.4 to 1.0 s; 0.5 to 1.4 s | the same | 1.0 to 1.3 s; 1.4 to 1.5 s; 0.6 GB | 1.2 s; 1.9 to 2.0 s |
| Artery-vein crossings among drawn arterioles and venules of the superficial labels (specification 20.5 ± 3.8; marked in ROSE-O 17.2 ± 8.4) | 20.8 ± 5.1 | 20.8 | 20.8 | 17.3 ± 3.2 / 20.6 ± 3.9 | the same as A |
| Their length, mm/mm2 (4.2; 4.4) | 4.12 | 4.12 | 4.12 | 3.80 / 4.15 | the same |
| Of them across the 1.2 mm circle, arterial and venous (14.4 and 14.0; 9 pairs, 7) | 14.3 and 13.4 | same | same | 13.8 and 12.0 / 14.3 and 13.4 | the same |
| Twigs below the label cut where they leave a kept vessel, per mm2 (8.4, 8.5; 9 to 11.6, 10 to 11) | 8.45, 8.31 | same | same | same | same |
| Bifurcations with every branch a drawn arteriole or venule of the superficial labels | 37.8 ± 6.3 | 37.8 | 37.8 | 32.0 ± 5.9 / 37.4 ± 6.3 | the same |
| Crossings of drawn arteries and veins whose lumens overlap in depth, per eye | 0.75 | 0.62 | 0.75 / 0.88 | 1.25 / 1.50 | 1.00 / 1.25 |
| Lumen of the drawn arterioles and venules of the labels | the node table's | the node table's | the node table's | the node table's | no longer the node table's between 15 and 20 um |

(The row of the capillary speed says that the superficial bed does not notice the course and the depth rule
when it is given its flow, and that its spread of speeds is the same under every rule; under the taper its
median speed is 4 to 9 % higher, probably because the neck at the tip of a twig sends more of the given inflow
through the superficial capillaries that leave the twig before it. What a rule costs is in the three rows
above. T6 + T3 at 15 um was not solved as one rule: its two parts were, and the same rule at 20 um.)

## E. Recommendation

**One rule: T6 + T3 for every drawn piece below 20 um of lumen (in an eye of average calibre), with the labels
left at the specification's cut of 15 um: `twigs.apply(net, "T6+T3@20")`.** In words: every arteriole and
venule thinner than 20 um keeps its lumen, its base and its tips and gets a tissue-fixed meander of 8 um (rms)
at wavelengths of 150 to 400 um; where it serves no superficial bed and nothing superficial hangs on it, it
leaves the superficial slab within 60 um of its base.

What it buys, on 8 pictures per device against the same eyes as specified, and again on 8 other eyes of the
panel: 1.4 spokes per circle fewer on both devices (Triton 7.5 to 6.1, a real picture has 2.45), and the
vessels that stand out become as straight as real ones on every circle (share straight 0.29 / 0.42 / 0.58 /
0.54, real 0.26 / 0.49 / 0.53 / 0.57; length over chord 1.074 / 1.045 / 1.025 / 1.029, real 1.068 / 1.039 /
1.030 / 1.028). What it costs: nothing in flow (0.99 of the inflow at held pressure, 0.2 mmHg at the inlets,
capillary speeds as before), 1 s per network, no difference between two fields of the same tissue; in lobules
the labels lose what dives (3.5 of 20.8 crossings, 0.32 of 4.12 mm/mm2, 5.8 of 37.8 bifurcations), all four
numbers of the table of section 4 stay inside what was measured, in fitted they do not move; half a crossing
per eye more has lumens that run through each other, and in fitted 2 to 3 % more of the twig length touches a
capillary that is not joined to it.

What it does not do, and the reader should not expect: **it does not lower the number of vessels that stand
out (+0.9 ± 0.5), it does not make them wider, and it leaves three quarters of the excess of spokes.** It is
recommended because it is the part of the tell that a rule for twigs can put right at no cost, not because it
removes the tell.

Second: the same with the taper T1 (rule B). It is the only rule that lowers the number that stands out (-1.7
± 0.7 of an excess of 7.7 on Triton, -1.4 ± 2.2 of 7.9 on AngioVue) and takes 0.3 spokes more. Its price is
why it is second: the inlets then need 52.8 mmHg where the arterial tree has 49.2 (lobules), or the beds get
0.83 (0.79) of their flow and the two deeper beds 0.76 to 0.80; and the vessels of 15 to 20 um, which the
labels call arterioles and venules, no longer have the lumen that the node table gives them. A cap on the
lumen at those cuts costs twice as much flow and was dropped; a cut of the course at 23.5 um gains half a
spoke for twice the faulty crossings and was dropped.

How to take it into a design: apply it to the drawn pieces before the capillaries are laid and before
crossing vessels are separated in depth (it needs only the node table and the layer model), then neither the
faulty crossings nor the touching arise. T3 asks the network whether something superficial hangs on a twig;
in the package the plan of the eye should answer that, so that a twig cut by the box of a field cannot be
judged differently in two fields (it was not, in the fields checked).

## F. What remains of the tell, and where it comes from

Under the recommended rule, Triton, mean of the circles 0.6 to 1.2 mm (real in brackets):

1. **Vessels that stand out: 18.8 per circle (10.2).** Unchanged. It is the count of vessels in the node
   table: 27.6 rows of 15 um and more cross the 1.2 mm circle, where a real picture shows 14 to 16 vessels,
   histology 9 pairs and OCTA 7. The renderer shows a vessel of 15 to 20 um at 0.69 V and one of 20 um and
   more at 0.86 V on a bed of 0.39 V, as the instrument model asks, so every one of them stands out. On
   0.6 and 0.8 mm the trees hold about the real number at a cut of 15 to 18 um; outside 0.8 mm they hold too
   many vessels of 15 to 20 um (6.4 to 6.9 per circle of 15 to 18 um alone).
2. **Their calibre: 21.7 to 23.6 um of apparent width (24.0 to 28.4).** On the 1.2 mm circle 21.6 of them are
   under 26 um wide (5.9) and 1.5 to 2.0 are 30 um and more (5.0). The trees bring the blood towards the
   macula in many vessels of 15 to 25 um where real eyes show fewer and wider ones. No rule for twigs can
   widen a vessel, and the taper narrows them further.
3. **Spokes: 6.1 per circle (2.45).** Of them 3.6 lie on drawn vessels of 20 um and more, which no rule of
   this task may touch: three in four of those are straight over 200 um (real vessels of their width: 51 to
   69 %) and they lie 3.4 um (rms) from a line (real: 4.4 to 5.7 um). 1.1 lie on vessels of 15 to 20 um, 1.2
   on twigs below 15 um, 0.3 in the bed (these four numbers from both devices together). If every vessel that
   stands out were as straight and as radial as a real one, the count would by proportion still be 18.8 / 10.2
   x 2.45 = 4.5: nearly twice as many lines cross each circle.
4. **Direction: 0.42 to 0.47 of them within 20 degrees of the radius on 0.8 to 1.2 mm (Triton 0.38 to 0.40,
   AngioVue 0.34 to 0.39).** A little more radial than real; no rule moves it (a wave keeps the mean course).
5. **In fitted, the bed.** Its brightness varies less than a real bed's (0.055 V between crossings against
   0.078), so 41 % of the twigs below 15 um stand out from it where lobules has 19 %: 33 vessels stand out on
   the 1.2 mm circle against 26. That is the design's bed, not the twigs.

So what remains comes from the node table (how many vessels of 15 to 25 um reach towards the fovea, how wide
they are, how straight the ones above 20 um run) and, in one design, from the bed. This task was not allowed
to change the node table and did not. What would change it, for the owner to decide: fewer and wider vessels
towards the macula in the growth engine (new eyes, so the fundus validation would have to be run again); or a
meander of the geometry for vessels up to about 30 um (it would move vessels that the fundus validation
judged); the cut of 23.5 um for the course is the part of that which stays below what a fundus photograph
shows, and it gains half a spoke.

## G. The panel

`tiles/tile_001.png` to `tile_032.png` and `tiles/manifest.json`; `key/key.json`. Made and checked at 12:58
(format, statistics per group, what is reported and not equalised, the three bright fitted eyes in the groups
A and B). Not judged here. A judge gets `tiles/` only: `work/panel/` and `work/panel_check.json` give the
groups away.

## H. Files, and what is left undone

- `code/`: the rules (`twigs.py`), the counter and its tests (`spokes.py`, `synth.py`, `test_spokes.py`), flow,
  same tissue, labels, tables, panel and sheets; `code/README.md` says how to apply a rule to a network.
  `code/tables.py` is an older copy of `code/twigtables.py` (12:24); nothing imports it.
- `sheets/`: six sheets (12:59). `tiles/`, `key/`: the panel. `work/`: every number (`work/renders/*.jsonl`,
  `work/real_spokes.json`, `work/tree_counts_6001_6008.json`, `work/flow/`, `work/same_tissue_6001.json`,
  `work/label_counts2.json`, `work/closing_full.md`, `work/panel_check.json`), the frozen renderer
  (`work/renderer/`), the node tables (`work/eyes/`), the 24 networks of the panel (`work/nets/panel/`), an
  applied network as the README's call writes it (`work/applied/`).
- No `report.md`: refused by the harness; this section stands for it.
- Four check files (9 MB) under `work/nets/check/` are left over from a test of the prototypes' copies at
  11:10. I asked the shell to remove them and its safety check refused; I did not go round it. They can be
  deleted by hand; nothing reads them.
- ROSE: only the training folder was read, only numbers were kept (`work/real_spokes.json`, key
  `angiovue_3mm`: per picture the counts and medians, no pixel); no picture with a ROSE image was made.
  Giarratano's regions, the ROSE-1 test folders and OCTA-500 were not opened.
- Nothing outside `octa/twigs/` was written; the design folders, the specifications and the repository are as
  they were. No web request was made.

## 13:11 Last checks

- The code as it is delivered gives the pictures that were measured: lobules 6001 under T6 + T3 at 20 um and
  fitted 6002 under T1 + T6 + T3 at 20 um, rendered again with the final `twigs.py` (Triton, same noise seed),
  differ from the stored pictures of the full runs in 0 pixels.
- `code/spokes.py` (10:50) is older than the last run of its ten tests (10:52) and was not touched since:
  every count of this log was made by the tested counter.
- No process of this task is running. `tiles/` holds 32 tiles and the manifest, `key/` the key alone.
