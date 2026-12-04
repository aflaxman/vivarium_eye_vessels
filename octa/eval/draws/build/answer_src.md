# After a few real labels, does it still matter which draw of a simulated training set a network was pre-trained on? (E27d)

Stage `octa/eval/draws/build`, 4 December 2026, 11:26 UTC to @@END@@ UTC. Rules: `addendum.md` (fixed 11:45 UTC, SHA-256 `@@SHA@@`, in every record). Records: `runs/`. Every number of every cell: `results.md`, `results.json` (by `code/dr_tables.py`); the second computation: `check.json` (by `code/dr_check.py`); a third: `recount.json` (by `code/dr_recount.py`). Log with its clock times: `log.md`. Two builders, both AI models: the first (11:26 to about 13:54 UTC, when the worker of the session was restarted and it was cut) fixed the rules, wrote the code and started the queue; the second (from 13:59 UTC) waited for the queue, computed the tables a third time and wrote the sentences of this answer that hang on a result. No test part was opened, read, listed or scored: the scored images are the ten validation eyes of OCTA-500 3 mm (10441 to 10450), the labelled images come from its training part. OCTA-500 is a provisional copy (protocol, section 11); about a fifth of its eyes are diseased. This is a further experiment with rules of its own; its records are not pooled with those of the three few-label experiments or of the tree experiment, which stand as they are.

## In short

@@SHORT@@

## 1. The question

The check of the tree experiment found this morning that one simulated training set is one draw: with the same 24 eyes and the same trees, drawing the capillary bed and the noise again moved the score of a network trained on simulated pictures alone by 0.003 to 0.004 of Dice on the validation part of OCTA-500, and the scatter between trainings of one set does not show it. The three few-label experiments compare starts that were each pre-trained on one draw of its set.

So: after a network is trained further on one, five and twenty real labelled images, how far do two starts lie apart that were pre-trained on TWO DRAWS OF ONE SET (the same eyes, the same trees, the capillaries and the noise drawn again), beside what two trainings of one draw lie apart, beside the floor of the few-label tables, and beside the differences between kinds of starts that those tables read? If a new draw moves the score after k labels by as much as the kinds of starts differ, no ranking of simulated sets can be read from one draw each; if the labels wash the draw out, it can.

## 2. The rules, and what had been seen before they were fixed

**Designed after numbers were seen.** The rules were written after the tree experiment, its check and the first few-label test were known: the scores of the eight saved networks with no label (U 0.8663, 0.8664, 0.8697; null 0.8714, 0.8715, 0.8719; earlier set 0.8737, 0.8764), the check's tables (null minus U +0.0041 and +0.0034 on OCTA-500 in its two readings), and the first test's 45 OCTA-500 trainings (what its kinds of starts differ by: table 6). So it was known that with no label the re-draw is under the floor of 0.010 on this test. The validation images, the draws of the labelled images, the steps and the two rates are the first test's: a further look at the same ten images, not a replication. The third few-label experiment's tables and records were not seen (its queue was running); one of its records was read by the planted test, for that alone.

**Fixed before the first training** (addendum 11:45:38 UTC; first training 11:53:59 UTC):

- **Arms**: training from scratch; three networks pre-trained on the set U of the tree experiment (the engine as it is, eyes 6501 to 6524); three pre-trained on the null set of the check (the same eyes and trees, the bed and the noise drawn again); two pre-trained on the earlier set of the same recipe on other eyes (6301 to 6324). Every arm at 0.002 and at 0.0003; k = 1, 5, 20 with the first test's steps (500 / 600 / 1,000), images, seeds, windows and threshold rule; its three draws of the labelled images. 162 trainings in nine blocks, in the order of what is kept if the budget of 150 minutes forces a cut.
- **The reading**, for every k and rate: D = null minus U (the mean over the trainings of each set and over the three draws of the labelled images), with every single value and its range when one validation image is left out; W = the largest difference between two trainings of one draw (all pairs within U, all within null). The draws **differ** only where the three draws of the labelled images give D one sign, |D| is larger than W, and |D| is not under 0.010; otherwise **no difference that can be read**. **After k labels** the draws differ only where both rates say so. The earlier set is described by the same numbers and is not part of the rule. Each set against scratch at the same rate, by the first test's rule, stands beside it.
- **What follows from each outcome** was written down too (addendum, section 5), with the sentence that one pair of draws cannot give the scatter between draws, only whether a difference of this size is there in this pair.
- **Descriptions** that would be given whatever came out (seed by seed; the share of the no-label difference that is left; a Welch test of the per-training means; a rough count of draws): addendum 4.7. None makes a word.

