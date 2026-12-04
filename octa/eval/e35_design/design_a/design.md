# E35, design A (the question first): does a network nine times as large change what pre-training on simulated pictures is worth?

Design stage, 4 December 2026, 17:10 to 17:27 UTC. Folder: `octa/eval/e35_design/design_a`. Nothing was trained, no picture of any
real set was opened, no test part, no record of `eval/runs`, no `results*`. This text is a proposal for an addendum; the
coordinator decides. A point is 0.01 of Dice. 'Small' is the harness's U-Net (118,305 parameters), 'large' the same class with
three times the widths.

It was written knowing the validation numbers of the four experiments (E27, E27b, E27c, E27d) as the scout lists them: what it
finds on draws 0 to 2 is a further look at ten validation eyes that have been looked at four times, not a replication.

## 0. In short

- **One question in six hours:** is the gain of pre-training on this project's pictures over training from scratch larger or
  smaller with a network nine times as large? Read as a difference of two gains on the same labelled images, with an interval.
- **A second question with twelve hours:** with the large network, does it matter whether the pictures are this project's eyes or
  random curves, each kind held against its own second draw, at both rates?
- **One test** (OCTA-500 3 mm, validation part), **one larger network** (widths 48, 96, 192; 1,059,937 parameters; 8.96 times),
  **one rate for every gain** (0.002), the small network run again beside it in the same cells under the same text.
- 6 hours: 4 pre-trainings and 126 trainings on real labels, 343 planned minutes of 360. 12 hours: 10 and 252, 692 of 720.
- One thread. A second thread is not worth what it takes (section 12).

## 1. The questions, each as a sentence a result can contradict

**Q1 (the 6 hours).** *'After five real labels (and after one) the gain of a network pre-trained on this project's set over the
same network trained from scratch at the same rate is the same for the large network as for the small one.'* The result
contradicts it when the difference of the two gains lies outside its interval over six draws of the labelled images and is a
point or more (rule R2). Then the small network hid the gain (worth more) or inflated it (worth less).

**Q2 (added with 12 hours).** *'After five real labels a large network pre-trained on this project's eyes ends where one
pre-trained on random curves ends.'* Contradicted when the difference between the two kinds is larger than what two draws of
ONE kind lie apart (each kind has its second draw), is a point or more, and holds at 0.002 and at 0.0003 (rule R4).

**By-products that a result can change, read by rules of their own and costing no extra training:**
- *'Two draws of this project's set end at the same place after labels with the large network too'* (E27d's sentence, at
  another size; rule R3). It decides how many draws of a set the final comparison needs at that size.
- *'With no real label the large network pre-trained on this project's set scores what the small one scores'* (0.866 to 0.872
  for U and the null set), and with 12 hours *'... stands apart from random curves'* (rule R5). This is the one claim the earlier
  experiments leave to the project's eyes; a README may only keep it for a larger network if it holds there.
- *'Training from scratch is trained out at 0.002 in 500 and 600 steps'*, for both sizes (rule R6). No experiment has tested
  this on OCTA-500 by more steps; every gain of E27c and E27d rests on it.
- What two initialisations of the from-scratch arm lie apart on the same labelled images: never measured so far.

**What follows from each outcome** (fixed here so that nobody chooses afterwards):

| outcome | what may be said | for the final comparison on the test parts |
|---|---|---|
| Q1: worth MORE with the large network | the few-label tables of the small network understate the gain for a network of a million parameters, on this test | it is run with the large network (or both); the gain at one and five labels at that size is a claim to confirm |
| Q1: worth LESS | the small network inflated the gain; a README names the size beside every gain; if R1 gives 'no gain shown' for the large network, the sentence 'pre-training helps with few labels' is limited to the small one | both sizes, and the smaller gain is the one that is claimed |
| Q1: no change of the gain shown | the tables stand for both sizes to within the interval that is printed beside the word | the small network may carry it (a fifth of the time, more seeds), with one block at the large size |
| Q2: the kinds differ, this project's above | the first sign after labels that the eyes matter and not only 'curve-like pictures': validation part, one test, large vessels, one null per kind | a claim to confirm at the large size, with a null set per kind |
| Q2: no difference shown | no README says that this project's pictures are a better start than random curves once real labels exist, at either size; what stands is the reading with no label, where R5 holds | random curves stay in as the yardstick of every gain |

