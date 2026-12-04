# Log of stage 3: what a real superficial slab holds

All times UTC, 3 to 4 December.

## 23:50 start
No coordinator's note in octa/forms/ or octa/forms/content/. Load 4.0 on four processors.
Plan: read the amendment note, the tool's and the fit's answers and code; then (0) planted test of the
curve of line against the cut, (1) real regions and rendered hand layouts with lines added and removed,
(2) round 3 networks as they are and thinned, (3) the tracer on real and rendered, (4) the answer.

## 23:57 what was read, and the first sight on one region
Read: the amendment of 19:05, forms.py, layouts.py, stats.py, cases.py, fitlib.py, cont_measures.py (crests, line_set),
tracer.py, run_tracer.py, the fitted presets (fit/out/presets_fitted.json), the renderer's devices and switches.
No coordinator's note (checked 23:50 and 23:57).

Decisions before any run:
- The fitted instrument for the AngioVue is stage 2's variant fit (one Weibull variate, looks_max 8, no correlation
  along depth, smooth_px 0.5): CV 0.52 with B 0.227 under D17, CV 0.50 with B 0.189 under I1. The count of looks is
  open, so both are carried, and both again with the published constant 0.32 ("published B"). Floor and display:
  the export "giarratano" (white 1.23 V, 84 levels, the renderer update's floor with scale_per_um 0.016).
- Layouts: stage 1's kind hand_w (lumens of thin stretches from their own ridge widths; the fit was made on it);
  the kind hand (6.5 um for every thin line) as a variation.
- The curve: cont_measures.line_set exactly as stats.py calls it, at c = 0.20, 0.25, ..., 0.70 of the picture's own
  white W (99th percentile), the region measured whole.
- Regions "beside the fovea" are the 24 whose hand tracing has no hole of 100 um (run_tracer.py's rule; on the
  fovea: 1, 6, 13, 17, 22, 27). The question is about the bed beside the zone, so the 24 carry the answer
  (17 of the fit part 1 to 21, 7 of the check part 22 to 30).
- Added lines: random place and direction, length 60 to 240 um, turning by 8 degrees SD per pixel, lumen 6.5 um,
  depth 50 um; until the added length inside the region is the share asked for (10, 25, 50, 100 %: the last because
  the pattern's slab holds about twice the hand's length). Removed: whole stretches between forks, at random
  (10, 25 %) or the dimmest in the real picture.
- Lengths: a layout's is the Euclidean length of its pieces inside the region per area (hand_w, 30 regions:
  26.8 mm/mm2 median; the 24 beside the fovea see below); a skeleton counted by pixel steps reads about 5 % more.

First sight, region 7 (real | hand layout rendered, D17 fitted | +25 % | +100 % | -25 %):
  L(0.20) 21.6 | 24.2 | 25.7 | 26.5 | 21.6      L(0.40) 15.1 | 16.2 | 17.9 | 21.6 | 13.8
  tracer precision at 1 px against the hand's skeleton 0.954 | 0.964 | 0.921 | 0.844 | 0.950
  tracer lines away from every hand line 0.58 | 0.59 | 1.37 | 2.66 mm/mm2
Reading (one region, to be tested): the length of visible line at low cuts hardly grows when the layout doubles
(lines merge on a grid of 10 um), so the low end of the curve cannot count a dense bed; what counts added lines is
the middle of the curve, the tracer's precision against the hand and the brightness between the hand's lines.
A scene costs 0.8 s and an acquisition with its measures 0.3 s.

## 00:06 the region run (core), first reading on the fit part
Run: code/run_regions.py core (real pictures; hand_w layouts base, -25, -10, +10, +25, +50, +100 % under the four
instruments, one seed a region), then truths, then the networks, then extras (code/queue.sh). Rows: out/regions.jsonl.
Reading of the 17 fit regions beside the fovea (out/analysis_regions.md; the check part and all 24 follow):
the hand layouts hold 27.3 mm/mm2 (Euclidean length of the smoothed centre lines; 20.7 to 54.8 in the changed ones).
- Low end of the curve: L(0.20) real 24.3, hand layout rendered 25.1, +100 % only 27.5. The curve saturates: it
  cannot count a dense bed. Its middle (0.35 to 0.50 W) does move with added lines (15.5 real at 0.40; 17.8 base,
  19.4 at +25 %, 23.3 at +100 % under D17 fitted) but also with the instrument (16.7 base under I1 fitted).
  The real curve lies UNDER the rendered hand layout from 0.25 to 0.50 W under every instrument tried so far.
