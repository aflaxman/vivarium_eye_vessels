# Verification of the grader model (stage 3 of 3): running log

All times UTC, by `date -u +%H:%M`. 4 December 2026.

## 00:13 start
- No NOTE_FROM_THE_COORDINATOR_* file in octa/grader/ (looked at 00:13).
- Machine: load 7.5 on four processors. The colleague's training queue is running
  (pid 32148; training g1old_units_dvc seed 1 on rose1_dvc since 00:10). Other sessions run
  networks of their own. So: I load no PyTorch beside a training. Plan for the scoring of
  networks: read the weights without PyTorch and run the network in numpy, if the
  architecture allows it in the time.
- Plan, in the order of the task: (1) leaks: code that lists files, logs, file times;
  (2) rules on five real training pictures with code of my own; planted cases;
  (3) three sets, four pictures each, label made again; statistics against the real
  training part; (4) two networks scored again from their weights; the verdicts against
  spread, threshold, validation part, filter; (5) what a network gets wrong.

## 00:13 to 00:20 Reading; a network in numpy; two networks scored again
- Read: harness (datasets.py, train.py, models.py, metrics.py, evaluate_simulated.py, protocol section 6), rules_answer.md sections 1 to 6,
  the colleague's fit_rules.py, freeze.py, rules.py, grader.py (front end), make_sets.py, gpaths.py; the log entries 19:55 and 20:45 to 21:35.
  Found in passing: octa/eval/NOTE_FROM_THE_COORDINATOR_2329.md (a sheet of three ROSE-1 TEST images of 2 December exists; moved, not opened).
- Q: do the records of the trainings hold what the saved weights give? `code/vlib.py` reads a weights file without PyTorch (zip + pickle
  with a closed list of classes) and runs the small U-Net in numpy; scores are mine (Dice; cl-F1 at 3 px with a circle).
  `code/rescore.py` -> out/rescore__*.json.
  R: g1_units_svc on rose1_svc, seed 0: record 0.6812, mine 0.6812; largest difference on a picture 0.00002. At the graders' fraction
  0.687 (theirs 0.687), validation part 0.658 at the record's threshold and 0.665 at the graders' fraction (theirs 0.658, 0.665).
  g1_units_dvc on rose1_dvc, seed 0: record cl-F1 0.6686, mine 0.6686 (difference 0.00000); at the graders' fraction 0.681 (theirs 0.681);
  validation part 0.582 / 0.596 (theirs 0.582 / 0.596). Reading: the two records and the two re-readings stand. No PyTorch was loaded.

## 00:20 to 00:25 The rules on real training pictures, by code of my own (`code/myrules.py`, `code/rules_on_real.py`)
- Giarratano `all` (grey >= 64), 21 training regions: found 0.910, right 0.845, Dice 0.875, marked 0.468 (graders 0.434); validation
  regions 22 to 30: 0.909 / 0.825 / 0.864, marked 0.406 (0.371). Exactly the stated numbers. Dice by cut on the training regions: 0.8722 at
  60, 0.8735 at 62, 0.8751 at 64, 0.8722 at 66, 0.8674 at 70: 64 is also the best cut by Dice. A cut at one quantile for all regions 0.843, at one z
  (grey in SDs of the region) at best 0.859 (z -0.1): the absolute cut is 1.6 points better than the best relative one. Stands.
- ROSE-1 thick, 25 training pictures. FIRST READING of the text (a branching = a centre-line pixel with three or more of its eight
  neighbours set; `myrules_first_reading.py`): found 0.572, right 0.765, Dice 0.653, marked 0.116 (graders 0.157). The stated numbers do
  NOT come out. Diagnosis (`diag_front.py`, their front end beside mine on pictures 01 to 03): my centre lines were 16,500 px where theirs
  are 21,200; the judge's path tracer joins diagonal neighbours only where no pixel joins them round the corner, so a staircase is a path;
  mine cut staircases into single pixels and lost them. SECOND READING (that rule of joining written again by me): found 0.709, right 0.702,
  Dice 0.704, marked 0.157 (0.157); thick or thin Dice 0.663, marked 0.199 (0.198). The stated numbers (0.709, 0.702, 0.704, 0.157; 0.664)
  come out to the third digit. Thin: found 0.799, right 0.761, cl-F1 at 3 px 0.843, lines 1.06 of the graders' (stated 0.852, 0.813, 0.881,
  0.98): near; my "within 2 px" is a circle and my across-direction is the Hessian's everywhere.
  Reading: the numbers stand, but the text of the rule does not carry them: what a branching is decides a quarter of the thick label.
- OCTA-500 large (large2, picture form) on five training eyes (10301, 10329, 10357, 10385, 10413), my candidates and my width at half
  height: Dice 0.665 (0.660 without the mirrored border), found 0.600, right 0.751, marked 0.054 (graders 0.068), skeleton 2.15 mm/mm2,
  stroke 2.54 px. The colleague's code on the same five eyes (`diag_large.py`): Dice 0.771, found 0.703, right 0.856, marked 0.055,
  skeleton 1.88, stroke 2.98. So his stated 0.770 is what his code gives; my reading of the same sentence marks the same amount and agrees
  with his mask at Dice 0.655 only. Reading: Z_STAR 1.61 and the margin 0.51 px are numbers of the graders AND of the set maker's measuring
  code (apparent.py: which centre lines, which grey, which width); the sentence in the answer is not the rule.