## 2. What is left out, and why

- **The earlier simulator (Kreitner et al.).** No second draw of it can be made with what the harness has: two halves of the 500
  shipped pictures are other eyes and a smaller set each. A comparison with it could only carry the words 'one draw of each set',
  and no ranking (item 10). It would cost four more pre-trainings (84 minutes) and its cells. Left out of both sizes.
- **The picture-label set, the other tree kinds (S, Bs), the earlier set on eyes 6301 to 6324.** Not what E35 asks. The earlier
  set would be a third draw of this project's recipe with OTHER eyes; without it the floor of this project's kind comes from a
  re-draw that keeps the eyes (open decision 4).
- **Twenty labels.** 118 planned minutes for Q1 alone (both sizes, three draws). It fits neither size without giving up the six
  draws at five labels or Q2 (open decision 2). Nothing is said about twenty labels.
- **Giarratano, ROSE-1 superficial, ROSE-1 deep.** Giarratano needs ten draws and its validation part is not clean for the
  project's pictures; ROSE-1 superficial has five validation images and differences at the floor; on ROSE-1 deep training from
  scratch does not train, so there is no gain to compare between sizes. OCTA-500 is the only clean validation part and the only
  test with all four spreads measured.
- **A gain at 0.0003.** Training from scratch is not trained out there in these steps; to train it out costs about four times
  the steps of the large network. No from-scratch run at 0.0003 is made and no gain is read at that rate (see section 10, item 7).
- **A second larger size.** Widths 32 would give a trend over three sizes at half the price per run, but under one budget it takes
  the six draws from the one contrast that matters.

## 3. The network

`models.SmallUNet((48, 96, 192))`: the harness's own class, three times the widths, **1,059,937 parameters (8.96 times)**, name
`unet_w48`, added to `models.NETWORKS` in the experiment's process; the harness's file is not touched. Nothing else changes: same
blocks, normalisation in 4 groups, PyTorch's initialisation, no dropout.

- **Not larger.** Widths 80 (25 times) cost 52.5 minutes for ONE pre-training; the least that the checks ask (two seeds, two
  draws of the set) would be 3.5 hours before the first label, and its cell at twenty labels passes the queue's 600 s.
- **Not smaller.** Widths 32 are four times the parameters. A 'no change shown' over a factor of four leaves the biggest limit
  of the four experiments nearly where it was. Under one budget widths 32 buy about 1.4 times the resolution (twice the runs);
  if what size does grows with the logarithm of the size, widths 48 show 1.6 times as much of it.
- **Not widths 52** (10.5 times): 1.3 to 1.5 times the time of 48 for 1.17 times the parameters (scout, back to back).
- **Not one more pooling.** A class that is not the harness's, another receptive field and stride; it would mix 'larger' with
  'another architecture'.
- **The small network runs beside it** in every cell, under the same text and code: Q1 is a difference between sizes, the earlier
  records have one from-scratch initialisation per draw and no scores per threshold, and records of another addendum are not
  pooled. It costs a fifth of the large one. Its cells that earlier experiments hold (draws 0 to 2, native initialisation, U
  and null) must give E27d's records again to the last digit; the tables say so cell by cell.

**Saved networks.** All 125 saved networks on the machine are the small one: none fits the large one. For the SMALL network
these are used as they lie, by SHA-256: U seeds 0, 1 (`macula/transfer_by_trees/build/weights/tbt__tbt_U_g1lumen_units_inner__octa500_3m__unet__s{0,1}.pt`),
null seeds 0, 1 (`macula/transfer_by_trees/verify/work/trainings/null2_octa500_3m_s{0,1}.pt`), random curves seeds 0, 1
(`eval/weights/nullcurves__octa500_3m__unet__s{0,1}.pt`). Their seed 2 is not used: the large network has seeds 0 and 1 only,
and the two sizes are read like against like.

## 4. The test