- What counts added lines whatever the instrument: the tracer's lines away from every hand line (real 0.73 mm/mm2;
  base 0.65 to 0.71; +10 % 0.98 to 1.04; +25 % 1.38), its precision at 1 px (real 0.946; base 0.958 to 0.962;
  +10 % 0.94; +25 % 0.92), the share of pixels more than 2.5 px from every hand line that are over 0.25 W
  (real 0.125; base 0.083 to 0.095; +10 % 0.131 to 0.141).
- The hand drew lines that are dim in the real picture: 2.24 mm/mm2 of its skeleton has no tracer line within
  1.5 px (rendered: 1.2 to 1.3).

## 00:12 the real regions against their hand layouts (core run complete), and the planted truths
Runs: code/run_regions.py core (562 s), truths (230 s); code/analyse.py regions, planted
(out/analysis_regions.md, .json; out/analysis_planted.md, .json). No coordinator's note (checked 00:11).
The reading: for every statistic, its mean over the regions as a function of the mean length of line in the layouts
(-25 % ... +100 %: 20.3 to 53.8 mm/mm2), and the length x* at which it equals the mean of the target pictures;
interval by drawing the regions again (1000 times).

Question 0 (the planted answer first): does the reading return a planted length under a WRONG instrument?
Four truths with other random lines and other seeds than the candidates' (24 regions beside the fovea):
  P1 +25 % (33.7 mm/mm2) under I1 fitted; P2 hand layout with every thin lumen +1 um (26.9) under D17 fitted;
  P3 -10 % (24.2) under D17 with the published B; P4 +50 % (40.4) under I1 with the published B.
What comes back, read with each of the four instruments:
- The tracer's lines away from every hand line: P1 33.5 to 34.0, P4 39.0 to 39.4 under all four instruments (planted
  33.7 and 40.4; intervals +-1.7). Its precision at 1 px: 33.5 to 34.4 and 39.3 to 39.9. The share of bright pixels
  away from the hand's lines: 33.6 to 34.9 and 37.3 to 39.2. These three count ADDED lines whatever the constant and
  the count of looks. They do not count removed lines (P3: "at or under the hand's", 20 to 28).
- L(0.20), the low end of the curve: P1 33.7 to 36.2, P2 27.1 to 27.8 (planted 26.9: a fatter lumen is NOT read as
  more line), P3 24.2 to 24.5 (planted 24.2), P4 37.0 to 39.6 (planted 40.4; it saturates, intervals up to 46).
  The tracer's length (0.25 W) the same but for I1 with the published B (+5). The hand's lines without a tracer line:
  P3 24.1 to 24.9. These count REMOVED (or invisible) lines whatever the instrument.
- The middle of the curve, L(0.30) to L(0.60): right only with the right instrument and lumen. P2 (lumens +1 um,
  no line added) reads as 29 to 54 mm/mm2; P1 as 27 to 48; P4 as 24 to 39. It measures how bright the lines are.