- The deep rule was not written again: the text names the judge's zone rule only.

## 00:26 to 00:28 Planted cases of my own (`code/planted.py`, and the same pictures given to the colleague's code: `code/planted_theirs.py`)
- all (grey >= 64), one line 3 px wide at half height and 8.75 noise SDs high: ground 30 / height 70 / noise 8: axis 1.00, width 3.06 px,
  ground 0. The same scene 26 grey levels brighter: width 7.44 px and 15.2 % of the empty ground marked. A line 9 noise SDs high in a dim
  picture (ground 10): 2.9 % of its axis. The first scene at 0.6 of its gain: 17 % of the axis; at 1.5: width 5.61 px, ground 5.5 %.
  Reading: the rule gives back the planted line only at the grey scale it was fitted at. (Their code: the same numbers.)
- thick: lines 2 / 3 / 5 / 8 px wide at half height, all bright. Their code returns strokes of 3.44 / 4.96 / 5.81 / 8.48 px (lines 120
  high, noise 10), 3.70 / 4.89 / 6.94 / 10.66 (60 high), 3.69 / 4.94 / 7.00 / 10.81 (150 high on a busy ground); mine the same to 0.02 px
  for the first three. Nothing on the ground. Reading: the choice comes back; the stroke does not: it is the width at a grey level of the
  picture (mean + 0.2 SD; here 13 to 14 % of the line's height), 1.4 to 2.9 px more than the width at half height. Their own planted test
  held the stroke against "the width at the rule's level", which cannot fail.
- thin: a line with a step of 2.3 SD is traced whole (1.00), 1.0 SD in 41 to 43 % of its length (dashes), 0.65 SD not; 0 to 0.5 line pixels
  per 1,000 px of empty ground. Comes back, but for the dashes at the cut.
- large2 by their code: 3 / 5 / 8 px lines get 3.0 / 5.0 / 7.0 px (asked 2.49 / 4.49 / 7.49; my lines lie on pixel rows, so odd widths), a
  2 px line 1.0: within half a pixel. Comes back. My own reading draws 2.95 / 6.14 / 8.99: my width of wide lines is poor (two centre lines).

## 00:28 to 00:31 The sets (`code/sets_check.py` -> out/sets_recompute.json, sets_statistics.json, grey_scale.json)
- Labels made again from picture and truth by my code, four pictures (e6301_a0, e6306_a1 mirrored, e6313_a2, e6324_a3) of three sets
  (g1_units_svc, g1_sprouts_svc, g1s_units_svc with the variant's numbers). 12 of 12 pictures are the source file byte for byte.
  all: 0 pixels differ in 12 of 12 (37,000 to 49,500 marked each); no file pixel below the cut, none further than 2 px from the truth; the
  truth took 0 to 4 pixels; the truth of ANOTHER eye would have taken 2,900 to 4,900, so pictures and truths are registered.
  thick: Dice of mine with the file 0.996 to 0.999, marked fraction equal to the fourth digit. thin: 0.986 to 0.996 of the file's line pixels
  within a pixel of mine, 0.970 to 0.984 of mine within a pixel of the file's; no line pixel of a file off the truth.
  Reading: the files hold the rules as written; the truth only removes, and removes next to nothing (a true centre line or lumen lies within
  1 px of 77 to 89 % of all pixels, within 2 px of 85 to 94 %).
- Statistics of 96 pictures a set against the real training parts, my measures (line = share of pixels; stroke = area over skeleton):
  real: all 0.434; thick 0.157, thick or thin 0.198, lines 0.0825 (off thick 0.0415), stroke 2.97 px; deep lines 0.00936, grown 0.0361;
  large (140 eyes) 0.0657, skeleton 2.44 mm/mm2, stroke 2.73 px.
  g1_units_svc: all 0.448, thick 0.190, union 0.250, lines 0.115 (1.40 x real), off thick 0.060 (1.45 x), stroke 3.27 px (+0.30).
  g1_sprouts_svc: 0.513, 0.171, 0.241, 0.117 (1.42 x), 0.070 (1.68 x), stroke 3.20. g1s_units_svc: 0.416, 0.150, 0.189, 0.077 (0.93 x), stroke 3.65.
  label before (r2_units_all_svc): 0.469, 0.251, 0.314, 0.150 (1.82 x). g1_units_dvc: lines 0.0116 (1.24 x), grown 0.043; sprouts 0.0135 (1.44 x),
  0.050; before 0.0236 (2.5 x), 0.067. g1_units_inner: 0.0607, skeleton 1.79 (0.73 x), stroke 3.44 (+0.71 px). g1lumen_units_inner: 0.0818
  (1.24 x the graders' fraction), skeleton 2.79 (1.14 x), stroke 2.97 (+0.24 px); r2_units_loss_inner_large2 holds the same label.
  Reading: every stated amount holds (my ratios agree with theirs; the absolute lengths differ by the measure).
- Grey scale: Giarratano training regions mean 70.0, SD 49.5, median 59, 95th percentile 170, share of 64 or more 0.468 (SD between regions
  0.093). g1_units_svc pictures: 64.9, 54.4, 52, 171, share 0.448 (SD between pictures 0.017; between regions of 91 px 0.028).
  g1_sprouts_svc: 70.2, 51.6, 65, 169, 0.513. ROSE-1 superficial training pictures: 58.8, 48.7, 45, 163, 0.359.
  Reading: the present renderer's grey scale is near Giarratano's, so the absolute cut marks a like amount; the real regions differ three
  times as much from one to the next as the rendered ones.

## 00:31 to 00:39 Leaks, by the code that lists files, the logs and the file times; a batch of re-scorings started
- Order of events (file times; work/chain2.log, chain3.log): fits 20:15 (all), 20:38 (superficial), 20:43:08 (deep); rules.json written
  20:43:16; rules.py last changed 20:37, grader.py 20:32; main sets and the variants s and l written 20:45:20 to 21:14:57; training part
  read 21:15:40; validation part read 21:15:56 to 21:16:32 (once; the command refuses a second run); large2 on training eyes 21:19:04, on
  validation eyes 21:19:48; line ends and offsets (training part: `mg.load_train`) 21:20; wander sets 21:23 to 21:33 (three times, the last
  21:32:37); lumen sets 21:48; meta.json of every set written again 21:36:44 (two sentences; labels untouched: label files of
  g1_units_svc are of 20:45 to 20:51). First training of stage 2: 3 December 22:56 or later. So no label file changed after a training.
- Every loader in octa/grader/code names "train" (explore, look, try, measure, fit, sheets, border reading) but fit_rules.py read/large,
  which takes "train" or "val" and asserts it; nothing builds a path of a test part. Stage 2 lists identifiers 1 to 30, 01 to 30 of the
  train folder and 10301 to 10450 only (tlib.py, read_labels.py); every job of its queue carries --dev; octa/eval/runs/ holds 0 records
  with a tag g1*.
- What the rules read: rules.py and grader.py take the picture; the truth enters make_sets.py only as visible_<slab> (centre lines) and
  calibre_<slab> > 0 (a lumen is there, not how wide), and only in `& keep` or `& near_truth`. No noise-free signal, kind, depth or
  declared zone outline is read by any rule (grep: zone_outline, noise_free, radius_um, kind, depth_um appear in what_rules_mark.py and
  make_lumen_sets.py only, which make a table and the two comparison sets).
- Image-like files: under octa/grader/ outside sets/ there are 5 sheets, 1 look (Giarratano), 2 charts, and 19 histogram files
  runs/out/rescore/hist__*.npz (per picture a histogram of the network's probabilities in 2,002 bins, for all pixels and for label
  pixels; ROSE pictures among them: counts, no pixel array). octa/restricted/grader/ holds the four PNG files named in the answer.
- `code/rescore.py` for every pair of networks (out/rescore_a.log): 14 further records read again from their weights so far, all equal
  to mine (largest difference on a picture 0.0024, deep test at a threshold of 0.95).

## 00:39 to 00:46 The verdicts of the capillary-level tests held against spread, threshold and validation part (`code/verdicts.py`)
All from my own re-scoring of the saved weights (27 networks so far; every record agrees with mine). Second trainings that came in after
stage 2 was written are in (g1_units_svc on both tests, g1old_units_dvc, g1_sprouts_dvc, g1old_sprouts_dvc). Points of Dice or cl-F1.
- ROSE-1 superficial, new minus old label on the same pictures. Units (two trainings each side): own thresholds +0.93 (pairings +0.78 to
  +1.08; two trainings lie 0.19 and 0.11 apart), validation part +0.83. At the graders' fraction -1.13 (validation -1.24); threshold fitted
  on the real training part and read on the validation part -1.27; each at its best threshold of the grid -1.23; new at its own threshold
  minus old at its best threshold -1.82. Picture by picture at the graders' fraction the new label is higher in 0 of 30 pictures.
  Sprouts: +0.75 / -1.99 (validation -2.22) / -2.22 / -2.00 / -3.18; 1 of 30 pictures.
  Reading: the verdict stands and is stronger than written: once the threshold is set by anything real, the OLD label is 1.1 to 2.2 points
  ahead, on every picture. The old label with its threshold moved (0.45 to 0.85) gives 0.701 and 0.706; the new label gives 0.688 at best.
- Giarratano. Units: own +0.95 (validation +0.66); graders' fraction +0.50 (validation +0.01); fitted on training, read on validation
  +0.05; best of grid +0.69. Sprouts: +2.71 (+3.19); +1.70 (+1.74); +1.57; +1.84; higher in 26 of 30 pictures. Stands as written.
- ROSE-1 deep, two trainings on each side now. Units: own +9.70 (pairings +5.3 to +14.1; two trainings lie 6.6 and 2.2 apart);
  graders' fraction +1.42 (-1.5 to +4.3); best of an extended grid (to 0.998) +0.56. Sprouts: own +1.44 (pairings -2.0 to +4.9, the
  two trainings lie 2.6 and 4.2 apart); graders' fraction -4.29 (-5.1 to -3.5); best of grid -0.76; new at its own threshold minus old at
  its best -3.4. The old label's networks want thresholds of 0.995 to 0.998 and the harness's grid ends at 0.95.
  Reading: "the row is up in every pairing" no longer holds (sprouts: old seed 1 0.709 above new seed 0 0.689). With the threshold free the
  two labels are level within what two trainings differ by; the gain of the row for units is the end of the harness's grid.
- Units against sprouts under one rule: ROSE-1 superficial +0.78 (own) and +0.26 (graders' fraction), in 29 and 26 of 30 pictures;
  Giarratano -0.40 and -0.56; deep -0.1 with pairings of -4.7 to +4.5. Small, not nothing on the mask tests.

## 00:46 to 00:53 OCTA-500 scored again (7 networks, 150 eyes each; out/rescore_b.log), the large-vessel verdict, the filter
- Records and mine: g1_units_inner 0.8390 / 0.8390, g1lumen_units_inner 0.8778 / 0.8778, r2_units_all_inner 0.8057 / 0.8057,
  r2_units_loss_inner_large2 0.8620 / 0.8620, and the three sprouts networks; largest difference on a picture 0.00013. In all, 34 networks
  were read again from their weights without PyTorch and every record came out.
- Lumen form minus the pilot's label, same pictures (units; sprouts in brackets): own +7.20 (+6.89), validation part +6.89 (+6.81);
  graders' fraction +4.12 (+4.25), validation +4.11 (+4.44); threshold fitted on training eyes, read on validation eyes +4.11 (+4.30);
  higher in 150 of 150 eyes. Picture form minus the pilot's label: own +3.33 (+3.31), validation +2.81 (+2.85); graders' fraction +0.12
  (+0.59), validation +0.03 (+0.55); best of grid +0.37 (+0.80); higher in 78 (98) of 150 eyes. Lumen minus picture form: +3.88 (+3.58)
  own, +4.00 (+3.66) at the graders' fraction, 150 of 150 eyes. Form "all" minus form "loss" under the same lumen label: +1.58 own, +0.94
  at the graders' fraction, 149 of 150 eyes. Reading: the large-vessel verdict stands in every reading; the gain of the picture form is
  the operating point (the pilot's network wants a threshold of 0.05, the low end of the grid).
- The filter. Its parameters, cut and least size were searched jointly on real training pictures WITH their labels (Giarratano 21, ROSE-1
  superficial 25, deep 10, OCTA-500 30; the records say so), so its number on the validation part is held out and its number on the whole
  development part is not. Validation part: Giarratano filter 0.848, new sets 0.842 to 0.843 at their own threshold and 0.841 to 0.845 with
  the threshold fitted on the training regions; ROSE-1 superficial 0.719 against 0.651 to 0.660 (own) and 0.665 to 0.667 (fitted; old
  labels 0.678 to 0.688); deep 0.353 / 0.366 against 0.58 to 0.66; OCTA-500 0.802 against 0.833 (picture form) and 0.874 (lumen form).
  Reading: stage 2 gives both numbers and calls the development one optimistic; that is right. The filter had real labels and the networks
  none; giving the networks one real number too (the threshold) does not change any ordering.

## 01:01 restart (the machine was restarted at 00:58; the session that wrote everything above was cut)
- NOTE_FROM_THE_COORDINATOR_0101.md read (in octa/grader/ and in verify/): nothing on disk was lost; do not do again what is written down;
  do not trust a file written while the machine went down; the training queue was cut in its 26th training and started again at 00:59
  (25 of 30 records; the five of block C follow until about 01:20); say which records the reading had.
- Taken over: the log above to 00:53 and the files it names. Written after the last entry and NOT in the log: out/errors__*.json and
  out/errors.log (00:53 to 00:54, task 5), out/label_planted.json (00:52), code/net_vs_rule.py (00:56, never run: no output file).
- Plan for what is left: (a) load every file of out/ that was written from 00:50 on; (b) log label_planted and the errors; (c) read again
  from their weights the networks that came in after the last batch (seed 1 of four OCTA-500 sets and of g1_sprouts_svc, the variants of
  block C as they arrive), without PyTorch as before, one at a time at nice 15; (d) run net_vs_rule.py; (e) write verify_answer.md.

## 01:02 to 01:06 What was written before the cut and not logged: loaded, read, logged
- All 50 JSON files of out/ load (none is cut short). out/errors.log has seven complete lines, one per network.
- `code/label_planted.py` (run 00:52; marks made of the real TRAINING labels themselves): ROSE-1 superficial: thick alone against the
  label that the harness scores 0.884 (stage 2: 0.884); thick and every line one pixel beside its place 0.844 (stage 2: 0.855, another
  direction of the shift); thick grown by a pixel on every side, lines exact, 0.749; grown on one side 0.922; shrunk by a pixel 0.680;
  the lines alone 0.581; thick is 0.795 of the label. OCTA-500 (every fourth training eye): a pixel wider on one side 0.877 (stage 2:
  0.872 on 28 eyes), on every side 0.667, moved by a pixel 0.718. Giarratano: moved by a pixel 0.716 (stage 2: 0.716).
  Reading: stage 2's planted numbers come out. Its sentence "no capillary label can raise it" is too short: lines exactly in place
  would raise Dice from 0.884 to 1.0; what holds is that a line one pixel beside costs 4 points and hand-drawn lines lie 0.85 px beside.
- `code/errors.py` (run 00:53 to 00:54; task 5; seven networks; development part; out/errors__*.json). At the record's threshold:
  ROSE-1 superficial, g1_units_svc s0 (in brackets the old label's network r2_units_all_svc s0): 27.8 % (22.3 %) of the label has no
  mark; of the label below the mean grey of its picture (16 % of the label) 97.8 % (84.3 %); at z 0 to 0.5: 58 % (45 %); 0.5 to 1:
  20 % (14 %); 1 to 1.5: 6 % (3 %); above 2: 0.1 %. By stroke: 41 % (33 %) of the label in strokes 1 to 2 px wide (55 % of the
  label), 12 % (9 %) of 3 to 4 px, 6 % (6 %) of 5 px and more. Centre line of the label with no mark within 2 px: 9.4 % (8.5 %),
  all of it in strokes of 1 to 2 px (12.5 %; wider: 0.0 %). thick missed 16.7 % (11.8 %); hand-drawn lines off thick with no mark
  within a pixel 30.4 % (27.0 %): 83 % at z 0 to 0.5, 45 % at 0.5 to 1, 17 % at 1 to 1.5, 5 % at 1.5 to 2.
  Marks off the label 35.5 % (40.5 %) of all marks: 18.1 % within a pixel of the label, 5.8 % at 1 to 2 px, 11.6 % (13.0 %) further.
  By the brightness of the mark: off the label 52 % at z 0.5 to 1, 42 % at 1 to 1.5, 28 % at 1.5 to 2, 10 % above 2. In the frame of
  32 px at the border 39.0 % of the marks are off the label, inside 33.2 % (old: 43.3 / 38.8); the graders mark 0.181 of the frame
  and 0.206 inside, the network 0.226 and 0.217 (stage 2's numbers: the same).
  Giarratano, g1_units_svc s0: 9.8 % of the label without a mark, 57.5 % of the label below the mean grey (16 % of the label), 3 % at
  z 0 to 0.5, nothing above; strokes of 1 to 2 px 11 %, 3 to 4 px 4 %; centre line with no mark within 2 px 0.5 %. Marks off the
  label 16.4 %: 13.8 % within a pixel, 1.1 % further than 2 px; 47 % of the marks below the mean grey are off, 26 % at z 0 to 0.5.
  OCTA-500 (every third eye), picture form g1_units_inner s0 (in brackets the lumen form): 18.1 % (13.5 %) of the label without a
  mark; centre line with no mark within 2 px 21.0 % (12.7 %): of strokes 1 to 2 px wide 29.5 % (17.8 %), of wider ones 0.3 % (0.1 %);
  by brightness of the vessel 74 % (47 %) at z 1.5 to 2 and 15 % (8.5 %) above 2. Marks off the label 13.7 % (10.8 %), nearly all
  within a pixel of it (12.9 % / 9.6 %); further than 2 px 0.6 % (1.0 %).
  ROSE-1 deep, new label g1_units_dvc s1 (old label g1old_units_dvc s0): lines with no mark within 3 px 28 % (24 %), nearly flat in
  brightness above z 1 (24 to 28 %); marks further than 3 px from a line 24 % (49 %); 82 % (60 %) of the marks inside the zone the
  graders traced in; of the marks off the lines 46 % (62 %) lie more than 30 px outside that zone; length of marks over length of
  lines 0.92 (1.72).
  Reading: what the networks of the new labels miss is dim and thin (below the picture's mean, strokes of 1 to 2 px); what they mark
  outside is half within a pixel of the label (stroke width) on ROSE-1, and a third is further than 2 px (vessels the graders did not
  take). On OCTA-500 the miss is whole thin vessels, and the picture form misses more of them than the lumen form. On the deep test
  the new label halves the marks away from the lines and moves them into the graders' zone.

## 01:02 to 01:08 Seven networks that came in after the last batch, read again from their weights (`code/rescore.py`, out/rescore_c.log)
- Record / mine: g1s_units_svc on rose1_svc s0 0.6919 / 0.6919; g1_sprouts_svc on rose1_svc s1 0.6765 / 0.6765 and on giarratano s1
  0.8607 / 0.8607; g1_units_inner s1 0.8385 / 0.8385; g1lumen_units_inner s1 0.8789 / 0.8789; g1_sprouts_inner s1 0.8475 / 0.8475;
  g1lumen_sprouts_inner s1 0.8803 / 0.8803; largest difference on a picture 0.00012. No PyTorch loaded (numpy network), nice 15, one
  thread, beside the queue's training. 41 networks read again so far; every record came out.
- The stricter variant on ROSE-1 superficial (the label that holds the graders' amounts on these pictures): own threshold 0.692
  (validation part 0.673), marks 0.166 of a real picture (graders 0.197); at the graders' fraction 0.695 (0.674); threshold fitted on the
  real training part 0.696 (0.675). Old label: 0.673 (0.651) / 0.699 (0.679). Fitted g1: 0.681 (0.658) / 0.687 (0.665).
  Reading: at their own thresholds the row rises with every cut of the amount in the label (0.673, 0.681, 0.692); with the threshold
  set by a real number the three are 0.699, 0.687, 0.695: the old label is still not beaten. The table follows when block C is in.

## 01:08 The deep label made again by my own reading; every set held against its sources by hash (`code/deep_check.py`)
- Deep rule on four pictures of g1_units_dvc, g1_sprouts_dvc and g1s_units_dvc (ring of 20 px). The text gives the zone as "the measuring
  judge's fixed rule" only; my zone: the picture smoothed with 2 px, the largest region below 0.35 of its median near the middle.
  No line pixel of a file lies off the truth (0 in 12 of 12; the truth of another eye would have taken 93 to 398 px each) and none
  inside my zone. Of MY lines 0.954 to 1.000 lie within a pixel of a file's line; of the FILE's lines 0.69 to 0.95 lie within a pixel of
  mine (0.66 to 0.93 of them lie in my ring, 0.83 to 0.99 in my ring widened by 3 px; the farthest 25 to 37 px from my zone).
  Reading: the files hold nothing that the rule forbids, and what my reading marks is in them; they hold 5 to 30 % more, further out,
  because their zone is not mine. So the zone finder, which the answer does not write down, decides up to a third of the deep label.
- Hashes: in all 18 sets 96 of 96 pictures are the source picture byte for byte; in the two lumen sets 96 of 96 labels are round 2's
  large2 labels byte for byte. meta.json records the hashes of grader.py and rules.py as they stand now (16 of 16 sets), so the rules
  did not change after the labels. The recorded hash of make_sets.py is NOT that of the file on disk (stage 1's log, 21:35, says so:
  two sentences of the meta text; the version that wrote the labels is not kept). Label files: main sets and variants s and l
  20:45:24 to 21:14:57, wander sets 21:32:37 to 21:33:17, lumen sets 21:48:15 to 21:48:22; first training 22:56.

## 01:09 to 01:12 Does a network mark on REAL pictures what its rule marks there? (`code/net_vs_rule.py` -> out/net_vs_rule.json)
- Q: stage 2 says "the pictures carry the rule over" from two Dice numbers with the graders (network 0.686, rule 0.664). That two
  marks agree equally with a third does not show that they agree with each other. Run: my implementation of the rules on the 30 real
  development pictures of each set; Dice of the network's marks with the rule's marks, at the record's threshold and with the network
  made to mark as much as the rule on each picture. Training part / validation part.
- ROSE-1 superficial (thick or thin). g1_units_svc: network with rule 0.825 / 0.821 (at the rule's amount 0.829 / 0.822), network
  with graders 0.686 / 0.658, rule with graders 0.663 / 0.640. g1_sprouts_svc: 0.819 / 0.814; 0.679 / 0.651. Old label
  r2_units_all_svc: with the rule 0.771 / 0.768 (0.788 / 0.783), with the graders 0.678 / 0.652.
- Giarratano. g1_units_svc: with the rule 0.961 / 0.932 (at the rule's amount 0.970 / 0.969), with graders 0.874 / 0.843, rule with
  graders 0.875 / 0.864. g1_sprouts_svc: 0.968 / 0.925 (0.974 / 0.971). Old label: 0.886 / 0.861 (0.887 / 0.868).
- Reading: stage 2's sentence stands, now measured: a network taught a rule of the picture on simulated pictures does that rule on
  real pictures (0.82 to 0.97 with the rule's own marks, 0.05 to 0.09 above a network taught the old label). So its score with the
  graders is the rule's score with the graders, give or take two points: 0.66 on ROSE-1 superficial, where the best filter has 0.72
  to 0.74. A label that is a function of the picture is a filter, and the network learns the filter. On Giarratano's validation
  regions the network loses 3 points of agreement with its rule at its own threshold and none at the rule's amount (it marks 0.431,
  the rule 0.406): it cannot know the absolute grey of a picture that it is handed standardised. Stage 2's "likely cause" holds.
- Block C so far (`rescore.py`, out/rescore_d.log): g1s_units_dvc s0 record 0.7021 / mine 0.7021 (own threshold 0.80, inside the
  grid; graders' fraction 0.702, validation part 0.641); g1w_units_svc on rose1_svc s0 0.6860 / 0.6860 (graders' fraction 0.690,
  validation 0.668). 43 networks read again.

## 01:13 to 01:16 The deep rule on the real deep pictures: my reading, then the colleague's code scored by my measure
- `code/deep_on_real.py` (my zone, my lines, ring 25 px, step 1.5; numbers only): training pictures 01 to 25: found 0.534 of the
  graders' lines within 3 px, cl-F1 0.608; validation pictures 26 to 30: 0.338, 0.463. The stated numbers (0.833 / 0.706) do NOT come
  out of my reading. Why: my zone has an equivalent radius of 16 px (training) and 11 px (validation); only 0.54 / 0.33 of the
  graders' line pixels lie within 25 px of it.
- `code/diag_deep.py` (diagnosis: his front end and the judge's zone, scored by my measure with a circle of 3 px): training part found
  0.863, right 0.772, cl-F1 0.799 (stated 0.848, 0.763, 0.833 with his square); validation part 0.769, 0.631, 0.672 (stated 0.757,
  0.619, 0.706). Per picture on the validation part: [Left out of this copy: five numbers of single pictures of ROSE-1.] His zone has an equivalent radius of 32 px
  on both parts; mine lies inside it; 0.90 / 0.81 of the graders' line pixels lie within 25 px of its edge (stated 0.95).
  MY lines inside HIS zone: found 0.864, right 0.775, cl-F1 0.802 / 0.775, 0.632, 0.675: the same as his.
  Reading: the stated numbers are what his code gives (3 points lower by my stricter measure). The lines do not depend on whose front
  end finds them; everything depends on the zone. "0.35 of the plateau" is 0.35 of the grey of the WIDE VESSELS (the judge's V, or
  the 99.5th percentile of the picture), which the answer does not say; read as 0.35 of the picture's median it gives a zone of half
  the radius and a rule 20 points worse. The zone finder is the deep rule, and its level hangs on the brightest vessels of a picture:
  that is a number that moves with a renderer.
- Amounts by pixel count: the rule's lines on the real training pictures are 1.24 times the graders' line pixels (validation 1.42);
  stated by length 1.15 against 1.12 mm/mm2 (1.03) and 1.17 against 0.91 (1.29). The set maker's length counts links between pixels,
  so every break of a line takes a pixel off: broken lines look shorter than they are. By the area the harness scores (lines grown by
  a pixel) the stated ratio is 1.08 / 1.30. The amount term of the fit was this length.

## 01:16 to 01:21 Block C read again; one table of all networks (`code/verdicts2.py` -> out/verdicts2.json, verdicts2.txt)
- The queue ended at 01:19:07 with 30 of 30 records. The six variants read again from their weights: every record came out. In all
  43 networks (the 30 of stage 2's queue and 13 of the transfer experiment on the same pictures); largest difference of a picture's
  score from its record 0.0024 (deep test, threshold 0.95), 0.00015 on the mask tests. So my reading had ALL records.
- ROSE-1 superficial, units pictures, five labels on the same pictures (label holds of a picture | own threshold, dev (validation) |
  graders' fraction, dev (validation) | threshold fitted on the real training part, read on the validation part):
  looser g1l 0.315 | 0.641 (0.619) | 0.676 (0.653) | 0.658
  old r2     0.314 | 0.673 (0.651) | 0.699 (0.678) | 0.679     (two trainings, 0.1 apart)
  fitted g1  0.250 | 0.682 (0.659) | 0.687 (0.665) | 0.666     (two trainings, 0.2 apart)
  wander g1w 0.252 | 0.686 (0.665) | 0.690 (0.668) | 0.668
  strict g1s 0.189 | 0.692 (0.673) | 0.695 (0.674) | 0.675
  Reading: (1) the row follows the amount in the label: 5 points from looser to stricter. (2) At one real amount the stricter the
  label the better (0.676, 0.687, 0.695; stricter above fitted in 30 of 30 pictures), so the amount does more than move the operating
  point. (3) The old label holds as much as the looser one and is 2.3 points ahead of it at one amount in 30 of 30 pictures: at equal
  amount of label the rule of the picture teaches worse than the old label. (4) No new label beats the old one once a real number sets
  the threshold: strict -0.3 (8 of 30 pictures higher), wander -0.8, fitted -1.1, looser -2.3. (5) Wandering lines against exact
  ones: +0.4 at own thresholds, +0.3 at the graders' fraction (21 of 30 pictures), +0.15 with the fitted threshold: in sign only.
  Best filter on the validation part 0.719: every simulated label is 4.5 points or more below it.
- Giarratano: stricter cut (grey 70) 0.853 (0.839) | 0.857 (0.840): 1.1 below the fitted cut at own thresholds, 0.4 at the graders'
  fraction (1 of 30 pictures higher). The fitted cut is the better one, as the rule's own Dice by cut said.
  Second trainings: g1_units_svc 0.8646 / 0.8638, g1_sprouts_svc 0.8682 / 0.8607 (thresholds 0.3 and 0.15; at the graders' fraction
  0.8661 / 0.8658): two trainings lie up to 0.75 apart at their own thresholds, because the threshold is picked on nine simulated
  pictures; stage 2's yardstick "0.0 to 0.4" was of the old sets.
- OCTA-500, two trainings each of the new sets: picture form 0.8390 / 0.8385 (units), 0.8426 / 0.8475 (sprouts); lumen form 0.8778 /
  0.8789, 0.8784 / 0.8803. Lumen minus picture form +4.0 (+3.4) own, +4.1 (+3.6) at the graders' fraction, 150 of 150 eyes;
  picture form minus the pilot's label +3.3 (+3.6) own, +0.1 (+0.7) at the graders' fraction, 78 (98) of 150 eyes.
- ROSE-1 deep, units: ring 20 (g1s) 0.702 (0.642), threshold 0.80 inside the grid; ring 25 (g1) 0.669 and 0.734; old label 0.615 and
  0.593 at the grid's end, 0.704 and 0.688 at their best thresholds of a longer grid (0.998).
  Ring 30 (g1l): 0.477 (0.437), 20 points below. Q: the label or the training? The record: this network scores 0.596 on its OWN
  simulated validation pictures where the 13 other deep networks have 0.81 to 0.93, and its loss ends at 0.79 (others 0.39 to 0.62).
  The labels are sound (96 pictures, 99.6 % of the ring-25 lines are in them, 27 % more line, none empty). Reading: this training did
  not learn its label; the 0.477 says nothing about the ring until a second training. It does say that one deep training can fail.
- How well a network gives back its own label on simulated validation pictures (the harness's select_score): OCTA-500 picture form
  0.79, lumen form 0.87 to 0.89, pilot's label 0.89; ROSE-1 superficial g1 0.83, old 0.85, wander 0.78; Giarratano g1 0.985, old 0.95.
  The picture-read large label is the least learnable: which piece of a vessel it marks is decided by noise.

## 01:21 to 01:24 Stage 2's tables after the queue's end (out/tables.md of 01:20:04), and the two deep variants
- The queue's last post step failed once (01:19:47, rescore_g1.py: TypeError while printing the marks of g1l_units_dvc) and passed on
  its second run; tables.md, results.json and chart.png of 01:20 hold 30 records. octa/eval/runs/ (records of test parts): newest
  file 3 December 06:53, none with a tag g1*; the queue's command has --dev written into it (run_queue.py, line 88).
- Wrong numbers in tables.md: for g1s_units_dvc and g1l_units_dvc the column "at the graders' fraction" reads 0.000 (validation part
  0.000), and the rows of differences read -68.2 and -69.6 points there (-59.1 and -62.4 on the validation part), with the verdicts
  "the sign does not hold at the graders' fraction" and "yes, down". Mine: 0.702 (0.641) and 0.480 (0.440).
- Why (stage 2's own files: out/rescore/*.json, hist__*.npz, which hold counts of outputs in bins, no pixels): the outputs of these two
  networks have a ceiling. g1l_units_dvc: highest output 1.10 before the sigmoid (probability 0.75), and 6.8 % of all pixels of the
  real pictures lie in the three highest bins (10.3 % on its own simulated validation pictures); g1s_units_dvc: 1.38 (0.80), 3.9 %
  (5.0 %). The 8 other deep networks reach 4.5 to 18 with nothing piled up. On their own validation pictures the two score exactly 0
  at every threshold of the grid above 0.75 and 0.80. So there is one operating point, the ceiling: g1l marks 0.064 of a real picture
  there (graders 0.035) and nothing above; a threshold "at the graders' fraction" does not exist for it (stage 2's code marks nothing
  and writes 0; mine cuts inside the pile, by differences of a thousandth, and is no reading either).
  Reading: g1l_units_dvc's 0.477 and both variants' numbers at the graders' fraction are properties of two trainings that ended in a
  ceiling, not of rings of 30 and 20 px. No direction of an effect of the ring can be read from block C on the deep test.

## 01:24 to 01:26 NOTE_FROM_THE_COORDINATOR_0122.md; what failed in the cells of 0.000 (`code/ceiling.py` -> out/ceiling.json)
- The note (read 01:24): the queue ended; the two deep variants carry 0.000 "at the graders' marked fraction" in the tables of 01:20:
  find what failed, say what the reading should be, take no conclusion from the cells. The few-label test started at 01:24 with
  g1lumen_units_inner and g1_units_inner, g1_units_svc and g1_sprouts_svc (Giarratano), g1s_units_svc and r2_units_all_svc,
  g1_units_dvc and g1old_units_dvc: say at the top of the answer whether one of these rows does not stand.
- What failed: not the grid and not the fraction of the graders, but the network. My numpy network on the 30 real deep pictures:
  g1l_units_dvc: highest output 0.751585, and 6.26 % of the pixels of a picture have that output to the sixth digit; its own
  threshold of 0.75 marks 6.38 % (graders 3.52 %). g1s_units_dvc: highest output 0.800288 on 3.68 % of the pixels; its own threshold
  of 0.80 marks 3.70 %. g1_units_dvc (seed 0) for comparison: highest 0.989, nothing piled up. Stage 2's reading looks for the output
  at which the marked fraction is the graders' by halving (rescore_g1.py, fraction_logit): the fraction jumps from 6.3 % (3.7 %) to
  nothing at the ceiling, the halving ends a hair above it, the mask is empty, its score is written as 0, and the share of an empty
  mask that lies outside the label is None, which the print could not format (the TypeError of 01:19:47).
- What the reading should be. g1s_units_dvc: its one operating point marks 0.037 of a real picture, within 5 % of the graders'
  0.035, so the reading at the graders' fraction is the reading at its own threshold: cl-F1 0.702, validation part 0.641; against the
  old label on the same pictures +2.0 (+0.7 to +3.4), validation +5.0, not -68.2 and -59.1. g1l_units_dvc: there is no threshold at
  which it marks the graders' fraction; the cell is empty; at its one operating point it scores 0.480 (0.440).
- The eight rows of the few-label test: every one came out of the saved weights (largest difference on a picture 0.0024); none of the
  eight networks' families has a ceiling (20 mask-test networks and 8 deep networks looked at in stage 2's histograms). The numbers
  stand. What does not stand is a DIFFERENCE between the two deep rows (two trainings of g1_units_dvc lie 6.6 points apart; the old
  label's rows sit at the end of the threshold grid and are 8 to 10 points higher at 0.998).

## 01:27 to 01:31 The answer written; a count corrected
- `verify_answer.md` written; every number in it held once more against out/verdicts2.txt, the errors files and the log.
- Correction of this log: the first sitting's "34 networks read again" was 31 (31 files of 00:32 to 00:52 exist); so "41 networks so
  far" (01:08) was 38 and "43 networks read again" (01:12) was 40. With the twelve of this sitting it is 43, as verdicts2.py counts.
- NOTE_FROM_THE_COORDINATOR files looked for again before the answer: 0101 (two copies) and 0122, both read and answered.
- 01:31: last look for notes (0101, 0122 only); no process of mine is running; verify/ holds numbers, code and logs only (under
  1.5 MB of 1.5 GB allowed), nothing under octa/restricted/. Answer returned.
