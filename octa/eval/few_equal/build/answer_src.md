# The third few-label experiment: what is a pre-trained start worth when both arms are trained at the same rate?

Folder `eval/few_equal/build/`. Rules: `addendum.md`, fixed 4 December 2026, 07:56:09 UTC, SHA-256 `<<SHA>>`, in every record. Records: `runs/`. Full tables: `results.md`, `results.json` (by `code/fe_tables.py`). Second computation and audit: `check.json` (by `code/fe_check.py`); the second builder's own computation: `second.json` (by `code/fe_second.py`). Log: `log.md`. Every table below and the whole of section 5 are set in by code from those files (`code/fe_answer.py`); a point is 0.01 of a score. Two builders wrote this, one after the other (section 0 says who did what).

Four things stand beside every number here. (0) **Every start is one draw of its simulated set** (note of the coordinator, 11:22 UTC): a difference between two simulated starts is a difference between one draw of each, no ranking of the sets is drawn from it, and the size of "start minus scratch" may hang on the draw of the start, which this experiment does not measure. (1) **This experiment was designed after the numbers of two earlier experiments were seen** (the first few-label test, `eval/few_dev/`, and the experiment on its difference of rates, `eval/few_rate/`), and it is scored on the same validation images, with the same draws and the same starts: it is a third look with the arms completed, not an independent replication. (2) **Validation parts only**: nothing was confirmed on a test part, and no test part was opened, read, listed or scored. (3) **The validation part of OCTA-500 is clean for the project's pictures; those of ROSE-1 and Giarratano are not** (marked ‡ on a set of the project: the renderer's AngioVue numbers were fitted on all 30 scans of the ROSE-1 training folder and the stroke of its `all` label on Giarratano regions 1 to 30, training and validation parts alike; passed on from the first addendum, not checked by either builder).

<<SECTION0>>

## 1. The question

