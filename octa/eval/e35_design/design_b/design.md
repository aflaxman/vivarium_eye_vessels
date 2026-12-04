# E35, design B: the few-label test with a wider network, built from the statistics

Design stage, 4 December 2026. Folder: `octa/eval/e35_design/design_b`. Nothing was trained for this text. A point is
0.01 of Dice. Every spread and time below is the scout's (`../scout/facts.md`, sections 3 and 4) unless a sum is mine
(the sums of minutes were added up by a short script; no PyTorch was loaded). Read for it: `FOR_THE_FINAL_COMPARISON.md`
(items 1 to 17), the scout's facts, the fourth addendum (`draws/build/addendum.md`, sections 3 to 6), `fd_plan.py`,
`fd_core.py` (the places of seed, numbers and starts), `train.py` (`fit`, `run_and_score`). Not opened: any file of a
test part, `eval/runs`, `eval/results*`; `check_protocol.py` was not run.

## 0. The design in six lines

- One test: OCTA-500 3 mm, validation part. One rate for every arm: 0.002. Labels: 5 and 1 (then 20).
- Three sizes of the harness's own U-Net by width: 16 (as it is, the reference), **32 (4 times, the replicated larger
  size)**, and 48 (9 times) only in the 12-hour size.
- Two kinds of simulated set, each with two draws: this project's (U and its null set) and random curves (the set
  that exists and a second draw to be made). Every set pre-trained with seeds 0 and 1 at every size.
- From scratch: three initialisations per draw of the labelled images, and one run with twice the steps.
- 6 hours: 155 trainings in 272 planned minutes, then 20 labels (33 trainings) if the minutes are there (359).
  12 hours: 247 trainings in 667 planned minutes.
- What it resolves: between the two kinds 0.2 to 0.6 of a point if the curves' draws scatter like their seeds; the change
  of the gain over scratch with size about 0.3 to 0.5 of a point at 20 labels, 1 to 1.5 at 5, 1.5 to 2 at 1.

## 1. The size of difference that matters, and why

**One point of Dice (0.010) on the OCTA-500 validation part**, for every comparison. Reasons, all from numbers that
are measured:
- it is the floor of all four addenda on this test, so a reading here can be laid beside theirs;
- the rate alone moves training from scratch by 0.010 to 0.017; going from 5 to 20 real labels buys 0.018 from
  scratch, and from 20 to all 140 another 0.014. An advantage of a start that is under a point is smaller than what
  a handful more labelled eyes buy, and nobody would choose a simulator for it;
- the statements the experiment may change are of that size: 'the earlier simulator is as good to within about a
  point', 'with 20 labels little is left' (0.006 to 0.010), and at one label a point is a third of the gain (0.028 to
  0.032).

To tell 0.010 from none by a rule 'larger than two standard errors' with four chances in five, the standard error of
the difference has to be 0.0035 or less; at 0.005 the chance is one in two. That number sets the counts below.

## 2. What it takes, from the spreads that were measured

All spreads are the small network's; the wider one's are not known, which is why the design measures each of them
again at every size.

### 2.1 OCTA-500 3 mm (10 validation eyes, clean for the project's pictures)

| comparison | the spread that limits it (measured) | what it takes for a standard error of 0.0035 |
|---|---|---|
| **a start against scratch**, same draw of the labelled images, same rate | SD of 'start minus scratch' over the three draws of the labelled images: 0.009 to 0.013 (k = 1), 0.005 to 0.009 (k = 5), 0.001 to 0.002 (k = 20). It holds the images, the windows (seed 100 + draw) and the ONE initialisation of scratch per draw, not separable so far | draws of the labelled images: 7 to 14 at k = 1, 3 to 7 at k = 5, 1 at k = 20. Seeds of the pre-training hardly matter here (SD of one training 0.0012 to 0.0021): two are enough. Initialisations of scratch: not measured; three per draw cost 6 cells per number of labels and say how much of the spread above is initialisation |
| **the same gain at two sizes** (the question of E35) | not measured; if the draws act alike on both sizes the paired difference is tighter than each gain, if not it is 1.4 times wider | as the row above or worse; with three draws: about 0.003 to 0.005 at k = 20, 0.009 to 0.015 at k = 5, 0.015 to 0.021 at k = 1 (two standard errors) |
| **two kinds of set** (project against random curves), same seeds, same draws of the labelled images, no scratch in it | two draws of the project's set, per draw of the labelled images: SD 0.0023 / 0.0003 / 0.0006; their difference of means at most 0.0016 (standard error 0.0010 to 0.0017). Two seeds of random curves: 0.0024 to 0.0058 apart (the project's sets 0.0001 to 0.0038). Draws of random curves: never measured | three draws of the labelled images are plenty (the images cancel). Two seeds give 0.0014 to 0.0029 for the curves. Two draws per kind is the least that gives a floor at all; three would be better (2.3) |

