# Running log of the verification of the twig experiment

Kept by the verifying agent. Times are UTC on 2026-12-03, read from the clock. Newest entries at the bottom.
Each entry: what was looked at or run, the hypothesis (H), what came out (R). Everything written by this
verification is under `octa/twigs/verify/` (code in `code/`, numbers in `work/`, pictures in `sheets/`); a
picture that shows a ROSE image goes under `octa/restricted/_sheets/twigs/` and nowhere else. `OCTA/` stands
for `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/`.
The colleague's work is `OCTA/twigs/` (its `log.md`, `code/`, `work/`); nothing of it is changed.

## 13:54 Start: what was read

The task; the colleague's `log.md` whole (1,119 lines; the report is its part from "13:06 Closing");
`code/README.md`, `code/spokes.py`, `code/twigs.py`, `code/eyes.py`, `code/treestats.py`, `code/same_tissue.py`,
`code/render_rules.py`, `work/renderer/calibrated.py`; `design/capillaries_spec.md` sections 4 and 5.4;
`research/plexuses_verified.md` (table of targets, rows 7, 33, 37 to 39; sections 2 to 5);
`design/judging_instrument/spec_work/LOG.md` E1, E3, E4, E5; `round2/judging/render/README.md` and
`octa_render.py` to line 770 (devices, bed coding, loss, occupancy, law, scene); `measure_code/realdata.py`;
`restricted/README.txt`; `eval/splits.json`; `key/key.json`; both ratings files.