**Are the eight saved networks of one recipe?** By every number their records give, yes: 2,000 steps at 0.002, batch 4, windows of 96 px, 87 training and 9 threshold pictures, one thread, the harness's U-Net. They differ in who called the harness (the tree builder's code; the check's direct calls; the harness's own development mode), and only U's records carry checksums of the code (the harness's files as they lie now; those files have not changed since 3 December 06:27, before all eight trainings). **What the two draws differ in beside the capillaries and the noise** (the account of the tree experiment's check, passed on unverified: neither builder of this stage measured it again): the null set also re-draws the traits that the bed generator adds to an eye (layer thicknesses and the like), and with the pictures the nine threshold pictures; its large-vessel label agrees with U's by a Dice of 0.97, not 1; and it was trained by another caller of the harness some hours later. Addendum, sections 2.3 and 2.4.

## 3. What was run

@@RUN@@

@@NOT_RUN@@ The queues took turns job by job: with the third few-label experiment's queue until that one ended (14:25:51 UTC), and from about 14:46 UTC with another queue that trains (by its time and its place, the checker of that experiment). This queue started no job while a queue with priority was alive or while another process had PyTorch loaded, and gave the turn back after each of its jobs; so the clock ran longer than the budget. It was started once and never a second time.

Before the blocks: the planted tests (`tests_out/results.json`; 22 + 37 + 12 checks without PyTorch under the fixed text, 28 + 37 with PyTorch as the queue's first job, 23 of the tables on made-up records): the guards refuse a test part and a validation image in training; a record under another addendum is refused; each of the eight saved networks loads and no two are the same. Block z: each of the eight networks, read with no label by this copy of the code, gives the scores of its own record again, image for image (largest difference 0). The planted cell (training from scratch at 0.002, k = 5, draw 0) is the third experiment's record of that cell and the first test's, number for number, with the loss of every step. @@MADE_AGAIN@@

The code (`code/`): `fd_guards.py`, `fd_machine.py` and `fd_tables.py` are the first test's files byte for byte (same SHA-256 in the first test's folder, in the third experiment's and here). `fd_core.py`, `fd_plan.py`, `fd_paths.py` and `fd_run_one.py` are copies of the third experiment's files, changed for this experiment; the originals are kept in `code/third_experiment_originals/` (they are the third experiment's files as they lie now) and what was changed, line by line, is in `logs/diff_fd_core.txt`, `diff_fd_plan.txt`, `diff_fd_paths.txt` and `diff_fd_run_one.txt`: a start is a named saved network given by its file, its set, its SHA-256 and its record; three forms of record for the readings with no label; the name of the stage and of the function. Not changed: the call of the harness's training, the draw of the labelled images, the seed 100 + draw, the windows, the threshold rule, the scored images, the wider grid, the output check, every guard. The queue (`dr_queue.py`), the table maker, the two further computations, the planted tests and the makers of the addendum and of this answer are new.

No network that saw a real label was written to disk (no file that could hold a network lies under `eval/draws/`). No network was pre-trained and nothing was rendered.

## 4. The tables

@@TABLES@@

The second computation (`code/dr_check.py`: separate code, plain JSON, arrays; the rule written a second time): @@CHECK@@. @@RECOUNT@@ Every per-draw value, threshold and score on the wider grid: `results.md`.

## 5. The reading: what the tables say by the rule that was fixed beforehand, and nothing more

@@READING@@
@@READING_MORE@@

## 6. A description: what I would add (not a reading)

@@DESCRIPTION@@

## 7. What the experiment cannot say

- **One pair of draws.** It says whether a difference of this size is there between these two sets; it does not give the scatter between draws, and it cannot show that a draw never matters. A third draw may lie farther off or nearer.
- **Three draws of the labelled images.** They show a direction, not a size; with one label a draw is one eye.
- **Ten validation images**, of a provisional copy in which about a fifth of the eyes are diseased. The range without one image is given; what other images would do is not known.
- **One small network** (118,305 parameters). A larger one may keep more of what it was pre-trained on, and with it more of the draw.
- **One test.** On ROSE-1 deep the same re-draw moved the score with no label by 8 points of cl-F1, twenty times what it moved here. Nothing here says what labels do to that, and nothing is said about Giarratano or ROSE-1 superficial.
- **A null set that re-draws more than the capillaries**: the traits that the bed generator adds to an eye, the noise and the threshold pictures too, and a label that is 0.97 U's. What is measured is a re-draw of all of these together.
- **Two rates and the first test's steps**; no rate between them, no longer training.
- **Two starts of one kind.** Both draws are of the project's own set with the label cut by lumen. Whether a re-draw of the earlier simulator's set, or of a set with another label rule, moves a score as little is not known.
- **Not the test parts.** Whatever this shows is to be confirmed once, on the test parts, with rules fixed first.

## 8. What was changed after a number of this experiment was seen

@@CHANGED@@

## 9. For the owner, in plain words

@@OWNER@@