OCTA-500 3 mm (`octa500_3m`), Dice against the large-vessel strokes, scored on the validation eyes 10441 to 10450, all ten and
nothing else. The guard is the first test's `fd_guards.py`, unchanged (same SHA-256); the test parts are not opened, listed or
scored. No network that saw a real label is written to disk. No ROSE image is loaded at all.

## 5. Starts, seeds, labels, rates

**Kinds of simulated set, each with its second draw (item 10):**
- **this project:** U (`tbt_U_g1lumen_units_inner`) and its null set (`null2_U_g1lumen_units_inner`): the same 24 eyes and
  trees, the bed, the added traits and the noise drawn again. Label: large, cut by lumen.
- **random curves (12 hours only):** `null_curves` (seed 20261203, 300 pictures) and a second draw made first with
  `make_null_set.make(out, 300, seed=20261204)` into the experiment's own folder (about 3 minutes, no training). A second draw
  of curves is 300 new pictures: there are no eyes to keep.

**Pre-trainings to make first** (the harness's recipe unchanged: 2,000 steps, peak 0.002, batch 4, windows of 96 px, the first
nine tenths of the set to train on, the last tenth for the threshold, one thread). **Seeds 0 and 1 for every set and both sizes**
(item 16). Large: U_s0, null_s0, U_s1, null_s1 (6 hours); curves_s0, curvesB_s0, curves_s1, curvesB_s1 (12 hours). Small:
curvesB_s0, curvesB_s1 (12 hours). They go through `train.run_and_score` with `train.save_record` replaced for the call (or the
tree check's direct route), NOT through `experiments.simulated`, which opens the records of its tag in `eval/runs`. Records and
networks lie in the experiment's folder; these networks have seen simulated pictures only.

**Training from scratch: two initialisations for every draw of the labelled images** (items 12, 13).
- `scratch`: the harness's own initialisation under the seed 100 + draw (for the small network the earlier experiments' runs).
- `scratch_b`: an untrained network of the size, built under the seed 7000 + draw, written to a file whose SHA-256 stands in
  the plan and handed in as a start at the same rate. It has seen no picture. This is the only way the cell gives another
  initialisation while the windows (seed 100 + draw) stay those of every other arm of the draw.

**Labels.** k = 5 on SIX draws of the labelled images (0 to 5); k = 1 on four draws in 6 hours, six in 12. Draws 3, 4, 5 are
`datasets.few_label_draw` with those numbers (the harness's rule, computed here from `eval/splits.json` alone:
`design_a/draw_ids.py`, `draw_ids.json`; draws 0 to 2 come out as the splits file lists them). At k = 1 the six draws are six
different eyes (10374, 10377, 10375, 10417, 10336, 10404); at k = 5 they hold 26 different eyes of 30. All lie in the training
part. The cell's check 'draws 0 to 2' is replaced in this experiment's copy by 'the draws and identifiers of the plan block';
the guard itself needs no change. Why six: the draw is the unit of every interval, and with three draws the interval is 4.3
standard errors wide on each side, with six 2.6.

**Rate and steps.** Every arm that is read against scratch: 0.002 (`fast`), 500 steps at k = 1, 600 at k = 5, the harness's
warm-up and cosine, batch 4, windows of 64 px, seed 100 + draw. `fastlong`: training from scratch with twice the steps (R6).
`slow` (12 hours, Q2 only): the eight pre-trained starts at 0.0003, no from-scratch run.

## 6. Blocks, order, minutes, and what is cut