What follows: **draws of the labelled images are what the gain over scratch needs; seeds and draws of sets are what a
comparison of kinds needs.** In the hours given, the comparison of kinds can reach a point at every number of labels;
the change of the gain with size can reach it at 20 labels, nearly at 5 and not at 1.

### 2.2 The other tests

| test | spread of 'start minus scratch' over draws | what it would take | why it is not in the design |
|---|---|---|---|
| Giarratano (9 regions) | 0.007 to 0.024 (k = 1), 0.003 to 0.007 (k = 5), 0.001 to 0.003 (k = 20); scratch alone 0.070 at k = 1 | 4 to 47 draws at k = 1, 1 to 4 at k = 5; the checks ask for ten, with the labelled and the marked share beside every number; k = 20 is 20 of the 21 regions, so its draws are nearly one draw | seeds and draws of sets were never measured there after labels, so every null network would have to be made at both sizes; ten draws make each arm 3.3 times as dear; and the validation regions are not clean: the renderer was fitted on them, so 'the project's pictures beat random curves' could be that fit. Only 'no advantage even there' would be a clean sentence |
| ROSE-1 superficial (5 images) | 0.002 to 0.004, 0.001 to 0.004, 0.0002 to 0.0011 | one to two draws | the limit is the five validation images (a floor of 0.010 that one image moves), not the draws; not clean; seeds and draws of sets not measured; restricted data |
| ROSE-1 deep (5 images) | 0.13 to 0.23 (scratch does not train) | 75 to 235 draws for half its floor of 0.030 | nothing can be read against a from-scratch arm that does not train |

**Information per hour:** a cell costs the same on every test, so the order is that of the spreads and of what a
result is worth: OCTA-500 first by a wide margin (smallest spreads, all four measured, the only clean validation
part, ten images), then ROSE-1 superficial, then Giarratano, ROSE-1 deep last. The price is stated in section 9: the
OCTA-500 label is of large vessels, so nothing here asks a network for capillaries.

### 2.3 What two draws per kind can carry

With four sets (two per kind) there are two differences inside a kind and four across. If kind made no difference at
all, the four sets would be four draws of one thing, and the rule of 5.3 ('every difference across is larger than both
differences inside') would be met by chance about once in eleven times, before its other conditions (0.091 for four
normal draws; `chance.py` in this folder, NumPy only). With three draws per kind it would be about once in 130
(0.0074). A third draw of U costs 30 minutes of rendering, a third draw of the curves 3 minutes, and each two
pre-trainings per size and its cells: about 110 minutes of trainings at the two smaller sizes for 1 and 5 labels. It
is not in either size of the design (section 10, decision 3).

## 3. The questions

Each is one sentence that a result can contradict; each is read per number of labels, never across them.

- **Q1 (the gain).** *With a network of four times the parameters, the gain of a start pre-trained on this project's
  pictures over training from scratch, both at 0.002, on OCTA-500, is the small network's gain to within one point.*
  Contradicted where the difference of the two gains is a point or more and passes the rule of 5.2.
- **Q2 (whose gain).** *With the wider network, as with the small one, a start pre-trained on this project's pictures
  does not end a point or more above a start pre-trained on random curves.* Contradicted where the difference of the
  kinds is a point or more and passes the rule of 5.3 at the wider size.

Beside them, as descriptions without a word: every start with no label at every size, and the from-scratch arm
against itself with twice the steps.

## 4. What is trained

### 4.1 The network

`models.SmallUNet((c, 2c, 4c))`, the harness's own class and nothing else changed (same blocks, 4 groups, no dropout).
- **c = 16** (118,305 parameters): the reference, run in this experiment under the same rules. The question is a
  difference of two gains, and the small network's from-scratch arm has one initialisation per draw so far.
- **c = 32** (471,617; 3.99 times): the larger size of the 6-hour design. It is the largest size whose replicates fit:
  8 pre-trainings take 80 minutes and a cell 90 to 165 s.
- **c = 48** (1,059,937; 8.96 times): a third size in the 12-hour design, at 5 labels only. In 6 hours its 8
  pre-trainings alone take 160 minutes and its cells twice the time: it could have neither two seeds nor a null set
  per kind.
