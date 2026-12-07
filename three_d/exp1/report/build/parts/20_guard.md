## THE GUARD 'TRAINED OUT'

This section is the centre of the report. The guard gave every row its word.

### What the guard asks

A network that is still learning cannot be held fairly against another network. If two networks are compared after the same number of steps, the gap between them may only show how far each has come. So the rule asks, before it reads any difference: has each network finished learning?

It asks it in this way. Each arm is trained a second time: seed 0 again, with the same volumes, but with twice the steps. This second run is the twin. Both runs are then measured on the same fixed set of 64 windows of the arm's own training volumes. If the twin's loss is more than 5 % lower, the arm is not trained out.

The protocol's words (4.2):

> [[Q:P.trainedout1]]

> [[Q:P.trainedout2]]

So the guard reads one number for an arm: the loss of the twin over the loss of seed 0, the ratio. The arm is trained out when the ratio is 0.95 or more: when the training with twice the steps ended with a loss at most 5 % lower. What the loss is, addendum 2 says (1.6): [[Q:A2.1.6]]

**What a twin is.** A twin is not the first training watched for longer. It is a new training from its first step. Three things follow from the fixed texts; the training code and the records show them.

- *Each number of steps is a training of its own, with its own schedule.* The protocol (4.2): [[Q:P.schedule]] The rate is the size of a change of the weights; it rises over the first 5 % of the steps and then falls to 1 % of its top. 'The same schedule stretched' means that this course runs over the twin's own number of steps (`harness/train.py`, the function `rate_factor(step, steps)`). So every run ends with its rate at 1 % of the top, whatever its length.
- *The weights at the end are the ones that count.* [[Q:P.lastweights]] (4.2).
- *A twin draws other windows than the run that it is held against.* The protocol's table for the builders (12.6) names the generator of the windows: [[Q:P.generator]]. The last sentence of the quote of addendum 2 above adds the run of 8,000 steps. The records say the same: for arm R the key `generator_seed` is `[0, 0]` in the run of 2,000 steps, `[0, 0, 4000]` in the run of 4,000 steps and `[0, 0, 8000]` in the run of 8,000 steps (`harness/runs/R_s0/record.json` and the records of `R_s0_4000` and `R_s0_8000`).

So the guard holds two whole trainings against each other. 'Still learning' is short for this: trained anew with twice the steps, the arm's loss ended more than 5 % lower. The guard does not say how many steps would be enough. It did not measure that, and no file holds it. This report offers no cause for any ratio.

The guard reads the training side alone: [[Q:P.trainedout5]] Nothing of the threshold eye 6006 and nothing of the test eyes 6007 and 6008 enters it.

**One thing the text says shortly, and every word rests on it.** The text names the line for 2,000 steps. Of 4,000 steps it says only this: [[Q:P.trainedout4b]] The queue held the twin of 8,000 steps to the same line, against the run of 4,000 steps of seed 0. That is a reading of a short text. A third hand that computed the guard again from the fixed texts read it the same way before it opened a record (`report/third.json`), and the coordinator knows no other reading. But the place is none of the 64 places of section G, the coordinator's amendment on the silences does not decide it, and the harness's list of departures has no entry for it (section F, item 30). By this reading arm R was not trained out at 4,000 steps, and with it no row has a word of a test.

### Why the guard stood before any training

An earlier experiment of this project, in two dimensions, could not be read for this very reason. The coordinator's amendment A10, written on 5 December 2026 at 01:20 UTC, says: [[Q:C.A10.E35]] It therefore asks: [[Q:C.A10.every]].

The protocol took this up and fixed the line before anything was trained: [[Q:P.head.fixed]] (protocol, its head; fixed at 02:23 UTC on 5 December 2026). The queue started at 13:05 UTC on the same day.

The protocol also said beforehand what it did not know about the line (section 11, 'Not checked'): [[Q:P.notchecked.line]] The report quotes this as a limit that was written before any training. It does not argue that the line was too strict or too lax, and the word stands as the rule gives it. Who had read the rule of the guard before it was fixed is said in section E, limit 15.

### The arms, and which rows read them

The guard is asked of eight arms. The protocol names seven ([[Q:P.trainedout3]]); addendum 1 adds the eighth: [[Q:A1.A12.R0held]] (A.12).

[[T:arms]]

Keys: `harness/runs/trained_out.json` -> `at_2000`, `at_4000` -> arm -> `word`. The rows of an arm are those of `reading/records/FORMAT.md`, 2.4.

### The losses, the ratios and the words of every arm, beside the line

File: `harness/runs/trained_out.json`, written 2026-12-06T01:48:27Z. Every loss, ratio and word is copied from it; the line is its key `line`, 0.95. The three columns marked 'computed' were worked out here from the digits of the file. Losses and ratios have six decimals, so that no ratio reads as lying on the line or on its other side, and so that two ratios that differ do not read as one.

[[T:guard]]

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

1. **At 2,000 steps** four arms were not trained out: R, N, Z and X. The protocol says what then follows (4.2): [[Q:P.trainedout4]]
2. **So six arms were trained again** with 4,000 steps on three seeds, once: R, H, N, Z, X and 2D-V. Each of them is an arm of a row that reads an arm that was not trained out ([[Q:F.1.4.again]], `reading/records/FORMAT.md`, 1.4). R0 and 2D-P were not trained again: R0 enters no row, 2D-P is an arm of no row, and both were trained out. Their twins of 4,000 steps have no scores ([[Q:F.1.4.twin]]).
3. **Every row is read at 4,000 steps**, because every row reads R ([[Q:F.2.5.steps]], FORMAT, 2.5).
4. **At 4,000 steps** the twins of 8,000 steps say that 4,000 steps were not enough for R and for H. N, Z, X and 2D-V are trained out there.
5. **So every row has the word of the guard.** FORMAT, 2.5: [[Q:F.2.5.word]] R is an arm of every row; H is an arm of S1 and S2 as well.

[[T:rows]]

Keys: `harness/runs/makings/making_1.json` -> row -> `trained_out`, `read_at_steps`, `word`.

The protocol's rule for this case, in the section on the reading (5): [[Q:P.guard1]]

### What the guard's word means for the numbers that follow

The texts ask that the report gives the numbers of both sets of runs, those of 2,000 steps and those of 4,000 steps ([[Q:F.2.5.given]], FORMAT, 2.5). Section C and the annex give them. **The guard gives these numbers no word.** Every table of scores and of differences stands under a sentence that says so. The report does not hold one arm against another, or an arm against a rule, in any sentence, and no table is ordered by a score. Under a word of the guard the coordinator's amendment A26 rules (points 14 and 18): [[Q:C.A26.14]]; [[Q:C.A26.14b]]; and [[Q:C.A26.18]].

What the word leaves open, and what the fixed texts say comes next, is section H.