Planned seconds per job. Large: 165 (k = 1), 195 (k = 5); twice the steps 305, 365; a pre-training 21 minutes. Small: 40, 46;
twice the steps 68, 80; a pre-training 4 minutes. From the scout: 0.579 s per step at 96 px and 0.287 s at 64 px for the large
network (one thread, load 2.2 to 3.5), E27d's medians for the small one. The scoring of the large network was not timed: 15 to
23 s per job are my estimate (a whole picture costs about two steps' worth of time).

| block | what | trainings | planned min | sum |
|---|---|---|---|---|
| B0 | planted tests; one planted cell (small, scratch, 0.002, k = 5, draw 0: E27d's record again) | (1, a cell of A5a) | 2 | 2 |
| P1 | pre-train the large network: U_s0, null_s0, U_s1, null_s1 | 4 | 84 | 86 |
| Z1 | no label: the four large and four small starts on the validation part (own threshold; threshold from the 140 real training eyes) | 0 | 8 | 94 |
| A5a | k = 5, draws 0-2, 0.002, both sizes: scratch, scratch_b, U_s0, U_s1, null_s0, null_s1 | 36 | 72.3 | 166 |
| L5 | k = 5, draws 0-2: scratch with twice the steps, both sizes | 6 | 22.3 | 189 |
| A5b | k = 5, draws 3-5, as A5a | 36 | 72.3 | 261 |
| A1a | k = 1, draws 0-2, as A5a | 36 | 61.5 | 322 |
| A1b | k = 1, draw 3 | 12 | 20.5 | **343** |
| | **the 6 hours end here: 4 pre-trainings + 126 trainings, 343 of 360 minutes** | | | |
| P2 | make the second curve set; pre-train large: curves_s0, curvesB_s0, curves_s1, curvesB_s1; small: curvesB_s0, curvesB_s1 | 6 | 96 | 439 |
| Z2 | no label: the eight curve starts | 0 | 8 | 447 |
| C5 | k = 5, draws 0-2, 0.002, both sizes: the four curve starts | 24 | 48.2 | 495 |
| S5 | k = 5, draws 0-2, 0.0003, both sizes: the eight starts (project and curves), no scratch | 48 | 96.4 | 592 |
| A1c | k = 1, draws 4, 5, as A5a | 24 | 41 | 633 |
| L1 | k = 1, draws 0-2: scratch with twice the steps, both sizes | 6 | 18.7 | 651 |
| C1 | k = 1, draws 0-2, 0.002, both sizes: the four curve starts | 24 | 41 | **692** |
| | **the 12 hours end here: 10 pre-trainings + 252 trainings, 692 of 720 minutes** | | | |

**The cut, fixed in advance.** The order of the table is the order of what is kept. The budget is 360 (or 720) minutes of jobs:
the wall seconds of every process of the queue that had PyTorch loaded, whatever its end. Before a block starts, its planned
minutes are added to the minutes spent; over the budget, that block and every later one are NOT RUN. Nothing is run in another
order to mend a cut and nothing is added. Within a block the cells of one draw run together, the large and the small network's
cells of a draw side by side. A reading at a k needs three whole draws at both sizes; the number of draws stands beside every
number. The margin is thin (5 % and 4 %): on a slower machine A1b, then A1a go first (6 hours), C1, then L1 (12 hours); the
k = 5 reading of Q1 is safe after 261 minutes.

One process at a time at nice 5, one thread, 6 GB of address space; 600 s per job for a cell, 30 minutes for a pre-training. The
queue starts a job only while no other queue of trainings is seen, kills nothing that is not its own, and leaves the weight of
its scheduling group alone (item 16). **If the first large from-scratch cell (k = 5, draw 0) has a loss that is not finite, the
queue ends there** and the coordinator is told: no rate is changed inside the experiment.

## 7. The rules of reading (to be fixed before the first training)

Computed by a table maker and a second time by separate code; the table maker writes its own SHA-256 into its output. Every
word is printed by the code. No number is formed across k. No composite.

**The numbers.** S(n, a, r, k, d): mean Dice over the ten validation eyes of the run with network n (small, large), start a,
rate r, on the k images of draw d, at the threshold of the harness's rule on its own grid. Scr(n, k, d): the mean of S over
`scratch` and `scratch_b`. P(n, r, k, d): the mean of S over the four starts of this project (U_s0, U_s1, null_s0, null_s1);
C the same for the four curve starts. The unit of every interval is the DRAW of the labelled images: seeds are averaged inside
a draw. For n draws: mean m, standard deviation s (n - 1), standard error s / sqrt(n), half width h = t x standard error with
t = 2.571 (six draws), 3.182 (four), 4.303 (three). The floor is 0.010, as in the earlier addenda.

- **R1, the gain at one size.** G(n, k, d) = P - Scr at 0.002. **gain** if m - h > 0 and m >= 0.010; **cost** if m + h < 0 and
  m <= -0.010; otherwise **no gain or cost shown**, with the interval m - h to m + h beside it. The four starts against the same
  from-scratch runs are ONE finding (item 16).
- **R2, Q1.** DD(k, d) = G(large, k, d) - G(small, k, d): the same labelled images and windows at both sizes. **Worth more with
  the large network** if (1) m - h > 0, (2) m >= 0.010, (3) each of the four starts by itself (U_s0, U_s1, null_s0, null_s1:
  its own gain at the large size minus its namesake's at the small size, mean over the draws) has that sign, and (4) R6 does not
  speak against it. **Worth less** with the signs turned. Otherwise **no change of the gain shown**, and beside it the interval
  and the sentence 'this design could tell a change of h (or of a point, whichever is larger) from none'. Never 'the gain does
  not change'.
- **R3, two draws of one set, per kind and size.** N(k, d) = mean of the null set's two trainings minus mean of the first
  draw's two. **The draws differ** if m - h > 0 or m + h < 0, |m| >= 0.010, and the two differences seed by seed (s0 against s0,
  s1 against s1) have one sign and lie closer to each other than their mean lies to zero. Otherwise **no difference shown
  between the draws**, with the larger of h, the floor and the distance of the two seed-by-seed differences beside it. The words
  'washed out' and 'one draw is enough' are not used (item 15).
- **R4, Q2 (12 hours), per rate.** K(r, k, d) = P - C for the large network. Its spread from the draws of the SETS, like against
  like: K is a difference of two means of two draws each, so its standard error is half the root of N_P^2 + N_C^2 (the two null
  differences of R3), with two degrees of freedom at most (one null pair per kind): h_sets = 2.15 x root(N_P^2 + N_C^2). **The kinds differ at that rate** if
  |m| > h_sets, |m| > h (over the three draws of the labelled images), |m| >= 0.010, and the difference has that sign with seed
  0 alone and with seed 1 alone. Otherwise **no difference shown between the kinds**, with the largest of h_sets, h and the floor
  beside it. **After five labels:** 'the kinds differ' only if both rates say so with one sign; 'it depends on the rate' if one
  does; 'no difference shown' if neither. The same table for the small network stands beside it; K(large) - K(small) is printed
  with its interval and gets no word. One null pair per kind: every sentence carries 'one second draw of each kind'.
- **R5, no label.** One number per pre-trained network, at its own threshold and at the threshold from the 140 real training
  eyes. Printed for both sizes. Words only with 12 hours: **stands apart with no label** if the lowest of the four readings of
  this project lies 0.010 or more above the highest of the four of the curves, in both readings, at that size.
- **R6, is training from scratch trained out?** (a) From the record: the mean loss of the last 50 steps of every large
  from-scratch run is at most 0.05 above that of the small network's run of the same draw, k and initialisation kind (the same
  windows). (b) By more steps: E(n, k) = mean over draws 0 to 2 of S(scratch, twice the steps) - S(scratch). **Trained out** at
  that size and k if (a) holds for every run and E < 0.005. Otherwise every gain at that size and k carries **AGAINST A
  FROM-SCRATCH ARM THAT IS NOT TRAINED OUT**, with E beside it. For R2: if |E(large) - E(small)| is half of |DD| or more, the
  word of Q1 is replaced by **the gain changes with the size, and so does what more steps give training from scratch: not told
  apart**.

**Marks that stand beside a word and decide nothing:** OTHER WORD ON THE WIDER GRID; OTHER WORD AT EACH RUN'S BEST THRESHOLD
(every run read at the threshold that is best for it on the validation eyes, from the kept counts: it takes the threshold rule
out of a difference); THIN (a word that one of the ten readings without one validation eye does not give); NEAR (no word, but
one of those ten gives it).

**Descriptions printed for every cell, fixed here:** the values per draw; each start by itself against each initialisation; what
the two initialisations lie apart (root mean square over the draws, per size and k); what the two seeds of a pre-training lie
apart; the threshold chosen and what each run loses to it; the loss at the end; the labelled share of the k images and the
share each run marks; ceilings. Agreeing counts ('six of six draws') are printed and are not called confirmations (item 12).

**Unchanged from the earlier addenda:** nothing is mended after the fact (a failed run is run again from its start and gives
the same record; no seed, start, k, draw, rate or rule is exchanged or added); a network with a ceiling is named and its score
stands; no rate is chosen by a validation score; a draw with a missing cell does not count at that k for either size.

## 8. What is kept

The harness's record and what the E27d cell adds (the loss of every step, the output check, the wider grid, code and addendum
hashes), and new: **for every validation eye and every one of the k trained images the counts of true positives, false
positives and false negatives at every threshold** of both grids and of 0.01 to 0.99 in steps of 0.01 (numbers, no picture,
no array of outputs); the network's name and parameter count in the record and in its name; the kind of initialisation and its
seed; seconds per step and the load average at start and end. For a pre-training: its record, the loss of every step, the
network (simulated pictures only), its SHA-256. No network that saw a real label is written.

