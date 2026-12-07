## THE GUARD 'TRAINED OUT'

This section is the centre of the report. The guard gave every row its word.

### What the guard asks

A network that is still learning cannot be held fairly against another network. If two networks are compared after the same number of steps, the gap between them may only show how far each has come. So the rule asks, before it reads any difference: has each network finished learning?

It asks it in this way. Each arm is trained a second time, as seed 0 again with the same data, but with twice the steps. This second run is the twin. Both runs are then measured on the same fixed set of 64 windows of the arm's own training volumes. If the twin's loss is clearly lower, the first run had not finished.

The protocol's words (4.2):

> [[Q:P.trainedout1]]

> [[Q:P.trainedout2]]

So the guard reads one number for an arm: the loss of the twin over the loss of seed 0, the ratio. The arm is trained out when the ratio is 0.95 or more: when twice the steps bought a fall of the loss of 5 % at most. What the loss is, addendum 2 says (1.6): [[Q:A2.1.6]]

The guard reads the training side alone: [[Q:P.trainedout5]] Nothing of the threshold eye 6006 and nothing of the test eyes 6007 and 6008 enters it.

One thing the text says shortly. It names the line for 2,000 steps. Of 4,000 steps it says only this: [[Q:P.trainedout4b]] The queue held the twin of 8,000 steps to the same line, against the run of 4,000 steps of seed 0. A third hand that computed the guard again from the fixed texts read it the same way before it opened a record, and knows no other reading (`report/third.json`).

### Why the guard stood before any training

An earlier experiment of this project, in two dimensions, could not be read for this very reason. The coordinator's amendment A10, written on 5 December 2026 at 01:20 UTC, says: [[Q:C.A10.E35]] It therefore asks: [[Q:C.A10.every]].

The protocol took this up and fixed the line before anything was trained: [[Q:P.head.fixed]] (protocol, its head; fixed at 02:23 UTC on 5 December 2026). The queue started at 13:05 UTC on the same day.

The protocol also said beforehand what it did not know about the line (section 11, 'Not checked'): [[Q:P.notchecked.line]] The report quotes this as a limit that was written before any training. It does not argue that the line was too strict or too lax, and the word stands as the rule gives it.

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

- **Arm R**, which every row reads, lies below the line both times: 0.947398 at 2,000 steps and 0.947412 at 4,000 steps. Each lies 0.0026 below the line. Each time twice the steps still bought a fall of the loss of 5.26 %, where the line allows 5 %. For the word to turn, the twin's loss would have had to be 0.27 % higher, at either number of steps.
- **Arm H** lies above the line at 2,000 steps (0.961908) and below it at 4,000 steps (0.944184).
- **Arms N, Z and X** lie below the line at 2,000 steps and above it at 4,000 steps. Z at 4,000 steps is the nearest of all 14 ratios: 0.950522, which is 0.000522 above the line. No row's word rests on it: the one row that reads Z, S3, reads R as well.
- **Arms R0, 2D-V and 2D-P** lie above the line at 2,000 steps, and 2D-V at 4,000 steps too.

No ratio lies within 0.0005 of the line. The losses stand in the file with sixteen digits, so no word hangs on the last digits of a loss. No file says why a ratio is what it is, and the report offers no cause.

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
