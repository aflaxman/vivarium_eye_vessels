# The third few-label experiment: what is a pre-trained start worth when both arms are trained at the same rate?

Folder `eval/few_equal/build/`. Rules: `addendum.md`, fixed 4 December 2026, 07:56:09 UTC, SHA-256 `0bbb0227df0e2b64f8dcc6e97d91eaeacb7d30609126f7e50f2cd8149d365c3d`, in every record. Records: `runs/`. Full tables: `results.md`, `results.json` (by `code/fe_tables.py`). Second computation and audit: `check.json` (by `code/fe_check.py`); the second builder's own computation: `second.json` (by `code/fe_second.py`). Log: `log.md`. Every table below and the whole of section 5 are set in by code from those files (`code/fe_answer.py`); a point is 0.01 of a score. Two builders wrote this, one after the other (section 0 says who did what).

Four things stand beside every number here. (0) **Every start is one draw of its simulated set** (note of the coordinator, 11:22 UTC): a difference between two simulated starts is a difference between one draw of each, no ranking of the sets is drawn from it, and the size of "start minus scratch" may hang on the draw of the start, which this experiment does not measure. (1) **This experiment was designed after the numbers of two earlier experiments were seen** (the first few-label test, `eval/few_dev/`, and the experiment on its difference of rates, `eval/few_rate/`), and it is scored on the same validation images, with the same draws and the same starts: it is a third look with the arms completed, not an independent replication. (2) **Validation parts only**: nothing was confirmed on a test part, and no test part was opened, read, listed or scored. (3) **The validation part of OCTA-500 is clean for the project's pictures; those of ROSE-1 and Giarratano are not** (marked ‡ on a set of the project: the renderer's AngioVue numbers were fitted on all 30 scans of the ROSE-1 training folder and the stroke of its `all` label on Giarratano regions 1 to 30, training and validation parts alike; passed on from the first addendum, not checked by either builder).

## 0. In short

**Who wrote this.** Two builders. The first (07:40 to 13:54 UTC) fixed the rules, made the copy of the code, ran the planted tests, started the queue and drafted this answer for OCTA-500; it was cut together with the session's worker at about 13:54, while the queue went on by itself. The second (from 14:00) changed no rule, no file that decides a number and no training: it waited for the queue to end by its own budget rule, held the draft's numbers against a computation of its own (`code/fe_second.py`), reworded the sentences of the draft that said more than the rule, and wrote the parts on ROSE-1 superficial and Giarratano, the description and the paragraph for the owner. Both had seen numbers of this experiment when they wrote; section 8 lists what each changed after seeing them.