- One thing the line counters get wrong: P2 (fatter lumens) reads as "fewer lines than the hand drew" in the
  tracer's lines away from the hand's and in its precision (brighter lines raise the white, and crests of the
  floor then fall under the tracer's cut). So they under-read if real capillaries are brighter against the floor
  than the model's.
- The floor's level returns the length with the fitted constants (33.5, 34.3 for 33.7) and over-reads by 4 with
  the published one.

Question 1: the real pictures (24 regions beside the fovea; their hand layouts hold 26.9 mm/mm2).
  statistic                              real    hand layout rendered (four instruments)   met at mm/mm2 [95 %], four instruments
  L(0.20)                                23.96   24.75 to 24.83                             25.1 to 25.2 [23.8, 26.3]
  tracer's length (0.25 W)               22.50   23.09 to 23.99                             24.5 to 25.7 [23.4, 26.8]
  hand's lines without a tracer line     2.15    1.19 to 1.61 mm/mm2                        24.5 (D17 fitted); not one answer with the others
  tracer's lines away from the hand's    0.74    0.69 to 0.85 mm/mm2 (+10 %: 1.02 to 1.11)  under 20.3 to 26.4; upper ends 26.8 to 27.3 (20.9 with I1 and the published B)
  precision at 1 px                      0.945   0.948 to 0.959 (+10 %: 0.932 to 0.940)     25.5 to 26.7; upper ends 26.3 to 27.4
  bright pixels away from the hand's     0.120   0.086 to 0.103 (+10 %: 0.131 to 0.143)     28.2 to 28.9 [20.0, 30.7]
  floor level (20th percentile nearby)   0.183   0.162 to 0.174 (+25 %: 0.183 to 0.199)     29.3 to 33.8 [27.4, 35.9]
  floor grain                            0.048   0.042 to 0.044 (+50 %: 0.047 to 0.051)     37.4 to 40.8 [30.2, 43.2]
  L(0.40)                                15.34   13.74 to 17.57                             22.2, 24.4, 26.5, 34.3 by instrument
  L(0.50)                                10.56   8.79 to 11.46                              24.0, 26.3, 30.1, 38.5 by instrument
Check part alone (7 regions; layouts 25.7): L(0.20) 23.2 to 23.8 [19.9, 26.5]; tracer's lines away from the hand's
"under 19.3" to 19.3 [17.2, 30.1]; precision 24.8 to 25.6 or under; bright pixels away 19.3 to 26.7 [17.2, 31.5];
floor level 25.5 to 29.4 [21.7, 34.3]. The same picture as the fit part, with wider intervals; nothing reversed.
Reading:
- By the counters of removed lines the real pictures show 1.7 mm/mm2 LESS line than their hand layouts rendered
  (25.2 for 26.9): the hand drew lines that are too dim in the picture to be found at 0.20 to 0.25 W.
- By the counters of added lines there is nothing beyond the hand's at a capillary's brightness: the upper ends
  are 27.3 (lines away) and 27.4 (precision), 0.5 mm/mm2 over what the hand drew.
- Between the lines the real pictures are brighter than the renderings: as much as 1.3 to 2.0 mm/mm2 more of random
  lines would make in the share of bright pixels (upper end +3.8), 2.4 to 6.9 in the floor's level (upper end +9),
  10 to 14 in its grain. The three do not agree on one length, and lines that made the floor's level would be seen
  by the tracer (it would then read 1.0 to 1.5 mm/mm2 away from the hand's, not 0.74). So what is between the lines
  is not lines as bright as capillaries: floor that the model lacks, or dim vessels (hypothesis; the extras test
  thinner lumens).
- The middle of the curve says how bright the lines are, not how many: under the fitted constants the hand layout
  renders 1.2 to 2.2 mm/mm2 too much line at 0.40 W, with the published constant and I1's looks 1.6 too little.

## 00:16 the thinning and the network regions: method, tests
- code/thin.py test (out/test_thin.json): a lattice of 40 x 40 junctions, every edge three pieces, with twigs of
  another kind and blind tips; asked for 85, 70, 50 % of the length. Left 7984.0 of 7984.9, 6574 of 6575.8, 4690 of
  4697.0; new blind ends 0, edges cut in part 0, pieces of another kind taken 0; 468, 922, 1433 chains. Passed.
  How a network is thinned: chains of superficial capillaries (bed 1, role "capillary") through nodes with two
  pieces, junctions counted over the whole network; a chain is taken only if its two ends are different nodes with
  three pieces or more; a node gives up one chain a pass; chains from the whole field with the same chance until the
  ring 0.5 to 1.4 mm holds the target (length in three dimensions, as the pattern's 33 to 40 is counted).
- A whole 3 mm field of a network took 58 s to build under the load (8 on four processors), 76 s with four
  acquisitions: 20 variants would take 25 minutes. Changed to regions rendered as fields of their own (the tool's
  region device, 91 x 91 A-scans, every piece of the network that reaches into the region or its margin, bed-coded
  depths of the whole network): 30 s a variant. Test on eye 6001 as built, region by region against the crop of
  the whole field (other seeds): L(0.20) 24.3 | 25.2, 26.5 | 26.0, 26.8 | 26.7, 25.0 | 24.4; L(0.40) 18.5 | 18.4,
  22.1 | 21.8, 21.1 | 21.8, 19.7 | 18.6; floor level 0.24 | 0.24, 0.28 | 0.29, 0.27 | 0.28, 0.22 | 0.21 (superior,
  inferior, nasal, temporal; region method | whole field); what the regions hold is the same to 0.2 mm/mm2.
  The whole-field rows are kept in out/networks_whole_field_6001.jsonl.
- Where the regions are: four per eye, centres 0.95 mm from the fovea superior, inferior, nasal, temporal, each
  0.898 mm wide (91 px of 9.87 um) and so from 0.50 to 1.40 mm along its axis. Why there: one region in five of
  Giarratano's holds the avascular zone (6 of 30), the others show none at any side and each is as large as a
  third of the 3 mm scan; that fits a central region and its four neighbours. The data carry no record of where a
  region was cut (a file is a number), so this is my reading of the pictures (sheets/real_regions_1_to_30.png),
  not a fact I could check.
- First sight, eye 6001 as built (48.0 mm/mm2 projected in the slab: 31.5 of superficial capillaries, 36.3 in
  three dimensions; D17 fitted, 4 regions): L(0.20) 25.6, L(0.40) 20.4, L(0.50) 14.3, floor level 0.25 (real 24.0,
  15.3, 10.6, 0.183).

## 00:24 networks, first phase (three and a half eyes), and what can be drawn apart
Run: code/run_networks.py 1 (as built, without the nerve-fibre bed, thinned to 30, 25, 20; 15 s a variant), table by
code/analyse.py networks. No coordinator's note (checked 00:19).
The surprise: the regions of the network as built (40 mm/mm2 projected in the slab) show hardly more line than the
hand layouts of 27 mm/mm2 rendered by the same instrument (D17 fitted): L(0.20) 24.8 | 24.8, L(0.30) 23.2 | 22.8,
L(0.40) 18.7 | 17.6, tracer's length 24.3 | 24.0 (real: 24.0, 20.4, 15.3, 22.5). Without the nerve-fibre bed
(36 mm/mm2) the network gives the hand layout's curve to 0.5 mm/mm2 at every cut up to 0.50 W. What differs is
the level between the lines: 0.218 as built, 0.204 without the nerve-fibre bed, 0.193 thinned to 25, 0.171 thinned
to 20, against 0.171 for the hand layouts and 0.183 real.
Question: is that the instrument or the geometry? Run: code/merged.py (out/merged.json): centre lines drawn on a grid
of 2.47 um, widened by half a merge distance, thinned again, measured by the same length rule (divided by the
rule's factor at distance 0, 0.98 to 1.03). Mean over 24 hand layouts and over 16 network regions:
  true projected length -> left after merging at 10 | 20 | 30 um
  hand layouts as drawn        26.85 -> 26.4 | 25.8 | 25.3
  hand layouts +25 % random    33.7  -> 31.8 | 30.1 | 27.9
  hand layouts +50 %           40.4  -> 37.0 | 33.6 | 29.9
  hand layouts +100 %          53.8  -> 45.8 | 38.8 | 31.3
  network as built             39.8  -> 36.3 | 33.0 | 27.5
  network without nerve-fibre  35.4  -> 33.4 | 31.4 | 27.0
  network thinned to 20        30.3  -> 28.0 | 26.3 | 23.6
  thinned to 20, no nerve-fibre 25.9 -> 24.6 | 24.0 | 22.3
  thinned to 10, no nerve-fibre 18.2 -> 17.3 | 17.0 | 16.1
Reading: it is the geometry. A hand draws lines that stand apart (26.85 stays 25.3 at 30 um); of the network's
39.8 mm/mm2, 12.3 lie within 30 um of another line, and what can be drawn apart is 27.5: what the hands drew.
So the hand tracings' 24 to 27 mm/mm2 and the pattern's 40 projected are NOT in contradiction by themselves: a
centre-line count on pixels of 10 um is a count after merging. What then tells a dense bed from a sparse one in a
picture is not the length of line but what lies between and under the lines (the floor's level, the brightness and
width of ridges), and those hang on the floor model and on the lumen and the constant.

## 00:34 the networks, complete for the task's five variants (four eyes); further thinning on two eyes
Runs: code/run_networks.py 1 (four eyes: as built, no nerve-fibre bed, thinned to 30, 25, 20) and 2 (thinned to
15 and 10, and the family without the nerve-fibre bed; stopped after eyes 6001 and 6002 for time: 8 regions a
variant, said so in the tables). Tables: out/analysis_networks.md, out/answer_tables.md. No new blind end in any
thinned network (tips 923 before and after in eye 6001; all records in out/networks.jsonl).
- As built the 16 regions hold 39.8 mm/mm2 projected in the slab (27.2 superficial capillaries, 31.5 in three
  dimensions; 4.4 nerve-fibre capillaries; 7.5 drawn; by eye 48.0, 39.9, 36.6, 34.8).
- Against the real 24 regions (difference over its standard error; D17 fitted | I1 fitted | D17 and I1 with the
  published B): L(0.20) as built +1.7 | +1.2 | +1.4 | +0.4; thinned to 25 -1.4 | -1.6 | -1.6 | -2.3; thinned to 20
  -4.5 | -4.8 | -4.9 | -5.0. Floor's level as built +3.6 | +3.7 | +2.3 | +1.7; thinned to 25 +0.9 | +1.1 | -0.5 | -1.2;
  thinned to 20 -2.3 | -2.0 | -3.7 | -4.0.
- Met at (everything in the slab; four eyes, with the nerve-fibre bed): L(0.20) 36.9 to 39.0 [33.9, 39.8];
  tracer's length 34.2 to 39.2 [31.8, 39.8]; floor's level 32.9 to 36.5 [30.7, 39.0]. Without the nerve-fibre bed
  (two eyes): 34.8 to 36.8, 32.2 to 36.9, 31.3 to 34.8.
- A network that holds the hands' total (thinned to 20 without the nerve-fibre bed: 25.9) shows L(0.20) 21.0
  (-5.9 SE) and a floor of 0.154 W (-5.8 SE).
Reading: with the pattern's arrangement the real pictures are those of a slab that holds 31 to 39 mm/mm2 projected;
with lines that stand apart as a hand draws them, of 25 to 27 (and 29 to 34 by the floor's level). The pictures do
not say which arrangement is the real one.

## 00:36 variations on the regions (first 8 of the fit part; the rest is running)
Run: code/run_regions.py extra (trimmed for time to: thin lumens +-1 um; +50 and +100 % at 4.5 and 3.5 um; a second
capillary under 50 % and under every thin line, 30 um deeper; the export's floor without its growth and no floor,
on the hand layout and on +25 %; the whole grid with 0.2 px more smoothing). Dropped for time: long added lines,
the dimmest stretches removed, a second seed, the layout with one lumen for all. Table: out/analysis_extras.md.
First reading (8 regions, D17 fitted; "reads" = the length that a counter gives on the grid of the same instrument):
- Thin lumens +-1 um (27.6 mm/mm2): L(0.20) reads 27.6 and 27.6: blind to the lumen, as planted P2 said. The floor's
  level reads 29.7 and 26.3. L(0.40) reads 36.7 and 24.0.
- Thin added lines do not hide: +50 % at 4.5 um (41.6) reads 36 to 39 in every counter, at 3.5 um 33 to 37;
  +100 % at 3.5 um (55.4) reads 38 to 46. A capillary would have to be thinner than 3.5 um to go unseen.
- A second capillary UNDER drawn lines is not seen by any counter: under every line (53.7 mm/mm2) L(0.20) reads
  28.4, the tracer's lines away from the hand's "under 20.9", the floor's level 29.8. Only the middle of the curve
  moves (L(0.40) 22.2 against 17.9; reads 48), and one micrometre of lumen moves it as much as a second capillary
  under half the lines (19.9 and 20.2).
- THE FLOOR DECIDES WHAT THE COUNTERS OF ADDED LINES SAY. Without the growth of the floor with the tissue
  (scale_per_um 0) the rendering of the hand layout has 0.08 mm/mm2 of tracer lines away from the hand's (0.63 with
  the export's floor; real 0.80), 0.1 % bright pixels away (7.5 %; real 14.7 %), a floor level of 0.109 W (0.174;
  real 0.193). So nearly everything that the tracer finds away from the hand's lines in a rendering is crests of the
  floor's noise, and "nothing beyond what the hand drew" holds only if the real floor is as grainy as the export's.
  With the floor without growth the same real pictures read as the hand's layout plus about a fifth to a third
  (tracer's lines 33, precision 34, bright pixels 36, L(0.20) 29.5 mm/mm2; two points of the grid only).
  Stage 2 found the floor without growth too smooth on vessel-free tissue and the export's growth too strong: the
  truth lies between, and so do these readings.
- 0.2 px more smoothing: L(0.20) 26.2 for 26.0, tracer's lines 27.2 for 29.0, bright pixels 30.0 for 31.6; the
  floor's level 25.5 for 32.7 (more smoothing lifts the floor of a rendering). The counters of line hold; the
  floor's level does not.
Consequence, queued: the networks (as built, thinned to 25 and 20) under the floor without growth (phase 4).

## 00:41 the variations, final on the 17 fit regions beside the fovea (D17 fitted)
Run: code/run_regions.py extra, stopped after region 21 for time (the check part has no variations);
code/analyse.py extras (out/analysis_extras.md). No coordinator's note (checked 00:39).
Real | hand layout (27.3 mm/mm2): L(0.20) 24.25 | 25.06; tracer's lines away from the hand's 0.73 | 0.65; precision
0.946 | 0.962; bright pixels away 12.5 | 8.3 %; floor level 0.189 | 0.173 W.
- Lumen +-1 um: L(0.20) reads 27.4 | 27.2 (truth 27.3); floor's level 29.4 | 25.8; L(0.40) 35.9 | 23.6.
- +50 % at 4.5 um (41.1): reads 36.5 to 38.6; at 3.5 um 33.1 to 37.1; +100 % at 3.5 um (54.8): 37.9 to 45.6.
- A second capillary under half | every line (40.3 | 53.1): L(0.20) reads 28.3 | 29.2, floor's level 28.5 | 29.7,
  tracer's lines away "under 20.7" both; L(0.40) reads 37.5 | 48.3.
- Floor without growth: hand layout 0.08 mm/mm2 of tracer lines away, precision 0.993, bright pixels 0.1 %, floor
  0.109 W, L(0.20) 23.66; +25 %: 0.95, 0.942, 12.3 %, 0.143 W, 25.05. The real pictures read on these two points:
  L(0.20) 30.3, tracer's lines 32.5, precision 33.7, bright pixels 34.4 mm/mm2; floor level and grain out of reach.
- 0.2 px more smoothing: L(0.20) met at 26.1 (25.8), tracer's length 25.2 (25.1), precision 26.8 (25.8), bright
  pixels 28.3 (29.8), floor's level 24.4 (31.7).
Reading: the low end of the curve and the tracer's length are the only counters that do not lean on lumen,
constant, looks or blur; they lean on the floor's noise (25 to 26 with the export's floor, 30 without growth) and
on the arrangement. The floor's level leans on everything (lumen 2, constant 2 to 4, blur 7, floor noise).

## 00:49 the slab's borders, the networks under a floor without growth, and the answer
Runs: code/run_networks.py 3 (eyes 6001, 6002: the network as built with the lower border of the superficial slab
at 62 um and at 130 um) and 4 (four eyes, D17 and I1 fitted: as built, thinned to 25 and 20 under the export's floor
without its growth). Tables 2c and 2d of out/answer_tables.md. No coordinator's note (checked 00:39 and 00:48).
- Slab to 62 um (27.1 mm/mm2 in it): L(0.20) 18.8 to 19.0 (7.5 to 8.4 SE under the real 24.0), tracer's length 16.7
  to 17.4, free ends 11.8 to 14.5 per mm (real 6.1), floor 0.138 to 0.145 W. Slab to 130 um (72.7): L(0.20) 27.2 to
  27.6 (6.8 to 9.8 over), floor 0.29 to 0.35 W. Reading: neither is the real slab; the border between the superficial
  and the intermediate bed is the one the pictures allow. It says nothing about where a device cuts, only that the
  real picture does not hold a second bed as dense as the pattern's intermediate one.
- Floor without growth, 16 regions: as built (39.8) L(0.20) 23.9 | 23.5 (-0.1 | -1.0 SE; D17 | I1 fitted), tracer's
  length 23.6 | 23.0 (+2.2 | +0.9), floor level 0.169 | 0.166 W (-1.2 | -1.6), grain 0.026 | 0.027 (-9.8 | -9.0);
  thinned to 25 (34.5): L(0.20) 22.1 | 21.8 (-4.0 | -4.6), floor 0.133 | 0.132 (-6.3 | -6.7); thinned to 20: -8.5 | -9.0.
  Eye 6001 as built: L(0.20) 25.2, L(0.40) 20.0, floor 0.226 W (D17 fitted): still over.
  Reading: the verdict on the pattern turns with the floor. Export's floor: thin to 25 (33 to 39 mm/mm2 in the slab);
  floor without growth: leave as built (about 40). Stage 2 put the real floor between the two. The floor was fitted on
  the ring between the capillaries of rendered networks, so floor and density are one knot.
- The answer is assembled from out/answer_part_0..5.md and out/answer_tables.md by code/assemble.py into
  content_answer.md; the chart is sheets/curves.png (code/chart.py; palettes checked with the chart skill's validator).
What I would do next with more time: the same reading on the check part with the variations; a floor between the two;
ROSE-1's hand layouts (thick strokes) for the wide vessels; the count of lumens in B-scans of the raw volume.

## 00:54 the planted test of the merged length, and the finer grid
Question: is the merged length (code/merged.py) right? It had only its check at distance 0.
Run: code/merged.py test (out/test_merged.json): nine pairs of parallel lines across a region, the two lines of a
pair 8, 16, 26, 36, 46 um apart, along the grid and at 27 degrees; known: merged at m, a pair is one line if it is
closer than m and two if not.
Result on the first grid (2.47 um): along the grid all right; at 27 degrees three cases wrong: 16 um apart merged at
10 um read 3.06 lines (2), 26 um at 20 um read 3.33 (2), 36 um at 30 um read 1.76 (2). The staircase of an oblique
line lets two widened lines touch in places: ladders. On a grid twice as fine (1.23 um) all ten cases are right.
The whole computation again on the finer grid (115 s): hand layouts 26.85 -> 26.6 | 26.0 | 25.4 (first grid 26.4 |
25.8 | 25.3); +100 % 53.8 -> 46.4 | 39.1 | 31.8; network as built 39.8 -> 36.4 | 33.1 | 28.1 (36.3 | 33.0 | 27.5);
without the nerve-fibre bed 35.4 -> 33.4 | 31.5 | 27.6; thinned to 20 30.3 -> 28.1 | 26.2 | 23.7. Largest change 0.6.
Reading: the first numbers stood; the answer and the chart carry the finer grid's. The log entry of 00:24 has the
first grid's numbers. out/merged_grid_2p5um.json keeps them.

## 00:55 end of stage 3
content_answer.md is assembled (code/assemble.py; no placeholder left); sheets/curves.png is drawn from the final rows.
No coordinator's note at any check (23:50, 23:57, 00:11, 00:19, 00:39, 00:48, 00:54). No test part was opened; no
ROSE-1 file was read and nothing was written under octa/restricted/. One computation at a time throughout (the
queues of code/queue*.sh; twice a queued job was paused for a short test and resumed), nice 15, one thread.
