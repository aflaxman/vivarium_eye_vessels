# Experiment 3D-1, stage S: the report

Written at 06:07 UTC on 6 December 2026, for the owner of the project. The clock was read when this file was built.

This is the report of stage S, the simulated half of the first experiment in three dimensions. Its rule was fixed in writing before any run of the experiment was trained: a protocol (version 2) and two addenda. Where they differ, the later text holds. One thing came before two of the three texts: a trial of the scoring code, with a network of 20 steps, had read one scan of a test eye four minutes before addendum 1 was fixed (section F, item 1). Every number below comes from a file of the experiment or from a fixed text, and each table names its file and its keys. The scores and the losses come from files that were frozen by digests when the training queue ended; the words were made from them by code that had been fixed by digests beforehand. The report holds numbers only: no picture of a volume, no array and no label.

## A. IN BRIEF

**What was asked.** Does a small 3D network, taught the lumen (the inside of a vessel) and the vessel kind of every voxel of simulated OCTA volumes, find them better than rules without learning, also under depth physics of a form it never saw?

**What the rule answers.** All seven rows have the same word: `not decided: not trained out`. One reason: arm R, the main network, which every row reads, was not trained out. In plain words it was still learning. That is short for what was measured: a new training of R from its first step, with twice the steps, its schedule stretched and its windows drawn anew, ended with a loss more than 5 % lower (5.26 %), from 2,000 to 4,000 steps and again from 4,000 to 8,000. The rule, fixed before any training, gives no word from such an arm. There is no pass and no fail. How many steps would be enough is not known; the guard did not measure it.

**The five questions.**

- S1: whether the network finds more than the best rule is open.
- S2 (with S2x): whether physics that it never saw costs the network is open.
- S3: whether the stack as built teaches a shortcut is open.
- S4 (with S4-K): whether eyes teach more than tubes with 10.6 % more class voxels than the eyes is open.
- S5: whether a volume shows more than a picture is open.

**What ran as it was fixed.** The training queue ran once, to its end, and nothing was cut. Two separate scorers agreed on every score that a test reads. The results were frozen by digests. The code that makes the words was fixed before the queue's first job on the test eyes; it was written twice, and the two wrote the same file (sections D.6 to D.9).

**What is spent.** The queue scored 42 of the 50 trained networks on the two test eyes, each once, and the scores are printed (the eight others are twins that only the guard reads; they have no scores). The two eyes are no longer unseen for anything that follows. A trial of the scoring code had read one scan of a test eye before any training (section F).

**What follows by the texts.** The fixed texts name no further training. The truth volume may be written in any case; the stack as built, never. A volume with random physics and a signal volume are not earned: the rule's table asks a pass of S2 for both, and S2 has no pass. On the stage on real volumes the texts can be read two ways. The coordinator has ruled that the harder reading holds until the owner decides: no stage on real volumes is started on the weights of this experiment (section H).

**Reach.** Simulated volumes with assumed depth physics, on eight prototype eyes. Nothing about real volumes.

## THE WORDS OF THIS REPORT

Each word is said once here. Section B says how the experiment was built.

- **Volume, A-scan, sample, voxel.** A volume is a block of 304 x 304 places in the plane (A-scans) and 16 steps of 12.5 um in depth (samples). A voxel is one sample of one A-scan: “A voxel is 9.87 x 9.87 x 12.5 um.” (protocol, 3.1). The 16 samples are counted from the inner surface of the retina down to 200 um.
- **Lumen.** The inside of a vessel, where the blood is.
- **Class voxel.** A voxel that counts as vessel: “In a draw, a voxel is a class voxel when at least half of its volume is lumen, or when the centre line of a piece passes through it” (protocol, 3.1). In plain words: a voxel that is at least half lumen, or that the centre line of a vessel passes through. A class voxel that the scan could not show is left out of every count.
- **Depth physics, family, tail.** How a vessel looks along depth in a scan: how wide its signal is, the false signal that it leaves below itself (its tail), the grain, the noise. A family is one set of forms for this. All forms are assumed: nobody has measured them on a clinical device.
- **Arm.** One way of teaching the network: which volumes it is taught on. There are eight. R, the main arm, is taught on eyes in the random family, where the depth physics is drawn anew for every scan. H is taught on eyes in the held family, the family of the test; it is the ceiling. N is taught on tube fields in place of eyes (section C, row S4, says what a tube field is). Z is taught on eyes in the stack as built, the control family. X is taught on eyes in the fixed family, one physics. R0 is R with no tail in half of its scans. 2D-V and 2D-P are networks in two dimensions, the 2D references: 2D-V sees the largest value over the 16 samples of R's volumes, 2D-P the instrument's own picture of the same scans.
- **Seed.** One training of an arm. Three seeds (0, 1, 2) are three trainings that differ in their random numbers alone.
- **Step, loss, rate, schedule.** A step is one change of the network's weights in training. The loss is the number that training makes small; a lower loss means that the network fits its training volumes better. The rate is the size of a change. It rises over the first 5 % of a training and then falls to 1 % of its top; that course is the schedule. So every training ends with its rate at 1 % of the top, whatever its length.
- **Twin.** A new training of an arm from its first step: seed 0 again, the same volumes, twice the steps, the schedule stretched over them, and windows drawn anew. It is not the first training watched for longer (section THE GUARD says more).
- **L.** How well a method's marks agree with the class voxels of a volume, as a Dice score from 0 to 1. It is given in three rows: all vessels, wide vessels (arteries and veins), capillaries.
- **U.** The same score, counted only in the voxels that lie under another vessel: where the tail of the vessel above may lie.
- **K2 (and K3, Kv).** Artery or vein. At the places of wide vessels a method must choose one of the two; K2 scores that choice at the pixels of the plane, in two forms (all vessels; without the largest vessel of each kind). K3 is the same at voxels and Kv gives every vessel one vote; no row reads them.
- **P.** The answers of a method projected to a picture, scored against three 2D labels (lumen, large vessels, capillaries).
- **The seven rules.** Seven methods without learning that mark lumen: a threshold; a smoothing and a threshold; a vessel filter; 'stands out from the largest value above'; 'not the same as the sample below'; a rule with two levels; a rule that thins. Their numbers were set on eye 6006. Beside them stands a floor that reads no volume, the prior by sample.
- **Row.** One question of the rule's table, with its test: S1, S2, S2x, S3, S4, S4-K, S5. The fixed texts also call it a reading.
- **Difference, d_i, margin, bound.** For two arms and a score, d_i is the score of seed i of the first less the score of seed i of the second. A test asks whether the three d_i count at a margin m (all above 0, their mean above m and above twice their standard deviation), stay at or below a bound b, or lie within b of 0. Anything else is not decided.
- **The making.** The code that turns the frozen scores into the words of the rows. It was written twice. Making 1 is the one that is quoted; making 2 wrote the same bytes.
- **The gate, the queue, the freeze.** The gate checked the volumes and the code before any training. The queue ran every training and every scoring in a fixed order. The freeze wrote the digest of every result when the queue ended.

## THE GUARD 'TRAINED OUT'

This section is the centre of the report. The guard gave every row its word.

### What the guard asks

A network that is still learning cannot be held fairly against another network. If two networks are compared after the same number of steps, the gap between them may only show how far each has come. So the rule asks, before it reads any difference: has each network finished learning?

It asks it in this way. Each arm is trained a second time: seed 0 again, with the same volumes, but with twice the steps. This second run is the twin. Both runs are then measured on the same fixed set of 64 windows of the arm's own training volumes. If the twin's loss is more than 5 % lower, the arm is not trained out.

The protocol's words (4.2):

> “Trained out (amendment A10). A difference between two arms after the same number of steps can be a difference in how far each has come. So every arm from which a difference is read has a twin: seed 0 again, the same data and the same schedule stretched to 4,000 steps.”

> “The line, fixed now, reads the training side only: the lumen loss on a fixed set of 64 windows of the arm's own training volumes (drawn once with the generator seeded [arm, 99]; no changes of the values). An arm is trained out at 2,000 steps when the twin's loss on that set is not below 0.95 times the loss of seed 0.”

So the guard reads one number for an arm: the loss of the twin over the loss of seed 0, the ratio. The arm is trained out when the ratio is 0.95 or more: when the training with twice the steps ended with a loss at most 5 % lower. What the loss is, addendum 2 says (1.6): “The loss of "trained out" is the mean, over the batches in the order drawn (32 of two windows; 16 of four for a 2D reference), of the lumen loss as the training computes it. A run of 8,000 steps has the generator [arm, seed, 8000].”

**What a twin is.** A twin is not the first training watched for longer. It is a new training from its first step. Three things follow from the fixed texts; the training code and the records show them.

- *Each number of steps is a training of its own, with its own schedule.* The protocol (4.2): “AdamW, weight decay 1e-4, rate 2e-3 with 5 % linear warm-up and cosine decay to 1 %.” The rate is the size of a change of the weights; it rises over the first 5 % of the steps and then falls to 1 % of its top. 'The same schedule stretched' means that this course runs over the twin's own number of steps (`harness/train.py`, the function `rate_factor(step, steps)`). So every run ends with its rate at 1 % of the top, whatever its length.
- *The weights at the end are the ones that count.* “The last weights are used: no early stopping, no choice among weights.” (4.2).
- *A twin draws other windows than the run that it is held against.* The protocol's table for the builders (12.6) names the generator of the windows: “`numpy.random.default_rng([arm, seed])`; a run with 4,000 steps `[arm, seed, 4000]`; the fixed set of 64 windows for "trained out" `[arm, 99]`”. The last sentence of the quote of addendum 2 above adds the run of 8,000 steps. The records say the same: for arm R the key `generator_seed` is `[0, 0]` in the run of 2,000 steps, `[0, 0, 4000]` in the run of 4,000 steps and `[0, 0, 8000]` in the run of 8,000 steps (`harness/runs/R_s0/record.json` and the records of `R_s0_4000` and `R_s0_8000`).

So the guard holds two whole trainings against each other. 'Still learning' is short for this: trained anew with twice the steps, the arm's loss ended more than 5 % lower. The guard does not say how many steps would be enough. It did not measure that, and no file holds it. This report offers no cause for any ratio.

The guard reads the training side alone: “No score on a threshold or test field enters this decision.” Nothing of the threshold eye 6006 and nothing of the test eyes 6007 and 6008 enters it.

**One thing the text says shortly, and every word rests on it.** The text names the line for 2,000 steps. Of 4,000 steps it says only this: “A twin with 8,000 steps of seed 0 then says whether 4,000 was enough; if it was not, the word of the reading is "not decided: not trained out".” The queue held the twin of 8,000 steps to the same line, against the run of 4,000 steps of seed 0. That is a reading of a short text. A third hand that computed the guard again from the fixed texts read it the same way before it opened a record (`report/third.json`), and the coordinator knows no other reading. But the place is none of the 64 places of section G, the coordinator's amendment on the silences does not decide it, and the harness's list of departures has no entry for it (section F, item 30). By this reading arm R was not trained out at 4,000 steps, and with it no row has a word of a test.

### Why the guard stood before any training

An earlier experiment of this project, in two dimensions, could not be read for this very reason. The coordinator's amendment A10, written on 5 December 2026 at 01:20 UTC, says: “In E35 a comparison of a pre-trained start with training from scratch could not be read, because the from-scratch arm was not trained out and its best rate differed with the size of the network.” It therefore asks: “'trained out' is asked of EVERY arm from which a difference is read, the pre-trained ones too (the same arm with twice the steps beside it), at every rate that is read, with the line fixed now”.

The protocol took this up and fixed the line before anything was trained: “Nothing was trained when this text was fixed: no training had been started and no volume had been made.” (protocol, its head; fixed at 02:23 UTC on 5 December 2026). The queue started at 13:05 UTC on the same day.

The protocol also said beforehand what it did not know about the line (section 11, 'Not checked'): “"Trained out" by the loss on 64 windows has not been tried; whether a line of 0.95 is too strict or too lax for a 3D training is not known.” The report quotes this as a limit that was written before any training. It does not argue that the line was too strict or too lax, and the word stands as the rule gives it. Who had read the rule of the guard before it was fixed is said in section E, limit 15.

### The arms, and which rows read them

The guard is asked of eight arms. The protocol names seven (“This is asked of R, H, N, Z, X, 2D-V and 2D-P.”); addendum 1 adds the eighth: “R0 is held to "trained out" like every arm (4.2), by its twin.” (A.12).

| arm | what it was taught on | rows that read it | word at 2,000 steps | trained again with 4,000 steps on three seeds | word at 4,000 steps |
|---|---|---|---|---|---|
| R | the random family, eyes 6001 to 6005 (the main arm) | all seven: S1, S2, S2x, S3, S4, S4-K, S5 | `not trained out` | yes | `not trained out` |
| H | the held family, the family of the test, eyes 6001 to 6005 | S1, S2 | `trained out` | yes | `not trained out` |
| N | the random family, tube fields 7001 to 7005 | S4, S4-K | `not trained out` | yes | `trained out` |
| Z | the stack as built (the control family), eyes 6001 to 6005 | S3 | `not trained out` | yes | `trained out` |
| X | the fixed family (one physics), eyes 6001 to 6005 | S2x, S3 | `not trained out` | yes | `trained out` |
| R0 | as R, with no tail in half of its scans | none (its scores stand beside R's) | `trained out` | no | no entry |
| 2D-V | 2D: the largest value over the 16 samples of R's volumes | S4-K, S5 | `trained out` | yes | `trained out` |
| 2D-P | 2D: the instrument's own picture of the same scans | none (it stands beside S4-K and S5) | `trained out` | no | no entry |

Keys: `harness/runs/trained_out.json` -> `at_2000`, `at_4000` -> arm -> `word`. The rows of an arm are those of `reading/records/FORMAT.md`, 2.4.

### The losses, the ratios and the words of every arm, beside the line

File: `harness/runs/trained_out.json`, written 2026-12-06T01:48:27Z. Every loss, ratio and word is copied from it; the line is its key `line`, 0.95. The three columns marked 'computed' were worked out here from the digits of the file. Losses and ratios have six decimals, so that no ratio reads as lying on the line or on its other side, and so that two ratios that differ do not read as one.

| arm | steps: n to 2 n | loss after n steps | loss after 2 n steps | ratio | line | ratio less line (computed) | the loss fell by (computed: 1 less the ratio) | for the word to turn, the loss after 2 n steps would have had to be (computed) | word |
|---|---|---|---|---|---|---|---|---|---|
| R | 2,000 to 4,000 | 0.332826 | 0.315319 | 0.947398 | 0.95 | -0.002602 | 5.26 % | 0.27 % higher | `not trained out` |
| H | 2,000 to 4,000 | 0.360137 | 0.346419 | 0.961908 | 0.95 | +0.011908 | 3.81 % | 1.24 % lower | `trained out` |
| N | 2,000 to 4,000 | 0.409207 | 0.387000 | 0.945731 | 0.95 | -0.004269 | 5.43 % | 0.45 % higher | `not trained out` |
| Z | 2,000 to 4,000 | 0.330502 | 0.311326 | 0.941980 | 0.95 | -0.008020 | 5.80 % | 0.85 % higher | `not trained out` |
| X | 2,000 to 4,000 | 0.350518 | 0.331000 | 0.944318 | 0.95 | -0.005682 | 5.57 % | 0.60 % higher | `not trained out` |
| R0 | 2,000 to 4,000 | 0.327650 | 0.313365 | 0.956400 | 0.95 | +0.006400 | 4.36 % | 0.67 % lower | `trained out` |
| 2D-V | 2,000 to 4,000 | 0.376142 | 0.364920 | 0.970168 | 0.95 | +0.020168 | 2.98 % | 2.08 % lower | `trained out` |
| 2D-P | 2,000 to 4,000 | 0.283875 | 0.275659 | 0.971057 | 0.95 | +0.021057 | 2.89 % | 2.17 % lower | `trained out` |
| R | 4,000 to 8,000 | 0.315319 | 0.298737 | 0.947412 | 0.95 | -0.002588 | 5.26 % | 0.27 % higher | `not trained out` |
| H | 4,000 to 8,000 | 0.346419 | 0.327083 | 0.944184 | 0.95 | -0.005816 | 5.58 % | 0.62 % higher | `not trained out` |
| N | 4,000 to 8,000 | 0.387000 | 0.369768 | 0.955473 | 0.95 | +0.005473 | 4.45 % | 0.57 % lower | `trained out` |
| Z | 4,000 to 8,000 | 0.311326 | 0.295922 | 0.950522 | 0.95 | +0.000522 | 4.95 % | 0.05 % lower | `trained out` |
| X | 4,000 to 8,000 | 0.331000 | 0.321025 | 0.969864 | 0.95 | +0.019864 | 3.01 % | 2.05 % lower | `trained out` |
| 2D-V | 4,000 to 8,000 | 0.364920 | 0.356587 | 0.977163 | 0.95 | +0.027163 | 2.28 % | 2.78 % lower | `trained out` |

Keys: `at_2000` and `at_4000` -> arm -> `loss_at_2000`, `loss_at_4000`, `loss_at_8000`, `ratio`, `word`. There is no entry at 4,000 steps for R0 and 2D-P: both were trained out at 2,000 steps and were not trained again.

![The ratio of every arm beside the line 0.95](figures/guard_trained_out.png)

The figure shows the same 14 ratios as the table (`report/tables/numbers.json`, entries 'trained: ...'). It holds losses of the training side only.

How near each arm lies to the line, in words:

- **Arm R**, which every row reads, lies below the line both times: 0.947398 at 2,000 steps and 0.947412 at 4,000 steps. Each lies 0.0026 below the line. Each time the training with twice the steps ended with a loss 5.26 % lower, where the line allows 5 %. For the word to turn, the twin's loss would have had to be 0.27 % higher, at either number of steps.
- **Arm H** lies above the line at 2,000 steps (0.961908) and below it at 4,000 steps (0.944184). The two words are of two pairs of trainings: the run of 2,000 steps with its twin of 4,000, and the run of 4,000 steps with its twin of 8,000.
- **Arms N, Z and X** lie below the line at 2,000 steps and above it at 4,000 steps. Z at 4,000 steps is the nearest of all 14 ratios: 0.950522, which is 0.000522 above the line. No row's word rests on it: the one row that reads Z, S3, reads R as well.
- **Arms R0, 2D-V and 2D-P** lie above the line at 2,000 steps, and 2D-V at 4,000 steps too.

The nearest ratio lies 0.000522 from the line (Z at 4,000 steps, on which no row's word rests); R's two lie 0.0026 from it. The losses stand in the file with sixteen digits, so no word hangs on the last digits of a loss. How far such a ratio moves from one training to the next is told, as far as the records hold it, in section D.1. No file says why a ratio is what it is, and the report offers no cause.

### What followed, step by step

1. **At 2,000 steps** four arms were not trained out: R, N, Z and X. The protocol says what then follows (4.2): “Where an arm of a reading is not trained out, the reading is not given a word from the runs of 2,000 steps: both of its arms are trained with 4,000 steps on three seeds, once, the rule of section 5 is applied to those, and the report gives both sets of numbers. A twin with 8,000 steps of seed 0 then says whether 4,000 was enough; if it was not, the word of the reading is "not decided: not trained out".”
2. **So six arms were trained again** with 4,000 steps on three seeds, once: R, H, N, Z, X and 2D-V. Each of them is an arm of a row that reads an arm that was not trained out (“Where an arm is not trained out at 2,000 steps, every arm of every reading that it enters is trained again”, `reading/records/FORMAT.md`, 1.4). R0 and 2D-P were not trained again: R0 enters no row, 2D-P is an arm of no row, and both were trained out. Their twins of 4,000 steps have no scores (“A twin of an arm that was not trained again has no scores.”).
3. **Every row is read at 4,000 steps**, because every row reads R (“`read_at_steps` is 4000 where an arm of the row has `not trained out` in `at_2000`, else 2000.”, FORMAT, 2.5).
4. **At 4,000 steps** the twins of 8,000 steps say that 4,000 steps were not enough for R and for H. N, Z, X and 2D-V are trained out there.
5. **So every row has the word of the guard.** FORMAT, 2.5: “Else, where the row is read at 4000 and an arm of the row has `not trained out` in `at_4000`: `word` is `not decided: not trained out`.” R is an arm of every row; H is an arm of S1 and S2 as well.

| row | its arms | of them `not trained out` at 2,000 steps | read at | of them `not trained out` at 4,000 steps | `word` |
|---|---|---|---|---|---|
| S1 | R, H | R | 4,000 steps | R, H | `not decided: not trained out` |
| S2 | H, R | R | 4,000 steps | H, R | `not decided: not trained out` |
| S2x | R, X | R, X | 4,000 steps | R | `not decided: not trained out` |
| S3 | R, Z, X | R, Z, X | 4,000 steps | R | `not decided: not trained out` |
| S4 | R, N | R, N | 4,000 steps | R | `not decided: not trained out` |
| S4-K | R, N, 2D-V | R, N | 4,000 steps | R | `not decided: not trained out` |
| S5 | R, 2D-V | R | 4,000 steps | R | `not decided: not trained out` |

Keys: `harness/runs/makings/making_1.json` -> row -> `trained_out`, `read_at_steps`, `word`.

The protocol's rule for this case, in the section on the reading (5): “Three guards hold for every reading. (1) Trained out (4.2): no word from arms that were not.”

### What the guard's word means for the numbers that follow

The texts ask that the report gives the numbers of both sets of runs, those of 2,000 steps and those of 4,000 steps (“The comparisons are given all the same.”, FORMAT, 2.5). Section C and the annex give them. **The guard gives these numbers no word.** Every table of scores and of differences stands under a sentence that says so. The report does not hold one arm against another, or an arm against a rule, in any sentence, and no table is ordered by a score. Under a word of the guard the coordinator's amendment A26 rules (points 14 and 18): “UNDER A WORD OF THE GUARD 'trained out' NO KEY OF THE ROW HOLDS A WORD OF THE READING”; “A row that is given no word shows no 'pass' anywhere.”; and “the report gives no summary word of a row under the guard, only its differences as numbers”.

What the word leaves open, and what the fixed texts say comes next, is section H.

## B. WHAT WAS DONE

**The question.** The protocol's own words (section 1): “Does a small 3D network that was taught the exact lumen and vessel kind of every voxel of simulated OCTA volumes find them better than rules without learning can, also when the depth physics of the test volumes is of a form it never saw?” Stage S is the simulated half. The second half of the question, real volumes, is stage R, which has not begun.

**The volumes.** A volume holds 304 x 304 A-scans over 3 mm at the fovea and 16 samples of 12.5 um in depth: 1,478,656 voxels. It is made from the vessel network of an eye by the project's model of an OCTA instrument, with no motion, six scans an eye. The truth of every voxel is drawn from the same network as tubes in space. 222 volumes were made, on 5 December 2026 between 12:09 and 12:24 UTC (`COORDINATOR.md`, the record of 13:06 UTC). Three things more about the grid (protocol, 2.2 and 2.4). The top of a volume is flat: “The inner surface is a plane in these networks, so the volume is flat at its top.” Nearly all vessels lie inside the 16 samples: “16 samples hold the vessels: 0.10 to 0.14 % of the capillary axis length of a field lies outside them”. And a scan is taken twice, with crossed scan directions, and the two are merged, as the device merges two.

**Which device the volumes stand for.** Addendum 1 (B.2): “The scans of stage S are made with the preset `angiovue_3mm`. The plan's first device is the AngioVue at 3 mm on its depth step of 12.5 um.” The same passage says that “what the commercial device does inside is not published”. So a volume of this experiment is a volume of the project's instrument model with assumed depth physics, and of no device.

**The families of depth physics.** How the signal of a vessel is shaped along depth is not known for a clinical device, so the experiment assumes it, in four families. *As built* is the stack of thin slabs as the instrument model computes them; it is a control. *Fixed* is one physics. *Random* draws its numbers anew for every scan. *Held* is kept for the test: it has forms that the random family never draws. The protocol says of the four (2.6): “All four are declared assumptions. None is a device's volume.” The ranges were held against one raw research volume and fitted to nothing: “The measured volume is a custom swept-source research system at 1040 nm, one healthy fovea. It is not a clinical device.” “Nothing is fitted to them. A range stays a declared assumption that was held against one volume.” (addendum 1, its head). That volume is cited there: “Data: Jie T, Ruiz Lopera S, Bouma BE, Uribe-Patarroyo N. OCTA mini-dataset: phase-unstable fovea. figshare, 2026, doi:10.6084/m9.figshare.30334420.v1.” “Only numbers of that volume are used; no picture, array or profile of it was opened for this addendum.”

**What is assumed, family by family.** This is the table of addendum 1 (E.2) for the three formed families, copied from the fixed text by the script that builds this report. Every entry is assumed.

| (addendum 1, E.2) | fixed | random | held |
|---|---|---|---|
| gathering | max | max | sum |
| W, um | 30 | uniform 9 to 40 | uniform 9 to 27 |
| law of a look | `lognormal` | `lognormal` | `weibull`, 2 pairs |
| plateau gain (the unit V) | 1.7414 | 1.7414 | 1.7047 |
| G, um | 12.8 | log-uniform 5 to 40 | log-uniform 5 to 40 |
| tail weight | by calibre, m = 1.6, c = 12.5 um | by calibre, m uniform 0.3 to 1.8, c log-uniform 7.5 to 100 um | 0.61 m for every source with a piece in reach, m uniform 0.6 to 1.4 |
| tail along depth | exp(-12.5 (s - s') / 930) | exp(-12.5 (s - s') / D), D log-uniform 15 to 3,000 um; none with chance 0.2 | none; times b(layer) |
| noise | Laplace, f = 1 | Laplace, f log-uniform 0.5 to 2 | `normal`, f log-uniform 0.5 to 2 |
| noise along depth | r = 0.6, p = 1.25 | r = 0 with chance 0.2, else uniform 0 to 0.9; p uniform 1 to 1.75 | as random, from the held scan's own draws |
| composition | largest value | largest value or sum, chance 0.5 each | sum |

In plain words, row by row. *Gathering* is how the thin cells of the instrument model (5 um each) are gathered into a sample of 12.5 um: by the largest value or by a sum. *W* is the width of a vessel's signal along depth. *The law of a look* and *G* shape the grain of the signal and how far it reaches along depth. *The plateau gain* sets the unit V, in which free flow reads about 1. *The tail weight* is how strong the false signal below a vessel is, and *the tail along depth* how it fades. *Noise* and *noise along depth* are the law of the noise and how alike it is in neighbouring samples. *Composition* is how flow, tail and noise are put together in a voxel: by the largest value or by a sum. The letters (m, c, D, f, r, p) are the fixed text's own names for the numbers of a form (addendum 1, B.3 and E.2). The fourth family, the stack as built, has none of these forms: “"As built" is the stack of thin slabs as the chain computes them (design A), on this grid. It is a control and is never written as a product.” (protocol, 2.6).

**The eyes.** “The eyes are the eight prototype networks 6001 to 6008, read through `scene.legacy_network`. They are not the package's networks. Their flow is not solved, so every vessel renders at full signal and there is no label of speed.” (protocol, its head). Eyes 6001 to 6005 train. Eye 6006 sets “every threshold of a network and every number of a rule”. Eyes 6007 and 6008 are the test: “scores; read once, after all trainings are done” (protocol, 2.1; section D.6 says what 'read once' covers, and what was read before). Arm N is taught on six fields of random tubes in their place: tube fields 7001 to 7005 train it, tube field 7006 sets its thresholds.

**What a scan is.** The six scans of an eye are the same eye under six seeds of the instrument model (protocol, 2.3). In the random and in the held family the depth physics is drawn anew for every scan as well (2.6). So the twelve main test volumes are two eyes, six scans each.

**The arms, the network, the seeds.** Every 3D arm trains the same small network (a 3D U-Net of 88,869 weights) in the same way, on 30 volumes, for 2,000 steps; the arms differ in their volumes alone. The two 2D references train the network of the project's 2D experiments. Each arm has three seeds (0, 1, 2). The seven rules need no training; their numbers were set on the six held-family scans of eye 6006.

**The training, in the protocol's numbers** (4.2 and 12.6). A step shows the 3D network two windows of 16 x 64 x 64 voxels, drawn at random from the 30 volumes of the arm. The network has five outputs: lumen, the three kinds, and tail. The loss is cross-entropy plus soft Dice for lumen, with kind and tail at half weight. A window is flipped and turned in the plane, and its values are changed a little (gamma, blur, noise, gain and offset). The optimiser and the schedule: “AdamW, weight decay 1e-4, rate 2e-3 with 5 % linear warm-up and cosine decay to 1 %.” “The last weights are used: no early stopping, no choice among weights.” The 2D references: “the U-Net of the 2D harness, 16 / 32 / 64, windows 96 x 96, batch 4, 2,000 steps, 4 outputs (lumen and the three kinds)”. By the records such a network has 118,356 weights (`harness/runs/2D-V_s0/record.json` -> `parameters`). So a step of a 2D reference holds 36,864 A-scans and a step of a 3D arm 8,192 (addendum 1, A.10): the 4.5 times of rows S4-K and S5.

**The thresholds.** A network's answer is a number from 0 to 1 for every voxel, and a threshold cuts it. How a threshold is set (protocol, 12.6): “0.05 to 0.95 in steps of 0.05; the best mean score on the threshold field in the arm's own family; within 0.002 of the best the value nearest 0.5. One for L, one for U, one for each of the three labels of P.”

**The scores.** Every run is scored on the twelve main test volumes: eyes 6007 and 6008, held family, six scans each. The score of a run is the mean over the twelve. Each score that a test reads was computed twice, by separate code.

**The rule of reading.** For every row the rule takes the three differences d_i of two arms and asks three tests of one form: counts at a margin, stays at or below a bound, lies within a bound of 0. The margins are 0.02 and 0.05. Three guards hold for every row: the arms must be trained out; a difference in artery against vein must count with and without the largest vessel; scores of lumen are given for all vessels, for wide vessels and for capillaries. If a row is not decided by its tests and its spread is wide, two more seeds are trained, once.

**What was fixed beforehand, and when.** The rule by which the scores are read was written down in three texts with fixed digests: the protocol before anything was trained, the two addenda before any run of the experiment was trained. The protocol (its head): “Nothing was trained when this text was fixed: no training had been started and no volume had been made.” “From now on this file does not change. A later need for a change is an addendum file beside it”. Addendum 1 (its head): “No run of the experiment had been trained when this text was fixed, and no cache of volumes had been made”. Addendum 2 (its head): “No training of the experiment had run, no cache of volumes had been made and the whole gate had not run.” “Where this text and one of them differ, this text holds.” The three files had the SHA-256 that their digest files name when this report was built (Annex 7.7).

One thing has to be said beside this. When the protocol was fixed, no volume of a test eye existed (addendum 2, 6.7: “When these rules were set (before 02:23 UTC on 5 December 2026) no volume of these eyes existed.”); the truth of the test eyes had been read for its counts (section E, limit 7). The two addenda were fixed after volumes of a test eye had been made and read four times, between 03:19 and 04:02 UTC, among them a trial of the scoring code with a network of 20 steps on one scan of test eye 6007 (section F, items 1 and 12). Addendum 1 names the trial runs in its head and says: “None of those files was opened for this addendum, and no number of them is in it.” Addendum 2 (its head): “The outputs of that trial (`harness/runs_trial`, `harness/rules_trial.log`) were not opened.” The two addenda change rows S3, S4-K and S5, the rate e and the depth physics.

All times below are UTC; the files named hold them.

| when | what | file |
|---|---|---|
| 5 December 2026, 02:23 | the protocol, version 2, is fixed; nothing is trained and no volume is made | `protocol/protocol.sha256` |
| 5 December, 03:19 to 04:02 | volumes of a test eye are made and read four times, before any training of the queue; at 03:58 a trial of the scoring code reads one scan of test eye 6007 (section F, items 1 and 12) | `DISCLOSURES.md`, items 1 and 12; addendum 2, 6.7 and section 7 |
| 5 December, 04:02 | addendum 1 is fixed | `protocol/addendum_1.sha256` |
| 5 December, 08:56 | addendum 2 is fixed | `protocol/addendum_2.sha256` |
| 5 December, 12:44 | the gate passes: all 16 steps | `gate/gate.json` -> `written`, `passes` |
| 5 December, 13:05 | the queue starts; no budget of hours stands, so nothing can be cut | `harness/runs/queue_start.json` |
| 5 December, 13:55 to 19:09 | the coordinator decides the places where the texts are silent on the reading (amendment A26) | `COORDINATOR.md` |
| 5 December, 16:54 | the guard's words for 2,000 steps are written (section D.9 says who knew what of them) | `harness/runs/queue.log` |
| 5 December, 21:05 | the two makings of the reading are fixed by digests | `harness/reading.sha256` |
| 6 December, 01:48 | the guard's words for 4,000 steps are written | `harness/runs/trained_out.json` -> `written` |
| 6 December, 02:09 | the queue's first job on the test eyes starts (the reads before any training are in section F) | `harness/runs/test_eyes_begun.json` -> `written`, `first_job` |
| 6 December, 02:41 | the freeze; the queue has ended with every job done | `harness/runs/freeze.json` -> `written`; `harness/runs/QUEUE_ENDED` |
| 6 December, 02:48 to 02:51 | the scores and the words are printed, once | `report_printed_0248.started` |

**What the queue ran.** 143 jobs, none with another exit code than 0 (`harness/runs/queue.log`, counted in Annex 7.6). Of them 50 were trainings: 24 runs of 2,000 steps (eight arms, three seeds), 8 twins of 4,000 steps, 12 more runs of 4,000 steps (seeds 1 and 2 of the six arms that were trained again) and 6 twins of 8,000 steps. The runs whose scores stand in the frozen scores:

| arm | runs of 2,000 steps | runs of 4,000 steps | word at 2,000 steps | word at 4,000 steps |
|---|---|---|---|---|
| R | 3 (seeds 0, 1, 2) | 3 (seeds 0, 1, 2) | `not trained out` | `not trained out` |
| H | 3 (seeds 0, 1, 2) | 3 (seeds 0, 1, 2) | `trained out` | `not trained out` |
| N | 3 (seeds 0, 1, 2) | 3 (seeds 0, 1, 2) | `not trained out` | `trained out` |
| Z | 3 (seeds 0, 1, 2) | 3 (seeds 0, 1, 2) | `not trained out` | `trained out` |
| X | 3 (seeds 0, 1, 2) | 3 (seeds 0, 1, 2) | `not trained out` | `trained out` |
| R0 | 3 (seeds 0, 1, 2) | 0 | `trained out` | - |
| 2D-V | 3 (seeds 0, 1, 2) | 3 (seeds 0, 1, 2) | `trained out` | `trained out` |
| 2D-P | 3 (seeds 0, 1, 2) | 0 | `trained out` | - |

Keys: `harness/runs/scores.json` -> `runs` (the names of the runs); the words are those of the guard's table. A twin of 8,000 steps has no scores.

**How long a training took.** No text asks for these numbers; they are counted here from the lines of `harness/runs/queue.log` ('end train ... after ... s'). A 3D training of 2,000 steps took 534 to 695 s (18 runs), one of 4,000 steps 1,113 to 1,369 s (16 runs) and one of 8,000 steps 2,161 to 2,482 s (5 runs). A 2D training took 190 to 342 s (6 runs), 320 to 328 s (4 runs) and 653 s (1 run), in the same order of steps. The 50 trainings took 12.7 hours together; the queue ran for 13.6 hours, from 13:05:20 to 02:41:15 UTC. A step's time hangs on what else ran on the machine (addendum 2, section 5), so these are times of this run and promise nothing.

## C. THE ANSWERS

### How to read this section

Each row has the same word, `not decided: not trained out`. So this section tells no pass and no fail. For each row it gives: the question in plain words; the word; the sentences of the fixed texts that the word carries; the guard for the row's arms, which is what decides the word; the differences of both sets of runs, as numbers; what stands beside; how sharp the test was; and what the word does not show.

| row | `word` | `word_on_three_seeds` | `word_on_five_seeds` | `read_at_steps` | `cut` | seeds 3 and 4: `called` | `trained` | entries of `two_readings` | sentence names | `comparisons_on_five_seeds` |
|---|---|---|---|---|---|---|---|---|---|---|
| S1 | `not decided: not trained out` | `not decided: not trained out` | null | 4,000 | 0 | false | false | 0 | 4 | null |
| S2 | `not decided: not trained out` | `not decided: not trained out` | null | 4,000 | 0 | false | false | 0 | 4 | null |
| S2x | `not decided: not trained out` | `not decided: not trained out` | null | 4,000 | 0 | false | false | 0 | 2 | null |
| S3 | `not decided: not trained out` | `not decided: not trained out` | null | 4,000 | 0 | false | false | 0 | 4 | null |
| S4 | `not decided: not trained out` | `not decided: not trained out` | null | 4,000 | 0 | false | false | 0 | 6 | null |
| S4-K | `not decided: not trained out` | `not decided: not trained out` | null | 4,000 | 0 | false | false | 0 | 4 | null |
| S5 | `not decided: not trained out` | `not decided: not trained out` | null | 4,000 | 0 | false | false | 0 | 3 | null |

Keys: `harness/runs/makings/making_1.json` -> row -> `word`, `word_on_three_seeds`, `word_on_five_seeds`, `read_at_steps`, `cut`, `seeds_3_and_4`, `two_readings`, `sentences`, `comparisons_on_five_seeds`. The sentence names are 27 in the seven rows, 15 of them different.

Four things hold for every row.

1. **The numbers are given, and the guard gives them no word.** The differences of the runs of 4,000 steps are those that the row is read at; the differences of the runs of 2,000 steps stand beside, as the protocol asks (4.2). The report prints each d_i, the mean and the standard deviation, the margin m and the bound b. It gives no word of a test and no summary word of a row, because no test gave a word here. One column of the tables shows an outcome of a test all the same; the paragraph below the four points says which, and what it is worth.
2. **The sentences.** The format of the reading says which sentences the guard's word carries (2.9): “The words `trained out: not checked` and `not decided: not trained out` carry only the sentences marked "always", `2D-P_is_not_trained_out` and the last six.” Making 1 names them for each row, and the report carries exactly those, each in the words of the fixed text. That a sentence applies is held by the two makings alone: “THE ANSWERS BY CONSTRUCTION HOLD NO SENTENCES, and none are added” (amendment A26, point 21 (d)). The worked answers of the made-up cases hold no sentences. So that a sentence applies rests on the two makings agreeing in every name, and on the reader who held both against the format.
3. **The sentences that the guard's word does not carry.** Making 1 names no sentence of a pass, of a fail or of a plain 'not decided', and the report gives none of them as a sentence of the reading: not 'S1 has not failed', not 'as fail' (S2), not 'R1 is read as it falls' (S5), not 'one fixed physics does not carry', not 'drawing the physics at random bought nothing', not 'the loss of Z cannot be told', not 'tubes teach more', not 'it depends on where the threshold was set', not '2D-P was tested in the physics it was taught in'. Their absence says nothing about the numbers: under the guard's word the format carries the sentences marked 'always' and a few others, whatever the differences are. The sentence that 2D-P is not trained out is not named either: 2D-P was trained out at 2,000 steps.
4. **Where the numbers come from.** Every score is one on simulated volumes of the two prototype test eyes 6007 and 6008, in the held family, with depth physics that is assumed. The eyes are prototype networks whose flow is not solved. A difference of a 3D arm against 2D-P reads 2D-P at 2,000 steps, where it was trained out.

**The column 'caught nine times in ten', and what an empty cell is.** The protocol asks for this number (section 5): “Beside every "stays at or below", every "within" and every "not decided" the report prints the smallest true difference that the test "counts" would have caught nine times in ten at the spread that was measured.” It is found by simulating the test with a normal form that is assumed. A number x in that column says: at the spread that was measured, a true difference of x or more would have been caught nine times in ten by the test 'counts'. It says how sharp the test was, and no more: “That is the plan's test and it is kept; the report says what it could see.” The column is printed as making 1 gives it, and `null` is the making's own value. The reading gives the number for a difference that does not count at its margin and leaves it out for one that does. So an empty cell (`null`) in that column shows that the difference counted at its margin. Under the guard this is no word and no finding: a difference of an arm that is not trained out may count only because one side has come further. The report reads nothing from it.

**Keys of making 1 that the report does not print.** Beside the word, making 1 holds keys that are read from the differences. They hold outcomes of tests. The report names them here and prints none of their values. In `extra`: `fails_in` and `nothing_to_learn_in` (S1); `word_of_the_score` (S2); `counts_in` and `within_in` (S2x); `pass_earned_in` and `z_loss_not_told` (S3); `depends_on_where_the_threshold_was_set` and `tubes_teach_more` (S4); `sign_against_2D-P_differs` (S4-K and S5); `passes_on` and `stays_on` (S5). In every difference: `counts_at_plus_margin`, `counts_at_minus_margin`, `stays_at_or_below_bound`, `within_bound_of_0` and `not_decided`. The rule for leaving them out: under a word of the guard their sentences are not carried, and the report gives no summary word of a row, only its differences as numbers (amendment A26, point 18; section G, place 30). The other keys of `extra` are told in their rows (`best_rule`, `shortcut`, `wiring`, `depth`, `word_with_thresholds_from_eye_6006`, `runs`, `largest_run_share`, `every_pixel_marked`), and `x_was_cut` is false in S2x and S3: nothing was cut.

Arm R0 enters no row. Addendum 1 says (A.12): “It enters no reading of stage S; its scores stand beside R's.” They stand in Annex 3.10.

### Row S1: the network against the rules

**The question.** Does the network that was taught on our random physics (arm R) find lumen better than the best rule without learning? The table of the rule (protocol, section 5): “S1, truth against rules: R less the best rule, in L and in U, each in the row "all" and in the row "capillary"”. A pass would have needed all four differences to count at +0.05.

**The word.** `not decided: not trained out`, read from the runs of 4,000 steps; and in the difference R less the best rule in U the rows 'all', 'wide' and 'capillary' do not have one sign, in both sets of runs.

**The sentences that the word carries** (four names).

- *The rules were set in the held family.* “Every sentence about S1 says that the rules' numbers were set in the held family and the network's thresholds were not.” (protocol, section 5, row S1). And (4.2): “A network's threshold never sees the held family unless the arm is H; a rule's numbers do. That still favours the rules, and it is said beside every reading against a rule.” In this run the best rule of all four numbers is rule 4 ('stands out from the largest value above'). It was chosen on eye 6006: “The best rule for each number is the one with the highest score on eye 6006. No test eye chooses anything.” (4.4). So another rule may score higher on the test eyes: “The best rule is never chosen by a score on the test eyes: another rule may score higher there.” (FORMAT, 1.3). All seven rules stand in Annex 4.
- *What U is made of.* “Every sentence about U says what it is made of: about a tenth of the class, four fifths of it capillaries (3.4), and the share of each band.” (addendum 1, A.13). The protocol's own words (3.4): “U is a score on about a tenth of the class, four fifths of it capillaries.” The tenth and the four fifths are the protocol's count on the eight eyes; no file of the run holds them for the test volumes. The share of each band, worked out here from the frozen counts of the twelve main test volumes: 46.1 % of the class voxels of U lie under a vessel of 10 to under 15 um, 26.0 % under one of 15 to under 25 um and 27.9 % under one of 25 um and more (Annex 3.3).
- *The rows disagree in sign.* “elsewhere it reads the row "all", and if the rows disagree in sign the report says so in the same sentence as the reading.” (section 5). Making 1 says it of `R-rule.U.all`, from the runs of 4,000 steps and from the runs of 2,000 steps. The report reads nothing from it.
- *Read at 4,000 steps.* The row was read from the runs of 4,000 steps; the numbers of the runs of 2,000 steps stand beside.

**The guard and the differences.**

The guard for the arms of the row: the words are the making's (`trained_out`), the losses and ratios those of `harness/runs/trained_out.json`. The line is 0.95.

| arm | word at 2,000 steps | loss after 2,000 | loss after 4,000 | ratio | word at 4,000 steps | loss after 4,000 | loss after 8,000 | ratio |
|---|---|---|---|---|---|---|---|---|
| R | `not trained out` | 0.332826 | 0.315319 | 0.947398 | `not trained out` | 0.315319 | 0.298737 | 0.947412 |
| H | `trained out` | 0.360137 | 0.346419 | 0.961908 | `not trained out` | 0.346419 | 0.327083 | 0.944184 |

**Row S1: the differences from the runs of 4,000 steps** (`comparisons`: the runs that the row is read at).

The guard 'trained out' gives these numbers no word.

| difference | first | second | score | n | d, seed 0 | d, seed 1 | d, seed 2 | mean | sd | m | b | caught nine times in ten |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `R-rule.L.all` | `R` | `rule4_L.all` | `L.all` | 3 | 0.0791 | 0.0656 | 0.0765 | 0.0737 | 0.0071 | 0.05 | 0.02 | null |
| `R-rule.L.capillary` | `R` | `rule4_L.capillary` | `L.capillary` | 3 | 0.0307 | 0.0137 | 0.0277 | 0.0240 | 0.0091 | 0.05 | 0.02 | 0.057 |
| `R-rule.U.all` | `R` | `rule4_U.all` | `U.all` | 3 | 0.0207 | 0.0246 | 0.0309 | 0.0254 | 0.0051 | 0.05 | 0.02 | 0.054 |
| `R-rule.U.capillary` | `R` | `rule4_U.capillary` | `U.capillary` | 3 | -0.0272 | -0.0274 | -0.0215 | -0.0254 | 0.0034 | 0.05 | 0.02 | 0.053 |
| `H-rule.L.all` | `H` | `rule4_L.all` | `L.all` | 3 | 0.1769 | 0.1782 | 0.1782 | 0.1778 | 0.0007 | 0.05 | null | null |
| `H-rule.U.all` | `H` | `rule4_U.all` | `U.all` | 3 | 0.2261 | 0.2353 | 0.2258 | 0.2291 | 0.0054 | 0.05 | null | null |

Keys: `S1` -> `comparisons` -> difference -> `first`, `second`, `score`, `n`, `d`, `mean`, `sd`, `margin`, `bound`, `caught_nine_in_ten`. `null` is the making's own value.

The rows beside (`rows`): the mean of the d_i of the row's own score from the same runs, and the mean recall of each side. The guard 'trained out' gives these numbers no word.

| difference | row | mean of the d_i | recall of the first | recall of the second | `rows_disagree_in_sign` |
|---|---|---|---|---|---|
| `R-rule.L.all` | all | 0.0737 | 0.6589 | 0.6371 | false |
|  | wide | 0.1816 | 0.8197 | 0.8142 |  |
|  | capillary | 0.0281 | 0.6093 | 0.5822 |  |
| `R-rule.U.all` | all | 0.0254 | 0.5140 | 0.4475 | true |
|  | wide | 0.0240 | 0.7027 | 0.7655 |  |
|  | capillary | -0.0193 | 0.4698 | 0.3735 |  |
| `H-rule.L.all` | all | 0.1778 | 0.7758 | 0.6371 | false |
|  | wide | 0.2603 | 0.8850 | 0.8142 |  |
|  | capillary | 0.1519 | 0.7422 | 0.5822 |  |
| `H-rule.U.all` | all | 0.2291 | 0.6800 | 0.4475 | false |
|  | wide | 0.2083 | 0.8211 | 0.7655 |  |
|  | capillary | 0.2202 | 0.6470 | 0.3735 |  |

**Row S1: the differences from the runs of 2,000 steps** (`comparisons_at_2000_steps`).

The guard 'trained out' gives these numbers no word.

| difference | first | second | score | n | d, seed 0 | d, seed 1 | d, seed 2 | mean | sd | m | b | caught nine times in ten |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `R-rule.L.all` | `R` | `rule4_L.all` | `L.all` | 3 | 0.0541 | 0.0666 | 0.0680 | 0.0629 | 0.0076 | 0.05 | 0.02 | null |
| `R-rule.L.capillary` | `R` | `rule4_L.capillary` | `L.capillary` | 3 | 0.0030 | 0.0142 | 0.0188 | 0.0120 | 0.0081 | 0.05 | 0.02 | 0.057 |
| `R-rule.U.all` | `R` | `rule4_U.all` | `U.all` | 3 | -0.0077 | 0.0271 | 0.0214 | 0.0136 | 0.0187 | 0.05 | 0.02 | 0.068 |
| `R-rule.U.capillary` | `R` | `rule4_U.capillary` | `U.capillary` | 3 | -0.0582 | -0.0172 | -0.0276 | -0.0343 | 0.0213 | 0.05 | 0.02 | 0.073 |
| `H-rule.L.all` | `H` | `rule4_L.all` | `L.all` | 3 | 0.1705 | 0.1691 | 0.1695 | 0.1697 | 0.0007 | 0.05 | null | null |
| `H-rule.U.all` | `H` | `rule4_U.all` | `U.all` | 3 | 0.2154 | 0.2074 | 0.2127 | 0.2118 | 0.0040 | 0.05 | null | null |

Keys: `S1` -> `comparisons_at_2000_steps` -> difference -> `first`, `second`, `score`, `n`, `d`, `mean`, `sd`, `margin`, `bound`, `caught_nine_in_ten`. `null` is the making's own value.

The rows beside (`rows`): the mean of the d_i of the row's own score from the same runs, and the mean recall of each side. The guard 'trained out' gives these numbers no word.

| difference | row | mean of the d_i | recall of the first | recall of the second | `rows_disagree_in_sign` |
|---|---|---|---|---|---|
| `R-rule.L.all` | all | 0.0629 | 0.6463 | 0.6371 | false |
|  | wide | 0.1712 | 0.8132 | 0.8142 |  |
|  | capillary | 0.0161 | 0.5949 | 0.5822 |  |
| `R-rule.U.all` | all | 0.0136 | 0.5197 | 0.4475 | true |
|  | wide | 0.0061 | 0.7198 | 0.7655 |  |
|  | capillary | -0.0282 | 0.4730 | 0.3735 |  |
| `H-rule.L.all` | all | 0.1697 | 0.7775 | 0.6371 | false |
|  | wide | 0.2481 | 0.8919 | 0.8142 |  |
|  | capillary | 0.1444 | 0.7423 | 0.5822 |  |
| `H-rule.U.all` | all | 0.2118 | 0.6684 | 0.4475 | false |
|  | wide | 0.1888 | 0.8260 | 0.7655 |  |
|  | capillary | 0.2034 | 0.6315 | 0.3735 |  |

**What stands beside.** The guard gives none of it a word.

- *The rows.* “Every reading of L and U is given for the row "all" and, beside it, for the rows "wide" and "capillary" with their recall (3.6).” (protocol, section 5). The rows 'wide' and 'capillary' of the differences are in the tables above; L and U of every run in three rows with recall are in Annex 3.2 and 3.3.
- *The seven rules and a floor.* Every rule stands in Annex 4, with the numbers that the search set. “Beside the rules stands a floor that reads no volume: the prior by sample.” (addendum 1, A.13). It marks whole depth samples by how often they hold vessel, and looks at no volume.
- *U in three bands.* “U is printed a second time in three bands, by the calibre of the widest thick voxel above the voxel in its A-scan that is not of its own run: from 10 to under 15 um, from 15 to under 25 um, 25 um and more. No rule reads the bands.” (addendum 1, A.13). Annex 3.4 and 4.5.
- *The score without a threshold.* The protocol asks (3.6) “for every network, and for the rules 1 to 3, a score that needs no threshold: the area under precision against recall of its lumen answer over the voxels outside I”. It is the one score that the second scorer did not compute again: “No rule reads this number; it stays computed once, by the harness.” (addendum 2, 1.5). Annex 3.8.
- *Printed beside by the protocol (3.6).* “Reported beside, with no rule reading them: each score per eye; each arm in its own family; L with a tolerance of one voxel”, the Dice of the tail label and the share of marks in voxels with tail and no class voxel. Per eye: Annex 3.14. Every arm in its own family: Annex 3.15 (H and 2D-P have no such part). L with a tolerance and the tail label: Annex 3.12. The share of marks: Annex 3.7.

**How sharp the test was.** See the column 'caught nine times in ten' of the two tables of differences above; 'How to read this section' says what the column is and what an empty cell is.

**What the word does not show.** It does not show that the network finds more than a rule. It does not show that it finds no more. The one refutation that stage S could give is a fail of S1 (protocol, 7.4): “In simulation: S1 fails. If S2 fails the expectation is not refuted. If none of these happens the expectation is not refuted; it is not proven (section 1).” S1 has no fail. Nothing was shown in its place either: S1 has the guard's word and no word of a test: no pass, no fail and no plain 'not decided'.

### Row S2: physics that the network never saw (with row S2x)

**The question of S2.** Arm H was taught on the physics of the test itself; it is the ceiling. What does it cost arm R that the test's physics is of a form it never saw? The table of the rule: “S2, physics: H less R, in L and in U (row "all"; the capillary row beside)”. A pass would have needed both differences to stay at or below 0.05, and H to count at +0.05 above the best rule in both scores.

**The word of S2.** `not decided: not trained out`, read from the runs of 4,000 steps. Both arms of the row, H and R, were not trained out at 4,000 steps.

**The sentences that the word carries** (four names).

- *Easier to pass than in version 2.* “So S2 is easier to pass than in version 2, and the report says so beside S2.” (addendum 1, B.7). Addendum 1 moved the tails that R is taught on nearer to those of the test. The report says so here although S2 has no pass.
- *The rules were set in the held family.* S2 holds H against the best rule, so the sentence of S1 stands here too: “A network's threshold never sees the held family unless the arm is H; a rule's numbers do. That still favours the rules, and it is said beside every reading against a rule.” (protocol, 4.2).
- *What U is made of.* As beside S1: about a tenth of the class, four fifths of it capillaries (the protocol's count); the bands hold 46.1 %, 26.0 % and 27.9 % of its class voxels in the test volumes.
- *Read at 4,000 steps.*

**The guard and the differences of S2.**

The guard for the arms of the row: the words are the making's (`trained_out`), the losses and ratios those of `harness/runs/trained_out.json`. The line is 0.95.

| arm | word at 2,000 steps | loss after 2,000 | loss after 4,000 | ratio | word at 4,000 steps | loss after 4,000 | loss after 8,000 | ratio |
|---|---|---|---|---|---|---|---|---|
| H | `trained out` | 0.360137 | 0.346419 | 0.961908 | `not trained out` | 0.346419 | 0.327083 | 0.944184 |
| R | `not trained out` | 0.332826 | 0.315319 | 0.947398 | `not trained out` | 0.315319 | 0.298737 | 0.947412 |

**Row S2: the differences from the runs of 4,000 steps** (`comparisons`: the runs that the row is read at).

The guard 'trained out' gives these numbers no word.

| difference | first | second | score | n | d, seed 0 | d, seed 1 | d, seed 2 | mean | sd | m | b | caught nine times in ten |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `H-R.L.all` | `H` | `R` | `L.all` | 3 | 0.0978 | 0.1125 | 0.1017 | 0.1040 | 0.0076 | 0.05 | 0.05 | null |
| `H-R.U.all` | `H` | `R` | `U.all` | 3 | 0.2054 | 0.2106 | 0.1949 | 0.2037 | 0.0080 | 0.05 | 0.05 | null |
| `H-rule.L.all` | `H` | `rule4_L.all` | `L.all` | 3 | 0.1769 | 0.1782 | 0.1782 | 0.1778 | 0.0007 | 0.05 | null | null |
| `H-rule.U.all` | `H` | `rule4_U.all` | `U.all` | 3 | 0.2261 | 0.2353 | 0.2258 | 0.2291 | 0.0054 | 0.05 | null | null |

Keys: `S2` -> `comparisons` -> difference -> `first`, `second`, `score`, `n`, `d`, `mean`, `sd`, `margin`, `bound`, `caught_nine_in_ten`. `null` is the making's own value.

The rows beside (`rows`): the mean of the d_i of the row's own score from the same runs, and the mean recall of each side. The guard 'trained out' gives these numbers no word.

| difference | row | mean of the d_i | recall of the first | recall of the second | `rows_disagree_in_sign` |
|---|---|---|---|---|---|
| `H-R.L.all` | all | 0.1040 | 0.7758 | 0.6589 | false |
|  | wide | 0.0787 | 0.8850 | 0.8197 |  |
|  | capillary | 0.1238 | 0.7422 | 0.6093 |  |
| `H-R.U.all` | all | 0.2037 | 0.6800 | 0.5140 | false |
|  | wide | 0.1843 | 0.8211 | 0.7027 |  |
|  | capillary | 0.2394 | 0.6470 | 0.4698 |  |
| `H-rule.L.all` | all | 0.1778 | 0.7758 | 0.6371 | false |
|  | wide | 0.2603 | 0.8850 | 0.8142 |  |
|  | capillary | 0.1519 | 0.7422 | 0.5822 |  |
| `H-rule.U.all` | all | 0.2291 | 0.6800 | 0.4475 | false |
|  | wide | 0.2083 | 0.8211 | 0.7655 |  |
|  | capillary | 0.2202 | 0.6470 | 0.3735 |  |

**Row S2: the differences from the runs of 2,000 steps** (`comparisons_at_2000_steps`).

The guard 'trained out' gives these numbers no word.

| difference | first | second | score | n | d, seed 0 | d, seed 1 | d, seed 2 | mean | sd | m | b | caught nine times in ten |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `H-R.L.all` | `H` | `R` | `L.all` | 3 | 0.1164 | 0.1025 | 0.1016 | 0.1068 | 0.0083 | 0.05 | 0.05 | null |
| `H-R.U.all` | `H` | `R` | `U.all` | 3 | 0.2231 | 0.1803 | 0.1913 | 0.1982 | 0.0222 | 0.05 | 0.05 | null |
| `H-rule.L.all` | `H` | `rule4_L.all` | `L.all` | 3 | 0.1705 | 0.1691 | 0.1695 | 0.1697 | 0.0007 | 0.05 | null | null |
| `H-rule.U.all` | `H` | `rule4_U.all` | `U.all` | 3 | 0.2154 | 0.2074 | 0.2127 | 0.2118 | 0.0040 | 0.05 | null | null |

Keys: `S2` -> `comparisons_at_2000_steps` -> difference -> `first`, `second`, `score`, `n`, `d`, `mean`, `sd`, `margin`, `bound`, `caught_nine_in_ten`. `null` is the making's own value.

The rows beside (`rows`): the mean of the d_i of the row's own score from the same runs, and the mean recall of each side. The guard 'trained out' gives these numbers no word.

| difference | row | mean of the d_i | recall of the first | recall of the second | `rows_disagree_in_sign` |
|---|---|---|---|---|---|
| `H-R.L.all` | all | 0.1068 | 0.7775 | 0.6463 | false |
|  | wide | 0.0769 | 0.8919 | 0.8132 |  |
|  | capillary | 0.1283 | 0.7423 | 0.5949 |  |
| `H-R.U.all` | all | 0.1982 | 0.6684 | 0.5197 | false |
|  | wide | 0.1827 | 0.8260 | 0.7198 |  |
|  | capillary | 0.2316 | 0.6315 | 0.4730 |  |
| `H-rule.L.all` | all | 0.1697 | 0.7775 | 0.6371 | false |
|  | wide | 0.2481 | 0.8919 | 0.8142 |  |
|  | capillary | 0.1444 | 0.7423 | 0.5822 |  |
| `H-rule.U.all` | all | 0.2118 | 0.6684 | 0.4475 | false |
|  | wide | 0.1888 | 0.8260 | 0.7655 |  |
|  | capillary | 0.2034 | 0.6315 | 0.3735 |  |

**The question of S2x.** Does one fixed physics carry to another? Arm X was taught on one physics only. The table of the rule: “S2x, one physics: R less X, in L and in U”. This row has no pass and no fail; it would have carried one of two sentences.

**The word of S2x.** `not decided: not trained out`, read from the runs of 4,000 steps.

**The sentences that the word carries** (two names): what U is made of, as above; and that the row was read at 4,000 steps.

**Beside S2x: arm X was taught a hard physics.** Addendum 1 moved the one fixed physics to what the one raw research volume gave, and says what that does to the task (B.4): “So arm X is taught where a plain threshold finds 0.43.” In version 2's fixed family a plain threshold had found 0.71. The 0.43 is a number of the fixed text (simulated eye 6006, one scan), not of a record. “The readings S2x and S3 say it beside their word (A.9, section C).” The sentences of the format that carry the 0.43 by name are sentences of a difference that counts; under the guard's word they are not carried, whatever the differences are.

**The other reading of 'within'.** Amendment A26 (point 10) asks the report to say, from the d_i, the mean and the standard deviation of R less X, whether the other reading of the test 'within' would say the sentence of S2x. The report does not give that, and this is why: under the guard's word neither reading says a sentence of S2x, and a 'would have said' would tell a sentence that the guard's word does not carry. What can be said without a word: a third hand made every test of this record again in exact arithmetic, and 'within' came out the same with the ends and without them in every difference that a test of a row reads, R less X among them (place 4 of section G; `report/third.json` -> `against_the_makings` -> `in_exact_arithmetic_on_the_decimal_numbers_of_the_record`). The other way of taking the size (place 5) was not worked out by anybody. The d_i, the mean and the standard deviation stand in the tables below.

**The guard and the differences of S2x.**

The guard for the arms of the row: the words are the making's (`trained_out`), the losses and ratios those of `harness/runs/trained_out.json`. The line is 0.95.

| arm | word at 2,000 steps | loss after 2,000 | loss after 4,000 | ratio | word at 4,000 steps | loss after 4,000 | loss after 8,000 | ratio |
|---|---|---|---|---|---|---|---|---|
| R | `not trained out` | 0.332826 | 0.315319 | 0.947398 | `not trained out` | 0.315319 | 0.298737 | 0.947412 |
| X | `not trained out` | 0.350518 | 0.331000 | 0.944318 | `trained out` | 0.331000 | 0.321025 | 0.969864 |

**Row S2x: the differences from the runs of 4,000 steps** (`comparisons`: the runs that the row is read at).

The guard 'trained out' gives these numbers no word.

| difference | first | second | score | n | d, seed 0 | d, seed 1 | d, seed 2 | mean | sd | m | b | caught nine times in ten |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `R-X.L.all` | `R` | `X` | `L.all` | 3 | 0.0559 | 0.0334 | 0.0548 | 0.0480 | 0.0127 | 0.05 | 0.02 | 0.06 |
| `R-X.U.all` | `R` | `X` | `U.all` | 3 | 0.0898 | 0.0695 | 0.0611 | 0.0735 | 0.0148 | 0.05 | 0.02 | null |

Keys: `S2x` -> `comparisons` -> difference -> `first`, `second`, `score`, `n`, `d`, `mean`, `sd`, `margin`, `bound`, `caught_nine_in_ten`. `null` is the making's own value.

The rows beside (`rows`): the mean of the d_i of the row's own score from the same runs, and the mean recall of each side. The guard 'trained out' gives these numbers no word.

| difference | row | mean of the d_i | recall of the first | recall of the second | `rows_disagree_in_sign` |
|---|---|---|---|---|---|
| `R-X.L.all` | all | 0.0480 | 0.6589 | 0.6443 | false |
|  | wide | 0.0931 | 0.8197 | 0.7532 |  |
|  | capillary | 0.0401 | 0.6093 | 0.6108 |  |
| `R-X.U.all` | all | 0.0735 | 0.5140 | 0.6137 | false |
|  | wide | 0.1186 | 0.7027 | 0.7807 |  |
|  | capillary | 0.0635 | 0.4698 | 0.5746 |  |

**Row S2x: the differences from the runs of 2,000 steps** (`comparisons_at_2000_steps`).

The guard 'trained out' gives these numbers no word.

| difference | first | second | score | n | d, seed 0 | d, seed 1 | d, seed 2 | mean | sd | m | b | caught nine times in ten |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `R-X.L.all` | `R` | `X` | `L.all` | 3 | 0.0314 | 0.0402 | 0.0490 | 0.0402 | 0.0088 | 0.05 | 0.02 | 0.057 |
| `R-X.U.all` | `R` | `X` | `U.all` | 3 | 0.0619 | 0.0773 | 0.0743 | 0.0712 | 0.0082 | 0.05 | 0.02 | null |

Keys: `S2x` -> `comparisons_at_2000_steps` -> difference -> `first`, `second`, `score`, `n`, `d`, `mean`, `sd`, `margin`, `bound`, `caught_nine_in_ten`. `null` is the making's own value.

The rows beside (`rows`): the mean of the d_i of the row's own score from the same runs, and the mean recall of each side. The guard 'trained out' gives these numbers no word.

| difference | row | mean of the d_i | recall of the first | recall of the second | `rows_disagree_in_sign` |
|---|---|---|---|---|---|
| `R-X.L.all` | all | 0.0402 | 0.6463 | 0.6383 | false |
|  | wide | 0.0922 | 0.8132 | 0.7407 |  |
|  | capillary | 0.0295 | 0.5949 | 0.6068 |  |
| `R-X.U.all` | all | 0.0712 | 0.5197 | 0.5925 | false |
|  | wide | 0.1073 | 0.7198 | 0.7633 |  |
|  | capillary | 0.0658 | 0.4730 | 0.5525 |  |

**How sharp the test was (S2 and S2x).** See the column 'caught nine times in ten' of the tables of differences of both rows.

**What the words of S2 and S2x do not show.** They do not show that unseen physics costs the network, and they do not show that it costs nothing. They do not show whether one fixed physics carries. The leave that a pass of S2 would have given was not earned (section H).

### Row S3: the stack as built and the shortcut

**The question.** The stack as built is the control family: thin slabs stacked as the instrument model computes them, with a tail that is the same picture in every sample below a vessel. Does a network taught on it (arm Z) find lumen worse in the test than one taught on random physics (R) and than one taught on one fixed physics (X)? The table of the rule (addendum 1, A.9): “S3, the shortcut: R less Z and X less Z, in L and in U.” The word 'shortcut' would have needed more: that Z marks empty voxels with a tail more than X and R do. That is the rate e.

**The word.** `not decided: not trained out`, read from the runs of 4,000 steps; and in the differences X less Z in L and X less Z in U the rows 'all', 'wide' and 'capillary' do not have one sign, in the runs of 4,000 steps. The word 'shortcut' was not given: the making's key for it is `null`.

**The sentences that the word carries** (four names).

- *The stack as built is not written.* “The stack as built is not written in any case: the checks of 2.7 are properties of the data.” (protocol, section 5, row S3). Addendum 1 keeps it (A.9): “What follows is as in version 2: the stack as built is not written in any case.” It holds whatever the word of S3 is.
- *What U is made of.* As beside S1.
- *The rows disagree in sign.* Making 1 says it of `X-Z.L.all` and of `X-Z.U.all`, from the runs of 4,000 steps. The report reads nothing from it.
- *Read at 4,000 steps.*

**The guard and the differences.** The last four differences are those of the rate e, with the margin 0.

The guard for the arms of the row: the words are the making's (`trained_out`), the losses and ratios those of `harness/runs/trained_out.json`. The line is 0.95.

| arm | word at 2,000 steps | loss after 2,000 | loss after 4,000 | ratio | word at 4,000 steps | loss after 4,000 | loss after 8,000 | ratio |
|---|---|---|---|---|---|---|---|---|
| R | `not trained out` | 0.332826 | 0.315319 | 0.947398 | `not trained out` | 0.315319 | 0.298737 | 0.947412 |
| Z | `not trained out` | 0.330502 | 0.311326 | 0.941980 | `trained out` | 0.311326 | 0.295922 | 0.950522 |
| X | `not trained out` | 0.350518 | 0.331000 | 0.944318 | `trained out` | 0.331000 | 0.321025 | 0.969864 |

**Row S3: the differences from the runs of 4,000 steps** (`comparisons`: the runs that the row is read at).

The guard 'trained out' gives these numbers no word.

| difference | first | second | score | n | d, seed 0 | d, seed 1 | d, seed 2 | mean | sd | m | b | caught nine times in ten |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `R-Z.L.all` | `R` | `Z` | `L.all` | 3 | 0.0590 | 0.0280 | 0.0476 | 0.0449 | 0.0157 | 0.05 | 0.02 | 0.063 |
| `R-Z.U.all` | `R` | `Z` | `U.all` | 3 | 0.0731 | 0.0714 | 0.0789 | 0.0744 | 0.0039 | 0.05 | 0.02 | null |
| `X-Z.L.all` | `X` | `Z` | `L.all` | 3 | 0.0031 | -0.0054 | -0.0072 | -0.0031 | 0.0055 | 0.05 | 0.02 | 0.055 |
| `X-Z.U.all` | `X` | `Z` | `U.all` | 3 | -0.0167 | 0.0018 | 0.0178 | 0.0010 | 0.0173 | 0.05 | 0.02 | 0.065 |
| `Z-X.e.L` | `Z` | `X` | `e.L` | 3 | -0.003168 | 0.000230 | -0.002442 | -0.001793 | 0.001789 | 0.0 | null | 0.006 |
| `Z-R.e.L` | `Z` | `R` | `e.L` | 3 | 0.0034 | 0.0070 | 0.0047 | 0.0050 | 0.0018 | 0.0 | null | null |
| `Z-X.e.U` | `Z` | `X` | `e.U` | 3 | -0.0183 | 0.0112 | 0.0093 | 0.0007 | 0.0165 | 0.0 | null | 0.054 |
| `Z-R.e.U` | `Z` | `R` | `e.U` | 3 | 0.0455 | 0.0603 | 0.0600 | 0.0553 | 0.0085 | 0.0 | null | null |

Keys: `S3` -> `comparisons` -> difference -> `first`, `second`, `score`, `n`, `d`, `mean`, `sd`, `margin`, `bound`, `caught_nine_in_ten`. `null` is the making's own value. Printed with more than four decimals (their number in brackets), because a number that a test reads lies within 0.0005 of an edge of that test: `Z-X.e.L` (6). Differences of the rate e (Annex 3.7), with the margin 0 and no bound: `Z-X.e.L`, `Z-R.e.L`, `Z-X.e.U`, `Z-R.e.U`.

The rows beside (`rows`): the mean of the d_i of the row's own score from the same runs, and the mean recall of each side. The guard 'trained out' gives these numbers no word.

| difference | row | mean of the d_i | recall of the first | recall of the second | `rows_disagree_in_sign` |
|---|---|---|---|---|---|
| `R-Z.L.all` | all | 0.0449 | 0.6589 | 0.6347 | false |
|  | wide | 0.0705 | 0.8197 | 0.8072 |  |
|  | capillary | 0.0443 | 0.6093 | 0.5817 |  |
| `R-Z.U.all` | all | 0.0744 | 0.5140 | 0.5843 | false |
|  | wide | 0.1275 | 0.7027 | 0.7460 |  |
|  | capillary | 0.0630 | 0.4698 | 0.5466 |  |
| `X-Z.L.all` | all | -0.0031 | 0.6443 | 0.6347 | true |
|  | wide | -0.0226 | 0.7532 | 0.8072 |  |
|  | capillary | 0.0042 | 0.6108 | 0.5817 |  |
| `X-Z.U.all` | all | 0.0010 | 0.6137 | 0.5843 | true |
|  | wide | 0.0089 | 0.7807 | 0.7460 |  |
|  | capillary | -0.0005 | 0.5746 | 0.5466 |  |

**Row S3: the differences from the runs of 2,000 steps** (`comparisons_at_2000_steps`).

The guard 'trained out' gives these numbers no word.

| difference | first | second | score | n | d, seed 0 | d, seed 1 | d, seed 2 | mean | sd | m | b | caught nine times in ten |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `R-Z.L.all` | `R` | `Z` | `L.all` | 3 | 0.020152 | 0.027295 | 0.032752 | 0.026733 | 0.006319 | 0.05 | 0.02 | 0.055 |
| `R-Z.U.all` | `R` | `Z` | `U.all` | 3 | 0.0607 | 0.0863 | 0.0850 | 0.0773 | 0.0144 | 0.05 | 0.02 | null |
| `X-Z.L.all` | `X` | `Z` | `L.all` | 3 | -0.0112 | -0.0129 | -0.0162 | -0.0135 | 0.0025 | 0.05 | 0.02 | 0.052 |
| `X-Z.U.all` | `X` | `Z` | `U.all` | 3 | -0.0011 | 0.0089 | 0.0106 | 0.0062 | 0.0064 | 0.05 | 0.02 | 0.055 |
| `Z-X.e.L` | `Z` | `X` | `e.L` | 3 | -0.0078 | -0.0021 | 0.0006 | -0.0031 | 0.0043 | 0.0 | null | 0.014 |
| `Z-R.e.L` | `Z` | `R` | `e.L` | 3 | 0.0023 | 0.0039 | 0.0056 | 0.0040 | 0.0016 | 0.0 | null | null |
| `Z-X.e.U` | `Z` | `X` | `e.U` | 3 | -0.0230 | 0.0045 | 0.0267 | 0.0027 | 0.0249 | 0.0 | null | 0.08 |
| `Z-R.e.U` | `Z` | `R` | `e.U` | 3 | 0.0531 | 0.0568 | 0.0649 | 0.0583 | 0.0060 | 0.0 | null | null |

Keys: `S3` -> `comparisons_at_2000_steps` -> difference -> `first`, `second`, `score`, `n`, `d`, `mean`, `sd`, `margin`, `bound`, `caught_nine_in_ten`. `null` is the making's own value. Printed with more than four decimals (their number in brackets), because a number that a test reads lies within 0.0005 of an edge of that test: `R-Z.L.all` (6). Differences of the rate e (Annex 3.7), with the margin 0 and no bound: `Z-X.e.L`, `Z-R.e.L`, `Z-X.e.U`, `Z-R.e.U`.

The rows beside (`rows`): the mean of the d_i of the row's own score from the same runs, and the mean recall of each side. The guard 'trained out' gives these numbers no word.

| difference | row | mean of the d_i | recall of the first | recall of the second | `rows_disagree_in_sign` |
|---|---|---|---|---|---|
| `R-Z.L.all` | all | 0.026733 | 0.6463 | 0.6507 | false |
|  | wide | 0.0558 | 0.8132 | 0.8208 |  |
|  | capillary | 0.0247 | 0.5949 | 0.5985 |  |
| `R-Z.U.all` | all | 0.0773 | 0.5197 | 0.5986 | false |
|  | wide | 0.1185 | 0.7198 | 0.7672 |  |
|  | capillary | 0.0708 | 0.4730 | 0.5595 |  |
| `X-Z.L.all` | all | -0.0135 | 0.6383 | 0.6507 | false |
|  | wide | -0.0364 | 0.7407 | 0.8208 |  |
|  | capillary | -0.0048 | 0.6068 | 0.5985 |  |
| `X-Z.U.all` | all | 0.0062 | 0.5925 | 0.5986 | false |
|  | wide | 0.0111 | 0.7633 | 0.7672 |  |
|  | capillary | 0.0049 | 0.5525 | 0.5595 |  |

**What stands beside: the rate e.** For an arm and a volume, e says how much more of the empty voxels with a tail the arm marks than of the empty voxels without a tail, sample by sample (addendum 2, 6.3). Empty means away from every vessel. “Printed in every case, for Z, X and R: the two parts of e, e itself, and the old share of marks in voxels with tail and no class voxel (3.6 has it "reported beside").” (addendum 1, A.9). And: “What is printed stands, with two rates more, each under a name of its own and read by no rule: e as addendum 1 worded it, and e with both parts pooled over the volume (the draft's form).” (addendum 2, 6.3). For the U marks the two parts are not counted in the same place: “For U the second part lies outside the mask, and the sentence of the word says so.” A volume may have no e: “A volume without such a sample has no e and is left out of the mean over the volumes (1.5).” All of it stands in Annex 3.7, for the L marks and for the U marks.

**Beside S3: arm X was taught a hard physics.** As beside S2x: in the fixed family a plain threshold finds lumen at L = 0.43 (addendum 1, B.4; a number of the text).

**How sharp the test was.** See the column 'caught nine times in ten' of the two tables of differences above.

**What the word does not show.** It does not show that a network taught on the stack as built learns a shortcut, and it does not show that it learns none. The objection to the stack as built is neither borne out nor withdrawn by this stage.

### Row S4: eyes beside tubes (with row S4-K)

**The question of S4.** Arm N was taught on fields of random tubes in place of eyes. Does arm R, taught on eyes, find lumen better than arm N, taught on tubes with 10.6 % more class voxels than the eyes? The rule reads R less N, in L and in U, at the margin 0.02.

**How arm N is named.** The gate counted the class voxels of the tube fields beside those of the training eyes, before any training. The bound is the protocol's, 10 %: “The fields are matched when the mean over the six tube fields 7001 to 7006 lies within 10 % of M_R and the mean over the five that train arm N (7001 to 7005) does too.” (addendum 2, section 3; M_R is the mean of the five training eyes).

| key | value |
|---|---|
| `fields_are` | `not matched` |
| `the_word_anatomy_may_be_used_for_R_against_N` | false |
| mean class voxels, training eyes 6001 to 6005 | 117773.8 |
| the same by the count of version 2 of the protocol | 117774 |
| mean class voxels, tube fields 7001 to 7005 (they train arm N) | 130300.0 |
| mean class voxels, tube fields 7001 to 7006 | 130441.0 |
| tube fields 7001 to 7005 over the eyes, less 1 | 0.1064 |
| tube fields 7001 to 7006 over the eyes, less 1 | 0.1076 |
| within 10 % of the training eyes, 7001 to 7005 | false |
| within 10 % of the training eyes, 7001 to 7006 | false |

Keys: `gate/gate.json` -> `steps` -> `7 tube fields beside the training eyes`. The gate's word is 'not matched'. So, by addendum 2 (section 3): “The report does not use the word "anatomy" for R against N anywhere.” Every sentence that holds R against N “names N as "tubes with x % more (or fewer) class voxels than the eyes", x being the percentage of the five fields that train N”. **In this report arm N is: tubes with 10.6 % more class voxels than the eyes.** The report uses neither the word 'anatomy' nor the words 'the eye model' for R beside N. That the count lay outside was known before any training, from two of the six fields, and nothing was drawn again for it: “No tube field is drawn again, and the rule of 2.8 by which tube fields are drawn does not move, although the count is known to lie outside”; “So the word will probably not be earned.” And: “The gate writes both percentages and "matched" or "not matched" into `gate/gate.json`. Nothing after the gate changes the word.”

**What a tube field is.** “What arm N is without, all at once: the wiring (trees, beds as sheets, the vessels between them), the pit and the zone, the bending of the layers.” (protocol, 2.8). Its tubes are short and random: “"Cut to 30 to 600 um" is a clip” (addendum 2, 1.1), so a drawn length below 30 um was set to 30 um.

| tube field | tubes | pieces | share of tubes at 30 um | share shorter than 30 um | mean length, um |
|---|---|---|---|---|---|
| 7001 | 14,063 | 144,768 | 0.2357 | 0.0 | 102.9 |
| 7002 | 13,925 | 145,005 | 0.2335 | 0.0 | 104.1 |
| 7003 | 14,093 | 144,409 | 0.2351 | 0.0 | 102.5 |
| 7004 | 13,732 | 141,906 | 0.2361 | 0.0 | 103.3 |
| 7005 | 14,057 | 145,854 | 0.2329 | 0.0 | 103.8 |
| 7006 | 13,994 | 145,721 | 0.2337 | 0.0 | 104.1 |

Keys: `gate/gate.json` -> `steps` -> `7 tube fields beside the training eyes` -> `tubes_of_every_tube_field_printed_for_S4`.

**The word of S4.** `not decided: not trained out`, read from the runs of 4,000 steps; and in the difference R less N in L the rows 'all', 'wide' and 'capillary' do not have one sign, with either set of thresholds of N and in both sets of runs. The key `word_with_thresholds_from_eye_6006` holds the guard's word as well.

**The sentences that the word carries** (six names).

- *The words by the gate.* As above: N is tubes with 10.6 % more class voxels than the eyes.
- *Against short random tubes.* “Beside S4 the report gives the number of tubes of every tube field and the share of them at 30 um, and says that a pass of S4 is a pass against short random tubes.” (addendum 2, 1.1). And (section 3): “In both cases the sentence of 1.1 on short random tubes stands beside.” S4 has no pass. The sentence says what a pass would have been a pass against, and no more. The numbers are in the table above: 13,732 to 14,093 tubes a field, and 23.3 % to 23.6 % of them exactly 30 um long.
- *Arm N stays in stage R.* “Arm N stays in stage R either way.” (protocol, section 5, row S4). It holds whatever the word of S4 is.
- *What U is made of.* As beside S1.
- *The rows disagree in sign.* Making 1 says it of `R-N.L.all` and of `R-N.L.all.eye6006`, from the runs of 4,000 steps and from the runs of 2,000 steps. The report reads nothing from it.
- *Read at 4,000 steps.*

**The guard and the differences of S4.** Three of the five differences stand beside the row: the two that read N with the thresholds of eye 6006, and the score without a threshold.

The guard for the arms of the row: the words are the making's (`trained_out`), the losses and ratios those of `harness/runs/trained_out.json`. The line is 0.95.

| arm | word at 2,000 steps | loss after 2,000 | loss after 4,000 | ratio | word at 4,000 steps | loss after 4,000 | loss after 8,000 | ratio |
|---|---|---|---|---|---|---|---|---|
| R | `not trained out` | 0.332826 | 0.315319 | 0.947398 | `not trained out` | 0.315319 | 0.298737 | 0.947412 |
| N | `not trained out` | 0.409207 | 0.387000 | 0.945731 | `trained out` | 0.387000 | 0.369768 | 0.955473 |

**Row S4: the differences from the runs of 4,000 steps** (`comparisons`: the runs that the row is read at).

The guard 'trained out' gives these numbers no word.

| difference | first | second | score | n | d, seed 0 | d, seed 1 | d, seed 2 | mean | sd | m | b | caught nine times in ten |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `R-N.L.all` | `R` | `N` | `L.all` | 3 | -0.0033 | -0.0173 | -0.0129 | -0.0112 | 0.0072 | 0.02 | 0.02 | 0.027 |
| `R-N.U.all` | `R` | `N` | `U.all` | 3 | 0.0211 | 0.0253 | 0.0190 | 0.0218 | 0.0032 | 0.02 | 0.02 | null |
| `R-N.L.all.eye6006` | `R` | `N` | `L.all` | 3 | -0.0030 | -0.0180 | -0.0122 | -0.0110 | 0.0076 | 0.02 | 0.02 | 0.028 |
| `R-N.U.all.eye6006` | `R` | `N` | `U.all` | 3 | 0.0186 | 0.0188 | 0.0190 | 0.0188 | 0.0002 | 0.02 | 0.02 | 0.021 |
| `R-N.area_under_precision_recall.once` | `R` | `N` | `area_under_precision_recall.once` | 3 | 0.000376 | -0.010198 | -0.020475 | -0.010099 | 0.010426 | 0.02 | 0.02 | 0.034 |

Keys: `S4` -> `comparisons` -> difference -> `first`, `second`, `score`, `n`, `d`, `mean`, `sd`, `margin`, `bound`, `caught_nine_in_ten`. `null` is the making's own value. Printed with more than four decimals (their number in brackets), because a number that a test reads lies within 0.0005 of an edge of that test: `R-N.area_under_precision_recall.once` (6). No rule reads these; their margins and bounds are the format's own (`reading/records/FORMAT.md`, 2.4): `R-N.area_under_precision_recall.once`. Read with the thresholds of eye 6006 for N (the set `eye6006`), beside the row: `R-N.L.all.eye6006`, `R-N.U.all.eye6006`.

The rows beside (`rows`): the mean of the d_i of the row's own score from the same runs, and the mean recall of each side. The guard 'trained out' gives these numbers no word.

| difference | row | mean of the d_i | recall of the first | recall of the second | `rows_disagree_in_sign` |
|---|---|---|---|---|---|
| `R-N.L.all` | all | -0.0112 | 0.6589 | 0.7193 | true |
|  | wide | 0.0297 | 0.8197 | 0.8528 |  |
|  | capillary | -0.0156 | 0.6093 | 0.6781 |  |
| `R-N.U.all` | all | 0.0218 | 0.5140 | 0.5590 | false |
|  | wide | 0.0513 | 0.7027 | 0.7437 |  |
|  | capillary | 0.0251 | 0.4698 | 0.5160 |  |
| `R-N.L.all.eye6006` | all | -0.0110 | 0.6589 | 0.7048 | true |
|  | wide | 0.0229 | 0.8197 | 0.8414 |  |
|  | capillary | -0.0144 | 0.6093 | 0.6627 |  |
| `R-N.U.all.eye6006` | all | 0.0188 | 0.5140 | 0.5427 | false |
|  | wide | 0.0426 | 0.7027 | 0.7281 |  |
|  | capillary | 0.0234 | 0.4698 | 0.4995 |  |

**Row S4: the differences from the runs of 2,000 steps** (`comparisons_at_2000_steps`).

The guard 'trained out' gives these numbers no word.

| difference | first | second | score | n | d, seed 0 | d, seed 1 | d, seed 2 | mean | sd | m | b | caught nine times in ten |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `R-N.L.all` | `R` | `N` | `L.all` | 3 | -0.0237 | -0.0089 | -0.0102 | -0.0143 | 0.0082 | 0.02 | 0.02 | 0.029 |
| `R-N.U.all` | `R` | `N` | `U.all` | 3 | -0.0030 | 0.0098 | 0.0290 | 0.0119 | 0.0161 | 0.02 | 0.02 | 0.052 |
| `R-N.L.all.eye6006` | `R` | `N` | `L.all` | 3 | -0.0240 | -0.0076 | -0.0101 | -0.0139 | 0.0088 | 0.02 | 0.02 | 0.03 |
| `R-N.U.all.eye6006` | `R` | `N` | `U.all` | 3 | -0.0095 | 0.0075 | 0.0255 | 0.0079 | 0.0175 | 0.02 | 0.02 | 0.057 |
| `R-N.area_under_precision_recall.once` | `R` | `N` | `area_under_precision_recall.once` | 3 | -0.0236 | -0.0036 | -0.0160 | -0.0144 | 0.0101 | 0.02 | 0.02 | 0.033 |

Keys: `S4` -> `comparisons_at_2000_steps` -> difference -> `first`, `second`, `score`, `n`, `d`, `mean`, `sd`, `margin`, `bound`, `caught_nine_in_ten`. `null` is the making's own value. No rule reads these; their margins and bounds are the format's own (`reading/records/FORMAT.md`, 2.4): `R-N.area_under_precision_recall.once`. Read with the thresholds of eye 6006 for N (the set `eye6006`), beside the row: `R-N.L.all.eye6006`, `R-N.U.all.eye6006`.

The rows beside (`rows`): the mean of the d_i of the row's own score from the same runs, and the mean recall of each side. The guard 'trained out' gives these numbers no word.

| difference | row | mean of the d_i | recall of the first | recall of the second | `rows_disagree_in_sign` |
|---|---|---|---|---|---|
| `R-N.L.all` | all | -0.0143 | 0.6463 | 0.7152 | true |
|  | wide | 0.0203 | 0.8132 | 0.8638 |  |
|  | capillary | -0.0191 | 0.5949 | 0.6694 |  |
| `R-N.U.all` | all | 0.0119 | 0.5197 | 0.5753 | false |
|  | wide | 0.0355 | 0.7198 | 0.7814 |  |
|  | capillary | 0.0132 | 0.4730 | 0.5272 |  |
| `R-N.L.all.eye6006` | all | -0.0139 | 0.6463 | 0.6955 | true |
|  | wide | 0.0105 | 0.8132 | 0.8492 |  |
|  | capillary | -0.0168 | 0.5949 | 0.6481 |  |
| `R-N.U.all.eye6006` | all | 0.0079 | 0.5197 | 0.5526 | false |
|  | wide | 0.0233 | 0.7198 | 0.7602 |  |
|  | capillary | 0.0112 | 0.4730 | 0.5042 |  |

**What stands beside S4.** The protocol asks (4.2): “The rule of section 5 reads N with the thresholds of tube field 7006. Beside it the report gives N with thresholds set on eye 6006 in the random family, and the score without a threshold (3.6) for R and for N.” Both are in the tables above as differences, and in Annex 3.9 and 3.8 run by run. The protocol's sentence “If a reading of R against N holds with the first thresholds and not with the second, the report says in the same sentence that it depends on where the threshold was set.” is not said: under the guard's word the report gives no reading of R against N, with either set of thresholds.

**Beside S4: one check on the noise in the tube fields.** The gate's check C2 (c) asks that the largest noise over the samples of a noise zone lies within 10 % of what the instrument model gives for the zone. In a tube field it is printed and not asked. Addendum 2 (8.2): “The report gives the 36 numbers beside S4 and says what they show: in a tube field the outer zone's largest noise lies in a sample centred outside the zone at about a quarter of the A-scans, where an eye has about a tenth, so the samples of the outer zone show less of the chain's zone noise in a tube field (0.90 to 0.94 of its mean in the six scans read so far) than in an eye (0.93 to 0.98).” “That is one more thing that parts the tube fields from the eyes, and it comes from layers that do not bend (2.8).” The 36 numbers, for the outer zone, as a share of the mean:

| tube field | scan 0 | scan 1 | scan 2 | scan 3 | scan 4 | scan 5 |
|---|---|---|---|---|---|---|
| 7001 | 0.9316 | **0.8975** (outside) | 0.9446 | 0.9297 | 0.9192 | 0.9935 |
| 7002 | 0.9406 | 0.9188 | 1.0002 | 0.9176 | 0.9416 | 0.939 |
| 7003 | 0.9142 | 0.9211 | 0.9463 | 0.9192 | 0.9363 | 0.9495 |
| 7004 | 0.9563 | 0.9395 | 0.9857 | 0.9383 | 0.9945 | 0.9355 |
| 7005 | 0.9341 | 0.9408 | 0.9336 | 0.9902 | 0.9288 | 0.9244 |
| 7006 | 0.9093 | 0.9375 | 0.9001 | 0.9455 | 0.9858 | 0.939 |

Keys: `gate/gate.json` -> `steps` -> `9 printed for the report` -> `by_the_maker` -> `C1_to_C4_of_the_training_scans_printed_and_not_asked` -> `rows` -> `C2c` (the first number of `zone1`; all four numbers of each scan are in Annex 6.4). One scan lies outside the bound of 0.90: tube field 7001, random family, scan 1, with 0.8975. It is a training scan of arm N. The price is said in the fixed text and here: “This was decided after the number 0.8975 was seen. It moves no rule, no range and no bound, and it is the reading of 2.7 as version 2 fixed it; the price is said here and in the report.”

**Beside S4: the least room of each check over the training scans.** “The report gives the least room of each check over the training scans and names every scan that lies outside a bound, beside the readings of the arm that is trained on it.” “No scan is drawn again and no range is moved for a training scan.” (addendum 2, 8.3).

| check | least room | the scan | scans read |
|---|---|---|---|
| C1 | 0.0183 | field 6005, `random`, scan 4 | 126 |
| C2a | 0.0814 | field 6004, `held`, scan 4 | 126 |
| C2b | 0.2615 | field 6001, `random`, scan 4 | 126 |
| C2c | -0.0025 | field 7001, `random`, scan 1 | 96 |
| C3i | 0.3092 | field 7006, `random`, scan 4 | 126 |
| C3ii | 0.1 | field 6001, `fixed`, scan 0 | 126 |
| C4_dice | 0.2367 | field 7004, `random`, scan 0 | 126 |
| C4_lift | 0.0303 | field 7004, `random`, scan 0 | 126 |

Keys: `gate/gate.json` -> ... -> `least_room_of_each_bound`, `scans_outside_a_bound`. Below 0 the scan lies outside its bound. 126 training scans were printed. One lies outside a bound: tube field 7001, random family, scan 1 (instrument seed 700101), in C2 (c). It trains arm N, which S4 and the wiring half of S4-K read.

**How sharp the test was (S4).** See the column 'caught nine times in ten' of the two tables of differences above.

**The question of S4-K.** Artery or vein. The row has two halves. Wiring: “S4-K, wiring: K2 of R less K2 of N.” Here too N is tubes with 10.6 % more class voxels than the eyes. Depth (addendum 1, A.10): “S4-K, depth: K2 of R less K2 of 2D-V, in both forms of 3.6.” Both forms are: all vessels, and without the largest vessel of each kind.

**The word of S4-K.** `not decided: not trained out`, read from the runs of 4,000 steps. Both halves hold the guard's word.

**The sentences that the word carries** (four names).

- *On about 32 vessels of two eyes.* “Every sentence about K says "on about 32 vessels of two eyes" and gives the share of the largest run.” (protocol, section 5, row S4-K). And (section 1): “K, the score of artery against vein, is a reading on about 32 vessels of two eyes.” “A difference in K says how these vessels were called. It says nothing beyond these two eyes.” By the frozen scores eye 6007 has 8 artery runs and 6 vein runs, eye 6008 has 10 and 8: together 32. The largest artery run holds 0.2070 of the artery voxels of K and the largest vein run 0.3594 of the vein voxels (making 1, `extra` -> `runs`, `largest_run_share`: the mean over the twelve main test volumes, for the run of R's seed 0 that the row reads).
- *The references see 4.5 times the A-scans.* “A 2D reference is taught with the window and batch of its own harness and sees 4.5 times the A-scans of a 3D arm a step. This favours the references.” (addendum 1, A.10). The same passage goes on: “Both sides are held to 'trained out' (4.2), so a difference is not how far each has come; the report says the 4.5 beside S5 and S4-K.” Both sides were held to the guard, and arm R did not meet it. So in this run a difference may be how far each has come.
- *The words by the gate.* For the wiring half, as beside S4.
- *Read at 4,000 steps.*

**The guard and the differences of S4-K.**

The guard for the arms of the row (2D-P is an arm of no row and stands after them): the words are the making's (`trained_out`), the losses and ratios those of `harness/runs/trained_out.json`. The line is 0.95.

| arm | word at 2,000 steps | loss after 2,000 | loss after 4,000 | ratio | word at 4,000 steps | loss after 4,000 | loss after 8,000 | ratio |
|---|---|---|---|---|---|---|---|---|
| R | `not trained out` | 0.332826 | 0.315319 | 0.947398 | `not trained out` | 0.315319 | 0.298737 | 0.947412 |
| N | `not trained out` | 0.409207 | 0.387000 | 0.945731 | `trained out` | 0.387000 | 0.369768 | 0.955473 |
| 2D-V | `trained out` | 0.376142 | 0.364920 | 0.970168 | `trained out` | 0.364920 | 0.356587 | 0.977163 |
| 2D-P | `trained out` | 0.283875 | 0.275659 | 0.971057 | null | - | - | - |

**Row S4-K: the differences from the runs of 4,000 steps** (`comparisons`: the runs that the row is read at). In a difference against 2D-P, R is read at the steps of the table and 2D-P at 2,000 steps (`reading/records/FORMAT.md`, 2.4).

The guard 'trained out' gives these numbers no word.

| difference | first | second | score | n | d, seed 0 | d, seed 1 | d, seed 2 | mean | sd | m | b | caught nine times in ten |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `R-N.K2` | `R` | `N` | `K2` | 3 | 0.3722 | 0.1408 | 0.1056 | 0.2062 | 0.1448 | 0.05 | 0.02 | 0.466 |
| `R-N.K2.without_largest` | `R` | `N` | `K2.without_largest` | 3 | 0.3981 | 0.0999 | 0.0811 | 0.1930 | 0.1778 | 0.05 | 0.02 | 0.572 |
| `R-2D-V.K2` | `R` | `2D-V` | `K2` | 3 | 0.2904 | 0.2212 | 0.1863 | 0.2326 | 0.0530 | 0.02 | null | null |
| `R-2D-V.K2.without_largest` | `R` | `2D-V` | `K2.without_largest` | 3 | 0.3029 | 0.2422 | 0.1992 | 0.2481 | 0.0521 | 0.02 | null | null |
| `R-2D-P.K2` | `R` | `2D-P` | `K2` | 3 | 0.2690 | 0.2717 | 0.2338 | 0.2582 | 0.0211 | 0.02 | null | null |
| `R-2D-P.K2.without_largest` | `R` | `2D-P` | `K2.without_largest` | 3 | 0.2926 | 0.2820 | 0.2606 | 0.2784 | 0.0163 | 0.02 | null | null |

Keys: `S4-K` -> `comparisons` -> difference -> `first`, `second`, `score`, `n`, `d`, `mean`, `sd`, `margin`, `bound`, `caught_nine_in_ten`. `null` is the making's own value. No rule reads these; their margins and bounds are the format's own (`reading/records/FORMAT.md`, 2.4): `R-2D-P.K2`, `R-2D-P.K2.without_largest`. The wiring half reads `R-N.K2` and `R-N.K2.without_largest`, the depth half `R-2D-V.K2` and `R-2D-V.K2.without_largest` (`reading/records/FORMAT.md`, 2.4).

**Row S4-K: the differences from the runs of 2,000 steps** (`comparisons_at_2000_steps`). In a difference against 2D-P, R is read at the steps of the table and 2D-P at 2,000 steps (`reading/records/FORMAT.md`, 2.4).

The guard 'trained out' gives these numbers no word.

| difference | first | second | score | n | d, seed 0 | d, seed 1 | d, seed 2 | mean | sd | m | b | caught nine times in ten |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `R-N.K2` | `R` | `N` | `K2` | 3 | -0.0287 | 0.1849 | 0.1048 | 0.0870 | 0.1079 | 0.05 | 0.02 | 0.347 |
| `R-N.K2.without_largest` | `R` | `N` | `K2.without_largest` | 3 | -0.0035 | 0.1760 | 0.1065 | 0.0930 | 0.0905 | 0.05 | 0.02 | 0.291 |
| `R-2D-V.K2` | `R` | `2D-V` | `K2` | 3 | -0.0007 | 0.1981 | 0.0039 | 0.0671 | 0.1135 | 0.02 | null | 0.365 |
| `R-2D-V.K2.without_largest` | `R` | `2D-V` | `K2.without_largest` | 3 | 0.0619 | 0.2005 | 0.0581 | 0.1068 | 0.0812 | 0.02 | null | 0.261 |
| `R-2D-P.K2` | `R` | `2D-P` | `K2` | 3 | -0.0141 | 0.1880 | -0.0226 | 0.0504 | 0.1193 | 0.02 | null | 0.384 |
| `R-2D-P.K2.without_largest` | `R` | `2D-P` | `K2.without_largest` | 3 | 0.0149 | 0.1972 | 0.0431 | 0.0851 | 0.0981 | 0.02 | null | 0.316 |

Keys: `S4-K` -> `comparisons_at_2000_steps` -> difference -> `first`, `second`, `score`, `n`, `d`, `mean`, `sd`, `margin`, `bound`, `caught_nine_in_ten`. `null` is the making's own value. No rule reads these; their margins and bounds are the format's own (`reading/records/FORMAT.md`, 2.4): `R-2D-P.K2`, `R-2D-P.K2.without_largest`. The wiring half reads `R-N.K2` and `R-N.K2.without_largest`, the depth half `R-2D-V.K2` and `R-2D-V.K2.without_largest` (`reading/records/FORMAT.md`, 2.4).

**What stands beside S4-K.** K2 in both forms for every run, with K3, Kv, the share of the largest run of each kind and the number of runs: Annex 3.5. “A difference in K counts only when it counts in both forms (section 5). Beside every K stands the share of its voxels that the largest run of each kind holds.” (protocol, 3.6). The second form, as addendum 2 fixes it (1.5): “In the second form a pixel counts when it counts in the first form and its A-scan holds no voxel of the largest artery run or of the largest vein run of its eye.” K3 and Kv are read by no row; of Kv the protocol says: “It is printed with the number of runs; no rule reads it.” The reference of K: “For K the reference is the rule 'every voxel (K2: every pixel) is of the kind that is commoner among the K voxels (the K2 pixels) of the truth of eye 6006'. The gate prints which kind that is.” (addendum 1, A.15). The commoner kind on eye 6006 is vein (Annex 3.5 and 6.7). Which kind is on top where an A-scan holds both: “At the pixels with both kinds the 3D networks are asked which is on top; that share is reported.” (Annex 3.5). The differences against the second 2D reference, 2D-P, are in the table above; no rule reads them. The differences of K2 of R in its own family stand in row S5 and belong beside the depth half as well. The one training scan outside a bound (above) trains arm N.

**How sharp the test was (S4-K).** See the column 'caught nine times in ten' of the two tables of differences above.

**What the words of S4 and S4-K do not show.** They do not show that a network taught on eyes finds lumen better than one taught on tubes with 10.6 % more class voxels than the eyes, and they do not show that tubes teach as much. They do not show whether the simulated wiring carries a cue for artery and vein, nor whether depth helps to tell the two apart.

### Row S5: picture against volume

**The question.** Can a picture show what a volume adds? The answers of arm R are projected to a picture and held beside the 2D reference 2D-V, which saw the same volumes without depth. The table of the rule (addendum 1, A.10): “S5, picture against volume: P of R less the same score of 2D-V, on each of the three 2D labels and on K2.”

**The word.** `not decided: not trained out`, read from the runs of 4,000 steps.

**The sentences that the word carries** (three names).

- *The references see 4.5 times the A-scans.* As beside S4-K: “A 2D reference is taught with the window and batch of its own harness and sees 4.5 times the A-scans of a 3D arm a step. This favours the references.” Both sides were held to the guard, and arm R did not meet it; so in this run a difference may be how far each has come.
- *On about 32 vessels of two eyes.* As beside S4-K, for K2: 8 and 6 runs in eye 6007, 10 and 8 in eye 6008; the largest run holds 0.2070 of the artery voxels and 0.3594 of the vein voxels.
- *Read at 4,000 steps.*

**The guard and the differences.** The first five differences are those of the row. The other ten stand beside: “Beside both, with no rule reading them: the same differences against 2D-P on the pictures of the twelve main test scans, and R on its four own-family test volumes (eyes 6007 and 6008, q = 0 and 1) less 2D-P on the pictures of the same four scans.” (addendum 1, A.10). For these ten the report prints numbers only: “The margins, bounds and tests of the comparisons that no rule reads (`R-N.area_under_precision_recall.once`, every `R-2D-P.*` and `R.own_family-2D-P.*`) are this file's own: the report prints no "counts" or "within" for them as if a rule had read them.” (FORMAT, 2.4).

The guard for the arms of the row (2D-P is an arm of no row and stands after them): the words are the making's (`trained_out`), the losses and ratios those of `harness/runs/trained_out.json`. The line is 0.95.

| arm | word at 2,000 steps | loss after 2,000 | loss after 4,000 | ratio | word at 4,000 steps | loss after 4,000 | loss after 8,000 | ratio |
|---|---|---|---|---|---|---|---|---|
| R | `not trained out` | 0.332826 | 0.315319 | 0.947398 | `not trained out` | 0.315319 | 0.298737 | 0.947412 |
| 2D-V | `trained out` | 0.376142 | 0.364920 | 0.970168 | `trained out` | 0.364920 | 0.356587 | 0.977163 |
| 2D-P | `trained out` | 0.283875 | 0.275659 | 0.971057 | null | - | - | - |

**Row S5: the differences from the runs of 4,000 steps** (`comparisons`: the runs that the row is read at). In a difference against 2D-P, R is read at the steps of the table and 2D-P at 2,000 steps (`reading/records/FORMAT.md`, 2.4).

The guard 'trained out' gives these numbers no word.

| difference | first | second | score | n | d, seed 0 | d, seed 1 | d, seed 2 | mean | sd | m | b | caught nine times in ten |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `R-2D-V.P.lumen` | `R` | `2D-V` | `P.lumen` | 3 | -0.004613 | -0.012731 | -0.007792 | -0.008379 | 0.004090 | 0.02 | 0.02 | 0.024 |
| `R-2D-V.P.large` | `R` | `2D-V` | `P.large` | 3 | -0.0936 | -0.0886 | -0.0832 | -0.0885 | 0.0052 | 0.02 | 0.02 | 0.024 |
| `R-2D-V.P.capillary` | `R` | `2D-V` | `P.capillary` | 3 | -0.0361 | -0.0406 | -0.0341 | -0.0370 | 0.0033 | 0.02 | 0.02 | 0.023 |
| `R-2D-V.K2` | `R` | `2D-V` | `K2` | 3 | 0.2904 | 0.2212 | 0.1863 | 0.2326 | 0.0530 | 0.02 | 0.02 | null |
| `R-2D-V.K2.without_largest` | `R` | `2D-V` | `K2.without_largest` | 3 | 0.3029 | 0.2422 | 0.1992 | 0.2481 | 0.0521 | 0.02 | 0.02 | null |
| `R-2D-P.P.lumen` | `R` | `2D-P` | `P.lumen` | 3 | -0.0345 | -0.0437 | -0.0370 | -0.0384 | 0.0047 | 0.02 | 0.02 | 0.024 |
| `R-2D-P.P.large` | `R` | `2D-P` | `P.large` | 3 | -0.0687 | -0.0623 | -0.0538 | -0.0616 | 0.0075 | 0.02 | 0.02 | 0.027 |
| `R-2D-P.P.capillary` | `R` | `2D-P` | `P.capillary` | 3 | -0.0664 | -0.0739 | -0.0637 | -0.0680 | 0.0053 | 0.02 | 0.02 | 0.025 |
| `R-2D-P.K2` | `R` | `2D-P` | `K2` | 3 | 0.2690 | 0.2717 | 0.2338 | 0.2582 | 0.0211 | 0.02 | 0.02 | null |
| `R-2D-P.K2.without_largest` | `R` | `2D-P` | `K2.without_largest` | 3 | 0.2926 | 0.2820 | 0.2606 | 0.2784 | 0.0163 | 0.02 | 0.02 | null |
| `R.own_family-2D-P.P.lumen` | `R.own_family` | `2D-P.four_pictures` | `P.lumen` | 3 | 0.001093 | -0.001078 | 0.000227 | 0.000081 | 0.001092 | 0.02 | 0.02 | 0.021 |
| `R.own_family-2D-P.P.large` | `R.own_family` | `2D-P.four_pictures` | `P.large` | 3 | -0.0612 | -0.0617 | -0.0638 | -0.0622 | 0.0014 | 0.02 | 0.02 | 0.022 |
| `R.own_family-2D-P.P.capillary` | `R.own_family` | `2D-P.four_pictures` | `P.capillary` | 3 | -0.0041 | -0.0082 | -0.0076 | -0.0066 | 0.0022 | 0.02 | 0.02 | 0.022 |
| `R.own_family-2D-P.K2` | `R.own_family` | `2D-P.four_pictures` | `K2` | 3 | 0.3301 | 0.2954 | 0.2954 | 0.3070 | 0.0200 | 0.02 | 0.02 | null |
| `R.own_family-2D-P.K2.without_largest` | `R.own_family` | `2D-P.four_pictures` | `K2.without_largest` | 3 | 0.3422 | 0.3032 | 0.3159 | 0.3204 | 0.0199 | 0.02 | 0.02 | null |

Keys: `S5` -> `comparisons` -> difference -> `first`, `second`, `score`, `n`, `d`, `mean`, `sd`, `margin`, `bound`, `caught_nine_in_ten`. `null` is the making's own value. Printed with more than four decimals (their number in brackets), because a number that a test reads lies within 0.0005 of an edge of that test: `R-2D-V.P.lumen` (6), `R.own_family-2D-P.P.lumen` (6). No rule reads these; their margins and bounds are the format's own (`reading/records/FORMAT.md`, 2.4): `R-2D-P.P.lumen`, `R-2D-P.P.large`, `R-2D-P.P.capillary`, `R-2D-P.K2`, `R-2D-P.K2.without_largest`, `R.own_family-2D-P.P.lumen`, `R.own_family-2D-P.P.large`, `R.own_family-2D-P.P.capillary`, `R.own_family-2D-P.K2`, `R.own_family-2D-P.K2.without_largest`.

**Row S5: the differences from the runs of 2,000 steps** (`comparisons_at_2000_steps`). In a difference against 2D-P, R is read at the steps of the table and 2D-P at 2,000 steps (`reading/records/FORMAT.md`, 2.4).

The guard 'trained out' gives these numbers no word.

| difference | first | second | score | n | d, seed 0 | d, seed 1 | d, seed 2 | mean | sd | m | b | caught nine times in ten |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `R-2D-V.P.lumen` | `R` | `2D-V` | `P.lumen` | 3 | -0.0150 | -0.0126 | -0.0096 | -0.0124 | 0.0027 | 0.02 | 0.02 | 0.022 |
| `R-2D-V.P.large` | `R` | `2D-V` | `P.large` | 3 | -0.0766 | -0.0618 | -0.0919 | -0.0767 | 0.0151 | 0.02 | 0.02 | 0.049 |
| `R-2D-V.P.capillary` | `R` | `2D-V` | `P.capillary` | 3 | -0.0441 | -0.0458 | -0.0352 | -0.0417 | 0.0057 | 0.02 | 0.02 | 0.025 |
| `R-2D-V.K2` | `R` | `2D-V` | `K2` | 3 | -0.0007 | 0.1981 | 0.0039 | 0.0671 | 0.1135 | 0.02 | 0.02 | 0.365 |
| `R-2D-V.K2.without_largest` | `R` | `2D-V` | `K2.without_largest` | 3 | 0.0619 | 0.2005 | 0.0581 | 0.1068 | 0.0812 | 0.02 | 0.02 | 0.261 |
| `R-2D-P.P.lumen` | `R` | `2D-P` | `P.lumen` | 3 | -0.0459 | -0.0440 | -0.0404 | -0.0434 | 0.0028 | 0.02 | 0.02 | 0.023 |
| `R-2D-P.P.large` | `R` | `2D-P` | `P.large` | 3 | -0.0545 | -0.0391 | -0.0623 | -0.0520 | 0.0118 | 0.02 | 0.02 | 0.038 |
| `R-2D-P.P.capillary` | `R` | `2D-P` | `P.capillary` | 3 | -0.0771 | -0.0797 | -0.0673 | -0.0747 | 0.0066 | 0.02 | 0.02 | 0.026 |
| `R-2D-P.K2` | `R` | `2D-P` | `K2` | 3 | -0.0141 | 0.1880 | -0.0226 | 0.0504 | 0.1193 | 0.02 | 0.02 | 0.384 |
| `R-2D-P.K2.without_largest` | `R` | `2D-P` | `K2.without_largest` | 3 | 0.0149 | 0.1972 | 0.0431 | 0.0851 | 0.0981 | 0.02 | 0.02 | 0.316 |
| `R.own_family-2D-P.P.lumen` | `R.own_family` | `2D-P.four_pictures` | `P.lumen` | 3 | -0.004812 | -0.001364 | -0.002888 | -0.003021 | 0.001728 | 0.02 | 0.02 | 0.022 |
| `R.own_family-2D-P.P.large` | `R.own_family` | `2D-P.four_pictures` | `P.large` | 3 | -0.0676 | -0.0557 | -0.0651 | -0.0628 | 0.0062 | 0.02 | 0.02 | 0.026 |
| `R.own_family-2D-P.P.capillary` | `R.own_family` | `2D-P.four_pictures` | `P.capillary` | 3 | -0.0092 | -0.0141 | -0.0063 | -0.0098 | 0.0040 | 0.02 | 0.02 | 0.023 |
| `R.own_family-2D-P.K2` | `R.own_family` | `2D-P.four_pictures` | `K2` | 3 | -0.0136 | 0.2437 | 0.0699 | 0.1000 | 0.1313 | 0.02 | 0.02 | 0.422 |
| `R.own_family-2D-P.K2.without_largest` | `R.own_family` | `2D-P.four_pictures` | `K2.without_largest` | 3 | 0.0176 | 0.2548 | 0.1199 | 0.1308 | 0.1190 | 0.02 | 0.02 | 0.383 |

Keys: `S5` -> `comparisons_at_2000_steps` -> difference -> `first`, `second`, `score`, `n`, `d`, `mean`, `sd`, `margin`, `bound`, `caught_nine_in_ten`. `null` is the making's own value. Printed with more than four decimals (their number in brackets), because a number that a test reads lies within 0.0005 of an edge of that test: `R.own_family-2D-P.P.lumen` (6). No rule reads these; their margins and bounds are the format's own (`reading/records/FORMAT.md`, 2.4): `R-2D-P.P.lumen`, `R-2D-P.P.large`, `R-2D-P.P.capillary`, `R-2D-P.K2`, `R-2D-P.K2.without_largest`, `R.own_family-2D-P.P.lumen`, `R.own_family-2D-P.P.large`, `R.own_family-2D-P.P.capillary`, `R.own_family-2D-P.K2`, `R.own_family-2D-P.K2.without_largest`.

**What stands beside.** P on the three labels for every run, each beside its floor: “Beside every P stands the Dice of 'every A-scan marked' on that label” (addendum 1, A.10). On the label 'lumen' the floor is high, because the label holds most pixels of a field: “so a method that marks every pixel has a Dice of 0.80 to 0.85 on it; that number stands beside every P on "lumen"” (protocol, 3.6). For the run of R's seed 0 that the row reads, the floors are 0.8103 (lumen), 0.1647 (large) and 0.7061 (capillary) (making 1, `extra` -> `every_pixel_marked`). All runs: Annex 3.6. 2D-P beside 2D-V: Annex 3.11.

**How sharp the test was.** See the column 'caught nine times in ten' of the two tables of differences above.

**What the word does not show.** It does not show whether a projection can show what a volume adds. It does not decide how the first reading on real labels may be read (section H).

## D. THE GUARDS

This section says what stood guard over the reading, and that each part ran as it was fixed. None of it holds one arm against another.

### D.1 Trained out

The guard gave every row its word; the section 'THE GUARD' above has its numbers. Three things more.

**It was computed again.** A third hand, which wrote neither making, wrote the rule down from the fixed texts and then computed the guard again from the records of the trainings (`harness/runs/{arm}_s0/record.json` and the records of the twins, key `fixed_windows_lumen_loss`): the 28 losses, 14 ratios and 14 words are those of `trained_out.json`, with a largest difference of 0.0. Each of the 14 twins is the run that the text names: seed 0 again, the same files with the same digests, the same family and fields, the same window, batch and rate (`report/third.json` -> `the_guard`). The step that made the tables held the same: each ratio is the second loss over the first, and each word lies on the side of the line that its ratio has (`report/tables/checks.json`).

**What is not known.** Two things. At how many steps arm R would be trained out is not known: the guard measured that 2,000 steps and 4,000 steps were not enough by its line, and no text names a longer twin. And the text asks the line of seed 0 only, and each arm has one twin of 8,000 steps; so how far the ratio at 4,000 steps moves from seed to seed is not known.

**Beside the guard, and read by no rule: how far a ratio moves from one training to the next.** Arm R's ratio lies 0.0026 from the line. A reader who weighs that needs to know how far such a ratio moves between two trainings that differ in their random numbers alone. The records hold it for 2,000 steps. The six arms that were trained again have runs of 2,000 steps and of 4,000 steps for seeds 1 and 2 as well. Each is a training of its own from its first step, and the run of 4,000 steps draws other windows than the run of 2,000 steps, as a twin does. Every run wrote its loss on the same 64 windows into its record. So the ratio from 2,000 to 4,000 steps can be worked out for three seeds of these arms. The text does not ask for it. The guard reads seed 0 alone, no rule reads the other two, and no word changes by them.

| arm | seed | loss after 2,000 steps (run of that seed) | loss after 4,000 steps (run of that seed with 4,000 steps) | ratio (computed) | read by the guard |
|---|---|---|---|---|---|
| R | 0 | 0.332826 | 0.315319 | 0.947398 | yes |
| R | 1 | 0.340623 | 0.316892 | 0.930330 | no |
| R | 2 | 0.336941 | 0.318456 | 0.945137 | no |
| H | 0 | 0.360137 | 0.346419 | 0.961908 | yes |
| H | 1 | 0.370522 | 0.344849 | 0.930714 | no |
| H | 2 | 0.368941 | 0.348006 | 0.943257 | no |
| N | 0 | 0.409207 | 0.387000 | 0.945731 | yes |
| N | 1 | 0.416799 | 0.392654 | 0.942072 | no |
| N | 2 | 0.411409 | 0.389834 | 0.947559 | no |
| Z | 0 | 0.330502 | 0.311326 | 0.941980 | yes |
| Z | 1 | 0.361462 | 0.328541 | 0.908921 | no |
| Z | 2 | 0.346489 | 0.321953 | 0.929187 | no |
| X | 0 | 0.350518 | 0.331000 | 0.944318 | yes |
| X | 1 | 0.350232 | 0.334278 | 0.954447 | no |
| X | 2 | 0.354075 | 0.336590 | 0.950618 | no |
| 2D-V | 0 | 0.376142 | 0.364920 | 0.970168 | yes |
| 2D-V | 1 | 0.375322 | 0.362842 | 0.966747 | no |
| 2D-V | 2 | 0.377910 | 0.367309 | 0.971947 | no |

Keys: `harness/runs/{arm}_s{seed}/record.json` and `harness/runs/{arm}_s{seed}_4000/record.json` -> `fixed_windows_lumen_loss`; the freeze names every one of these records. Between the three seeds of an arm the ratio differs by 0.005 to 0.033 (computed here: the largest ratio of an arm less its smallest; the least and the greatest of the six arms). At 4,000 steps there is one twin of 8,000 steps an arm, so no such spread can be given there, where the deciding word was given. The report draws nothing from these numbers, and it tells no word that another seed 'would have given': the table has no column for the side of the line.

### D.2 The largest vessel, and the rows

The other two guards of the protocol (section 5): “(2) The largest vessel: a difference in K counts only when it also counts with the largest run of each kind left out of each eye (3.6). (3) The rows: every reading of L and U is given for the row "all" and beside it for the rows "wide" and "capillary" with their recall; where a test names the capillary row, that row has to pass it too.” Both were kept in what is printed: K2 stands in both forms beside the share of the largest run (section C, rows S4-K and S5; Annex 3.5), and L and U stand in three rows with their recalls (section C; Annex 3.2 and 3.3). No word rests on them here.

### D.3 The cuts: none

A cut would have dropped trainings if time had run out. Addendum 2 (section 5): “No budget of hours is written with this addendum”. No budget of hours stood when the queue started (`harness/runs/queue_start.json` -> `budget_stood`: false), and the number of cuts in force when the queue's first job on the test eyes started is 0 (`harness/runs/test_eyes_begun.json` -> `cut`; the same in every row of making 1). Nothing was cut: every arm, every seed and every twin was trained.

### D.4 Seeds 3 and 4, and step 11

The rule has one second try. Where a row comes out 'not decided' by its tests, two more seeds are trained, once: “if a reading comes out 'not decided' and, in at least one score that its row of the table names, the test is not decided and the standard deviation of that score's d_i is above half the margin” (addendum 1, A.15, point 3). And then no more (protocol, section 5): “No margin is moved after a score is seen. No third round.”

**No row called the second try.** A row under the guard's word calls none (FORMAT, 2.5: “`seeds_3_and_4.called` is then false.”). In making 1 the key `seeds_3_and_4` is `called`: false, `arms`: none, `trained`: false in all seven rows.

**Step 11 was not started.** Step 11 of the queue is the training of seeds 3 and 4. The files `step_11.json`, `STEP_11_ENDED` and `scores_step_11.json` do not stand in `harness/runs`. A fault of step 11 had been found when the queue had scored no network yet, and a mend had been fixed by digest (amendment A27; section F, items 19 and 22). The mend was not put in place: “If no row needs the mend, the harness stays as it was gated.” (A27, point 3). The harness stayed as the gate had passed it. No row called, so there is no row of which to say whether its seeds were trained at its steps.

**No five-seed numbers.** “Where an arm has five seeds for another reading, the five-seed numbers are printed beside and change no word.” (addendum 1, A.15). No arm has seeds 3 and 4, so no such number stands beside any row (`comparisons_on_five_seeds` is `null` in all seven rows).

### D.5 The gate before the queue

The volumes and the code were checked before any training. What the gate asks of the families (addendum 1, B.6): “The gate asks: fixed, random and held pass C1 to C4; as built fails C1, C2, C3 and C4; C5 holds for all four families.” And (protocol, 2.7): “If a family that must pass fails, or C5 does not hold, no training starts.” The gate passed on 5 December 2026 at 12:44:27 UTC, with all 16 of its steps (`gate/report.md`: 'Verdict: PASSES'; `gate/gate.json` -> `passes`). In plain words: the three formed families passed the checks, the control family (the stack as built) failed them as it must, and no label writes the input. The gate's word on the tube fields is in section C, row S4.

### D.6 The queue, and who saw what

**The queue ran once, to its end.** It started on 5 December 2026 at 13:05:20 UTC and ended on 6 December at 02:41:15 UTC with the line 'queue ended: every job is done' (`harness/runs/queue.log`, `QUEUE_ENDED`, `queue_start.json`). Its last steps in the protocol's order (section 6): “(8) Thresholds on the threshold fields. (9) The test eyes, once. (10) The freeze.” It ran 143 jobs, none with another exit code than 0: the search of the rules on eye 6006, 50 trainings, the two words of the guard (at 2,000 and at 4,000 steps), 42 jobs of thresholds, the second scorer on the threshold fields, the two scorers held against each other there, the search of the rules held against both scorers, the rules on the test eyes, 42 runs on the test eyes, the second scorer, and the freeze (Annex 7.6).

**Who opened a score, and when.** The rule (addendum 2, section 4, point 5): “Until the file `QUEUE_ENDED` stands, no person and no process outside the queue opens the test part of a record, `scores.json`, `scores_second.json` or a file of answers on eye 6007 or 6008, with any tool”. By the coordinator's account nobody opened a score while the queue ran, and the command that printed the scores, begun at 02:48:06 UTC, was the first outside the queue to read them. No file can show that nobody opened a file. What the files show is this: the file `QUEUE_ENDED` holds 02:41:15 UTC and the printing began at 02:48:06 UTC (`report_printed_0248.started`); and the command that prints the scores refuses to run before `QUEUE_ENDED` stands (`harness/README.md`). What the coordinator had read of the scores when this report was ordered, at 02:55 UTC, is written down (amendment A28, point 5): “the printed file, trained_out.json, freeze.json, and of making 1 the word, the sentence names, the guard, the steps, the call and the cut of each row”. The one direct look into the queue's folder, at its start, is item 17 of section F; no record and no score was opened then.

**The queue scored 42 of the 50 trained networks on the test eyes, each once, and the eyes are no longer unseen.** The rule (addendum 2, section 7): “Each run is read on the test eyes once.” The same section says what 'read once' covers: “"Read once" (the table of 2.1 and step 9 of section 6) stands for everything after 04:07 UTC.” Every run that has scores (42 of the 50 trainings; the eight twins that only the guard reads have none) was scored on eyes 6007 and 6008 once, by the queue's own step; its first job on the test eyes started at 02:09:14 UTC on 6 December (`test_eyes_begun.json` -> `first_job`, `written`). These scores are printed. So the two eyes are no longer unseen for anything that follows. 'Read once' is not the whole of it: before any training of the queue, a trial of the scoring code had read one scan of test eye 6007, and three more reads of a test eye scored no method (section F, items 1, 5, 9, 12, 13 and 28).

### D.7 The two scorers

“Every score that a test of section 5 reads is computed by the harness and again by a second scorer that shares no code with it and reads only the saved answers and the truth files; the two must agree to 1e-6.” (protocol, section 6). Addendum 2 (section 2): “They are held against each other twice: on the answers of the threshold fields before the first job of step 9 starts, and on all answers at the freeze.” And: “The queue does not read the test eyes while they disagree.”

| when | numbers compared | largest difference | disagreements | agree |
|---|---|---|---|---|
| on the answers of the threshold fields, before the queue's first job on the test eyes (written 2026-12-06T02:06:52Z) | 7,974 | 5.204170427930421e-18 | 0 | true |
| on all answers, at the freeze (written 2026-12-06T02:41:14Z) | 23,748 | 5.551115123125783e-17 | 0 | true |

Keys: `harness/runs/scorers_on_the_threshold_fields.json` and `harness/runs/freeze.json` -> `two_scorers`. The second scorer made what the scan could show itself, as the rule asks. The two never disagreed, so nothing was left to the coordinator to decide.

**The search of the rules was held against both scorers.** “THE NUMBERS BY WHICH THE RULES WERE CHOSEN ARE HELD AGAINST BOTH SCORERS BEFORE STEP 9.” (amendment A21, point 1). Before the queue's first job on the test eyes: 364 numbers compared, largest difference 1.1102230246251565e-16, agree (`harness/runs/rules_against_the_scorers.json`, written 2026-12-06T02:09:14Z). Before the queue started, the coordinator's own check had compared 3,668 numbers with a largest difference of 0.0 (section F, item 18).

**One score was computed once.** “The score without a threshold is computed once, by the harness, and is marked so.” (protocol, section 6). It is the area under precision against recall (Annex 3.8); no rule reads it.

**Which scorer the words were read from.** “A reading reads the harness's scorer (`scores.json`), not the second scorer's file (SILENCES 1).” (FORMAT, 1.1). The harder way, a test that holds only by the numbers of both scorers, stands in no text and was not built. In its place the report lists the differences that lie at an edge of a test: “a comparison LIES AT AN EDGE where one of these is at most 0.00001 (1e-5, ten times what the two scorers may differ by)” (amendment A26, point 7). Of the 92 differences of the seven rows in both sets of runs, none lies at an edge. The least distance of all is 0.000152 (row S3, runs of 2,000 steps, `R-Z.L.all`: its first d_i and the bound +b; Annex 8). Under the guard no word rests on a difference, so no other word is owed.

**In how many volumes a score was no number: in none.** “A score of a volume whose counts are all 0 is no number. It is left out of the mean over the volumes, and the report says in how many volumes that happened.” (addendum 2, 1.5). Counted from the scores of every volume: 0 of 39,984 numbers of a volume of the runs and 0 of 6,920 of the rules (Annex 5). The 'nan' of the file that was printed at 02:48 UTC are not such scores: there a run does not have the score at all (a 2D reference has no L, U or K3).

**Held once more.** The third hand held every score that a test reads, volume by volume, against the second scorer's file: 7,932 numbers, largest difference 5.6e-17 (`report/third.json`).

### D.8 The freeze

“Each gets a SHA-256 in `harness/freeze.json`, and the digest of that file goes into the report with the time (UTC).” (protocol, section 6). The freeze file `harness/runs/freeze.json` was written on 6 December 2026 at 02:41:14 UTC. Its SHA-256 is `b53cbca3f4061dc7b3e60b61f786c2af41a2afa3cb08c2c3d2f0f25e249fbd97`. It names 1,798 files with their digests: the weights, the answers, the thresholds and the scores (Annex 7.2).

**Held again after the printing.** Amendment A25 (point 2) asks the coordinator to hold the scores against the freeze once more after the scores were printed. The outcome stands in `followup/hold_after_printing/hold.json` (amendment A28; held at 03:37:43 UTC on 6 December): of the 1,798 files 1,796 have the digest of the freeze and none is missing; among the 1,796 are `scores.json`, `scores_second.json`, `trained_out.json` and `test_eyes_begun.json`. The two that differ are logs that gained lines after the freeze had taken their digests: `logs/the_freeze.log` (the digest is that of the empty file) and `queue.log` (the digest is that of its first 20,727 bytes). The step that made the tables found the same (Annex 7.4).

### D.9 The reading and its two makings

**Fixed before the queue's first job on the test eyes.** Addendum 2 (section 4, point 3): “The SHA-256 of both makings and of the made-up records are written with the time into `harness/reading.sha256`” “before the first job of step 9 starts. The queue refuses that job without the file”. The digest file `harness/reading.sha256` was written on 5 December 2026 at 21:05:08 UTC (its own SHA-256: `dd39401ab4b2b8a5ba2b507768cbcb415ba449f2ae4da531256b8c107fdddbb2`). The queue's first job on the test eyes started five hours later, at 02:09:14 UTC, and the queue held the same digest then and at the freeze (`test_eyes_begun.json` -> `reading_sha256`; `freeze.json` -> `reading`). A trial of the scoring code had read one scan of a test eye 17 hours before the reading was fixed, before any training (section F, items 1 and 28).

**What was known of the guard's words when the reading was fixed.** The queue wrote the guard's words for 2,000 steps at 16:54:34 UTC on 5 December, four hours before the reading was fixed (`harness/runs/queue.log`). The fixed text lets them be seen (addendum 2, section 4, point 5): “What may be seen while the queue runs: the losses of the training side, times, counts, names, the word "trained out", the largest difference of the two scorers. The makers of the reading see names and made-up records only.” The rest is the coordinator's account (section F, item 29). At 17:06 UTC the coordinator saw from the counts of the queue's progress that six arms were being trained again: so that at least one arm of every row was not trained out at 2,000 steps, and not which. From then on the names of the runs in the queue's log lines showed which six arms had runs of 4,000 steps. The coordinator first opened `trained_out.json` at 02:51 UTC on 6 December, after the scores were printed. The makers of the reading and those who compared the makings had no leave to open the queue's folder, and none reports having opened it; no file can show more than that. Three points of the coordinator's amendment on the silences were written after 17:06 UTC with that knowledge (points 22, 23 and 24, at 17:08, 17:40 and 19:09 UTC); they are on the name of a best rule, on what counts as no number and on the helper, and none of them is on the guard. The reading's last rounds of comparison ran after it too. What stood before the first word was written: the protocol's rule for an arm that is not trained out (02:23 UTC), the harness that computes the word (the gate passed at 12:44 UTC), and every point of the amendment up to point 21 (the last at 16:38 UTC), the points on the guard among them (points 14, 18 and 20, at 14:20, 15:05 and 15:49 UTC). The words for 4,000 steps, which gave every row its word, were written at 01:48 UTC on 6 December, after the reading was fixed.

**Made twice, and first held against each other blind.** The reading “is made into code twice, by two makers who share no code and do not read each other's.” (addendum 2, section 4, point 1). Once the queue had ended (point 5): “both are run on the real records and only this is printed: for each row, whether the two agree in the word and in every number to 1e-9. Where they differ, the coordinator decides in writing which making holds, from the names of what differs and from made-up records alone. Then scores and words are printed, in one step.” So it went. The command ran once, from 02:48:06 to 02:51:05 UTC on 6 December 2026, with exit code 0 and nothing on its error stream. It printed 'agree' for each of S1, S2, S2x, S3, S4, S4-K and S5, then the scores, then the words (`report_printed_0248.txt`, 95 lines). The two agreed in every row, so the coordinator had nothing to decide between them. Making 1 is the one that this report quotes; the two files are the same bytes (one SHA-256, 69,644 bytes each).

**What that sameness shows, and what not.** “So the sameness says that both makings do what that format says on this record. It does not say by itself that the format reads the fixed texts rightly” (section F, item 25). And the two makers are less apart than two people would be: “both makings were written by workers of one kind, from one task text and the same documents, so that their agreement is weaker evidence than the agreement of two people who work apart, and a misreading that the documents invite could have been made by both alike” (item 24). The second half of that sentence matters under this outcome: every word of this report comes from one rule of the format (2.5), which both makings read alike. One thing stands beside it: the third hand, which read neither making and of the format only its first part, came to the same word for every row from the fixed texts (`report/third.json` -> `the_guard` -> `rows_and_arms`). That the format reads the fixed texts rightly rests on other things: the answers of 115 made-up cases, worked from the written rule by someone who wrote neither making, and the readers who held the format against the texts. One function, the test 'within', came out alike in both makings down to its names; whether the two makers kept apart cannot be settled from the files (section F, item 24).

**Computed again by a third hand.** The third hand that wrote the rule down from the fixed texts computed the deciding numbers again from the frozen scores: the 310 numbers that the rows' tests read (every d_i, mean and standard deviation of the 31 differences, in both sets of runs) lie within 1e-16 of both makings, and the words, the steps, the calls and the cuts are the same (`report/third.json`). In one place its reading parts from the makings: place 11 of the list of silences (section G), in its part on when a difference is decided. It is about eight differences: R less the best rule in the capillary rows of L and of U (row S1) and X less Z in L and in U (row S3), each from both sets of runs. For these the makings hold a bound of +0.02; the third hand holds no bound. The +0.02 is the reading that the coordinator's amendment took before the reading was fixed (A26, point 6): such a difference is decided when it counts, with either sign, or stays at or below the bound. It is the harder reading, because it gives fewer second tries. 'No bound' is the third hand's own reading of the table of section 5, which names only 'counts' for these differences. The text is silent. The two readings differ in the bound of these eight differences, and so in whether five of the 62 differences are 'decided' for the call of seeds 3 and 4; they differ in no number, in no word and in no call. Under the guard's word no row calls, by either reading (`report/third.json` -> `against_the_makings` -> `where_my_reading_parts_from_the_makings`). The tables of section C print the making's 0.02 in the column b of these differences. The step that made the tables worked every d_i, mean and standard deviation of making 1 out again from `scores.json` as well, with nothing apart (`report/tables/checks.json`).

**No fault of the reading is known.** The rule for one (addendum 2, section 4, point 3): “A fault found after a score was seen is not mended in silence: the report gives the word by the code as fixed, and beside it the word by the mended code.” None was found before this report was written, so there is no second word to give.

**Since the printing nothing was changed.** “From then on everything is open, and nothing is changed: no threshold, no number of a rule, no margin, no line of either making.” (addendum 2, section 4, point 5).

**Three states that could not arise, and did not.** (1) In one place the two makings still part: a helper file that gives its function only when it is asked (“The two makings part here and stay as they are”, place 50 of the list in section G). No record of the queue and no run under the harness can reach that place. (2) A making could end with exit code 0 and without a reading in one state that the frozen helper cannot bring about: “'An exit code that is not 0' of point 19 (d) does not hold in that one state; the report says so.” (amendment A26, point 24 (c)). The harness refuses a making that wrote no file. It did not arise: both makings wrote their file. (3) A row whose helper fails in a call would have no word. It did not arise: every row of making 1 has a word, and none has the key `not_read_because`.

**The time and the room.** Each making ran once, in a process of its own, in about 90 seconds; the limit was an hour. The bound of 30 MB on the reading's folder was passed for moments while the reading was fixed (section F, item 26).

## E. THE LIMITS

These limits hold for every number of this report, whatever its word. Most were written into the fixed texts before any training.

**1. No result here can show anything about the voxels of a real eye.** “No real volume has a label for its voxels. So no result can show that a voxel which a network calls lumen under a tail in a real eye is lumen.” And: “A pass is "not refuted", never "proven".” (protocol, section 1).

**2. Stage S is simulated on both sides.** “Stage S is simulated on both sides: it says what our volumes teach, not what real scans hold.” “A pass in stage S says nothing about real scans.” (protocol, section 1). The test family is of the same maker as the training families: “It shares the model of the looks, the smoothing in the plane, the grid and the pieces of the eye with the families a network is trained on, so a network that learned our generator's habits carries them to the test.”

**3. The depth physics is assumed, in training and in the test.** “The depth physics of every volume here (axial shape, tail, grain, noise by depth) is assumed. The held family is of our own making too.” (protocol, section 1). “"Assumed" marks a form or a number that nobody has measured on a clinical device.” (its head). What is measured and what is assumed, told apart: the scores and the losses of this report are measured, on simulated volumes; every form of depth in those volumes is assumed. Section B has the table of the forms.

**4. The ranges were held against one research volume, and fitted to nothing.** “The measured volume is a custom swept-source research system at 1040 nm, one healthy fovea. It is not a clinical device.” “Nothing is fitted to them. A range stays a declared assumption that was held against one volume.” (addendum 1, its head). “Nothing here says what a clinical device does.” (addendum 1, F). What that one volume could not give (B.1): “Not measured at all: the level of a clinical device's noise, its mask on weak signal, its grey scale, vessels of 8 to 15 um, 840 nm, another eye”. The volume is cited in section B. Addendum 1 also says where arm R stands in its own family (B.3): “What was measured for the split, the first device's kind, lies in a corner of the family, and arm R is taught mostly on tails that are weaker or shorter than the one volume showed”.

**5. Signal that throws no tail.** In the assumed forms a part of the signal lies in sources that throw no tail at all. Addendum 2 names it (8.6): “The share of the gathered signal in sources without a piece in reach, which throw no tail (2.5, 2.7): 0.219 to 0.242 in the fixed family”. By the gate, on the six scans of eye 6006: 0.2337 in the fixed family, 0.0229 to 0.2435 in the random family and 0.0311 to 0.1149 in the held family (Annex 6.6).

**6. Eight prototype eyes, and their flow is not solved.** “The eyes are the eight prototype networks 6001 to 6008, read through `scene.legacy_network`. They are not the package's networks. Their flow is not solved, so every vessel renders at full signal and there is no label of speed.” (protocol, its head). The coordinator's amendment A2 adds: “Every report says so where a number stands.” This report says it at the head of section C and of the annex. Five eyes train, one sets the thresholds, two are the test. A result on two test eyes says how these two eyes were read.

**7. The truth of the two test eyes was known when the rules were set.** “The truth of the test eyes 6007 and 6008 was read before any training: when the positive class was chosen (3.1), for the counts of 3.2 to 3.6, for the gates of R2 (7.3) and by the reader. The class rule, the bound of U, the size of the runs of K and the number of gate (i) were set by people who knew these counts.” (addendum 1, A.17). And volumes of them existed before any training: “Between 03:19 and 04:02 UTC volumes of them were made and read four times, before any training”; “No threshold, no number of a rule and no training was set from a test eye, and by its builder's account no value of a score was printed from the trial.” (addendum 2, 6.7). Numbers of two of those reads stand in a fixed text: “Numbers of the first and the last stand in addendum 1 (B.5, B.6).” (6.7; the first is the stack as built of scan 0 of both test eyes, the last the noise rule on the zones of eye 6007). Section F has the times (items 1, 5, 9, 12, 13 and 28).

**8. The score of artery against vein rests on about 32 vessels.** “K, the score of artery against vein, is a reading on about 32 vessels of two eyes.” “A difference in K says how these vessels were called. It says nothing beyond these two eyes.” (protocol, section 1).

**9. The 2D references see 4.5 times the A-scans.** “A 2D reference is taught with the window and batch of its own harness and sees 4.5 times the A-scans of a 3D arm a step. This favours the references.” (addendum 1, A.10).

**10. The rules had the test's own family; the networks had not.** The numbers of the seven rules were set on eye 6006 in the held family, the thresholds of the networks in their own families. “A network's threshold never sees the held family unless the arm is H; a rule's numbers do. That still favours the rules, and it is said beside every reading against a rule.” (protocol, 4.2).

**11. The tube fields are not matched to the eyes.** Arm N was taught on tubes with 10.6 % more class voxels than the eyes, where the bound of the texts for calling the fields matched is 10 %. A tube field also lacks much at once (“What arm N is without, all at once: the wiring (trees, beds as sheets, the vessels between them), the pit and the zone, the bending of the layers.”), its tubes are short and random, and its layers do not bend (section C, row S4).

**12. The line of the guard and the margins were untried.** “"Trained out" by the loss on 64 windows has not been tried; whether a line of 0.95 is too strict or too lax for a 3D training is not known.” “The margins were not tested against a 3D training.” (protocol, section 11). “The spread of a 3D training is not known.” (section 5). The guard reads one seed and one twin an arm (section D.1). At 4,000 steps the line is a reading of a short text (section THE GUARD; section F, item 30).

**13. What a scan cannot show is left out, and the truth has faults of depth.** “Class voxels that the scan could not show are left out of every count: marking them is neither right nor wrong.” (protocol, 3.3). How much that is: “564 to 2,067 class voxels a field, 0.5 to 1.7 % of the class (wide 1.3 to 3.6 %, capillary 0.3 to 1.3 %; test eyes 6007 and 6008: 1.6 and 1.3 %)”. And why the scan cannot show them: they are “class voxels that the A-scan no longer reads: the lower part of a wide lumen and what lies under it, below the first 8 looks of blood. This is a limit of the model of the device's output, not of the light”. The truth also carries the faults of depth of the prototype networks as they are (protocol, 3.7). Two of its counts over the eight eyes: “Lumens through each other: 3,815 places; 32,374 voxels, 1.08 % of the voxels with lumen”; and “Capillaries of the nerve fibre bed with their centre below their layer: 111.6 of 516.2 mm (21.6 %; 19.6 to 26.5 % by eye)”. “Nothing is mended, and no fault is hidden from a method.”

**14. The depth numbers for the stage on real volumes.** “Before the freeze the three numbers are computed for every arm and for rules 1 and 4 on the simulated test eyes 6007 and 6008 (held family; the 2D label "large" of 3.6 in the place of the official label) and printed, so that a gate which a method fails on its own simulated data is known before a real volume is read.” (protocol, 7.3). They stand in Annex 3.13, beside the three gates of the protocol (at most 0.293; at most 0.02; between 0.7 and 1.5). Of the second only a part could be made: “the numbers of R2 on simulated volumes are made from the marks at the L threshold, and of gate (ii) only the part that needs no 3D zone is made” (addendum 2, 1.5). The guard gives these numbers no word either.

**15. Who read the fixed texts.** The protocol says of itself (section 11): “Version 2 has not been read by an independent reader.” The rule of the guard came with version 2. The amendment that asks for it reached the protocol while its reader was reading version 1: “The amendment was added at 01:20 UTC, while the reader was at work.” (appendix A.9). That reader had proposed another measure, and it was not taken (addendum 1, A.11): “"trained out" is there (twins; the line reads the training side, as A10 asks, not L on the threshold field as the reader proposed)”. So the texts name no independent reader who read the line of 0.95 on 64 windows before it was fixed. Addendum 2 says of itself (section 10): “This text as fixed was read by nobody but its writer.” Its draft was read by an independent reader; the changes after that reading were not.

**16. The two makings of the reading are less apart than two people would be** (section D.9; section F, items 24 and 25).

**17. Nothing real was read, and nothing is claimed about real data.** “Stage S reads nothing real: no picture, array, profile or label of any real data set (A5).” (protocol, section 2). Stage R has not begun: “Stage R starts only after the freeze of section 6.” (section 7). This report claims nothing about real OCTA, about clinical devices or about pre-training on real data.

**18. No picture.** “The preset `angiovue_3mm` is under a non-commercial notice of its own: its numbers may be reported; no picture, array or label rendered with it goes into anything for the owner or the public.” (protocol, its head). Every volume of this experiment was rendered with that preset. So this report holds numbers only.

**19. The volumes of the test eyes were checked by nobody.** The gate asked its checks on the depth physics (C1 to C4) of the scans of eye 6006, and they are printed for the training scans (section D.5; section C, row S4). They were never asked of the volumes on which every score of this report was read. Addendum 2 (8.3): “The scans of the test eyes are checked by nobody (section 7).” And (section 10): “The 24 volumes of the test eyes are checked by nobody, and the numbers that their scans draw were not printed yet.”

## F. WHAT WAS NOT AS PLANNED

The experiment keeps a list of what was not as planned (`DISCLOSURES.md`). Items are added to it and none is rewritten. It has 31 items. All 31 stand here, each with its number in that list, the gravest first. The order by gravity is this report's; the list itself is in the order of time. Items 28, 29 and 30 were written on 6 December at 05:17 UTC, on what two readers of this report had found, and item 31 at 06:07 UTC, on what its last check found. All times are UTC, on 5 December 2026 unless a day is named.

### The guard's line, and what was known of its words

- **Item 30. The line at 4,000 steps is a reading of a short text, and every word rests on it.** The protocol (4.2) names the line for 2,000 steps: the twin's loss is not below 0.95 times the loss of seed 0. Of 4,000 steps it says only that a twin with 8,000 steps of seed 0 'says whether 4,000 was enough'. The harness held that twin to the same line, against the run of 4,000 steps of seed 0. A third hand that computed the guard again for this report read the text the same way before it opened a record, and the coordinator knows no other reading. But the place is none of the 64 listed silences, the coordinator's amendment on the silences does not decide it, and the harness's list of departures has no entry for it. By this reading arm R was not trained out at 4,000 steps (ratio 0.9474), and with it no row has a word of a test.
- **Item 29. What was known of the guard's words before the reading was fixed.** The queue wrote the words for 2,000 steps at 16:54:34, four hours before the reading was fixed (21:05); addendum 2 lets the queue's progress be seen while it runs. At 17:06 the coordinator saw from the counts of the queue's progress that its plan had grown to 50 trainings, and worked out that six arms were being trained again: so that at least one arm of every row was not trained out at 2,000 steps, and not which. From then on the names of the runs in the queue's log lines showed which arms had runs of 4,000 steps, which is the same knowledge. The coordinator first opened the guard's file at 02:51 on 6 December, after the scores were printed. The makers of the reading and those who compared the makings had no leave to open the queue's folder, and none reports having opened it; no file can show more than that. Three points of the amendment on the silences (22, 23 and 24) were written after 17:06 with that knowledge, and the reading's last rounds of comparison ran after it. The rule for an arm that is not trained out stood in the protocol before any training. Section D.9 has the times of what stood before.

### The test eyes were read before any training

- **Item 1. A trial on a test eye.** At 03:58, before any training and four minutes before addendum 1 was fixed, the builder of the scoring code tried it on the held scan 0 of test eye 6007, a volume of version 2's forms (the depth physics that addendum 1 then changed): a network of 20 steps, and the rules with numbers searched on scan 0 of eye 6006. The writer of addendum 1 did not open the outputs. The rule reads the test eyes once, after all trainings. From 04:07 on, amendment A14 forbids every further trial on eyes 6007 and 6008, and the gate lists every read of a test eye that the record of processes holds. That record has a limit, in the gate's own words: it reads 'the record of the processes that load PyTorch (torch_processes.log) and nothing else: a read of a test eye by a process without PyTorch is not in it' (`gate/gate.json`, step 6b).
- **Item 5. Item 1 said too much.** It said that nobody opened the outputs of that trial afterwards. Between 03:58 and 04:05 their builder printed from them thresholds, names of scores, the rules' chosen numbers (both set on eye 6006), times and loads; by its account no value of a score. Since 04:07 the outputs are refused to every process of the harness.
- **Item 9. One thing rests on a word.** No copy of the four scoring files as they stood at 03:58 exists. Addendum 2 words it (section 7): “no copy of them as they stood at 03:58 UTC exists, so "no change follows a number of the trial" rests on their builder's word and on the reasons given”. The first gate found two reads of a test eye in the record of processes, both at 03:58, and none later.
- **Item 12. Three more reads before 04:07, none of them a score of a method.** (a) At 03:19 the stack as built of scan 0 of both test eyes was made and held to three checks; those numbers stand in the coordinator's amendment A13 and in addendum 1, B.6. (b) At 03:46 the truth, the held scan 0 and the picture of eye 6007 were made as inputs of the trial. (c) Before 04:02 the second reader of addendum 1 ran the noise rule on the zones of eye 6007; addendum 1 quotes it (B.5). So numbers read on a test eye stand in a fixed text; addendum 2 says so (6.7): “Numbers of the first and the last stand in addendum 1 (B.5, B.6).” And a sentence of addendum 1, that no volume of the test eyes existed, was not true from 03:19 on; addendum 2 corrects it. Since 04:07 no trial, check or timing has read a test eye; two readers and two gates looked for one and found none. The gates looked in the text of the code and in the record of processes, with the limit said under item 1.
- **Item 13. Two checks were shaped with numbers of the test eyes in view.** One check on the control family was restated because the stack as built had passed it on test eye 6007. The counts behind a second check were taken over all eight eyes. Both are checks that the control family must fail, and the gate asks them on eye 6006 alone. No threshold, no number of a rule, no range of a trained family and no training was set from a test eye.
- **Item 15. A try that was stopped.** The second gate planned to run the scoring command of the test eyes by hand on a trial network, to see it refused, and stopped its script before that step. The command never ran, and no file of a test eye was asked for. Amendment A22 forbids such a try to everybody.
- **Item 28. What 'before any score of a test eye existed' and 'read once' mean.** Item 22 of the list, the head of the list of silences and other texts of the coordinator say that the reading was fixed 'before any score of a test eye existed' or 'before any test eye was read', and that the test eyes 'were read once'. Read to the letter that is too much. The trial of item 1 ran a network of 20 steps and the rules on one scan of test eye 6007, and its outputs, which nobody has opened, hold scores of that scan; item 12 lists three more reads that scored no method. What is true: the reading was fixed (21:05 on 5 December) before the queue's first job on the test eyes (02:09:14 on 6 December), and the queue scored every trained network on the test eyes once (exactly: 42 of the 50, as item 31 says). This report says it so, and where it quotes one of the older sentences it says what the sentence means.
- **Item 31. 'Every trained network' means the 42 that have scores** (written on 6 December at 06:07). Item 28 and an amendment of the coordinator say that the queue scored every trained network on the test eyes once. The queue trained 50 networks and scored 42 of them on the test eyes, each once. The eight others are twins that only the guard reads (the twins of 4,000 steps of R0 and 2D-P and the six twins of 8,000 steps): they were scored on no eye, and the guard reads their training loss alone. That both test eyes are spent does not change by it.

The outputs of the trial are kept as they are (`harness/runs_trial`, `harness/rules_trial.log`, `harness/kept_for_the_record`). They were opened for neither addendum and by no gate, and not for this report. The scoring files were changed after 03:58 for reasons that the harness lists, and by addendum 2.

### The reading and its two makings

- **Item 24. The two makers are less apart than two people would be.** One function, the test 'within', came out alike in both makings down to its names. Both makings were written by workers of one kind, from one task text and the same documents; whether the two makers kept apart, as addendum 2 asks, cannot be settled from the files. So their agreement is weaker evidence than that of two people who work apart, and a misreading that the documents invite could have been made by both alike. What holds the reading beyond it: the answers of 115 made-up cases, worked from the written rule by someone who wrote neither making; the faults planted in each making (96 of 97 noticed by a case, and the one left cannot change an output); and five rounds of comparison.
- **Item 25. On the real record the two makings wrote the same bytes** (written on 6 December at 02:53). One file of 69,644 bytes, though the two programs are not one program. That shows that both do what the written format says on this record. It does not show by itself that the format reads the fixed texts rightly.
- **Item 19. Step 11 as built could not give five seeds to some rows.** The second try with seeds 3 and 4 was built to train an arm at 4,000 steps wherever that arm had been trained again; a row that is read at 2,000 steps could then never have got its runs. Two builds, two readings of the code and two gates did not see it. It was found between 13:25 and 13:29, when the queue had scored no network yet, and was mended in a copy.
- **Item 22. The tests of that mend do not notice three planted faults.** The mend of step 11 was fixed by digest at 17:07 (amendment A27), before the queue had scored anything on a test eye. A check planted five faults around it; the mend's tests notice two and not three, and two of the three act on records that the queue can write. After the second test that was added at a checker's asking, the coordinator decided that no further test is added, and accepted in writing what the tests do not notice (A27, point 4). The mend itself has none of the faults, by reading of its code and by wide checks. It was never put in place (section D.4).
- **Item 20. The format of the reading was amended after the two makers had begun.** They started from it at 12:46. Readers then held it against the fixed texts and 30 findings stood, four of them places where a hoped-for word could be earned more easily than the harder reading allows. Amendment A26 closed the four and decided the rest, when the queue had scored no network yet.
- **Item 23. When the two makings count as done was decided late.** It was decided at 19:09, after four rounds of comparison. Each round had found a finer place where the two parted that no record of the queue can reach. From round 5 on such a place is listed as a silence and is no finding; a place that the queue can reach stays a finding.
- **Item 21. A restart cut two checks in mid-work.** At 15:46 the working session on the machine was restarted. Two checks were cut and each was begun again; the queue ran on undisturbed. Amendment A26 grew from twelve points to twenty while the makings were brought to it. The queue had scored no network yet, and nobody had opened its records.

### The coordinator's own steps

- **Item 17. A direct look into the queue's folder.** Right after the start of the queue (13:05) the coordinator listed the names in its folder and read the last lines of two logs, where the rule is to look through one command only. Nine names and two lines were seen. No record and no score was opened.
- **Item 18. A check ran twice where once was asked.** The coordinator's check before the start printed 3,668 numbers compared and none apart. That line would have read the same if every pair had been two missing numbers. So it ran a second time with counts and one planted fault a rule, and noticed the fault for 7 rules of 7. Neither run prints a score; both read eye 6006 only.
- **Item 11. An amendment was taken back within the hour.** At 05:44 the coordinator asked that the rule of the noise and its check read one set of samples. The maker showed that the text has two sets, with a reason for each. At 06:16 the request was taken back. Nothing was changed, and no training volume existed.

### The order of building

- **Item 3. Findings of the protocol's first reader came late.** A hand-over cut the reader's text. Findings 1 to 7 and the statement of finding 8 reached the protocol's author in time; findings 9 to 17 and the fix proposed for finding 8 came late and are answered in addendum 1. Both texts were fixed before any training and before any training volume was made.
- **Item 27. The heading of item 3 says more than its body** (written on 6 December at 03:38). The heading speaks of 'the first nine findings'. Items are not rewritten, so it stands; this report tells item 3 as its body has it.
- **Item 4. The code was built from version 2 of the protocol** and brought to addendum 1 by a second pass. What the pass changed is listed in two files of departures from the texts, one for the volume maker (`volumes/DEPARTURES.md`) and one for the harness (`harness/DEPARTURES.md`).
- **Item 8. Item 4 was written ahead of the fact.** When it was written, nobody had yet brought the volume maker to addendum 1. The first gate (05:10) said that the trainings may not start, for that reason among others. The pass came after.
- **Item 14. Fourteen small volumes were made again.** After addendum 2 the few volumes for building (eyes 6001 to 6006 and two tube fields; no test eye) were made again, though the task of that step said that no volumes are made: the maker's digest had moved. The fourteen of before are kept.
- **Item 16. A check made two volumes of the threshold eye.** To try a job on scans that nobody had held, the check of the last build made two held scans of eye 6006 in its own folder. The maker was run and not changed; no test eye was touched.

### The machine and the room

- **Item 6. The trainings ran at another priority.** They ran at nice 5 where the protocol says nice 15. Addendum 2 then made this the rule, at 08:56 and before any training of the queue (section 5): “a training runs at nice 5 with two threads”. So since then it is no departure from the texts as they stand. The number says how the machine shares its processors, and no weight depends on it: “with two threads the same run gave the same weights twice”.
- **Item 7. The bound on disk space was doubled.** It was raised from 0.5 GB to 1.0 GB (amendment A15): the volumes, the answers and the weights need 500 to 620 MB. Addendum 2 made this the rule as well (section 5): “The whole experiment may hold 1.0 GB”. Nothing was dropped.
- **Item 26. A bound on room was passed for moments** (written on 6 December at 03:38). The reading's folder was to stay under 30 MB. While the reading was fixed it stood at 33,144 KB at 20:38, for under a minute, and at 30,828 KB at 20:49; afterwards at 27,712 KB. No file of a making or of the records was touched by it, and the digest file was written after both moments.

### Wording faults in a fixed text

- **Item 2. A wording fault in addendum 1.** Two weights that it quotes for the weakest tail hold for a part of the range only. No range and no rule depends on the sentence.
- **Item 10. A second wording fault in addendum 1.** A count that it gives as 1.38 is 1.328 by its own rule. The rule is what is built; no range and no bound depends on the number.

## G. THE SILENCES

The rule of the reading is a text, and a text does not decide everything. Where the fixed texts were silent, or could be read two ways, a reading had to be taken before the code was fixed. This section lists every such place: 64 places (`reading/SILENCES.md`).

**The rule for a silence.** Addendum 2 (section 4, point 4): “Where section 5 is silent and the two makers read it differently, both take the harder reading (the tie rule of the head) before the digests are written, and the report lists every such place.” The tie rule is in its head: the harder reading is taken. “Harder means that a word the project hopes for is harder to earn: a pass of S1, S2, S3, S4, S4-K and S5, the words "shortcut" and "anatomy", a gain of R1.” And: “Where two readings give "fail" and "not decided", the word is "not decided" and the report gives both.”

**Who decided, and when.** “Amendment A26 of the coordinator (`COORDINATOR.md`, 24 points, written between 13:55 and 19:09 UTC on 5 December 2026) decided the places, before the reading was fixed and before any score of a test eye existed.” (`reading/SILENCES.md`, its head). The reading was fixed by digests at 21:05 UTC on that day; the queue's first job on the test eyes started at 02:09 UTC on the next. The words 'before any score of a test eye existed' of that sentence mean the queue's scores of trained networks: a trial before any training had scored one scan of a test eye, and its outputs, which nobody has opened, hold scores of that scan (section F, items 1 and 28). What was known of the guard's words while the last points of the amendment were written is in section D.9 (section F, item 29).

**The counts.** 50 places come from the records of the reading, 12 more from the lists of the two makers, and 2 were found when the reading was fixed. In 11 places the two makers had first read differently (11, 27, 29, 31, 32, 38, 42, 43, 44, 46, 50). In 3 places both had first taken the same reading and it was not the harder one (28, 35, 45); the amendment turned all three. Three places the amendment does not decide (48, 49, 50). In one of them the two makings still part (50); no record of the queue and no run under the harness can reach it. Three places are no silences, because the text decides (3, 17, 20, and the first half of 6).

**What the silences change in this report: nothing in a word.** Every row has the word of the guard, and the guard reads losses, not the places below. Four places stand out in the list, because there the two readings give 'fail' and 'not decided' (FORMAT, 2.8): “Four places where the texts can be read two ways and one reading gives `fail`, the other `not decided`: the word is `not decided`, and the other word is given.” They are: whether the ends count in 'within' (place 4); how the size is taken in 'within' (place 5); a fail of S2 where H is no ceiling (place 9); and the fail of S5 on K2 in one form (place 10). The list of other words is empty in every row of making 1: “It is `[]` for every other row, and for a word of the guard "trained out".” So none of the four changes a word here.

**Two short places of the texts are not in this list.** The first is the one on which every word of this report rests: the line of the guard at 4,000 steps (section THE GUARD, 'One thing the text says shortly'; section F, item 30). The list holds the silences of the reading. This place is one of the harness, which computes the guard's words, as the gate passed it at 12:44 UTC on 5 December. The builders of the harness read the text so, and a third hand read it the same way before it opened a record; the amendment on the silences does not decide it. 'Nothing in a word' above holds for the 64 places, and not for this one. The second is what follows from the guard's word: whether the sentences that the table of the rule ties to a plain 'not decided' hold for it (section H.2). The format settled it by not carrying those sentences (2.9); no place of the 64 lists it, and nobody decided it.

### The 64 places

Each line gives the place, the readings, and the one that holds. 'Harder' means: a hoped-for word is harder to earn. 'First read differently' marks the places where the two makers had first parted.

**From the records of the reading (1 to 50).**

1. *Which scorer the reading reads.* The harness's file, or a test holds only by the numbers of both scorers. Holds: the harness's file. The harder way stands in no text and was not built; in its place the report lists the differences at an edge (section D.7: none).
2. *The arithmetic at an edge of a test.* Binary floating point, or exact arithmetic on the decimal numbers of the record, or exact arithmetic on their binary values. Holds: exact arithmetic on the decimal numbers.
3. *A score that is no number in one seed.* Leave the seed out, or make no test on that difference. Holds: no test. No silence: the text decides.
4. *'Every d_i lies between -b and +b'.* With the ends or without. Holds: without; the word by the other reading is given beside. One of the four places of two readings.
5. *'The size of the mean plus twice the standard deviation'.* The size of the sum, or the size of the mean plus twice the standard deviation. Holds: the second. One of the four places.
6. *What a 'no' would have caught.* Which margin the helper is given: that of the test 'counts', or the bound. Holds: that of 'counts' (no silence). It is given beside every difference that does not count at +m and has three or five d_i. So an empty cell of that column shows that a difference counted; section C, 'How to read this section', says what that is worth under the guard.
7. *'If the rows disagree in sign'.* Of what, the text does not say. Holds: the signs of the means of the d_i of the rows; a mean of exactly 0 disagrees with nothing. The sentence is carried under the guard too.
8. *2D-P where it is not trained out.* Both sides at 2,000 steps always, or R as the row reads it and 2D-P at 4,000 steps where it was not trained out at 2,000. Holds: the second.
9. *The fail of S2 where H is no ceiling.* A fail, or that score is not read and cannot fail the row. Holds: it is not read; the word by the other reading is given beside. One of the four places.
10. *The fail of S5 in K2.* K2 in its first form, or in both forms. Holds: both forms; the word by the other reading is given beside. One of the four places.
11. *When seeds 3 and 4 are called.* Six parts, each read the way that gives fewer second tries, but for one: only the row's own differences call; half the margin is that of 'counts'; a difference is decided when it counts, with either sign, or stays; a half of S4-K that is not decided calls for all three arms (this one gives more second tries); no call where an arm was cut or lacks three seeds, nor under the guard; a score of S2 that is not read does not call. First read differently, in the part on cuts.
12. *A cut arm and the guard.* An arm that a cut took whole is no arm of the row for the guard. For S2x with X cut: the word 'trained out: not checked', or 'no pass and no fail' with the sentence that X was cut. Holds: the second; no pass and no fail hangs on it.
13. *Where 'the held family leaves nothing to learn' is said.* Only where S1 is not decided, or wherever it holds. Holds: wherever it holds.
14. *'N counts above R'.* The sentence that tubes teach more is said only where S4 is not decided, or wherever it holds, beside a pass too. Holds: wherever it holds (harder).
15. *'Holds with the first thresholds and not with the second'* (arm N). Holds: the word with N's own thresholds is pass or fail, and the word with those of eye 6006 is another.
16. *The halves of S4-K and the guards.* Holds: the guard and the steps hold for the whole row; under the guard both halves hold the guard's word.
17. *Seeds 1 and 2 of Z cut, and X cut.* Holds: the word is 'not decided'. No silence.
18. *Five-seed numbers 'printed beside'.* For one arm, or for a row all of whose arms have seeds 3 and 4 at its steps. Given: the second.
19. *The sign against 2D-P.* Holds: the sign of the mean of the d_i on the twelve main scans.
20. *The rate e where a pass was earned in L and in U.* Holds: read on the L marks in every case, and on the U marks too where the pass was earned in U. No silence.
21. *A row that is 'not decided' by the reading taken and 'fail' by the other reading of a tie.* It calls seeds 3 and 4, or it was decided on three seeds and calls none. Holds: no call (harder).
22. *A half of S4-K on five seeds.* Both halves are read again, or only the half that called. Holds: the harder word, half by half; a half that did not call keeps its word of three seeds only where five seeds give the same word.
23. *Seeds 3 and 4 for a row at 2,000 steps whose arm was trained again.* Steps are mixed, or never mixed. Holds: never mixed. Step 11 of the queue was mended for it in a copy (section D.4).
24. *Whose twin of 8,000 steps.* That of the arm that was not trained out, or that of every arm of the row that was trained again. Holds: every arm's (harder). By the third hand's count the word of every row is the same either way.
25. *Which word of the guard comes first where both apply.* Holds: 'trained out: not checked' comes first.
26. *A row that called while step 11 was started for another row only.* Holds: the word of three seeds, with the sentence that seeds 3 and 4 are called.
27. *A record that the harness does not write.* A missing file holds nothing and the rows get words, or a row that cannot be read has no word. Holds: no word (harder). The list gives the reason: “a "not decided" of S1 says that S1 has not failed, and a word read from no scores was not earned”. First read differently.
28. *After a cut of seeds 1 and 2 of an arm.* The row is read from the runs that stand, or it is 'not decided' whatever runs stand. Holds: 'not decided' (harder). Both makers had first read the easier way; the amendment turned it.
29. *A word of the reading under the guard.* Only the row's word holds the guard's word, or no key of the row holds a word of the reading. Holds: no key (harder). First read differently.
30. *Keys beside the word, under the guard, that are no words.* Read from the differences, or emptied. Holds: read from the differences; their sentences are not carried, and the report gives no summary word of a row under the guard.
31. *The digest of the helper.* Held by a making, or by the harness. Holds: the harness. First read differently.
32. *The recall of a rule beside a difference that has no seeds.* The rule's one number, or nothing. Holds: the number. First read differently.
33. *The sentence that 2D-P is not trained out.* Said only where the record has a word for 2D-P, or also where it has none and under the guard. Holds: the second.
34. *The steps of the runs of step 11.* One number of steps an arm, or the steps of the row that called. Holds: the row's (harder).
35. *A best rule that is named and has no score.* The row is 'not decided', or it cannot be read. Holds: it cannot be read (harder). Both makers had first read the easier way; the amendment turned it.
36. *Fewer d_i than were asked.* The tests of three seeds on three d_i among five, or no test. Holds: no test.
37. *How the cut is written.* 2.0 counts as 2, or only a whole number written as one, from 0 to 6. Holds: the second.
38. *A helper that cannot be loaded.* The rows are given without its number, or the making ends with an error and writes no reading. Holds: an error. First read differently.
39. *2D-P not trained out at 2,000 steps and without runs of 4,000 steps.* Its runs of 2,000 steps are read in their place, or its differences have no seeds. Holds: no seeds (harder).
40. *A row that cannot be read and stands under the guard as well.* Holds: it cannot be read.
41. *The word on five seeds under the guard, for a row without five seeds.* The guard's word, or nothing. Holds: nothing.
42. *What names a best rule.* A word that is no rule's (the prior, an empty text) decides where the scores hold an entry for it, or what is no rule is no best rule and the rows cannot be read. Holds: the second (harder). First read differently, twice.
43. *What 'a helper that cannot be loaded' covers.* Only a file that is not there, or also a file that ends in an error or lacks its function. Holds: the wider (harder). First read differently, in two states.
44. *The digits of a rule's word.* Any digits, or no zero before the number. Holds: no zero. First read differently.
45. *Which numbers a rule's word may hold.* The word 'rule' and digits, or only the seven words rule1 to rule7. Holds: the seven (harder). Both makers had first read the easier way; the amendment turned it.
46. *What a function of the helper's file is.* Whatever can be called, or only a function of the language. Holds: narrower still, only a function that the helper's own file defines. First read differently.
47. *A helper that ends the process.* Holds: the making ends with the exit code that the helper gave, 0 among them, and without a reading. The harness refuses a making that wrote no file (section D.9).
48. *A file in the helper's place that asks for the end of the process while it is loaded.* The code that the file named, or an error. Holds: an error, in both makings. Not decided by the amendment.
49. *What 'a function defined in that file' covers.* Each of three near cases is taken, or only a function of that name that the helper's own file defines. Holds: the second, in both makings (harder). Not decided by the amendment.
50. *A name that the helper's file gives only when it is asked.* It is taken, or the helper cannot be loaded. Harder: the second. Not decided by the amendment. **The two makings still part here:** one takes it and writes a reading, the other ends with an error. No record of the queue and no run under the harness can reach it. First read differently.

**From the lists of the two makers (51 to 62).** Both makings read each of these alike, but for place 61.

51. *A word in the guard's file that is none of the three, or an arm without an entry.* Read as 'trained out', or as not checked. Holds: not checked (harder).
52. *A cut that the record names while runs of the cut arm stand.* The runs are read, or the cut holds by its number. Holds: the cut (harder).
53. *When a row has five seeds.* Holds: when every arm of the row has seeds 3 and 4 at the steps of the row.
54. *The other words of a tie in a row that called seeds 3 and 4.* Holds: they are worked on the seeds that give the word.
55. *Where the best rule is taken from.* Made again from the numbers of the search, or taken as the record of the rules writes it. Holds: as the record writes it.
56. *Which seeds the word 'shortcut' and the sentences read where S3 was decided on three seeds and five stand beside.* Five whenever they stand, or the seeds that give the word. Holds: the seeds that give the word. The two readings part only where step 11 was started for S3 without a call, which the coordinator does not do (A26, point 21).
57. *An error of the helper in a call, after it was loaded.* Holds: the row that asked cannot be read; the other rows are given. Such a row would carry the sentence of a record that the harness does not write, though the record is as the harness writes it. It did not arise (section D.9).
58. *Sentences under the guard.* Holds: 'X was cut' (S2x) and 'X was taught a hard physics' beside 'X less Z counts' (S3) are not carried there.
59. *Runs of step 11 before the second freeze.* Holds: seeds 3 and 4 are read from the scores of step 11 alone, and only once step 11 has ended.
60. *Four names of the format that can be read two ways and that both makers read one way.* No word depends on any of them.
61. *Where the error of a row is printed.* The two makings differ: one prints it to its output, the other to its error stream. No output holds it, and the harness shows that log to nobody.
62. *The time of the helper.* No silence. One call took 111 s at a spread of 0.44 on five seeds; a making has an hour. On the real record each making took about 90 seconds.

**Found when the reading was fixed (63 and 64).**

63. *Which files 'both makings and the made-up records' are.* The files that are run and what they read, or every file of the three folders. Taken: every file, 355 in all (the wider one). A later change to any of them would have stopped the queue and the printing.
64. *Two makers 'who share no code and do not read each other's'.* No silence, but a thing that cannot be settled from the files: one function came out alike in both makings (section F, item 24).

## H. WHAT FOLLOWS BY THE TEXTS

This section says what the fixed texts tie to the words, what holds whatever the words are, and where the texts are silent or can be read two ways. It designs no next experiment. Where the texts are silent, the choice is the owner's.

### H.1 What the word leaves open

The question of stage S is open in all seven rows. The rule gave no pass and no fail. The protocol names what stage S could refute (7.4): “In simulation: S1 fails. If S2 fails the expectation is not refuted. If none of these happens the expectation is not refuted; it is not proven (section 1).” S1 has no fail, so that refutation was not given. Nothing was shown in its place either: S1 has the guard's word and no word of a test.

### H.2 The guard's word has no sentence of its own on what follows

The table of the rule ties what follows to three words of a row: pass, fail and a plain 'not decided'. The word that the guard gave is a fourth one, `not decided: not trained out`. The format of the reading gives it only the sentences that hold in every case (section C). Making 1 names none of the three sentences that a plain 'not decided' would carry: not 'S1 has not failed', not 'as fail' for S2, not 'R1 is read as it falls' for S5. Whether those sentences hold for the guard's word, the fixed texts do not say. The report does not decide it.

This place is none of the 64 places of section G, and nobody decided it. The texts have a rule for a place that can be read two ways (addendum 2, its head): “The tie rule: where two readings are equally the text's, the harder one is taken.” “Harder means that a word the project hopes for is harder to earn: a pass of S1, S2, S3, S4, S4-K and S5, the words "shortcut" and "anatomy", a gain of R1.” It is worded for the words of the reading. No text says whether it reaches to what follows from a word.

| row | what the fixed text ties to a word of the row | what holds now |
|---|---|---|
| S1 | “Pass: a signal volume may be written, if S2 passes and the checks of 2.7 hold.” “Not decided: S1 has not failed, so by step 9 of the plan a signal volume may still be written if S2 passes and the checks hold; its README then says that stage S did not show that it teaches more than a rule.” (protocol, section 5) | S1 has no pass and no fail. The sentence on 'not decided' was not given for the guard's word; the texts do not say whether it holds. |
| S2 | “Pass: a volume with random physics may be written. Fail: the expectation is not refuted, but no volume with one fixed physics may be written, and the signal volume waits for measurements (step 8 of the plan). Not decided: as fail.” (protocol, section 5) | S2 has no pass. So the leave that a pass of S2 gives was not earned. 'As fail' was not given for the guard's word. |
| S2x | no pass and no fail; one of two sentences, by its differences | neither sentence is said. |
| S3 | “The stack as built is not written in any case: the checks of 2.7 are properties of the data.” (protocol, section 5) | this holds whatever the word is: the stack as built is not written. The objection to it is neither borne out nor withdrawn. |
| S4 | “Arm N stays in stage R either way.” (protocol, section 5) | this holds whatever the word is. |
| S4-K | “Decides how R1 on arteries and veins may be read: without a cue in simulation, a gain there is not expected.” (protocol, section 5) | S4-K has the guard's word and no word of its tests. Stage S did not decide how the first reading on real labels of arteries and veins (R1) may be read. |
| S5 | “Not decided: stage S did not show whether a projection can show what a volume adds; R1 is read as it falls, with that sentence beside it.” (protocol, section 5) | this sentence belongs to a plain 'not decided'. It was not given for the guard's word; the texts do not say whether it holds. |

### H.3 The volumes of the package

The protocol's defaults (section 5, its last paragraph): “The owner has answered none of the plan's ten questions yet, so its defaults hold: the truth is written now; a signal volume only once the checks of 2.7 pass and stage S has not failed S1; the stack as built never; OCTA-500 stays out of every fit.”

- **The truth volume.** 'The truth is written now.' This does not hang on a word of stage S.
- **The stack as built.** Never written, whatever the words are.
- **The real data set.** It stays out of every fit, whatever the words are.
- **A volume with random physics: not earned.** The text gives the leave for it to a pass of S2 (table above). S2 has no pass.
- **A signal volume: not earned.** The table of the rule asks 'if S2 passes' for it, in both of its cells on S1, and S2 has no pass. The sentence of defaults beside the table names less: the checks of 2.7 pass, and stage S has not failed S1. The gate's checks of 2.7 on eye 6006 passed (`gate/report.md`, step 8), and S1 has no fail. But the fixed texts do not say whether the guard's word counts as 'has not failed'. So by the table the leave was not earned, and the sentence of defaults does not settle it the other way. Which of the two places is to hold in a later experiment is the owner's to say.

### H.4 No further training is named, and how many steps would be enough is not known

The fixed texts name one second training with twice the steps, and one twin of 8,000 steps, and nothing after them. The queue's step (protocol, section 6): “(7b) Where an arm is not trained out: three seeds with 4,000 steps of both arms of every reading it enters, and the twin with 8,000 steps (4.2).” The word 'once' stands in 4.2 (quoted in the section on the guard). What the protocol rules out for a part of the arms: “Never done: fewer steps or a smaller window for some arms only.” No margin is moved and there is no third round: “No margin is moved after a score is seen. No third round.” After the word `not decided: not trained out` the fixed texts name nothing more for stage S. They end here; what is done next is the owner's choice.

At how many steps arm R would be trained out is not known. The guard measured that 2,000 steps and 4,000 steps were not enough by its line, and it measured no more. What the files hold beyond that: the weights of the six twins of 8,000 steps are named in the freeze (`harness/runs/freeze.json`, for example `R_s0_8000/weights.pt`), and they have no scores.

The coordinator has ruled for this experiment, in an amendment that is no fixed text (A28, point 4, written at 03:38 UTC on 6 December 2026): “Nobody trains an arm of this experiment further, nobody scores a network on these eyes again, and no margin, line or rule of 3D-1 is changed. Whatever is run next in three dimensions is a new experiment with a text of its own and test eyes that nobody has scored.”

### H.5 The two test eyes are spent

The queue scored 42 of the 50 trained networks on eyes 6007 and 6008, each once, and the scores are printed (section D.6; the annex of this report holds them). Whatever follows cannot treat these two eyes as unseen.

### H.6 The stage on real volumes

Stage R has not begun, and no real volume has been read: “Nobody here has seen a file of OCTA-500.” (protocol, section 7).

**What the texts fix.** “Stage R starts only after the freeze of section 6.” The freeze stands (6 December 2026, 02:41:14 UTC). “Frozen before any real volume is read: the weights of every run, the answers of every run on the threshold and test volumes (packed bits), every threshold, every score.” (protocol, section 6). And (7.2): “Thresholds are those frozen in stage S; no real label is used before scoring, except in R3.”

**Which arm stage R reads.** That is settled when the real volumes arrive, by a check on whether they still hold tails (protocol, 7.5, entry 6, as addendum 1 has it in A.12): “On arrival entry 6 only says which frozen arm is read.” The text gives three cases.

| what the check finds | the text (addendum 1, A.12) | the guard's word for the arm that is read |
|---|---|---|
| tails are there | “Tails are there (above 0.15): (a) to (c), R1, R2 and R3 read R, and R0 stands beside.” | arm R: `not trained out` at 2,000 steps and at 4,000 steps |
| tails were removed | “Removed (below 0.05): the refutations (a), (b1) and (c) and the sentence (b2) are read on R0.” The same passage gives no word 'a gain' on R0, because “a gain of R0 could come from its scans without tails” | arm R0: `trained out` at 2,000 steps (ratio 0.956400) |
| unclear | “Unclear: R1 and R2 are computed for R and for R0.” A refutation then holds only when it holds for both arms, and a gain only when both arms pass the test. | both arms |

The price of the second case is said in the text: “with tails removed, stage R can refute and cannot show a gain”.

**Which weights.** The texts name them for R0 alone (addendum 1, A.12): “If it is not trained out, its three seeds are trained with 4,000 steps and a twin with 8,000 (queue, step 7b), and stage R reads those weights.” And further: “If 4,000 steps were not enough either, nothing is read from R0: where entry 6 names R0, the word is "not decided: R0 not trained out".” R0 was trained out at 2,000 steps, so neither case arose for R0. For arm R, for arm N and for 2D-V, which were trained again, the texts do not say whether stage R reads the weights of 2,000 steps or those of 4,000 steps. Arm N is `not trained out` at 2,000 steps and `trained out` at 4,000 steps; 2D-V is `trained out` at both. Stage R reads R, or R0 in its place, against arm N (tubes with 10.6 % more class voxels than the eyes) and against the 2D references. One reading of stage R, the one on few real labels (R3), trains further and has a line of its own for that: “So every arm is trained out by one line, the starts from R and from N as well, and the arm from nothing has a number of steps of its own.” (protocol, 7.3, R3, item 3).

**Whether the first guard reaches stage R: two readings.** The first guard is worded for every reading: “Three guards hold for every reading. (1) Trained out (4.2): no word from arms that were not.” The coordinator's amendment A10, from which the guard comes, names stage R. It speaks of every place “wherever a reading of 3D-1 holds a start from a trained network against training from scratch (stage R, reading R3) or holds two arms against each other after training”, and its rule for those places is: “'trained out' is asked of EVERY arm from which a difference is read, the pre-trained ones too (the same arm with twice the steps beside it), at every rate that is read, with the line fixed now”. And the texts say of R0 in so many words that nothing is read from it if it is not trained out (above). Read so, the guard reaches stage R: a reading there that takes a difference from arm R has no word as R stands. Read the other way, the guard was asked in stage S alone, and stage R reads the frozen weights as they are. The texts do not say which holds. Their rule for a tie takes the harder reading (quoted in H.2); it is worded for the reading of section 5, and no text says that it reaches this place. The harder of the two readings is the first: no word about real volumes from an arm that was not trained out, so none from arm R as it stands; and on arm R0, which was trained out, the texts allow no word 'a gain'.

**The coordinator's ruling.** It is a ruling of the coordinator and no fixed text (amendment A29, point 3, written at 05:17 UTC on 6 December 2026): “until the owner decides otherwise the harder reading holds, and no stage R is started on the weights of 3D-1”. The decision is the owner's.

### H.7 Nothing else is owed by the rule

No row called seeds 3 and 4, so there is no second try to run and no second freeze (section D.4). No fault of the reading is known, so there is no second word to give (section D.9).

## ANNEX. THE TABLES

These are the tables of every run and of every rule, of the gate, of the freeze and of the digests. They were made by `report/tables/make_tables.py` from the frozen files, and `report/tables/numbers.json` holds every number of them with the digits that its file holds and with the file and the key that it came from. A separate check held every copied number against its file again (`report/tables/checks.json`).

**The guard 'trained out' gives the scores of this annex no word.** Each table of scores stands under a sentence that says so. No table is ordered by a score: the arms stand in the order in which `trained_out.json` names them. Every score is one on simulated volumes of the prototype eyes 6007 and 6008, with depth physics that is assumed; the eyes are prototype networks whose flow is not solved.

How the numbers are printed: with four decimals, as the command that printed the scores did; with six in the tables of the rate e; counts, seeds and the numbers of the gate with the digits that the file holds. A dash stands where a run or a rule does not have a score. Columns marked 'computed' were worked out from the numbers beside them. The tables are numbered from 3, as in the file that they come from; the tables of the guard and of the rows stand in the sections above. 'Computed here' and 'this script' mean the script that made the tables.

Two sentences hold for every table of this annex. Every score of artery against vein (K2, K3, Kv) rests on about 32 vessels of two eyes. Every U is a score on about a tenth of the class, four fifths of it capillaries (the protocol's count on the eight eyes); in the test volumes 46.1 %, 26.0 % and 27.9 % of its class voxels lie in the three bands (Annex 3.3).

How to read the numbers of the rules in Annex 4.3 (protocol, 4.4; addendum 2, 1.4). A *level* is one of the 40 levels of rule 1, given by its number: the percentiles 50 to 99.5, in equal steps, of the values that the rule cuts in that volume. *sigma_plane* and *sigma_depth* are the widths of the smoothing in voxels (rules 2 and 7). Rule 3 is Frangi's filter for bright tubes; *beta* and *c* are its two numbers. *q* is the share of the largest value above in its A-scan (rule 4), or of the largest value near by in its own sample (rule 6), that a voxel must pass. *r* is the least difference from the sample below, as a share of the larger of the two (rule 5), or the reach of the neighbourhood in voxels (rule 6). Rule 7 has a *low* and a *high* level.

### Annex 3. The scores of every run

File: `harness/runs/scores.json`, keys `runs` -> run -> threshold set -> `main` (the mean over the twelve main test volumes: eyes 6007 and 6008, held family, six scans each), `per_eye`, `own_family`. Every score is one on simulated volumes of the two prototype test eyes, with depth physics that is assumed. The arms stand in the order in which `trained_out.json` names them; that is no order by a score. Thresholds: `own` is the set that the reading reads; arm N has a second set, with thresholds from eye 6006 (`eye6006`). A dash stands where a run does not have a score: a 2D reference has no L, U or K3 (the file printed at 02:48 UTC shows 'nan' there; no such score is 'no number', see Annex 5). No scores of runs of 4,000 steps stand for: R0, 2D-P.

#### Annex 3.1 The nine names that the printing command shows

Runs of 2,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `L.all` | `L.capillary` | `U.all` | `U.capillary` | `K3` | `K2` | `P.lumen` | `P.large` | `P.capillary` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 2,000 | own | 0.6451 | 0.6100 | 0.4027 | 0.3984 | 0.5728 | 0.5867 | 0.8974 | 0.7991 | 0.8026 |
| R | 1 | 2,000 | own | 0.6576 | 0.6212 | 0.4375 | 0.4394 | 0.7759 | 0.8112 | 0.9000 | 0.8143 | 0.8005 |
| R | 2 | 2,000 | own | 0.6590 | 0.6258 | 0.4318 | 0.4290 | 0.6168 | 0.5942 | 0.9031 | 0.7867 | 0.8121 |
| H | 0 | 2,000 | own | 0.7615 | 0.7487 | 0.6258 | 0.6546 | 0.8223 | 0.8535 | 0.9274 | 0.7779 | 0.8497 |
| H | 1 | 2,000 | own | 0.7601 | 0.7469 | 0.6178 | 0.6520 | 0.6677 | 0.7352 | 0.9257 | 0.7799 | 0.8466 |
| H | 2 | 2,000 | own | 0.7606 | 0.7462 | 0.6230 | 0.6551 | 0.8473 | 0.8732 | 0.9262 | 0.8028 | 0.8469 |
| N | 0 | 2,000 | own | 0.6688 | 0.6384 | 0.4056 | 0.3988 | 0.5958 | 0.6154 | 0.9257 | 0.7910 | 0.8231 |
| N | 0 | 2,000 | of eye 6006 | 0.6691 | 0.6375 | 0.4121 | 0.4025 | 0.5958 | 0.6154 | 0.9227 | 0.8016 | 0.8231 |
| N | 1 | 2,000 | own | 0.6665 | 0.6368 | 0.4277 | 0.4257 | 0.5677 | 0.6263 | 0.9214 | 0.8053 | 0.8232 |
| N | 1 | 2,000 | of eye 6006 | 0.6652 | 0.6345 | 0.4300 | 0.4263 | 0.5677 | 0.6263 | 0.9157 | 0.8053 | 0.8209 |
| N | 2 | 2,000 | own | 0.6693 | 0.6391 | 0.4028 | 0.4027 | 0.5733 | 0.4894 | 0.9213 | 0.7859 | 0.8253 |
| N | 2 | 2,000 | of eye 6006 | 0.6691 | 0.6354 | 0.4062 | 0.4045 | 0.5733 | 0.4894 | 0.9145 | 0.7981 | 0.8237 |
| Z | 0 | 2,000 | own | 0.6250 | 0.5934 | 0.3419 | 0.3455 | 0.7557 | 0.8097 | 0.9167 | 0.7428 | 0.8149 |
| Z | 1 | 2,000 | own | 0.6303 | 0.5968 | 0.3512 | 0.3549 | 0.5510 | 0.6330 | 0.8996 | 0.7801 | 0.7923 |
| Z | 2 | 2,000 | own | 0.6263 | 0.5926 | 0.3468 | 0.3540 | 0.7032 | 0.7669 | 0.8992 | 0.7559 | 0.7926 |
| X | 0 | 2,000 | own | 0.6137 | 0.5880 | 0.3408 | 0.3365 | 0.6555 | 0.7499 | 0.9226 | 0.7537 | 0.8118 |
| X | 1 | 2,000 | own | 0.6174 | 0.5937 | 0.3601 | 0.3676 | 0.6902 | 0.7963 | 0.9189 | 0.7630 | 0.8146 |
| X | 2 | 2,000 | own | 0.6100 | 0.5867 | 0.3574 | 0.3651 | 0.7164 | 0.8055 | 0.9202 | 0.7438 | 0.8179 |
| R0 | 0 | 2,000 | own | 0.6329 | 0.5931 | 0.3843 | 0.3755 | 0.5288 | 0.5508 | 0.9067 | 0.8251 | 0.8036 |
| R0 | 1 | 2,000 | own | 0.6211 | 0.5754 | 0.4010 | 0.4001 | 0.4975 | 0.5136 | 0.8806 | 0.8044 | 0.7837 |
| R0 | 2 | 2,000 | own | 0.6390 | 0.5998 | 0.4149 | 0.4133 | 0.7360 | 0.7903 | 0.8910 | 0.7955 | 0.7983 |
| 2D-V | 0 | 2,000 | own | - | - | - | - | - | 0.5874 | 0.9124 | 0.8756 | 0.8467 |
| 2D-V | 1 | 2,000 | own | - | - | - | - | - | 0.6131 | 0.9126 | 0.8761 | 0.8464 |
| 2D-V | 2 | 2,000 | own | - | - | - | - | - | 0.5903 | 0.9127 | 0.8786 | 0.8473 |
| 2D-P | 0 | 2,000 | own | - | - | - | - | - | 0.6008 | 0.9433 | 0.8536 | 0.8797 |
| 2D-P | 1 | 2,000 | own | - | - | - | - | - | 0.6232 | 0.9440 | 0.8535 | 0.8803 |
| 2D-P | 2 | 2,000 | own | - | - | - | - | - | 0.6168 | 0.9435 | 0.8490 | 0.8794 |

Runs of 4,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `L.all` | `L.capillary` | `U.all` | `U.capillary` | `K3` | `K2` | `P.lumen` | `P.large` | `P.capillary` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 4,000 | own | 0.6701 | 0.6377 | 0.4311 | 0.4294 | 0.8472 | 0.8698 | 0.9088 | 0.7848 | 0.8133 |
| R | 1 | 4,000 | own | 0.6567 | 0.6207 | 0.4350 | 0.4291 | 0.8583 | 0.8948 | 0.9003 | 0.7912 | 0.8064 |
| R | 2 | 4,000 | own | 0.6675 | 0.6347 | 0.4413 | 0.4351 | 0.8238 | 0.8506 | 0.9065 | 0.7952 | 0.8156 |
| H | 0 | 4,000 | own | 0.7680 | 0.7544 | 0.6365 | 0.6707 | 0.8945 | 0.9166 | 0.9293 | 0.7833 | 0.8514 |
| H | 1 | 4,000 | own | 0.7692 | 0.7561 | 0.6456 | 0.6771 | 0.8921 | 0.9223 | 0.9282 | 0.7708 | 0.8500 |
| H | 2 | 4,000 | own | 0.7692 | 0.7539 | 0.6362 | 0.6642 | 0.9031 | 0.9267 | 0.9284 | 0.7893 | 0.8524 |
| N | 0 | 4,000 | own | 0.6735 | 0.6450 | 0.4100 | 0.4006 | 0.4554 | 0.4977 | 0.9259 | 0.7801 | 0.8228 |
| N | 0 | 4,000 | of eye 6006 | 0.6731 | 0.6438 | 0.4125 | 0.4021 | 0.4554 | 0.4977 | 0.9223 | 0.7913 | 0.8228 |
| N | 1 | 4,000 | own | 0.6740 | 0.6447 | 0.4097 | 0.4067 | 0.7342 | 0.7540 | 0.9269 | 0.7967 | 0.8244 |
| N | 1 | 4,000 | of eye 6006 | 0.6747 | 0.6442 | 0.4162 | 0.4104 | 0.7342 | 0.7540 | 0.9241 | 0.8127 | 0.8244 |
| N | 2 | 4,000 | own | 0.6804 | 0.6501 | 0.4222 | 0.4110 | 0.7288 | 0.7450 | 0.9199 | 0.7921 | 0.8254 |
| N | 2 | 4,000 | of eye 6006 | 0.6797 | 0.6483 | 0.4222 | 0.4110 | 0.7288 | 0.7450 | 0.9179 | 0.7999 | 0.8254 |
| Z | 0 | 4,000 | own | 0.6112 | 0.5757 | 0.3580 | 0.3607 | 0.8499 | 0.8754 | 0.9016 | 0.7890 | 0.7965 |
| Z | 1 | 4,000 | own | 0.6287 | 0.5989 | 0.3636 | 0.3679 | 0.7443 | 0.7869 | 0.9126 | 0.7852 | 0.8077 |
| Z | 2 | 4,000 | own | 0.6199 | 0.5856 | 0.3624 | 0.3760 | 0.8980 | 0.8988 | 0.8994 | 0.7944 | 0.7948 |
| X | 0 | 4,000 | own | 0.6142 | 0.5851 | 0.3413 | 0.3455 | 0.6056 | 0.6266 | 0.9225 | 0.7557 | 0.8112 |
| X | 1 | 4,000 | own | 0.6233 | 0.5943 | 0.3655 | 0.3733 | 0.6504 | 0.6875 | 0.9227 | 0.7542 | 0.8111 |
| X | 2 | 4,000 | own | 0.6127 | 0.5934 | 0.3802 | 0.3842 | 0.6848 | 0.7398 | 0.9201 | 0.6973 | 0.8208 |
| 2D-V | 0 | 4,000 | own | - | - | - | - | - | 0.5794 | 0.9134 | 0.8784 | 0.8494 |
| 2D-V | 1 | 4,000 | own | - | - | - | - | - | 0.6736 | 0.9130 | 0.8798 | 0.8470 |
| 2D-V | 2 | 4,000 | own | - | - | - | - | - | 0.6644 | 0.9143 | 0.8784 | 0.8498 |

#### Annex 3.2 L in three rows, each with its recall

Runs of 2,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `L.all` | `L.all.recall` | `L.wide` | `L.wide.recall` | `L.capillary` | `L.capillary.recall` |
|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 2,000 | own | 0.6451 | 0.6406 | 0.6952 | 0.8000 | 0.6100 | 0.5913 |
| R | 1 | 2,000 | own | 0.6576 | 0.6469 | 0.7275 | 0.8279 | 0.6212 | 0.5912 |
| R | 2 | 2,000 | own | 0.6590 | 0.6515 | 0.7141 | 0.8117 | 0.6258 | 0.6021 |
| H | 0 | 2,000 | own | 0.7615 | 0.7784 | 0.7875 | 0.8835 | 0.7487 | 0.7460 |
| H | 1 | 2,000 | own | 0.7601 | 0.7797 | 0.7886 | 0.8958 | 0.7469 | 0.7440 |
| H | 2 | 2,000 | own | 0.7606 | 0.7745 | 0.7914 | 0.8965 | 0.7462 | 0.7369 |
| N | 0 | 2,000 | own | 0.6688 | 0.7275 | 0.6809 | 0.8721 | 0.6384 | 0.6828 |
| N | 0 | 2,000 | of eye 6006 | 0.6691 | 0.7134 | 0.6882 | 0.8607 | 0.6375 | 0.6680 |
| N | 1 | 2,000 | own | 0.6665 | 0.6981 | 0.6982 | 0.8360 | 0.6368 | 0.6556 |
| N | 1 | 2,000 | of eye 6006 | 0.6652 | 0.6827 | 0.7036 | 0.8236 | 0.6345 | 0.6392 |
| N | 2 | 2,000 | own | 0.6693 | 0.7201 | 0.6967 | 0.8833 | 0.6391 | 0.6698 |
| N | 2 | 2,000 | of eye 6006 | 0.6691 | 0.6905 | 0.7135 | 0.8633 | 0.6354 | 0.6372 |
| Z | 0 | 2,000 | own | 0.6250 | 0.6788 | 0.6433 | 0.8310 | 0.5934 | 0.6321 |
| Z | 1 | 2,000 | own | 0.6303 | 0.6359 | 0.6729 | 0.8102 | 0.5968 | 0.5823 |
| Z | 2 | 2,000 | own | 0.6263 | 0.6375 | 0.6532 | 0.8213 | 0.5926 | 0.5810 |
| X | 0 | 2,000 | own | 0.6137 | 0.6583 | 0.6061 | 0.7539 | 0.5880 | 0.6288 |
| X | 1 | 2,000 | own | 0.6174 | 0.6272 | 0.6325 | 0.7375 | 0.5937 | 0.5933 |
| X | 2 | 2,000 | own | 0.6100 | 0.6295 | 0.6216 | 0.7307 | 0.5867 | 0.5983 |
| R0 | 0 | 2,000 | own | 0.6329 | 0.6403 | 0.6868 | 0.8121 | 0.5931 | 0.5871 |
| R0 | 1 | 2,000 | own | 0.6211 | 0.5952 | 0.7095 | 0.8032 | 0.5754 | 0.5310 |
| R0 | 2 | 2,000 | own | 0.6390 | 0.6108 | 0.7121 | 0.7797 | 0.5998 | 0.5588 |

Runs of 4,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `L.all` | `L.all.recall` | `L.wide` | `L.wide.recall` | `L.capillary` | `L.capillary.recall` |
|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 4,000 | own | 0.6701 | 0.6742 | 0.7187 | 0.8376 | 0.6377 | 0.6236 |
| R | 1 | 4,000 | own | 0.6567 | 0.6318 | 0.7245 | 0.7900 | 0.6207 | 0.5829 |
| R | 2 | 4,000 | own | 0.6675 | 0.6708 | 0.7248 | 0.8315 | 0.6347 | 0.6212 |
| H | 0 | 4,000 | own | 0.7680 | 0.7782 | 0.7982 | 0.8878 | 0.7544 | 0.7445 |
| H | 1 | 4,000 | own | 0.7692 | 0.7774 | 0.7996 | 0.8830 | 0.7561 | 0.7450 |
| H | 2 | 4,000 | own | 0.7692 | 0.7718 | 0.8063 | 0.8843 | 0.7539 | 0.7372 |
| N | 0 | 4,000 | own | 0.6735 | 0.7175 | 0.6854 | 0.8400 | 0.6450 | 0.6798 |
| N | 0 | 4,000 | of eye 6006 | 0.6731 | 0.7034 | 0.6911 | 0.8281 | 0.6438 | 0.6649 |
| N | 1 | 4,000 | own | 0.6740 | 0.7366 | 0.6898 | 0.8772 | 0.6447 | 0.6932 |
| N | 1 | 4,000 | of eye 6006 | 0.6747 | 0.7222 | 0.6977 | 0.8669 | 0.6442 | 0.6776 |
| N | 2 | 4,000 | own | 0.6804 | 0.7038 | 0.7039 | 0.8414 | 0.6501 | 0.6614 |
| N | 2 | 4,000 | of eye 6006 | 0.6797 | 0.6888 | 0.7105 | 0.8290 | 0.6483 | 0.6455 |
| Z | 0 | 4,000 | own | 0.6112 | 0.6208 | 0.6515 | 0.7950 | 0.5757 | 0.5674 |
| Z | 1 | 4,000 | own | 0.6287 | 0.6615 | 0.6507 | 0.8168 | 0.5989 | 0.6138 |
| Z | 2 | 4,000 | own | 0.6199 | 0.6217 | 0.6542 | 0.8097 | 0.5856 | 0.5638 |
| X | 0 | 4,000 | own | 0.6142 | 0.6418 | 0.6329 | 0.7658 | 0.5851 | 0.6035 |
| X | 1 | 4,000 | own | 0.6233 | 0.6493 | 0.6467 | 0.7826 | 0.5943 | 0.6082 |
| X | 2 | 4,000 | own | 0.6127 | 0.6420 | 0.6091 | 0.7113 | 0.5934 | 0.6206 |

#### Annex 3.3 U in three rows, each with its recall

U is the score under another vessel. By the protocol (3.4) it is a score on about a tenth of the class, four fifths of it capillaries; those two numbers are the protocol's count on the eight eyes, and no file of the run holds them for the test volumes. What the frozen scores hold is the number of class voxels of U in each of the three bands (the calibre of the widest thick voxel above). The share of each band, computed here from the three counts of the run `R_s0_4000` (the counts are of the truth and the same in every 3D run and rule):

| where | voxels, 10 to under 15 um | share (computed) | voxels, 15 to under 25 um | share (computed) | voxels, 25 um and more | share (computed) |
|---|---|---|---|---|---|---|
| the mean over the twelve main test volumes | 5238.5 | 0.4610 | 2952.0 | 0.2598 | 3174.0 | 0.2793 |
| eye 6007 | 5491.0 | 0.4934 | 3057.0 | 0.2747 | 2582.0 | 0.2320 |
| eye 6008 | 4986.0 | 0.4299 | 2847.0 | 0.2455 | 3766.0 | 0.3247 |

Runs of 2,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `U.all` | `U.all.recall` | `U.wide` | `U.wide.recall` | `U.capillary` | `U.capillary.recall` |
|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 2,000 | own | 0.4027 | 0.4985 | 0.3078 | 0.6775 | 0.3984 | 0.4566 |
| R | 1 | 2,000 | own | 0.4375 | 0.5341 | 0.3516 | 0.7404 | 0.4394 | 0.4861 |
| R | 2 | 2,000 | own | 0.4318 | 0.5264 | 0.3413 | 0.7414 | 0.4290 | 0.4763 |
| H | 0 | 2,000 | own | 0.6258 | 0.6655 | 0.5207 | 0.8036 | 0.6546 | 0.6331 |
| H | 1 | 2,000 | own | 0.6178 | 0.6711 | 0.5101 | 0.8380 | 0.6520 | 0.6321 |
| H | 2 | 2,000 | own | 0.6230 | 0.6686 | 0.5180 | 0.8365 | 0.6551 | 0.6293 |
| N | 0 | 2,000 | own | 0.4056 | 0.5904 | 0.2806 | 0.7839 | 0.3988 | 0.5453 |
| N | 0 | 2,000 | of eye 6006 | 0.4121 | 0.5575 | 0.2972 | 0.7512 | 0.4025 | 0.5123 |
| N | 1 | 2,000 | own | 0.4277 | 0.5730 | 0.3193 | 0.7702 | 0.4257 | 0.5270 |
| N | 1 | 2,000 | of eye 6006 | 0.4300 | 0.5555 | 0.3292 | 0.7553 | 0.4263 | 0.5089 |
| N | 2 | 2,000 | own | 0.4028 | 0.5625 | 0.2943 | 0.7901 | 0.4027 | 0.5094 |
| N | 2 | 2,000 | of eye 6006 | 0.4062 | 0.5448 | 0.3046 | 0.7742 | 0.4045 | 0.4914 |
| Z | 0 | 2,000 | own | 0.3419 | 0.6176 | 0.2113 | 0.7765 | 0.3455 | 0.5807 |
| Z | 1 | 2,000 | own | 0.3512 | 0.5663 | 0.2243 | 0.7386 | 0.3549 | 0.5262 |
| Z | 2 | 2,000 | own | 0.3468 | 0.6120 | 0.2097 | 0.7865 | 0.3540 | 0.5715 |
| X | 0 | 2,000 | own | 0.3408 | 0.6073 | 0.2111 | 0.7709 | 0.3365 | 0.5689 |
| X | 1 | 2,000 | own | 0.3601 | 0.5953 | 0.2356 | 0.7885 | 0.3676 | 0.5501 |
| X | 2 | 2,000 | own | 0.3574 | 0.5750 | 0.2321 | 0.7306 | 0.3651 | 0.5385 |
| R0 | 0 | 2,000 | own | 0.3843 | 0.5277 | 0.2828 | 0.6993 | 0.3755 | 0.4876 |
| R0 | 1 | 2,000 | own | 0.4010 | 0.5016 | 0.3106 | 0.6825 | 0.4001 | 0.4594 |
| R0 | 2 | 2,000 | own | 0.4149 | 0.4906 | 0.3228 | 0.6437 | 0.4133 | 0.4549 |

Runs of 4,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `U.all` | `U.all.recall` | `U.wide` | `U.wide.recall` | `U.capillary` | `U.capillary.recall` |
|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 4,000 | own | 0.4311 | 0.5391 | 0.3341 | 0.7286 | 0.4294 | 0.4947 |
| R | 1 | 4,000 | own | 0.4350 | 0.5052 | 0.3520 | 0.6864 | 0.4291 | 0.4628 |
| R | 2 | 4,000 | own | 0.4413 | 0.4976 | 0.3684 | 0.6930 | 0.4351 | 0.4520 |
| H | 0 | 4,000 | own | 0.6365 | 0.6897 | 0.5185 | 0.8226 | 0.6707 | 0.6586 |
| H | 1 | 4,000 | own | 0.6456 | 0.6908 | 0.5442 | 0.8294 | 0.6771 | 0.6583 |
| H | 2 | 4,000 | own | 0.6362 | 0.6595 | 0.5447 | 0.8113 | 0.6642 | 0.6239 |
| N | 0 | 4,000 | own | 0.4100 | 0.5606 | 0.2929 | 0.7352 | 0.4006 | 0.5198 |
| N | 0 | 4,000 | of eye 6006 | 0.4125 | 0.5449 | 0.3006 | 0.7198 | 0.4021 | 0.5040 |
| N | 1 | 4,000 | own | 0.4097 | 0.5895 | 0.2900 | 0.7791 | 0.4067 | 0.5453 |
| N | 1 | 4,000 | of eye 6006 | 0.4162 | 0.5564 | 0.3082 | 0.7479 | 0.4104 | 0.5118 |
| N | 2 | 4,000 | own | 0.4222 | 0.5269 | 0.3178 | 0.7166 | 0.4110 | 0.4827 |
| N | 2 | 4,000 | of eye 6006 | 0.4222 | 0.5269 | 0.3178 | 0.7166 | 0.4110 | 0.4827 |
| Z | 0 | 4,000 | own | 0.3580 | 0.5600 | 0.2265 | 0.7150 | 0.3607 | 0.5239 |
| Z | 1 | 4,000 | own | 0.3636 | 0.5950 | 0.2259 | 0.7549 | 0.3679 | 0.5577 |
| Z | 2 | 4,000 | own | 0.3624 | 0.5979 | 0.2196 | 0.7682 | 0.3760 | 0.5583 |
| X | 0 | 4,000 | own | 0.3413 | 0.6120 | 0.2113 | 0.7723 | 0.3455 | 0.5744 |
| X | 1 | 4,000 | own | 0.3655 | 0.6152 | 0.2380 | 0.8030 | 0.3733 | 0.5713 |
| X | 2 | 4,000 | own | 0.3802 | 0.6140 | 0.2494 | 0.7669 | 0.3842 | 0.5782 |

#### Annex 3.4 U in three bands (read by no row)

Runs of 2,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `U.10_15` | `U.10_15.recall` | `U.15_25` | `U.15_25.recall` | `U.25_up` | `U.25_up.recall` |
|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 2,000 | own | 0.4706 | 0.5883 | 0.3818 | 0.4948 | 0.3022 | 0.3529 |
| R | 1 | 2,000 | own | 0.5061 | 0.6202 | 0.4209 | 0.5362 | 0.3336 | 0.3889 |
| R | 2 | 2,000 | own | 0.5041 | 0.6198 | 0.4154 | 0.5211 | 0.3204 | 0.3749 |
| H | 0 | 2,000 | own | 0.6596 | 0.7175 | 0.6398 | 0.6832 | 0.5509 | 0.5632 |
| H | 1 | 2,000 | own | 0.6541 | 0.7188 | 0.6266 | 0.6941 | 0.5447 | 0.5703 |
| H | 2 | 2,000 | own | 0.6512 | 0.7196 | 0.6379 | 0.6936 | 0.5570 | 0.5620 |
| N | 0 | 2,000 | own | 0.4798 | 0.6600 | 0.3904 | 0.5919 | 0.3089 | 0.4724 |
| N | 0 | 2,000 | of eye 6006 | 0.4849 | 0.6267 | 0.3984 | 0.5597 | 0.3135 | 0.4393 |
| N | 1 | 2,000 | own | 0.4913 | 0.6557 | 0.4178 | 0.5767 | 0.3296 | 0.4315 |
| N | 1 | 2,000 | of eye 6006 | 0.4939 | 0.6382 | 0.4208 | 0.5591 | 0.3296 | 0.4141 |
| N | 2 | 2,000 | own | 0.4847 | 0.6336 | 0.3912 | 0.5697 | 0.2956 | 0.4376 |
| N | 2 | 2,000 | of eye 6006 | 0.4872 | 0.6160 | 0.3944 | 0.5507 | 0.2989 | 0.4211 |
| Z | 0 | 2,000 | own | 0.4473 | 0.6423 | 0.3245 | 0.6461 | 0.2447 | 0.5497 |
| Z | 1 | 2,000 | own | 0.4499 | 0.6110 | 0.3310 | 0.5822 | 0.2512 | 0.4785 |
| Z | 2 | 2,000 | own | 0.4661 | 0.6325 | 0.3271 | 0.6356 | 0.2442 | 0.5574 |
| X | 0 | 2,000 | own | 0.4237 | 0.6687 | 0.3312 | 0.6110 | 0.2424 | 0.4997 |
| X | 1 | 2,000 | own | 0.4374 | 0.6741 | 0.3496 | 0.6000 | 0.2572 | 0.4579 |
| X | 2 | 2,000 | own | 0.4337 | 0.6764 | 0.3451 | 0.5854 | 0.2462 | 0.3950 |
| R0 | 0 | 2,000 | own | 0.4613 | 0.5953 | 0.3641 | 0.5328 | 0.2867 | 0.4092 |
| R0 | 1 | 2,000 | own | 0.4673 | 0.5752 | 0.3845 | 0.5158 | 0.3052 | 0.3671 |
| R0 | 2 | 2,000 | own | 0.4847 | 0.5731 | 0.3954 | 0.4964 | 0.3111 | 0.3482 |

Runs of 4,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `U.10_15` | `U.10_15.recall` | `U.15_25` | `U.15_25.recall` | `U.25_up` | `U.25_up.recall` |
|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 4,000 | own | 0.5050 | 0.6395 | 0.4158 | 0.5343 | 0.3151 | 0.3763 |
| R | 1 | 4,000 | own | 0.4989 | 0.5962 | 0.4275 | 0.5100 | 0.3224 | 0.3490 |
| R | 2 | 4,000 | own | 0.5058 | 0.5926 | 0.4283 | 0.4958 | 0.3327 | 0.3424 |
| H | 0 | 4,000 | own | 0.6680 | 0.7349 | 0.6480 | 0.7100 | 0.5689 | 0.5957 |
| H | 1 | 4,000 | own | 0.6710 | 0.7236 | 0.6576 | 0.7065 | 0.5898 | 0.6215 |
| H | 2 | 4,000 | own | 0.6667 | 0.7134 | 0.6546 | 0.6885 | 0.5604 | 0.5425 |
| N | 0 | 4,000 | own | 0.4830 | 0.6271 | 0.4019 | 0.5599 | 0.3089 | 0.4498 |
| N | 0 | 4,000 | of eye 6006 | 0.4849 | 0.6111 | 0.4049 | 0.5440 | 0.3107 | 0.4343 |
| N | 1 | 4,000 | own | 0.4882 | 0.6699 | 0.3982 | 0.5931 | 0.3004 | 0.4507 |
| N | 1 | 4,000 | of eye 6006 | 0.4956 | 0.6378 | 0.4058 | 0.5583 | 0.3022 | 0.4172 |
| N | 2 | 4,000 | own | 0.4884 | 0.5894 | 0.4140 | 0.5318 | 0.3253 | 0.4167 |
| N | 2 | 4,000 | of eye 6006 | 0.4884 | 0.5894 | 0.4140 | 0.5318 | 0.3253 | 0.4167 |
| Z | 0 | 4,000 | own | 0.4575 | 0.5912 | 0.3372 | 0.5822 | 0.2623 | 0.4898 |
| Z | 1 | 4,000 | own | 0.4650 | 0.6310 | 0.3496 | 0.6221 | 0.2601 | 0.5121 |
| Z | 2 | 4,000 | own | 0.4722 | 0.6099 | 0.3432 | 0.6306 | 0.2648 | 0.5483 |
| X | 0 | 4,000 | own | 0.4340 | 0.6846 | 0.3263 | 0.6119 | 0.2356 | 0.4904 |
| X | 1 | 4,000 | own | 0.4504 | 0.6969 | 0.3572 | 0.6169 | 0.2538 | 0.4758 |
| X | 2 | 4,000 | own | 0.4401 | 0.6869 | 0.3671 | 0.6242 | 0.2967 | 0.4816 |

#### Annex 3.5 K: artery against vein

K rests on about 32 vessels of two eyes (protocol, section 1). By the frozen scores (`per_eye` of the run `R_s0_4000`; the runs are of the truth and the same in every run): eye 6007: 8 artery runs and 6 vein runs; eye 6008: 10 artery runs and 8 vein runs; together 32 (computed). `K2` is the score at pixels and `K2.without_largest` the same with the largest run of each kind left out; the rows read these two. `K3` (voxels), `K3.without_largest`, `Kv` (one vote a vessel) and 'which is on top' (`on_top.right`, the share right at the `on_top.pixels` pixels with both kinds) are read by no row. The shares are those of the largest artery run and of the largest vein run among the voxels of K of their kind.

Runs of 2,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `K2` | `K2.without_largest` | `K3` | `K3.without_largest` | `Kv` | `largest_run_share.artery` | `largest_run_share.vein` | `runs.artery` | `runs.vein` | `on_top.right` | `on_top.pixels` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 2,000 | own | 0.5867 | 0.6020 | 0.5728 | 0.5984 | 0.7865 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.6963 | 121.0 |
| R | 1 | 2,000 | own | 0.8112 | 0.8126 | 0.7759 | 0.7752 | 0.9826 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.8365 | 121.0 |
| R | 2 | 2,000 | own | 0.5942 | 0.6430 | 0.6168 | 0.6438 | 0.8559 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.8023 | 121.0 |
| H | 0 | 2,000 | own | 0.8535 | 0.8605 | 0.8223 | 0.8393 | 1.0000 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.8806 | 121.0 |
| H | 1 | 2,000 | own | 0.7352 | 0.7629 | 0.6677 | 0.6887 | 0.9722 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.7806 | 121.0 |
| H | 2 | 2,000 | own | 0.8732 | 0.8898 | 0.8473 | 0.8697 | 1.0000 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.9014 | 121.0 |
| N | 0 | 2,000 | own | 0.6154 | 0.6054 | 0.5958 | 0.6016 | 0.8427 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.7188 | 121.0 |
| N | 0 | 2,000 | of eye 6006 | 0.6154 | 0.6054 | 0.5958 | 0.6016 | 0.8427 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.7188 | 121.0 |
| N | 1 | 2,000 | own | 0.6263 | 0.6365 | 0.5677 | 0.5786 | 0.7448 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.6380 | 121.0 |
| N | 1 | 2,000 | of eye 6006 | 0.6263 | 0.6365 | 0.5677 | 0.5786 | 0.7448 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.6380 | 121.0 |
| N | 2 | 2,000 | own | 0.4894 | 0.5364 | 0.5733 | 0.5912 | 0.9236 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.7597 | 121.0 |
| N | 2 | 2,000 | of eye 6006 | 0.4894 | 0.5364 | 0.5733 | 0.5912 | 0.9236 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.7597 | 121.0 |
| Z | 0 | 2,000 | own | 0.8097 | 0.8104 | 0.7557 | 0.7685 | 0.9646 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.7895 | 121.0 |
| Z | 1 | 2,000 | own | 0.6330 | 0.6246 | 0.5510 | 0.5400 | 0.5677 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.4517 | 121.0 |
| Z | 2 | 2,000 | own | 0.7669 | 0.7774 | 0.7032 | 0.7156 | 0.9688 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.7965 | 121.0 |
| X | 0 | 2,000 | own | 0.7499 | 0.7346 | 0.6555 | 0.6701 | 0.7743 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.7376 | 121.0 |
| X | 1 | 2,000 | own | 0.7963 | 0.7942 | 0.6902 | 0.7021 | 0.8854 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.5815 | 121.0 |
| X | 2 | 2,000 | own | 0.8055 | 0.8063 | 0.7164 | 0.7262 | 0.9271 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.6839 | 121.0 |
| R0 | 0 | 2,000 | own | 0.5508 | 0.5470 | 0.5288 | 0.5247 | 0.5042 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.5212 | 121.0 |
| R0 | 1 | 2,000 | own | 0.5136 | 0.5032 | 0.4975 | 0.4795 | 0.5000 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.4207 | 121.0 |
| R0 | 2 | 2,000 | own | 0.7903 | 0.8167 | 0.7360 | 0.7640 | 0.9688 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.8475 | 121.0 |
| 2D-V | 0 | 2,000 | own | 0.5874 | 0.5401 | - | - | - | 0.2070 | 0.3594 | 9.0 | 7.0 | - | - |
| 2D-V | 1 | 2,000 | own | 0.6131 | 0.6120 | - | - | - | 0.2070 | 0.3594 | 9.0 | 7.0 | - | - |
| 2D-V | 2 | 2,000 | own | 0.5903 | 0.5848 | - | - | - | 0.2070 | 0.3594 | 9.0 | 7.0 | - | - |
| 2D-P | 0 | 2,000 | own | 0.6008 | 0.5871 | - | - | - | 0.2070 | 0.3594 | 9.0 | 7.0 | - | - |
| 2D-P | 1 | 2,000 | own | 0.6232 | 0.6153 | - | - | - | 0.2070 | 0.3594 | 9.0 | 7.0 | - | - |
| 2D-P | 2 | 2,000 | own | 0.6168 | 0.5999 | - | - | - | 0.2070 | 0.3594 | 9.0 | 7.0 | - | - |

Runs of 4,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `K2` | `K2.without_largest` | `K3` | `K3.without_largest` | `Kv` | `largest_run_share.artery` | `largest_run_share.vein` | `runs.artery` | `runs.vein` | `on_top.right` | `on_top.pixels` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 4,000 | own | 0.8698 | 0.8796 | 0.8472 | 0.8614 | 1.0000 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.8109 | 121.0 |
| R | 1 | 4,000 | own | 0.8948 | 0.8974 | 0.8583 | 0.8657 | 1.0000 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.8272 | 121.0 |
| R | 2 | 4,000 | own | 0.8506 | 0.8605 | 0.8238 | 0.8392 | 1.0000 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.8593 | 121.0 |
| H | 0 | 4,000 | own | 0.9166 | 0.9243 | 0.8945 | 0.9054 | 1.0000 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.9215 | 121.0 |
| H | 1 | 4,000 | own | 0.9223 | 0.9280 | 0.8921 | 0.9014 | 1.0000 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.8808 | 121.0 |
| H | 2 | 4,000 | own | 0.9267 | 0.9336 | 0.9031 | 0.9185 | 1.0000 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.9098 | 121.0 |
| N | 0 | 4,000 | own | 0.4977 | 0.4816 | 0.4554 | 0.4345 | 0.5000 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.4109 | 121.0 |
| N | 0 | 4,000 | of eye 6006 | 0.4977 | 0.4816 | 0.4554 | 0.4345 | 0.5000 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.4109 | 121.0 |
| N | 1 | 4,000 | own | 0.7540 | 0.7975 | 0.7342 | 0.7801 | 0.8906 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.8402 | 121.0 |
| N | 1 | 4,000 | of eye 6006 | 0.7540 | 0.7975 | 0.7342 | 0.7801 | 0.8906 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.8402 | 121.0 |
| N | 2 | 4,000 | own | 0.7450 | 0.7795 | 0.7288 | 0.7608 | 0.8750 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.8642 | 121.0 |
| N | 2 | 4,000 | of eye 6006 | 0.7450 | 0.7795 | 0.7288 | 0.7608 | 0.8750 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.8642 | 121.0 |
| Z | 0 | 4,000 | own | 0.8754 | 0.8986 | 0.8499 | 0.8766 | 1.0000 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.9042 | 121.0 |
| Z | 1 | 4,000 | own | 0.7869 | 0.8269 | 0.7443 | 0.7889 | 0.8733 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.6972 | 121.0 |
| Z | 2 | 4,000 | own | 0.8988 | 0.9021 | 0.8980 | 0.9043 | 1.0000 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.8272 | 121.0 |
| X | 0 | 4,000 | own | 0.6266 | 0.6222 | 0.6056 | 0.6062 | 0.6323 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.5777 | 121.0 |
| X | 1 | 4,000 | own | 0.6875 | 0.7095 | 0.6504 | 0.6850 | 0.8330 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.6620 | 121.0 |
| X | 2 | 4,000 | own | 0.7398 | 0.7570 | 0.6848 | 0.7189 | 0.8073 | 0.2070 | 0.3594 | 9.0 | 7.0 | 0.7385 | 121.0 |
| 2D-V | 0 | 4,000 | own | 0.5794 | 0.5767 | - | - | - | 0.2070 | 0.3594 | 9.0 | 7.0 | - | - |
| 2D-V | 1 | 4,000 | own | 0.6736 | 0.6552 | - | - | - | 0.2070 | 0.3594 | 9.0 | 7.0 | - | - |
| 2D-V | 2 | 4,000 | own | 0.6644 | 0.6613 | - | - | - | 0.2070 | 0.3594 | 9.0 | 7.0 | - | - |

The reference of K, the rule 'every voxel (K2: every pixel) is of the kind that is commoner among the K voxels (the K2 pixels) of the truth of eye 6006' (`scores.json` -> `rules` -> `every_voxel_of_the_commoner_kind`). By the gate (`gate/gate.json` -> `steps` -> `9 printed for the report` -> `eye_6006`) the commoner kind is `vein` among the K voxels and `vein` among the K2 pixels. The guard 'trained out' gives these numbers no word.

| `K2` | `K2.without_largest` | `K3` | `K3.without_largest` | `Kv` | `on_top.right` |
|---|---|---|---|---|---|
| 0.3562 | 0.3375 | 0.3647 | 0.3402 | 0.5000 | 0.3211 |

#### Annex 3.6 P: the projected answers on the three 2D labels, each with its floor

Beside every P stands `every_pixel_marked`: the Dice that a method would have on that label if it marked every A-scan (addendum 1, A.10). On the label 'lumen' that floor is high, because the label holds most pixels of a field (protocol, 3.6).

Runs of 2,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `P.lumen` | every pixel marked | `P.large` | every pixel marked | `P.capillary` | every pixel marked |
|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 2,000 | own | 0.8974 | 0.8103 | 0.7991 | 0.1647 | 0.8026 | 0.7061 |
| R | 1 | 2,000 | own | 0.9000 | 0.8103 | 0.8143 | 0.1647 | 0.8005 | 0.7061 |
| R | 2 | 2,000 | own | 0.9031 | 0.8103 | 0.7867 | 0.1647 | 0.8121 | 0.7061 |
| H | 0 | 2,000 | own | 0.9274 | 0.8103 | 0.7779 | 0.1647 | 0.8497 | 0.7061 |
| H | 1 | 2,000 | own | 0.9257 | 0.8103 | 0.7799 | 0.1647 | 0.8466 | 0.7061 |
| H | 2 | 2,000 | own | 0.9262 | 0.8103 | 0.8028 | 0.1647 | 0.8469 | 0.7061 |
| N | 0 | 2,000 | own | 0.9257 | 0.8103 | 0.7910 | 0.1647 | 0.8231 | 0.7061 |
| N | 0 | 2,000 | of eye 6006 | 0.9227 | 0.8103 | 0.8016 | 0.1647 | 0.8231 | 0.7061 |
| N | 1 | 2,000 | own | 0.9214 | 0.8103 | 0.8053 | 0.1647 | 0.8232 | 0.7061 |
| N | 1 | 2,000 | of eye 6006 | 0.9157 | 0.8103 | 0.8053 | 0.1647 | 0.8209 | 0.7061 |
| N | 2 | 2,000 | own | 0.9213 | 0.8103 | 0.7859 | 0.1647 | 0.8253 | 0.7061 |
| N | 2 | 2,000 | of eye 6006 | 0.9145 | 0.8103 | 0.7981 | 0.1647 | 0.8237 | 0.7061 |
| Z | 0 | 2,000 | own | 0.9167 | 0.8103 | 0.7428 | 0.1647 | 0.8149 | 0.7061 |
| Z | 1 | 2,000 | own | 0.8996 | 0.8103 | 0.7801 | 0.1647 | 0.7923 | 0.7061 |
| Z | 2 | 2,000 | own | 0.8992 | 0.8103 | 0.7559 | 0.1647 | 0.7926 | 0.7061 |
| X | 0 | 2,000 | own | 0.9226 | 0.8103 | 0.7537 | 0.1647 | 0.8118 | 0.7061 |
| X | 1 | 2,000 | own | 0.9189 | 0.8103 | 0.7630 | 0.1647 | 0.8146 | 0.7061 |
| X | 2 | 2,000 | own | 0.9202 | 0.8103 | 0.7438 | 0.1647 | 0.8179 | 0.7061 |
| R0 | 0 | 2,000 | own | 0.9067 | 0.8103 | 0.8251 | 0.1647 | 0.8036 | 0.7061 |
| R0 | 1 | 2,000 | own | 0.8806 | 0.8103 | 0.8044 | 0.1647 | 0.7837 | 0.7061 |
| R0 | 2 | 2,000 | own | 0.8910 | 0.8103 | 0.7955 | 0.1647 | 0.7983 | 0.7061 |
| 2D-V | 0 | 2,000 | own | 0.9124 | 0.8103 | 0.8756 | 0.1647 | 0.8467 | 0.7061 |
| 2D-V | 1 | 2,000 | own | 0.9126 | 0.8103 | 0.8761 | 0.1647 | 0.8464 | 0.7061 |
| 2D-V | 2 | 2,000 | own | 0.9127 | 0.8103 | 0.8786 | 0.1647 | 0.8473 | 0.7061 |
| 2D-P | 0 | 2,000 | own | 0.9433 | 0.8103 | 0.8536 | 0.1647 | 0.8797 | 0.7061 |
| 2D-P | 1 | 2,000 | own | 0.9440 | 0.8103 | 0.8535 | 0.1647 | 0.8803 | 0.7061 |
| 2D-P | 2 | 2,000 | own | 0.9435 | 0.8103 | 0.8490 | 0.1647 | 0.8794 | 0.7061 |

Runs of 4,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `P.lumen` | every pixel marked | `P.large` | every pixel marked | `P.capillary` | every pixel marked |
|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 4,000 | own | 0.9088 | 0.8103 | 0.7848 | 0.1647 | 0.8133 | 0.7061 |
| R | 1 | 4,000 | own | 0.9003 | 0.8103 | 0.7912 | 0.1647 | 0.8064 | 0.7061 |
| R | 2 | 4,000 | own | 0.9065 | 0.8103 | 0.7952 | 0.1647 | 0.8156 | 0.7061 |
| H | 0 | 4,000 | own | 0.9293 | 0.8103 | 0.7833 | 0.1647 | 0.8514 | 0.7061 |
| H | 1 | 4,000 | own | 0.9282 | 0.8103 | 0.7708 | 0.1647 | 0.8500 | 0.7061 |
| H | 2 | 4,000 | own | 0.9284 | 0.8103 | 0.7893 | 0.1647 | 0.8524 | 0.7061 |
| N | 0 | 4,000 | own | 0.9259 | 0.8103 | 0.7801 | 0.1647 | 0.8228 | 0.7061 |
| N | 0 | 4,000 | of eye 6006 | 0.9223 | 0.8103 | 0.7913 | 0.1647 | 0.8228 | 0.7061 |
| N | 1 | 4,000 | own | 0.9269 | 0.8103 | 0.7967 | 0.1647 | 0.8244 | 0.7061 |
| N | 1 | 4,000 | of eye 6006 | 0.9241 | 0.8103 | 0.8127 | 0.1647 | 0.8244 | 0.7061 |
| N | 2 | 4,000 | own | 0.9199 | 0.8103 | 0.7921 | 0.1647 | 0.8254 | 0.7061 |
| N | 2 | 4,000 | of eye 6006 | 0.9179 | 0.8103 | 0.7999 | 0.1647 | 0.8254 | 0.7061 |
| Z | 0 | 4,000 | own | 0.9016 | 0.8103 | 0.7890 | 0.1647 | 0.7965 | 0.7061 |
| Z | 1 | 4,000 | own | 0.9126 | 0.8103 | 0.7852 | 0.1647 | 0.8077 | 0.7061 |
| Z | 2 | 4,000 | own | 0.8994 | 0.8103 | 0.7944 | 0.1647 | 0.7948 | 0.7061 |
| X | 0 | 4,000 | own | 0.9225 | 0.8103 | 0.7557 | 0.1647 | 0.8112 | 0.7061 |
| X | 1 | 4,000 | own | 0.9227 | 0.8103 | 0.7542 | 0.1647 | 0.8111 | 0.7061 |
| X | 2 | 4,000 | own | 0.9201 | 0.8103 | 0.6973 | 0.1647 | 0.8208 | 0.7061 |
| 2D-V | 0 | 4,000 | own | 0.9134 | 0.8103 | 0.8784 | 0.1647 | 0.8494 | 0.7061 |
| 2D-V | 1 | 4,000 | own | 0.9130 | 0.8103 | 0.8798 | 0.1647 | 0.8470 | 0.7061 |
| 2D-V | 2 | 4,000 | own | 0.9143 | 0.8103 | 0.8784 | 0.1647 | 0.8498 | 0.7061 |

#### Annex 3.7 The rate e with its two parts, for Z, X and R

For an arm and a volume, e is the marked share of the voxels with the tail label that are away from every vessel (the tail part) less the marked share of the voxels without the tail label that are away from every vessel (the empty part), sample by sample, over the samples that hold 500 voxels or more of each part (addendum 2, 6.3); `samples` is the mean number of such samples a volume. For the U marks the tail part is counted inside the mask of U and the empty part in the whole volume. Beside, read by no rule: e with both parts pooled over the volume, e as addendum 1 worded it with its two parts, and the old share of an arm's marks that lie in voxels with tail and no class voxel. Six decimals.

The L marks.

Runs of 2,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `e.L` | tail part | empty part | samples | `e_pooled.L` | `e_as_addendum_1.L` | its tail part | its empty part | `marks_in_tail_without_class` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 2,000 | own | 0.010289 | 0.010565 | 0.000276 | 14.25 | 0.010412 | -0.009271 | 0.024675 | 0.033946 | 0.178221 |
| R | 1 | 2,000 | own | 0.006362 | 0.006511 | 0.000148 | 14.25 | 0.006453 | -0.012369 | 0.021331 | 0.033699 | 0.157653 |
| R | 2 | 2,000 | own | 0.007878 | 0.008023 | 0.000145 | 14.25 | 0.007946 | -0.013546 | 0.021325 | 0.034871 | 0.155899 |
| Z | 0 | 2,000 | own | 0.012613 | 0.017578 | 0.004965 | 14.25 | 0.017093 | -0.025541 | 0.030314 | 0.055855 | 0.182829 |
| Z | 1 | 2,000 | own | 0.010297 | 0.011115 | 0.000818 | 14.25 | 0.010909 | -0.027358 | 0.020152 | 0.047510 | 0.140585 |
| Z | 2 | 2,000 | own | 0.013488 | 0.014934 | 0.001446 | 14.25 | 0.014613 | -0.020726 | 0.024274 | 0.045000 | 0.166489 |
| X | 0 | 2,000 | own | 0.020406 | 0.021231 | 0.000825 | 14.25 | 0.020900 | -0.001964 | 0.039574 | 0.041538 | 0.244636 |
| X | 1 | 2,000 | own | 0.012350 | 0.012721 | 0.000371 | 14.25 | 0.012552 | -0.008461 | 0.029965 | 0.038426 | 0.206135 |
| X | 2 | 2,000 | own | 0.012847 | 0.013644 | 0.000797 | 14.25 | 0.013381 | -0.008088 | 0.032706 | 0.040794 | 0.217175 |

Runs of 4,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `e.L` | tail part | empty part | samples | `e_pooled.L` | `e_as_addendum_1.L` | its tail part | its empty part | `marks_in_tail_without_class` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 4,000 | own | 0.008879 | 0.008959 | 0.000081 | 14.25 | 0.008934 | -0.011430 | 0.023202 | 0.034632 | 0.163742 |
| R | 1 | 4,000 | own | 0.006861 | 0.007004 | 0.000143 | 14.25 | 0.006938 | -0.009637 | 0.020071 | 0.029708 | 0.155242 |
| R | 2 | 4,000 | own | 0.007241 | 0.007438 | 0.000198 | 14.25 | 0.007359 | -0.015260 | 0.021698 | 0.036958 | 0.153889 |
| Z | 0 | 4,000 | own | 0.012312 | 0.013200 | 0.000888 | 14.25 | 0.012992 | -0.030124 | 0.021324 | 0.051448 | 0.147023 |
| Z | 1 | 4,000 | own | 0.013892 | 0.014634 | 0.000742 | 14.25 | 0.014420 | -0.029502 | 0.024448 | 0.053950 | 0.157147 |
| Z | 2 | 4,000 | own | 0.011925 | 0.013174 | 0.001249 | 14.25 | 0.012947 | -0.025416 | 0.021107 | 0.046523 | 0.149396 |
| X | 0 | 4,000 | own | 0.015480 | 0.015958 | 0.000478 | 14.25 | 0.015652 | -0.001975 | 0.036245 | 0.038219 | 0.236469 |
| X | 1 | 4,000 | own | 0.013662 | 0.014250 | 0.000589 | 14.25 | 0.014014 | -0.007243 | 0.032942 | 0.040184 | 0.215786 |
| X | 2 | 4,000 | own | 0.014366 | 0.014990 | 0.000624 | 14.25 | 0.014752 | -0.006376 | 0.034984 | 0.041360 | 0.225459 |

The U marks.

Runs of 2,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `e.U` | tail part | empty part | samples | `e_pooled.U` | `e_as_addendum_1.U` | its tail part | its empty part | `marks_in_tail_without_class.U` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 2,000 | own | 0.046426 | 0.046663 | 0.000237 | 12.00 | 0.046486 | -0.172848 | 0.064591 | 0.237439 | 0.504906 |
| R | 1 | 2,000 | own | 0.033292 | 0.033426 | 0.000134 | 12.00 | 0.033344 | -0.185342 | 0.057831 | 0.243173 | 0.459923 |
| R | 2 | 2,000 | own | 0.040597 | 0.040728 | 0.000131 | 12.00 | 0.040622 | -0.193127 | 0.057913 | 0.251040 | 0.462939 |
| Z | 0 | 2,000 | own | 0.099552 | 0.109080 | 0.009528 | 12.00 | 0.108077 | -0.302566 | 0.134699 | 0.437265 | 0.594863 |
| Z | 1 | 2,000 | own | 0.090113 | 0.092088 | 0.001975 | 12.00 | 0.091492 | -0.298966 | 0.107964 | 0.406930 | 0.562401 |
| Z | 2 | 2,000 | own | 0.105463 | 0.108369 | 0.002906 | 12.00 | 0.107649 | -0.325957 | 0.125728 | 0.451686 | 0.578254 |
| X | 0 | 2,000 | own | 0.122547 | 0.123812 | 0.001264 | 12.00 | 0.123159 | -0.201079 | 0.140252 | 0.341332 | 0.629916 |
| X | 1 | 2,000 | own | 0.085661 | 0.086423 | 0.000763 | 12.00 | 0.085971 | -0.266663 | 0.115082 | 0.381745 | 0.573632 |
| X | 2 | 2,000 | own | 0.078779 | 0.080589 | 0.001810 | 12.00 | 0.079924 | -0.270710 | 0.110281 | 0.380992 | 0.572275 |

Runs of 4,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `e.U` | tail part | empty part | samples | `e_pooled.U` | `e_as_addendum_1.U` | its tail part | its empty part | `marks_in_tail_without_class.U` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 4,000 | own | 0.043213 | 0.043278 | 0.000066 | 12.00 | 0.043225 | -0.182983 | 0.063022 | 0.246005 | 0.480196 |
| R | 1 | 4,000 | own | 0.035727 | 0.035857 | 0.000130 | 12.00 | 0.035766 | -0.145322 | 0.053507 | 0.198829 | 0.467458 |
| R | 2 | 4,000 | own | 0.030763 | 0.030916 | 0.000153 | 12.00 | 0.030828 | -0.157101 | 0.047950 | 0.205051 | 0.441958 |
| Z | 0 | 4,000 | own | 0.088689 | 0.090319 | 0.001630 | 12.00 | 0.089836 | -0.275016 | 0.101999 | 0.377014 | 0.557968 |
| Z | 1 | 4,000 | own | 0.096020 | 0.097320 | 0.001299 | 12.00 | 0.096842 | -0.287184 | 0.110382 | 0.397566 | 0.562024 |
| Z | 2 | 4,000 | own | 0.090773 | 0.092808 | 0.002035 | 12.00 | 0.092364 | -0.345633 | 0.106558 | 0.452191 | 0.538238 |
| X | 0 | 4,000 | own | 0.106986 | 0.107698 | 0.000713 | 12.00 | 0.107113 | -0.249245 | 0.137235 | 0.386479 | 0.614085 |
| X | 1 | 4,000 | own | 0.084801 | 0.085960 | 0.001159 | 12.00 | 0.085457 | -0.272574 | 0.117592 | 0.390166 | 0.573612 |
| X | 2 | 4,000 | own | 0.081502 | 0.082519 | 0.001018 | 12.00 | 0.082029 | -0.223625 | 0.111466 | 0.335091 | 0.574153 |

#### Annex 3.8 The score without a threshold (computed once)

`area_under_precision_recall.once`: the area under precision against recall of the lumen answer. It is the one score that the harness computed once: the second scorer did not compute it again (protocol, section 6). For arm N both threshold sets hold the same number; the set `own` is shown. The rules 1 to 3 have it under their key for `L.all`.

Runs of 2,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `area_under_precision_recall.once` |
|---|---|---|---|---|
| R | 0 | 2,000 | own | 0.7042 |
| R | 1 | 2,000 | own | 0.7137 |
| R | 2 | 2,000 | own | 0.7166 |
| H | 0 | 2,000 | own | 0.8360 |
| H | 1 | 2,000 | own | 0.8369 |
| H | 2 | 2,000 | own | 0.8376 |
| N | 0 | 2,000 | own | 0.7278 |
| N | 1 | 2,000 | own | 0.7173 |
| N | 2 | 2,000 | own | 0.7326 |
| Z | 0 | 2,000 | own | 0.6560 |
| Z | 1 | 2,000 | own | 0.6753 |
| Z | 2 | 2,000 | own | 0.6784 |
| X | 0 | 2,000 | own | 0.6532 |
| X | 1 | 2,000 | own | 0.6582 |
| X | 2 | 2,000 | own | 0.6486 |
| R0 | 0 | 2,000 | own | 0.6806 |
| R0 | 1 | 2,000 | own | 0.6752 |
| R0 | 2 | 2,000 | own | 0.6903 |

Runs of 4,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `area_under_precision_recall.once` |
|---|---|---|---|---|
| R | 0 | 4,000 | own | 0.7350 |
| R | 1 | 4,000 | own | 0.7211 |
| R | 2 | 4,000 | own | 0.7248 |
| H | 0 | 4,000 | own | 0.8438 |
| H | 1 | 4,000 | own | 0.8483 |
| H | 2 | 4,000 | own | 0.8482 |
| N | 0 | 4,000 | own | 0.7346 |
| N | 1 | 4,000 | own | 0.7313 |
| N | 2 | 4,000 | own | 0.7452 |
| Z | 0 | 4,000 | own | 0.6535 |
| Z | 1 | 4,000 | own | 0.6771 |
| Z | 2 | 4,000 | own | 0.6728 |
| X | 0 | 4,000 | own | 0.6610 |
| X | 1 | 4,000 | own | 0.6716 |
| X | 2 | 4,000 | own | 0.6535 |

The rules 1 to 3 (`scores.json` -> `rules` -> `main`). The guard 'trained out' gives these numbers no word.

| rule, with the numbers set for | `area_under_precision_recall.once` |
|---|---|
| `rule1_L.all` | 0.4921 |
| `rule2_L.all` | 0.4688 |
| `rule3_L.all` | 0.5195 |

#### Annex 3.9 N with both sets of thresholds, and R beside

The reading reads N with the thresholds of tube field 7006 (`own`). Beside it stands N with thresholds set on eye 6006 in the random family (protocol, 4.2). The differences R less N with either set stand in section C (row S4).

Runs of 2,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `L.all` | `L.wide` | `L.capillary` | `U.all` | `U.wide` | `U.capillary` | `P.lumen` | `P.large` | `P.capillary` | `area_under_precision_recall.once` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 2,000 | own | 0.6451 | 0.6952 | 0.6100 | 0.4027 | 0.3078 | 0.3984 | 0.8974 | 0.7991 | 0.8026 | 0.7042 |
| R | 1 | 2,000 | own | 0.6576 | 0.7275 | 0.6212 | 0.4375 | 0.3516 | 0.4394 | 0.9000 | 0.8143 | 0.8005 | 0.7137 |
| R | 2 | 2,000 | own | 0.6590 | 0.7141 | 0.6258 | 0.4318 | 0.3413 | 0.4290 | 0.9031 | 0.7867 | 0.8121 | 0.7166 |
| N | 0 | 2,000 | own | 0.6688 | 0.6809 | 0.6384 | 0.4056 | 0.2806 | 0.3988 | 0.9257 | 0.7910 | 0.8231 | 0.7278 |
| N | 0 | 2,000 | of eye 6006 | 0.6691 | 0.6882 | 0.6375 | 0.4121 | 0.2972 | 0.4025 | 0.9227 | 0.8016 | 0.8231 | 0.7278 |
| N | 1 | 2,000 | own | 0.6665 | 0.6982 | 0.6368 | 0.4277 | 0.3193 | 0.4257 | 0.9214 | 0.8053 | 0.8232 | 0.7173 |
| N | 1 | 2,000 | of eye 6006 | 0.6652 | 0.7036 | 0.6345 | 0.4300 | 0.3292 | 0.4263 | 0.9157 | 0.8053 | 0.8209 | 0.7173 |
| N | 2 | 2,000 | own | 0.6693 | 0.6967 | 0.6391 | 0.4028 | 0.2943 | 0.4027 | 0.9213 | 0.7859 | 0.8253 | 0.7326 |
| N | 2 | 2,000 | of eye 6006 | 0.6691 | 0.7135 | 0.6354 | 0.4062 | 0.3046 | 0.4045 | 0.9145 | 0.7981 | 0.8237 | 0.7326 |

Runs of 4,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `L.all` | `L.wide` | `L.capillary` | `U.all` | `U.wide` | `U.capillary` | `P.lumen` | `P.large` | `P.capillary` | `area_under_precision_recall.once` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 4,000 | own | 0.6701 | 0.7187 | 0.6377 | 0.4311 | 0.3341 | 0.4294 | 0.9088 | 0.7848 | 0.8133 | 0.7350 |
| R | 1 | 4,000 | own | 0.6567 | 0.7245 | 0.6207 | 0.4350 | 0.3520 | 0.4291 | 0.9003 | 0.7912 | 0.8064 | 0.7211 |
| R | 2 | 4,000 | own | 0.6675 | 0.7248 | 0.6347 | 0.4413 | 0.3684 | 0.4351 | 0.9065 | 0.7952 | 0.8156 | 0.7248 |
| N | 0 | 4,000 | own | 0.6735 | 0.6854 | 0.6450 | 0.4100 | 0.2929 | 0.4006 | 0.9259 | 0.7801 | 0.8228 | 0.7346 |
| N | 0 | 4,000 | of eye 6006 | 0.6731 | 0.6911 | 0.6438 | 0.4125 | 0.3006 | 0.4021 | 0.9223 | 0.7913 | 0.8228 | 0.7346 |
| N | 1 | 4,000 | own | 0.6740 | 0.6898 | 0.6447 | 0.4097 | 0.2900 | 0.4067 | 0.9269 | 0.7967 | 0.8244 | 0.7313 |
| N | 1 | 4,000 | of eye 6006 | 0.6747 | 0.6977 | 0.6442 | 0.4162 | 0.3082 | 0.4104 | 0.9241 | 0.8127 | 0.8244 | 0.7313 |
| N | 2 | 4,000 | own | 0.6804 | 0.7039 | 0.6501 | 0.4222 | 0.3178 | 0.4110 | 0.9199 | 0.7921 | 0.8254 | 0.7452 |
| N | 2 | 4,000 | of eye 6006 | 0.6797 | 0.7105 | 0.6483 | 0.4222 | 0.3178 | 0.4110 | 0.9179 | 0.7999 | 0.8254 | 0.7452 |

#### Annex 3.10 R0 beside R

R0 is R with no tail in half of its scans (addendum 1, A.12). It enters no row of stage S; its scores stand beside R's.

Runs of 2,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `L.all` | `L.wide` | `L.capillary` | `U.all` | `U.wide` | `U.capillary` | `K3` | `K2` | `K2.without_largest` | `P.lumen` | `P.large` | `P.capillary` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 2,000 | own | 0.6451 | 0.6952 | 0.6100 | 0.4027 | 0.3078 | 0.3984 | 0.5728 | 0.5867 | 0.6020 | 0.8974 | 0.7991 | 0.8026 |
| R | 1 | 2,000 | own | 0.6576 | 0.7275 | 0.6212 | 0.4375 | 0.3516 | 0.4394 | 0.7759 | 0.8112 | 0.8126 | 0.9000 | 0.8143 | 0.8005 |
| R | 2 | 2,000 | own | 0.6590 | 0.7141 | 0.6258 | 0.4318 | 0.3413 | 0.4290 | 0.6168 | 0.5942 | 0.6430 | 0.9031 | 0.7867 | 0.8121 |
| R0 | 0 | 2,000 | own | 0.6329 | 0.6868 | 0.5931 | 0.3843 | 0.2828 | 0.3755 | 0.5288 | 0.5508 | 0.5470 | 0.9067 | 0.8251 | 0.8036 |
| R0 | 1 | 2,000 | own | 0.6211 | 0.7095 | 0.5754 | 0.4010 | 0.3106 | 0.4001 | 0.4975 | 0.5136 | 0.5032 | 0.8806 | 0.8044 | 0.7837 |
| R0 | 2 | 2,000 | own | 0.6390 | 0.7121 | 0.5998 | 0.4149 | 0.3228 | 0.4133 | 0.7360 | 0.7903 | 0.8167 | 0.8910 | 0.7955 | 0.7983 |

Runs of 4,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `L.all` | `L.wide` | `L.capillary` | `U.all` | `U.wide` | `U.capillary` | `K3` | `K2` | `K2.without_largest` | `P.lumen` | `P.large` | `P.capillary` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 4,000 | own | 0.6701 | 0.7187 | 0.6377 | 0.4311 | 0.3341 | 0.4294 | 0.8472 | 0.8698 | 0.8796 | 0.9088 | 0.7848 | 0.8133 |
| R | 1 | 4,000 | own | 0.6567 | 0.7245 | 0.6207 | 0.4350 | 0.3520 | 0.4291 | 0.8583 | 0.8948 | 0.8974 | 0.9003 | 0.7912 | 0.8064 |
| R | 2 | 4,000 | own | 0.6675 | 0.7248 | 0.6347 | 0.4413 | 0.3684 | 0.4351 | 0.8238 | 0.8506 | 0.8605 | 0.9065 | 0.7952 | 0.8156 |

#### Annex 3.11 2D-P beside 2D-V

2D-V is tested on the largest value over the 16 samples of the held-family test volumes, 2D-P on the instrument's own pictures of the same twelve scans. The differences of R against either stand in section C (rows S4-K and S5).

Runs of 2,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `K2` | `K2.without_largest` | `P.lumen` | `P.large` | `P.capillary` |
|---|---|---|---|---|---|---|---|---|
| 2D-V | 0 | 2,000 | own | 0.5874 | 0.5401 | 0.9124 | 0.8756 | 0.8467 |
| 2D-V | 1 | 2,000 | own | 0.6131 | 0.6120 | 0.9126 | 0.8761 | 0.8464 |
| 2D-V | 2 | 2,000 | own | 0.5903 | 0.5848 | 0.9127 | 0.8786 | 0.8473 |
| 2D-P | 0 | 2,000 | own | 0.6008 | 0.5871 | 0.9433 | 0.8536 | 0.8797 |
| 2D-P | 1 | 2,000 | own | 0.6232 | 0.6153 | 0.9440 | 0.8535 | 0.8803 |
| 2D-P | 2 | 2,000 | own | 0.6168 | 0.5999 | 0.9435 | 0.8490 | 0.8794 |

Runs of 4,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `K2` | `K2.without_largest` | `P.lumen` | `P.large` | `P.capillary` |
|---|---|---|---|---|---|---|---|---|
| 2D-V | 0 | 4,000 | own | 0.5794 | 0.5767 | 0.9134 | 0.8784 | 0.8494 |
| 2D-V | 1 | 4,000 | own | 0.6736 | 0.6552 | 0.9130 | 0.8798 | 0.8470 |
| 2D-V | 2 | 4,000 | own | 0.6644 | 0.6613 | 0.9143 | 0.8784 | 0.8498 |

#### Annex 3.12 Read by no row: L with a tolerance, the tail label

`L.tolerant`: L with a tolerance of one voxel. `tail.dice`: the Dice of the tail label. The share of marks in voxels with tail and no class voxel stands in Annex 3.7.

Runs of 2,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `L.tolerant` | `tail.dice` |
|---|---|---|---|---|---|
| R | 0 | 2,000 | own | 0.9353 | 0.8604 |
| R | 1 | 2,000 | own | 0.9596 | 0.8727 |
| R | 2 | 2,000 | own | 0.9572 | 0.8723 |
| H | 0 | 2,000 | own | 0.9898 | 0.9269 |
| H | 1 | 2,000 | own | 0.9910 | 0.9241 |
| H | 2 | 2,000 | own | 0.9895 | 0.9272 |
| N | 0 | 2,000 | own | 0.9562 | 0.8707 |
| N | 0 | 2,000 | of eye 6006 | 0.9569 | 0.8707 |
| N | 1 | 2,000 | own | 0.9628 | 0.8721 |
| N | 1 | 2,000 | of eye 6006 | 0.9630 | 0.8721 |
| N | 2 | 2,000 | own | 0.9602 | 0.8709 |
| N | 2 | 2,000 | of eye 6006 | 0.9602 | 0.8709 |
| Z | 0 | 2,000 | own | 0.9529 | 0.8616 |
| Z | 1 | 2,000 | own | 0.9456 | 0.8549 |
| Z | 2 | 2,000 | own | 0.9480 | 0.8707 |
| X | 0 | 2,000 | own | 0.9438 | 0.8486 |
| X | 1 | 2,000 | own | 0.9557 | 0.8592 |
| X | 2 | 2,000 | own | 0.9555 | 0.8554 |
| R0 | 0 | 2,000 | own | 0.9562 | 0.8464 |
| R0 | 1 | 2,000 | own | 0.9406 | 0.8486 |
| R0 | 2 | 2,000 | own | 0.9590 | 0.8534 |

Runs of 4,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `L.tolerant` | `tail.dice` |
|---|---|---|---|---|---|
| R | 0 | 4,000 | own | 0.9599 | 0.8754 |
| R | 1 | 4,000 | own | 0.9502 | 0.8803 |
| R | 2 | 4,000 | own | 0.9532 | 0.8823 |
| H | 0 | 4,000 | own | 0.9902 | 0.9327 |
| H | 1 | 4,000 | own | 0.9901 | 0.9308 |
| H | 2 | 4,000 | own | 0.9914 | 0.9343 |
| N | 0 | 4,000 | own | 0.9606 | 0.8746 |
| N | 0 | 4,000 | of eye 6006 | 0.9614 | 0.8746 |
| N | 1 | 4,000 | own | 0.9618 | 0.8774 |
| N | 1 | 4,000 | of eye 6006 | 0.9626 | 0.8774 |
| N | 2 | 4,000 | own | 0.9547 | 0.8821 |
| N | 2 | 4,000 | of eye 6006 | 0.9553 | 0.8821 |
| Z | 0 | 4,000 | own | 0.9423 | 0.8566 |
| Z | 1 | 4,000 | own | 0.9533 | 0.8651 |
| Z | 2 | 4,000 | own | 0.9528 | 0.8562 |
| X | 0 | 4,000 | own | 0.9527 | 0.8463 |
| X | 1 | 4,000 | own | 0.9564 | 0.8641 |
| X | 2 | 4,000 | own | 0.9469 | 0.8637 |

#### Annex 3.13 The three numbers of R2 on the simulated test eyes

Made from the lumen marks at the L threshold, on the held-family volumes of eyes 6007 and 6008, with the 2D label 'large' in the place of the official label (protocol, 7.3; addendum 2, 1.5). The gates are the protocol's, for real volumes: (i) at most 0.293; (ii) at most 0.02; (iii) between 0.7 and 1.5. Of (ii) only the part that needs no 3D zone is made; `share_of_a_scans_read` is the share of A-scans that it read, and `places` the number of places of (iii) a volume.

Runs of 2,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | (i) share below the inner plexiform surface | (ii) share more than a sample below the outer plexiform | share of A-scans read | (iii) depth over width | places |
|---|---|---|---|---|---|---|---|---|
| R | 0 | 2,000 | own | 0.1621 | 0.000076 | 0.2469 | 0.9483 | 490.2 |
| R | 1 | 2,000 | own | 0.2121 | 0.000000 | 0.2469 | 0.9151 | 489.9 |
| R | 2 | 2,000 | own | 0.2075 | 0.000009 | 0.2469 | 0.9077 | 498.7 |
| H | 0 | 2,000 | own | 0.2024 | 0.000010 | 0.2469 | 0.9818 | 501.3 |
| H | 1 | 2,000 | own | 0.1947 | 0.000032 | 0.2469 | 0.9798 | 496.3 |
| H | 2 | 2,000 | own | 0.1972 | 0.000203 | 0.2469 | 0.9937 | 500.2 |
| N | 0 | 2,000 | own | 0.2757 | 0.000634 | 0.2469 | 1.0271 | 507.8 |
| N | 1 | 2,000 | own | 0.2842 | 0.000976 | 0.2469 | 0.9142 | 500.4 |
| N | 2 | 2,000 | own | 0.2553 | 0.000539 | 0.2469 | 1.0671 | 507.9 |
| Z | 0 | 2,000 | own | 0.2414 | 0.001810 | 0.2469 | 1.0422 | 507.2 |
| Z | 1 | 2,000 | own | 0.2336 | 0.000420 | 0.2469 | 0.9772 | 503.2 |
| Z | 2 | 2,000 | own | 0.2612 | 0.000715 | 0.2469 | 1.0579 | 506.7 |
| X | 0 | 2,000 | own | 0.2630 | 0.000133 | 0.2469 | 0.8372 | 511.9 |
| X | 1 | 2,000 | own | 0.2803 | 0.000053 | 0.2469 | 0.8302 | 499.7 |
| X | 2 | 2,000 | own | 0.2638 | 0.000199 | 0.2469 | 0.7052 | 509.0 |
| R0 | 0 | 2,000 | own | 0.2565 | 0.000067 | 0.2469 | 0.9221 | 500.4 |
| R0 | 1 | 2,000 | own | 0.1749 | 0.000000 | 0.2469 | 0.8825 | 496.4 |
| R0 | 2 | 2,000 | own | 0.2050 | 0.000054 | 0.2469 | 0.8422 | 473.4 |

Runs of 4,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | (i) share below the inner plexiform surface | (ii) share more than a sample below the outer plexiform | share of A-scans read | (iii) depth over width | places |
|---|---|---|---|---|---|---|---|---|
| R | 0 | 4,000 | own | 0.1905 | 0.000000 | 0.2469 | 0.9366 | 487.7 |
| R | 1 | 4,000 | own | 0.2145 | 0.000008 | 0.2469 | 0.9094 | 481.7 |
| R | 2 | 4,000 | own | 0.2065 | 0.000032 | 0.2469 | 0.9503 | 494.7 |
| H | 0 | 4,000 | own | 0.1993 | 0.000009 | 0.2469 | 1.0161 | 493.8 |
| H | 1 | 4,000 | own | 0.1924 | 0.000018 | 0.2469 | 0.9868 | 492.7 |
| H | 2 | 4,000 | own | 0.1874 | 0.000096 | 0.2469 | 0.9878 | 492.9 |
| N | 0 | 4,000 | own | 0.3029 | 0.000935 | 0.2469 | 0.9620 | 495.3 |
| N | 1 | 4,000 | own | 0.3220 | 0.000737 | 0.2469 | 1.0268 | 511.2 |
| N | 2 | 4,000 | own | 0.2542 | 0.000773 | 0.2469 | 0.9738 | 499.2 |
| Z | 0 | 4,000 | own | 0.2306 | 0.000286 | 0.2469 | 0.9582 | 510.4 |
| Z | 1 | 4,000 | own | 0.2282 | 0.000246 | 0.2469 | 0.9723 | 512.4 |
| Z | 2 | 4,000 | own | 0.2248 | 0.000848 | 0.2469 | 1.0434 | 507.9 |
| X | 0 | 4,000 | own | 0.2449 | 0.000013 | 0.2469 | 0.8995 | 500.4 |
| X | 1 | 4,000 | own | 0.2785 | 0.000102 | 0.2469 | 0.8891 | 512.6 |
| X | 2 | 4,000 | own | 0.2716 | 0.000062 | 0.2469 | 0.7151 | 492.0 |

The rules 1 and 4 with the numbers set for `L.all`. The guard 'trained out' gives these numbers no word.

| rule | (i) share below the inner plexiform surface | (ii) share more than a sample below the outer plexiform | share of A-scans read | (iii) depth over width | places |
|---|---|---|---|---|---|
| `rule1_L.all` | 0.3096 | 0.000456 | 0.2469 | 2.9655 | 519.5 |
| `rule4_L.all` | 0.0675 | 0.002215 | 0.2469 | 1.0333 | 519.5 |

#### Annex 3.14 Every score for eye 6007 and for eye 6008 apart (read by no row)

Key `per_eye`: the mean over the six main test volumes of each eye.

Runs of 2,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | eye | `L.all` | `L.wide` | `L.capillary` | `U.all` | `U.wide` | `U.capillary` | `K3` | `K3.without_largest` | `K2` | `K2.without_largest` | `Kv` | `P.lumen` | `P.large` | `P.capillary` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 2,000 | own | 6007 | 0.6480 | 0.6971 | 0.6164 | 0.4168 | 0.3083 | 0.4204 | 0.5830 | 0.6174 | 0.5882 | 0.6021 | 0.8646 | 0.8896 | 0.7890 | 0.7997 |
| R | 0 | 2,000 | own | 6008 | 0.6423 | 0.6933 | 0.6036 | 0.3885 | 0.3073 | 0.3764 | 0.5626 | 0.5793 | 0.5852 | 0.6018 | 0.7083 | 0.9053 | 0.8092 | 0.8055 |
| R | 1 | 2,000 | own | 6007 | 0.6652 | 0.7366 | 0.6314 | 0.4598 | 0.3629 | 0.4704 | 0.7617 | 0.7522 | 0.7976 | 0.7934 | 0.9653 | 0.8953 | 0.8161 | 0.7970 |
| R | 1 | 2,000 | own | 6008 | 0.6501 | 0.7183 | 0.6109 | 0.4152 | 0.3404 | 0.4084 | 0.7901 | 0.7981 | 0.8248 | 0.8318 | 1.0000 | 0.9048 | 0.8125 | 0.8041 |
| R | 2 | 2,000 | own | 6007 | 0.6651 | 0.7187 | 0.6351 | 0.4507 | 0.3441 | 0.4571 | 0.5786 | 0.6160 | 0.5699 | 0.6288 | 0.8056 | 0.8994 | 0.7783 | 0.8106 |
| R | 2 | 2,000 | own | 6008 | 0.6530 | 0.7096 | 0.6165 | 0.4128 | 0.3384 | 0.4008 | 0.6549 | 0.6717 | 0.6185 | 0.6571 | 0.9062 | 0.9067 | 0.7951 | 0.8136 |
| H | 0 | 2,000 | own | 6007 | 0.7450 | 0.7678 | 0.7319 | 0.6118 | 0.4853 | 0.6444 | 0.7821 | 0.8026 | 0.8197 | 0.8232 | 1.0000 | 0.9241 | 0.7708 | 0.8470 |
| H | 0 | 2,000 | own | 6008 | 0.7781 | 0.8072 | 0.7654 | 0.6398 | 0.5561 | 0.6649 | 0.8625 | 0.8760 | 0.8872 | 0.8979 | 1.0000 | 0.9308 | 0.7851 | 0.8524 |
| H | 1 | 2,000 | own | 6007 | 0.7481 | 0.7733 | 0.7352 | 0.6092 | 0.4853 | 0.6474 | 0.6820 | 0.6951 | 0.7320 | 0.7580 | 0.9861 | 0.9230 | 0.7704 | 0.8447 |
| H | 1 | 2,000 | own | 6008 | 0.7721 | 0.8038 | 0.7586 | 0.6263 | 0.5349 | 0.6565 | 0.6534 | 0.6823 | 0.7384 | 0.7679 | 0.9583 | 0.9284 | 0.7895 | 0.8485 |
| H | 2 | 2,000 | own | 6007 | 0.7470 | 0.7761 | 0.7321 | 0.6149 | 0.4929 | 0.6489 | 0.8272 | 0.8446 | 0.8554 | 0.8677 | 1.0000 | 0.9231 | 0.7951 | 0.8445 |
| H | 2 | 2,000 | own | 6008 | 0.7742 | 0.8066 | 0.7603 | 0.6312 | 0.5432 | 0.6613 | 0.8675 | 0.8947 | 0.8909 | 0.9119 | 1.0000 | 0.9293 | 0.8106 | 0.8493 |
| N | 0 | 2,000 | own | 6007 | 0.6827 | 0.6958 | 0.6572 | 0.4370 | 0.2985 | 0.4416 | 0.5829 | 0.5784 | 0.6026 | 0.5850 | 0.8021 | 0.9228 | 0.7804 | 0.8268 |
| N | 0 | 2,000 | own | 6008 | 0.6549 | 0.6660 | 0.6195 | 0.3742 | 0.2627 | 0.3560 | 0.6087 | 0.6248 | 0.6283 | 0.6259 | 0.8833 | 0.9285 | 0.8016 | 0.8195 |
| N | 0 | 2,000 | of eye 6006 | 6007 | 0.6829 | 0.7029 | 0.6563 | 0.4430 | 0.3166 | 0.4443 | 0.5829 | 0.5784 | 0.6026 | 0.5850 | 0.8021 | 0.9205 | 0.7926 | 0.8268 |
| N | 0 | 2,000 | of eye 6006 | 6008 | 0.6554 | 0.6734 | 0.6188 | 0.3813 | 0.2777 | 0.3607 | 0.6087 | 0.6248 | 0.6283 | 0.6259 | 0.8833 | 0.9248 | 0.8106 | 0.8195 |
| N | 1 | 2,000 | own | 6007 | 0.6784 | 0.7098 | 0.6527 | 0.4584 | 0.3378 | 0.4675 | 0.5866 | 0.5942 | 0.6287 | 0.6389 | 0.7812 | 0.9164 | 0.8000 | 0.8230 |
| N | 1 | 2,000 | own | 6008 | 0.6546 | 0.6866 | 0.6210 | 0.3970 | 0.3009 | 0.3839 | 0.5488 | 0.5631 | 0.6239 | 0.6341 | 0.7083 | 0.9264 | 0.8105 | 0.8233 |
| N | 1 | 2,000 | of eye 6006 | 6007 | 0.6770 | 0.7150 | 0.6501 | 0.4608 | 0.3486 | 0.4681 | 0.5866 | 0.5942 | 0.6287 | 0.6389 | 0.7812 | 0.9118 | 0.8000 | 0.8198 |
| N | 1 | 2,000 | of eye 6006 | 6008 | 0.6535 | 0.6921 | 0.6188 | 0.3992 | 0.3098 | 0.3845 | 0.5488 | 0.5631 | 0.6239 | 0.6341 | 0.7083 | 0.9196 | 0.8105 | 0.8220 |
| N | 2 | 2,000 | own | 6007 | 0.6795 | 0.7077 | 0.6534 | 0.4327 | 0.3093 | 0.4456 | 0.5694 | 0.5944 | 0.5059 | 0.5721 | 0.8889 | 0.9168 | 0.7752 | 0.8235 |
| N | 2 | 2,000 | own | 6008 | 0.6590 | 0.6857 | 0.6247 | 0.3729 | 0.2794 | 0.3598 | 0.5773 | 0.5880 | 0.4729 | 0.5007 | 0.9583 | 0.9259 | 0.7967 | 0.8272 |
| N | 2 | 2,000 | of eye 6006 | 6007 | 0.6791 | 0.7244 | 0.6494 | 0.4358 | 0.3197 | 0.4469 | 0.5694 | 0.5944 | 0.5059 | 0.5721 | 0.8889 | 0.9107 | 0.7899 | 0.8210 |
| N | 2 | 2,000 | of eye 6006 | 6008 | 0.6590 | 0.7026 | 0.6214 | 0.3767 | 0.2895 | 0.3620 | 0.5773 | 0.5880 | 0.4729 | 0.5007 | 0.9583 | 0.9184 | 0.8062 | 0.8264 |
| Z | 0 | 2,000 | own | 6007 | 0.6170 | 0.6418 | 0.5855 | 0.3528 | 0.2136 | 0.3620 | 0.7331 | 0.7474 | 0.7791 | 0.7746 | 0.9375 | 0.9115 | 0.7361 | 0.8118 |
| Z | 0 | 2,000 | own | 6008 | 0.6330 | 0.6448 | 0.6012 | 0.3310 | 0.2091 | 0.3289 | 0.7783 | 0.7896 | 0.8404 | 0.8462 | 0.9917 | 0.9219 | 0.7495 | 0.8179 |
| Z | 1 | 2,000 | own | 6007 | 0.6182 | 0.6692 | 0.5845 | 0.3565 | 0.2231 | 0.3654 | 0.5505 | 0.5354 | 0.6016 | 0.5864 | 0.5521 | 0.8916 | 0.7746 | 0.7869 |
| Z | 1 | 2,000 | own | 6008 | 0.6425 | 0.6765 | 0.6092 | 0.3459 | 0.2254 | 0.3445 | 0.5516 | 0.5445 | 0.6643 | 0.6629 | 0.5833 | 0.9077 | 0.7856 | 0.7977 |
| Z | 2 | 2,000 | own | 6007 | 0.6161 | 0.6508 | 0.5817 | 0.3531 | 0.2083 | 0.3655 | 0.6951 | 0.7034 | 0.7411 | 0.7518 | 0.9375 | 0.8941 | 0.7444 | 0.7865 |
| Z | 2 | 2,000 | own | 6008 | 0.6365 | 0.6556 | 0.6034 | 0.3404 | 0.2111 | 0.3426 | 0.7112 | 0.7277 | 0.7928 | 0.8029 | 1.0000 | 0.9044 | 0.7675 | 0.7987 |
| X | 0 | 2,000 | own | 6007 | 0.6282 | 0.6190 | 0.6065 | 0.3638 | 0.2166 | 0.3695 | 0.6357 | 0.6715 | 0.7142 | 0.7041 | 0.6944 | 0.9170 | 0.7432 | 0.8115 |
| X | 0 | 2,000 | own | 6008 | 0.5993 | 0.5933 | 0.5695 | 0.3178 | 0.2056 | 0.3036 | 0.6752 | 0.6688 | 0.7856 | 0.7651 | 0.8542 | 0.9282 | 0.7642 | 0.8122 |
| X | 1 | 2,000 | own | 6007 | 0.6301 | 0.6499 | 0.6078 | 0.3804 | 0.2397 | 0.3979 | 0.6764 | 0.7035 | 0.7714 | 0.7646 | 0.8750 | 0.9134 | 0.7596 | 0.8123 |
| X | 1 | 2,000 | own | 6008 | 0.6047 | 0.6151 | 0.5796 | 0.3399 | 0.2315 | 0.3373 | 0.7041 | 0.7006 | 0.8212 | 0.8238 | 0.8958 | 0.9244 | 0.7665 | 0.8169 |
| X | 2 | 2,000 | own | 6007 | 0.6219 | 0.6327 | 0.6017 | 0.3813 | 0.2358 | 0.4001 | 0.6963 | 0.7215 | 0.7788 | 0.7827 | 0.9167 | 0.9141 | 0.7320 | 0.8164 |
| X | 2 | 2,000 | own | 6008 | 0.5981 | 0.6105 | 0.5717 | 0.3335 | 0.2284 | 0.3301 | 0.7365 | 0.7309 | 0.8321 | 0.8299 | 0.9375 | 0.9264 | 0.7556 | 0.8193 |
| R0 | 0 | 2,000 | own | 6007 | 0.6530 | 0.7032 | 0.6188 | 0.4116 | 0.2955 | 0.4104 | 0.5167 | 0.5022 | 0.5317 | 0.5162 | 0.5000 | 0.9090 | 0.8203 | 0.8111 |
| R0 | 0 | 2,000 | own | 6008 | 0.6129 | 0.6703 | 0.5674 | 0.3571 | 0.2702 | 0.3406 | 0.5408 | 0.5472 | 0.5699 | 0.5778 | 0.5083 | 0.9044 | 0.8299 | 0.7962 |
| R0 | 1 | 2,000 | own | 6007 | 0.6301 | 0.7138 | 0.5900 | 0.4153 | 0.3117 | 0.4222 | 0.4815 | 0.4429 | 0.4681 | 0.4416 | 0.5000 | 0.8777 | 0.7936 | 0.7848 |
| R0 | 1 | 2,000 | own | 6008 | 0.6120 | 0.7053 | 0.5609 | 0.3868 | 0.3095 | 0.3780 | 0.5134 | 0.5160 | 0.5592 | 0.5648 | 0.5000 | 0.8835 | 0.8152 | 0.7827 |
| R0 | 2 | 2,000 | own | 6007 | 0.6465 | 0.7196 | 0.6100 | 0.4322 | 0.3241 | 0.4393 | 0.7034 | 0.7386 | 0.7618 | 0.7919 | 0.9375 | 0.8882 | 0.7877 | 0.7981 |
| R0 | 2 | 2,000 | own | 6008 | 0.6316 | 0.7046 | 0.5896 | 0.3975 | 0.3214 | 0.3872 | 0.7686 | 0.7894 | 0.8188 | 0.8414 | 1.0000 | 0.8938 | 0.8033 | 0.7986 |
| 2D-V | 0 | 2,000 | own | 6007 | - | - | - | - | - | - | - | - | 0.5803 | 0.5151 | - | 0.9082 | 0.8708 | 0.8428 |
| 2D-V | 0 | 2,000 | own | 6008 | - | - | - | - | - | - | - | - | 0.5946 | 0.5651 | - | 0.9166 | 0.8805 | 0.8506 |
| 2D-V | 1 | 2,000 | own | 6007 | - | - | - | - | - | - | - | - | 0.6236 | 0.6331 | - | 0.9085 | 0.8700 | 0.8426 |
| 2D-V | 1 | 2,000 | own | 6008 | - | - | - | - | - | - | - | - | 0.6026 | 0.5910 | - | 0.9167 | 0.8821 | 0.8501 |
| 2D-V | 2 | 2,000 | own | 6007 | - | - | - | - | - | - | - | - | 0.6152 | 0.6285 | - | 0.9085 | 0.8725 | 0.8433 |
| 2D-V | 2 | 2,000 | own | 6008 | - | - | - | - | - | - | - | - | 0.5653 | 0.5411 | - | 0.9170 | 0.8847 | 0.8512 |
| 2D-P | 0 | 2,000 | own | 6007 | - | - | - | - | - | - | - | - | 0.5954 | 0.5848 | - | 0.9431 | 0.8410 | 0.8793 |
| 2D-P | 0 | 2,000 | own | 6008 | - | - | - | - | - | - | - | - | 0.6062 | 0.5893 | - | 0.9435 | 0.8662 | 0.8800 |
| 2D-P | 1 | 2,000 | own | 6007 | - | - | - | - | - | - | - | - | 0.6373 | 0.6377 | - | 0.9438 | 0.8406 | 0.8800 |
| 2D-P | 1 | 2,000 | own | 6008 | - | - | - | - | - | - | - | - | 0.6090 | 0.5930 | - | 0.9441 | 0.8664 | 0.8805 |
| 2D-P | 2 | 2,000 | own | 6007 | - | - | - | - | - | - | - | - | 0.6284 | 0.6137 | - | 0.9432 | 0.8370 | 0.8791 |
| 2D-P | 2 | 2,000 | own | 6008 | - | - | - | - | - | - | - | - | 0.6052 | 0.5861 | - | 0.9437 | 0.8610 | 0.8796 |

Runs of 4,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | eye | `L.all` | `L.wide` | `L.capillary` | `U.all` | `U.wide` | `U.capillary` | `K3` | `K3.without_largest` | `K2` | `K2.without_largest` | `Kv` | `P.lumen` | `P.large` | `P.capillary` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 4,000 | own | 6007 | 0.6808 | 0.7236 | 0.6535 | 0.4562 | 0.3381 | 0.4641 | 0.8184 | 0.8499 | 0.8487 | 0.8707 | 1.0000 | 0.9075 | 0.7767 | 0.8171 |
| R | 0 | 4,000 | own | 6008 | 0.6595 | 0.7138 | 0.6218 | 0.4060 | 0.3301 | 0.3947 | 0.8760 | 0.8730 | 0.8910 | 0.8886 | 1.0000 | 0.9101 | 0.7929 | 0.8095 |
| R | 1 | 4,000 | own | 6007 | 0.6629 | 0.7315 | 0.6304 | 0.4551 | 0.3576 | 0.4589 | 0.8385 | 0.8521 | 0.8711 | 0.8752 | 1.0000 | 0.8928 | 0.7868 | 0.8042 |
| R | 1 | 4,000 | own | 6008 | 0.6505 | 0.7176 | 0.6110 | 0.4148 | 0.3464 | 0.3994 | 0.8782 | 0.8794 | 0.9185 | 0.9196 | 1.0000 | 0.9079 | 0.7955 | 0.8085 |
| R | 2 | 4,000 | own | 6007 | 0.6709 | 0.7260 | 0.6414 | 0.4564 | 0.3641 | 0.4607 | 0.7912 | 0.8336 | 0.8229 | 0.8547 | 1.0000 | 0.9011 | 0.7907 | 0.8129 |
| R | 2 | 4,000 | own | 6008 | 0.6641 | 0.7235 | 0.6281 | 0.4261 | 0.3727 | 0.4095 | 0.8563 | 0.8448 | 0.8784 | 0.8663 | 1.0000 | 0.9118 | 0.7997 | 0.8184 |
| H | 0 | 4,000 | own | 6007 | 0.7516 | 0.7799 | 0.7380 | 0.6241 | 0.4865 | 0.6628 | 0.8562 | 0.8676 | 0.8876 | 0.8919 | 1.0000 | 0.9261 | 0.7752 | 0.8502 |
| H | 0 | 4,000 | own | 6008 | 0.7844 | 0.8164 | 0.7708 | 0.6488 | 0.5505 | 0.6785 | 0.9328 | 0.9432 | 0.9456 | 0.9567 | 1.0000 | 0.9325 | 0.7913 | 0.8525 |
| H | 1 | 4,000 | own | 6007 | 0.7535 | 0.7829 | 0.7400 | 0.6313 | 0.5103 | 0.6679 | 0.8877 | 0.8856 | 0.9207 | 0.9171 | 1.0000 | 0.9236 | 0.7644 | 0.8461 |
| H | 1 | 4,000 | own | 6008 | 0.7849 | 0.8163 | 0.7722 | 0.6600 | 0.5782 | 0.6862 | 0.8965 | 0.9173 | 0.9239 | 0.9389 | 1.0000 | 0.9327 | 0.7772 | 0.8540 |
| H | 2 | 4,000 | own | 6007 | 0.7555 | 0.7915 | 0.7399 | 0.6277 | 0.5172 | 0.6594 | 0.8676 | 0.8854 | 0.9070 | 0.9068 | 1.0000 | 0.9261 | 0.7808 | 0.8520 |
| H | 2 | 4,000 | own | 6008 | 0.7830 | 0.8211 | 0.7679 | 0.6447 | 0.5722 | 0.6690 | 0.9386 | 0.9517 | 0.9464 | 0.9603 | 1.0000 | 0.9307 | 0.7977 | 0.8528 |
| N | 0 | 4,000 | own | 6007 | 0.6882 | 0.6999 | 0.6644 | 0.4394 | 0.3088 | 0.4400 | 0.4491 | 0.4100 | 0.4744 | 0.4468 | 0.5000 | 0.9244 | 0.7693 | 0.8262 |
| N | 0 | 4,000 | own | 6008 | 0.6587 | 0.6708 | 0.6257 | 0.3805 | 0.2770 | 0.3612 | 0.4617 | 0.4590 | 0.5210 | 0.5163 | 0.5000 | 0.9273 | 0.7910 | 0.8193 |
| N | 0 | 4,000 | of eye 6006 | 6007 | 0.6879 | 0.7058 | 0.6631 | 0.4417 | 0.3168 | 0.4409 | 0.4491 | 0.4100 | 0.4744 | 0.4468 | 0.5000 | 0.9214 | 0.7830 | 0.8262 |
| N | 0 | 4,000 | of eye 6006 | 6008 | 0.6583 | 0.6765 | 0.6245 | 0.3834 | 0.2844 | 0.3632 | 0.4617 | 0.4590 | 0.5210 | 0.5163 | 0.5000 | 0.9231 | 0.7996 | 0.8193 |
| N | 1 | 4,000 | own | 6007 | 0.6897 | 0.7071 | 0.6651 | 0.4428 | 0.3095 | 0.4526 | 0.7232 | 0.7500 | 0.7457 | 0.7788 | 0.8542 | 0.9236 | 0.7869 | 0.8242 |
| N | 1 | 4,000 | own | 6008 | 0.6583 | 0.6724 | 0.6242 | 0.3765 | 0.2705 | 0.3608 | 0.7452 | 0.8101 | 0.7623 | 0.8162 | 0.9271 | 0.9302 | 0.8065 | 0.8246 |
| N | 1 | 4,000 | of eye 6006 | 6007 | 0.6904 | 0.7153 | 0.6644 | 0.4495 | 0.3297 | 0.4558 | 0.7232 | 0.7500 | 0.7457 | 0.7788 | 0.8542 | 0.9213 | 0.8060 | 0.8242 |
| N | 1 | 4,000 | of eye 6006 | 6008 | 0.6590 | 0.6801 | 0.6239 | 0.3829 | 0.2868 | 0.3650 | 0.7452 | 0.8101 | 0.7623 | 0.8162 | 0.9271 | 0.9269 | 0.8193 | 0.8246 |
| N | 2 | 4,000 | own | 6007 | 0.6867 | 0.7126 | 0.6596 | 0.4488 | 0.3320 | 0.4484 | 0.7203 | 0.7415 | 0.7435 | 0.7732 | 0.8750 | 0.9143 | 0.7850 | 0.8235 |
| N | 2 | 4,000 | own | 6008 | 0.6742 | 0.6951 | 0.6406 | 0.3957 | 0.3035 | 0.3737 | 0.7372 | 0.7802 | 0.7466 | 0.7858 | 0.8750 | 0.9255 | 0.7992 | 0.8272 |
| N | 2 | 4,000 | of eye 6006 | 6007 | 0.6857 | 0.7189 | 0.6574 | 0.4488 | 0.3320 | 0.4484 | 0.7203 | 0.7415 | 0.7435 | 0.7732 | 0.8750 | 0.9124 | 0.7942 | 0.8235 |
| N | 2 | 4,000 | of eye 6006 | 6008 | 0.6738 | 0.7021 | 0.6391 | 0.3957 | 0.3035 | 0.3737 | 0.7372 | 0.7802 | 0.7466 | 0.7858 | 0.8750 | 0.9234 | 0.8055 | 0.8272 |
| Z | 0 | 4,000 | own | 6007 | 0.5973 | 0.6495 | 0.5610 | 0.3641 | 0.2258 | 0.3738 | 0.8329 | 0.8555 | 0.8629 | 0.8798 | 1.0000 | 0.8948 | 0.7853 | 0.7925 |
| Z | 0 | 4,000 | own | 6008 | 0.6250 | 0.6535 | 0.5904 | 0.3520 | 0.2272 | 0.3477 | 0.8669 | 0.8976 | 0.8879 | 0.9174 | 1.0000 | 0.9084 | 0.7926 | 0.8004 |
| Z | 1 | 4,000 | own | 6007 | 0.6193 | 0.6500 | 0.5896 | 0.3718 | 0.2256 | 0.3821 | 0.7336 | 0.7850 | 0.7776 | 0.8199 | 0.8611 | 0.9078 | 0.7749 | 0.8032 |
| Z | 1 | 4,000 | own | 6008 | 0.6381 | 0.6514 | 0.6081 | 0.3554 | 0.2261 | 0.3537 | 0.7550 | 0.7929 | 0.7963 | 0.8340 | 0.8854 | 0.9173 | 0.7956 | 0.8122 |
| Z | 2 | 4,000 | own | 6007 | 0.6087 | 0.6448 | 0.5762 | 0.3643 | 0.2135 | 0.3845 | 0.8819 | 0.8907 | 0.8836 | 0.8888 | 1.0000 | 0.8987 | 0.7869 | 0.7959 |
| Z | 2 | 4,000 | own | 6008 | 0.6311 | 0.6637 | 0.5951 | 0.3604 | 0.2256 | 0.3675 | 0.9142 | 0.9179 | 0.9140 | 0.9154 | 1.0000 | 0.9001 | 0.8019 | 0.7936 |
| X | 0 | 4,000 | own | 6007 | 0.6303 | 0.6468 | 0.6048 | 0.3626 | 0.2149 | 0.3760 | 0.6268 | 0.6242 | 0.6405 | 0.6269 | 0.5729 | 0.9193 | 0.7457 | 0.8127 |
| X | 0 | 4,000 | own | 6008 | 0.5981 | 0.6189 | 0.5654 | 0.3200 | 0.2076 | 0.3150 | 0.5845 | 0.5881 | 0.6127 | 0.6176 | 0.6917 | 0.9258 | 0.7657 | 0.8097 |
| X | 1 | 4,000 | own | 6007 | 0.6392 | 0.6618 | 0.6137 | 0.3881 | 0.2411 | 0.4074 | 0.6684 | 0.7197 | 0.6983 | 0.7259 | 0.8472 | 0.9174 | 0.7425 | 0.8083 |
| X | 1 | 4,000 | own | 6008 | 0.6074 | 0.6317 | 0.5750 | 0.3428 | 0.2349 | 0.3392 | 0.6325 | 0.6503 | 0.6767 | 0.6930 | 0.8188 | 0.9280 | 0.7658 | 0.8139 |
| X | 2 | 4,000 | own | 6007 | 0.6227 | 0.6228 | 0.6056 | 0.4001 | 0.2530 | 0.4142 | 0.6664 | 0.7447 | 0.7275 | 0.7707 | 0.7812 | 0.9112 | 0.6824 | 0.8173 |
| X | 2 | 4,000 | own | 6008 | 0.6028 | 0.5955 | 0.5813 | 0.3603 | 0.2457 | 0.3543 | 0.7031 | 0.6931 | 0.7520 | 0.7434 | 0.8333 | 0.9290 | 0.7122 | 0.8244 |
| 2D-V | 0 | 4,000 | own | 6007 | - | - | - | - | - | - | - | - | 0.5906 | 0.5879 | - | 0.9093 | 0.8715 | 0.8450 |
| 2D-V | 0 | 4,000 | own | 6008 | - | - | - | - | - | - | - | - | 0.5682 | 0.5655 | - | 0.9175 | 0.8854 | 0.8538 |
| 2D-V | 1 | 4,000 | own | 6007 | - | - | - | - | - | - | - | - | 0.6750 | 0.6669 | - | 0.9091 | 0.8692 | 0.8429 |
| 2D-V | 1 | 4,000 | own | 6008 | - | - | - | - | - | - | - | - | 0.6722 | 0.6434 | - | 0.9170 | 0.8903 | 0.8511 |
| 2D-V | 2 | 4,000 | own | 6007 | - | - | - | - | - | - | - | - | 0.6882 | 0.6847 | - | 0.9100 | 0.8728 | 0.8456 |
| 2D-V | 2 | 4,000 | own | 6008 | - | - | - | - | - | - | - | - | 0.6405 | 0.6379 | - | 0.9185 | 0.8841 | 0.8539 |

#### Annex 3.15 Every arm on the test volumes of its own family (read by no row)

Key `own_family`: the mean over the four test volumes of the family that the arm was taught on (eyes 6007 and 6008, scans 0 and 1). No own-family part (the key is empty) for: 2D-P, H.

Runs of 2,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `L.all` | `L.wide` | `L.capillary` | `U.all` | `U.wide` | `U.capillary` | `K3` | `K3.without_largest` | `K2` | `K2.without_largest` | `Kv` | `P.lumen` | `P.large` | `P.capillary` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 2,000 | own | 0.7576 | 0.7515 | 0.7591 | 0.5759 | 0.3812 | 0.6706 | 0.6124 | 0.6421 | 0.5858 | 0.6015 | 0.9563 | 0.9387 | 0.7859 | 0.8705 |
| R | 1 | 2,000 | own | 0.7637 | 0.7670 | 0.7621 | 0.5903 | 0.4015 | 0.6794 | 0.8194 | 0.8164 | 0.8634 | 0.8622 | 0.9844 | 0.9426 | 0.7978 | 0.8661 |
| R | 2 | 2,000 | own | 0.7589 | 0.7574 | 0.7590 | 0.5813 | 0.3936 | 0.6699 | 0.6550 | 0.6774 | 0.6862 | 0.7186 | 0.9688 | 0.9408 | 0.7845 | 0.8733 |
| N | 0 | 2,000 | own | 0.7508 | 0.7410 | 0.7527 | 0.5634 | 0.3678 | 0.6618 | 0.5607 | 0.5489 | 0.5417 | 0.5187 | 0.6250 | 0.9493 | 0.7977 | 0.8799 |
| N | 0 | 2,000 | of eye 6006 | 0.7523 | 0.7476 | 0.7526 | 0.5677 | 0.3885 | 0.6552 | 0.5607 | 0.5489 | 0.5417 | 0.5187 | 0.6250 | 0.9486 | 0.8024 | 0.8799 |
| N | 1 | 2,000 | own | 0.7500 | 0.7442 | 0.7506 | 0.5640 | 0.3690 | 0.6623 | 0.6161 | 0.6309 | 0.6068 | 0.6120 | 0.9531 | 0.9467 | 0.8093 | 0.8762 |
| N | 1 | 2,000 | of eye 6006 | 0.7509 | 0.7507 | 0.7498 | 0.5664 | 0.3783 | 0.6602 | 0.6161 | 0.6309 | 0.6068 | 0.6120 | 0.9531 | 0.9450 | 0.8093 | 0.8763 |
| N | 2 | 2,000 | own | 0.7461 | 0.7304 | 0.7504 | 0.5459 | 0.3475 | 0.6549 | 0.6068 | 0.6299 | 0.5699 | 0.6090 | 0.9406 | 0.9472 | 0.7880 | 0.8818 |
| N | 2 | 2,000 | of eye 6006 | 0.7481 | 0.7435 | 0.7487 | 0.5462 | 0.3562 | 0.6494 | 0.6068 | 0.6299 | 0.5699 | 0.6090 | 0.9406 | 0.9460 | 0.7984 | 0.8814 |
| Z | 0 | 2,000 | own | 0.7872 | 0.8044 | 0.7805 | 0.4847 | 0.4512 | 0.4985 | 0.8100 | 0.8309 | 0.8660 | 0.8781 | 1.0000 | 0.9525 | 0.7524 | 0.8923 |
| Z | 1 | 2,000 | own | 0.7645 | 0.7920 | 0.7541 | 0.4530 | 0.3975 | 0.4800 | 0.6199 | 0.6178 | 0.6515 | 0.6409 | 0.7469 | 0.9441 | 0.7792 | 0.8828 |
| Z | 2 | 2,000 | own | 0.7783 | 0.7971 | 0.7709 | 0.4696 | 0.4222 | 0.4912 | 0.7451 | 0.7668 | 0.7763 | 0.8100 | 0.9688 | 0.9487 | 0.7489 | 0.8842 |
| X | 0 | 2,000 | own | 0.7666 | 0.7849 | 0.7593 | 0.4104 | 0.3622 | 0.4242 | 0.7839 | 0.7988 | 0.8502 | 0.8527 | 1.0000 | 0.9483 | 0.7494 | 0.8877 |
| X | 1 | 2,000 | own | 0.7622 | 0.7850 | 0.7536 | 0.4033 | 0.3504 | 0.4223 | 0.8298 | 0.8548 | 0.8758 | 0.8932 | 1.0000 | 0.9454 | 0.7766 | 0.8853 |
| X | 2 | 2,000 | own | 0.7613 | 0.7815 | 0.7537 | 0.3968 | 0.3500 | 0.4138 | 0.8582 | 0.8823 | 0.8814 | 0.9052 | 1.0000 | 0.9453 | 0.7653 | 0.8859 |
| R0 | 0 | 2,000 | own | 0.7614 | 0.7556 | 0.7624 | 0.5922 | 0.3957 | 0.6799 | 0.5269 | 0.5213 | 0.4757 | 0.4676 | 0.5000 | 0.9448 | 0.8037 | 0.8722 |
| R0 | 1 | 2,000 | own | 0.7401 | 0.7411 | 0.7393 | 0.5631 | 0.3581 | 0.6669 | 0.5657 | 0.5591 | 0.5038 | 0.4951 | 0.5125 | 0.9329 | 0.7744 | 0.8613 |
| R0 | 2 | 2,000 | own | 0.7472 | 0.7494 | 0.7458 | 0.5667 | 0.3802 | 0.6504 | 0.7524 | 0.7792 | 0.8279 | 0.8459 | 0.9688 | 0.9373 | 0.7697 | 0.8686 |
| 2D-V | 0 | 2,000 | own | - | - | - | - | - | - | - | - | 0.5811 | 0.5339 | - | 0.9325 | 0.8796 | 0.8715 |
| 2D-V | 1 | 2,000 | own | - | - | - | - | - | - | - | - | 0.6636 | 0.6284 | - | 0.9333 | 0.8780 | 0.8720 |
| 2D-V | 2 | 2,000 | own | - | - | - | - | - | - | - | - | 0.5933 | 0.5683 | - | 0.9332 | 0.8773 | 0.8714 |

Runs of 4,000 steps. The guard 'trained out' gives these numbers no word.

| arm | seed | steps | thresholds | `L.all` | `L.wide` | `L.capillary` | `U.all` | `U.wide` | `U.capillary` | `K3` | `K3.without_largest` | `K2` | `K2.without_largest` | `Kv` | `P.lumen` | `P.large` | `P.capillary` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R | 0 | 4,000 | own | 0.7735 | 0.7694 | 0.7744 | 0.5962 | 0.4088 | 0.6804 | 0.8996 | 0.9003 | 0.9295 | 0.9261 | 1.0000 | 0.9446 | 0.7923 | 0.8756 |
| R | 1 | 4,000 | own | 0.7653 | 0.7685 | 0.7637 | 0.5979 | 0.4253 | 0.6715 | 0.8780 | 0.8739 | 0.9150 | 0.9105 | 1.0000 | 0.9428 | 0.7919 | 0.8720 |
| R | 2 | 4,000 | own | 0.7676 | 0.7683 | 0.7667 | 0.6038 | 0.4275 | 0.6758 | 0.8723 | 0.8799 | 0.9118 | 0.9146 | 1.0000 | 0.9439 | 0.7858 | 0.8720 |
| N | 0 | 4,000 | own | 0.7666 | 0.7606 | 0.7672 | 0.5893 | 0.4080 | 0.6708 | 0.5118 | 0.4991 | 0.4906 | 0.4667 | 0.5625 | 0.9514 | 0.7949 | 0.8807 |
| N | 0 | 4,000 | of eye 6006 | 0.7678 | 0.7657 | 0.7672 | 0.5912 | 0.4170 | 0.6686 | 0.5118 | 0.4991 | 0.4906 | 0.4667 | 0.5625 | 0.9504 | 0.8012 | 0.8807 |
| N | 1 | 4,000 | own | 0.7594 | 0.7546 | 0.7595 | 0.5676 | 0.3805 | 0.6601 | 0.7400 | 0.7888 | 0.7630 | 0.8100 | 0.8958 | 0.9504 | 0.8014 | 0.8808 |
| N | 1 | 4,000 | of eye 6006 | 0.7610 | 0.7609 | 0.7596 | 0.5700 | 0.3998 | 0.6517 | 0.7400 | 0.7888 | 0.7630 | 0.8100 | 0.8958 | 0.9493 | 0.8112 | 0.8808 |
| N | 2 | 4,000 | own | 0.7672 | 0.7624 | 0.7675 | 0.5751 | 0.4011 | 0.6559 | 0.7347 | 0.7700 | 0.7720 | 0.8017 | 0.9479 | 0.9499 | 0.7952 | 0.8828 |
| N | 2 | 4,000 | of eye 6006 | 0.7676 | 0.7675 | 0.7665 | 0.5751 | 0.4011 | 0.6559 | 0.7347 | 0.7700 | 0.7720 | 0.8017 | 0.9479 | 0.9492 | 0.7998 | 0.8828 |
| Z | 0 | 4,000 | own | 0.7941 | 0.8124 | 0.7871 | 0.5057 | 0.4561 | 0.5260 | 0.8881 | 0.9113 | 0.9160 | 0.9260 | 1.0000 | 0.9519 | 0.7803 | 0.8901 |
| Z | 1 | 4,000 | own | 0.7855 | 0.8100 | 0.7764 | 0.4873 | 0.4504 | 0.5024 | 0.9112 | 0.9153 | 0.9241 | 0.9294 | 1.0000 | 0.9510 | 0.7752 | 0.8890 |
| Z | 2 | 4,000 | own | 0.7878 | 0.8090 | 0.7795 | 0.4868 | 0.4591 | 0.4982 | 0.9279 | 0.9279 | 0.9388 | 0.9391 | 1.0000 | 0.9515 | 0.7608 | 0.8893 |
| X | 0 | 4,000 | own | 0.7784 | 0.7985 | 0.7708 | 0.4303 | 0.3786 | 0.4494 | 0.9239 | 0.9328 | 0.9412 | 0.9464 | 1.0000 | 0.9513 | 0.7507 | 0.8938 |
| X | 1 | 4,000 | own | 0.7700 | 0.7873 | 0.7632 | 0.4233 | 0.3728 | 0.4406 | 0.9265 | 0.9328 | 0.9392 | 0.9439 | 1.0000 | 0.9479 | 0.7638 | 0.8852 |
| X | 2 | 4,000 | own | 0.7674 | 0.7879 | 0.7595 | 0.4153 | 0.3687 | 0.4296 | 0.8923 | 0.9103 | 0.9147 | 0.9311 | 1.0000 | 0.9463 | 0.7623 | 0.8880 |
| 2D-V | 0 | 4,000 | own | - | - | - | - | - | - | - | - | 0.6203 | 0.5999 | - | 0.9344 | 0.8811 | 0.8739 |
| 2D-V | 1 | 4,000 | own | - | - | - | - | - | - | - | - | 0.7008 | 0.6705 | - | 0.9347 | 0.8794 | 0.8735 |
| 2D-V | 2 | 4,000 | own | - | - | - | - | - | - | - | - | 0.7147 | 0.6900 | - | 0.9344 | 0.8803 | 0.8736 |

### Annex 4. The seven rules without learning

Files: `harness/runs/rules/rules.json` (the search on the six scans of eye 6006 in the family `held`, written `2026-12-05T13:06:13Z`; the best rule) and `harness/runs/scores.json` -> `rules` -> `main` (the scores on the test eyes). A key `rule{r}_{number}` is rule r with the numbers that the search set for that number. The numbers of the rules were set in the held family, the family of the test; the thresholds of the networks were not (protocol, 4.2 and 4.4). The best rule of a number is the one with the highest mean score in the search on eye 6006; no test eye chose it, so another rule may score higher on the test eyes (`reading/records/FORMAT.md`, 1.3). The part `test` of `rules.json` holds the same numbers as `scores.json` -> `rules`: true.

#### Annex 4.1 The best rule of each number

| number | best rule (`best_rule`) |
|---|---|
| `L.all` | `rule4` |
| `L.capillary` | `rule4` |
| `U.all` | `rule4` |
| `U.capillary` | `rule4` |

#### Annex 4.2 Every rule: the score in the search on eye 6006 and the score on the test eyes

The guard 'trained out' gives these numbers no word.

| rule | `L.all`: search, eye 6006 | test eyes | `L.capillary`: search, eye 6006 | test eyes | `U.all`: search, eye 6006 | test eyes | `U.capillary`: search, eye 6006 | test eyes |
|---|---|---|---|---|---|---|---|---|
| rule1 | 0.4762 | 0.4748 | 0.4584 | 0.4587 | 0.3854 | 0.3624 | 0.4100 | 0.3907 |
| rule2 | 0.4569 | 0.4556 | 0.4428 | 0.4445 | 0.3596 | 0.3366 | 0.3793 | 0.3603 |
| rule3 | 0.4881 | 0.5055 | 0.4813 | 0.4960 | 0.3575 | 0.3688 | 0.4075 | 0.4221 |
| rule4 | 0.6179 | 0.5911 | 0.6334 | 0.6070 | 0.4329 | 0.4103 | 0.4768 | 0.4566 |
| rule5 | 0.4740 | 0.4714 | 0.4578 | 0.4574 | 0.3835 | 0.3596 | 0.4090 | 0.3885 |
| rule6 | 0.4874 | 0.4868 | 0.4569 | 0.4571 | 0.3930 | 0.3716 | 0.4099 | 0.3906 |
| rule7 | 0.5451 | 0.5372 | 0.4983 | 0.4879 | 0.3797 | 0.3647 | 0.3818 | 0.3728 |

Keys: `rules.json` -> `rules` -> rule -> number -> `mean_score_in_the_search`; `scores.json` -> `rules` -> `main` -> `rule{r}_{number}` -> number.

#### Annex 4.3 The numbers that the search set

| rule | for `L.all` | for `L.capillary` | for `U.all` | for `U.capillary` | choices searched |
|---|---|---|---|---|---|
| rule1 | level 29 | level 27 | level 37 | level 37 | 40 |
| rule2 | sigma_plane 0.5; sigma_depth 0.0; level 29 | sigma_plane 0.5; sigma_depth 0.0; level 26 | sigma_plane 0.5; sigma_depth 0.0; level 37 | sigma_plane 0.5; sigma_depth 0.0; level 37 | 360 |
| rule3 | beta 0.5; c 0.5; level 30 | beta 0.5; c 0.5; level 29 | beta 1.0; c 0.5; level 36 | beta 1.0; c 0.5; level 36 | 160 |
| rule4 | q 1.0; level 20 | q 1.0; level 17 | q 0.7; level 34 | q 0.7; level 33 | 400 |
| rule5 | r 0.02; level 29 | r 0.02; level 27 | r 0.02; level 37 | r 0.02; level 37 | 160 |
| rule6 | q 0.6; r 1; level 29 | q 0.5; r 1; level 27 | q 0.7; r 2; level 37 | q 0.5; r 1; level 37 | 720 |
| rule7 | sigma_plane 0.5; sigma_depth 0.0; low 23; high 38 | sigma_plane 0.5; sigma_depth 0.0; low 19; high 37 | sigma_plane 0.0; sigma_depth 0.0; low 36; high 39 | sigma_plane 0.0; sigma_depth 0.5; low 35; high 38 | 1,722 |

#### Annex 4.4 The rules on the test eyes: L in three rows with recall, and beside

The floor that reads no volume, the prior by sample (`prior_L.all`), stands with the rules. The guard 'trained out' gives these numbers no word.

| key | `L.all` | `L.all.recall` | `L.wide` | `L.wide.recall` | `L.capillary` | `L.capillary.recall` | `L.tolerant` | `marks_in_tail_without_class` |
|---|---|---|---|---|---|---|---|---|
| `prior_L.all` | 0.1742 | 0.6518 | 0.0930 | 0.6917 | 0.1541 | 0.6394 | 0.7084 | - |
| `rule1_L.all` | 0.4748 | 0.6342 | 0.4244 | 0.9544 | 0.4496 | 0.5351 | 0.8728 | 0.4087 |
| `rule1_L.capillary` | 0.4708 | 0.7047 | 0.3870 | 0.9707 | 0.4587 | 0.6224 | 0.8810 | 0.4310 |
| `rule2_L.all` | 0.4556 | 0.6155 | 0.4107 | 0.9547 | 0.4309 | 0.5106 | 0.8582 | 0.4138 |
| `rule2_L.capillary` | 0.4502 | 0.7192 | 0.3602 | 0.9771 | 0.4445 | 0.6394 | 0.8768 | 0.4423 |
| `rule3_L.all` | 0.5055 | 0.6420 | 0.4480 | 0.9331 | 0.4933 | 0.5520 | 0.9116 | 0.3437 |
| `rule3_L.capillary` | 0.5022 | 0.6791 | 0.4257 | 0.9439 | 0.4960 | 0.5973 | 0.9113 | 0.3616 |
| `rule4_L.all` | 0.5911 | 0.6371 | 0.5411 | 0.8142 | 0.6029 | 0.5822 | 0.9626 | 0.0982 |
| `rule4_L.capillary` | 0.5883 | 0.6697 | 0.5176 | 0.8166 | 0.6070 | 0.6242 | 0.9628 | 0.1052 |
| `rule5_L.all` | 0.4714 | 0.6150 | 0.4221 | 0.9202 | 0.4479 | 0.5206 | 0.8749 | 0.4029 |
| `rule5_L.capillary` | 0.4679 | 0.6830 | 0.3853 | 0.9360 | 0.4574 | 0.6047 | 0.8832 | 0.4254 |
| `rule6_L.all` | 0.4868 | 0.6017 | 0.4668 | 0.9149 | 0.4411 | 0.5048 | 0.8628 | 0.4228 |
| `rule6_L.capillary` | 0.4815 | 0.6958 | 0.4124 | 0.9640 | 0.4571 | 0.6128 | 0.8760 | 0.4403 |
| `rule7_L.all` | 0.5372 | 0.5476 | 0.5614 | 0.7869 | 0.4808 | 0.4737 | 0.9014 | 0.3177 |
| `rule7_L.capillary` | 0.5341 | 0.6004 | 0.5134 | 0.8353 | 0.4879 | 0.5279 | 0.8985 | 0.3468 |

#### Annex 4.5 The rules on the test eyes: U in three rows with recall, and in three bands

With the prior by sample (`prior_U.all`). The guard 'trained out' gives these numbers no word.

| key | `U.all` | `U.all.recall` | `U.wide` | `U.wide.recall` | `U.capillary` | `U.capillary.recall` | `U.10_15` | `U.10_15.recall` | `U.15_25` | `U.15_25.recall` | `U.25_up` | `U.25_up.recall` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `prior_U.all` | 0.1656 | 0.5128 | 0.0728 | 0.5909 | 0.1950 | 0.4945 | 0.2132 | 0.5615 | 0.1482 | 0.4969 | 0.1239 | 0.4499 |
| `rule1_U.all` | 0.3624 | 0.4487 | 0.2731 | 0.7507 | 0.3907 | 0.3786 | 0.4672 | 0.4079 | 0.3648 | 0.4611 | 0.2843 | 0.5071 |
| `rule1_U.capillary` | 0.3624 | 0.4487 | 0.2731 | 0.7507 | 0.3907 | 0.3786 | 0.4672 | 0.4079 | 0.3648 | 0.4611 | 0.2843 | 0.5071 |
| `rule2_U.all` | 0.3366 | 0.4288 | 0.2587 | 0.7420 | 0.3603 | 0.3561 | 0.4379 | 0.3730 | 0.3512 | 0.4439 | 0.2638 | 0.5105 |
| `rule2_U.capillary` | 0.3366 | 0.4288 | 0.2587 | 0.7420 | 0.3603 | 0.3561 | 0.4379 | 0.3730 | 0.3512 | 0.4439 | 0.2638 | 0.5105 |
| `rule3_U.all` | 0.3688 | 0.5129 | 0.2393 | 0.7938 | 0.4221 | 0.4475 | 0.4669 | 0.5300 | 0.3418 | 0.5279 | 0.2842 | 0.4712 |
| `rule3_U.capillary` | 0.3688 | 0.5129 | 0.2393 | 0.7938 | 0.4221 | 0.4475 | 0.4669 | 0.5300 | 0.3418 | 0.5279 | 0.2842 | 0.4712 |
| `rule4_U.all` | 0.4103 | 0.4475 | 0.3275 | 0.7655 | 0.4505 | 0.3735 | 0.5123 | 0.5933 | 0.3562 | 0.4113 | 0.2541 | 0.2357 |
| `rule4_U.capillary` | 0.4104 | 0.4643 | 0.3169 | 0.7738 | 0.4566 | 0.3923 | 0.5072 | 0.6274 | 0.3545 | 0.4152 | 0.2539 | 0.2359 |
| `rule5_U.all` | 0.3596 | 0.4370 | 0.2707 | 0.7276 | 0.3885 | 0.3696 | 0.4599 | 0.3962 | 0.3611 | 0.4505 | 0.2840 | 0.4944 |
| `rule5_U.capillary` | 0.3596 | 0.4370 | 0.2707 | 0.7276 | 0.3885 | 0.3696 | 0.4599 | 0.3962 | 0.3611 | 0.4505 | 0.2840 | 0.4944 |
| `rule6_U.all` | 0.3716 | 0.4174 | 0.3059 | 0.6837 | 0.3758 | 0.3555 | 0.4617 | 0.3723 | 0.3772 | 0.4337 | 0.3028 | 0.4792 |
| `rule6_U.capillary` | 0.3629 | 0.4486 | 0.2740 | 0.7505 | 0.3906 | 0.3785 | 0.4678 | 0.4078 | 0.3652 | 0.4610 | 0.2847 | 0.5071 |
| `rule7_U.all` | 0.3647 | 0.3768 | 0.3196 | 0.5498 | 0.3400 | 0.3366 | 0.4273 | 0.3435 | 0.3944 | 0.4134 | 0.2894 | 0.3982 |
| `rule7_U.capillary` | 0.3647 | 0.4815 | 0.2602 | 0.7485 | 0.3728 | 0.4195 | 0.4832 | 0.4559 | 0.3693 | 0.5116 | 0.2649 | 0.4973 |

#### Annex 4.6 The prior by sample: how it was set on eye 6006

The guard 'trained out' gives these numbers no word.

| number | level | samples marked (0 to 15) | score in the search, eye 6006 | score on the test eyes |
|---|---|---|---|---|
| `L.all` | 0.092931 | 1, 2, 4, 5, 6, 9, 10, 12 | 0.1794 | 0.1742 |
| `U.all` | 0.094623 | 1, 2, 3, 4, 9, 10, 12 | 0.1800 | 0.1656 |

### Annex 5. In how many volumes a score was no number

A score of a volume whose counts are all 0 is no number; it is left out of the mean over the volumes (addendum 2, 1.5). Counted here from `per_volume` of `harness/runs/scores.json`: for every run, threshold set and volume (the twelve main test volumes and the own-family volumes), how often a score stands as a number, how often it is no number (`NaN`), and how often a volume lacks a key that another volume of the same run has. The 'nan' of the file printed at 02:48 UTC are not such scores: there a run does not have the name at all.

The scores that a difference of a row reads:

| score | stands in so many volumes | of them no number | key absent |
|---|---|---|---|
| `K2` | 732 | 0 | 0 |
| `K2.without_largest` | 732 | 0 | 0 |
| `L.all` | 600 | 0 | 0 |
| `L.capillary` | 600 | 0 | 0 |
| `P.capillary` | 732 | 0 | 0 |
| `P.large` | 732 | 0 | 0 |
| `P.lumen` | 732 | 0 | 0 |
| `U.all` | 600 | 0 | 0 |
| `U.capillary` | 600 | 0 | 0 |
| `area_under_precision_recall.once` | 600 | 0 | 0 |
| `e.L` | 600 | 0 | 0 |
| `e.U` | 600 | 0 | 0 |

Over every name of every run: 39,984 numbers of a volume, of which 0 are no number, and 0 absent keys. Over the rules (`rules` -> `per_volume`): 6,920 numbers of a volume, of which 0 are no number. No name of any run has a volume without a number or without its key.

### Annex 6. From the gate

File: `gate/gate.json`, written `2026-12-05T12:44:27Z`, before the queue was started. `passes`: true; 16 of its 16 steps have `passes` true.

#### Annex 6.1 The word on 'anatomy': the tube fields beside the training eyes

Step `7 tube fields beside the training eyes`. The bound is the protocol's: the fields are matched when the mean number of class voxels of the tube fields lies within 10 % of that of the training eyes, for the six tube fields and for the five that train arm N (protocol, 2.8; addendum 2, section 3).

| key | value |
|---|---|
| `fields_are` | `not matched` |
| `the_word_anatomy_may_be_used_for_R_against_N` | false |
| mean class voxels, training eyes 6001 to 6005 | 117773.8 |
| the same by the count of version 2 of the protocol | 117774 |
| mean class voxels, tube fields 7001 to 7005 (they train arm N) | 130300.0 |
| mean class voxels, tube fields 7001 to 7006 | 130441.0 |
| tube fields 7001 to 7005 over the eyes, less 1 | 0.1064 |
| tube fields 7001 to 7006 over the eyes, less 1 | 0.1076 |
| within 10 % of the training eyes, 7001 to 7005 | false |
| within 10 % of the training eyes, 7001 to 7006 | false |

As percentages with one decimal (computed): 10.6 % more class voxels in the tube fields 7001 to 7005 than in the training eyes; 10.8 % more class voxels in the tube fields 7001 to 7006 than in the training eyes.

#### Annex 6.2 The class voxels of every training eye and of every tube field

| field | class voxels | voxels with any lumen |
|---|---|---|
| 6001 | 130,672 | 244,030 |
| 6002 | 117,440 | 217,541 |
| 6003 | 112,210 | 207,848 |
| 6004 | 109,887 | 209,373 |
| 6005 | 118,660 | 242,181 |
| 7001 | 130,237 | 249,648 |
| 7002 | 131,362 | 254,499 |
| 7003 | 130,311 | 250,998 |
| 7004 | 130,446 | 252,521 |
| 7005 | 129,144 | 249,173 |
| 7006 | 131,146 | 254,127 |

#### Annex 6.3 The tubes of every tube field

A drawn length below 30 um was set to 30 um (addendum 2, 1.1), so a share of the tubes is exactly 30 um long.

| tube field | tubes | pieces | share of tubes at 30 um | share shorter than 30 um | mean length, um |
|---|---|---|---|---|---|
| 7001 | 14,063 | 144,768 | 0.2357 | 0.0 | 102.9 |
| 7002 | 13,925 | 145,005 | 0.2335 | 0.0 | 104.1 |
| 7003 | 14,093 | 144,409 | 0.2351 | 0.0 | 102.5 |
| 7004 | 13,732 | 141,906 | 0.2361 | 0.0 | 103.3 |
| 7005 | 14,057 | 145,854 | 0.2329 | 0.0 | 103.8 |
| 7006 | 13,994 | 145,721 | 0.2337 | 0.0 | 104.1 |

#### Annex 6.4 The check C2 (c) in the 36 scans of the tube fields

Step `9 printed for the report` -> `by_the_maker` -> `C1_to_C4_of_the_training_scans_printed_and_not_asked` -> `rows` (the rows of fields 7001 to 7006) -> `C2c`. For each of the two noise zones the file holds the largest noise over the samples of the zone as a share of the chain's zone noise: of its mean and of its standard deviation. Each of the four numbers is to lie within 10 % of 1, from 0.90 to 1.10 (addendum 1, B.6, check C2 (c)); in a tube field the check is printed and not asked (addendum 2, 8.2). The file calls the zones `zone0` and `zone1`; addendum 2, 8.2, gives 0.8975 and 0.993 for the outer zone of field 7001, scan 1, which are the numbers of `zone1` in that row.

| field | scan | instrument seed | noise r | noise p | `zone0`: of the mean | `zone0`: of the standard deviation | `zone1`: of the mean | `zone1`: of the standard deviation | `C2c_within_its_bound` |
|---|---|---|---|---|---|---|---|---|---|
| 7001 | 0 | 700100 | 0.4657 | 1.5812 | 0.9843 | 1.0021 | 0.9316 | 0.9892 | true |
| 7001 | 1 | 700101 | 0.8769 | 1.3252 | 0.9865 | 0.9964 | 0.8975 | 0.993 | false |
| 7001 | 2 | 700102 | 0.0607 | 1.7211 | 0.9811 | 0.9971 | 0.9446 | 0.987 | true |
| 7001 | 3 | 700103 | 0.4579 | 1.7489 | 0.9742 | 0.991 | 0.9297 | 0.9919 | true |
| 7001 | 4 | 700104 | 0.6119 | 1.1973 | 0.9846 | 1.0038 | 0.9192 | 0.9883 | true |
| 7001 | 5 | 700105 | 0.0000 | 1.1724 | 0.9799 | 0.9902 | 0.9935 | 0.9957 | true |
| 7002 | 0 | 700200 | 0.4404 | 1.5572 | 0.9873 | 1.0069 | 0.9406 | 0.9939 | true |
| 7002 | 1 | 700201 | 0.7257 | 1.3647 | 0.978 | 0.9911 | 0.9188 | 0.9909 | true |
| 7002 | 2 | 700202 | 0.0000 | 1.6811 | 0.9783 | 0.9954 | 1.0002 | 1.0034 | true |
| 7002 | 3 | 700203 | 0.6215 | 1.0336 | 0.9796 | 0.9998 | 0.9176 | 0.9941 | true |
| 7002 | 4 | 700204 | 0.0880 | 1.1871 | 0.9761 | 0.9963 | 0.9416 | 0.9813 | true |
| 7002 | 5 | 700205 | 0.3584 | 1.2789 | 0.9792 | 0.9975 | 0.939 | 0.9856 | true |
| 7003 | 0 | 700300 | 0.7915 | 1.1495 | 0.9827 | 0.9937 | 0.9142 | 0.9976 | true |
| 7003 | 1 | 700301 | 0.7151 | 1.3848 | 0.9994 | 1.0064 | 0.9211 | 0.9993 | true |
| 7003 | 2 | 700302 | 0.0281 | 1.0408 | 0.9935 | 1.0083 | 0.9463 | 0.9881 | true |
| 7003 | 3 | 700303 | 0.7358 | 1.6112 | 0.9841 | 0.9978 | 0.9192 | 0.9997 | true |
| 7003 | 4 | 700304 | 0.4183 | 1.5255 | 0.9866 | 1.0055 | 0.9363 | 0.9944 | true |
| 7003 | 5 | 700305 | 0.0652 | 1.6419 | 0.9824 | 0.9936 | 0.9495 | 0.9904 | true |
| 7004 | 0 | 700400 | 0.1208 | 1.6624 | 0.9689 | 0.989 | 0.9563 | 0.9951 | true |
| 7004 | 1 | 700401 | 0.2711 | 1.4896 | 0.989 | 1.0028 | 0.9395 | 0.9899 | true |
| 7004 | 2 | 700402 | 0.0000 | 1.1320 | 0.9907 | 1.0041 | 0.9857 | 0.9962 | true |
| 7004 | 3 | 700403 | 0.4845 | 1.6659 | 0.9764 | 0.9959 | 0.9383 | 0.9986 | true |
| 7004 | 4 | 700404 | 0.0000 | 1.5637 | 0.9776 | 0.9947 | 0.9945 | 0.9996 | true |
| 7004 | 5 | 700405 | 0.3124 | 1.1261 | 0.9807 | 0.9944 | 0.9355 | 0.9877 | true |
| 7005 | 0 | 700500 | 0.4084 | 1.1216 | 0.9744 | 0.9925 | 0.9341 | 0.9891 | true |
| 7005 | 1 | 700501 | 0.1467 | 1.5658 | 0.9886 | 1.0063 | 0.9408 | 0.9824 | true |
| 7005 | 2 | 700502 | 0.4823 | 1.3686 | 0.9807 | 0.9977 | 0.9336 | 0.989 | true |
| 7005 | 3 | 700503 | 0.0000 | 1.6304 | 0.9722 | 0.988 | 0.9902 | 1.0022 | true |
| 7005 | 4 | 700504 | 0.5082 | 1.5806 | 0.9765 | 0.9903 | 0.9288 | 0.9888 | true |
| 7005 | 5 | 700505 | 0.6015 | 1.0370 | 0.9924 | 1.0039 | 0.9244 | 0.9969 | true |
| 7006 | 0 | 700600 | 0.7854 | 1.2440 | 0.9892 | 1.007 | 0.9093 | 0.9959 | true |
| 7006 | 1 | 700601 | 0.0609 | 1.6392 | 0.9704 | 0.9963 | 0.9375 | 0.9842 | true |
| 7006 | 2 | 700602 | 0.8817 | 1.4970 | 0.9944 | 1.0025 | 0.9001 | 0.9938 | true |
| 7006 | 3 | 700603 | 0.1906 | 1.0948 | 0.9792 | 0.9977 | 0.9455 | 0.9901 | true |
| 7006 | 4 | 700604 | 0.0000 | 1.7064 | 0.9723 | 0.9886 | 0.9858 | 0.9968 | true |
| 7006 | 5 | 700605 | 0.5334 | 1.0113 | 0.9848 | 1.0019 | 0.939 | 1.0003 | true |

#### Annex 6.5 The least room of each check over the 126 training scans

`least_room_of_each_bound`: how far the scan that lies nearest to a bound lies inside it (below 0: outside). The checks are printed for the training scans and not asked of them (addendum 2, 8.3).

| check | least room | the scan | scans read |
|---|---|---|---|
| C1 | 0.0183 | field 6005, `random`, scan 4 | 126 |
| C2a | 0.0814 | field 6004, `held`, scan 4 | 126 |
| C2b | 0.2615 | field 6001, `random`, scan 4 | 126 |
| C2c | -0.0025 | field 7001, `random`, scan 1 | 96 |
| C3i | 0.3092 | field 7006, `random`, scan 4 | 126 |
| C3ii | 0.1 | field 6001, `fixed`, scan 0 | 126 |
| C4_dice | 0.2367 | field 7004, `random`, scan 0 | 126 |
| C4_lift | 0.0303 | field 7004, `random`, scan 0 | 126 |

Scans printed: 126. Scans outside a bound (`scans_outside_a_bound`): 1: field 7001, random, scan 1 (instrument seed 700101), part C2c. A tube field trains arm N.

#### Annex 6.6 The share of the gathered signal in sources that throw no tail

Step `8 C1 to C5 on eye 6006` -> `share_of_gathered_signal_in_sources_without_a_piece`: the six scans of eye 6006 in each family (addendum 2, 8.6). `passes` of that step: true.

| family | scan 0 | scan 1 | scan 2 | scan 3 | scan 4 | scan 5 |
|---|---|---|---|---|---|---|
| fixed | 0.2337 | 0.2337 | 0.2337 | 0.2337 | 0.2337 | 0.2337 |
| random | 0.1787 | 0.0354 | 0.1021 | 0.0229 | 0.2435 | 0.125 |
| held | 0.033 | 0.0311 | 0.1149 | 0.0877 | 0.0718 | 0.0544 |
| random_notail | 0.1787 | 0.0354 | 0.1021 | 0.0229 | 0.2435 | 0.125 |

#### Annex 6.7 Eye 6006: the commoner kind, and the Dice of 'every A-scan marked'

| key | value |
|---|---|
| K voxels, artery and vein | 6,001 and 6,605 |
| `commoner_kind_among_the_K_voxels` | `vein` |
| K2 pixels, artery and vein | 3,593 and 4,239 |
| `commoner_kind_among_the_K2_pixels` | `vein` |
| Dice of every A-scan marked: lumen | 0.8043 |
| Dice of every A-scan marked: large | 0.1587 |
| Dice of every A-scan marked: capillary | 0.6993 |

### Annex 7. The freeze, the two scorers, the digests

#### Annex 7.1 The two scorers held against each other

| when | file (key `two_scorers`) | written | numbers compared | largest difference | agree to 1e-6 | disagreements | the second scorer made what the scan could show itself | `agree` |
|---|---|---|---|---|---|---|---|---|
| on the answers of the threshold fields, before the queue's first job on the test eyes | `harness/runs/scorers_on_the_threshold_fields.json` | `2026-12-06T02:06:52Z` | 7,974 | 5.204170427930421e-18 | true | 0 | true | true |
| on all answers, at the freeze | `harness/runs/freeze.json` | `2026-12-06T02:41:14Z` | 23,748 | 5.551115123125783e-17 | true | 0 | true | true |

Beside, the rates e that no rule reads (`two_scorers` -> `beside_e_read_by_no_rule`), at the freeze: 3,072 numbers compared, largest difference 0.0. The numbers by which the search of the rules chose were held against both scorers before the queue's first job on the test eyes (`harness/runs/rules_against_the_scorers.json`, written `2026-12-06T02:09:14Z`): 364 numbers compared, largest difference 1.1102230246251565e-16, `agree`: true.

#### Annex 7.2 The freeze and its digests

| key | value |
|---|---|
| SHA-256 of `harness/runs/freeze.json` (computed here) | `b53cbca3f4061dc7b3e60b61f786c2af41a2afa3cb08c2c3d2f0f25e249fbd97` |
| `written` | `2026-12-06T02:41:14Z` |
| `queue_ended` | true |
| files named under `files` (counted here) | 1,798 |
| `protocol_sha256` | `6350e1276309ecc5f6e6af3c09d350fd52dddf910607eca6fa13faa300df6ba4` |
| `addenda_in_force` -> `addendum_1.md` | `be3203b755e4ecc4ba641551928ba8ef0b916cd0947114415d1069a1d71b578e` |
| `addenda_in_force` -> `addendum_2.md` | `afba01c66815823c2ad83b110c808fabd3af0ae383c7bc6da8fe045ff21c2007` |
| `reading` -> `sha256` (of `harness/reading.sha256`) | `dd39401ab4b2b8a5ba2b507768cbcb415ba449f2ae4da531256b8c107fdddbb2` |
| `reading` -> `sha256_when_the_test_eyes_were_first_read` | `dd39401ab4b2b8a5ba2b507768cbcb415ba449f2ae4da531256b8c107fdddbb2` |
| `reading` -> `as_when_the_test_eyes_were_first_read` | true |
| `cache` -> `list_sha256` | `95efb7524efff0d0635137cd93a159f90215ad38a9e58cf9f1b3df17e301f174` |
| `cache` -> `list_is_the_one_of_the_first_start` | true |

#### Annex 7.3 The files that these tables read, and their digests

The SHA-256 is taken by this script from the bytes that it read. Where the freeze names the file, its digest in the freeze stands beside (`freeze.json` -> `files`).

| file | SHA-256 (computed here) | digest in the freeze | bytes |
|---|---|---|---|
| `harness/runs/makings/making_1.json` | `57410f177510029f7eb996b4ca3784a12790a6676b2a342b0a04e7af93fbcbce` | - | 69,644 |
| `harness/runs/scores.json` | `f88a5bfd1072d041e82fbcf9592d85c4c75cf85656e494a2feabf8e9db5088be` | the same | 2,546,708 |
| `harness/runs/trained_out.json` | `3054ec49283416307d31e343e25fa7c229d1744f367cc41d7a1c23c8953f9e51` | the same | 2,218 |
| `harness/runs/test_eyes_begun.json` | `2131878ca9b313cec3f2fbbff3ce80cd17077a21d2b6193110ed4be076bfdc87` | the same | 168 |
| `harness/runs/freeze.json` | `b53cbca3f4061dc7b3e60b61f786c2af41a2afa3cb08c2c3d2f0f25e249fbd97` | - | 211,408 |
| `harness/runs/rules/rules.json` | `77272c17d0312353b89adea98be4e057af014baae90e054995fb949e910735c9` | the same | 331,635 |
| `gate/gate.json` | `f1925475008820764f2a6598c826ac7ac78e6336d226b09b51214cd0a413dd5b` | - | 343,039 |
| `harness/runs/queue_start.json` | `b803ebff49e9b089fa8e374fd460a9c71dec5e2d013d1dac48cbde617c6e52aa` | the same | 261 |
| `harness/runs/scorers_on_the_threshold_fields.json` | `75a1dd0f516a9558a80ca6b8a1efd19f9709c829541a8c381380769004ad1b53` | the same | 8,265 |
| `harness/runs/rules_against_the_scorers.json` | `c168cf3fcf32537729e5fcd1a534eb629052d77d48e0aafac2a7d6939612fb51` | the same | 1,516 |
| `followup/hold_after_printing/hold.json` | `2903e4ddaa6af4cd4ebb9eceee28d2db0dce0dace9fa9a2c69e066efd1c66317` | - | 2,536 |
| `harness/runs/makings/making_2.json` (its bytes only) | `57410f177510029f7eb996b4ca3784a12790a6676b2a342b0a04e7af93fbcbce` | - | 69,644 |

`making_1.json` and `making_2.json` have one SHA-256: true. A dash: the freeze does not name the file (`harness/runs/makings/making_1.json`, `gate/gate.json`, `followup/hold_after_printing/hold.json`, `harness/runs/makings/making_2.json`; and it cannot name itself).

#### Annex 7.4 Every file that the freeze names, held against its digest again

Computed here: of the 1,798 files that `freeze.json` names, 1,796 have, as they stand under `harness/runs` when this script runs, the SHA-256 that the freeze holds for them. The others, each with its size now and, where a beginning of the file that ends with a line has the digest of the freeze, the length of that beginning:

| file | bytes now | bytes that have the digest of the freeze | the digest of the freeze is that |
|---|---|---|---|
| `logs/the_freeze.log` | 191 | 0 | of the empty file |
| `queue.log` | 20,848 | 20,727 | of its first bytes, which end with a line |

The coordinator's own hold after the scores were printed stands in `followup/hold_after_printing/hold.json` (`COORDINATOR.md`, amendment A28): held `2026-12-06T03:37:43Z`; files named by the freeze 1,798; with the digest of the freeze 1,796; missing 0; files that differ 2. It is another script than this one.

#### Annex 7.5 Cuts, the test eyes, step 11

| what | file and key | value |
|---|---|---|
| a budget of hours stood at the first start | `queue_start.json` -> `budget_stood` | false |
| the queue was first started | `queue_start.json` -> `written` | `2026-12-05T13:05:20Z` |
| cuts in force when the queue's first job on the test eyes started | `test_eyes_begun.json` -> `cut` | 0 |
| the queue's first job on the test eyes started | `test_eyes_begun.json` -> `written` | `2026-12-06T02:09:14Z` |
| the first job on the test eyes | `test_eyes_begun.json` -> `first_job` | `rules: the test eyes` |
| the digest of the reading at that time | `test_eyes_begun.json` -> `reading_sha256` | `dd39401ab4b2b8a5ba2b507768cbcb415ba449f2ae4da531256b8c107fdddbb2` |
| the queue ended | `QUEUE_ENDED` (its text) | `2026-12-06T02:41:15Z` |
| the file `step_11.json` stands | (looked for here) | false |
| the file `STEP_11_ENDED` stands | (looked for here) | false |
| the file `scores_step_11.json` stands | (looked for here) | false |
| the file `cut.json` stands | (looked for here) | false |

#### Annex 7.6 The jobs of the queue, counted from its log

File: `harness/runs/queue.log` (one of the two files of 7.4 that gained lines after the freeze had taken their digests). Counted here from its lines; a job of a run is counted under its kind.

| job, as the log names it | started so many times |
|---|---|
| rules: search on eye 6006 | 1 |
| train of a run | 50 |
| the word 'trained out' at 2,000 steps | 1 |
| the word 'trained out' at 4,000 steps | 1 |
| thresholds of a run | 42 |
| the second scorer on the threshold fields | 1 |
| the two scorers on the threshold fields | 1 |
| the search of the rules against the two scorers | 1 |
| rules: the test eyes | 1 |
| test eyes of a run | 42 |
| the second scorer | 1 |
| the freeze | 1 |

Jobs started: 143. Jobs ended: 143, of which with another exit code than 0: 0.

#### Annex 7.7 The fixed texts and the file that fixes the reading, and their digests

The SHA-256 is taken here from the bytes of each file as it stands. Beside it: whether the digest file of the text names the same digest in its first line, the time that the digest file (for the reading: the file itself) gives for the fixing, and whether the freeze names the same digest (`freeze.json` -> `protocol_sha256`, `addenda_in_force`, `reading` -> `sha256`).

| file | SHA-256 (computed here) | its digest file names | fixed or written, by the file | the freeze names |
|---|---|---|---|---|
| `protocol/protocol.md` | `6350e1276309ecc5f6e6af3c09d350fd52dddf910607eca6fa13faa300df6ba4` | the same | `2026-12-05T02:23:33Z` | the same |
| `protocol/addendum_1.md` | `be3203b755e4ecc4ba641551928ba8ef0b916cd0947114415d1069a1d71b578e` | the same | `2026-12-05T04:02:22Z` | the same |
| `protocol/addendum_2.md` | `afba01c66815823c2ad83b110c808fabd3af0ae383c7bc6da8fe045ff21c2007` | the same | `2026-12-05T08:56:14Z` | the same |
| `harness/reading.sha256` | `dd39401ab4b2b8a5ba2b507768cbcb415ba449f2ae4da531256b8c107fdddbb2` | - | `2026-12-05T21:05:08Z` | the same |

#### Annex 7.8 The command that printed the scores at 02:48 UTC

Files beside the experiment's folders: `report_printed_0248.txt` (what the command printed), `.started`, `.exit` and `.err`. Read here as text; the counts are computed here. `check_tables.py` holds every printed score against `harness/runs/scores.json` (`checks.json`).

| what | value |
|---|---|
| the first line of `.started` | `started 2026-12-06T02:48:06Z as report_printed_0248` |
| its second line | `ended 2026-12-06T02:51:05Z exit 0` |
| the text of `.exit` | `0` |
| bytes of `.err` (the error stream) | 0 |
| lines of `.txt` | 95 |
| rows for which it printed 'agree' for the two makings | 7 |
| rows whose printed word is the `word` of making 1 | 7 |

### Annex 8. The differences that lie at an edge of a test

By amendment A26, point 7, a difference lies at an edge where one of these is at most 0.00001: a d_i and 0; a d_i and +b or -b; the mean and +m or -m; the mean (or minus the mean) less twice the standard deviation; b less the mean plus twice the standard deviation; b less the size of the mean plus twice the standard deviation. Computed here, in exact decimal arithmetic, from the d_i, the mean, the standard deviation, the margin and the bound that making 1 gives; `numbers.json` holds the least distance of every difference. No test is made and no word is read.

Differences held against the edges: 92 (the seven rows, both sets of runs). At an edge: 0.

The least distance of all: 0.000152 (row S3, `comparisons_at_2000_steps`, `R-Z.L.all`; d_i number 1 and +b; the d_i are numbered in the order of the seeds).