OCTA-500 first (the validation part that is clean for the project's pictures; Dice on its 10 validation eyes; 180 trainings: scratch and nine saved networks, at 0.002 and at 0.0003, for k = 1, 5, 20 and three draws). The statements are the rule's (section 5); differences are in Dice, training 1 ; training 2 of a set. Every start is one draw of its simulated set.

- **This copy of the code gives the first test's numbers.** All 45 cells of OCTA-500 that the first test also holds (training from scratch at 0.002; the first training of a start at 0.0003) are its records again, field for field, and so are all 15 of ROSE-1 superficial and all 15 of Giarratano at five labels. The arms that the first test lacked stand beside its own.
- **The rate by itself.** Training from scratch at 0.002 ends above training from scratch at 0.0003 by 0.0166, 0.0112 and 0.0102 with one, five and twenty labels (each reads up; the last two are THIN: without one validation image the mean falls to 0.0096 and 0.0091). By section 5 of the addendum the first test's unequal differences on OCTA-500 (a start at 0.0003 minus scratch at 0.002) hold a rate effect of that size at each k: each is, draw by draw, (start minus scratch with both at 0.0003) plus (scratch at 0.0003 minus scratch at 0.002).
- **One label: every set HELPS, at both rates and for both trainings; random curves too.** Start minus scratch with both at 0.002, and with both at 0.0003: `g1lumen_units_inner` +0.0277 ; +0.0305 and +0.0416 ; +0.0430. `g1_units_inner` +0.0228 ; +0.0244 and +0.0309 ; +0.0325. The earlier simulator +0.0259 ; +0.0265 and +0.0342 ; +0.0330; its stroke-label form (one training) +0.0265 and +0.0326. Random curves +0.0200 ; +0.0258 and +0.0195 ; +0.0235. The gains that the first test read with one label (+0.0250, +0.0143, +0.0176, made again here) hold at equal rates; where it read nothing for random curves (+0.0029), they help.
- **Five labels: the two sets of the project and the earlier simulator HELP** (`g1lumen_units_inner` +0.0215 ; +0.0221 at 0.002 and +0.0275 ; +0.0282 at 0.0003; `g1_units_inner` +0.0148 ; +0.0174 and +0.0177 ; +0.0181; the earlier simulator +0.0209 ; +0.0224 and +0.0237 ; +0.0229; its stroke-label form +0.0208 and +0.0209). The gains that the first test read with five labels for `g1lumen_units_inner` (+0.0164) and the earlier simulator (+0.0125) hold at equal rates; for `g1_units_inner` it read nothing (+0.0065). Random curves: up at 0.002 (+0.0172 ; +0.0221), and at 0.0003 its two trainings differ (+0.0088, nothing, NEAR THE FLOOR ; +0.0139, up): **it depends on the training**.
- **Twenty labels: no set helps.** `g1lumen_units_inner` and the earlier simulator: **it depends on the rate** (nothing at 0.002: +0.0068 ; +0.0080 and +0.0083 ; +0.0084; up at 0.0003: +0.0116 ; +0.0143 and +0.0131 ; +0.0120). `g1_units_inner`, random curves and the stroke-label form: **no difference shown** (+0.0026 to +0.0087 at 0.002; +0.0000 to +0.0097 at 0.0003). The cost that the first test read for random curves at twenty labels (-0.0102, down, THIN, made again here) is, part for part, +0.0000 against scratch at the same rate and -0.0102 of the rate.
- **Over k**: "helps" is carried for the two sets of the project, for the earlier simulator and for its stroke-label form (k = 1 and 5); for random curves it stands at one k only. By rule 7 none of these gains speaks for a better use of labels: none is there at twenty labels, and none is above 0.040 at both rates; no more than a saving of training time can be read.
- **Between two simulated starts (ONE DRAW OF EACH SET; no ranking is drawn) no statement is carried.** A set of the project against the earlier simulator: no difference shown at five and twenty labels for both sets and at one label for `g1_units_inner`; at one label `g1lumen_units_inner` "depends on the training" (at 0.0003 three pairings of trainings read nothing and one reads up, THIN: +0.0074 to +0.0101; at 0.002 +0.0012 to +0.0046). Against random curves: at 0.0003 `g1lumen_units_inner` reads up in all four pairings with one label (+0.0181 to +0.0235) and with five (+0.0136 to +0.0194); at 0.002 it reads nothing with five and twenty and in three of four pairings with one. So by the rule: "it depends on the rate" at five labels, "it depends on the training" at one and at twenty; over k the readings at 0.0003 alone are carried and those at 0.002 are not, which the addendum calls "carried at 0.0003 only", never "a better start". `g1_units_inner` against random curves: "it depends on the training" at one label (at 0.0003 two of four pairings read up), no difference shown at five and twenty. The stroke-label form of the earlier simulator against its authors' labels: no difference shown at any k (-0.0034 to +0.0005).
- **The rate that the k training images choose** is 0.002, for every arm in every draw of OCTA-500 (90 of 90), so the column "chosen on the k images" is the 0.002 column throughout. (A description: 0.002 is also the higher of the two on the validation part in 89 of 90 arm-draws.)
- **ROSE-1 superficial, five labels (‡: the validation part is not clean for the project's pictures; ONE training per set): no difference shown for any of the four starts.** Start minus scratch with both at 0.002, and with both at 0.0003: random curves +0.0051 and +0.0027; the earlier simulator +0.0078 and +0.0097 (NEAR THE FLOOR); `g1s_units_svc` ‡ -0.0001 and -0.0076; `r2_units_all_svc` ‡ +0.0041 and +0.0052. The rate by itself reads there: training from scratch at 0.002 ends 0.0123 above training from scratch at 0.0003 (up; [Left out of this copy: the range without one picture of ROSE-1.] without one image), so by section 5 of the addendum the first test's differences at five labels hold a rate effect of that size: the cost that it read for `g1s_units_svc` (-0.0198, down, made again here) is, part for part, -0.0076 against scratch at the same rate, which reads nothing, and -0.0123 of the rate. Between two starts (one draw of each set): `g1s_units_svc` against the earlier simulator, against random curves and against `r2_units_all_svc` "depends on the rate" (nothing at 0.002: -0.0079, -0.0052, -0.0041; down at 0.0003: -0.0173, -0.0103 THIN, -0.0128); the other three pairs: no difference shown.
- **Giarratano, five labels (‡; ONE training per set): two starts "depend on the rate", two show no difference.** With both arms at 0.002 nothing reads (start minus scratch -0.0027 to +0.0052). With both at 0.0003 `g1_sprouts_svc` ‡ reads up (+0.0392; per draw +0.0531 / +0.0031 / +0.0615) and random curves read up, THIN (+0.0136); the earlier simulator (+0.0206) and `g1_units_svc` ‡ (+0.0204) read nothing, because one draw of the three has the other sign. The rate by itself reads nothing for any arm (scratch +0.0090, under the floor; the four starts +0.0005 to -0.0252, the draws disagreeing in sign). The k training images choose 0.002 for every arm in every draw, so with the rate chosen on them nothing reads. Between two starts (one draw of each set): `g1_sprouts_svc` against the earlier simulator and against random curves, and `g1_units_svc` against `g1_sprouts_svc`, "depend on the rate" (nothing at 0.002: +0.0078, -0.0001, -0.0028; read at 0.0003: +0.0186 up, +0.0256 up, -0.0188 down); the other three pairs: no difference shown. The first test read nothing at five labels there; its four differences, made again, read nothing.
- **ROSE-1 superficial, one label: training from scratch at 0.0003, and nothing else** (the one block of k = 1 that the budget rule let in; no start was run at k = 1 here, so no difference is formed inside this experiment and nothing is read): Dice 0.7343 ± 0.0024 (0.7333 / 0.7325 / 0.7370). Set beside the earlier experiments' records († descriptions, addendum 4.11): training from scratch at 0.002 is 0.0095 above it (by the same criteria nothing, NEAR THE FLOOR), and the first test's four starts at 0.0003 are +0.0007, +0.0084, -0.0095 (`g1s_units_svc` ‡; NEAR THE FLOOR) and +0.0044 away from it: none would read. The cost that the first test read for `g1s_units_svc` with one label (-0.0190) is in two equal parts -0.0095 against scratch at the same low rate and -0.0095 of the rate.
- **Cut by the budget rule of the addendum** (section 3): training from scratch at 0.0003 with one label on Giarratano (3 trainings) and the first test's four starts at 0.0003 with one label, made again, on both tests (24 trainings): 27 of the 270 planned trainings. The queue ended at 180.2 minutes of jobs. Nothing is said here about one label on Giarratano.
- **What was changed after numbers were seen** (section 8): words of the answer (the coordinator's note of 11:22, "one draw of each set"; the second builder's rewording of sentences that said more than the rule), display lines of the table maker and of the answer generator, a computation of the second builder's own, and scripts for the machine; no number, no reading, no rule of the addendum, no training.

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

- **The copy of the code.** `code/` holds copies of the second experiment's copies of the first test's modules. `fd_guards.py`, `fd_machine.py` and `fd_tables.py` are the first test's files, byte for byte. Changed, line by line in `logs/diff_*.txt`: `fd_paths.py` (the folder), `fd_plan.py` (the two variants are the two rates; a start is a named saved network with its seed and SHA-256; a block of readings), `fd_core.py` (the check of the two variants against the harness's constants; the file of a start; the first test's reading before any label is back), `fd_run_one.py` (the kind `zero`), `fd_queue.py` (the planted jobs, the budget, the turns). The call that trains is the harness's own `train.run_and_score()`, untouched: the number of steps and the rate are its only arguments that a variant changes.
- **The planted tests before the queue** (the first builder's; not run again by the second, as the coordinator's note of 13:57 asked): 147 of 147 checks in six sections before the first block of the queue; `tests_out/results.json` now holds 148 of 148, because the section of the table maker got a 21st check at 08:06 and was last run by the first builder at 11:28. The guards (the first test's file) refuse 281 planted paths of test parts and of sets outside the experiment, the test part through both doors of the harness for every test, and a validation image, a test image, a subset or another order of the validation part, a shared unit and a pixel-identical picture in a run. The real function refuses, before any training (the training function is replaced by one that raises if it is called): a record made under another addendum; cells, variants, draws, k, tests and starts that the plan does not have; a validation image and a test identifier planted as a draw; a saved network with another SHA-256; a second training that is named by the first one's SHA-256. The nine saved networks on OCTA-500 load with every key (118,305 parameters); the second training of each of the four sets is another file and another network than the first (32 of 32 tensors differ; outputs on one real training picture differ by up to 0.77 to 0.92). The table maker gives the answers that were worked out by hand on 180 hand-made records (every statement of the addendum planted and found). And three cells with the first test's constants, trained under this addendum, are the first test's records, 34 fields each, number for number (OCTA-500, k = 1, draw 0, from scratch at 0.002: Dice 0.878652; k = 1, draw 0, `g1lumen_units_inner` at 0.0003: 0.891961; k = 5, draw 1, `kreitner` at 0.0003: 0.888797).
- **No pre-training was made.** Each of the four sets on OCTA-500 already had a second saved network (pre-training seed 1, made by the stages that made the first, with the harness's own pre-training on the same simulated pictures: 2,000 steps at 0.002). The first test had used seed 0 of each (`init_weights.pretraining_seed` = 0 in its 40 pre-trained OCTA-500 records), so seed 1 is the second training here. Nothing was written into `eval/weights`.
- **The queue.** 243 trainings, 3 jobs of readings and the planted tests with PyTorch: 180.2 minutes of jobs in all (the budget was 180); 0 failed; 0 were ended in their first seconds because another process with PyTorch had started in the same moment, and run again. A training took 28 to 41 s at k = 1, 34 to 52 s at k = 5, 53 to 81 s at k = 20. The largest process: 513 MB. First job ended 2026-12-04 07:57:58 UTC, last 2026-12-04 14:25:46 UTC.
- **What was cut, by the rule of the addendum.** NOT RUN: the block 'd1s giarratano: k=1, scratch at 0.0003' (3 jobs); the block 'd1p rose1_svc: k=1, four starts at 0.0003' (12 jobs); the block 'd1p giarratano: k=1, four starts at 0.0003' (12 jobs). The queue's own words at its end: "THE BUDGET: 180.2 min of jobs so far, the block 'd1s giarratano: k=1, scratch at 0.0003' is planned at 1.4 min, the budget is 180 min; this block and those after it are not run". The jobs took longer than the plan assumed (the planned seconds were the first test's; the machine was busier), so the minutes ran out before the plan did. Nothing was run in another order to mend it, and nothing is said about what was not run.
- **One training at a time, and the turns.** No two trainings ran side by side: no job of this queue was ended for another one, and no record overlaps another in time. One fault of the first builder's in the turns, found and mended by it: the other queue on the machine (`macula/transfer_by_trees`) gives a process named `fd_queue.py` priority and starts nothing while one exists, so this queue's way of giving it a turn (a wait of 30 s after each job) gave it none: from 07:57:54 to 08:02:01 this queue held the machine for four jobs in a row (4 minutes 7 seconds) while the other one waited 250 s. The first builder stopped it, and from 08:03 a small script (`code/fe_turns.py`) ran this queue one job at a time whenever another queue was on the machine, so that the other queue had every second turn. From 08:06 to 08:15 the other queue did not take its turns: it was held by a shell command of its own stage whose text named this queue's file; this one went on after 30 s each time. That queue ended at 09:30; the queue of that experiment's check took turns with this one from 10:06 to about 11:14; and from 11:51 to the end the queue of a further experiment (`eval/draws/build`, started 11:50 by its own log) did, one job each in turn, which is why the last 91 trainings took two hours and a half of the clock.
- **The change of builder.** At about 13:54 UTC the session's worker was restarted and the first builder was cut with it; the machine stayed up, and `code/fe_turns.py` (alive since 08:07) went on running the queue by itself. No job was lost, cut or run twice by it. The second builder started nothing and stopped nothing: the queue ended by itself, by the rule of the addendum.
- **Notes from the coordinator**: two. 11:22 UTC, read by the first builder at 11:26: every start is ONE DRAW of its simulated set; a difference between two simulated starts is stated with the words "one draw of each set" and no ranking is drawn from it; beside "start minus scratch" stands that its size may hang on the draw of the start; nothing further is trained. The words were set into the reading at 11:26 (section 8). 13:57 UTC, read by the second builder at 14:00: the addendum holds as it is; the planted tests are not run again; no second queue is started; when the records are complete, the tables and the answer as the addendum fixes them.

## 4. The tables

Full tables with every per-draw value, both grids, thresholds, the score on the trained images, the end loss and the marked share: `results.md`. A cell reads: mean ± SD over the three draws (draw 0 / 1 / 2) [the range of the mean when one validation image is left out] → the reading.

### 4.1 OCTA-500 before any real label (k = 0)

| saved network | Dice | threshold | marked share | largest difference to its own development record | the first test's reading again |
|---|---|---|---|---|---|
| `nullcurves`, training 1 | 0.6040 | 0.45 | 0.032 | 0 | yes |
| `nullcurves`, training 2 | 0.5873 | 0.45 | 0.031 | 0 | – |
| `kreitner`, training 1 | 0.7869 | 0.55 | 0.078 | 0 | yes |
| `kreitner`, training 2 | 0.7900 | 0.55 | 0.079 | 0 | – |
| `g1lumen_units_inner`, training 1 | 0.8737 | 0.5 | 0.061 | 0 | yes |
| `g1lumen_units_inner`, training 2 | 0.8764 | 0.5 | 0.061 | 0 | – |
| `g1_units_inner`, training 1 | 0.8329 | 0.15 | 0.060 | 0 | yes |
| `g1_units_inner`, training 2 | 0.8322 | 0.15 | 0.061 | 0 | – |
| `kreitnerstroke` | 0.8253 | 0.5 | 0.058 | 0 | – |

### 4.2 OCTA-500: what the rule says of every set at every k (the statements at a glance)

In brackets: the mean difference to scratch of each training (training 1 ; training 2) with both arms at 0.002 and with both at 0.0003, and the reading of the set at that rate.

| set | k = 1 | k = 5 | k = 20 | over k |
|---|---|---|---|---|
| `nullcurves` | **helps** (0.002: +0.0200 ; +0.0258 up; 0.0003: +0.0195 ; +0.0235 up) | **it depends on the training** (0.002: +0.0172 ; +0.0221 up; 0.0003: +0.0088 ; +0.0139 the two trainings differ) | **no difference shown** (0.002: +0.0063 ; +0.0087 nothing; 0.0003: +0.0000 ; +0.0050 nothing) | at one k only |
| `kreitner` | **helps** (0.002: +0.0259 ; +0.0265 up; 0.0003: +0.0342 ; +0.0330 up) | **helps** (0.002: +0.0209 ; +0.0224 up; 0.0003: +0.0237 ; +0.0229 up) | **it depends on the rate** (0.002: +0.0083 ; +0.0084 nothing; 0.0003: +0.0131 ; +0.0120 up) | carried, up |
| `g1lumen_units_inner` | **helps** (0.002: +0.0277 ; +0.0305 up; 0.0003: +0.0416 ; +0.0430 up) | **helps** (0.002: +0.0215 ; +0.0221 up; 0.0003: +0.0275 ; +0.0282 up) | **it depends on the rate** (0.002: +0.0068 ; +0.0080 nothing; 0.0003: +0.0116 ; +0.0143 up) | carried, up |
| `g1_units_inner` | **helps** (0.002: +0.0228 ; +0.0244 up; 0.0003: +0.0309 ; +0.0325 up) | **helps** (0.002: +0.0148 ; +0.0174 up; 0.0003: +0.0177 ; +0.0181 up) | **no difference shown** (0.002: +0.0026 ; +0.0053 nothing; 0.0003: +0.0049 ; +0.0051 nothing) | carried, up |
| `kreitnerstroke` | **helps** (0.002: +0.0265 up; 0.0003: +0.0326 up) | **helps** (0.002: +0.0208 up; 0.0003: +0.0209 up) | **no difference shown** (0.002: +0.0070 nothing; 0.0003: +0.0097 nothing) | carried, up |

### 4.3 OCTA-500, k = 1

Start by rate (means over the three draws; t1 and t2 are the two trainings of a set; the form is that of the table F6.3 of the second experiment's check, with the reading beside every difference that the rule reads; the row 'more than it gives scratch', with its per-draw values, is a description):

| | from scratch | `nullcurves` t1 | `nullcurves` t2 | `kreitner` t1 | `kreitner` t2 | `g1lumen_units_inner` t1 | `g1lumen_units_inner` t2 | `g1_units_inner` t1 | `g1_units_inner` t2 | `kreitnerstroke` |
|---|---|---|---|---|---|---|---|---|---|---|
| validation Dice at 0.0003 | 0.8507 | 0.8702 | 0.8742 | 0.8849 | 0.8837 | 0.8923 | 0.8938 | 0.8816 | 0.8832 | 0.8833 |
| validation Dice at 0.002 | 0.8673 | 0.8874 | 0.8931 | 0.8933 | 0.8938 | 0.8950 | 0.8978 | 0.8901 | 0.8917 | 0.8938 |
| what the higher rate gives | +0.0166 up | +0.0171 up | +0.0189 up | +0.0083 nothing | +0.0102 up | +0.0027 nothing | +0.0041 nothing | +0.0084 nothing | +0.0085 nothing | +0.0105 up |
| more than it gives scratch (per draw; a description) |  | +0.0005 (-0.0073 / -0.0060 / +0.0149) | +0.0023 (-0.0003 / -0.0054 / +0.0127) | -0.0083 (-0.0189 / -0.0103 / +0.0043) | -0.0065 (-0.0188 / -0.0064 / +0.0059) | -0.0139 (-0.0212 / -0.0196 / -0.0008) | -0.0126 (-0.0208 / -0.0165 / -0.0004) | -0.0082 (-0.0128 / -0.0137 / +0.0020) | -0.0081 (-0.0140 / -0.0155 / +0.0051) | -0.0062 (-0.0165 / -0.0094 / +0.0074) |
| start minus scratch, both at 0.0003 |  | +0.0195 up | +0.0235 up | +0.0342 up | +0.0330 up | +0.0416 up | +0.0430 up | +0.0309 up | +0.0325 up | +0.0326 up |
| start minus scratch, both at 0.002 |  | +0.0200 up | +0.0258 up | +0.0259 up | +0.0265 up | +0.0277 up | +0.0305 up | +0.0228 up | +0.0244 up | +0.0265 up |
| the first test's difference (start at 0.0003, scratch at 0.002) |  | +0.0029 nothing | – | +0.0176 up | – | +0.0250 up | – | +0.0143 up | – | – |
| chosen on the k images |  | +0.0200 up | +0.0258 up | +0.0259 up | +0.0265 up | +0.0277 up | +0.0305 up | +0.0228 up | +0.0244 up | +0.0265 up |

Scores (mean ± SD over the draws; draw 0 / 1 / 2):

| arm | at 0.002 | at 0.0003 | thresholds 0.002 / 0.0003 | score on the k trained images 0.002 / 0.0003 | end loss 0.002 / 0.0003 | marked share 0.002 / 0.0003 |
|---|---|---|---|---|---|---|
| from scratch | 0.8673 ± 0.0099 (0.8787 / 0.8606 / 0.8627) | 0.8507 ± 0.0084 (0.8535 / 0.8412 / 0.8574) | 0.5 / 0.5 / 0.5 ; 0.45 / 0.5 / 0.55 | 0.8963 / 0.8782 | 0.2506 / 0.7962 | 0.063 / 0.068 |
| `nullcurves`, training 1 | 0.8874 ± 0.0046 (0.8851 / 0.8843 / 0.8926) | 0.8702 ± 0.0027 (0.8672 / 0.8710 / 0.8724) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.45 | 0.9102 / 0.8882 | 0.1813 / 0.2430 | 0.063 / 0.063 |
| `nullcurves`, training 2 | 0.8931 ± 0.0050 (0.8922 / 0.8887 / 0.8985) | 0.8742 ± 0.0066 (0.8674 / 0.8747 / 0.8805) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.4 | 0.9134 / 0.8893 | 0.1744 / 0.2300 | 0.063 / 0.064 |
| `kreitner`, training 1 | 0.8933 ± 0.0056 (0.8913 / 0.8889 / 0.8996) | 0.8849 ± 0.0051 (0.8850 / 0.8798 / 0.8900) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.6 / 0.5 | 0.9150 / 0.9004 | 0.1698 / 0.1982 | 0.064 / 0.066 |
| `kreitner`, training 2 | 0.8938 ± 0.0064 (0.8930 / 0.8878 / 0.9006) | 0.8837 ± 0.0077 (0.8867 / 0.8749 / 0.8894) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.9159 / 0.8999 | 0.1709 / 0.2011 | 0.064 / 0.066 |
| `g1lumen_units_inner`, training 1 | 0.8950 ± 0.0039 (0.8959 / 0.8907 / 0.8984) | 0.8923 ± 0.0015 (0.8920 / 0.8910 / 0.8939) | 0.35 / 0.4 / 0.45 ; 0.45 / 0.5 / 0.25 | 0.9169 / 0.9094 | 0.1635 / 0.1837 | 0.062 / 0.061 |
| `g1lumen_units_inner`, training 2 | 0.8978 ± 0.0030 (0.8979 / 0.8947 / 0.9008) | 0.8938 ± 0.0020 (0.8936 / 0.8918 / 0.8959) | 0.25 / 0.45 / 0.4 ; 0.35 / 0.5 / 0.3 | 0.9213 / 0.9112 | 0.1580 / 0.1783 | 0.062 / 0.061 |
| `g1_units_inner`, training 1 | 0.8901 ± 0.0009 (0.8911 / 0.8896 / 0.8895) | 0.8816 ± 0.0027 (0.8787 / 0.8840 / 0.8822) | 0.25 / 0.35 / 0.4 ; 0.4 / 0.3 / 0.2 | 0.9116 / 0.8985 | 0.1732 / 0.2024 | 0.061 / 0.060 |
| `g1_units_inner`, training 2 | 0.8917 ± 0.0029 (0.8919 / 0.8887 / 0.8945) | 0.8832 ± 0.0022 (0.8807 / 0.8849 / 0.8841) | 0.4 / 0.4 / 0.3 ; 0.45 / 0.4 / 0.2 | 0.9148 / 0.9010 | 0.1735 / 0.2032 | 0.062 / 0.061 |
| `kreitnerstroke` | 0.8938 ± 0.0050 (0.8939 / 0.8887 / 0.8988) | 0.8833 ± 0.0040 (0.8852 / 0.8787 / 0.8861) | 0.5 / 0.5 / 0.45 ; 0.5 / 0.5 / 0.5 | 0.9155 / 0.8990 | 0.1724 / 0.2077 | 0.063 / 0.064 |

- from scratch at 0.0003: 1 run(s) with a ceiling of the output, 0 validation picture(s) with nothing marked (scores stand as measured).

A saved network minus training from scratch, paired on the draw:

| start | BOTH AT 0.002 | BOTH AT 0.0003 | the first test's unequal difference (start at 0.0003 minus scratch at 0.002) | chosen on the k images |
|---|---|---|---|---|
| `nullcurves`, training 1 | +0.0200 ± 0.0122 (+0.0064 / +0.0237 / +0.0300) [+0.0190 to +0.0211] → **up** | +0.0195 ± 0.0089 (+0.0137 / +0.0298 / +0.0151) [+0.0160 to +0.0211] → **up** | +0.0029 ± 0.0124 (-0.0115 / +0.0104 / +0.0098) [+0.0004 to +0.0057] → nothing (the draws do not agree in sign) | +0.0200 ± 0.0122 → **up** |
| `nullcurves`, training 2 | +0.0258 ± 0.0113 (+0.0135 / +0.0281 / +0.0358) [+0.0242 to +0.0267] → **up** | +0.0235 ± 0.0098 (+0.0139 / +0.0334 / +0.0232) [+0.0204 to +0.0259] → **up** | – | +0.0258 ± 0.0113 → **up** |
| `kreitner`, training 1 | +0.0259 ± 0.0123 (+0.0126 / +0.0283 / +0.0369) [+0.0246 to +0.0265] → **up** | +0.0342 ± 0.0038 (+0.0315 / +0.0386 / +0.0326) [+0.0325 to +0.0353] → **up** | +0.0176 ± 0.0106 (+0.0063 / +0.0192 / +0.0273) [+0.0167 to +0.0186] → **up** | +0.0259 ± 0.0123 → **up** |
| `kreitner`, training 2 | +0.0265 ± 0.0118 (+0.0144 / +0.0272 / +0.0379) [+0.0259 to +0.0273] → **up** | +0.0330 ± 0.0008 (+0.0332 / +0.0336 / +0.0321) [+0.0316 to +0.0337] → **up** | – | +0.0265 ± 0.0118 → **up** |
| `g1lumen_units_inner`, training 1 | +0.0277 ± 0.0095 (+0.0173 / +0.0301 / +0.0358) [+0.0260 to +0.0282] → **up** | +0.0416 ± 0.0071 (+0.0385 / +0.0497 / +0.0366) [+0.0383 to +0.0436] → **up** | +0.0250 ± 0.0101 (+0.0133 / +0.0303 / +0.0313) [+0.0226 to +0.0256] → **up** | +0.0277 ± 0.0095 → **up** |
| `g1lumen_units_inner`, training 2 | +0.0305 ± 0.0099 (+0.0193 / +0.0341 / +0.0381) [+0.0289 to +0.0311] → **up** | +0.0430 ± 0.0066 (+0.0401 / +0.0506 / +0.0385) [+0.0399 to +0.0445] → **up** | – | +0.0305 ± 0.0099 → **up** |
| `g1_units_inner`, training 1 | +0.0228 ± 0.0090 (+0.0124 / +0.0290 / +0.0268) [+0.0213 to +0.0237] → **up** | +0.0309 ± 0.0102 (+0.0252 / +0.0427 / +0.0248) [+0.0276 to +0.0334] → **up** | +0.0143 ± 0.0125 (+0.0001 / +0.0233 / +0.0195) [+0.0119 to +0.0154] → **up** | +0.0228 ± 0.0090 → **up** |
| `g1_units_inner`, training 2 | +0.0244 ± 0.0098 (+0.0133 / +0.0281 / +0.0319) [+0.0235 to +0.0253] → **up** | +0.0325 ± 0.0096 (+0.0273 / +0.0436 / +0.0267) [+0.0302 to +0.0346] → **up** | – | +0.0244 ± 0.0098 → **up** |
| `kreitnerstroke` | +0.0265 ± 0.0105 (+0.0152 / +0.0281 / +0.0361) [+0.0254 to +0.0270] → **up** | +0.0326 ± 0.0045 (+0.0317 / +0.0375 / +0.0287) [+0.0303 to +0.0337] → **up** | – | +0.0265 ± 0.0105 → **up** |

What the rule says of each SET (4.3, 4.4), and what its two trainings lie apart (training 1 minus training 2, same rate and draw):

| set | reading at 0.002 | reading at 0.0003 | STATEMENT | chosen on the k images | two trainings apart at 0.002 | at 0.0003 | before any label |
|---|---|---|---|---|---|---|---|
| `nullcurves` | **up** (+0.0200 ; +0.0258) | **up** (+0.0195 ; +0.0235) | **helps; no more than a saving of training time can be read (rule 7)** | **up** (+0.0200 ; +0.0258) | -0.0058 ± 0.0014 (-0.0071 / -0.0043 / -0.0058) | -0.0040 ± 0.0040 (-0.0002 / -0.0037 / -0.0081) | +0.0167 |
| `kreitner` | **up** (+0.0259 ; +0.0265) | **up** (+0.0342 ; +0.0330) | **helps; no more than a saving of training time can be read (rule 7)** | **up** (+0.0259 ; +0.0265) | -0.0006 ± 0.0015 (-0.0018 / +0.0011 / -0.0010) | +0.0013 ± 0.0034 (-0.0017 / +0.0049 / +0.0005) | -0.0031 |
| `g1lumen_units_inner` | **up** (+0.0277 ; +0.0305) | **up** (+0.0416 ; +0.0430) | **helps; no more than a saving of training time can be read (rule 7)** | **up** (+0.0277 ; +0.0305) | -0.0028 ± 0.0011 (-0.0020 / -0.0040 / -0.0024) | -0.0015 ± 0.0006 (-0.0016 / -0.0008 / -0.0019) | -0.0026 |
| `g1_units_inner` | **up** (+0.0228 ; +0.0244) | **up** (+0.0309 ; +0.0325) | **helps; no more than a saving of training time can be read (rule 7)** | **up** (+0.0228 ; +0.0244) | -0.0017 ± 0.0031 (-0.0009 / +0.0009 / -0.0051) | -0.0016 ± 0.0006 (-0.0020 / -0.0009 / -0.0019) | +0.0008 |
| `kreitnerstroke` | **up** (+0.0265) | **up** (+0.0326) | **helps; no more than a saving of training time can be read (rule 7) (ONE TRAINING)** | **up** (+0.0265) | one training | one training | – |

The rate by itself: an arm at 0.002 minus the same arm at 0.0003 (from scratch: the yardstick), and which rate the k training images choose:

| arm | 0.002 minus 0.0003 | draws in which the k images choose 0.002 | draws in which the chosen rate is the higher on the validation part | draws in which 0.002 is the higher on the validation part |
|---|---|---|---|---|
| from scratch | +0.0166 ± 0.0102 (+0.0252 / +0.0194 / +0.0053) [+0.0152 to +0.0180] → **up** | 3 of 3 | 3 of 3 | 3 of 3 |
| `nullcurves`, training 1 | +0.0171 ± 0.0035 (+0.0179 / +0.0133 / +0.0202) [+0.0154 to +0.0186] → **up** | 3 of 3 | 3 of 3 | 3 of 3 |
| `nullcurves`, training 2 | +0.0189 ± 0.0055 (+0.0248 / +0.0140 / +0.0179) [+0.0162 to +0.0201] → **up** | 3 of 3 | 3 of 3 | 3 of 3 |
| `kreitner`, training 1 | +0.0083 ± 0.0018 (+0.0063 / +0.0091 / +0.0096) [+0.0076 to +0.0092] → nothing (the mean is under the floor of 0.010) | 3 of 3 | 3 of 3 | 3 of 3 |
| `kreitner`, training 2 | +0.0102 ± 0.0034 (+0.0064 / +0.0130 / +0.0112) [+0.0091 to +0.0109] → **up**, THIN | 3 of 3 | 3 of 3 | 3 of 3 |
| `g1lumen_units_inner`, training 1 | +0.0027 ± 0.0026 (+0.0040 / -0.0002 / +0.0045) [+0.0022 to +0.0034] → nothing (the draws do not agree in sign) | 3 of 3 | 2 of 3 | 2 of 3 |
| `g1lumen_units_inner`, training 2 | +0.0041 ± 0.0010 (+0.0043 / +0.0029 / +0.0049) [+0.0035 to +0.0048] → nothing (the mean is under the floor of 0.010) | 3 of 3 | 3 of 3 | 3 of 3 |
| `g1_units_inner`, training 1 | +0.0084 ± 0.0035 (+0.0124 / +0.0057 / +0.0073) [+0.0078 to +0.0093] → nothing (the mean is under the floor of 0.010) | 3 of 3 | 3 of 3 | 3 of 3 |
| `g1_units_inner`, training 2 | +0.0085 ± 0.0040 (+0.0112 / +0.0039 / +0.0104) [+0.0078 to +0.0094] → nothing (the mean is under the floor of 0.010) | 3 of 3 | 3 of 3 | 3 of 3 |
| `kreitnerstroke` | +0.0105 ± 0.0020 (+0.0087 / +0.0100 / +0.0127) [+0.0097 to +0.0110] → **up**, THIN | 3 of 3 | 3 of 3 | 3 of 3 |

The first test's unequal difference in its two parts (a description; the sum is exact per draw):

| start (first training) | start at 0.0003 minus scratch at 0.002 | = start minus scratch, both at 0.0003 | + scratch at 0.0003 minus scratch at 0.002 |
|---|---|---|---|
| `nullcurves`, training 1 | +0.0029 | +0.0195 | -0.0166 |
| `kreitner`, training 1 | +0.0176 | +0.0342 | -0.0166 |
| `g1lumen_units_inner`, training 1 | +0.0250 | +0.0416 | -0.0166 |
| `g1_units_inner`, training 1 | +0.0143 | +0.0309 | -0.0166 |

One set minus another at the same rate (every pairing of their trainings: mean ± SD → reading; then the pair by 4.5):

| a minus b | pairings at 0.002 | pair at 0.002 | pairings at 0.0003 | pair at 0.0003 | STATEMENT |
|---|---|---|---|---|---|
| `g1lumen_units_inner` minus `kreitner` | +0.0018 ± 0.0029 → nothing ; +0.0012 ± 0.0029 → nothing ; +0.0046 ± 0.0029 → nothing ; +0.0040 ± 0.0034 → nothing | nothing | +0.0074 ± 0.0036 → nothing ; +0.0086 ± 0.0065 → nothing ; +0.0088 ± 0.0031 → nothing ; +0.0101 ± 0.0059 → **up**, THIN | **the two trainings differ** (THIN) | **it depends on the training** |
| `g1_units_inner` minus `kreitner` | -0.0032 ± 0.0060 → nothing ; -0.0038 ± 0.0067 → nothing ; -0.0015 ± 0.0031 → nothing ; -0.0021 ± 0.0036 → nothing | nothing | -0.0033 ± 0.0065 → nothing ; -0.0020 ± 0.0096 → nothing ; -0.0017 ± 0.0059 → nothing ; -0.0004 ± 0.0090 → nothing | nothing | **no difference shown** |
| `g1lumen_units_inner` minus `nullcurves` | +0.0077 ± 0.0028 → nothing ; +0.0019 ± 0.0019 → nothing ; +0.0105 ± 0.0024 → **up**, THIN ; +0.0047 ± 0.0021 → nothing | **the two trainings differ** (THIN) | +0.0221 ± 0.0025 → **up** ; +0.0181 ± 0.0058 → **up** ; +0.0235 ± 0.0028 → **up** ; +0.0196 ± 0.0058 → **up** | **up** | **it depends on the training** |
| `g1_units_inner` minus `nullcurves` | +0.0027 ± 0.0051 → nothing ; -0.0031 ± 0.0053 → nothing ; +0.0044 ± 0.0025 → nothing ; -0.0014 ± 0.0022 → nothing | nothing | +0.0114 ± 0.0016 → **up**, THIN ; +0.0074 ± 0.0051 → nothing ; +0.0130 ± 0.0012 → **up** ; +0.0090 ± 0.0050 → nothing, NEAR THE FLOOR | **the two trainings differ** (NEAR THE FLOOR, THIN) | **it depends on the training** |
| `g1lumen_units_inner` minus `g1_units_inner` | +0.0050 ± 0.0039 → nothing ; +0.0033 ± 0.0011 → nothing ; +0.0077 ± 0.0032 → nothing ; +0.0061 ± 0.0002 → nothing | nothing | +0.0107 ± 0.0033 → **up**, THIN ; +0.0090 ± 0.0026 → nothing ; +0.0121 ± 0.0038 → **up** ; +0.0105 ± 0.0031 → **up**, THIN | **the two trainings differ** (THIN) | **it depends on the training** |
| `kreitner` minus `nullcurves` | +0.0059 ± 0.0012 → nothing ; +0.0001 ± 0.0010 → nothing ; +0.0065 ± 0.0026 → nothing ; +0.0007 ± 0.0015 → nothing | nothing | +0.0147 ± 0.0051 → **up** ; +0.0107 ± 0.0063 → **up**, THIN ; +0.0135 ± 0.0084 → **up** ; +0.0095 ± 0.0096 → nothing | **the two trainings differ** (THIN) | **it depends on the training** |
| `kreitnerstroke` minus `kreitner` | +0.0005 ± 0.0018 → nothing ; -0.0000 ± 0.0016 → nothing | nothing | -0.0016 ± 0.0021 → nothing ; -0.0004 ± 0.0037 → nothing | nothing | **no difference shown** |
| `g1lumen_units_inner` minus `kreitnerstroke` | +0.0013 ± 0.0014 → nothing ; +0.0040 ± 0.0020 → nothing | nothing | +0.0090 ± 0.0029 → nothing ; +0.0104 ± 0.0024 → **up**, THIN | **the two trainings differ** (THIN) | **it depends on the training** |
| `g1_units_inner` minus `kreitnerstroke` | -0.0037 ± 0.0052 → nothing ; -0.0020 ± 0.0021 → nothing | nothing | -0.0017 ± 0.0061 → nothing ; -0.0001 ± 0.0055 → nothing | nothing | **no difference shown** |

### 4.4 OCTA-500, k = 5

| | from scratch | `nullcurves` t1 | `nullcurves` t2 | `kreitner` t1 | `kreitner` t2 | `g1lumen_units_inner` t1 | `g1lumen_units_inner` t2 | `g1_units_inner` t1 | `g1_units_inner` t2 | `kreitnerstroke` |
|---|---|---|---|---|---|---|---|---|---|---|
| validation Dice at 0.0003 | 0.8665 | 0.8753 | 0.8804 | 0.8902 | 0.8894 | 0.8940 | 0.8947 | 0.8842 | 0.8846 | 0.8875 |
| validation Dice at 0.002 | 0.8777 | 0.8948 | 0.8998 | 0.8986 | 0.9001 | 0.8992 | 0.8997 | 0.8925 | 0.8951 | 0.8985 |
| what the higher rate gives | +0.0112 up | +0.0195 up | +0.0194 up | +0.0084 nothing | +0.0107 up | +0.0052 nothing | +0.0050 nothing | +0.0083 nothing | +0.0105 up | +0.0111 up |
| more than it gives scratch (per draw; a description) |  | +0.0084 (-0.0035 / +0.0115 / +0.0171) | +0.0082 (-0.0030 / +0.0111 / +0.0167) | -0.0027 (-0.0140 / +0.0008 / +0.0051) | -0.0004 (-0.0127 / +0.0035 / +0.0079) | -0.0060 (-0.0174 / -0.0017 / +0.0012) | -0.0061 (-0.0178 / -0.0040 / +0.0035) | -0.0029 (-0.0158 / +0.0012 / +0.0060) | -0.0007 (-0.0141 / +0.0011 / +0.0109) | -0.0001 (-0.0110 / +0.0033 / +0.0074) |
| start minus scratch, both at 0.0003 |  | +0.0088 nothing | +0.0139 up | +0.0237 up | +0.0229 up | +0.0275 up | +0.0282 up | +0.0177 up | +0.0181 up | +0.0209 up |
| start minus scratch, both at 0.002 |  | +0.0172 up | +0.0221 up | +0.0209 up | +0.0224 up | +0.0215 up | +0.0221 up | +0.0148 up | +0.0174 up | +0.0208 up |
| the first test's difference (start at 0.0003, scratch at 0.002) |  | -0.0024 nothing | – | +0.0125 up | – | +0.0164 up | – | +0.0065 nothing | – | – |
| chosen on the k images |  | +0.0172 up | +0.0221 up | +0.0209 up | +0.0224 up | +0.0215 up | +0.0221 up | +0.0148 up | +0.0174 up | +0.0208 up |

Scores (mean ± SD over the draws; draw 0 / 1 / 2):

| arm | at 0.002 | at 0.0003 | thresholds 0.002 / 0.0003 | score on the k trained images 0.002 / 0.0003 | end loss 0.002 / 0.0003 | marked share 0.002 / 0.0003 |
|---|---|---|---|---|---|---|
| from scratch | 0.8777 ± 0.0089 (0.8864 / 0.8780 / 0.8686) | 0.8665 ± 0.0032 (0.8637 / 0.8699 / 0.8660) | 0.5 / 0.5 / 0.5 ; 0.45 / 0.5 / 0.6 | 0.8920 / 0.8825 | 0.2527 / 0.7554 | 0.059 / 0.064 |
| `nullcurves`, training 1 | 0.8948 ± 0.0021 (0.8951 / 0.8968 / 0.8926) | 0.8753 ± 0.0021 (0.8759 / 0.8771 / 0.8730) | 0.5 / 0.5 / 0.5 ; 0.45 / 0.5 / 0.45 | 0.9057 / 0.8889 | 0.1974 / 0.2392 | 0.061 / 0.059 |
| `nullcurves`, training 2 | 0.8998 ± 0.0024 (0.9012 / 0.9012 / 0.8970) | 0.8804 ± 0.0023 (0.8815 / 0.8820 / 0.8777) | 0.5 / 0.5 / 0.5 ; 0.4 / 0.5 / 0.45 | 0.9091 / 0.8923 | 0.1918 / 0.2307 | 0.060 / 0.060 |
| `kreitner`, training 1 | 0.8986 ± 0.0015 (0.9003 / 0.8977 / 0.8978) | 0.8902 ± 0.0014 (0.8916 / 0.8888 / 0.8902) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.9094 / 0.8993 | 0.1838 / 0.2017 | 0.062 / 0.063 |
| `kreitner`, training 2 | 0.9001 ± 0.0010 (0.9010 / 0.9004 / 0.8990) | 0.8894 ± 0.0013 (0.8909 / 0.8888 / 0.8885) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.9097 / 0.8989 | 0.1865 / 0.2069 | 0.061 / 0.062 |
| `g1lumen_units_inner`, training 1 | 0.8992 ± 0.0044 (0.9005 / 0.9028 / 0.8944) | 0.8940 ± 0.0031 (0.8952 / 0.8964 / 0.8906) | 0.4 / 0.35 / 0.3 ; 0.35 / 0.4 / 0.3 | 0.9109 / 0.9058 | 0.1827 / 0.1919 | 0.059 / 0.059 |
| `g1lumen_units_inner`, training 2 | 0.8997 ± 0.0031 (0.9014 / 0.9016 / 0.8961) | 0.8947 ± 0.0040 (0.8966 / 0.8975 / 0.8901) | 0.4 / 0.45 / 0.45 ; 0.35 / 0.45 / 0.45 | 0.9115 / 0.9066 | 0.1786 / 0.1875 | 0.059 / 0.058 |
| `g1_units_inner`, training 1 | 0.8925 ± 0.0045 (0.8940 / 0.8961 / 0.8875) | 0.8842 ± 0.0046 (0.8870 / 0.8868 / 0.8789) | 0.4 / 0.3 / 0.25 ; 0.2 / 0.25 / 0.15 | 0.9053 / 0.8963 | 0.1913 / 0.2094 | 0.058 / 0.058 |
| `g1_units_inner`, training 2 | 0.8951 ± 0.0028 (0.8941 / 0.8983 / 0.8929) | 0.8846 ± 0.0048 (0.8854 / 0.8890 / 0.8794) | 0.5 / 0.45 / 0.4 ; 0.35 / 0.45 / 0.4 | 0.9077 / 0.8980 | 0.1896 / 0.2095 | 0.059 / 0.058 |
| `kreitnerstroke` | 0.8985 ± 0.0029 (0.9001 / 0.9003 / 0.8952) | 0.8875 ± 0.0020 (0.8884 / 0.8889 / 0.8852) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.9091 / 0.8981 | 0.1868 / 0.2130 | 0.060 / 0.061 |

- from scratch at 0.0003: 1 run(s) with a ceiling of the output, 0 validation picture(s) with nothing marked (scores stand as measured).

A saved network minus training from scratch, paired on the draw:

| start | BOTH AT 0.002 | BOTH AT 0.0003 | the first test's unequal difference (start at 0.0003 minus scratch at 0.002) | chosen on the k images |
|---|---|---|---|---|
| `nullcurves`, training 1 | +0.0172 ± 0.0078 (+0.0087 / +0.0187 / +0.0240) [+0.0161 to +0.0189] → **up** | +0.0088 ± 0.0030 (+0.0122 / +0.0072 / +0.0069) [+0.0049 to +0.0113] → nothing, NEAR THE FLOOR (the mean is under the floor of 0.010) | -0.0024 ± 0.0075 (-0.0105 / -0.0009 / +0.0043) [-0.0047 to +0.0005] → nothing (the draws do not agree in sign) | +0.0172 ± 0.0078 → **up** |
| `nullcurves`, training 2 | +0.0221 ± 0.0068 (+0.0149 / +0.0231 / +0.0284) [+0.0211 to +0.0233] → **up** | +0.0139 ± 0.0035 (+0.0179 / +0.0121 / +0.0117) [+0.0103 to +0.0172] → **up** | – | +0.0221 ± 0.0068 → **up** |
| `kreitner`, training 1 | +0.0209 ± 0.0077 (+0.0139 / +0.0197 / +0.0292) [+0.0198 to +0.0225] → **up** | +0.0237 ± 0.0045 (+0.0279 / +0.0189 / +0.0241) [+0.0217 to +0.0254] → **up** | +0.0125 ± 0.0083 (+0.0052 / +0.0108 / +0.0215) [+0.0109 to +0.0146] → **up** | +0.0209 ± 0.0077 → **up** |
| `kreitner`, training 2 | +0.0224 ± 0.0079 (+0.0146 / +0.0224 / +0.0304) [+0.0214 to +0.0233] → **up** | +0.0229 ± 0.0042 (+0.0273 / +0.0189 / +0.0224) [+0.0213 to +0.0244] → **up** | – | +0.0224 ± 0.0079 → **up** |
| `g1lumen_units_inner`, training 1 | +0.0215 ± 0.0064 (+0.0141 / +0.0247 / +0.0257) [+0.0197 to +0.0227] → **up** | +0.0275 ± 0.0036 (+0.0316 / +0.0264 / +0.0245) [+0.0235 to +0.0287] → **up** | +0.0164 ± 0.0068 (+0.0088 / +0.0183 / +0.0219) [+0.0140 to +0.0176] → **up** | +0.0215 ± 0.0064 → **up** |
| `g1lumen_units_inner`, training 2 | +0.0221 ± 0.0064 (+0.0151 / +0.0236 / +0.0275) [+0.0203 to +0.0234] → **up** | +0.0282 ± 0.0045 (+0.0329 / +0.0276 / +0.0240) [+0.0245 to +0.0297] → **up** | – | +0.0221 ± 0.0064 → **up** |
| `g1_units_inner`, training 1 | +0.0148 ± 0.0063 (+0.0076 / +0.0181 / +0.0189) [+0.0133 to +0.0162] → **up** | +0.0177 ± 0.0053 (+0.0233 / +0.0169 / +0.0129) [+0.0144 to +0.0189] → **up** | +0.0065 ± 0.0052 (+0.0006 / +0.0087 / +0.0103) [+0.0048 to +0.0080] → nothing (the mean is under the floor of 0.010) | +0.0148 ± 0.0063 → **up** |
| `g1_units_inner`, training 2 | +0.0174 ± 0.0087 (+0.0077 / +0.0202 / +0.0243) [+0.0162 to +0.0187] → **up** | +0.0181 ± 0.0043 (+0.0218 / +0.0191 / +0.0134) [+0.0148 to +0.0199] → **up** | – | +0.0174 ± 0.0087 → **up** |
| `kreitnerstroke` | +0.0208 ± 0.0065 (+0.0137 / +0.0222 / +0.0265) [+0.0201 to +0.0216] → **up** | +0.0209 ± 0.0033 (+0.0247 / +0.0190 / +0.0191) [+0.0187 to +0.0219] → **up** | – | +0.0208 ± 0.0065 → **up** |

What the rule says of each SET (4.3, 4.4), and what its two trainings lie apart (training 1 minus training 2, same rate and draw):

| set | reading at 0.002 | reading at 0.0003 | STATEMENT | chosen on the k images | two trainings apart at 0.002 | at 0.0003 | before any label |
|---|---|---|---|---|---|---|---|
| `nullcurves` | **up** (+0.0172 ; +0.0221) | **the two trainings differ** (+0.0088 ; +0.0139) (NEAR THE FLOOR) | **it depends on the training** | **up** (+0.0172 ; +0.0221) | -0.0050 ± 0.0010 (-0.0062 / -0.0044 / -0.0043) | -0.0051 ± 0.0005 (-0.0056 / -0.0049 / -0.0048) | +0.0167 |
| `kreitner` | **up** (+0.0209 ; +0.0224) | **up** (+0.0237 ; +0.0229) | **helps; no more than a saving of training time can be read (rule 7)** | **up** (+0.0209 ; +0.0224) | -0.0015 ± 0.0010 (-0.0007 / -0.0027 / -0.0012) | +0.0008 ± 0.0008 (+0.0007 / -0.0000 / +0.0017) | -0.0031 |
| `g1lumen_units_inner` | **up** (+0.0215 ; +0.0221) | **up** (+0.0275 ; +0.0282) | **helps; no more than a saving of training time can be read (rule 7)** | **up** (+0.0215 ; +0.0221) | -0.0005 ± 0.0015 (-0.0009 / +0.0011 / -0.0018) | -0.0007 ± 0.0010 (-0.0014 / -0.0011 / +0.0005) | -0.0026 |
| `g1_units_inner` | **up** (+0.0148 ; +0.0174) | **up** (+0.0177 ; +0.0181) | **helps; no more than a saving of training time can be read (rule 7)** | **up** (+0.0148 ; +0.0174) | -0.0025 ± 0.0027 (-0.0001 / -0.0022 / -0.0054) | -0.0004 ± 0.0019 (+0.0016 / -0.0022 / -0.0005) | +0.0008 |
| `kreitnerstroke` | **up** (+0.0208) | **up** (+0.0209) | **helps; no more than a saving of training time can be read (rule 7) (ONE TRAINING)** | **up** (+0.0208) | one training | one training | – |

The rate by itself: an arm at 0.002 minus the same arm at 0.0003 (from scratch: the yardstick), and which rate the k training images choose:

| arm | 0.002 minus 0.0003 | draws in which the k images choose 0.002 | draws in which the chosen rate is the higher on the validation part | draws in which 0.002 is the higher on the validation part |
|---|---|---|---|---|
| from scratch | +0.0112 ± 0.0104 (+0.0227 / +0.0081 / +0.0026) [+0.0096 to +0.0124] → **up**, THIN | 3 of 3 | 3 of 3 | 3 of 3 |
| `nullcurves`, training 1 | +0.0195 ± 0.0003 (+0.0192 / +0.0196 / +0.0197) [+0.0185 to +0.0213] → **up** | 3 of 3 | 3 of 3 | 3 of 3 |
| `nullcurves`, training 2 | +0.0194 ± 0.0003 (+0.0197 / +0.0192 / +0.0192) [+0.0169 to +0.0204] → **up** | 3 of 3 | 3 of 3 | 3 of 3 |
| `kreitner`, training 1 | +0.0084 ± 0.0007 (+0.0087 / +0.0089 / +0.0077) [+0.0080 to +0.0090] → nothing (the mean is under the floor of 0.010) | 3 of 3 | 3 of 3 | 3 of 3 |
| `kreitner`, training 2 | +0.0107 ± 0.0008 (+0.0101 / +0.0116 / +0.0105) [+0.0096 to +0.0112] → **up**, THIN | 3 of 3 | 3 of 3 | 3 of 3 |
| `g1lumen_units_inner`, training 1 | +0.0052 ± 0.0013 (+0.0053 / +0.0064 / +0.0038) [+0.0047 to +0.0057] → nothing (the mean is under the floor of 0.010) | 3 of 3 | 3 of 3 | 3 of 3 |
| `g1lumen_units_inner`, training 2 | +0.0050 ± 0.0010 (+0.0049 / +0.0042 / +0.0060) [+0.0046 to +0.0055] → nothing (the mean is under the floor of 0.010) | 3 of 3 | 3 of 3 | 3 of 3 |
| `g1_units_inner`, training 1 | +0.0083 ± 0.0012 (+0.0070 / +0.0093 / +0.0086) [+0.0078 to +0.0087] → nothing (the mean is under the floor of 0.010) | 3 of 3 | 3 of 3 | 3 of 3 |
| `g1_units_inner`, training 2 | +0.0105 ± 0.0026 (+0.0086 / +0.0093 / +0.0135) [+0.0095 to +0.0111] → **up**, THIN | 3 of 3 | 3 of 3 | 3 of 3 |
| `kreitnerstroke` | +0.0111 ± 0.0009 (+0.0117 / +0.0114 / +0.0100) [+0.0105 to +0.0116] → **up** | 3 of 3 | 3 of 3 | 3 of 3 |

The first test's unequal difference in its two parts (a description; the sum is exact per draw):

| start (first training) | start at 0.0003 minus scratch at 0.002 | = start minus scratch, both at 0.0003 | + scratch at 0.0003 minus scratch at 0.002 |
|---|---|---|---|
| `nullcurves`, training 1 | -0.0024 | +0.0088 | -0.0112 |
| `kreitner`, training 1 | +0.0125 | +0.0237 | -0.0112 |
| `g1lumen_units_inner`, training 1 | +0.0164 | +0.0275 | -0.0112 |
| `g1_units_inner`, training 1 | +0.0065 | +0.0177 | -0.0112 |

One set minus another at the same rate (every pairing of their trainings: mean ± SD → reading; then the pair by 4.5):

| a minus b | pairings at 0.002 | pair at 0.002 | pairings at 0.0003 | pair at 0.0003 | STATEMENT |
|---|---|---|---|---|---|
| `g1lumen_units_inner` minus `kreitner` | +0.0006 ± 0.0043 → nothing ; -0.0009 ± 0.0035 → nothing ; +0.0011 ± 0.0028 → nothing ; -0.0004 ± 0.0022 → nothing | nothing | +0.0039 ± 0.0036 → nothing ; +0.0046 ± 0.0027 → nothing ; +0.0045 ± 0.0044 → nothing ; +0.0053 ± 0.0036 → nothing | nothing | **no difference shown** |
| `g1_units_inner` minus `kreitner` | -0.0061 ± 0.0043 → nothing ; -0.0076 ± 0.0036 → nothing ; -0.0035 ± 0.0036 → nothing ; -0.0050 ± 0.0026 → nothing | nothing | -0.0059 ± 0.0047 → nothing ; -0.0052 ± 0.0039 → nothing ; -0.0056 ± 0.0055 → nothing ; -0.0048 ± 0.0047 → nothing | nothing | **no difference shown** |
| `g1lumen_units_inner` minus `nullcurves` | +0.0044 ± 0.0023 → nothing ; -0.0006 ± 0.0021 → nothing ; +0.0049 ± 0.0014 → nothing ; -0.0001 ± 0.0007 → nothing | nothing | +0.0187 ± 0.0010 → **up** ; +0.0136 ± 0.0008 → **up** ; +0.0194 ± 0.0020 → **up** ; +0.0143 ± 0.0017 → **up** | **up** | **it depends on the rate** |
| `g1_units_inner` minus `nullcurves` | -0.0023 ± 0.0024 → nothing ; -0.0073 ± 0.0022 → nothing ; +0.0002 ± 0.0013 → nothing ; -0.0047 ± 0.0022 → nothing | nothing | +0.0089 ± 0.0026 → nothing ; +0.0038 ± 0.0023 → nothing ; +0.0093 ± 0.0027 → nothing, NEAR THE FLOOR ; +0.0042 ± 0.0027 → nothing | nothing (NEAR THE FLOOR) | **no difference shown** |
| `g1lumen_units_inner` minus `g1_units_inner` | +0.0067 ± 0.0001 → nothing ; +0.0041 ± 0.0025 → nothing ; +0.0072 ± 0.0015 → nothing ; +0.0047 ± 0.0024 → nothing | nothing | +0.0098 ± 0.0017 → nothing, NEAR THE FLOOR ; +0.0094 ± 0.0019 → nothing, NEAR THE FLOOR ; +0.0105 ± 0.0008 → **up**, THIN ; +0.0101 ± 0.0014 → **up**, THIN | **the two trainings differ** (NEAR THE FLOOR, THIN) | **it depends on the training** |
| `kreitner` minus `nullcurves` | +0.0038 ± 0.0025 → nothing ; -0.0012 ± 0.0022 → nothing ; +0.0053 ± 0.0015 → nothing ; +0.0003 ± 0.0015 → nothing | nothing | +0.0149 ± 0.0029 → **up** ; +0.0098 ± 0.0028 → nothing, NEAR THE FLOOR ; +0.0141 ± 0.0021 → **up** ; +0.0090 ± 0.0020 → nothing, NEAR THE FLOOR | **the two trainings differ** (NEAR THE FLOOR) | **it depends on the training** |
| `kreitnerstroke` minus `kreitner` | -0.0001 ± 0.0026 → nothing ; -0.0016 ± 0.0019 → nothing | nothing | -0.0027 ± 0.0026 → nothing ; -0.0019 ± 0.0018 → nothing | nothing | **no difference shown** |
| `g1lumen_units_inner` minus `kreitnerstroke` | +0.0007 ± 0.0017 → nothing ; +0.0012 ± 0.0002 → nothing | nothing | +0.0066 ± 0.0011 → nothing ; +0.0072 ± 0.0020 → nothing | nothing | **no difference shown** |
| `g1_units_inner` minus `kreitnerstroke` | -0.0060 ± 0.0017 → nothing ; -0.0034 ± 0.0023 → nothing | nothing | -0.0032 ± 0.0026 → nothing ; -0.0028 ± 0.0029 → nothing | nothing | **no difference shown** |

### 4.5 OCTA-500, k = 20

| | from scratch | `nullcurves` t1 | `nullcurves` t2 | `kreitner` t1 | `kreitner` t2 | `g1lumen_units_inner` t1 | `g1lumen_units_inner` t2 | `g1_units_inner` t1 | `g1_units_inner` t2 | `kreitnerstroke` |
|---|---|---|---|---|---|---|---|---|---|---|
| validation Dice at 0.0003 | 0.8851 | 0.8851 | 0.8901 | 0.8982 | 0.8971 | 0.8966 | 0.8994 | 0.8900 | 0.8901 | 0.8948 |
| validation Dice at 0.002 | 0.8953 | 0.9015 | 0.9039 | 0.9036 | 0.9036 | 0.9021 | 0.9033 | 0.8978 | 0.9006 | 0.9023 |
| what the higher rate gives | +0.0102 up | +0.0164 up | +0.0139 up | +0.0054 nothing | +0.0065 nothing | +0.0055 nothing | +0.0039 nothing | +0.0078 nothing | +0.0104 up | +0.0075 nothing |
| more than it gives scratch (per draw; a description) |  | +0.0063 (+0.0037 / +0.0099 / +0.0051) | +0.0037 (-0.0006 / +0.0075 / +0.0042) | -0.0048 (-0.0065 / -0.0035 / -0.0043) | -0.0037 (-0.0057 / -0.0031 / -0.0022) | -0.0047 (-0.0082 / -0.0032 / -0.0027) | -0.0063 (-0.0093 / -0.0041 / -0.0056) | -0.0024 (-0.0054 / -0.0018 / +0.0001) | +0.0002 (-0.0031 / +0.0022 / +0.0016) | -0.0027 (-0.0052 / -0.0012 / -0.0016) |
| start minus scratch, both at 0.0003 |  | +0.0000 nothing | +0.0050 nothing | +0.0131 up | +0.0120 up | +0.0116 up | +0.0143 up | +0.0049 nothing | +0.0051 nothing | +0.0097 nothing |
| start minus scratch, both at 0.002 |  | +0.0063 nothing | +0.0087 nothing | +0.0083 nothing | +0.0084 nothing | +0.0068 nothing | +0.0080 nothing | +0.0026 nothing | +0.0053 nothing | +0.0070 nothing |
| the first test's difference (start at 0.0003, scratch at 0.002) |  | -0.0102 down | – | +0.0029 nothing | – | +0.0014 nothing | – | -0.0052 nothing | – | – |
| chosen on the k images |  | +0.0063 nothing | +0.0087 nothing | +0.0083 nothing | +0.0084 nothing | +0.0068 nothing | +0.0080 nothing | +0.0026 nothing | +0.0053 nothing | +0.0070 nothing |

Scores (mean ± SD over the draws; draw 0 / 1 / 2):

| arm | at 0.002 | at 0.0003 | thresholds 0.002 / 0.0003 | score on the k trained images 0.002 / 0.0003 | end loss 0.002 / 0.0003 | marked share 0.002 / 0.0003 |
|---|---|---|---|---|---|---|
| from scratch | 0.8953 ± 0.0028 (0.8982 / 0.8927 / 0.8949) | 0.8851 ± 0.0014 (0.8847 / 0.8839 / 0.8867) | 0.5 / 0.5 / 0.45 ; 0.45 / 0.5 / 0.5 | 0.8987 / 0.8905 | 0.2041 / 0.5745 | 0.059 / 0.062 |
| `nullcurves`, training 1 | 0.9015 ± 0.0017 (0.9034 / 0.8999 / 0.9013) | 0.8851 ± 0.0035 (0.8861 / 0.8812 / 0.8880) | 0.5 / 0.5 / 0.5 ; 0.45 / 0.5 / 0.5 | 0.9057 / 0.8921 | 0.1871 / 0.2194 | 0.060 / 0.059 |
| `nullcurves`, training 2 | 0.9039 ± 0.0007 (0.9043 / 0.9031 / 0.9044) | 0.8901 ± 0.0028 (0.8914 / 0.8868 / 0.8920) | 0.4 / 0.5 / 0.35 ; 0.5 / 0.5 / 0.5 | 0.9070 / 0.8949 | 0.1833 / 0.2156 | 0.059 / 0.059 |
| `kreitner`, training 1 | 0.9036 ± 0.0013 (0.9050 / 0.9032 / 0.9026) | 0.8982 ± 0.0004 (0.8979 / 0.8979 / 0.8987) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.9072 / 0.9001 | 0.1805 / 0.1978 | 0.059 / 0.062 |
| `kreitner`, training 2 | 0.9036 ± 0.0013 (0.9049 / 0.9023 / 0.9036) | 0.8971 ± 0.0005 (0.8971 / 0.8967 / 0.8976) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.9066 / 0.8988 | 0.1832 / 0.2049 | 0.059 / 0.062 |
| `g1lumen_units_inner`, training 1 | 0.9021 ± 0.0020 (0.9041 / 0.9001 / 0.9021) | 0.8966 ± 0.0021 (0.8988 / 0.8945 / 0.8966) | 0.25 / 0.3 / 0.3 ; 0.35 / 0.35 / 0.35 | 0.9068 / 0.9022 | 0.1802 / 0.1877 | 0.059 / 0.058 |
| `g1lumen_units_inner`, training 2 | 0.9033 ± 0.0015 (0.9048 / 0.9019 / 0.9031) | 0.8994 ± 0.0019 (0.9006 / 0.8972 / 0.9004) | 0.35 / 0.35 / 0.4 ; 0.35 / 0.35 / 0.4 | 0.9076 / 0.9038 | 0.1760 / 0.1841 | 0.058 / 0.058 |
| `g1_units_inner`, training 1 | 0.8978 ± 0.0019 (0.8989 / 0.8956 / 0.8989) | 0.8900 ± 0.0012 (0.8908 / 0.8886 / 0.8906) | 0.25 / 0.3 / 0.25 ; 0.2 / 0.2 / 0.2 | 0.9037 / 0.8963 | 0.1854 / 0.2002 | 0.058 / 0.058 |
| `g1_units_inner`, training 2 | 0.9006 ± 0.0018 (0.9022 / 0.8986 / 0.9009) | 0.8901 ± 0.0022 (0.8918 / 0.8876 / 0.8911) | 0.3 / 0.35 / 0.35 ; 0.3 / 0.35 / 0.35 | 0.9048 / 0.8960 | 0.1841 / 0.2018 | 0.059 / 0.058 |
| `kreitnerstroke` | 0.9023 ± 0.0015 (0.9034 / 0.9005 / 0.9028) | 0.8948 ± 0.0017 (0.8951 / 0.8930 / 0.8962) | 0.5 / 0.5 / 0.45 ; 0.5 / 0.5 / 0.5 | 0.9061 / 0.8976 | 0.1839 / 0.2074 | 0.059 / 0.060 |

- from scratch at 0.0003: 1 run(s) with a ceiling of the output, 0 validation picture(s) with nothing marked (scores stand as measured).

A saved network minus training from scratch, paired on the draw:

| start | BOTH AT 0.002 | BOTH AT 0.0003 | the first test's unequal difference (start at 0.0003 minus scratch at 0.002) | chosen on the k images |
|---|---|---|---|---|
| `nullcurves`, training 1 | +0.0063 ± 0.0011 (+0.0052 / +0.0073 / +0.0064) [+0.0056 to +0.0077] → nothing (the mean is under the floor of 0.010) | +0.0000 ± 0.0023 (+0.0014 / -0.0027 / +0.0013) [-0.0010 to +0.0015] → nothing (the draws do not agree in sign) | -0.0102 ± 0.0028 (-0.0121 / -0.0115 / -0.0070) [-0.0109 to -0.0083] → **down**, THIN | +0.0063 ± 0.0011 → nothing |
| `nullcurves`, training 2 | +0.0087 ± 0.0023 (+0.0061 / +0.0104 / +0.0095) [+0.0082 to +0.0097] → nothing (the mean is under the floor of 0.010) | +0.0050 ± 0.0019 (+0.0067 / +0.0029 / +0.0053) [+0.0032 to +0.0068] → nothing (the mean is under the floor of 0.010) | – | +0.0087 ± 0.0023 → nothing |
| `kreitner`, training 1 | +0.0083 ± 0.0019 (+0.0068 / +0.0105 / +0.0077) [+0.0075 to +0.0098] → nothing (the mean is under the floor of 0.010) | +0.0131 ± 0.0010 (+0.0133 / +0.0140 / +0.0120) [+0.0121 to +0.0143] → **up** | +0.0029 ± 0.0028 (-0.0003 / +0.0052 / +0.0037) [+0.0017 to +0.0044] → nothing (the draws do not agree in sign) | +0.0083 ± 0.0019 → nothing |
| `kreitner`, training 2 | +0.0084 ± 0.0015 (+0.0067 / +0.0096 / +0.0087) [+0.0076 to +0.0093] → nothing (the mean is under the floor of 0.010) | +0.0120 ± 0.0010 (+0.0124 / +0.0128 / +0.0109) [+0.0112 to +0.0131] → **up** | – | +0.0084 ± 0.0015 → nothing |
| `g1lumen_units_inner`, training 1 | +0.0068 ± 0.0008 (+0.0059 / +0.0074 / +0.0072) [+0.0062 to +0.0079] → nothing (the mean is under the floor of 0.010) | +0.0116 ± 0.0022 (+0.0141 / +0.0106 / +0.0099) [+0.0103 to +0.0126] → **up** | +0.0014 ± 0.0007 (+0.0006 / +0.0019 / +0.0017) [+0.0006 to +0.0023] → nothing (the mean is under the floor of 0.010) | +0.0068 ± 0.0008 → nothing |
| `g1lumen_units_inner`, training 2 | +0.0080 ± 0.0013 (+0.0066 / +0.0092 / +0.0082) [+0.0075 to +0.0090] → nothing (the mean is under the floor of 0.010) | +0.0143 ± 0.0014 (+0.0159 / +0.0133 / +0.0138) [+0.0133 to +0.0152] → **up** | – | +0.0080 ± 0.0013 → nothing |
| `g1_units_inner`, training 1 | +0.0026 ± 0.0017 (+0.0007 / +0.0029 / +0.0040) [+0.0019 to +0.0039] → nothing (the mean is under the floor of 0.010) | +0.0049 ± 0.0011 (+0.0062 / +0.0047 / +0.0039) [+0.0039 to +0.0059] → nothing (the mean is under the floor of 0.010) | -0.0052 ± 0.0018 (-0.0074 / -0.0040 / -0.0043) [-0.0065 to -0.0042] → nothing (the mean is under the floor of 0.010) | +0.0026 ± 0.0017 → nothing |
| `g1_units_inner`, training 2 | +0.0053 ± 0.0011 (+0.0040 / +0.0059 / +0.0060) [+0.0048 to +0.0066] → nothing (the mean is under the floor of 0.010) | +0.0051 ± 0.0018 (+0.0071 / +0.0037 / +0.0044) [+0.0040 to +0.0065] → nothing (the mean is under the floor of 0.010) | – | +0.0053 ± 0.0011 → nothing |
| `kreitnerstroke` | +0.0070 ± 0.0015 (+0.0053 / +0.0078 / +0.0079) [+0.0066 to +0.0075] → nothing (the mean is under the floor of 0.010) | +0.0097 ± 0.0007 (+0.0105 / +0.0091 / +0.0096) [+0.0089 to +0.0105] → nothing, NEAR THE FLOOR (the mean is under the floor of 0.010) | – | +0.0070 ± 0.0015 → nothing |

What the rule says of each SET (4.3, 4.4), and what its two trainings lie apart (training 1 minus training 2, same rate and draw):

| set | reading at 0.002 | reading at 0.0003 | STATEMENT | chosen on the k images | two trainings apart at 0.002 | at 0.0003 | before any label |
|---|---|---|---|---|---|---|---|
| `nullcurves` | nothing (+0.0063 ; +0.0087) | nothing (+0.0000 ; +0.0050) | **no difference shown** | nothing (+0.0063 ; +0.0087) | -0.0024 ± 0.0013 (-0.0010 / -0.0032 / -0.0031) | -0.0050 ± 0.0008 (-0.0053 / -0.0056 / -0.0040) | +0.0167 |
| `kreitner` | nothing (+0.0083 ; +0.0084) | **up** (+0.0131 ; +0.0120) | **it depends on the rate** | nothing (+0.0083 ; +0.0084) | -0.0000 ± 0.0010 (+0.0001 / +0.0008 / -0.0011) | +0.0011 ± 0.0002 (+0.0009 / +0.0012 / +0.0011) | -0.0031 |
| `g1lumen_units_inner` | nothing (+0.0068 ; +0.0080) | **up** (+0.0116 ; +0.0143) | **it depends on the rate** | nothing (+0.0068 ; +0.0080) | -0.0012 ± 0.0006 (-0.0007 / -0.0018 / -0.0010) | -0.0028 ± 0.0010 (-0.0018 / -0.0026 / -0.0038) | -0.0026 |
| `g1_units_inner` | nothing (+0.0026 ; +0.0053) | nothing (+0.0049 ; +0.0051) | **no difference shown** | nothing (+0.0026 ; +0.0053) | -0.0027 ± 0.0007 (-0.0033 / -0.0030 / -0.0020) | -0.0001 ± 0.0010 (-0.0009 / +0.0010 / -0.0005) | +0.0008 |
| `kreitnerstroke` | nothing (+0.0070) | nothing (+0.0097) (NEAR THE FLOOR) | **no difference shown (ONE TRAINING)** | nothing (+0.0070) | one training | one training | – |

The rate by itself: an arm at 0.002 minus the same arm at 0.0003 (from scratch: the yardstick), and which rate the k training images choose:

| arm | 0.002 minus 0.0003 | draws in which the k images choose 0.002 | draws in which the chosen rate is the higher on the validation part | draws in which 0.002 is the higher on the validation part |
|---|---|---|---|---|
| from scratch | +0.0102 ± 0.0029 (+0.0135 / +0.0088 / +0.0082) [+0.0091 to +0.0111] → **up**, THIN | 3 of 3 | 3 of 3 | 3 of 3 |
| `nullcurves`, training 1 | +0.0164 ± 0.0028 (+0.0172 / +0.0187 / +0.0133) [+0.0157 to +0.0170] → **up** | 3 of 3 | 3 of 3 | 3 of 3 |
| `nullcurves`, training 2 | +0.0139 ± 0.0021 (+0.0129 / +0.0163 / +0.0124) [+0.0127 to +0.0145] → **up** | 3 of 3 | 3 of 3 | 3 of 3 |
| `kreitner`, training 1 | +0.0054 ± 0.0016 (+0.0071 / +0.0052 / +0.0039) [+0.0045 to +0.0061] → nothing (the mean is under the floor of 0.010) | 3 of 3 | 3 of 3 | 3 of 3 |
| `kreitner`, training 2 | +0.0065 ± 0.0012 (+0.0078 / +0.0056 / +0.0060) [+0.0057 to +0.0072] → nothing (the mean is under the floor of 0.010) | 3 of 3 | 3 of 3 | 3 of 3 |
| `g1lumen_units_inner`, training 1 | +0.0055 ± 0.0001 (+0.0053 / +0.0055 / +0.0055) [+0.0051 to +0.0059] → nothing (the mean is under the floor of 0.010) | 3 of 3 | 3 of 3 | 3 of 3 |
| `g1lumen_units_inner`, training 2 | +0.0039 ± 0.0011 (+0.0042 / +0.0047 / +0.0027) [+0.0035 to +0.0041] → nothing (the mean is under the floor of 0.010) | 3 of 3 | 3 of 3 | 3 of 3 |
| `g1_units_inner`, training 1 | +0.0078 ± 0.0007 (+0.0081 / +0.0070 / +0.0084) [+0.0072 to +0.0084] → nothing (the mean is under the floor of 0.010) | 3 of 3 | 3 of 3 | 3 of 3 |
| `g1_units_inner`, training 2 | +0.0104 ± 0.0006 (+0.0104 / +0.0110 / +0.0098) [+0.0096 to +0.0111] → **up**, THIN | 3 of 3 | 3 of 3 | 3 of 3 |
| `kreitnerstroke` | +0.0075 ± 0.0009 (+0.0083 / +0.0076 / +0.0066) [+0.0068 to +0.0080] → nothing (the mean is under the floor of 0.010) | 3 of 3 | 3 of 3 | 3 of 3 |

The first test's unequal difference in its two parts (a description; the sum is exact per draw):

| start (first training) | start at 0.0003 minus scratch at 0.002 | = start minus scratch, both at 0.0003 | + scratch at 0.0003 minus scratch at 0.002 |
|---|---|---|---|
| `nullcurves`, training 1 | -0.0102 | +0.0000 | -0.0102 |
| `kreitner`, training 1 | +0.0029 | +0.0131 | -0.0102 |
| `g1lumen_units_inner`, training 1 | +0.0014 | +0.0116 | -0.0102 |
| `g1_units_inner`, training 1 | -0.0052 | +0.0049 | -0.0102 |

One set minus another at the same rate (every pairing of their trainings: mean ± SD → reading; then the pair by 4.5):

| a minus b | pairings at 0.002 | pair at 0.002 | pairings at 0.0003 | pair at 0.0003 | STATEMENT |
|---|---|---|---|---|---|
| `g1lumen_units_inner` minus `kreitner` | -0.0015 ± 0.0014 → nothing ; -0.0015 ± 0.0007 → nothing ; -0.0003 ± 0.0009 → nothing ; -0.0003 ± 0.0002 → nothing | nothing | -0.0015 ± 0.0022 → nothing ; -0.0005 ± 0.0020 → nothing ; +0.0012 ± 0.0018 → nothing ; +0.0023 ± 0.0016 → nothing | nothing | **no difference shown** |
| `g1_units_inner` minus `kreitner` | -0.0057 ± 0.0020 → nothing ; -0.0058 ± 0.0010 → nothing ; -0.0030 ± 0.0015 → nothing ; -0.0031 ± 0.0006 → nothing | nothing | -0.0081 ± 0.0011 → nothing ; -0.0071 ± 0.0009 → nothing ; -0.0080 ± 0.0021 → nothing ; -0.0070 ± 0.0019 → nothing | nothing | **no difference shown** |
| `g1lumen_units_inner` minus `nullcurves` | +0.0006 ± 0.0004 → nothing ; -0.0018 ± 0.0015 → nothing ; +0.0017 ± 0.0003 → nothing ; -0.0007 ± 0.0010 → nothing | nothing | +0.0115 ± 0.0025 → **up** ; +0.0066 ± 0.0017 → nothing ; +0.0143 ± 0.0018 → **up** ; +0.0093 ± 0.0010 → nothing, NEAR THE FLOOR | **the two trainings differ** (NEAR THE FLOOR) | **it depends on the training** |
| `g1_units_inner` minus `nullcurves` | -0.0037 ± 0.0012 → nothing ; -0.0061 ± 0.0012 → nothing ; -0.0010 ± 0.0005 → nothing ; -0.0034 ± 0.0012 → nothing | nothing | +0.0049 ± 0.0024 → nothing ; -0.0000 ± 0.0017 → nothing ; +0.0050 ± 0.0017 → nothing ; +0.0001 ± 0.0009 → nothing | nothing | **no difference shown** |
| `g1lumen_units_inner` minus `g1_units_inner` | +0.0043 ± 0.0010 → nothing ; +0.0015 ± 0.0004 → nothing ; +0.0055 ± 0.0011 → nothing ; +0.0027 ± 0.0006 → nothing | nothing | +0.0066 ± 0.0012 → nothing ; +0.0065 ± 0.0009 → nothing ; +0.0094 ± 0.0007 → nothing, NEAR THE FLOOR ; +0.0093 ± 0.0004 → nothing, NEAR THE FLOOR | nothing (NEAR THE FLOOR) | **no difference shown** |
| `kreitner` minus `nullcurves` | +0.0020 ± 0.0010 → nothing ; -0.0004 ± 0.0013 → nothing ; +0.0021 ± 0.0005 → nothing ; -0.0003 ± 0.0008 → nothing | nothing | +0.0131 ± 0.0032 → **up** ; +0.0081 ± 0.0026 → nothing ; +0.0120 ± 0.0030 → **up** ; +0.0071 ± 0.0024 → nothing | **the two trainings differ** | **it depends on the training** |
| `kreitnerstroke` minus `kreitner` | -0.0013 ± 0.0015 → nothing ; -0.0013 ± 0.0005 → nothing | nothing | -0.0034 ± 0.0014 → nothing ; -0.0023 ± 0.0012 → nothing | nothing | **no difference shown** |
| `g1lumen_units_inner` minus `kreitnerstroke` | -0.0002 ± 0.0007 → nothing ; +0.0010 ± 0.0007 → nothing | nothing | +0.0019 ± 0.0017 → nothing ; +0.0046 ± 0.0007 → nothing | nothing | **no difference shown** |
| `g1_units_inner` minus `kreitnerstroke` | -0.0044 ± 0.0005 → nothing ; -0.0017 ± 0.0004 → nothing | nothing | -0.0048 ± 0.0008 → nothing ; -0.0046 ± 0.0011 → nothing | nothing | **no difference shown** |

### 4.6 OCTA-500 over k

| set against scratch | statement at k = 1 | k = 5 | k = 20 | carried | readings carried at 0.002 | at 0.0003 |
|---|---|---|---|---|---|---|
| `nullcurves` | helps | it depends on the training | no difference shown | at one k only | carried, up | at one k only |
| `kreitner` | helps | helps | it depends on the rate | carried, up | carried, up | carried, up |
| `g1lumen_units_inner` | helps | helps | it depends on the rate | carried, up | carried, up | carried, up |
| `g1_units_inner` | helps | helps | no difference shown | carried, up | carried, up | carried, up |
| `kreitnerstroke` | helps | helps | no difference shown | carried, up | carried, up | carried, up |

| a minus b | statement at k = 1 | k = 5 | k = 20 | carried | readings carried at 0.002 | at 0.0003 |
|---|---|---|---|---|---|---|
| g1lumen_units_inner minus kreitner | it depends on the training | no difference shown | no difference shown | nothing | nothing | nothing |
| g1_units_inner minus kreitner | no difference shown | no difference shown | no difference shown | nothing | nothing | nothing |
| g1lumen_units_inner minus nullcurves | it depends on the training | it depends on the rate | it depends on the training | nothing | nothing | carried, up |
| g1_units_inner minus nullcurves | it depends on the training | no difference shown | no difference shown | nothing | nothing | nothing |
| g1lumen_units_inner minus g1_units_inner | it depends on the training | it depends on the training | no difference shown | nothing | nothing | nothing |
| kreitner minus nullcurves | it depends on the training | it depends on the training | it depends on the training | nothing | nothing | nothing |
| kreitnerstroke minus kreitner | no difference shown | no difference shown | no difference shown | nothing | nothing | nothing |
| g1lumen_units_inner minus kreitnerstroke | it depends on the training | no difference shown | no difference shown | nothing | nothing | nothing |
| g1_units_inner minus kreitnerstroke | no difference shown | no difference shown | no difference shown | nothing | nothing | nothing |

### 4.7 ROSE-1 superficial (‡: the validation part is NOT clean for the project's pictures; ONE training per set)

This experiment ran k = 5 whole there (training from scratch and the first test's four starts, at both rates: 30 trainings) and, at k = 1, training from scratch at 0.0003 alone (3 trainings); the first test's four starts at 0.0003 at k = 1 were not made again (cut by the budget rule, section 3). What the rule says of every set at k = 5:

| set | k = 5 | over k |
|---|---|---|
| `nullcurves` | **no difference shown** (0.002: +0.0051 nothing; 0.0003: +0.0027 nothing) | one k was run whole |
| `kreitner` | **no difference shown** (0.002: +0.0078 nothing; 0.0003: +0.0097 nothing) | one k was run whole |
| `g1s_units_svc` ‡ | **no difference shown** (0.002: -0.0001 nothing; 0.0003: -0.0076 nothing) | one k was run whole |
| `r2_units_all_svc` ‡ | **no difference shown** (0.002: +0.0041 nothing; 0.0003: +0.0052 nothing) | one k was run whole |

| saved network | Dice | threshold | marked share | largest difference to its own development record | the first test's reading again |
|---|---|---|---|---|---|
| `nullcurves` | 0.4991 | 0.45 | 0.080 | 0 | yes |
| `kreitner` | 0.6676 | 0.5 | 0.215 | 0 | yes |
| `g1s_units_svc` ‡ | 0.6725 | 0.25 | 0.159 | 0 | yes |
| `r2_units_all_svc` ‡ | 0.6517 | 0.45 | 0.250 | 0 | yes |

k = 5:

Scores (mean ± SD over the draws; draw 0 / 1 / 2):

| arm | at 0.002 | at 0.0003 | thresholds 0.002 / 0.0003 | score on the k trained images 0.002 / 0.0003 | end loss 0.002 / 0.0003 | marked share 0.002 / 0.0003 |
|---|---|---|---|---|---|---|
| from scratch | 0.7535 ± 0.0015 (0.7517 / 0.7544 / 0.7544) | 0.7413 ± 0.0026 (0.7388 / 0.7411 / 0.7439) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.7741 / 0.7611 | 0.5514 / 0.6883 | 0.183 / 0.187 |
| `nullcurves` | 0.7587 ± 0.0006 (0.7581 / 0.7585 / 0.7593) | 0.7440 ± 0.0010 (0.7429 / 0.7440 / 0.7450) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.7784 / 0.7644 | 0.5389 / 0.5671 | 0.179 / 0.180 |
| `kreitner` | 0.7613 ± 0.0002 (0.7613 / 0.7615 / 0.7611) | 0.7510 ± 0.0009 (0.7516 / 0.7500 / 0.7514) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.7821 / 0.7706 | 0.5333 / 0.5535 | 0.180 / 0.181 |
| `g1s_units_svc` ‡ | 0.7534 ± 0.0005 (0.7539 / 0.7529 / 0.7535) | 0.7337 ± 0.0005 (0.7335 / 0.7342 / 0.7334) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.7737 / 0.7558 | 0.5449 / 0.5807 | 0.181 / 0.181 |
| `r2_units_all_svc` ‡ | 0.7576 ± 0.0008 (0.7576 / 0.7568 / 0.7584) | 0.7465 ± 0.0010 (0.7471 / 0.7470 / 0.7453) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.7779 / 0.7655 | 0.5382 / 0.5626 | 0.181 / 0.177 |

A saved network minus training from scratch, paired on the draw:

| start | BOTH AT 0.002 | BOTH AT 0.0003 | the first test's unequal difference (start at 0.0003 minus scratch at 0.002) | chosen on the k images |
|---|---|---|---|---|
| `nullcurves` | +0.0051 ± 0.0011 (+0.0064 / +0.0041 / +0.0049) [Left out of this copy: the range without one picture of ROSE-1.] → nothing (the mean is under the floor of 0.010) | +0.0027 ± 0.0016 (+0.0042 / +0.0029 / +0.0011) [Left out of this copy: the range without one picture of ROSE-1.] → nothing (the mean is under the floor of 0.010) | -0.0096 ± 0.0008 (-0.0088 / -0.0104 / -0.0094) [Left out of this copy: the range without one picture of ROSE-1.] → nothing, NEAR THE FLOOR (the mean is under the floor of 0.010) | +0.0051 ± 0.0011 → nothing |
| `kreitner` | +0.0078 ± 0.0016 (+0.0096 / +0.0071 / +0.0067) [Left out of this copy: the range without one picture of ROSE-1.] → nothing (the mean is under the floor of 0.010) | +0.0097 ± 0.0028 (+0.0129 / +0.0089 / +0.0075) [Left out of this copy: the range without one picture of ROSE-1.] → nothing, NEAR THE FLOOR (the mean is under the floor of 0.010) | -0.0025 ± 0.0022 (-0.0001 / -0.0045 / -0.0030) [Left out of this copy: the range without one picture of ROSE-1.] → nothing (the mean is under the floor of 0.010) | +0.0078 ± 0.0016 → nothing |
| `g1s_units_svc` ‡ | -0.0001 ± 0.0020 (+0.0022 / -0.0015 / -0.0009) [Left out of this copy: the range without one picture of ROSE-1.] → nothing (the draws do not agree in sign) | -0.0076 ± 0.0027 (-0.0053 / -0.0069 / -0.0106) [Left out of this copy: the range without one picture of ROSE-1.] → nothing (the mean is under the floor of 0.010) | -0.0198 ± 0.0014 (-0.0183 / -0.0202 / -0.0210) [Left out of this copy: the range without one picture of ROSE-1.] → **down** | -0.0001 ± 0.0020 → nothing |
| `r2_units_all_svc` ‡ | +0.0041 ± 0.0018 (+0.0058 / +0.0023 / +0.0040) [Left out of this copy: the range without one picture of ROSE-1.] → nothing (the mean is under the floor of 0.010) | +0.0052 ± 0.0035 (+0.0084 / +0.0059 / +0.0014) [Left out of this copy: the range without one picture of ROSE-1.] → nothing (the mean is under the floor of 0.010) | -0.0070 ± 0.0023 (-0.0046 / -0.0074 / -0.0091) [Left out of this copy: the range without one picture of ROSE-1.] → nothing (the mean is under the floor of 0.010) | +0.0041 ± 0.0018 → nothing |

What the rule says of each SET (4.3, 4.4), and what its two trainings lie apart (training 1 minus training 2, same rate and draw):

| set | reading at 0.002 | reading at 0.0003 | STATEMENT | chosen on the k images | two trainings apart at 0.002 | at 0.0003 | before any label |
|---|---|---|---|---|---|---|---|
| `nullcurves` | nothing (+0.0051) | nothing (+0.0027) | **no difference shown (ONE TRAINING)** | nothing (+0.0051) | one training | one training | – |
| `kreitner` | nothing (+0.0078) | nothing (+0.0097) (NEAR THE FLOOR) | **no difference shown (ONE TRAINING)** | nothing (+0.0078) | one training | one training | – |
| `g1s_units_svc` ‡ | nothing (-0.0001) | nothing (-0.0076) | **no difference shown (ONE TRAINING)** | nothing (-0.0001) | one training | one training | – |
| `r2_units_all_svc` ‡ | nothing (+0.0041) | nothing (+0.0052) | **no difference shown (ONE TRAINING)** | nothing (+0.0041) | one training | one training | – |

The rate by itself: an arm at 0.002 minus the same arm at 0.0003 (from scratch: the yardstick), and which rate the k training images choose:

| arm | 0.002 minus 0.0003 | draws in which the k images choose 0.002 | draws in which the chosen rate is the higher on the validation part | draws in which 0.002 is the higher on the validation part |
|---|---|---|---|---|
| from scratch | +0.0123 ± 0.0016 (+0.0130 / +0.0133 / +0.0105) [Left out of this copy: the range without one picture of ROSE-1.] → **up** | 3 of 3 | 3 of 3 | 3 of 3 |
| `nullcurves` | +0.0147 ± 0.0004 (+0.0152 / +0.0146 / +0.0144) [Left out of this copy: the range without one picture of ROSE-1.] → **up** | 3 of 3 | 3 of 3 | 3 of 3 |
| `kreitner` | +0.0103 ± 0.0011 (+0.0097 / +0.0116 / +0.0097) [Left out of this copy: the range without one picture of ROSE-1.] → **up**, THIN | 3 of 3 | 3 of 3 | 3 of 3 |
| `g1s_units_svc` ‡ | +0.0198 ± 0.0009 (+0.0204 / +0.0187 / +0.0202) [Left out of this copy: the range without one picture of ROSE-1.] → **up** | 3 of 3 | 3 of 3 | 3 of 3 |
| `r2_units_all_svc` ‡ | +0.0111 ± 0.0018 (+0.0105 / +0.0098 / +0.0131) [Left out of this copy: the range without one picture of ROSE-1.] → **up** | 3 of 3 | 3 of 3 | 3 of 3 |

The first test's unequal difference in its two parts (a description; the sum is exact per draw):

| start (first training) | start at 0.0003 minus scratch at 0.002 | = start minus scratch, both at 0.0003 | + scratch at 0.0003 minus scratch at 0.002 |
|---|---|---|---|
| `nullcurves` | -0.0096 | +0.0027 | -0.0123 |
| `kreitner` | -0.0025 | +0.0097 | -0.0123 |
| `g1s_units_svc` ‡ | -0.0198 | -0.0076 | -0.0123 |
| `r2_units_all_svc` ‡ | -0.0070 | +0.0052 | -0.0123 |

One set minus another at the same rate (every pairing of their trainings: mean ± SD → reading; then the pair by 4.5):

| a minus b | pairings at 0.002 | pair at 0.002 | pairings at 0.0003 | pair at 0.0003 | STATEMENT |
|---|---|---|---|---|---|
| `g1s_units_svc` minus `kreitner` | -0.0079 ± 0.0006 → nothing | nothing | -0.0173 ± 0.0013 → **down** | **down** | **it depends on the rate** |
| `r2_units_all_svc` minus `kreitner` | -0.0038 ± 0.0010 → nothing | nothing | -0.0045 ± 0.0016 → nothing | nothing | **no difference shown** |
| `g1s_units_svc` minus `nullcurves` | -0.0052 ± 0.0009 → nothing | nothing | -0.0103 ± 0.0012 → **down**, THIN | **down** (THIN) | **it depends on the rate** |
| `r2_units_all_svc` minus `nullcurves` | -0.0011 ± 0.0006 → nothing | nothing | +0.0025 ± 0.0020 → nothing | nothing | **no difference shown** |
| `g1s_units_svc` minus `r2_units_all_svc` | -0.0041 ± 0.0007 → nothing | nothing | -0.0128 ± 0.0009 → **down** | **down** | **it depends on the rate** |
| `kreitner` minus `nullcurves` | +0.0027 ± 0.0008 → nothing | nothing | +0.0070 ± 0.0015 → nothing | nothing | **no difference shown** |

The means at k = 5 in points of Dice (a description; one draw of each set):

| in points of Dice, mean over the trainings (a description) | k = 5: both at 0.002 / both at 0.0003 |
|---|---|
| `nullcurves` minus scratch | +0.5 / +0.3 |
| `kreitner` minus scratch | +0.8 / +1.0 |
| `g1s_units_svc` ‡ minus scratch | -0.0 / -0.8 |
| `r2_units_all_svc` ‡ minus scratch | +0.4 / +0.5 |
| scratch at 0.002 minus scratch at 0.0003 | +1.2 |
| `g1s_units_svc` minus `kreitner` (one draw of each set; range over the pairings of trainings) | -0.8 / -1.7 |
| `r2_units_all_svc` minus `kreitner` (one draw of each set; range over the pairings of trainings) | -0.4 / -0.5 |
| `g1s_units_svc` minus `nullcurves` (one draw of each set; range over the pairings of trainings) | -0.5 / -1.0 |
| `r2_units_all_svc` minus `nullcurves` (one draw of each set; range over the pairings of trainings) | -0.1 / +0.3 |
| `g1s_units_svc` minus `r2_units_all_svc` (one draw of each set; range over the pairings of trainings) | -0.4 / -1.3 |
| `kreitner` minus `nullcurves` (one draw of each set; range over the pairings of trainings) | +0.3 / +0.7 |

k = 1: one arm of this experiment, training from scratch at 0.0003 (the whole block is in `results.md`; nothing is read from one arm):

| arm | Dice on the validation part (mean ± SD; draw 0 / 1 / 2) | thresholds | score on the k trained images | end loss | marked share |
|---|---|---|---|---|---|
| from scratch at 0.0003 | 0.7343 ± 0.0024 (0.7333 / 0.7325 / 0.7370) | 0.5 / 0.55 / 0.5 | 0.7482 | 0.7252 | 0.176 |

Start by rate at k = 1, 5 and 20: this experiment (E3) beside the first test (E1) and the second experiment (E2). At k = 5 every number is this experiment's. At k = 1 one mean is (training from scratch at 0.0003); at k = 20 none is: there the table sets the two earlier experiments' records side by side in the same form (it is the table F6.3 of the second experiment's check). Every difference between records of two experiments is marked † and is a description, with the reading that the same criteria would give; nothing of this experiment is pooled with the others.

**Start by rate, k = 1**

A mean is named by the experiment whose records it is; † marks a difference between records of two experiments (a description, with the reading the same criteria would give).

| | from scratch | `nullcurves` | `kreitner` | `g1s_units_svc` ‡ | `r2_units_all_svc` ‡ |
|---|---|---|---|---|---|
| validation Dice at 0.0003 | 0.7343 (E3) | 0.7350 (E1) | 0.7427 (E1) | 0.7248 (E1) | 0.7387 (E1) |
| validation Dice at 0.002 | 0.7438 (E2) | 0.7495 (E2) | 0.7529 (E2) | 0.7436 (E2) | 0.7500 (E2) |
| what the higher rate gives | +0.0095 ± 0.0031 → nothing †, NEAR THE FLOOR | +0.0146 ± 0.0015 → **up** † | +0.0103 ± 0.0004 → **up** †, THIN | +0.0189 ± 0.0014 → **up** † | +0.0113 ± 0.0027 → **up** † |
| start minus scratch, both at 0.0003 | – | +0.0007 ± 0.0034 → nothing † | +0.0084 ± 0.0049 → nothing † | -0.0095 ± 0.0047 → nothing †, NEAR THE FLOOR | +0.0044 ± 0.0047 → nothing † |
| start minus scratch, both at 0.002 | – | +0.0058 ± 0.0026 → nothing | +0.0092 ± 0.0016 → nothing, NEAR THE FLOOR | -0.0001 ± 0.0016 → nothing | +0.0063 ± 0.0020 → nothing |
| the first test's difference (0.0003 against 0.002) | – | -0.0088 ± 0.0016 → nothing † | -0.0011 ± 0.0020 → nothing † | -0.0190 ± 0.0017 → **down** † | -0.0051 ± 0.0038 → nothing † |
| statement, if both readings are read | – | no difference shown | no difference shown | no difference shown | no difference shown |

**Start by rate, k = 5**

A mean is named by the experiment whose records it is; † marks a difference between records of two experiments (a description, with the reading the same criteria would give).

| | from scratch | `nullcurves` | `kreitner` | `g1s_units_svc` ‡ | `r2_units_all_svc` ‡ |
|---|---|---|---|---|---|
| validation Dice at 0.0003 | 0.7413 (E3) | 0.7440 (E3) | 0.7510 (E3) | 0.7337 (E3) | 0.7465 (E3) |
| validation Dice at 0.002 | 0.7535 (E3) | 0.7587 (E3) | 0.7613 (E3) | 0.7534 (E3) | 0.7576 (E3) |
| what the higher rate gives | +0.0123 ± 0.0016 → **up** | +0.0147 ± 0.0004 → **up** | +0.0103 ± 0.0011 → **up**, THIN | +0.0198 ± 0.0009 → **up** | +0.0111 ± 0.0018 → **up** |
| start minus scratch, both at 0.0003 | – | +0.0027 ± 0.0016 → nothing | +0.0097 ± 0.0028 → nothing, NEAR THE FLOOR | -0.0076 ± 0.0027 → nothing | +0.0052 ± 0.0035 → nothing |
| start minus scratch, both at 0.002 | – | +0.0051 ± 0.0011 → nothing | +0.0078 ± 0.0016 → nothing | -0.0001 ± 0.0020 → nothing | +0.0041 ± 0.0018 → nothing |
| the first test's difference (0.0003 against 0.002) | – | -0.0096 ± 0.0008 → nothing, NEAR THE FLOOR | -0.0025 ± 0.0022 → nothing | -0.0198 ± 0.0014 → **down** | -0.0070 ± 0.0023 → nothing |
| statement, if both readings are read | – | no difference shown | no difference shown | no difference shown | no difference shown |

**Start by rate, k = 20**

A mean is named by the experiment whose records it is; † marks a difference between records of two experiments (a description, with the reading the same criteria would give).

| | from scratch | `nullcurves` | `kreitner` | `g1s_units_svc` ‡ | `r2_units_all_svc` ‡ |
|---|---|---|---|---|---|
| validation Dice at 0.0003 | 0.7517 (E2) | 0.7496 (E1) | 0.7557 (E1) | 0.7434 (E1) | 0.7534 (E1) |
| validation Dice at 0.002 | 0.7615 (E2) | 0.7638 (E2) | 0.7658 (E2) | 0.7603 (E2) | 0.7634 (E2) |
| what the higher rate gives | +0.0098 ± 0.0018 → nothing, NEAR THE FLOOR | +0.0142 ± 0.0010 → **up** † | +0.0101 ± 0.0005 → **up** †, THIN | +0.0170 ± 0.0006 → **up** † | +0.0100 ± 0.0017 → **up** †, THIN |
| start minus scratch, both at 0.0003 | – | -0.0021 ± 0.0013 → nothing † | +0.0040 ± 0.0015 → nothing † | -0.0083 ± 0.0017 → nothing † | +0.0017 ± 0.0016 → nothing † |
| start minus scratch, both at 0.002 | – | +0.0023 ± 0.0004 → nothing | +0.0043 ± 0.0007 → nothing | -0.0012 ± 0.0005 → nothing | +0.0019 ± 0.0010 → nothing |
| the first test's difference (0.0003 against 0.002) | – | -0.0119 ± 0.0006 → **down** † | -0.0058 ± 0.0011 → nothing † | -0.0181 ± 0.0002 → **down** † | -0.0081 ± 0.0007 → nothing † |
| statement, if both readings are read | – | no difference shown | no difference shown | no difference shown | no difference shown |

### 4.8 Giarratano (‡: the validation part is NOT clean for the project's pictures; ONE training per set)

This experiment ran k = 5 whole there (training from scratch and the first test's four starts, at both rates: 30 trainings) and nothing at k = 1 (cut by the budget rule, section 3). What the rule says of every set at k = 5:

| set | k = 5 | over k |
|---|---|---|
| `nullcurves` | **it depends on the rate** (0.002: +0.0052 nothing; 0.0003: +0.0136 up) | one k was run whole |
| `kreitner` | **no difference shown** (0.002: -0.0027 nothing; 0.0003: +0.0206 nothing) | one k was run whole |
| `g1_units_svc` ‡ | **no difference shown** (0.002: +0.0023 nothing; 0.0003: +0.0204 nothing) | one k was run whole |
| `g1_sprouts_svc` ‡ | **it depends on the rate** (0.002: +0.0051 nothing; 0.0003: +0.0392 up) | one k was run whole |

| saved network | Dice | threshold | marked share | largest difference to its own development record | the first test's reading again |
|---|---|---|---|---|---|
| `nullcurves` | 0.8261 | 0.5 | 0.437 | 0 | yes |
| `kreitner` | 0.8226 | 0.5 | 0.384 | 0 | yes |
| `g1_units_svc` ‡ | 0.8434 | 0.2 | 0.431 | 0 | yes |
| `g1_sprouts_svc` ‡ | 0.8421 | 0.3 | 0.451 | 0 | yes |

k = 5:

Scores (mean ± SD over the draws; draw 0 / 1 / 2):

| arm | at 0.002 | at 0.0003 | thresholds 0.002 / 0.0003 | score on the k trained images 0.002 / 0.0003 | end loss 0.002 / 0.0003 | marked share 0.002 / 0.0003 |
|---|---|---|---|---|---|---|
| from scratch | 0.8356 ± 0.0320 (0.8124 / 0.8721 / 0.8221) | 0.8266 ± 0.0336 (0.8022 / 0.8649 / 0.8127) | 0.5 / 0.45 / 0.5 ; 0.5 / 0.5 / 0.5 | 0.8952 / 0.8865 | 0.4024 / 0.5391 | 0.458 / 0.460 |
| `nullcurves` | 0.8408 ± 0.0311 (0.8156 / 0.8756 / 0.8311) | 0.8402 ± 0.0238 (0.8203 / 0.8666 / 0.8338) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.45 / 0.5 | 0.8993 / 0.8895 | 0.3850 / 0.4123 | 0.449 / 0.448 |
| `kreitner` | 0.8329 ± 0.0262 (0.8127 / 0.8624 / 0.8234) | 0.8472 ± 0.0150 (0.8299 / 0.8562 / 0.8554) | 0.5 / 0.45 / 0.5 ; 0.5 / 0.4 / 0.5 | 0.8970 / 0.8902 | 0.3776 / 0.4006 | 0.458 / 0.444 |
| `g1_units_svc` ‡ | 0.8378 ± 0.0264 (0.8151 / 0.8668 / 0.8316) | 0.8470 ± 0.0267 (0.8161 / 0.8614 / 0.8634) | 0.5 / 0.35 / 0.5 ; 0.5 / 0.35 / 0.5 | 0.8937 / 0.8894 | 0.3914 / 0.4062 | 0.458 / 0.437 |
| `g1_sprouts_svc` ‡ | 0.8406 ± 0.0307 (0.8153 / 0.8747 / 0.8319) | 0.8658 ± 0.0096 (0.8553 / 0.8680 / 0.8742) | 0.5 / 0.5 / 0.5 ; 0.5 / 0.4 / 0.5 | 0.8984 / 0.8915 | 0.3892 / 0.4053 | 0.452 / 0.426 |

A saved network minus training from scratch, paired on the draw:

| start | BOTH AT 0.002 | BOTH AT 0.0003 | the first test's unequal difference (start at 0.0003 minus scratch at 0.002) | chosen on the k images |
|---|---|---|---|---|
| `nullcurves` | +0.0052 ± 0.0033 (+0.0032 / +0.0035 / +0.0090) [+0.0034 to +0.0060] → nothing (the mean is under the floor of 0.010) | +0.0136 ± 0.0104 (+0.0181 / +0.0017 / +0.0211) [+0.0092 to +0.0154] → **up**, THIN | +0.0047 ± 0.0090 (+0.0079 / -0.0055 / +0.0117) [-0.0000 to +0.0066] → nothing (the draws do not agree in sign) | +0.0052 ± 0.0033 → nothing |
| `kreitner` | -0.0027 ± 0.0061 (+0.0003 / -0.0097 / +0.0013) [-0.0039 to -0.0011] → nothing (the draws do not agree in sign) | +0.0206 ± 0.0264 (+0.0277 / -0.0087 / +0.0427) [+0.0122 to +0.0232] → nothing (the draws do not agree in sign) | +0.0116 ± 0.0251 (+0.0175 / -0.0159 / +0.0333) [+0.0030 to +0.0143] → nothing (the draws do not agree in sign) | -0.0027 ± 0.0061 → nothing |
| `g1_units_svc` ‡ | +0.0023 ± 0.0074 (+0.0027 / -0.0054 / +0.0095) [+0.0010 to +0.0029] → nothing (the draws do not agree in sign) | +0.0204 ± 0.0277 (+0.0139 / -0.0035 / +0.0507) [+0.0106 to +0.0226] → nothing (the draws do not agree in sign) | +0.0114 ± 0.0268 (+0.0037 / -0.0107 / +0.0413) [+0.0013 to +0.0135] → nothing (the draws do not agree in sign) | +0.0023 ± 0.0074 → nothing |
| `g1_sprouts_svc` ‡ | +0.0051 ± 0.0041 (+0.0028 / +0.0026 / +0.0098) [+0.0029 to +0.0058] → nothing (the mean is under the floor of 0.010) | +0.0392 ± 0.0316 (+0.0531 / +0.0031 / +0.0615) [+0.0249 to +0.0437] → **up** | +0.0303 ± 0.0302 (+0.0429 / -0.0042 / +0.0521) [+0.0156 to +0.0345] → nothing (the draws do not agree in sign) | +0.0051 ± 0.0041 → nothing |

What the rule says of each SET (4.3, 4.4), and what its two trainings lie apart (training 1 minus training 2, same rate and draw):

| set | reading at 0.002 | reading at 0.0003 | STATEMENT | chosen on the k images | two trainings apart at 0.002 | at 0.0003 | before any label |
|---|---|---|---|---|---|---|---|
| `nullcurves` | nothing (+0.0052) | **up** (+0.0136) (THIN) | **it depends on the rate (ONE TRAINING)** | nothing (+0.0052) | one training | one training | – |
| `kreitner` | nothing (-0.0027) | nothing (+0.0206) | **no difference shown (ONE TRAINING)** | nothing (-0.0027) | one training | one training | – |
| `g1_units_svc` ‡ | nothing (+0.0023) | nothing (+0.0204) | **no difference shown (ONE TRAINING)** | nothing (+0.0023) | one training | one training | – |
| `g1_sprouts_svc` ‡ | nothing (+0.0051) | **up** (+0.0392) | **it depends on the rate (ONE TRAINING)** | nothing (+0.0051) | one training | one training | – |

The rate by itself: an arm at 0.002 minus the same arm at 0.0003 (from scratch: the yardstick), and which rate the k training images choose:

| arm | 0.002 minus 0.0003 | draws in which the k images choose 0.002 | draws in which the chosen rate is the higher on the validation part | draws in which 0.002 is the higher on the validation part |
|---|---|---|---|---|
| from scratch | +0.0090 ± 0.0016 (+0.0102 / +0.0072 / +0.0094) [+0.0079 to +0.0093] → nothing (the mean is under the floor of 0.010) | 3 of 3 | 3 of 3 | 3 of 3 |
| `nullcurves` | +0.0005 ± 0.0074 (-0.0047 / +0.0090 / -0.0027) [-0.0007 to +0.0034] → nothing (the draws do not agree in sign) | 3 of 3 | 1 of 3 | 1 of 3 |
| `kreitner` | -0.0143 ± 0.0193 (-0.0171 / +0.0062 / -0.0321) [-0.0168 to -0.0066] → nothing (the draws do not agree in sign) | 3 of 3 | 1 of 3 | 1 of 3 |
| `g1_units_svc` ‡ | -0.0091 ± 0.0198 (-0.0010 / +0.0054 / -0.0317) [-0.0109 to +0.0001] → nothing (the draws do not agree in sign) | 3 of 3 | 1 of 3 | 1 of 3 |
| `g1_sprouts_svc` ‡ | -0.0252 ± 0.0277 (-0.0400 / +0.0068 / -0.0423) [-0.0290 to -0.0112] → nothing (the draws do not agree in sign) | 3 of 3 | 1 of 3 | 1 of 3 |

The first test's unequal difference in its two parts (a description; the sum is exact per draw):

| start (first training) | start at 0.0003 minus scratch at 0.002 | = start minus scratch, both at 0.0003 | + scratch at 0.0003 minus scratch at 0.002 |
|---|---|---|---|
| `nullcurves` | +0.0047 | +0.0136 | -0.0090 |
| `kreitner` | +0.0116 | +0.0206 | -0.0090 |
| `g1_units_svc` ‡ | +0.0114 | +0.0204 | -0.0090 |
| `g1_sprouts_svc` ‡ | +0.0303 | +0.0392 | -0.0090 |

One set minus another at the same rate (every pairing of their trainings: mean ± SD → reading; then the pair by 4.5):

| a minus b | pairings at 0.002 | pair at 0.002 | pairings at 0.0003 | pair at 0.0003 | STATEMENT |
|---|---|---|---|---|---|
| `g1_units_svc` minus `kreitner` | +0.0050 ± 0.0030 → nothing | nothing | -0.0002 ± 0.0118 → nothing | nothing | **no difference shown** |
| `g1_sprouts_svc` minus `kreitner` | +0.0078 ± 0.0049 → nothing | nothing | +0.0186 ± 0.0068 → **up** | **up** | **it depends on the rate** |
| `g1_units_svc` minus `nullcurves` | -0.0029 ± 0.0051 → nothing | nothing | +0.0067 ± 0.0198 → nothing | nothing | **no difference shown** |
| `g1_sprouts_svc` minus `nullcurves` | -0.0001 ± 0.0008 → nothing | nothing | +0.0256 ± 0.0211 → **up** | **up** | **it depends on the rate** |
| `g1_units_svc` minus `g1_sprouts_svc` | -0.0028 ± 0.0045 → nothing | nothing | -0.0188 ± 0.0177 → **down** | **down** | **it depends on the rate** |
| `kreitner` minus `nullcurves` | -0.0079 ± 0.0051 → nothing | nothing | +0.0069 ± 0.0162 → nothing | nothing | **no difference shown** |

The means at k = 5 in points of Dice (a description; one draw of each set):

| in points of Dice, mean over the trainings (a description) | k = 5: both at 0.002 / both at 0.0003 |
|---|---|
| `nullcurves` minus scratch | +0.5 / +1.4 |
| `kreitner` minus scratch | -0.3 / +2.1 |
| `g1_units_svc` ‡ minus scratch | +0.2 / +2.0 |
| `g1_sprouts_svc` ‡ minus scratch | +0.5 / +3.9 |
| scratch at 0.002 minus scratch at 0.0003 | +0.9 |
| `g1_units_svc` minus `kreitner` (one draw of each set; range over the pairings of trainings) | +0.5 / -0.0 |
| `g1_sprouts_svc` minus `kreitner` (one draw of each set; range over the pairings of trainings) | +0.8 / +1.9 |
| `g1_units_svc` minus `nullcurves` (one draw of each set; range over the pairings of trainings) | -0.3 / +0.7 |
| `g1_sprouts_svc` minus `nullcurves` (one draw of each set; range over the pairings of trainings) | -0.0 / +2.6 |
| `g1_units_svc` minus `g1_sprouts_svc` (one draw of each set; range over the pairings of trainings) | -0.3 / -1.9 |
| `kreitner` minus `nullcurves` (one draw of each set; range over the pairings of trainings) | -0.8 / +0.7 |

Start by rate at k = 1, 5 and 20: this experiment (E3) beside the first test (E1) and the second experiment (E2). At k = 5 every number is this experiment's. At k = 1 and at k = 20 NO number is this experiment's: the two tables set the earlier experiments' records side by side in the same form (at k = 20 it is the table F6.3 of the second experiment's check; at k = 1 the arm from scratch at 0.0003 is missing, it was cut there and here). Every difference between records of two experiments is marked † and is a description; nothing of this experiment is pooled with the others.

**Start by rate, k = 1**

A mean is named by the experiment whose records it is; † marks a difference between records of two experiments (a description, with the reading the same criteria would give).

| | from scratch | `nullcurves` | `kreitner` | `g1_units_svc` ‡ | `g1_sprouts_svc` ‡ |
|---|---|---|---|---|---|
| validation Dice at 0.0003 | not run | 0.7795 (E1) | 0.8173 (E1) | 0.8317 (E1) | 0.8322 (E1) |
| validation Dice at 0.002 | 0.7736 (E2) | 0.7741 (E2) | 0.7606 (E2) | 0.7920 (E2) | 0.7843 (E2) |
| what the higher rate gives | – | -0.0055 ± 0.0051 → nothing † | -0.0567 ± 0.0483 → **down** † | -0.0397 ± 0.0329 → **down** † | -0.0478 ± 0.0113 → **down** † |
| start minus scratch, both at 0.0003 | – | not run | not run | not run | not run |
| start minus scratch, both at 0.002 | – | +0.0005 ± 0.0173 → nothing | -0.0129 ± 0.0066 → nothing | +0.0184 ± 0.0168 → **up** | +0.0108 ± 0.0239 → nothing |
| the first test's difference (0.0003 against 0.002) | – | +0.0060 ± 0.0123 → nothing † | +0.0437 ± 0.0428 → **up** † | +0.0582 ± 0.0489 → **up** † | +0.0586 ± 0.0346 → **up** † |
| statement, if both readings are read | – | incomplete | incomplete | incomplete | incomplete |

**Start by rate, k = 5**

A mean is named by the experiment whose records it is; † marks a difference between records of two experiments (a description, with the reading the same criteria would give).

| | from scratch | `nullcurves` | `kreitner` | `g1_units_svc` ‡ | `g1_sprouts_svc` ‡ |
|---|---|---|---|---|---|
| validation Dice at 0.0003 | 0.8266 (E3) | 0.8402 (E3) | 0.8472 (E3) | 0.8470 (E3) | 0.8658 (E3) |
| validation Dice at 0.002 | 0.8356 (E3) | 0.8408 (E3) | 0.8329 (E3) | 0.8378 (E3) | 0.8406 (E3) |
| what the higher rate gives | +0.0090 ± 0.0016 → nothing | +0.0005 ± 0.0074 → nothing | -0.0143 ± 0.0193 → nothing | -0.0091 ± 0.0198 → nothing | -0.0252 ± 0.0277 → nothing |
| start minus scratch, both at 0.0003 | – | +0.0136 ± 0.0104 → **up**, THIN | +0.0206 ± 0.0264 → nothing | +0.0204 ± 0.0277 → nothing | +0.0392 ± 0.0316 → **up** |
| start minus scratch, both at 0.002 | – | +0.0052 ± 0.0033 → nothing | -0.0027 ± 0.0061 → nothing | +0.0023 ± 0.0074 → nothing | +0.0051 ± 0.0041 → nothing |
| the first test's difference (0.0003 against 0.002) | – | +0.0047 ± 0.0090 → nothing | +0.0116 ± 0.0251 → nothing | +0.0114 ± 0.0268 → nothing | +0.0303 ± 0.0302 → nothing |
| statement, if both readings are read | – | it depends on the rate | no difference shown | no difference shown | it depends on the rate |

**Start by rate, k = 20**

A mean is named by the experiment whose records it is; † marks a difference between records of two experiments (a description, with the reading the same criteria would give).

| | from scratch | `nullcurves` | `kreitner` | `g1_units_svc` ‡ | `g1_sprouts_svc` ‡ |
|---|---|---|---|---|---|
| validation Dice at 0.0003 | 0.8747 (E2) | 0.8785 (E1) | 0.8788 (E1) | 0.8759 (E1) | 0.8809 (E1) |
| validation Dice at 0.002 | 0.8845 (E2) | 0.8840 (E2) | 0.8838 (E2) | 0.8805 (E2) | 0.8827 (E2) |
| what the higher rate gives | +0.0098 ± 0.0026 → nothing, NEAR THE FLOOR | +0.0055 ± 0.0008 → nothing † | +0.0050 ± 0.0013 → nothing † | +0.0046 ± 0.0012 → nothing † | +0.0018 ± 0.0005 → nothing † |
| start minus scratch, both at 0.0003 | – | +0.0038 ± 0.0037 → nothing † | +0.0041 ± 0.0027 → nothing † | +0.0012 ± 0.0032 → nothing † | +0.0062 ± 0.0027 → nothing † |
| start minus scratch, both at 0.002 | – | -0.0005 ± 0.0012 → nothing | -0.0007 ± 0.0012 → nothing | -0.0040 ± 0.0034 → nothing | -0.0018 ± 0.0017 → nothing |
| the first test's difference (0.0003 against 0.002) | – | -0.0060 ± 0.0020 → nothing † | -0.0057 ± 0.0017 → nothing † | -0.0086 ± 0.0022 → nothing † | -0.0036 ± 0.0016 → nothing † |
| statement, if both readings are read | – | no difference shown | no difference shown | no difference shown | no difference shown |


## 5. THE READING: what the tables say by the rule that was fixed beforehand, and nothing more

Every sentence of this section is set in by code (`code/fe_answer.py`): a fixed form of words for one outcome of sections 4.4 to 4.8 and 5 of the addendum, filled with the numbers of `results.json`. The forms of words were fixed by the first builder before it had read any number of a variant. Two changes were made afterwards (section 8). (1) By the first builder, on the coordinator's note of 11:22 UTC: the words "(one draw of each set)" in every sentence about two simulated starts, and the two sentences in the headings that say what one draw means. (2) By the second builder between 14:09 and 14:30 UTC, after it had seen the tables: four forms were ADDED for outcomes that the first builder's forms left unworded (the rate effect on a test of which one k was run at both rates; the sentence that section 5 of the addendum fixes for a rate effect that reads; the last item of section 5, what the second experiment's check wrote, held against five labels on ROSE-1 superficial and Giarratano; a k at which training from scratch was run and no start, which the budget rule made of k = 1 on ROSE-1 superficial), and the heading on one draw now names the test on which the note measured it. No form was changed for a result, and no sentence here is chosen by a builder: each follows from a reading that `results.json` holds.

### OCTA-500 (the validation part is clean for the project's pictures)

**The copy.** 45 of 45 cells that the first test also holds are the first test's records again, field for field.

**The rate by itself** (training from scratch at 0.002 minus at 0.0003; mean ± SD over the draws → reading). k = 1: +0.0166 ± 0.0102 → up; k = 5: +0.0112 ± 0.0104 → up, THIN; k = 20: +0.0102 ± 0.0029 → up, THIN. The same reading at every k that was run.

By section 5 of the addendum: at k = 1, 5, 20, where training from scratch at 0.0003 reads below training from scratch at 0.002, the first test's unequal difference (a start at 0.0003 minus scratch at 0.002) holds a rate effect of that size. The tables print its two parts: start minus scratch with both at 0.0003, and scratch at 0.0003 minus scratch at 0.002.

**Each set against training from scratch at the same rate** (addendum 4.3, 4.4, 5). Every start is ONE DRAW of its simulated set: the size of a difference to scratch may hang on that draw, which this experiment does not measure (note of the coordinator, 11:22 UTC).

- `nullcurves` (random curves, a yardstick).
  - k = 1: **helps**: above training from scratch at the same rate, at both rates and for both trainings. Both at 0.002: training 1: +0.0200 ± 0.0122, per draw +0.0064 / +0.0237 / +0.0300, without one image +0.0190 to +0.0211, up; training 2: +0.0258 ± 0.0113, per draw +0.0135 / +0.0281 / +0.0358, without one image +0.0242 to +0.0267, up. Both at 0.0003: training 1: +0.0195 ± 0.0089, per draw +0.0137 / +0.0298 / +0.0151, without one image +0.0160 to +0.0211, up; training 2: +0.0235 ± 0.0098, per draw +0.0139 / +0.0334 / +0.0232, without one image +0.0204 to +0.0259, up. The two trainings lie apart by -0.0058 at 0.002 and -0.0040 at 0.0003 (training 1 minus training 2). No more than a saving of training time can be read (rule 7). The first test's unequal difference, made again here (start at 0.0003 minus scratch at 0.002): +0.0029 ± 0.0124, nothing.
  - k = 5: **it depends on the training**: at 0.002 the reading is up, at 0.0003 it is the two trainings differ. Both at 0.002: training 1: +0.0172 ± 0.0078, per draw +0.0087 / +0.0187 / +0.0240, without one image +0.0161 to +0.0189, up; training 2: +0.0221 ± 0.0068, per draw +0.0149 / +0.0231 / +0.0284, without one image +0.0211 to +0.0233, up. Both at 0.0003: training 1: +0.0088 ± 0.0030, per draw +0.0122 / +0.0072 / +0.0069, without one image +0.0049 to +0.0113, nothing, NEAR THE FLOOR; training 2: +0.0139 ± 0.0035, per draw +0.0179 / +0.0121 / +0.0117, without one image +0.0103 to +0.0172, up. The two trainings lie apart by -0.0050 at 0.002 and -0.0051 at 0.0003 (training 1 minus training 2). Chosen on the k images (not an equal-rate comparison): up (+0.0172 ; +0.0221). The first test's unequal difference, made again here (start at 0.0003 minus scratch at 0.002): -0.0024 ± 0.0075, nothing.
  - k = 20: **no difference shown** to training from scratch at the same rate, at either rate. Both at 0.002: training 1: +0.0063 ± 0.0011, per draw +0.0052 / +0.0073 / +0.0064, without one image +0.0056 to +0.0077, nothing; training 2: +0.0087 ± 0.0023, per draw +0.0061 / +0.0104 / +0.0095, without one image +0.0082 to +0.0097, nothing. Both at 0.0003: training 1: +0.0000 ± 0.0023, per draw +0.0014 / -0.0027 / +0.0013, without one image -0.0010 to +0.0015, nothing; training 2: +0.0050 ± 0.0019, per draw +0.0067 / +0.0029 / +0.0053, without one image +0.0032 to +0.0068, nothing. The two trainings lie apart by -0.0024 at 0.002 and -0.0050 at 0.0003 (training 1 minus training 2). The first test's unequal difference, made again here (start at 0.0003 minus scratch at 0.002): -0.0102 ± 0.0028, down.
  - Over k: at one k only. The readings at 0.002 alone: carried, up; at 0.0003 alone: at one k only.
- `kreitner` (the earlier simulator (Kreitner et al. 2024), a yardstick).
  - k = 1: **helps**: above training from scratch at the same rate, at both rates and for both trainings. Both at 0.002: training 1: +0.0259 ± 0.0123, per draw +0.0126 / +0.0283 / +0.0369, without one image +0.0246 to +0.0265, up; training 2: +0.0265 ± 0.0118, per draw +0.0144 / +0.0272 / +0.0379, without one image +0.0259 to +0.0273, up. Both at 0.0003: training 1: +0.0342 ± 0.0038, per draw +0.0315 / +0.0386 / +0.0326, without one image +0.0325 to +0.0353, up; training 2: +0.0330 ± 0.0008, per draw +0.0332 / +0.0336 / +0.0321, without one image +0.0316 to +0.0337, up. The two trainings lie apart by -0.0006 at 0.002 and +0.0013 at 0.0003 (training 1 minus training 2). No more than a saving of training time can be read (rule 7). The first test's unequal difference, made again here (start at 0.0003 minus scratch at 0.002): +0.0176 ± 0.0106, up. The gain that the first test read at this k HOLDS AT EQUAL RATES.
  - k = 5: **helps**: above training from scratch at the same rate, at both rates and for both trainings. Both at 0.002: training 1: +0.0209 ± 0.0077, per draw +0.0139 / +0.0197 / +0.0292, without one image +0.0198 to +0.0225, up; training 2: +0.0224 ± 0.0079, per draw +0.0146 / +0.0224 / +0.0304, without one image +0.0214 to +0.0233, up. Both at 0.0003: training 1: +0.0237 ± 0.0045, per draw +0.0279 / +0.0189 / +0.0241, without one image +0.0217 to +0.0254, up; training 2: +0.0229 ± 0.0042, per draw +0.0273 / +0.0189 / +0.0224, without one image +0.0213 to +0.0244, up. The two trainings lie apart by -0.0015 at 0.002 and +0.0008 at 0.0003 (training 1 minus training 2). No more than a saving of training time can be read (rule 7). The first test's unequal difference, made again here (start at 0.0003 minus scratch at 0.002): +0.0125 ± 0.0083, up. The gain that the first test read at this k HOLDS AT EQUAL RATES.
  - k = 20: **it depends on the rate**: at 0.002 the reading is nothing, at 0.0003 it is up. Both at 0.002: training 1: +0.0083 ± 0.0019, per draw +0.0068 / +0.0105 / +0.0077, without one image +0.0075 to +0.0098, nothing; training 2: +0.0084 ± 0.0015, per draw +0.0067 / +0.0096 / +0.0087, without one image +0.0076 to +0.0093, nothing. Both at 0.0003: training 1: +0.0131 ± 0.0010, per draw +0.0133 / +0.0140 / +0.0120, without one image +0.0121 to +0.0143, up; training 2: +0.0120 ± 0.0010, per draw +0.0124 / +0.0128 / +0.0109, without one image +0.0112 to +0.0131, up. The two trainings lie apart by -0.0000 at 0.002 and +0.0011 at 0.0003 (training 1 minus training 2). Chosen on the k images (not an equal-rate comparison): nothing (+0.0083 ; +0.0084). The first test's unequal difference, made again here (start at 0.0003 minus scratch at 0.002): +0.0029 ± 0.0028, nothing.
  - Over k: carried, up. The readings at 0.002 alone: carried, up; at 0.0003 alone: carried, up.
- `g1lumen_units_inner` (the project's set with large vessels cut by lumen).
  - k = 1: **helps**: above training from scratch at the same rate, at both rates and for both trainings. Both at 0.002: training 1: +0.0277 ± 0.0095, per draw +0.0173 / +0.0301 / +0.0358, without one image +0.0260 to +0.0282, up; training 2: +0.0305 ± 0.0099, per draw +0.0193 / +0.0341 / +0.0381, without one image +0.0289 to +0.0311, up. Both at 0.0003: training 1: +0.0416 ± 0.0071, per draw +0.0385 / +0.0497 / +0.0366, without one image +0.0383 to +0.0436, up; training 2: +0.0430 ± 0.0066, per draw +0.0401 / +0.0506 / +0.0385, without one image +0.0399 to +0.0445, up. The two trainings lie apart by -0.0028 at 0.002 and -0.0015 at 0.0003 (training 1 minus training 2). No more than a saving of training time can be read (rule 7). The first test's unequal difference, made again here (start at 0.0003 minus scratch at 0.002): +0.0250 ± 0.0101, up. The gain that the first test read at this k HOLDS AT EQUAL RATES.
  - k = 5: **helps**: above training from scratch at the same rate, at both rates and for both trainings. Both at 0.002: training 1: +0.0215 ± 0.0064, per draw +0.0141 / +0.0247 / +0.0257, without one image +0.0197 to +0.0227, up; training 2: +0.0221 ± 0.0064, per draw +0.0151 / +0.0236 / +0.0275, without one image +0.0203 to +0.0234, up. Both at 0.0003: training 1: +0.0275 ± 0.0036, per draw +0.0316 / +0.0264 / +0.0245, without one image +0.0235 to +0.0287, up; training 2: +0.0282 ± 0.0045, per draw +0.0329 / +0.0276 / +0.0240, without one image +0.0245 to +0.0297, up. The two trainings lie apart by -0.0005 at 0.002 and -0.0007 at 0.0003 (training 1 minus training 2). No more than a saving of training time can be read (rule 7). The first test's unequal difference, made again here (start at 0.0003 minus scratch at 0.002): +0.0164 ± 0.0068, up. The gain that the first test read at this k HOLDS AT EQUAL RATES.
  - k = 20: **it depends on the rate**: at 0.002 the reading is nothing, at 0.0003 it is up. Both at 0.002: training 1: +0.0068 ± 0.0008, per draw +0.0059 / +0.0074 / +0.0072, without one image +0.0062 to +0.0079, nothing; training 2: +0.0080 ± 0.0013, per draw +0.0066 / +0.0092 / +0.0082, without one image +0.0075 to +0.0090, nothing. Both at 0.0003: training 1: +0.0116 ± 0.0022, per draw +0.0141 / +0.0106 / +0.0099, without one image +0.0103 to +0.0126, up; training 2: +0.0143 ± 0.0014, per draw +0.0159 / +0.0133 / +0.0138, without one image +0.0133 to +0.0152, up. The two trainings lie apart by -0.0012 at 0.002 and -0.0028 at 0.0003 (training 1 minus training 2). Chosen on the k images (not an equal-rate comparison): nothing (+0.0068 ; +0.0080). The first test's unequal difference, made again here (start at 0.0003 minus scratch at 0.002): +0.0014 ± 0.0007, nothing.
  - Over k: carried, up. The readings at 0.002 alone: carried, up; at 0.0003 alone: carried, up.
- `g1_units_inner` (the project's set with large vessels read from the picture).
  - k = 1: **helps**: above training from scratch at the same rate, at both rates and for both trainings. Both at 0.002: training 1: +0.0228 ± 0.0090, per draw +0.0124 / +0.0290 / +0.0268, without one image +0.0213 to +0.0237, up; training 2: +0.0244 ± 0.0098, per draw +0.0133 / +0.0281 / +0.0319, without one image +0.0235 to +0.0253, up. Both at 0.0003: training 1: +0.0309 ± 0.0102, per draw +0.0252 / +0.0427 / +0.0248, without one image +0.0276 to +0.0334, up; training 2: +0.0325 ± 0.0096, per draw +0.0273 / +0.0436 / +0.0267, without one image +0.0302 to +0.0346, up. The two trainings lie apart by -0.0017 at 0.002 and -0.0016 at 0.0003 (training 1 minus training 2). No more than a saving of training time can be read (rule 7). The first test's unequal difference, made again here (start at 0.0003 minus scratch at 0.002): +0.0143 ± 0.0125, up. The gain that the first test read at this k HOLDS AT EQUAL RATES.
  - k = 5: **helps**: above training from scratch at the same rate, at both rates and for both trainings. Both at 0.002: training 1: +0.0148 ± 0.0063, per draw +0.0076 / +0.0181 / +0.0189, without one image +0.0133 to +0.0162, up; training 2: +0.0174 ± 0.0087, per draw +0.0077 / +0.0202 / +0.0243, without one image +0.0162 to +0.0187, up. Both at 0.0003: training 1: +0.0177 ± 0.0053, per draw +0.0233 / +0.0169 / +0.0129, without one image +0.0144 to +0.0189, up; training 2: +0.0181 ± 0.0043, per draw +0.0218 / +0.0191 / +0.0134, without one image +0.0148 to +0.0199, up. The two trainings lie apart by -0.0025 at 0.002 and -0.0004 at 0.0003 (training 1 minus training 2). No more than a saving of training time can be read (rule 7). The first test's unequal difference, made again here (start at 0.0003 minus scratch at 0.002): +0.0065 ± 0.0052, nothing.
  - k = 20: **no difference shown** to training from scratch at the same rate, at either rate. Both at 0.002: training 1: +0.0026 ± 0.0017, per draw +0.0007 / +0.0029 / +0.0040, without one image +0.0019 to +0.0039, nothing; training 2: +0.0053 ± 0.0011, per draw +0.0040 / +0.0059 / +0.0060, without one image +0.0048 to +0.0066, nothing. Both at 0.0003: training 1: +0.0049 ± 0.0011, per draw +0.0062 / +0.0047 / +0.0039, without one image +0.0039 to +0.0059, nothing; training 2: +0.0051 ± 0.0018, per draw +0.0071 / +0.0037 / +0.0044, without one image +0.0040 to +0.0065, nothing. The two trainings lie apart by -0.0027 at 0.002 and -0.0001 at 0.0003 (training 1 minus training 2). The first test's unequal difference, made again here (start at 0.0003 minus scratch at 0.002): -0.0052 ± 0.0018, nothing.
  - Over k: carried, up. The readings at 0.002 alone: carried, up; at 0.0003 alone: carried, up.
- `kreitnerstroke` (the earlier simulator's pictures with stroke labels; ONE training).
  - k = 1: **helps** (ONE TRAINING): above training from scratch at the same rate, at both rates. Both at 0.002: +0.0265 ± 0.0105, per draw +0.0152 / +0.0281 / +0.0361, without one image +0.0254 to +0.0270, up. Both at 0.0003: +0.0326 ± 0.0045, per draw +0.0317 / +0.0375 / +0.0287, without one image +0.0303 to +0.0337, up. No more than a saving of training time can be read (rule 7).
  - k = 5: **helps** (ONE TRAINING): above training from scratch at the same rate, at both rates. Both at 0.002: +0.0208 ± 0.0065, per draw +0.0137 / +0.0222 / +0.0265, without one image +0.0201 to +0.0216, up. Both at 0.0003: +0.0209 ± 0.0033, per draw +0.0247 / +0.0190 / +0.0191, without one image +0.0187 to +0.0219, up. No more than a saving of training time can be read (rule 7).
  - k = 20: **no difference shown** (ONE TRAINING) to training from scratch at the same rate, at either rate. Both at 0.002: +0.0070 ± 0.0015, per draw +0.0053 / +0.0078 / +0.0079, without one image +0.0066 to +0.0075, nothing. Both at 0.0003: +0.0097 ± 0.0007, per draw +0.0105 / +0.0091 / +0.0096, without one image +0.0089 to +0.0105, nothing, NEAR THE FLOOR.
  - Over k: carried, up. The readings at 0.002 alone: carried, up; at 0.0003 alone: carried, up.

**One set against another at the same rate** (addendum 4.5; in brackets the mean of every pairing of trainings, with its reading where it has one). ONE DRAW OF EACH SET: every sentence below compares one draw of one simulated set with one draw of another, and NO RANKING OF THE STARTS is drawn from it (note of the coordinator, 11:22 UTC: in the check of another experiment, drawing a simulated set again moved its score before any label by 0.003 to 0.004 of Dice on this validation part of OCTA-500; passed on, not verified here; the two trainings of a set do not show it).

- `g1lumen_units_inner` minus `kreitner`.
  - k = 1: **it depends on the training** (one draw of each set); at 0.002 nothing (+0.0018 ; +0.0012 ; +0.0046 ; +0.0040); at 0.0003 the trainings differ (+0.0074 ; +0.0086 ; +0.0088 ; +0.0101 up THIN)
  - k = 5: **no difference shown** (one draw of each set); at 0.002 nothing (+0.0006 ; -0.0009 ; +0.0011 ; -0.0004); at 0.0003 nothing (+0.0039 ; +0.0046 ; +0.0045 ; +0.0053)
  - k = 20: **no difference shown** (one draw of each set); at 0.002 nothing (-0.0015 ; -0.0015 ; -0.0003 ; -0.0003); at 0.0003 nothing (-0.0015 ; -0.0005 ; +0.0012 ; +0.0023)
  - Over k: nothing. At 0.002 alone: nothing; at 0.0003 alone: nothing.
- `g1_units_inner` minus `kreitner`.
  - k = 1: **no difference shown** (one draw of each set); at 0.002 nothing (-0.0032 ; -0.0038 ; -0.0015 ; -0.0021); at 0.0003 nothing (-0.0033 ; -0.0020 ; -0.0017 ; -0.0004)
  - k = 5: **no difference shown** (one draw of each set); at 0.002 nothing (-0.0061 ; -0.0076 ; -0.0035 ; -0.0050); at 0.0003 nothing (-0.0059 ; -0.0052 ; -0.0056 ; -0.0048)
  - k = 20: **no difference shown** (one draw of each set); at 0.002 nothing (-0.0057 ; -0.0058 ; -0.0030 ; -0.0031); at 0.0003 nothing (-0.0081 ; -0.0071 ; -0.0080 ; -0.0070)
  - Over k: nothing. At 0.002 alone: nothing; at 0.0003 alone: nothing.
- `g1lumen_units_inner` minus `nullcurves`.
  - k = 1: **it depends on the training** (one draw of each set); at 0.002 the trainings differ (+0.0077 ; +0.0019 ; +0.0105 up THIN ; +0.0047); at 0.0003 up (+0.0221 up ; +0.0181 up ; +0.0235 up ; +0.0196 up)
  - k = 5: **it depends on the rate** (one draw of each set); at 0.002 nothing (+0.0044 ; -0.0006 ; +0.0049 ; -0.0001); at 0.0003 up (+0.0187 up ; +0.0136 up ; +0.0194 up ; +0.0143 up)
  - k = 20: **it depends on the training** (one draw of each set); at 0.002 nothing (+0.0006 ; -0.0018 ; +0.0017 ; -0.0007); at 0.0003 the trainings differ (+0.0115 up ; +0.0066 ; +0.0143 up ; +0.0093 NEAR THE FLOOR)
  - Over k: nothing. At 0.002 alone: nothing; at 0.0003 alone: carried, up.
- `g1_units_inner` minus `nullcurves`.
  - k = 1: **it depends on the training** (one draw of each set); at 0.002 nothing (+0.0027 ; -0.0031 ; +0.0044 ; -0.0014); at 0.0003 the trainings differ (+0.0114 up THIN ; +0.0074 ; +0.0130 up ; +0.0090 NEAR THE FLOOR)
  - k = 5: **no difference shown** (one draw of each set); at 0.002 nothing (-0.0023 ; -0.0073 ; +0.0002 ; -0.0047); at 0.0003 nothing (+0.0089 ; +0.0038 ; +0.0093 NEAR THE FLOOR ; +0.0042)
  - k = 20: **no difference shown** (one draw of each set); at 0.002 nothing (-0.0037 ; -0.0061 ; -0.0010 ; -0.0034); at 0.0003 nothing (+0.0049 ; -0.0000 ; +0.0050 ; +0.0001)
  - Over k: nothing. At 0.002 alone: nothing; at 0.0003 alone: nothing.
- `g1lumen_units_inner` minus `g1_units_inner`.
  - k = 1: **it depends on the training** (one draw of each set); at 0.002 nothing (+0.0050 ; +0.0033 ; +0.0077 ; +0.0061); at 0.0003 the trainings differ (+0.0107 up THIN ; +0.0090 ; +0.0121 up ; +0.0105 up THIN)
  - k = 5: **it depends on the training** (one draw of each set); at 0.002 nothing (+0.0067 ; +0.0041 ; +0.0072 ; +0.0047); at 0.0003 the trainings differ (+0.0098 NEAR THE FLOOR ; +0.0094 NEAR THE FLOOR ; +0.0105 up THIN ; +0.0101 up THIN)
  - k = 20: **no difference shown** (one draw of each set); at 0.002 nothing (+0.0043 ; +0.0015 ; +0.0055 ; +0.0027); at 0.0003 nothing (+0.0066 ; +0.0065 ; +0.0094 NEAR THE FLOOR ; +0.0093 NEAR THE FLOOR)
  - Over k: nothing. At 0.002 alone: nothing; at 0.0003 alone: nothing.
- `kreitner` minus `nullcurves`.
  - k = 1: **it depends on the training** (one draw of each set); at 0.002 nothing (+0.0059 ; +0.0001 ; +0.0065 ; +0.0007); at 0.0003 the trainings differ (+0.0147 up ; +0.0107 up THIN ; +0.0135 up ; +0.0095)
  - k = 5: **it depends on the training** (one draw of each set); at 0.002 nothing (+0.0038 ; -0.0012 ; +0.0053 ; +0.0003); at 0.0003 the trainings differ (+0.0149 up ; +0.0098 NEAR THE FLOOR ; +0.0141 up ; +0.0090 NEAR THE FLOOR)
  - k = 20: **it depends on the training** (one draw of each set); at 0.002 nothing (+0.0020 ; -0.0004 ; +0.0021 ; -0.0003); at 0.0003 the trainings differ (+0.0131 up ; +0.0081 ; +0.0120 up ; +0.0071)
  - Over k: nothing. At 0.002 alone: nothing; at 0.0003 alone: nothing.
- `kreitnerstroke` minus `kreitner`.
  - k = 1: **no difference shown** (one draw of each set); at 0.002 nothing (+0.0005 ; -0.0000); at 0.0003 nothing (-0.0016 ; -0.0004)
  - k = 5: **no difference shown** (one draw of each set); at 0.002 nothing (-0.0001 ; -0.0016); at 0.0003 nothing (-0.0027 ; -0.0019)
  - k = 20: **no difference shown** (one draw of each set); at 0.002 nothing (-0.0013 ; -0.0013); at 0.0003 nothing (-0.0034 ; -0.0023)
  - Over k: nothing. At 0.002 alone: nothing; at 0.0003 alone: nothing.
- `g1lumen_units_inner` minus `kreitnerstroke`.
  - k = 1: **it depends on the training** (one draw of each set); at 0.002 nothing (+0.0013 ; +0.0040); at 0.0003 the trainings differ (+0.0090 ; +0.0104 up THIN)
  - k = 5: **no difference shown** (one draw of each set); at 0.002 nothing (+0.0007 ; +0.0012); at 0.0003 nothing (+0.0066 ; +0.0072)
  - k = 20: **no difference shown** (one draw of each set); at 0.002 nothing (-0.0002 ; +0.0010); at 0.0003 nothing (+0.0019 ; +0.0046)
  - Over k: nothing. At 0.002 alone: nothing; at 0.0003 alone: nothing.
- `g1_units_inner` minus `kreitnerstroke`.
  - k = 1: **no difference shown** (one draw of each set); at 0.002 nothing (-0.0037 ; -0.0020); at 0.0003 nothing (-0.0017 ; -0.0001)
  - k = 5: **no difference shown** (one draw of each set); at 0.002 nothing (-0.0060 ; -0.0034); at 0.0003 nothing (-0.0032 ; -0.0028)
  - k = 20: **no difference shown** (one draw of each set); at 0.002 nothing (-0.0044 ; -0.0017); at 0.0003 nothing (-0.0048 ; -0.0046)
  - Over k: nothing. At 0.002 alone: nothing; at 0.0003 alone: nothing.

**The rate, arm by arm** (0.002 minus 0.0003 for one training of a start; addendum 4.8):

- `nullcurves`: k = 1: +0.0171 ± 0.0035 → up; k = 5: +0.0195 ± 0.0003 → up; k = 20: +0.0164 ± 0.0028 → up. The same reading at every k that was run.
- `nullcurves_t2`: k = 1: +0.0189 ± 0.0055 → up; k = 5: +0.0194 ± 0.0003 → up; k = 20: +0.0139 ± 0.0021 → up. The same reading at every k that was run.
- `kreitner`: k = 1: +0.0083 ± 0.0018 → nothing; k = 5: +0.0084 ± 0.0007 → nothing; k = 20: +0.0054 ± 0.0016 → nothing. The same reading at every k that was run.
- `kreitner_t2`: k = 1: +0.0102 ± 0.0034 → up, THIN; k = 5: +0.0107 ± 0.0008 → up, THIN; k = 20: +0.0065 ± 0.0012 → nothing. FOR THIS ARM THE BETTER RATE DIFFERS BY k (addendum 4.8): no statement 'at its best rate' is made.
- `g1lumen_units_inner`: k = 1: +0.0027 ± 0.0026 → nothing; k = 5: +0.0052 ± 0.0013 → nothing; k = 20: +0.0055 ± 0.0001 → nothing. The same reading at every k that was run.
- `g1lumen_units_inner_t2`: k = 1: +0.0041 ± 0.0010 → nothing; k = 5: +0.0050 ± 0.0010 → nothing; k = 20: +0.0039 ± 0.0011 → nothing. The same reading at every k that was run.
- `g1_units_inner`: k = 1: +0.0084 ± 0.0035 → nothing; k = 5: +0.0083 ± 0.0012 → nothing; k = 20: +0.0078 ± 0.0007 → nothing. The same reading at every k that was run.
- `g1_units_inner_t2`: k = 1: +0.0085 ± 0.0040 → nothing; k = 5: +0.0105 ± 0.0026 → up, THIN; k = 20: +0.0104 ± 0.0006 → up, THIN. FOR THIS ARM THE BETTER RATE DIFFERS BY k (addendum 4.8): no statement 'at its best rate' is made.
- `kreitnerstroke`: k = 1: +0.0105 ± 0.0020 → up, THIN; k = 5: +0.0111 ± 0.0009 → up; k = 20: +0.0075 ± 0.0009 → nothing. FOR THIS ARM THE BETTER RATE DIFFERS BY k (addendum 4.8): no statement 'at its best rate' is made.

### ROSE-1 superficial (‡: the validation part is NOT clean for the project's pictures; one training per set)

**The copy.** 15 of 15 cells that the first test also holds are the first test's records again, field for field.

**The rate by itself** (training from scratch at 0.002 minus at 0.0003; mean ± SD over the draws → reading). k = 5: +0.0123 ± 0.0016 → up. No other k was run at both rates on this test.

By section 5 of the addendum: at k = 5, where training from scratch at 0.0003 reads below training from scratch at 0.002, the first test's unequal difference (a start at 0.0003 minus scratch at 0.002) holds a rate effect of that size. The tables print its two parts: start minus scratch with both at 0.0003, and scratch at 0.0003 minus scratch at 0.002.

**Each set against training from scratch at the same rate** (addendum 4.3, 4.4, 5). Every start is ONE DRAW of its simulated set: the size of a difference to scratch may hang on that draw, which this experiment does not measure (note of the coordinator, 11:22 UTC).

- `nullcurves` (random curves, a yardstick).
  - k = 5: **no difference shown** (ONE TRAINING) to training from scratch at the same rate, at either rate. Both at 0.002: +0.0051 ± 0.0011, per draw +0.0064 / +0.0041 / +0.0049, without one image [Left out of this copy: the range without one picture of ROSE-1.], nothing. Both at 0.0003: +0.0027 ± 0.0016, per draw +0.0042 / +0.0029 / +0.0011, without one image [Left out of this copy: the range without one picture of ROSE-1.], nothing. The first test's unequal difference, made again here (start at 0.0003 minus scratch at 0.002): -0.0096 ± 0.0008, nothing.
- `kreitner` (the earlier simulator (Kreitner et al. 2024), a yardstick).
  - k = 5: **no difference shown** (ONE TRAINING) to training from scratch at the same rate, at either rate. Both at 0.002: +0.0078 ± 0.0016, per draw +0.0096 / +0.0071 / +0.0067, without one image [Left out of this copy: the range without one picture of ROSE-1.], nothing. Both at 0.0003: +0.0097 ± 0.0028, per draw +0.0129 / +0.0089 / +0.0075, without one image [Left out of this copy: the range without one picture of ROSE-1.], nothing, NEAR THE FLOOR. The first test's unequal difference, made again here (start at 0.0003 minus scratch at 0.002): -0.0025 ± 0.0022, nothing.
- `g1s_units_svc` (the project's set with the stricter new label ‡; one training).
  - k = 5: **no difference shown** (ONE TRAINING) to training from scratch at the same rate, at either rate. Both at 0.002: -0.0001 ± 0.0020, per draw +0.0022 / -0.0015 / -0.0009, without one image [Left out of this copy: the range without one picture of ROSE-1.], nothing. Both at 0.0003: -0.0076 ± 0.0027, per draw -0.0053 / -0.0069 / -0.0106, without one image [Left out of this copy: the range without one picture of ROSE-1.], nothing. The first test's unequal difference, made again here (start at 0.0003 minus scratch at 0.002): -0.0198 ± 0.0014, down.
- `r2_units_all_svc` (the project's round 2 set with the old label ‡; one training).
  - k = 5: **no difference shown** (ONE TRAINING) to training from scratch at the same rate, at either rate. Both at 0.002: +0.0041 ± 0.0018, per draw +0.0058 / +0.0023 / +0.0040, without one image [Left out of this copy: the range without one picture of ROSE-1.], nothing. Both at 0.0003: +0.0052 ± 0.0035, per draw +0.0084 / +0.0059 / +0.0014, without one image [Left out of this copy: the range without one picture of ROSE-1.], nothing. The first test's unequal difference, made again here (start at 0.0003 minus scratch at 0.002): -0.0070 ± 0.0023, nothing.

**What the second experiment's check wrote from two experiments, held against k = 5 here** (addendum 5; ONE TRAINING per set; ‡ a set of the project, for whose pictures this validation part is not clean). (i) 'At equal rates no start differs from scratch by a point at twenty labels': at k = 5 the statements are **no difference shown**: `nullcurves`, `kreitner`, `g1s_units_svc` ‡, `r2_units_all_svc` ‡. The mean differences to scratch run from -0.0001 to +0.0078 with both arms at 0.002 and from -0.0076 to +0.0097 with both at 0.0003. (ii) 'On Giarratano with one label the low rate protects what a pre-trained network knows': at k = 5 on this test the rate effect (an arm at 0.002 minus the same arm at 0.0003) reads up for training from scratch (+0.0123) and, for the starts: `nullcurves` +0.0147 up, `kreitner` +0.0103 up, `g1s_units_svc` ‡ +0.0198 up, `r2_units_all_svc` ‡ +0.0111 up. A start is read as protected by the low rate only where its rate effect reads down.

**k = 1: training from scratch at 0.0003 is the one arm that was run here** (the block of the starts at k = 1 was cut by the budget rule): Dice 0.7343 ± 0.0024 (0.7333 / 0.7325 / 0.7370). No start was run at k = 1 in this experiment, so no difference is formed inside it and nothing is read. The tables set this mean beside the records of the two earlier experiments; every difference formed that way is marked † and is a description (addendum 4.11; section 6).

**One set against another at the same rate** (addendum 4.5; in brackets the mean of every pairing of trainings, with its reading where it has one). ONE DRAW OF EACH SET: every sentence below compares one draw of one simulated set with one draw of another, and NO RANKING OF THE STARTS is drawn from it (note of the coordinator, 11:22 UTC: in the check of another experiment, drawing a simulated set again moved its score before any label by 0.003 to 0.004 of Dice on the validation part of OCTA-500 and by 0.076 to 0.082 of cl-F1 on that of ROSE-1 deep; for this test nothing of the kind was measured; passed on, not verified here; the two trainings of a set do not show it).

- `g1s_units_svc` minus `kreitner`.
  - k = 5: **it depends on the rate** (one draw of each set); at 0.002 nothing (-0.0079); at 0.0003 down (-0.0173 down)
- `r2_units_all_svc` minus `kreitner`.
  - k = 5: **no difference shown** (one draw of each set); at 0.002 nothing (-0.0038); at 0.0003 nothing (-0.0045)
- `g1s_units_svc` minus `nullcurves`.
  - k = 5: **it depends on the rate** (one draw of each set); at 0.002 nothing (-0.0052); at 0.0003 down (-0.0103 down THIN)
- `r2_units_all_svc` minus `nullcurves`.
  - k = 5: **no difference shown** (one draw of each set); at 0.002 nothing (-0.0011); at 0.0003 nothing (+0.0025)
- `g1s_units_svc` minus `r2_units_all_svc`.
  - k = 5: **it depends on the rate** (one draw of each set); at 0.002 nothing (-0.0041); at 0.0003 down (-0.0128 down)
- `kreitner` minus `nullcurves`.
  - k = 5: **no difference shown** (one draw of each set); at 0.002 nothing (+0.0027); at 0.0003 nothing (+0.0070)

**The rate, arm by arm** (0.002 minus 0.0003 for one training of a start; addendum 4.8):

- `nullcurves`: k = 5: +0.0147 ± 0.0004 → up. No other k was run at both rates on this test.
- `kreitner`: k = 5: +0.0103 ± 0.0011 → up, THIN. No other k was run at both rates on this test.
- `g1s_units_svc`: k = 5: +0.0198 ± 0.0009 → up. No other k was run at both rates on this test.
- `r2_units_all_svc`: k = 5: +0.0111 ± 0.0018 → up. No other k was run at both rates on this test.

### Giarratano (‡: the validation part is NOT clean for the project's pictures; one training per set)

**The copy.** 15 of 15 cells that the first test also holds are the first test's records again, field for field.

**The rate by itself** (training from scratch at 0.002 minus at 0.0003; mean ± SD over the draws → reading). k = 5: +0.0090 ± 0.0016 → nothing. No other k was run at both rates on this test.

**Each set against training from scratch at the same rate** (addendum 4.3, 4.4, 5). Every start is ONE DRAW of its simulated set: the size of a difference to scratch may hang on that draw, which this experiment does not measure (note of the coordinator, 11:22 UTC).

- `nullcurves` (random curves, a yardstick).
  - k = 5: **it depends on the rate** (ONE TRAINING): at 0.002 the reading is nothing, at 0.0003 it is up. Both at 0.002: +0.0052 ± 0.0033, per draw +0.0032 / +0.0035 / +0.0090, without one image +0.0034 to +0.0060, nothing. Both at 0.0003: +0.0136 ± 0.0104, per draw +0.0181 / +0.0017 / +0.0211, without one image +0.0092 to +0.0154, up, THIN. Chosen on the k images (not an equal-rate comparison): nothing (+0.0052). The first test's unequal difference, made again here (start at 0.0003 minus scratch at 0.002): +0.0047 ± 0.0090, nothing.
- `kreitner` (the earlier simulator (Kreitner et al. 2024), a yardstick).
  - k = 5: **no difference shown** (ONE TRAINING) to training from scratch at the same rate, at either rate. Both at 0.002: -0.0027 ± 0.0061, per draw +0.0003 / -0.0097 / +0.0013, without one image -0.0039 to -0.0011, nothing. Both at 0.0003: +0.0206 ± 0.0264, per draw +0.0277 / -0.0087 / +0.0427, without one image +0.0122 to +0.0232, nothing. The first test's unequal difference, made again here (start at 0.0003 minus scratch at 0.002): +0.0116 ± 0.0251, nothing.
- `g1_units_svc` (the project's set, pattern 'units' ‡; one training).
  - k = 5: **no difference shown** (ONE TRAINING) to training from scratch at the same rate, at either rate. Both at 0.002: +0.0023 ± 0.0074, per draw +0.0027 / -0.0054 / +0.0095, without one image +0.0010 to +0.0029, nothing. Both at 0.0003: +0.0204 ± 0.0277, per draw +0.0139 / -0.0035 / +0.0507, without one image +0.0106 to +0.0226, nothing. The first test's unequal difference, made again here (start at 0.0003 minus scratch at 0.002): +0.0114 ± 0.0268, nothing.
- `g1_sprouts_svc` (the project's set, pattern 'sprouts' ‡; one training).
  - k = 5: **it depends on the rate** (ONE TRAINING): at 0.002 the reading is nothing, at 0.0003 it is up. Both at 0.002: +0.0051 ± 0.0041, per draw +0.0028 / +0.0026 / +0.0098, without one image +0.0029 to +0.0058, nothing. Both at 0.0003: +0.0392 ± 0.0316, per draw +0.0531 / +0.0031 / +0.0615, without one image +0.0249 to +0.0437, up. Chosen on the k images (not an equal-rate comparison): nothing (+0.0051). The first test's unequal difference, made again here (start at 0.0003 minus scratch at 0.002): +0.0303 ± 0.0302, nothing.

**What the second experiment's check wrote from two experiments, held against k = 5 here** (addendum 5; ONE TRAINING per set; ‡ a set of the project, for whose pictures this validation part is not clean). (i) 'At equal rates no start differs from scratch by a point at twenty labels': at k = 5 the statements are **it depends on the rate**: `nullcurves`, `g1_sprouts_svc` ‡; **no difference shown**: `kreitner`, `g1_units_svc` ‡. The mean differences to scratch run from -0.0027 to +0.0052 with both arms at 0.002 and from +0.0136 to +0.0392 with both at 0.0003. (ii) 'On Giarratano with one label the low rate protects what a pre-trained network knows': at k = 5 on this test the rate effect (an arm at 0.002 minus the same arm at 0.0003) reads nothing for training from scratch (+0.0090) and, for the starts: `nullcurves` +0.0005 nothing, `kreitner` -0.0143 nothing, `g1_units_svc` ‡ -0.0091 nothing, `g1_sprouts_svc` ‡ -0.0252 nothing. A start is read as protected by the low rate only where its rate effect reads down.

**One set against another at the same rate** (addendum 4.5; in brackets the mean of every pairing of trainings, with its reading where it has one). ONE DRAW OF EACH SET: every sentence below compares one draw of one simulated set with one draw of another, and NO RANKING OF THE STARTS is drawn from it (note of the coordinator, 11:22 UTC: in the check of another experiment, drawing a simulated set again moved its score before any label by 0.003 to 0.004 of Dice on the validation part of OCTA-500 and by 0.076 to 0.082 of cl-F1 on that of ROSE-1 deep; for this test nothing of the kind was measured; passed on, not verified here; the two trainings of a set do not show it).

- `g1_units_svc` minus `kreitner`.
  - k = 5: **no difference shown** (one draw of each set); at 0.002 nothing (+0.0050); at 0.0003 nothing (-0.0002)
- `g1_sprouts_svc` minus `kreitner`.
  - k = 5: **it depends on the rate** (one draw of each set); at 0.002 nothing (+0.0078); at 0.0003 up (+0.0186 up)
- `g1_units_svc` minus `nullcurves`.
  - k = 5: **no difference shown** (one draw of each set); at 0.002 nothing (-0.0029); at 0.0003 nothing (+0.0067)
- `g1_sprouts_svc` minus `nullcurves`.
  - k = 5: **it depends on the rate** (one draw of each set); at 0.002 nothing (-0.0001); at 0.0003 up (+0.0256 up)
- `g1_units_svc` minus `g1_sprouts_svc`.
  - k = 5: **it depends on the rate** (one draw of each set); at 0.002 nothing (-0.0028); at 0.0003 down (-0.0188 down)
- `kreitner` minus `nullcurves`.
  - k = 5: **no difference shown** (one draw of each set); at 0.002 nothing (-0.0079); at 0.0003 nothing (+0.0069)

**The rate, arm by arm** (0.002 minus 0.0003 for one training of a start; addendum 4.8):

- `nullcurves`: k = 5: +0.0005 ± 0.0074 → nothing. No other k was run at both rates on this test.
- `kreitner`: k = 5: -0.0143 ± 0.0193 → nothing. No other k was run at both rates on this test.
- `g1_units_svc`: k = 5: -0.0091 ± 0.0198 → nothing. No other k was run at both rates on this test.
- `g1_sprouts_svc`: k = 5: -0.0252 ± 0.0277 → nothing. No other k was run at both rates on this test.


## 6. A DESCRIPTION, not a reading: what the builders would add

Everything in this section goes beyond the rule that was fixed beforehand. It is what the two builders see in the tables. None of it is a reading; nothing here is a statement that a start "helps" or "costs"; and none of it ranks the simulated sets: every start is ONE DRAW of its set, and a difference between two of them is a difference between one draw of each (the coordinator's note of 11:22). Points are 0.01 of Dice. The second builder held every number of this section against a computation of its own (`code/fe_second.py`, part B), reworded three points of the first builder's draft that said more than the tables bear (1, 4 and 6), and added what is new in points 3, 5 and 6 and from point 9 on (section 8 lists it).

The means in points of Dice, over the two trainings of a set and over the pairings of two sets:

| in points of Dice, mean over the trainings (a description) | k = 1: both at 0.002 / both at 0.0003 | k = 5: both at 0.002 / both at 0.0003 | k = 20: both at 0.002 / both at 0.0003 |
|---|---|---|---|
| `nullcurves` minus scratch | +2.3 / +2.2 | +2.0 / +1.1 | +0.7 / +0.2 |
| `kreitner` minus scratch | +2.6 / +3.4 | +2.2 / +2.3 | +0.8 / +1.3 |
| `g1lumen_units_inner` minus scratch | +2.9 / +4.2 | +2.2 / +2.8 | +0.7 / +1.3 |
| `g1_units_inner` minus scratch | +2.4 / +3.2 | +1.6 / +1.8 | +0.4 / +0.5 |
| `kreitnerstroke` minus scratch | +2.6 / +3.3 | +2.1 / +2.1 | +0.7 / +1.0 |
| scratch at 0.002 minus scratch at 0.0003 | +1.7 | +1.1 | +1.0 |
| `g1lumen_units_inner` minus `kreitner` (one draw of each set; range over the pairings of trainings) | +0.3 (+0.1 to +0.5) / +0.9 (+0.7 to +1.0) | +0.0 (-0.1 to +0.1) / +0.5 (+0.4 to +0.5) | -0.1 (-0.2 to -0.0) / +0.0 (-0.2 to +0.2) |
| `g1_units_inner` minus `kreitner` (one draw of each set; range over the pairings of trainings) | -0.3 (-0.4 to -0.2) / -0.2 (-0.3 to -0.0) | -0.6 (-0.8 to -0.4) / -0.5 (-0.6 to -0.5) | -0.4 (-0.6 to -0.3) / -0.8 (-0.8 to -0.7) |
| `g1lumen_units_inner` minus `nullcurves` (one draw of each set; range over the pairings of trainings) | +0.6 (+0.2 to +1.0) / +2.1 (+1.8 to +2.4) | +0.2 (-0.1 to +0.5) / +1.6 (+1.4 to +1.9) | -0.0 (-0.2 to +0.2) / +1.0 (+0.7 to +1.4) |
| `g1_units_inner` minus `nullcurves` (one draw of each set; range over the pairings of trainings) | +0.1 (-0.3 to +0.4) / +1.0 (+0.7 to +1.3) | -0.4 (-0.7 to +0.0) / +0.7 (+0.4 to +0.9) | -0.4 (-0.6 to -0.1) / +0.3 (-0.0 to +0.5) |
| `g1lumen_units_inner` minus `g1_units_inner` (one draw of each set; range over the pairings of trainings) | +0.6 (+0.3 to +0.8) / +1.1 (+0.9 to +1.2) | +0.6 (+0.4 to +0.7) / +1.0 (+0.9 to +1.0) | +0.3 (+0.2 to +0.5) / +0.8 (+0.7 to +0.9) |
| `kreitner` minus `nullcurves` (one draw of each set; range over the pairings of trainings) | +0.3 (+0.0 to +0.6) / +1.2 (+0.9 to +1.5) | +0.2 (-0.1 to +0.5) / +1.2 (+0.9 to +1.5) | +0.1 (-0.0 to +0.2) / +1.0 (+0.7 to +1.3) |
| `kreitnerstroke` minus `kreitner` (one draw of each set; range over the pairings of trainings) | +0.0 (-0.0 to +0.1) / -0.1 (-0.2 to -0.0) | -0.1 (-0.2 to -0.0) / -0.2 (-0.3 to -0.2) | -0.1 (-0.1 to -0.1) / -0.3 (-0.3 to -0.2) |
| `g1lumen_units_inner` minus `kreitnerstroke` (one draw of each set; range over the pairings of trainings) | +0.3 (+0.1 to +0.4) / +1.0 (+0.9 to +1.0) | +0.1 (+0.1 to +0.1) / +0.7 (+0.7 to +0.7) | +0.0 (-0.0 to +0.1) / +0.3 (+0.2 to +0.5) |
| `g1_units_inner` minus `kreitnerstroke` (one draw of each set; range over the pairings of trainings) | -0.3 (-0.4 to -0.2) / -0.1 (-0.2 to -0.0) | -0.5 (-0.6 to -0.3) / -0.3 (-0.3 to -0.3) | -0.3 (-0.4 to -0.2) / -0.5 (-0.5 to -0.5) |

1. **What any pre-training gives with one label, and how much of it random curves give (one draw of each set).** With one OCTA-500 label a network that was pre-trained on nothing but random bright curves on noise ends 2.0 to 2.6 points above training from scratch at either rate (the rule reads that: random curves help), and with five labels 1.7 to 2.2 points above it at 0.002. The first test had +0.3 and -0.2 for random curves in these cells; the difference is the rate effect of 1.7 and 1.1 points in its from-scratch arm. Held beside the project's lumen-label set, as means of the two trainings: at 0.002 random curves are 2.3 points above scratch with one label where the lumen-label set is 2.9, and 2.0 where it is 2.2 with five; at 0.0003 they are 2.2 where it is 4.2, and 1.1 where it is 2.8. So of what a pre-trained start was worth over scratch in this experiment, most was also had from pictures with no anatomy in them at 0.002, and about half at 0.0003.
2. **What the project's pictures add over random curves shows at the slow rate and hardly at the fast one (one draw of each set).** `g1lumen_units_inner` minus random curves, over the four pairings of trainings: +1.8 to +2.4 points at k = 1, +1.4 to +1.9 at k = 5 and +0.7 to +1.4 at k = 20 when both run at 0.0003; +0.2 to +1.0, -0.1 to +0.5 and -0.2 to +0.2 when both run at 0.002. The earlier simulator minus random curves does the same (+0.7 to +1.5 at 0.0003 over the three k; -0.1 to +0.6 at 0.002). Two ways to read this, neither of which the experiment tests: at 0.0003 a run of 500 to 1,000 steps stays nearer to where it started, so that what the start knows shows at its end, while at 0.002 the same steps carry any start that has learnt "bright curves on noise" to nearly the same place; or at 0.0003 the arms that start far from the task (scratch, random curves) are simply not trained out, which point 3 shows for scratch.
3. **The rate on OCTA-500, and what "both at 0.0003" compares with.** The higher rate ended higher for every arm at every k: 0.002 minus 0.0003 is +1.7, +1.1 and +1.0 points from scratch (k = 1, 5, 20), +1.4 to +2.0 for random curves, +0.5 to +1.1 for the earlier simulator (its stroke-label form +0.7 to +1.1), +0.8 to +1.0 for `g1_units_inner` and +0.3 to +0.5 for `g1lumen_units_inner`; it is so in 89 of 90 arm-draws, and the k training images choose 0.002 in 90 of 90. (This describes validation scores; no statement about a start "at its best rate" is made from it.) So, unlike on Giarratano with one label in the second experiment, the low rate protected nothing here: it cost every arm, scratch and random curves most and the lumen-label set least. And the from-scratch arm at 0.0003 has not finished training: its training loss at the end is 0.80, 0.76 and 0.57 (k = 1, 5, 20) where the same arm at 0.002 ends at 0.25, 0.25 and 0.20 and every pre-trained arm, at either rate, at 0.16 to 0.24; one of its three runs at every k has a ceiling of its output; and it fits its own k training images worse (0.878, 0.883, 0.891 against 0.896, 0.892, 0.899 at 0.002). "Start minus scratch with both at 0.0003" therefore holds a start against a from-scratch arm that is further from finished than the one at 0.002, and for the lumen-label set and the earlier simulator it is the larger of the two equal-rate differences at every k (lumen-label set, mean of its trainings: 4.2 against 2.9 points with one label, 2.8 against 2.2 with five, 1.3 against 0.7 with twenty); for random curves it is the smaller one with five and twenty labels. Where the statement is "it depends on the rate" because 0.0003 reads up and 0.002 reads nothing (twenty labels: the lumen-label set and the earlier simulator), this stands beside it. It is the saving of training time of rule 7, seen from the side of the from-scratch arm.
4. **Twenty labels.** At 0.002 all nine saved networks end above training from scratch in every one of the three draws (27 of 27), by 0.3 to 0.9 points in the mean: under the floor of the rule, so "nothing", and of the same size for random curves (+0.6, +0.9) as for the lumen-label set (+0.7, +0.8). At 0.0003 the lumen-label set and the earlier simulator are 1.2 to 1.4 points above scratch (read up), `g1_units_inner` half a point and random curves 0.0 to 0.5. As a description: with twenty labels and this network a pre-trained start, whatever it was pre-trained on, ended a few tenths of a point to nine tenths above training from scratch at 0.002, the rate that the training images choose; it ended more than a point above it only at 0.0003, for two of the five sets, against the from-scratch arm of point 3.
5. **Before any label, and after (rule 12 of the first addendum: a description, never a reading).** The two saved networks of the lumen-label set score 0.874 and 0.876 on this validation part without any real label. That is above training from scratch on one labelled image (0.867 at 0.002, 0.851 at 0.0003) and level with training from scratch on five (0.878, 0.867); with twenty, scratch is at 0.895 (0.885). One labelled image moves the lumen-label network by about two points (to 0.895 and 0.898 at 0.002), nineteen more by under one (0.902, 0.903). The other starts gain more from the first label because they start lower (at 0.002: the earlier simulator from 0.787 and 0.790 to 0.893 and 0.894; its stroke-label form from 0.825 to 0.894; `g1_units_inner` from 0.833 and 0.832 to 0.890 and 0.892; random curves from 0.604 and 0.587 to 0.887 and 0.893), and after it all nine saved networks lie within 1.1 points of each other at 0.002 (0.887 to 0.898) and within 2.4 at 0.0003 (0.870 to 0.894). Where the lumen-label set stands apart from every other start is before any real label; one labelled image closes most of every gap.
6. **The label rule on the same pictures.** `g1lumen_units_inner` ends above `g1_units_inner` in all 24 pairings of trainings, rates and k that were formed, and in every draw of each (72 of 72), by 0.15 to 1.2 points (0.9 to 1.2 at 0.0003 with one and five labels). By the rule this is "it depends on the training" at one and five labels (single pairings read, at the floor) and "no difference shown" at twenty; it is not "a better start". The two sets are the same draw of the same pictures under two label rules, with two trainings of each; before any label they lie 4.1 to 4.4 points apart, so about seven eighths of the label rule's lead is gone after one real labelled image at 0.002 and three quarters at 0.0003 (means over the four pairings: 0.55 and 1.06 points left of 4.25).
7. **Two trainings of one set** end 0.00 to 0.58 points apart after the labels (random curves 0.24 to 0.58, the earlier simulator 0.00 to 0.15, the lumen-label set 0.05 to 0.28, the picture-label set 0.01 to 0.27; means over the three draws) and 0.1 to 0.3 apart before any (random curves 1.7). That is small beside the differences to scratch with one and five labels, and as large as the differences between two simulators at 0.002, which is why "it depends on the training" stands wherever a difference between two sets sits near the floor. What two DRAWS of one set lie apart is not measured here.
8. **The stroke-label form of the earlier simulator** (one training) stands 3.5 to 3.8 points above the authors' labels before any real label (0.825 against 0.787 and 0.790) and level with them after one, five or twenty labels (-0.3 to +0.1 points, at either rate). A lead that came from a label policy nearer to the graders' is gone after a single labelled image. The project's lumen-label set minus the stroke-label form: +0.1 to +0.4 points at 0.002 and +0.9 to +1.0 at 0.0003 with one label, +0.1 and +0.7 with five, 0.0 to +0.5 with twenty: the same picture as against the authors' labels. The question of the first test's check, whether a lead of a project set over `kreitner` on OCTA-500 is a lead of the label rule, has no lead to work on here: by the rule no set of the project is a better start than the earlier simulator in either label form, and the small differences at 0.0003 are the same over both.
9. **ROSE-1 superficial at five labels (‡; one training per set; one draw of each set).** What the second experiment's check described at twenty labels is there at five. Every start ends within a point of training from scratch at either rate (-0.0 to +0.8 points with both at 0.002; -0.8 to +1.0 with both at 0.0003); the earlier simulator is the highest of the four (+0.8, +1.0) and `g1s_units_svc` the lowest (-0.0, -0.8), below the earlier simulator in every draw at both rates. The higher rate gives training from scratch 1.2 points, the earlier simulator and `r2_units_all_svc` about as much (1.0, 1.1), random curves 1.5 and `g1s_units_svc` 2.0: 0.75 points more than it gives scratch (0.75 / 0.54 / 0.97 in the three draws). So the 2.0 points that the first test read as a cost of `g1s_units_svc` at five labels are 1.2 points of rate and 0.8 that remain against scratch at the equal low rate (in every draw; under the floor), and nothing remains at the equal high rate; at twenty labels the second experiment's check had 1.0 of rate, 0.8 and 0.1. The control that missed the floor by 0.0002 at twenty labels (scratch at 0.0003 against scratch at 0.002: -0.0098) clears it at five (-0.0123; [Left out of this copy: the range without one picture of ROSE-1.] without one image). All 15 arm-draws end higher at 0.002, and the k training images choose 0.002 in 15 of 15.
10. **Giarratano at five labels (‡; one training per set; one draw of each set): what there is sits in two draws of three, at the slow rate.** With both arms at 0.002 every start ends within about half a point of scratch in the mean (-0.3 to +0.5). With both at 0.0003 the four starts are 1.4 to 3.9 points above scratch in the mean, and that is two draws: in draws 0 and 2 they end 1.4 to 6.1 points above scratch (random curves +1.8 and +2.1; the earlier simulator +2.8 and +4.3; `g1_units_svc` +1.4 and +5.1; `g1_sprouts_svc` +5.3 and +6.1), in draw 1 within a point of it (+0.2, -0.9, -0.4, +0.3). Draws 0 and 2 are the two draws whose five regions leave training from scratch low (0.812 and 0.822 at 0.002, where draw 1 has 0.872). In those two draws all four starts end LOWER at 0.002 than at 0.0003 (random curves by 0.5 and 0.3 points, the earlier simulator by 1.7 and 3.2, `g1_units_svc` by 0.1 and 3.2, `g1_sprouts_svc` by 4.0 and 4.2) while training from scratch ends higher (1.0, 0.9); in draw 1 every arm ends higher at 0.002 (0.5 to 0.9). So what the second experiment's check wrote of one label, that on Giarratano the low rate protects what a pre-trained network knows, is seen again at five labels in two draws of three; by the rule no rate effect reads, because the third draw has the other sign. The k training images choose 0.002 in all 15 arm-draws, and for the four starts that is the rate with the lower validation score in 8 of 12: the one thing by which a rate may be chosen chooses, on this test, the rate at which the starts lose what they brought (the starts fit their five training regions better at 0.002, 0.894 to 0.899 against 0.889 to 0.892). And as the first test's check found with one region: the two sets of the project score 0.843 and 0.842 on this validation part before any label; after five labelled regions they are at 0.838 and 0.841 at 0.002 (training from scratch: 0.836) and at 0.847 and 0.866 at 0.0003 (0.827).
11. **ROSE-1 superficial with one label (‡; † every difference in this point is formed between a record of this experiment and records of the two earlier ones: a description by the addendum's 4.11, one training per set).** The arm that the second experiment's tables lacked on this test, training from scratch at 0.0003 with one label, is 0.7343 here. With it the table of one label has the shape of those of five and twenty: the rate is worth 0.95 points to training from scratch (1.30 / 0.83 / 0.73 in the three draws; by the criteria of the rule nothing, NEAR THE FLOOR), every start is within a point of scratch at the same rate (+0.1, +0.8, -0.95 and +0.4 points at 0.0003 †; +0.6, +0.9, -0.0 and +0.6 at 0.002, the second experiment's own numbers), and the 1.9 points that the first test read as a cost of `g1s_units_svc` are half rate and half a deficit at the equal low rate that would not read (-0.95; [Left out of this copy: the range without one picture of ROSE-1.] without one image). On Giarratano the same arm was cut by the budget rule: whether the first test's 5.8 and 5.9 points with one Giarratano region hold against training from scratch at 0.0003 is still not measured.

## 7. What the experiment cannot say

- **Three draws.** They show a direction, not a size; a cell with no true difference passes "one sign, mean above spread" in 21 of 100 cases. All draws are scored on the same validation images.
- **Ten validation images** (OCTA-500; five on ROSE-1, nine regions on Giarratano). The range without one image stands beside every reading; what other images would do is not known. A floor of 0.010 cannot tell 0.0098 from 0.0103 on that few images: several statements here ("it depends on the training", "the better rate differs by k", every THIN and NEAR THE FLOOR) are the floor.
- **One small network of 118,305 parameters**, for which pre-training may have little to give once twenty labels are there. A larger network is another experiment.
- **Designed after two experiments were seen**, on the same validation images, draws and starts: a third look with the arms completed, not a replication. The starts were chosen from zero-label tables of development parts that contain the validation parts; the rate 0.0003 was chosen on validation parts with the earlier simulator's network.
- **Two rates, 0.0003 and 0.002.** No rate between them or above, none tuned per arm, no other number of steps. "At equal rates" means at these two. The column "chosen on the k images" chose 0.002 for every arm in every draw of OCTA-500: on this test it could tell nothing that the 0.002 column does not. And at 0.0003 the from-scratch arm is not trained out in 500 to 1,000 steps (section 6, point 3): whether a difference at 0.0003 would remain against a from-scratch arm that is, the experiment cannot say; it has no longer run.
- **One draw of every simulated set** (the coordinator's note of 11:22 UTC, passed on, not verified here: drawing a set again moved its score before any label by 0.003 to 0.004 of Dice on this validation part of OCTA-500). A difference between two simulated starts is a difference between one draw of each; the size of "start minus scratch" may hang on the draw too. Two trainings of a set do not show it. No ranking of the starts is drawn here.
- **Two trainings of a set, not more**, and one of the stroke-label form and of every start on ROSE-1 superficial and Giarratano.
- **One null set and one earlier simulator.** "Random curves" are THESE random curves; the earlier simulator has its authors' label cuts (and, in group c, stroke labels with one training).
- **Not a statement about use of labels.** The runs from scratch are not converged at 500 to 1,000 steps; by rule 7 no gain here speaks for more than a saving of training time.
- **The validation parts of ROSE-1 and Giarratano are not clean for the project's pictures** (‡), and each set there has one training. The OCTA-500 copy is provisional and about a fifth of its eyes are diseased (protocol, section 11). The labels are their graders' policy (on OCTA-500 strokes over the large vessels).
- **Not the test parts.** Whatever this shows is to be confirmed once, on the test parts, with rules fixed first.

## 8. What was changed after seeing a number of this experiment

Nothing that decides a number or a reading. `addendum.md` is the file that was fixed at 07:56:09 (same SHA-256); the six files whose SHA-256 every record carries were last changed before it, and one version of them is among the records. In the order of the clock (the log has each with its time).

**The first builder (07:40 to 13:54 UTC), by its own account in the log:**

- **Before any number of a variant was read by it** (its first look at a table was 08:38): the table maker `fe_tables.py` (07:58 to 08:00; one line changed 08:07 so that a run from scratch of the second experiment is named as that experiment's in the tables of ROSE-1 and Giarratano), the second computation `fe_check.py` (08:04), the answer generator `fe_answer.py` with the fixed forms of words of section 5 (08:05; one function changed 08:27 so that a cell with one rate says so), and the planted test of the table maker on hand-made records.
- **The machine, not the numbers** (08:02 to 08:07): `code/fe_turns.py` and the switch `--no-turn-wait` of `fd_queue.py`, after the queue had kept the other queue waiting; the wait for the other queue 90 s, then 30 s. Neither file is among the six that the records name.
- **After numbers were seen:**
  - 08:59 `code/fe_rows.py` (the rows of the summary that is handed on);
  - 11:26 `code/fe_answer.py`, three places, on the coordinator's note of 11:22: the words "(one draw of each set)" in every sentence of the reading about two simulated starts, and the two headings that say what one draw means (the file before the change: `logs/fe_answer_before_the_note_of_1122.py`). Words only;
  - 11:27 `code/fe_answer.py`: the table of means in points for section 6 (a description);
  - 11:28 `code/fe_tables.py`, one line (the file before: `logs/fe_tables_before_1129.py`): the mean of a training with fewer than three draws is not listed as a mean beside a set's reading while a block is running. No complete cell changes; the planted test holds again;
  - 12:13 `code/fe_answer.py`: the sentence on what was cut is written from the queue's log;
  - 12:13 to 12:43: a draft of sections 0, 3 and 6 to 11 for OCTA-500 (kept as it was: `logs/answer_*_before_the_second_builder.md`, `logs/answer_of_1244_first_builder.md`).
- **Its expectations, written at 07:56 before the first training, and what came** (the log has them): the three planted cells are the first test's records (held); training from scratch at 0.0003 is below 0.002 on OCTA-500 by 2 to 5, 1.5 to 3 and 1 to 2 points at k = 1, 5, 20 (too large: 1.7, 1.1, 1.0); a saved network at 0.002 ends within half a point of its run at 0.0003 (WRONG: every saved network ends higher at 0.002, by 0.3 to 2.0 points); at the slow rate every simulator reads up at k = 1 and 5 (held; of random curves, which it had not counted among them, one training reads nothing at k = 5); at the fast rate `g1lumen_units_inner` one to two points above scratch at k = 1 and under a point at k = 5 (too small: 2.8 to 3.0 and 2.2); it did not expect random curves to help at the fast rate at all (WRONG: 2.0 to 2.6 points at k = 1); nothing reads against the earlier simulator (held); the two trainings of a set end within half a point (held for the three simulators, 0.0 to 0.3; random curves 0.2 to 0.6).

**The second builder (from 14:00 UTC).** It came in when OCTA-500 and ROSE-1 superficial were complete and Giarratano had two of its three draws, and read every table at once: EVERYTHING it wrote or changed was written after numbers were seen. It wrote no expectation beforehand and claims none.

- 14:05 to 14:06 `code/fe_second.py`, new (run on the records of 14:06, 14:22 and 14:26): a computation of its own from the records of the three experiments (part A: the tables "start by rate" of ROSE-1 superficial and Giarratano a second time; part B: the ranges, counts and means that the prose states; part C: the records by block and the queue's list). It decides no number.
- 14:09 to 14:30 `code/fe_answer.py` (the first builder's file: `logs/fe_answer_before_the_second_builder.py`; three small scripts that made part of the changes are kept, `code/fe_fill_2.py` to `fe_fill_4.py`). Four forms of words ADDED to section 5 for outcomes that had none: the rate effect on a test of which one k was run at both rates (the first builder's function said nothing with fewer than two k, so ROSE-1 superficial and Giarratano had no line on the rate); the sentence that section 5 of the addendum fixes for a rate effect that reads ("the first test's unequal difference holds a rate effect of that size"); the last item of section 5 of the addendum (what the second experiment's check wrote, held against five labels), filled by counting the statements of the sets; and a k at which training from scratch was run and no start (the first builder's forms said "not run" of every set there). One heading CORRECTED: under ROSE-1 and Giarratano the sentence on one draw of a set said "on this validation part of OCTA-500". One row added to the tables "start by rate" of OCTA-500: what the higher rate gives a start beyond what it gives scratch, per draw (the row of the second check's F6.3; a description). For the tables of section 4: a row for a single arm, the mark ‡ beside a set of the project, a heading above each table "start by rate" of ROSE-1 superficial and Giarratano, and a k without a start is left out of the overview. One function for section 10 (what `fe_second.py` found).
- 14:19 `code/fe_return.py`, new: the rows of the summary that is returned, read from `results.json`.
- The text of this answer, from the first builder's draft (kept under `logs/`):
  - section 0: who wrote; "every start minus scratch of the first test was short by that much" became the sentence that the addendum fixes (a rate effect of that size, in two exact parts); added: which of the first test's five-label gains hold, the cost it read for random curves at twenty labels in its two parts, "carried at 0.0003 only", the points on ROSE-1 superficial and Giarratano;
  - section 3: the change of builder; the queue that took turns from 10:06 to 11:14 was the check of the OTHER experiment (the draft said "of the same experiment"); by both logs the queue of `eval/draws/build` took turns from 11:51, not from 12:15; the count of planted checks (148 in the file, 147 before the queue);
  - section 6: point 1 no longer says that the gains "are for the larger part not gains of a simulated anatomy" (that holds at 0.002 and not at 0.0003, where random curves have about half; and it is one draw of each set); point 4 no longer says "at the better rate" (the addendum allows no statement "at its best rate" from validation scores: the rate is named, and that the training images choose it); point 6 no longer calls the lumen-label set "the better start" than the picture-label set (the rule gives "it depends on the training" and "no difference shown"); four ranges corrected by a tenth of a point, because the draft had rounded numbers that were already rounded (the earlier simulator minus random curves at 0.002: +0.6, not +0.7; the rate effect of the stroke-label form from +0.7, of `g1_units_inner` to +1.0, of `g1lumen_units_inner` to +0.5); NEW: the end loss, the ceiling and the fit of the from-scratch arm at 0.0003 (point 3), the row before any label (point 5), what remains of the label rule's lead (point 6), the points on ROSE-1 superficial and Giarratano (from point 9);
  - section 7: two limits added (a from-scratch arm at 0.0003 that is not trained out; two trainings and not more);
  - section 9, the paragraph for the owner, rewritten: by the rule first, then a description that is marked. The draft's sentences that went: "with twenty: ... at the better rate it is under a point", "what the simulated anatomy adds", "what does not stand is that the gain comes from the simulated eyes being like eyes: at the better rate most of it is had from random curves" (a ranking of two sets from one draw of each, stated as a finding), and "under a point when twenty are there" (at 0.0003 the lumen-label set is 1.2 and 1.4 points above scratch, and that is read);
  - sections 10 and 11: what the second builder checked and did not do.
- It trained nothing, ran no planted test again, and changed neither the addendum, nor a file whose SHA-256 the records carry, nor the table maker, nor the first builder's second computation, nor the queue or its order.

- **No cell was added, repeated or left out** by hand by either builder, no start exchanged, no rule changed, no training started or stopped by hand after 08:07. What was cut was cut by the budget rule of the addendum.

## 9. For the owner, in plain words

The question: with one, five and twenty real labelled images on OCTA-500, is a network that was pre-trained on this project's simulated eyes a better start than training from scratch at the same learning rate, and is it a better start than the earlier simulator or than random curves? "The same rate" was tried twice: both arms at 0.002 and both at 0.0003. The project has two sets on this test (the same simulated pictures, with the large vessels labelled by their lumen and labelled as read from the picture), and each set was pre-trained twice. Points are hundredths of Dice on the ten validation eyes.

**Against training from scratch at the same rate, by the rule that was fixed beforehand:**

- **One label: yes, for both sets.** The lumen-label set ends 2.8 and 3.1 points above scratch when both are trained at 0.002, and 4.2 and 4.3 points when both are trained at 0.0003 (first and second pre-training). The picture-label set: 2.3 and 2.4, and 3.1 and 3.3. Every draw and both pre-trainings agree.
- **Five labels: yes, for both sets.** 2.2 points at 0.002 and 2.8 at 0.0003 for the lumen-label set; 1.5 to 1.8 points for the picture-label set.
- **Twenty labels: not shown.** For the lumen-label set it depends on the rate: 0.7 and 0.8 points above scratch at 0.002, which is under the one point that the rule asks for and reads as nothing; 1.2 and 1.4 points at 0.0003, which reads as a gain. With the rate chosen on the twenty training images themselves (they choose 0.002, for every arm), nothing is read. For the picture-label set no difference is shown (0.3 to 0.5 points at either rate).
- So the gains that the first test showed on OCTA-500 with one and five labels were not made by its two different rates: they hold with the rates equal, at both rates and for both pre-trainings. Its own numbers (2.5 and 1.6 points for the lumen-label set) held a rate effect: a network from scratch ends 1.7 and 1.1 points lower at 0.0003 than at 0.002.
- By the rule that was fixed before the first test, none of this speaks for more than a saving of training time: a network from scratch has not finished learning in 500 to 1,000 steps, the gain is not there at both rates with twenty labels, and it is not above four points at both rates.

**Against the earlier simulator (Kreitner et al. 2024): not shown, at any number of labels** (one draw of each set; no ranking of the sets is drawn). The lumen-label set is 0.1 to 0.5 points above it at 0.002 and 0.7 to 1.0 at 0.0003 with one label (one comparison of eight reads as a gain, thinly), within about half a point of it with five labels and within a quarter of a point with twenty. The picture-label set is below the earlier simulator in every comparison, by up to 0.8 points; that is not read either.

**Against random curves: not shown as a better start, and what there is hangs on the rate** (one draw of each set). Random curves, pictures with no anatomy in them, are themselves a start that helps with one label: 2.0 to 2.6 points above scratch at either rate. At 0.002 the lumen-label set is 0.2 to 1.0 points above random curves with one label and within half a point of them with five and twenty; one comparison of twelve is read. At 0.0003 it is 1.8 to 2.4 points above them with one label and 1.4 to 1.9 with five, read as a gain in every comparison, and 0.7 to 1.4 with twenty, read in two of four. The rule's word for that is "carried at 0.0003 only", not "a better start". The picture-label set is not shown to differ from random curves, except in two comparisons of four with one label at 0.0003.

**A description, which goes beyond the rule** (section 6 has it in full):

- On this test and with this small network, pre-training on any pictures of bright curves was worth two to three points with one labelled image and 1.5 to 2.2 with five when everything is trained at 0.002, and random curves gave most of what the project's eyes gave there (2.3 of 2.9 points with one label, 2.0 of 2.2 with five; one draw of each set). What the simulated eyes add over random curves shows at 0.0003, a rate at which a network from scratch is not trained out in these few steps.
- 0.002 ended higher than 0.0003 for scratch and for every start on OCTA-500 (89 of 90 times), and the training images choose it every time. The slower rate that the first test gave its pre-trained networks protected nothing here, unlike on Giarratano with one label.
- With twenty labels every pre-trained start, random curves included, ended 0.3 to 0.9 points above scratch at 0.002, in every draw: under the rule's floor, and no larger for the project's eyes than for random curves.
- Where the lumen-label set stands apart is with no real label at all: 0.874 and 0.876, where the earlier simulator has 0.787 and 0.790 (0.825 with stroke labels), and where training from scratch reaches 0.867 with one labelled image and 0.878 with five. One real labelled image closes most of that gap for every start.

**ROSE-1 superficial and Giarratano with five labels** (the validation parts there are not clean for the project's pictures, and every set was pre-trained once). By the rule: on ROSE-1 superficial no start, the project's two included, is shown to differ from training from scratch at the same rate; the two points that the first test counted against the project's stricter-label set at five labels hold 1.2 points of its two rates, and what is left (0.8 points when both arms are slow, nothing when both are fast) is not read. On Giarratano nothing is read when both arms are trained at 0.002; at 0.0003 the project's sprouts set ends 3.9 points above scratch, which is read, and its units set 2.0, which is not (one draw of three goes the other way): it depends on the rate. A description: on Giarratano the gain sits in two of the three draws and at the slow rate only, and the training images would have chosen the fast one.

All of it under the limits of section 7: three draws, ten validation images, one small network, two rates, one draw of every simulated set and two pre-trainings of it, a third look at the same images after two experiments had been seen, nothing confirmed on a test part.

## 10. What was checked

- The second computation (`code/fe_check.py`, code of its own: it imports nothing of the table maker or of the first test's rule): 5131 values agree with `results.json` (3245 numbers, 593 readings, 393 marks, 72 statements, 42 carried, 786 ranges); 0 differ.
- Its audit of the records: 260 files, 243 trainings and 17 readings, each a cell of the plan with the plan's images, steps, rate, seed and saved network; 1 version(s) of the code; faults: 0; records that overlap in time: 0; the first record started 141 s after the addendum was fixed; files under build/ that could hold a network, an array or a picture: 0 of 582. The first test's cells made again, by this code: OCTA-500 45 of 45 identical; ROSE-1 superficial 15 of 15 identical; Giarratano 15 of 15 identical.
- The second builder's computation (`code/fe_second.py`, code of its own: it imports nothing of the table maker, of the first test's rule or of `fe_check.py`; written after numbers were seen). Part A, the tables 'start by rate' of ROSE-1 superficial and Giarratano, in which this experiment's means stand beside the two earlier experiments' and which `fe_check.py` does not cover: 1116 values agree with `results.json` (the means and the experiment each comes from, what the higher rate gives, a start against scratch at each rate, the first test's unequal difference, the readings, the marks and the daggers); 0 differ. Part B, the ranges, counts and means that sections 0, 6 and 9 state: computed from the records and held against the text by eye, sentence by sentence. Part C: 243 of the 270 planned trainings and 17 readings have a record; 15 of the 18 blocks are whole and the others have none (d1s giarratano, d1p rose1_svc, d1p giarratano); records that are no cell of the plan: 0; records that overlap in time: 0; versions of the code among the records: 1; first record started 2026-12-04 07:58:30 UTC, last ended 2026-12-04 14:25:44 UTC.
- The planted tests, 147 of 147 checks in six sections before the blocks of the queue (section 3; 148 of 148 in `tests_out/results.json` since a check of the table maker was added); not run again after the change of builder. The three planted cells and every other cell that the first test also holds are the first test's records again (the tables, 4.9, and the second computation count them separately).
- The test parts: the guards are the first test's file (same SHA-256 in every record); a job loads the training and the validation part of its test through the guarded loader and nothing else; the table maker, the two second computations and the answer generator read records only. No file under `build/` holds a network, an array or a picture; nothing was written under `restricted/`, and nothing into `eval/weights` (no pre-training was made). ONE SLIP of the second builder's, to be known: at 14:07 a script that looked up how long the pre-training of the saved networks had taken opened, beside their development records in `eval/runs_dev`, three records of the harness's own earlier runs in `eval/runs` (`sim__nullcurves`, `sim__kreitner` and `sim__kreitnerstroke` on OCTA-500, seed 0), which hold scores of the TEST part. It printed their steps, rate, training time, seed and date and nothing else: no score was read or printed, and no picture or label of a test part was opened, read or listed. The development records alone would have answered the question.
- ROSE: numbers only.
- NOT checked by either builder: where the renderer's reference was fitted (passed on from the first addendum); the finding of the coordinator's note that one simulated set is one draw (passed on); the first test's and the second experiment's records beyond the cells made again here and the numbers that stand beside this experiment's in the tables of ROSE-1 and Giarratano (read from their records by two pieces of code, not held against their own tables).

## 11. Not done

- **Cut by the budget rule** (the queue's words at its end, 14:25:51: "THE BUDGET: 180.2 min of jobs so far, the block 'd1s giarratano: k=1, scratch at 0.0003' is planned at 1.4 min, the budget is 180 min; this block and those after it are not run"): training from scratch at 0.0003 with one label on Giarratano (3 trainings), and the first test's four starts at 0.0003 with one label made again on ROSE-1 superficial and on Giarratano (12 and 12). So on Giarratano nothing was run at one label, and the arm that the second experiment's tables lack there is still missing; on ROSE-1 superficial the slow-rate differences at one label are formed against the first test's records of the starts and are † descriptions. Nothing was run in another order to mend it.
- No second training of a set on ROSE-1 superficial and Giarratano (the plan had none; `g1s_units_svc` has only one saved network).
- **No second DRAW of a simulated set** (the coordinator's note of 11:22, point 3). The addendum allows no added training ("no block is added"; 4.10: no cell is added once the first training has been made), so nothing was trained for it here. What a null start of that kind would cost, for the coordinator to decide: the pre-training of one saved network on a second draw of one set is 2,000 steps, 211 to 217 s of training in the development records of the project's four saved networks on OCTA-500 (about 4 minutes a job); its fine-tunings in this design on OCTA-500 are 18 trainings (k = 1, 5, 20, three draws, both rates), about 14 minutes at this morning's pace, and one reading before any label takes seconds. So one further draw of one set costs about 18 minutes of queue with one training and about 36 with two; the two label forms of the project's pictures share their pictures, so one new draw of the pictures serves both at twice that. Drawing the pictures again is the work of the stage that makes the sets; it was not measured here. (A separate stage, `eval/draws/build`, has had a queue of its own on the machine since 11:50 and took turns with this one; neither builder read its results, and nothing of it is used here.)
- No rate other than 0.0003 and 0.002; no other number of steps (in particular no longer run at 0.0003, which point 3 of section 6 asks for); no other network; no test part.
- No significance test: the readings are the fixed rule on three per-draw differences.
- The planted tests were not run again by the second builder, and no training was made again by it to check a record: the records rest on the first builder's planted tests, on the 75 cells that are the first test's records again, and on the two audits.
- No chart was made.