Machine: 4 cores, load 2.9 when I began; one Python process of mine at a time (`verify/run.sh`: pinned engine
and kit on the path, one thread; the colleague's `code/` is not on the path unless a script adds it and says so).

Things noticed while reading, each to be tested:
- N1. "Stands out" in `spokes.py` is relative to the spread of the bed about a crossing (excess in bed SDs,
  sum of 4). A bed that is more even than a real one makes more crossings stand out with no vessel changed
  (the colleague says so for "fitted"). So the count is a property of vessel AND bed. A counter with an
  absolute threshold is needed beside it (part 1).
- N2. The renderer codes depth by bed label (`bed_code`), and Triton and AngioVue put beds 0 and 1 in the
  superficial slab, PLEX beds 0, 1 and 2. T3 relabels a twig that dives to bed 2 or 3: on Triton and AngioVue
  it leaves the superficial slab and enters the DEEP slab; on PLEX a twig relabelled to bed 2 stays in the
  superficial slab. The colleague rendered Triton and AngioVue only, and looked at the deep slab once, at the
  cut of 15 um, by eye. To test: the deep slab under the recommended rule, counted; PLEX.
- N3. T3 reads `meta["units"]` and asks the network of the field whether something superficial hangs on a
  twig. Both are properties of a design's file, not of the eye. It was tried on lobules and fitted; round 2
  has a third design (sprouts). To test: does `apply` run on sprouts, and what does it do there.
- N4. T6 moves every node of a twig across ITS OWN row by one wave that is a function of the length from the
  base. Where a side branch leaves inside a twig (at the cut of 20 um twigs branch), the junction node moves
  across the parent row and the first node of the branch across the branch row, by the same amplitude in two
  directions: a jog of up to amplitude x 2 sin(angle / 2) between two nodes 12 um apart. To test: lengths and
  angles of pieces after the rule.
- N5. The panel is not paired (three groups of eight different eyes); the full runs are paired but were
  measured with the one counter whose threshold the task asks about.
- N6. The research table's row 38 says "count arterioles and venules crossing a circle of 1.2 mm radius" in
  the column "on the graph": that is how the research proposes to count on a graph, not what the papers did.

## 14:00 The node tables counted with my own code (`code/tree_count.py`, `code/tree_tables.py`)

Eyes 6001 to 6008 grown by me with the pinned engine (`network.generate(seed)`, 9 to 12 s each, kept in
`verify/work/eyes/`). H: the colleague's kept node tables are what the engine gives. R: yes, all eight are
equal to mine to the last bit (x, y, radius, flow, parents, traits).

My count (exact intersections of every segment with the circle; both when a segment cuts twice) against the
colleague's (`work/tree_counts_6001_6008.json`): equal eye by eye on every circle, for all rows and for the
rows of 15 um and more. His table of rows by lumen class holds (48.0 +- 3.6 on 1.2 mm; 27.6 +- 2.3 of 15 um
and more; 17.9 +- 1.6 of 20 um and more; 10.6 +- 2.1 of 25 um and more; no row crosses 0.30 mm).

What his table does not say (`work/tree_tables.log`):
- The classes are those of "an eye of average calibre". These eight eyes have a calibre trait of 0.905 to
  1.039, mean 0.962. By the lumen a row HAS in its eye, which is what a picture shows, the 1.2 mm circle holds
  25.4 +- 2.4 rows of 15 um and more (not 27.6), 16.9 +- 2.7 of 20 um and more, 9.2 +- 3.6 of 25 um and more
  and 3.2 +- 2.3 of 30 um and more; the 0.8 mm circle 11.6 of 15 um and more (not 14.8).
- 94 to 98 % of the crossings on 1.0 and 1.2 mm run inwards (root side outside the circle): they are vessels
  that enter, not vessels that pass.
- Arteries carry 9.9 mm2 (in the engine's unit, tissue weighted by demand) across the 1.2 mm circle, in 23.6
  rows: 0.42 per row, which is 22 um by the engine's law. In 9 arterioles the same blood would need 29 um
  each (1.1 mm2; my arithmetic with `geometry.diameter_um`), the size of histology's fourth order (31.5 +- 7.6
  um, An 2020). So "too many" and "too thin" are one fact of the trees, not two.
- Vessels of 20 um and more (lumen as it is) that run into the 3 mm field (cross 1.5 mm inwards): 23.4 +- 2.6
  per eye (12.0 arterial), lumen there 27 um in the median (quartiles 24 to 31). Followed along the child of
  the larger flow they have 2.9 side branches per mm (median side branch 13 um) and fall by 1.2 Strahler
  orders; only 18 of 96 arterial ones can be followed for 1.2 mm.
- Course of the rows themselves at the crossings (200 um along the tree): rows of 25 um and more are straight
  (length over chord at most 1.03) in 75 to 88 % on 0.6 to 1.2 mm and lie 2.6 to 3.0 um rms from a line;
  20 to 25 um: 67 to 87 %, 3.3 to 3.9 um; 15 to 20 um: 63 to 76 %, 3.2 to 4.5 um.

## 14:02 What the two papers behind "9 pairs" and "7 pairs" say (PubMed, abstracts)

Based on articles retrieved from PubMed. Yu et al. 2010 (https://doi.org/10.1167/iovs.10-5415), abstract:
"The parafoveal region was supplied by dense vasculature with approximately nine closely arranged pairs of
arterioles and venules. Each arteriole had abundant branches and a high degree of asymmetry (~10 generations
and 3.5 orders within 1.2-mm length). Only a few arterioles (average ~2.9) supplied the terminal capillary
ring." Bonnin et al. 2015 (https://doi.org/10.1097/IAE.0000000000000839), abstract: "The SCP was composed on
average of 7 pairs of arterioles and venules obvious on each 3-mm x 3-mm optical coherence tomography
angiography scanning area."

R (N6 confirmed): neither abstract counts on a circle. The "1.2 mm" of Yu 2010 is a LENGTH of an arteriole
along which it has about 10 generations of branches; the nine pairs are the arterioles and venules that
supply the parafovea, and Bonnin's seven pairs are those "obvious" on a whole 3 mm scan. So:
- "histology counts about 9 pairs across the circle of 1.2 mm radius" is not a measurement. What is measured
  is: 7 to 9 pairs (14 to 18 vessels) of supplying arterioles and venules about the fovea. The nearest count
  on the trees is the number of wide vessels that run into the field: 23.4 of 20 um and more across 1.5 mm,
  17 of 20 um and more across 1.2 mm, 9 of 25 um and more across 1.2 mm.
- Yu's second sentence is a measurement the trees can be held against, and they do not have it: about 10
  generations and 3.5 orders within 1.2 mm of an arteriole (a trunk with many small side branches) against
  2.9 side branches per mm (median lumen 13 um) and 1.2 orders along the course in the node table (which draws nothing below 8 um,
  so first-order side branches are not in it; even so the trunk loses its blood in a few large forks, where
  a real one keeps its size and sheds small branches).
Both bodies were not accessible to the research check either (its row 38: "abstract; bodies not accessible").

## 14:05 The panel scored with my own code (`code/score_panel.py`, `work/panel_scores.json`, `.log`)

32 tiles, 2 raters, every tile rated by both. Mean (SD) [range]:

| Group | rater 1: p_real | vessels | bed | rater 2: p_real | vessels | bed |
|---|---|---|---|---|---|---|
| real (8) | 93.2 (1.4) [91 to 95] | 8.9 | 8.4 | 93.4 (1.4) [92 to 96] | 8.9 | 8.8 |
| T0 (8) | 6.0 (2.0) [3 to 9] | 3.1 (0.8) | 3.4 | 6.8 (2.1) [4 to 10] | 2.8 (0.7) | 3.5 |
| rule A (8) | 6.5 (2.9) [3 to 12] | 3.1 (0.8) | 3.6 | 6.8 (4.1) [3 to 15] | 2.6 (0.7) | 3.4 |
| rule B (8) | 8.5 (3.1) [5 to 15] | 3.9 (0.8) | 3.6 | 9.2 (5.6) [4 to 20] | 3.5 (0.8) | 3.2 |

- No simulated tile above 20, no real tile below 91, either rater.
- Rule A against T0 (mean of both raters per tile; exact permutation within design): p_real +0.25 (p 0.87),
  vessels -0.06 (p 1.0), bed +0.06 (p 1.0). Nothing.
- Rule B against T0: p_real +2.5 (p 0.036; rater 1 alone 0.023, rater 2 alone 0.18), vessels +0.75 (p 0.089;
  both raters +0.75), bed 0.0. Rule B against rule A: vessels +0.81 (p 0.058). Nine comparisons per rater, none
  corrected: at most a hint, in the same direction for both raters, that the taper helps the look of the
  vessels. Rater 1 wrote "slender tapering vessels" on one B tile and gave it 5.
- The design moves the scores more than any rule: lobules against fitted p_real 9.5 against 5.1, bed 4.0
  against 2.9 (12 tiles each), vessels 3.1 against 3.3.
- The raters agree on the simulated tiles: r = 0.86 (p_real), 0.64 (vessels), 0.69 (bed).
- Words of the reasons (tiles of 8 in which rater 1, rater 2 use the word family): "wavy, knobbly, worm,
  wiry, root" T0 3, 5; A 3, 3; B 3, 0: the lobules tiles read as wavy before any rule, and the fitted tiles
  under rule A still read "long straight wide spokes", "uniformly bright and smooth". "Loop, parallel pair,
  rejoin, hairpin": T0 2, 3; A 4, 4; B 1, 1. "Spokes, from every side": T0 3, 0; A 2, 2; B 5, 1. No family
  falls from T0 to A.
- What both raters put first for the larger vessels is not in the colleague's section F: a wide trunk at or
  round the rim of the avascular zone (rater 1: wide-vessel pixels within 0.5 mm of the centre of the zone
  in 12 of 24 simulated tiles and in no real one; rater 2: "most telling"), no preferred direction (real
  vessels come from above and below and leave the belt beside the fovea to fine twigs), trunks that keep
  width and brightness to a blunt end where real ones "thin steadily, dim as they thin, and their last third
  cannot be told from the bed", and side branches (real: short thin ones every 10 to 20 px, a fishbone).

Trivial differences in the files (all 32 tiles: PNG, mode L, 320 x 320, IHDR IDAT IDAT IEND, same zlib header):
- **Not reported by the colleague: the outermost columns of every real tile are dark.** Mean of the first and
  last column over the mean of their neighbours: real 0.575 (0.553 to 0.624), T0 0.985, A 1.010, B 1.005
  (0.96 to 1.05). It separates real from simulated without a miss; rater 1 saw it ("outermost columns that
  differ from their neighbours (all 8)"). Also real against simulated, and a property of the instrument model
  not of a rule: step of the row means from row to row 7.5 against 3.6 to 3.9 (scan lines), of the column
  means 4.7 against 3.4 to 3.8.
- Between the simulated groups nothing in the files separates A from T0 (best AUC 0.77) ; B from T0: SD of
  grey 54.2 against 55.5 (AUC 0.16), what a taper does. The colleague's own findings (three bright fitted eyes
  in A and B, file size, black and white pixels) hold as he reports them. Order of the tiles: 24 runs of
  groups in 32 tiles (24.6 expected by chance).

What the panel supports: (1) every simulated tile is told at once, mostly by things no twig rule touches
(no trace of a scan; a closed bed; wide trunks at the zone); (2) rule A changes nothing that two AI raters
see; (3) a weak hint for rule B. It does not support the choice of A over B, nor that A should be applied.
Limits: two AI raters, one of them with the title of a task about beds in his context; 8 unpaired tiles per
group with different eyes; p_real sits on the floor for every simulated tile, so only the sub-scores can
show a rule, and their spread between eyes (SD 0.8) is as large as the largest difference found.

## 14:08 to 14:17 Renders through the judging renderer as it stands (`code/render_jobs.py`, `work/jobs1.txt`, `work/renders/`)

26 scenes, 24 to 32 s each, one process: lobules 6001 (T0, A = T6+T3@20, T6@20), sprouts 6001 and 6002 (T0, A),
lobules and fitted 6005 and 6006 (T0, A, B = T1+T6+T3@20; lobules also T6@20), lobules 6002 to 6004 (T6@20),
lobules 6001 on PLEX (T0, A). Renderer: `round2/judging/render/octa_render.py` of 12:09 (md5 11dfbbeb...), not
the colleague's frozen copy; judging mode, form "loss", noise seed = eye; the rule applied by me with his
`twigs.apply` and the node tables grown by me.

- H: his stored pictures are what the judging renderer gives for his rule. R (`code/compare_pixels.py`):
  lobules 6001, T0 and T6+T3@20, superficial and deep slab: 0 of 102,400 pixels differ from his stored files,
  all four. His pictures are reproduced exactly.
- What `apply` changed, as he reports it: lobules 6001: x and y of 6,534 nodes (largest 19.53 um), depth of
  1,543 nodes, bed of 1,206 pieces, role of 4,332 pieces, 68 twigs dive, 3 of them to the deep bed.
- N3: `apply` runs on sprouts (same roles, same drawn pieces as lobules) and dives 74 (6001) and 82 (6002)
  twigs; in fitted 11 to 27 twigs dive at the cut of 20 um (he names 7, of eye 6001 at the cut of 15 um).

## 14:10 to 14:20 My own counter (`code/mycount.py`), tested on synthetic pictures of my own (`code/test_mycount.py`)

What it is (at the top of the file): centre = centroid of the dark region in the middle (my own finder);
plateau V = 99th percentile of the picture smoothed by one pixel; a crossing = a maximum along the circle;
the ridge is followed 75 um each way by my own tracker; brightness = the 20th percentile of the smoothed
picture along those 150 um ("persistence"), over V; a vessel STANDS OUT WHEN ITS PERSISTENCE IS AT LEAST T, a
share of V. No statistics of the bed enter. Counts are given for T = 0.45 to 0.80. Width: full width at half
height above the 10th percentile within 70 um. Straight: at most 3 um rms from a line over the 150 um.

Faults of mine on the way, found by the tests: (1) a bed alone, or thin lines alone, has no plateau, so the
99th percentile made everything bright (first run: 40 alarms per circle at T 0.60): the known plateau is given
in those two tests (`v=`); real and rendered pictures have wide vessels. (2) The length over chord of my
tracker read 1.035 on a straight line (steps of half a pixel across): the path is smoothed over three points
and "straight" is defined by the rms distance instead. (3) Two maxima near one vessel were both followed onto
it: courses that run together are merged.

Final run, all five pass (`work/test_mycount.log`, `.json`):
| Test | Known | Read |
|---|---|---|
| A centre | zones up to 420 um off the middle | 6 to 16 um off |
| B count | 8 vessels of 26 to 45 um, 0.8 to 1.0 V | T 0.45: 10.8; 0.50: 8.6; 0.55: 8.2; 0.60: 8.1; 0.65: 8.0; 0.70: 8.0; 0.75: 7.7; 0.80: 6.8 |
| B width, brightness | the same vessels | width -0.8 +- 3.7 um; persistence -0.01 +- 0.09 V |
| C bed alone | ridges 0.42 V | 0.0 at every T |
| D thin lines (as wide as a capillary) | 0.5 to 0.9 V | read about 0.6 of their brightness: at T 0.50 a line of 0.9 V is counted in 0.90, of 0.8 V in 0.29, of 0.7 V in 0.02; from T 0.60 none |
| E straightness | radial vessels of 30 um, waves of 0, 4, 8, 12 um rms | rms 2.0, 2.7, 4.1, 5.5 um; straight 0.96, 0.64, 0.28, 0.10; angle 0.6 to 11 degrees |
So my T from 0.60 up counts wide bright vessels only; T 0.45 to 0.50 lets thin bright lines in.

## 14:20 to 14:31 Both counters on 381 pictures (`code/measure_pictures.py`, `work/measured.jsonl`; tables by `code/count_tables.py`, `code/extra_tables.py`, `code/straight_table.py`)

Real: OCTAGON 36 (superficial and deep), AROMA graded Good every third (37), ROSE-1 training folder 30
(numbers only; no place of a crossing and no file name kept; read with python -I). Rendered: his stored
renders (T0: eyes 6001 to 6008 of lobules and fitted, both devices; the rules: eyes 6001 to 6004) and mine;
the 32 tiles. His counter with its threshold at 3, 4, 5 and 6 (his is 4). 1.4 s a picture.

**His counter run by me gives his numbers.** Real Triton 4.5 / 8.9 / 11.9 / 15.5 (mean 10.21) and spokes
0.8 / 2.2 / 3.2 / 3.6 (2.45); real AngioVue 5.3 / 10.1 / 12.4 / 13.7; real PLEX on my third 5.0 / 9.7 / 13.0 /
15.5 (he: 5.1 / 9.2 / 12.6 / 15.5 on all 109); T0 lobules 6.0 / 13.6 / 20.0 / 25.8, fitted 9.6 / 17.0 / 24.4 /
32.8; the straightness, width and direction rows of his section C to the last digit
(`work/count_tables.log`, `code/straight_table.py`).

**Do the counts depend on the threshold?** Triton, per circle, mean of 0.6 to 1.2 mm:
| | real (36) | T0 lobules (8) | T0 fitted (8) | T0 sprouts (2) | ratio lobules / fitted over real |
|---|---|---|---|---|---|
| his, excess 3 | 14.1 | 22.4 | 26.8 | 21.9 | 1.59 / 1.90 |
| his, excess 4 | 10.2 | 16.3 | 20.9 | 14.5 | 1.60 / 2.05 |
| his, excess 5 | 8.0 | 11.7 | 16.6 | 10.3 | 1.47 / 2.09 |
| his, excess 6 | 6.4 | 8.3 | 12.7 | 7.0 | 1.30 / 2.00 |
| mine, T 0.50 (my V) | 12.5 | 25.6 | 26.8 | 25.9 | 2.04 / 2.13 |
| mine, T 0.60 | 8.2 | 16.3 | 16.4 | 15.6 | 1.99 / 2.00 |
| mine, T 0.70 | 5.6 | 10.6 | 10.5 | 10.6 | 1.90 / 1.88 |
| mine with the judge's plateau, T 0.50 | 9.6 | 17.2 | 16.4 | | 1.80 / 1.72 |
| mine with the judge's plateau, T 0.60 | 6.1 | 10.1 | 10.0 | | 1.64 / 1.62 |
R:
- The excess is there at every threshold of both counters: 1.3 to 2.1 times real. It does not go away at a
  high threshold, so it is not only thin dim lines.
- N1 confirmed: by his counter fitted has 1.3 to 1.5 times the vessels of lobules ON THE SAME TREES (20.9
  against 16.3), and sprouts fewer than lobules; by a threshold that does not look at the bed the three
  designs have the same number (16.3, 16.4, 15.6 at T 0.60). His count is a count of vessel against bed: his
  bed SD is 0.085 V in lobules, 0.055 in fitted, 0.092 in sprouts, 0.078 in real pictures. His own reading of
  that is right; the consequence is that "1.9 to 2.1 times in fitted" is not a number about vessels.
- My own plateau (99th percentile after smoothing) is 213 grey in real and 199 in rendered pictures (the
  judge's: 239 and 238): rendered vessels are thinner, so the smoothed percentile is lower. With my V the
  rendered pictures are counted 7 % more leniently; with the judge's plateau the ratio is 1.6 to 1.9, not 2.0.

**The rules, paired on the same eye and design** (Triton, 12 pairs for A and B: his 8 and my 4; mean of the
four circles +- standard error):
| | his stand out (excess 4) | his spokes | my count T 0.50 | T 0.60 | T 0.70 | my spokes |
|---|---|---|---|---|---|---|
| T1 (15), 8 pairs | -0.75 +- 0.79 | -0.28 +- 0.14 | -1.59 +- 0.25 | -0.84 +- 0.21 | -0.06 | +0.06 +- 0.23 |
| T6+T3 (15), 8 pairs | +0.47 +- 1.13 | -0.72 +- 0.13 | -0.72 +- 0.30 | -0.25 +- 0.38 | +0.38 | -0.34 +- 0.33 |
| A = T6+T3@20 | +0.83 +- 0.75 | -1.62 +- 0.17 | -1.21 +- 0.48 | -0.33 +- 0.34 | +0.29 | -1.79 +- 0.24 |
| A, lobules only (6) | +2.33 +- 1.03 | -1.62 +- 0.28 | -2.38 +- 0.29 | -1.04 +- 0.39 | +0.17 | -1.79 +- 0.33 |
| A, fitted only (6) | -0.67 +- 0.73 | -1.62 +- 0.23 | -0.04 +- 0.63 | +0.38 +- 0.40 | +0.42 | -1.79 +- 0.37 |
| A, sprouts (2) | +0.50 +- 1.50 | -1.12 +- 0.62 | -2.38 +- 0.62 | -1.00 +- 1.00 | -0.25 | -1.00 |
| T6@20 alone, lobules (6) | +1.42 +- 1.14 | -1.33 +- 0.29 | +0.29 +- 0.31 | +0.17 +- 0.15 | +0.46 | -2.08 +- 0.39 |
| A minus T6@20, lobules (6) | +0.92 +- 1.44 | -0.29 +- 0.16 | -2.67 +- 0.23 | -1.21 +- 0.34 | -0.29 | +0.29 +- 0.10 |
| B = T1+T6+T3@20 | -1.54 +- 0.83 | -1.81 +- 0.15 | -2.75 +- 0.43 | -2.42 +- 0.26 | -0.54 | -2.10 +- 0.26 |
| B minus A | -2.38 +- 0.31 | -0.19 +- 0.11 | -1.54 +- 0.22 | -2.08 +- 0.20 | -0.83 | -0.31 +- 0.12 |
AngioVue (his 8 pairs): A: his spokes -1.38 +- 0.26, my spokes -1.69 +- 0.45, my count T 0.50 -1.69 +- 0.52;
B: -1.62 +- 0.25, -1.62 +- 0.43, -3.12 +- 0.60.
R:
- His two paired claims hold on 12 pairs and by a second counter: A takes 1.6 +- 0.2 spokes per circle (his
  measure; 1.8 +- 0.2 by mine) and does not lower his count of vessels that stand out.
- What his counter does not show: BY AN ABSOLUTE THRESHOLD T3 DOES CHANGE THE SUPERFICIAL PICTURE, in two of
  the three designs. A minus T6 alone on lobules: -2.7 +- 0.2 bright lines per circle at T 0.50 (a tenth of
  them), -1.2 at T 0.60; sprouts the same; fitted nothing. And the spokes come from T6 alone: T3 adds -0.29
  +- 0.16 (his measure) or +0.29 +- 0.10 (mine). So "T3 by itself moves neither count" is true of his two
  counts and false of the picture.
- The taper lowers the count by either counter (B minus A: -2.4 +- 0.3 his, -1.5 to -2.1 mine). At the cut
  of 15 um, where he found "no effect", my counter finds -1.6 +- 0.25 at T 0.50.

**The deep slab** (`code/deep_paired.py`, `sheets/deep_slabs_6001.png`; my counter with the plateau of the
superficial picture of the same eye; A against T0 on the same eye):
| | T 0.50 | T 0.60 | T 0.70 |
|---|---|---|---|
| lobules (6 pairs) | 18.3 -> 20.9 (+2.6 +- 0.2) | 3.2 -> 5.1 (+2.0 +- 0.2) | 0.2 -> 1.3 (+1.1 +- 0.2) |
| sprouts (2 pairs) | 17.8 -> 21.4 (+3.6) | 3.6 -> 7.0 (+3.4) | 0.8 -> 1.9 (+1.1) |
| fitted (6 pairs) | 22.4 -> 22.5 (0.0 +- 0.7) | 5.8 -> 6.2 (+0.5 +- 0.3) | 0.7 -> 0.8 |
By his counter the deep slab of lobules has 5.7 vessels that stand out and 0.56 spokes per circle as specified
(8 eyes) and 6.8 and 1.08 under the rule (6 eyes; on the same six eyes +0.9 +- 0.7 and +0.33 +- 0.11); a real
deep slab has 2.7 and 0.51. In lobules 6001 1,980 pixels of the
deep slab get brighter by more than 40 grey (sprouts 2,097): some thirty stretches of vessel, 150 to 400 um
long, as bright as superficial arterioles (the sheet). N2 confirmed: the lines that leave the superficial slab
enter the deep one. He looked once, at the cut of 15 um, by eye ("no spokes appear there").
On PLEX (lobules 6001, one eye): my count at T 0.50 is 20.25 before and after: the preset puts the
intermediate bed in the superficial slab, so a twig that dives to it stays in the picture. What T3 does to a
picture depends on the device.

## 14:31 to 14:40 The single straight lumens (`code/synth_lumens.py`, `work/synth/a160_*`, `code/synth_tables.py`)

Synthetic networks of my own: a Voronoi bed of capillaries (6.5 um, spread 0.18 in the logarithm; 22.8 mm/mm2)
round a zone of 0.29 mm; fourteen straight vessels of 12, 15, 18, 20, 25, 30 and 40 um, each once as an artery
(capillaries within 25 um of its wall left out) and once as a vein, within 12 degrees of the radius; four
vessels of 70 um across the corners (the Triton display puts its white at the 99th percentile of the picture,
and a real picture has trunks there; the plateau then reads 232 to 249 grey, mean 242, by the judge's
finder, against 238 in the rendered eyes); the layer file of lobules 6001. Four scenes per device, 8 to 11 s each. The bed reads 0.358
+- 0.049 V and 17.3 um by his measure on Triton (real 0.379 +- 0.078, 18.8 um; lobules 0.412 +- 0.085) and has
34 / 46 / 57 / 65 crossings per circle (real 29 / 43 / 54 / 66): a little dimmer and more even than a real bed,
so the share that stands out on it is an upper bound; brightness and width do not depend on it.

His measure (brightness = least of thirds over V; apparent width), median of 32 crossings per lumen:
| Lumen (um) | Triton: brightness | width | width - lumen | AngioVue: brightness | width | width - lumen | width by Mo's method (AngioVue) - lumen |
|---|---|---|---|---|---|---|---|
| 12 | 0.57 | 19.5 | +7.5 | 0.56 | 19.6 | +7.6 | +7.7 |
| 15 | 0.65 | 19.9 | +4.9 | 0.63 | 20.9 | +5.9 | +7.2 |
| 18 | 0.71 | 21.1 | +3.1 | 0.71 | 23.2 | +5.2 | +4.2 |
| 20 | 0.77 | 22.4 | +2.4 | 0.76 | 24.9 | +4.9 | +4.7 |
| 25 | 0.84 | 26.4 | +1.4 | 0.83 | 27.4 | +2.4 | +2.1 |
| 30 | 0.91 | 29.7 | -0.3 | 0.92 | 31.5 | +1.5 | +2.1 |
| 40 | 0.97 | 39.4 | -0.6 | 0.99 | 40.2 | +0.2 | +1.9 |
Every one of them stands out on this bed (12 um: 0.94 on Triton, 0.75 on AngioVue; all others 1.00), every
one reads straight (rms 0.6 to 1.9 um) and is a spoke. Arteries and veins read alike (within 0.04 V and 1.5
um). Read directly at the known place the top is 0.04 to 0.06 V higher and the width at half height 0.4 to
1.8 um larger than his least-of-thirds reading. In the rendered eyes his own records give the same map
(`work/extra_tables.log`, E: lobules, lumen under the crossing 12 to 15 um: 0.61 V, 19.0 um; 15 to 18: 0.69,
20.2; 18 to 20: 0.76, 21.6; 20 to 23: 0.80, 22.7; 23 to 26: 0.85, 25.2; 26 to 30: 0.90, 27.8; 30 to 40: 0.94,
31.6), and the share that stands out on a bed as uneven as a real one: 0.18 below 12 um, 0.28 at 12 to 15,
0.68 at 15 to 18, 0.83 at 18 to 20, 0.95 at 20 to 23, 1.00 above.

R: the renderer widens a thin vessel and not a wide one: +7.5 um at 12 um, +2.4 at 20, nothing from 30 um
(Triton); the AngioVue preset draws 18 to 25 um 1.0 to 2.5 um wider than the Triton preset. Against what is
published: Mo 2016, AngioVue, +5.7 +- 3.2 um over lumens of 3.6 to 38.7 um (mean 14.2), "no association with
calibre" (Mo's three SDs, 6.3, 5.9 and 3.2 um, imply a slope of -0.19 um per um, my arithmetic: var(OCTA) =
var(lumen) + var(difference) + 2 cov); the renderer by Mo's own method (read in steps of 2.5 um) has -0.34 um
per um between 12 and 30 um and +2.1 um at 25 to 30 um where the line that Mo's SDs imply gives +3.6 and +2.7
and Mo's constant +5.7: within 1.7 um of the implied line, 3.6 um short of the constant. The other
comparisons of `research/imaging_verified.md` (item 15) are for wider vessels: +4.7 um near 50 um, +2.7 to
+6.1 um (Yao 2021), +17.6 um near 95 um. Real Triton and real AngioVue pictures show the same width of the
vessels that stand out (25.8 and 26.3 um, his measure); the two presets do not (22.9 and 24.1 um on the same
trees).

## 14:33 to 14:45 Part 5: where the excess lies (`code/extra_tables.py`, `code/counterfactual.py`, `work/*.log`)

**Width and brightness, real against rendered, by his measure** (crossings of 0.6 to 1.2 mm):
- All crossings by class of apparent width (under 18 / 18-20 / 20-22 / 22-24 / 24-26 / 26-30 / 30-36 / 36+):
  number per circle real Triton 13.9 / 10.3 / 8.1 / 5.3 / 3.6 / 3.5 / 1.4 / 0.8, lobules 19.1 / 14.5 / 7.9 / 4.8 /
  2.8 / 3.7 / 1.2 / 0.3; median brightness real 0.38 / 0.40 / 0.42 / 0.45 / 0.53 / 0.69 / 0.86 / 0.91, lobules
  0.40 / 0.48 / 0.57 / 0.70 / 0.82 / 0.87 / 0.92 / 0.95. A REAL PICTURE HAS AS MANY LINES OF 20 um AND MORE OF
  APPARENT WIDTH AS A RENDERED ONE (22.7 against 20.7 per circle); in the real one most of those of 20 to 26 um
  are as dim as the bed, in the rendered one they are bright.
- H: those dim wide lines of real pictures are the vessels of 15 to 20 um, which the real instrument draws wide
  and dim (the other explanation of the task). Test: are they as straight as vessels? R: no. Real Triton, lines
  that do not stand out and look 22 to 24 um wide (3.6 per circle) and 24 um and wider (2.6): length over chord
  1.157 and 1.177, 10.5 and 11.4 um rms from a line, 6 % and 4 % straight; the bed itself (under 20 um): 1.181,
  11.9 um, 4 %; the vessels that stand out: 1.03, 5.3 um, 52 %. PLEX and AngioVue the same. The dim wide lines
  are bed. And the real bed holds no hidden straight lines: 4 % of its crossings are straight, where the
  rendered bed, which does hold the twigs below 15 um, has 14 % (lobules). His own test H says a thin straight
  line at one bed SD above the bed is followed as straight in 0.31 of the cases and at two SDs in 0.62, so a
  real picture can hide at most 1 to 4 straight vessels per circle among its crossings; the rendered pictures
  have about 8 straight lines per circle on drawn vessels below 20 um.
- Vessels that stand out, brightness by class of apparent width (20-22 / 22-24 / 24-26 / 26-28 / 28-30 / 30-36 /
  36+): real Triton 0.68 / 0.71 / 0.76 / 0.77 / 0.83 / 0.86 / 0.92, lobules 0.71 / 0.76 / 0.82 / 0.85 / 0.89 / 0.92
  / 0.95: the rendered ones 0.03 to 0.08 V brighter at the same width. Real AngioVue 0.78 / 0.81 / 0.85 / 0.87 /
  0.89 / 0.93 / 0.96, rendered AngioVue 0.66 / 0.72 / 0.78 / 0.84 / 0.87 / 0.90 / 0.98: the rendered ones 0.02 to
  0.12 V DIMMER. No error of one sign on both devices: the brightness of a vessel of a given apparent width is
  right to about +- 0.07 V.

**Counterfactuals on his records of the 16 pictures as specified** (his threshold code run again;
`work/counterfactual.log`). As rendered: lobules 16.34 stand out and 8.12 spokes per circle, fitted 20.94 and
8.25; real 10.21 and 2.45.
| What is changed | lobules: stand out | spokes | fitted: stand out | spokes |
|---|---|---|---|---|
| instrument: drawn vessels 0.07 V dimmer | 14.03 (-38 % of the excess) | 8.12 | 15.66 (-49 %) | 8.25 |
| instrument: drawn vessels 0.07 V brighter | 22.47 (+100 %) | 8.12 | 25.97 (+47 %) | 8.25 |
| instrument: drawn vessels of 18 um and more 2.5 um wider | 16.94 (+10 %) | 8.12 | 21.09 | 8.25 |
| instrument: rows shifted by a random 0.21 px (16 pictures: 18.64 and 8.19 before) | 16.75 (-1.9) | 7.83 (-0.36) | | |
| trees: no drawn vessel below 15 um crosses | 15.44 (-15 %) | 5.78 (-41 %) | 15.09 (-54 %) | 5.44 (-48 %) |
| trees: none below 18 um | 11.84 (-73 %) | 4.50 (-64 %) | 11.31 (-90 %) | 4.22 (-70 %) |
| trees: none below 20 um | 10.03 (-103 %) | 3.81 (-76 %) | 9.38 (-108 %) | 3.53 (-81 %) |
R:
- A picture of the bed and of the drawn vessels of 20 um and more alone has the real number of vessels that
  stand out (10.0 and 9.4 against 10.2) and 1.5 times the real spokes (3.8 and 3.5 against 2.45). The whole
  excess of the count and three quarters to four fifths of the excess of spokes sit on drawn vessels below
  20 um; the rest of the spokes on those of 20 um and more.
- His count of vessels that stand out is sensitive to the instrument: 0.07 V on the brightness of drawn
  vessels, which is what the real pictures leave open, moves it by 38 to 49 % of the excess one way and 47 to
  100 % the other; a row jitter of 0.21 px (the excess that rater 1 measured across the rows of the real tiles),
  which the renders do not have, takes another 1.9 per circle. The spoke count is not: nothing of the
  instrument that I could vary moves it by more than 0.4 per circle (6 % of its excess).
- The jitter does not make a vessel less straight by his measure (share straight 0.61, 0.62, 0.61 at 0, 0.21
  and 0.42 px): that real vessels are wavier than the rows of 20 um and more is not the scan.

**Wide vessels at the zone** (`work/extra_tables.log`, F): vessels that stand out and look 26 um or wider on the
0.45 mm circle: real Triton 0.47 per picture (in 36 % of the pictures), lobules 1.12 (50 %), fitted 1.38 (50 %);
30 um or wider: 0.14 (8 %), 0.25, 0.50. On 0.60 mm: 1.19 (64 %) against 1.62 and 1.25 (88 %). The node tables hold
0.8 rows of 25 um and more on 0.45 mm per eye, all venous. Both raters put this first; section F does not
have it.

## 14:40 Part 3: the rule on networks, my own checks (`code/net_checks.py`, `code/depth_checks.py`, `code/two_fields.py`, `code/t3_reach.py`)

Lobules 6003, fitted 6002, sprouts 6001 (he: lobules and fitted 6001). Every drawn piece lies on its row of the
node table to 4e-16 mm by my own search.

**Flow, with other boundary conditions than his**: every node of a drawn piece of 20 um or more held at the
pressure of its tree (node table solved from 62 and 18 mmHg with the nominal flows), nothing else given;
3,925 to 4,734 held nodes; `hemo.py`, haematocrit 0.42 and 0.36. A against as delivered:
| | blood from the held arteries | capillary flow of bed 1 / 2 / 3 | SD over mean of speed, bed 1 | slow share, bed 1 | least and largest tile of 0.5 mm, beds 1 to 3 |
|---|---|---|---|---|---|
| lobules 6003 | x 0.987 | x 0.994 / 0.990 / 0.989 | 1.334 -> 1.331 | 0.147 -> 0.147 | 0.94 to 1.07 |
| fitted 6002 | x 0.986 | x 1.000 / 0.989 / 0.985 | 1.159 -> 1.156 | 0.106 -> 0.106 | 0.93 to 1.01 |
| sprouts 6001 | x 0.992 | x 0.997 / 1.005 / 1.015 | 1.433 -> 1.425 | 0.154 -> 0.153 | 0.95 to 1.09 |
T6@20 alone, lobules 6003: x 0.985. B = with the taper: x 0.838 (lobules 6003), x 0.824 (fitted 6002).
R: the bed is fed as before under A (his 0.99; mine 0.986 to 0.992), on a third design too, and the taper
costs a sixth of the flow at held pressures (his 0.83 and 0.79). Both claims hold.

**Same tissue in two fields** (eye 6001, 3 mm in 6 mm, the only eye with a 6 mm field; my own comparison:
both ends to 1 nm in x, y and depth, lumen to 1e-12 mm, kind, bed, role name): as delivered, T0, T6@20 and
T6+T3@20, in the field proper and also in squares of 2.6 and 3.4 mm: lobules, fitted and sprouts each 6,458
drawn pieces, 0 missing and 0 different, both ways; other pieces as delivered (lobules 39 and 36 of its own,
fitted and sprouts 0). T3 decides the same for all 154 twigs that have a piece in the field proper (pattern of
units, "something superficial hangs on it", dive) in all three designs. How near it is to failing
(`code/t3_reach.py`, eyes 6001 to 6008): of 1,152 twigs below 20 um with a row in the field proper every one of
the 1,301 tips has its unit listed in the 3 mm description (units are listed to 2.4 to 2.9 mm); the farthest tip
lies 1.862 mm from the centre, 38 um inside the built margin of lobules and sprouts (1.9 mm). His claim holds
on what can be checked; his caveat for T3 is real and is met here with 38 um to spare.

**What the rule does to the pieces** (N4 and more):
| | lobules 6003 | fitted 6002 | sprouts 6001 |
|---|---|---|---|
| length of the treated pieces | x 1.051 (largest x 11.0) | x 1.030 (x 2.6) | x 1.046 (x 7.4) |
| treated pieces turned in the plane by more than 45 / 90 degrees | 14 / 2 | 8 / 1 | 15 / 5 |
| turns of more than 45 degrees between two consecutive treated pieces, before -> after | 39 -> 62 | 46 -> 58 | 42 -> 63 |
| other pieces (capillaries, ties) that hang on a moved node and more than doubled in length | 32 | 136 | 43 |
| pieces shorter than 1 um that are not drawn, before -> after | 32 -> 32 | 68 -> 71 | 88 -> 102 |
N4 confirmed and small: a dozen to two dozen new kinks of more than 45 degrees per field where a side branch
leaves inside a twig, 1 to 5 pieces turned round. Below the pixel of every device; in the network and its exact
labels they are there.

**Targets** (label cut 15 um; before -> after A):
| | lobules 6003 | fitted 6002 | sprouts 6001 |
|---|---|---|---|
| kept length in the superficial bed, mm/mm2 (spec 4.2; ROSE-O 4.4) | 4.09 -> 3.89 | 3.95 -> 3.96 | 4.18 -> 3.78 |
| kept arterioles + venules across 1.2 mm, superficial | 15 + 14 -> 16 + 13 | 14 + 16 -> 14 + 16 | 15 + 13 -> 14 + 11 |
| twigs below 15 um where they leave a kept vessel, per mm2, arterial / venous (node table) | 6.4 / 7.8 same | 7.1 / 7.3 same | 7.9 / 7.8 same |
| of them still in the superficial bed themselves | 5.8 / 6.0 | 7.0 / 6.8 | 6.7 / 6.0 |
| artery-vein crossings among kept vessels of the superficial bed (G1: 10 to 28) | 20 -> 21 | 21 -> 19 | 11 -> 10 |
| artery-vein crossings among ALL drawn vessels in the field | 70 -> 85 | 68 -> 71 | 72 -> 84 |
| of them with lumens that overlap in depth (G4: target 0, tolerance 0) | 0 -> 3 | 0 -> 2 | 0 -> 6 |
| drawn length whose centre lies below the IPL/INL border | 0 -> 8.3 % | 0 -> 1.6 % | 0 -> 13.0 % |
| of it labelled arteriole or venule (15 um and more), mm per field | 1.5 | 0.16 | 3.2 |
| drawn length whose lower wall lies below z_inl_opl (H2: target 0; rule 5 of 3.4: 6 um above it) | 0 -> 0.56 mm | 0 | 0 |
With T6@20 alone: no drawn piece leaves its layer; crossings among all drawn vessels 70 -> 85 (lobules 6003),
72 -> 84 (6001), of them with overlapping lumens 0 -> 3; kept length 4.09 -> 4.13.
R: the four numbers of the table of section 4 stay inside their tolerances, as he says. What he does not say:
(1) T3 contradicts section 3.4 of the specification, which puts every drawn vessel at the top of the ganglion
cell layer or in the nerve fibre layer and keeps its lower wall 6 um above z_inl_opl: under A 8 to 13 % of the
drawn length of lobules and sprouts lies in the inner nuclear layer, 1.5 to 3.2 mm of it labelled arteriole or
venule, and where a twig is sent to the deep bed its wall lies below z_inl_opl (target H2). Section 4 is not
the only section that would have to change. (2) The wave makes 12 to 15 new artery-vein crossings among drawn
vessels per field (a fifth more), 2 to 6 of them with lumens that run through each other (target G4, 0 with
tolerance 0; my criterion: the two pieces that cross are nearer in depth than the sum of their radii; his
count was 0.75 -> 1.25 to 1.5 per eye by his). His advice to apply the rule before crossings are separated and
capillaries laid is the right cure; applied to finished networks, as it would be for round 2, the faults are
made, and unequally: 136 stretched pieces in fitted against 32 and 43.

## 14:46 The panel once more: the eyes of the three groups (`code/panel_eyes.py`, `code/panel_adjust.py`)

Node tables of the 24 simulated tiles (his kept ones). Rows of 20 um and more (lumen as it is) that cross the
circles of 0.45 and 0.60 mm, per eye: T0 3.75, rule A 3.13, rule B 2.13 (on 0.45 mm alone 0.88, 0.50, 0.25). The
mean "vessels" score of a tile falls with that number (r = -0.52; -0.16 +- 0.07 per row). With it in the model
rule B minus T0 on "vessels" is +0.49 +- 0.34 (without: +0.75), rule A minus T0 -0.16 +- 0.32; p_real is not
touched (+2.45 +- 1.30). R: a third of the only difference the panel showed is the eyes that fell into group
B, not the taper: a difference between the groups that he did not report (he reported the bright fitted eyes).
The counters on the tiles (not paired): his spokes T0 7.5 +- 0.5, A 5.6 +- 0.4, B 6.0 +- 0.3, real 2.6; my
spokes 6.1, 4.8, 5.0, real 1.6; my count at T 0.60: 15.0, 14.8, 13.5, real 8.7. His table of the tiles holds.

## 14:53 The count on the networks themselves (`code/network_circles.py`, `work/network_circles.log`)

Drawn pieces of the three-dimensional networks (eyes 6001 to 6008, 3 mm fields) that cross a circle, in the
beds that Triton and AngioVue put in the superficial slab (0 and 1), on 0.6 / 0.8 / 1.0 / 1.2 mm. As delivered,
every design: 15.4 / 31.5 / 37.5 / 48.0 (the rows of the node table), of 15 um and more 4.5 / 11.6 / 21.0 /
25.4. T6@20: 14.9 / 31.8 / 37.8 / 48.5. T6+T3@20: lobules 11.9 / 26.4 / 33.8 / 42.8 with 3.0 / 5.4 / 4.0 / 5.8 in
the deeper beds (0.8 / 1.5 / 1.8 / 1.4 of them 15 um and more); sprouts the same to 0.4; fitted 14.9 / 31.5 /
37.5 / 48.2 with 0.0 to 0.2 below. R: the rule takes 11 to 23 % of the drawn crossings out of the superficial
slab in two designs and none in the third.

## 14:55 Checks before closing

- The key against the tiles: 32 PNG files, every size as the key says; `manifest.json` holds names only.
- The fundus scorecard of the repository (`docs/validation.md`) has no count on a circle about the fovea; it
  has the distance from the fovea to the nearest labelled vessel (0.1045 disc-fovea distances in the HRF
  labels, 0.1073 in the model) and to the nearest one wider than 40 um (0.23 against 0.25), which the model
  meets, and wider than 60 um (0.35 against 0.48). So the fundus validation says the nearest drawn vessel
  lies where a real one does; it says nothing on how many vessels of 15 to 25 um reach towards the fovea.
- Nothing under `OCTA/twigs/` outside `verify/` was written (checked by file times), nor in the folders my
  scripts import from. `twigs.apply` was always given the node table, so his cache of eyes was not touched.
  His `test_spokes.py` was not run because it writes into his `work/`.
- Not done: his solve with given inflows was not repeated (mine holds pressures); PLEX has one rendered eye and
  sprouts two; the counterfactuals of the instrument are changes of his records of crossings, not renders,
  except the row jitter.

## 14:58 Closing: `verify_answer.md` is written

Verdict: no rule before the round 2 panels. T3 fails (nothing gained by his own counts; against section 3.4
and H2; bright vessels in the deep slab; two of three designs, two of three devices). T6@20 alone is what
survives, if a rule is wanted at all. The diagnosis of his section F holds in its main line (the trees), with
three corrections: "9 pairs on the circle" is not a measurement; the calibre is not shown to be the trees'
(the instrument does not widen vessels from 25 um up, and its Triton preset is 1.0 to 2.5 um thinner than its
AngioVue preset); the count of vessels that stand out is a count against the bed and half of its excess is
within the uncertainty of the instrument's brightness, where the spokes are not. Added: a wide vessel at the
rim of the zone, which both raters put first.