- **Not c = 80** (25 times): 52 minutes per pre-training, 7 hours for the 8; its cell at 20 labels passes 600 s.
- **Not one more pooling:** it is cheaper per parameter (0.102 against 0.150 s a step), but it is not a class of the
  harness and it widens what the network sees with its size, two changes in one.
- **Not c = 52:** 1.3 to 1.5 times the time of 48 for 1.17 times the parameters.

The experiment's code adds the names `unet_w32` and `unet_w48` to `models.NETWORKS` in its own process (the harness's
files and their hashes stay as they are) and its copy of the cell takes the name from the plan block; the record name
holds it.

### 4.2 Test, labels, draws, rate, steps

OCTA-500 3 mm; trained images from the training part, scored: the validation part exactly (eyes 10441 to 10450).
k = 5 and k = 1 in the core, k = 20 after it. Draws 0, 1, 2 of `eval/splits.json`, as in all four experiments (the
guard as it stands allows no others). Windows 64 px, batch 4, 500 / 600 / 1,000 steps, AdamW, warm-up and cosine as
the harness has them, seed of the windows 100 + draw, one thread. **Rate 0.002 for every arm and no other**: it is
the one rate at which the small network's from-scratch arm is trained to an end loss of 0.19 to 0.29; at 0.0003 it is
not, and every reading there would carry 'against an unfinished from-scratch arm'.

### 4.3 The from-scratch arm

Per size, number of labels and draw of the labelled images:
- **three initialisations.** Number 0 is the cell's own (seed 100 + draw: for the small network the earlier
  experiments' run again). Numbers 1 and 2 are untrained networks built under the seeds 200 + draw and 300 + draw and
  handed in as the start (an untrained network has seen no picture); the windows stay those of seed 100 + draw, so the
  three differ in the initialisation alone;
- **one run with twice the steps** (initialisation 0; 1,000 / 1,200 / 2,000 steps, the schedule stretched). This is
  how 'trained out' is tested: with a cosine that ends at 1 % of the rate the loss is flat at the end of any run, so a
  loss cannot say it; only more steps can.

### 4.4 The starts and the pre-trainings that come first

| kind | set | pictures | made how |
|---|---|---|---|
| this project | **U** `tbt_U_g1lumen_units_inner` | 87 + 9 | lies ready |
| this project | **null** `null2_U_g1lumen_units_inner` (same eyes and trees, bed and noise drawn again) | 87 + 9 | lies ready |
| random curves | **A** `eval/simsets/null_curves` (seed 20261203) | 270 + 30 | lies ready |
| random curves | **B**: `make_null_set.make(out, 300, 20261204)` into this experiment's folder | 270 + 30 | to be made first: about 3 minutes, no PyTorch |

Seeds of the pre-training: **0 and 1 for every set at every size** (the same seeds for all sets). Recipe unchanged:
2,000 steps at 0.002, windows of 96 px, batch 4, threshold on the set's last tenth.
- **Small network:** the saved networks serve for U, null and A (seeds 0, 1; files and SHA-256 in the plan block; for
  A the record of the development mode in `eval/runs_dev`, never the record of that tag in `eval/runs`, which holds
  test-part scores). To make: B with seeds 0 and 1 (2 x 3.9 minutes).
- **Widths 32 and 48:** no saved network fits (all 125 in `eval/weights` and those of the tree experiment are the
  small one). To make: 8 per size (10 and 20 minutes each).
- **The caller** is the experiment's own, of the kind of the tree check's (`set_seed`, `build`, `make_items`, `fit`
  directly). It does not call `experiments.simulated` (which opens the records of its tag in `eval/runs`) and writes
  no record into `eval/runs`. Before it makes anything else it makes the small network U, seed 0, again and must get
  the saved file bit for bit; otherwise the queue ends.
- A pre-trained network of this experiment is written with its record; the SHA-256 in that record is what a cell
  demands. No network that has seen a real image is written.

Left out, and said in section 9: the earlier simulator (no second draw can be made), the picture-label set, the other
three label kinds.

### 4.5 Guard, record, what is kept