## 9. The resolution, from the spreads that were measured

All from the small network on this validation part (scout, section 3.1); what the large network scatters is not known.
- **Q1, five labels, six draws:** 'start minus scratch' has a standard deviation over the draws of 0.005 to 0.009 at 0.002.
  For the difference of two such gains on the same images I take 0.005 to 0.013, so a standard error of 0.002 to 0.005 and
  h = 0.005 to 0.014. The small network's gain there is 0.020 to 0.023: a halving or a gain half as large again can be told from
  none; a change by a quarter cannot.
- **Q1, one label:** standard deviation 0.009 to 0.013, for the difference 0.009 to 0.018. Four draws (6 hours): h = 0.014 to
  0.029, against a gain of 0.028 to 0.032: only a change of half the gain or more. Six draws (12 hours): 0.009 to 0.019.
- **Two draws of one set (R3):** the interval over six draws is narrow (the small network's differences per draw scatter by
  0.0003 to 0.0023); what binds is the floor. A difference of a point is seen, one of 0.4 of a point (E27d's limit) is not.
- **Q2 (R4):** h_sets = 2.15 x root(N_P^2 + N_C^2). With N_P of 0.0005 to 0.0016 (E27d) and N_C of 0.003 to 0.006 (a guess from
  what two seeds of the curves lie apart, 0.0024 to 0.0058): 0.007 to 0.013. About a point, and it rests on two degrees of
  freedom. For scale: this project's set minus random curves was +0.002 to +0.010 at 0.002 and about +0.02 at 0.0003 for the
  small network with one label (E27c). A difference like the first is under the resolution; one like the second is not.

## 10. Items 10, 12, 13, 15, 16 of `FOR_THE_FINAL_COMPARISON.md`

- **10: met in part.** Every kind that is compared has its null set (this project's: the null set; curves: a second draw).
  'Start minus scratch' is given for both draws of this project's set, U never stands alone. NOT met: 'better three' (one null
  per kind, so two degrees of freedom and a resolution of about a point for Q2); the earlier set of the same recipe on other
  eyes does not stand beside U at the large size, so the floor of this project's kind comes from a re-draw that keeps the
  eyes; the earlier simulator is left out because it cannot have a null set. The two nulls are not the same kind of re-draw
  (the curves' is all new pictures, this project's keeps eyes and trees).
- **12: met.** Twelve from-scratch trainings per size at five labels (two initialisations on each of six draws), eight at one
  label (twelve with 12 hours); no agreeing count is called a confirmation.
- **13: met but for one thing.** Two initialisations per draw (not three); 'no difference shown' and never 'does not differ';
  counts at every threshold kept; the from-scratch arm tested for being trained out at the one rate at which a gain is read.
  Giarratano is not used, so its ten draws and shares do not arise; the labelled and the marked share are printed all the same.
- **15: met.** R3 gives the word with its resolution, for a second kind of set (curves) and a second size.
- **16: met.** Seeds 0 and 1 for every set at both sizes; a mean over draws against the standard error of that mean, a
  difference of set means against null differences of set means; counts per threshold; four starts against the same scratch
  runs are one finding; the table maker's SHA-256; scheduling weights untouched.
- **Item 7 (not one of the five, but it binds a gain): NOT met.** A gain is read at 0.002 only. What the reading loses: whether
  the size changes the gain at the rate that protects a pre-trained network (0.0003). Every sentence of Q1 carries 'both arms at
  0.002'. Q2, which needs no from-scratch arm, is read at both rates.

## 11. What this design cannot say

- Anything about networks of the size the field uses (ten to thirty million parameters), about another architecture, or about
  a size between: one step in width, a factor of nine.
- Anything about capillaries. The one clean test asks for LARGE vessels; whether this project's capillary beds are worth
  anything to a network is asked by no clean validation part.
- Whether the pre-training recipe of the small network (2,000 steps on 87 pictures at 0.002) suits a network nine times as
  large. If the large network is over- or under-trained on the simulated pictures, 'worth less' can be the recipe's doing. Its
  loss and its reading with no label stand beside; nothing is tuned.
- Anything at twenty labels, on Giarratano or ROSE-1, at a gain's low rate, about the earlier simulator, or about three or more
  draws of a set.
- More than ten validation eyes of a provisional copy with a fifth diseased eyes give; it is the validation part, to be
  confirmed once on the test part with rules fixed first.
- With 6 hours: nothing about which pictures (Q2), and one label only to within half the gain.
- Nothing about time: the large network costs five times the small one per step, and no arm is matched for it.

## 12. A second thread

No. It bought 1.2 to 1.8 times while two or three other processes were busy, less at 96 px (1.2 to 1.4), where the
pre-trainings are. It takes a processor from the other work on a machine of four. A two-thread run is another training than
the one-thread run of the same seed, so the small network's cells would no longer be the earlier experiments' records and the
planted cell could not tie this copy of the code to them; and whether a two-thread run gives itself again to the last digit
(what every independent check has used) was not measured. If the coordinator wants it all the same: for every training of
BOTH sizes or for none, fixed in the addendum, after a check that one two-thread cell gives its record twice.

## 13. Open decisions for the coordinator

1. 6 hours (Q1 alone) or 12 (Q1 and Q2): a budget of 360 or 720 minutes of jobs in the addendum.
2. Twenty labels for Q1 (118 minutes) in place of S5 and C1 (137 minutes)? Then Q2 is read at 0.002 only and its sentence
   carries 'at one rate'.
3. The numbers that are mine and could be others: the floor 0.010; 'trained out' as less than 0.005 from twice the steps and a
   loss within 0.05; the seeds 7000 + draw and 20261204; six draws.
4. The earlier set (eyes 6301 to 6324) as a third draw of this project's kind at the large size: two pre-trainings (42 minutes)
   and about 48 minutes of cells at five labels; in neither size as written.
5. One thread, as proposed.
6. Whether the new draws 3 to 5 of the labelled images may be used (they need one check of the cell's copy changed and are
   listed by identifier in the plan).

## 14. What I checked myself

- The parameter counts: 459 c^2 + 50 c + 1 gives 118,305 (c = 16) and 1,059,937 (c = 48).
- The draws: my copy of the harness's rule gives draws 0 to 2 of `eval/splits.json` for k = 1, 5, 20, and draws 3 to 5 inside
  the training part with no validation eye (`draw_ids.json`).
- The cell: `fd_core._check_numbers` holds the network name, the draws 0 to 2, the two variants and one thread; `fd_plan.NET`
  and the record names hold `unet`. These are what the experiment's copy has to change, each as a declared change.
- The six saved small networks named in section 3 are there; `make_null_set.make(out, n, seed)` takes a seed.
- From E27c's answer: the gains of random curves at 0.002 (+0.020 / +0.026 at one label, +0.017 / +0.022 at five) and this
  project's set minus curves at both rates, for the scale of section 9.
- Not checked: the scout's timings (taken as they are), the time of scoring for the large network, anything on a real picture,
  and that both sizes see the same windows within a draw (the scout's reading of `train.fit`; a planted test of the experiment
  has to show it, because R2 and R6 lean on it).
- Nothing was refused by a safeguard of the service during this stage.