The first few-label test trained from scratch at a learning rate of 0.002 and continued a pre-trained network at 0.0003, for the same number of steps (500 / 600 / 1,000 for k = 1 / 5 / 20 real labelled images). The second experiment showed that this difference of rates is by itself worth about a point of Dice at twenty labels on ROSE-1 superficial and Giarratano, and several points with one Giarratano label in the other direction. The few-label gains of the first test on OCTA-500 (2.5 and 1.6 points with one and five labels for the project's set `g1lumen_units_inner`; the earlier simulator of Kreitner et al. 2024 nearly as much) were differences between a start at 0.0003 and training from scratch at 0.002. Nobody had measured them with both arms at the same rate, and only one training of each start had been used.

**The question: with one, five and twenty real labelled images, what is a pre-trained start worth when both arms are trained at the same rate, first of all on OCTA-500 (3 mm, large vessels), the one test whose validation part is clean for the project's pictures? Is a network pre-trained on the project's simulated eyes a better start than training from scratch at the same rate, and a better start than the earlier simulator or than random curves?**

## 2. The rules (addendum.md; fixed before the first training of this experiment)

- **Unchanged from the first test**: the tests, the scored images (the validation parts alone: OCTA-500 eyes 10441 to 10450, ROSE-1 `train_26` to `train_30`, Giarratano regions 22 to 30), the draws 0 to 2 (the same k images), the seed (100 + draw: every arm of a draw sees the same windows), the network (the small U-Net, 118,305 parameters), the steps, windows, batch, augmentation, loss, optimiser and schedule, the threshold from the k training images, the wider grid, the check for a ceiling. The guards are the first test's file, byte for byte. No trained network is written to disk.
- **Start crossed with rate.** `fast`: every arm at 0.002. `slow`: every arm at 0.0003. For every cell (test, k, draw): training from scratch at both rates and every start at both rates. The first test's own arms (scratch at 0.002; a start's first training at 0.0003) are two of these and were made again here, so that every difference that is read is formed between two records of this experiment.
- **Two trainings of every set on OCTA-500.** The first test started from the saved network of pre-training seed 0 of each simulated set; the saved network of seed 1 of the same set (made earlier by the harness's own pre-training on the same pictures) is the second training. No network was pre-trained by this experiment. The stroke-label form of the earlier simulator (`kreitnerstroke`) is a further arm with ONE training.
- **The reading of one cell** is the first test's rule with its floor, computed by the first test's own function: a paired difference on the same draw reads **up** or **down** only if the three draws have one sign, the mean is above their spread and not under 0.010 of Dice, and the wider threshold grid gives the same; otherwise **nothing**. With three draws and no true difference a cell passes "one sign, mean above spread" in 21 of 100 cases.
- **Two trainings**: a set reads up (down, nothing) against scratch at a rate only if both of its trainings do; otherwise "the two trainings differ". **Two rates**: a set **helps** (or **costs**) at a k only where both equal-rate readings say so; both nothing is **no difference shown**; readings that differ are **it depends on the rate**, with both numbers; trainings that differ are **it depends on the training**. The same for a set against another set at the same rate (every pairing of their trainings must agree). **Over k**: carried when the statement holds at two or more of the three k and its opposite at none.
- **Beside every reading**: the per-draw values, the range of the mean when one validation image is left out (THIN: an up or down that falls under the floor or changes sign without one image; NEAR THE FLOOR: a nothing with one sign and a mean above its spread that reaches the floor without one image), and what the two trainings of the set lie apart.
- **No rate is chosen by a validation score.** The one thing a rate may be chosen by, the score on the k training images, is used for one column that was fixed beforehand, "chosen on the k images": every arm at the rate whose run scores higher on its own k training images. It is not an equal-rate comparison and never makes "helps" or "costs".
- **The first test's unequal difference** (a start at 0.0003 minus scratch at 0.002) is made again and stands beside the two equal-rate differences; it is not a reading of this experiment about a start.
- **The budget and the cut**: 180 minutes of jobs; the blocks in the order (a) OCTA-500, k = 1, 5, 20, first trainings; (b) the second trainings; (c) the stroke-label arm; (d) ROSE-1 superficial and Giarratano: k = 5 whole and the slow arms at k = 1. A block is started only if its planned minutes fit into the budget.

## 3. How it ran

<<RAN>>

## 4. The tables

Full tables with every per-draw value, both grids, thresholds, the score on the trained images, the end loss and the marked share: `results.md`. A cell reads: mean ± SD over the three draws (draw 0 / 1 / 2) [the range of the mean when one validation image is left out] → the reading.

### 4.1 OCTA-500 before any real label (k = 0)

<<BLOCK octa500_3m | Before any real label>>

### 4.2 OCTA-500: what the rule says of every set at every k (the statements at a glance)

In brackets: the mean difference to scratch of each training (training 1 ; training 2) with both arms at 0.002 and with both at 0.0003, and the reading of the set at that rate.

<<OVERVIEW octa500_3m>>

### 4.3 OCTA-500, k = 1

Start by rate (means over the three draws; t1 and t2 are the two trainings of a set; the form is that of the table F6.3 of the second experiment's check, with the reading beside every difference that the rule reads; the row 'more than it gives scratch', with its per-draw values, is a description):

<<BYRATE octa500_3m 1>>

<<BLOCK octa500_3m | k = 1>>

### 4.4 OCTA-500, k = 5

<<BYRATE octa500_3m 5>>

<<BLOCK octa500_3m | k = 5>>

### 4.5 OCTA-500, k = 20

<<BYRATE octa500_3m 20>>

<<BLOCK octa500_3m | k = 20>>

### 4.6 OCTA-500 over k

<<BLOCK octa500_3m | Over k>>

### 4.7 ROSE-1 superficial (‡: the validation part is NOT clean for the project's pictures; ONE training per set)

This experiment ran k = 5 whole there (training from scratch and the first test's four starts, at both rates: 30 trainings) and, at k = 1, training from scratch at 0.0003 alone (3 trainings); the first test's four starts at 0.0003 at k = 1 were not made again (cut by the budget rule, section 3). What the rule says of every set at k = 5:

<<OVERVIEW rose1_svc>>

<<BLOCK rose1_svc | Before any real label>>

k = 5:

<<BLOCK rose1_svc | k = 5>>

The means at k = 5 in points of Dice (a description; one draw of each set):

<<DESCRIBE rose1_svc>>

k = 1: one arm of this experiment, training from scratch at 0.0003 (the whole block is in `results.md`; nothing is read from one arm):

<<ARM rose1_svc 1 scratch slow>>

Start by rate at k = 1, 5 and 20: this experiment (E3) beside the first test (E1) and the second experiment (E2). At k = 5 every number is this experiment's. At k = 1 one mean is (training from scratch at 0.0003); at k = 20 none is: there the table sets the two earlier experiments' records side by side in the same form (it is the table F6.3 of the second experiment's check). Every difference between records of two experiments is marked † and is a description, with the reading that the same criteria would give; nothing of this experiment is pooled with the others.

**Start by rate, k = 1**

<<BLOCK rose1_svc | Start by rate, k = 1>>

**Start by rate, k = 5**

<<BLOCK rose1_svc | Start by rate, k = 5>>

**Start by rate, k = 20**

<<BLOCK rose1_svc | Start by rate, k = 20>>

### 4.8 Giarratano (‡: the validation part is NOT clean for the project's pictures; ONE training per set)

This experiment ran k = 5 whole there (training from scratch and the first test's four starts, at both rates: 30 trainings) and nothing at k = 1 (cut by the budget rule, section 3). What the rule says of every set at k = 5:

<<OVERVIEW giarratano>>

<<BLOCK giarratano | Before any real label>>

k = 5:

<<BLOCK giarratano | k = 5>>

The means at k = 5 in points of Dice (a description; one draw of each set):

<<DESCRIBE giarratano>>

Start by rate at k = 1, 5 and 20: this experiment (E3) beside the first test (E1) and the second experiment (E2). At k = 5 every number is this experiment's. At k = 1 and at k = 20 NO number is this experiment's: the two tables set the earlier experiments' records side by side in the same form (at k = 20 it is the table F6.3 of the second experiment's check; at k = 1 the arm from scratch at 0.0003 is missing, it was cut there and here). Every difference between records of two experiments is marked † and is a description; nothing of this experiment is pooled with the others.

**Start by rate, k = 1**

<<BLOCK giarratano | Start by rate, k = 1>>

**Start by rate, k = 5**

<<BLOCK giarratano | Start by rate, k = 5>>

**Start by rate, k = 20**

<<BLOCK giarratano | Start by rate, k = 20>>


## 5. THE READING: what the tables say by the rule that was fixed beforehand, and nothing more

Every sentence of this section is set in by code (`code/fe_answer.py`): a fixed form of words for one outcome of sections 4.4 to 4.8 and 5 of the addendum, filled with the numbers of `results.json`. The forms of words were fixed by the first builder before it had read any number of a variant. Two changes were made afterwards (section 8). (1) By the first builder, on the coordinator's note of 11:22 UTC: the words "(one draw of each set)" in every sentence about two simulated starts, and the two sentences in the headings that say what one draw means. (2) By the second builder between 14:09 and 14:30 UTC, after it had seen the tables: four forms were ADDED for outcomes that the first builder's forms left unworded (the rate effect on a test of which one k was run at both rates; the sentence that section 5 of the addendum fixes for a rate effect that reads; the last item of section 5, what the second experiment's check wrote, held against five labels on ROSE-1 superficial and Giarratano; a k at which training from scratch was run and no start, which the budget rule made of k = 1 on ROSE-1 superficial), and the heading on one draw now names the test on which the note measured it. No form was changed for a result, and no sentence here is chosen by a builder: each follows from a reading that `results.json` holds.

<<READING>>

<<AFTER>>