`fd_guards.py` unchanged, installed in every process. The cell is a copy of `draws/build/code/fd_core.py` with these
changes, each listed in the log with a diff: the network's name from the plan; an initialisation number and a factor
on the steps for the from-scratch arm, both in the record name; the checks of the plan's numbers extended to them.
Added to every record: **for each of the 31 thresholds (19 of the harness, 12 of the wider grid) and each image, of
the k trained and of the 10 validation images, the counts marked, labelled and both** (so Dice at every threshold is a
number that is kept); the loss of every step; the output check; the labelled and the marked share per image. The table
maker writes its own SHA-256 into its output. Per job at most 6 GB; 900 s for a cell, 1,800 s for a pre-training.

## 5. The rules of reading (to be fixed before the first training)

Computed by the table maker and a second time by separate code; the tables print the words. No composite: one table
per size and number of labels.

### 5.1 The numbers

S(n, a, k, d): mean Dice over the ten validation eyes of the run of size n from start a on the k images of draw d, at
the harness's threshold. C(n, k, d, j): the same from scratch with initialisation j; Cm its mean over j; C2 the run
with twice the steps. P(n, k, d): the mean of S over the four starts of the project's kind (U and null, seeds 0 and
1); R the same for the curves. Every number also at each run's best threshold on the validation images, from the kept
counts: that second reading decides no word and sets the mark THRESHOLD where it gives another one.

### 5.2 Q1: the gain, and its change with size

- **The gain** of the project's kind at a size: g_d = P - Cm per draw, G its mean. Its standard error:
  SE_G^2 = (SD of the three g_d)^2 / 3 + (SD of the four starts' means over the draws)^2 / 4. Mean against the
  standard error of a mean.
- **Against scratch with twice the steps:** G2 = mean of P - C2. T = mean of C2 - C(j = 0).
- **The word for the gain at a size:** **up** (**down**) where the three g_d have one sign, |G| is 0.010 or more and
  more than 2 SE_G, AND G2 has the same sign and is 0.010 or more. Where G passes and G2 does not: **'a gain over
  scratch at the same steps that twice the steps close'**, with both numbers. Otherwise **no difference shown**, with
  2 SE_G beside it.
- **Trained out:** the from-scratch arm at the cell's steps is called trained out where T is under 0.005 or under
  twice the spread of its initialisations (pooled SD of C over j within the draws, times the root of 2/3); otherwise
  the sentence 'the from-scratch arm gains T from twice the steps; four times was not run' stands beside every reading
  of that cell.
- **The change with size (Q1):** i_d = g_d(wide) - g_d(small), I its mean, SE_I^2 = (SD of the three i_d)^2 / 3 +
  the two sizes' terms of the starts. **The gain is larger (smaller) with the wider network** where the three i_d have
  one sign, |I| is 0.010 or more and more than 2 SE_I. Otherwise **no change of the gain shown**, with 2 SE_I beside
  it and one of two sentences: 'a change of a point is excluded' where |I| + 2 SE_I is under 0.010, 'a change of a
  point is not excluded' elsewhere.
- **One finding, not several:** the gain of the curves over scratch is printed, but it is read against the same
  from-scratch runs; the two gains are compared through 5.3, which has no scratch in it. Counts of agreeing starts
  are not printed as confirmations.
- With the third size: the same I for width 48 against the small network; **'grows with size'** only where both I
  have one sign and the one of width 48 is the larger. Width 48 has 5 labels alone.

### 5.3 Q2: the two kinds, like against like

Every set gets ONE number per size and number of labels: m(X) = its mean of S over the two seeds and the three draws
of the labelled images. From the four:
- **inside a kind:** w_P = m(null) - m(U), w_R = m(B) - m(A);
- **across:** the four differences m(U) - m(A), m(U) - m(B), m(null) - m(A), m(null) - m(B); D their mean.

All six are differences of one set against one set, made the same way. **The kinds differ** where (1) the four across
have one sign, (2) the smallest of them in size is larger than the larger of |w_P| and |w_R|, (3) |D| is 0.010 or
more, and (4) project minus curves has that sign at each seed for each draw of the labelled images (six values).
Otherwise **no difference shown between the kinds**, with the resolution beside it: the larger of |w_P|, |w_R| and of
twice the standard error of D over the six seed-and-draw values; 'a difference of a point is excluded' only where |D|
plus that resolution is under 0.010. The words 'washed out', 'does not differ' and 'one draw is enough' are not used.
Q2 is contradicted where the word at width 32 is 'the kinds differ' with the project above. Beside it, as a
description: D at the wide size minus D at the small one.

### 5.4 Marks and rules that hold for all

- Beside every reading its range when one validation eye is left out; the mark THIN where a word does not hold in one
  of the ten.
- With no label: every start's score at the threshold of its own pre-training, per size, as a description.
- A size and number of labels with fewer than three draws, or a kind with one draw at a size, gets no reading.
- Nothing is mended after the fact: a failed run is run again from its start; no seed, start, k, draw, rate or cell
  is added, no threshold rule changed. A ceiling in an output is named and its score stands.
- Every sentence carries 'at the rate 0.002, on the OCTA-500 validation part, large-vessel label'.

## 6. The blocks, the minutes, the cut

Planned seconds: small network 38 / 44 / 69 s a job (measured medians); width 32: 90 / 105 / 165 s (training 75 / 90 /
150 by the scout's 0.150 s a step, plus 15 s for start and scoring, which nobody has measured for a wider network);
width 48: 170 / 200 / 315 s; a run with twice the steps adds the training time once more; a pre-training 3.9, 10 and
20 minutes. A block of cells is, per draw, 3 from scratch, 1 with twice the steps and 8 starts: 36 trainings.

| block | what | trainings | planned min | sum |
|---|---|---|---|---|
| B0 | tests with planted faults; small network U seed 0 made again (must be the saved file) | 1 | 4.9 | 4.9 |
| B1 | set B made (no PyTorch); small network on B, seeds 0 and 1 | 2 | 7.8 | 12.7 |
| B2 | small network, k = 5; its cells that earlier experiments hold must give those records again, or the queue ends | 36 | 29.1 | 41.8 |
| B3 | width 32: seed 0 of U, null, A, B, then seed 1 of the four; the eight read with no label | 8 | 81.0 | 122.8 |
| B4 | width 32, k = 5 | 36 | 67.5 | 190.3 |
| B5 | small network, k = 1 | 36 | 24.2 | 214.4 |
| B6 | width 32, k = 1 | 36 | 57.8 | 272.2 |
| **the core** | | **155** | **272** | |
| B7b | small network, k = 20: two more initialisations and twice the steps (its other cells stand in from E27d's records, same files by SHA-256) | 9 | 13.1 | |
| B7a | width 32, k = 20: scratch and the project's four starts (no curves) | 24 | 73.5 | |
| B8 | width 48: the eight pre-trainings, read with no label | 8 | 162.4 | |
| B9 | width 48, k = 5 | 36 | 128.6 | |
| B7c | small network, k = 20: the 15 cells of E27d made again, with the counts at every threshold | 15 | 17.2 | |

- **6 hours (budget 360 minutes of jobs):** B0 to B6, then B7b, B7a. Planned 359 minutes, 188 trainings. The core
  leaves 88 minutes; the k = 20 blocks fit by one minute, so on a shared machine they are what is cut first.
- **12 hours (budget 720):** B0 to B6, B8, B9, B7b, B7a, B7c. Planned 667 minutes, 247 trainings.
- **The cut, fixed here:** before the first job of a block its planned minutes are added to the minutes spent (wall
  seconds of every process of the queue with PyTorch loaded); if the sum is over the budget the queue ends, and that
  block and all after it are not run. B8 is started only if B8 and B9 fit together. Nothing is run in another order,
  nothing is added. Within a block draw by draw, the cells of one draw together.
- **The order is the order of what is kept:** k = 5 first (it serves both questions: the kinds, and a gain whose
  spread is half that of one label), then k = 1 (the largest gain, the cheapest cell, the best chance to see the kinds
  apart), then the third size or k = 20 (the cell where a change of the gain is resolved best).
- The budget is chosen by the coordinator before the first training; the two orders are both written above.
- One job at a time, one thread, nice 5, and only while no other process has PyTorch loaded; the queue leaves the
  weight of its scheduling group alone.

**A second thread: no.** It bought 1.2 to 1.8 times while the machine was shared, it takes a processor from the other
work, and a two-thread training is another training than the one-thread run of the same seed (sixth digit). The whole
small-network arm, its saved starts and the check 'made again to the last digit' are one-thread; with two threads the
reference would have to be made anew. Twelve hours buy twice the trainings; a second thread a fifth to four fifths
more.

## 7. What each comparison resolves (expected, from the small network's spreads)

| comparison | k = 1 | k = 5 | k = 20 | follows from |
|---|---|---|---|---|
| the gain at one size (2 SE_G) | 0.011 to 0.015 | 0.006 to 0.011 | 0.002 to 0.003 | SD of 'start minus scratch' over three draws 0.009 to 0.013 / 0.005 to 0.009 / 0.001 to 0.002; starts 0.002 |
| Q1, the change of the gain with size (2 SE_I) | 0.015 to 0.021 | 0.009 to 0.015 | 0.003 to 0.005 | the row above for two sizes, taken as independent; tighter if the draws act alike on both |
| Q2, the two kinds | 0.002 to 0.006 | 0.002 to 0.006 | not run for the curves | two draws of the project's set at most 0.0016 apart; two seeds of the curves 0.0024 to 0.0058; the curves' draws are assumed to scatter like their seeds, which is not measured |

So: Q2 can tell a point from none at 1 and 5 labels if the curves' draws behave; Q1 can at 20 labels, is at the edge
at 5 and cannot at 1, where only a change of about two points (two thirds of the gain) would show. With two degrees of
freedom a 95 % interval is 2.1 times wider than '2 SE'; the tables give both. How much the three initialisations
tighten the first two rows is what the experiment measures.

## 8. The items of FOR_THE_FINAL_COMPARISON.md

- **10** met in its least form: a null set for each kind that is compared (U and null; A and B), the floor from the
  differences inside a kind, U never alone for 'the engine as it is'. Not met: 'better three' draws (2.3).
- **12, 13** met: three initialisations of scratch for every draw, the gain read against a standard error; 'no
  difference shown'; counts at every threshold kept; a from-scratch arm tested for being trained out at the one rate
  used, with the sentence where it is not. Giarratano is not used.
- **15** met: resolution beside every 'no difference shown'; a null pair for each kind.
- **16** met: two seeds per start, the same for all sets and sizes; like against like (5.2: means against standard
  errors; 5.3: one set against one set); thresholds kept; the gains of two kinds against the same scratch runs are
  not two findings; the table maker's SHA-256.
- **Not met, outside the five:** item 7 (each start at both rates). One rate is used; the reading loses whether a
  slower fine-tuning, which keeps more of a pre-training, changes with size.

## 9. What the design cannot say

- **Nothing about capillaries.** The label is of large vessels; whether this project's capillary beds help a wider
  network is not asked by this test. The tests that ask it are not clean, or have five images, or no from-scratch arm.
- **One test, ten validation eyes** of a provisional copy with about a fifth diseased eyes; seen by four experiments
  before. A further look, not a replication; nothing of a test part.
- **A network of 0.47 million parameters** (1.06 million at 5 labels in the 12-hour size), by width only: not the
  networks of several millions that the field uses, and not depth.
- **One recipe of pre-training** (2,000 steps at 0.002 on 87 or 270 pictures), not tuned to the width.
- **One rate, the first test's steps**, scratch also at twice the steps; four times was not run.
- **Three draws of the labelled images:** at one label that is three images. A change of the gain under about two
  points at one label, and under about one at five, is not resolved.
- **Two draws per kind:** the word 'the kinds differ' has about one chance in eleven of standing by chance before its
  other conditions; the scatter between draws has one degree of freedom per kind.
- **The kinds differ in more than anatomy:** 87 pictures against 270, another label rule.
- **Not the earlier simulator** (no second draw exists), so 'as good to within a point' is not tested at a wider size;
  not the picture label; with 20 labels not the curves.
- **The null set re-draws more than the capillaries** (added traits, noise, threshold pictures).

## 10. Open decisions for the coordinator

1. The budget, 6 or 12 hours, before the first training (the orders differ after B6).
2. In the 12-hour size: a third size at 5 labels (as written) or replication instead (a third seed of every set, 74
   minutes at 5 labels; draws 3 to 5 of the labelled images, which need the guard's list of draws widened). I chose
   the third size: an effect that grows with size is told sooner by a longer step than by a third seed.
3. A third draw per kind (about 110 minutes of trainings at the two smaller sizes and 30 minutes of rendering for the
   project's): it would bring the chance of a false 'the kinds differ' from one in eleven to one in 130.
4. Whether one point is the difference that matters: the owner's call; every count in section 2 follows from it.
5. Whether a second one-thread PROCESS may run beside the first (pre-trainings beside cells). It leaves every number
   as it is and about halves the clock; it needs the rule 'no other process with PyTorch' lifted for the experiment's
   own second process, and the times per step measured again.
6. Whether the small network's cells that E27c and E27d hold are made again throughout (as written for 1 and 5
   labels; they must come out the same) or stand in from those records (as written for 20 labels in the 6-hour size).
7. The seed of set B (20261204 proposed) and its 300 pictures.
8. Leaving out the earlier simulator, the slow rate and the three tests with capillary-level labels.
