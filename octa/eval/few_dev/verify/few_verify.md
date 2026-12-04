# Independent check of the few-label test in its development form (`eval/few_dev`)

Written on 4 December 2026 between 04:46 and 05:18 UTC by a checker who built nothing of the test and ran none of its
trainings. Checked: `addendum.md`, `code/`, the 196 records in `runs/`, `results.md`, `results.json`, `log.md` and the
logs of the queue. Everything below was computed by code of my own (`verify/code/`, outputs in `verify/out/`, running log
`verify/log.md`); the colleagues' table maker (`fd_tables.py`) and reading script (`fd_reading.py`) were not imported.
A point is 0.01 of a score. Validation parts only: nothing here, and nothing in the experiment, was confirmed on a test
part, and no test part was opened, read or listed by me (their files were looked at with `stat` alone, by constructed
paths).

## 0. The verdict in brief

1. **No leak found**, by methods that would each have found one (section 1). The test parts were not opened by
   this experiment; no validation image was trained on; every threshold comes from the k images; the draws are the
   protocol's and the same for every start; the addendum and the code were not changed after the first record; each of
   the 16 starts is the network of a run on simulated pictures alone. **Three impurities are real, were known to the
   colleagues and stand beside their numbers:** the renderer behind all eight project sets was fitted on picture
   statistics of ROSE-1 scans 01 to 30 and Giarratano regions 1 to 30, validation parts included (I read the script
   that does it); the starts were chosen from tables that contain the validation parts; and the rate for training
   further was chosen on four cells of this very plan. OCTA-500's validation eyes are clean in the first respect.
2. **Every number comes out again.** All 60 cells, 16 rows before any label, 120 paired differences with their readings,
   40 readings over k and 16 readings of labels or training time agree with `results.json` to 1e-9. Eight of the 180
   trainings were made again, four by a script of mine and four through the colleagues' own code path under a watch on
   every file it opens: each gives its record to the last digit (largest difference of any image's score 0.0).
3. **The readings are computed as the addendum fixed them, and the colleagues' sentences are cautious.** Of the 15
   statements I attacked (section 3): 4 stand, 9 stand with a limit, 1 does not stand as worded ("better use of
   labels" on Giarratano), 1 cannot be decided (the stricter new label against the null set on ROSE-1 superficial).
4. **What it comes to** (section 4): with these settings a network that starts from the project's simulated pictures is
   a sound start and, with one to five labelled images, a better one than from scratch on two tests of four (OCTA-500,
   Giarratano); it is not shown to be a better start than the earlier simulator of another group anywhere except by one
   and a half to two points on Giarratano, on regions the project's renderer has seen; on ROSE-1 superficial it is no
   help and one of the sets costs two points; with 20 labelled images nothing is gained on any test with mask labels.
   What is gained with few labels is, where it can be told, a head start in training time or the network's score before
   any label carried through, not a better use of the labels.

## 1. Leaks

Each line: what was asked, the method, what it found. "Clean" means that the method could have found a leak and found none.

| # | question | method | result | clean |
|---|---|---|---|---|
| 1 | Was a test part opened: by the code as written? | Read the code path of a job (`fd_run_one.py`, `fd_core.py`, `fd_guards.py`, `fd_plan.py`) and of the harness functions it calls (`train.run_and_score`, `datasets.load`); searched the table maker, `fd_reading.py`, `fd_charts.py` and `logs/run_stage/*` for any loader. | A job loads `datasets.load(test, "train")` and `(test, "val")` and nothing else, behind a guard installed before the harness is imported; the scripts that make tables read records only. The one touch of a test folder is the harness's own `Path.exists()` for a training or validation number under `OCTA500_3M/test/image/` (a file that is not there; nothing is opened or listed). | yes |
| 2 | ... by their guards, when asked? | 17 attempts of my own on a test part or on a set outside the experiment (`datasets.load(.., "test")` for the four tests, the harness's inner loaders, `_grey` and `_mask` on test files of each set, ROSE-O, the 6 mm set), each under an audit hook of mine that would have stopped the open (`verify/code/v_guard_test.py`). | 17 of 17 refused by THEIR guard before any open event reached my hook (0 events). Control: the eight training and validation parts load, 510 files (447 training, 63 validation), 0 test, 0 other, no folder listed. | yes |
| 3 | ... by their code when it runs a cell? | Their `fd_core.few_labels_dev()` run for four cells in a root of my own with my audit hook on every `open`, `listdir`, `scandir` and `glob` below the folders of the real sets (`v_their_cell.py`). | Four cells (Giarratano k = 1 draw 0 from scratch; OCTA-500 k = 1 draw 1 from scratch; ROSE-1 superficial k = 1 draw 0 `g1s_units_svc`; ROSE-1 deep k = 1 draw 1 `g1_units_dvc`): opened below the real sets were 42 + 18, 280 + 20, 75 + 15 and 50 + 10 training + validation files (the whole training part and the whole validation part of the test, pictures and labels), 0 test files, 0 others; no folder was listed; my hook had nothing to refuse. Each record is the one in `runs/`, field for field (section 2). | yes |
| 4 | ... as far as records and logs show? | Searched 196 records, 196 job logs and the queue's logs (395 files) for a ROSE-1 test identifier, a test path or an OCTA-500 test number; compared every identifier of every record with the test part of its set. | 0 hits; 0 test identifiers. | yes |
| 5 | ... by the access times of the test files? | `stat` of every test, validation and training file by constructed path (no file opened, no folder listed). | DECIDES NOTHING. The file system is mounted `relatime`: a read within a day of the last recorded one leaves no trace. The training and validation files that the queue read from 02:32 to 04:33 on 4 December still show 3 December, 18:49 to 21:19. The test files show 3 December, 21:40 to 23:09 (Giarratano 21:40 and 22:19, ROSE-1 test folders 21:40 and 23:09, OCTA-500 22:19): something read them then, hours before this experiment existed (01:29 on 4 December). Who, I did not establish. A pointer: the harness's own `selftest.py` (line 173) loads the Giarratano test part to check its loader, and `check_protocol.py` (lines 503 to 563) reads the ROSE-1 test folders and every part of OCTA-500 to make the protocol's typed numbers again; a run of either reads test files without scoring a set. Nothing of `few_dev` calls either (searched). It belongs beside the final comparison, not to this experiment. | found nothing, could find nothing |
| 6 | Was a validation image among the k trained on? | Every record's `trained_on` against the splits as I typed them again from protocol section 2 (and against `eval/splits.json`). | 0 of 180. Every training is on k distinct images of the training part. | yes |
| 7 | Are the scored images exactly the validation part, and is none of them a trained picture or a neighbour of one? | Every record's rows against the validation part; pixel correlation of every real training picture with every real validation picture (`v_pictures.py`; Giarratano also for shared border lines). | 196 of 196 records score exactly the validation part in its order. Largest correlation between a training and a validation picture: Giarratano 0.19 (0 identical, 0 shared border lines), ROSE-1 superficial 0.09, deep 0.05, OCTA-500 0.20. | yes |
| 8 | Is the threshold of each record from its k images and nothing else? | (a) Code: `run_and_score(.., chosen, chosen, scored, ..)`: the list that chooses the threshold is the k images. (b) Four cells trained again: MY OWN choice on the k images (own Dice, own cl-F1, own tie rule) gives the record's threshold. (c) 81 cells are the harness's own test-mode trainings of 2 and 3 December: threshold, score on the k images and losses identical in 81 of 81. (d) All 180: widening the grid never loses more than the tie (0.002) on the k images, as a choice made there requires. It takes another threshold in 15 records, all of the deep test: in 15 of 15 the score on the k images rises (by 0.005 to 0.124), and in 7 the score on the validation part falls by more than the tie (up to 0.083), which a choice made on the validation part could not do. | The record's threshold is what the k images choose, by my code, in 4 of 4; consistent in 180 of 180. (In my four cells the validation images would have chosen the same threshold, so those four alone do not tell the two apart; (c) does for 81 cells of all four tests, since the same threshold came out whichever part was scored, and (d) for the deep test. For the other 99 cells the evidence is the one code path that all 180 share, with five of my eight cells among them.) | yes |
| 9 | Are the draws the protocol's, and the same for every start? | The draw written again from the protocol's sentence (CRC-32 of "name|k=..|draw=..", NumPy `RandomState.choice`), against `eval/splits.json`, the addendum's plan block and every record. | 36 of 36 draws are the protocol's; 180 of 180 records hold their draw; the five starts of a (test, k, draw) share images, seed and steps in 36 of 36. | yes |
| 10 | Was the addendum changed after the first record? Was the code? Was a cell of the plan trained before the rules were fixed? | SHA-256 of the file now against the 196 records; file times (mtime and ctime); SHA-256 of the 12 code files named by the records against the files now; scan of every record under `tests_out/`. | Addendum: written 02:09:56, never touched since (ctime = mtime), hash `83fdcc91...` in 196 of 196 records; first record started 02:32:27. Code: one version among the records, equal to the files now, the latest written 02:20:22. No record with real pictures and more than 4 steps exists from before 02:09:56; the four cells trained after it and before the queue (earlier simulator, draw 0, k = 1 and 5, Giarratano and OCTA-500) are the harness's pilot, whose numbers stood in the protocol. Queue: 196 jobs, each started once, in the plan's order, none overlapping, none failed; record files written once. | yes |
| 11 | Did a pre-trained network see a real label or a real picture before? | For each of the 16 starts: SHA-256 (file now = addendum = record); the record of the run that trained it; file time of the weights against that record; my own reading of the weights on the validation part against that record's rows (`v_zero.py`); correlation of every picture of its set with every real training and validation picture of the same size. | 16 of 16: the weight file was written 0.0 to 0.9 s before the record of a harness run on a simulated set alone ("no real label", 2,000 steps, seed 0), and gives that record's validation scores again by my own scoring (largest difference 0.0). No simulated picture is a real one: largest correlation 0.20 (the earlier simulator against OCTA-500), where real pictures of different eyes reach 0.20 among themselves. What IS taken from real labels, as the protocol allows, are the label RULES (line 12). | yes |
| 12 | Was a label rule of a simulated set fitted on a validation part? | Read where the stages say their rules were fitted: `grader/rules_answer.md`, `grader/log.md`, `grader/verify/verify_answer.md` (2.1), `round2/judging/sets/README.md` (3), `transfer/verify.md` (4.3, 6.4), the `meta.json` of the eight sets. | By these accounts, no rule of a label that a start of this plan carries: the grader rules were fitted 20:15 to 20:43 on 3 December on Giarratano 1 to 21 and ROSE-1 01 to 25, the stricter and looser variants were written down at 20:41 to 20:46, and the validation parts were read once at 21:15 (file times checked by that stage's own check, not by me); the lumen rule's two numbers come from OCTA-500 eyes 10301 to 10440 (checked by the transfer stage's check by code and by content); the round 2 thick, thin and deep-ring numbers from the 25 ROSE-1 training labels. Two things to know: the round 2 `all` label's stroke WAS fitted on Giarratano regions 1 to 30, but no start of this plan carries that label on Giarratano; and the numbers 2.6 px and 10.0 mm/mm2 of the round 2 thick and thin labels had first been taken by a prototype from all 39 ROSE-1 labels, the test folder's among them, before the 25 training labels were found to give the same (sets README): a sentence for the final comparison. | yes, by the stages' accounts |
| 13 | Were the PICTURES of a set fitted on a validation part? | Read `round2/judging/render/real_reference.py` (lines 6, 7, 31, 36 to 42) and the sets' README; did not run the fit. | YES, as the colleagues passed on unverified; now read at the source. The renderer's AngioVue reference is the 30 scans of the ROSE-1 training folders (pictures, no labels) and Giarratano's regions 1 to 30 with their tracings: training AND validation parts. All eight project starts are pictures of that renderer. The reference holds medians, quartiles and ranges over the 30 pictures, never one picture; how far the 5 and 9 validation pictures moved the renderer's numbers I did not measure. For ROSE-1 and Giarratano the validation part is not unseen by the project's pictures, and it is unseen by the earlier simulator and the null set. OCTA-500 pictures are in no reference of the renderer. | NO (known) |
| 14 | Were choices made on the validation parts? | Read addendum 5 and 6, protocol 7. | YES, both disclosed. The starts were chosen from zero-shot tables of the development parts, which contain the validation parts (it favours their rows before any label, not their paired differences). The rate for training further (3e-4) was chosen on the validation parts of Giarratano and OCTA-500 with the earlier simulator's network, draw 0, k = 1 and 5: four cells of this plan; it favours the earlier simulator there, if anyone. | NO (known) |
| 15 | ROSE's terms: was a picture, a label or a network that saw one kept? | Listed every file under `few_dev/` by type; read where the three weight files there come from. | No picture or array of any set was written (the four files under `sheets/` are charts of numbers: read by their script, and one looked at); `restricted/few_dev/` does not exist; no network trained on a real image was written by the experiment or by me. The three `.pt` files under `tests_out/` are of the planted tests on synthetic curves (`fd_tests_torch.py`, lines 116 to 192). | yes |

Two more things belong here. **The development form is the protocol's test for the cells both have:** scratch and the
earlier simulator on all four tests and the null set on Giarratano (81 trainings) are the very networks of the harness's
test-mode records, and what the validation parts show for them is what the protocol's test parts showed (earlier
simulator minus scratch, k = 1 / 5 / 20: Giarratano +0.044 / +0.012 / -0.006 here, +0.049 / +0.022 / -0.004 there;
OCTA-500 +0.018 / +0.012 / +0.003 here, +0.014 / +0.010 / +0.002 there; ROSE-1 superficial -0.001 / -0.003 / -0.006 here,
-0.002 / -0.003 / -0.006 there). **And the machine:** another queue of trainings has been running since about 04:53
(`eval/few_rate/build`), so note 2 of the coordinator no longer holds. My trainings waited for it and it for mine. Three times
(05:07:31, 05:10:50, 05:12:15) a job of that queue and one of mine started in the same second; each time that queue
ended its job after 4 s, as its rule for this case says, and ran it again after mine (its three records are from the
second run). Beyond those three times 4 s no two processes had PyTorch loaded together, as far as the two logs show. For the second batch I had
shortened my look from every 3 s to every 0.5 s, because that queue starts its next job in the second its last one
ends; that is what made the two meet.

## 2. Computed again

**From the records** (`verify/code/v_records.py`; means from the per-image rows, not from the records' summaries):

| what | theirs | mine | agree |
|---|---|---|---|
| mean, spread (n - 1) and per-draw score of every start at every k, both threshold grids | 60 cells | 60 cells | 60 of 60 to 1e-9 |
| score before any label, with its threshold | 16 rows | 16 rows | 16 of 16 |
| paired differences (per draw, mean, spread; both grids), floor, and the reading of the cell by the addendum's rule | 120 cells | 120 cells | 120 of 120 in the numbers, 120 of 120 in the reading |
| reading over k (carried, at one k only, nothing, not read) | 40 | 40 | 40 of 40 |
| labels or training time (rule 4.7) | 16 | 16 | 16 of 16 |
| the 60 rows of the summary handed on (rounded to four digits) | 60 | 60 | 60 of 60 to the rounding (largest difference 5e-5) |
| chance of a cell with no true difference; carried by chance; read at a true difference of one / two spreads | 0.211; about 0.06; 0.55 / 0.92 | 0.211; 0.055; 0.55 / 0.92 (two million draws) | yes |

**Trained again** (one at a time through the queue's lock, one thread, nice 5; the harness's network, training loop and
forward pass; my own draw, order of calls, threshold choice and scores):

| cell | score in the record | score now | largest difference of an image | threshold: record / now | by |
|---|---|---|---|---|---|
| Giarratano, k = 1, draw 0, `g1_sprouts_svc` | 0.791886 | 0.791886 | 0.0 | 0.05 / 0.05 | my script |
| OCTA-500, k = 5, draw 1, `g1lumen_units_inner` | 0.896351 | 0.896351 | 0.0 | 0.4 / 0.4 | my script |
| ROSE-1 superficial, k = 20, draw 2, `g1s_units_svc` | 0.743006 | 0.743006 | 0.0 | 0.5 / 0.5 | my script |
| ROSE-1 deep, k = 20, draw 0, from scratch | 0.345141 | 0.345141 | 0.0 | 0.55 / 0.55 | my script |
| Giarratano, k = 1, draw 0, from scratch | 0.693444 | 0.693444 | 0.0 (all 19 scores of every image) | 0.05 / 0.05 | their code, my watch |
| OCTA-500, k = 1, draw 1, from scratch | 0.860623 | 0.860623 | 0.0 | 0.5 / 0.5 | their code, my watch |
| ROSE-1 superficial, k = 1, draw 0, `g1s_units_svc` | 0.729289 | 0.729289 | 0.0 | 0.5 / 0.5 | their code, my watch |
| ROSE-1 deep, k = 1, draw 1, `g1_units_dvc` | 0.569387 | 0.569387 | 0.0 | 0.9 / 0.9 | their code, my watch |

In all eight the losses at the start and at the end, the wider-grid threshold and score, and the highest output of the
network are the record's too. The harness is seeded and repeats to the last digit on this machine with one thread. The
from-scratch network of the deep test that I trained again is one of the unfinished ones: its highest output on a
validation picture is 0.594.

**The 16 starts** (`v_zero.py`): each weight file, read on the validation part with my own Dice and cl-F1, gives the
validation rows of its development record again with a largest difference of 0.0, in the memory format in which that
record was made (in the other format a score moves in 2 of 16, by 2e-5 and 5e-5: the colleagues' point 3 is right).

## 3. The readings, attacked

### 3.1 Four yardsticks

**(a) What two trainings of ONE set differ by, on these validation parts, before any real label** (every saved training
read by me, `v_zero_seeds.py`; each at the threshold of its own record). This is the difference "between two trainings of
the same thing" that exists; what two trainings of a set differ by AS A START, after k labels, nobody has measured, and
every start of the plan is one training (seed 0).

| test | start | validation score of every saved training, before any label (seed 0 / 1 / 2) | farthest two apart, points |
|---|---|---|---|
| Giarratano (Dice) | null set | 0.826 / 0.819 / 0.817 | 0.9 |
| | earlier simulator | 0.823 / 0.825 / 0.829 | 0.7 |
| | `g1_units_svc` | 0.843 / 0.842 | 0.15 |
| | `g1_sprouts_svc` | 0.842 / 0.832 | 1.0 |
| OCTA-500 (Dice) | null set | 0.604 / 0.587 / 0.608 | 2.1 |
| | earlier simulator | 0.787 / 0.790 / 0.791 | 0.4 |
| | `g1lumen_units_inner` | 0.874 / 0.876 | 0.3 |
| | `g1_units_inner` | 0.833 / 0.832 | 0.1 |
| ROSE-1 superficial (Dice) | null set | 0.499 / 0.517 | 1.7 |
| | earlier simulator | 0.668 / 0.669 | 0.1 |
| | `g1s_units_svc` | 0.673 | one training exists |
| | `r2_units_all_svc` | 0.652 / 0.650 | 0.2 |
| ROSE-1 deep (cl-F1 at 3 px) | null set; earlier simulator | 0.177; 0.157 | one training of each |
| | `g1_units_dvc` | 0.582 / 0.662 | 8.1 |
| | `g1old_units_dvc` | 0.538 / 0.531 | 0.7 |

Every one of these 33 networks gives the validation rows of its own record again (largest difference 0.0). The plan's
start is seed 0 throughout: for sprouts on Giarratano the higher of its two trainings by a point, for the new deep rule
the lower by eight.

**(b) What from-scratch training gains from more steps** (protocol, section 7; OCTA-500, draw 0, windows of 96 px, test
eyes): one image, 140 / 280 / 560 steps: 0.838 / 0.864 / 0.884, so +2.6 and +2.0 points per doubling; five images,
300 / 600 / 1,200 steps: 0.879 / 0.892 / 0.901, so +1.3 and +0.9. No such pilot exists for the other three tests.

**(c) Where each arm stands at the end of its training** (from the records; `verify/out/loss_and_fit.json`): the score on
the k TRAINED images and the training loss of the last 50 steps, mean over the draws.

| test, k | from scratch: fit on the k images / end loss / validation | best project start: fit / end loss / validation | what it says |
|---|---|---|---|
| OCTA-500, k = 1 | 0.896 / 0.251 / 0.867 | lumen label 0.909 / 0.184 / 0.892 | the pre-trained network is further along even on the image it trains on: the signature of a saving of training time |
| OCTA-500, k = 20 | 0.899 / 0.204 / 0.895 | lumen label 0.902 / 0.188 / 0.897 | level |
| Giarratano, k = 1 | 0.902 / 0.286 / 0.774 | units 0.892 / 0.352 / 0.832 | from scratch fits its one region BEST and validates worst: it lacks no steps; this gain is no saving of time |
| ROSE-1 superficial, k = 20 | 0.784 / 0.524 / 0.762 | old label 0.775 / 0.535 / 0.753; `g1s_units_svc` 0.768 / 0.550 / 0.743 | every pre-trained start fits even the trained images worse than scratch and ends at a higher loss: at 3e-4 and equal steps it has not arrived |
| ROSE-1 deep, k = 20 | 0.464 / 0.782 / 0.428 (marks 0.125 of a picture; the graders' grown lines 0.031) | new rule 0.780 / 0.744 / 0.695 | from scratch has not trained |

**(d) What needs no label or no network** (protocol 9.4, validation parts): the best classical filter has 0.848 on
Giarratano, 0.802 on OCTA-500, 0.719 on ROSE-1 superficial, 0.353 on ROSE-1 deep; the U-Net on all real labels 0.884,
0.909, 0.772, 0.591.

### 3.2 Statement by statement

"LOO" is the range of the mean when one of the three draws is left out; "n of m" counts single validation images on which
the first start is ahead, over the three draws.

| # | statement of `results.md` | verdict | evidence |
|---|---|---|---|
| 1 | Giarratano: with ONE labelled region a start from the project's sets is above from scratch (+0.058 units, +0.059 sprouts; a single cell each). | **stands with a limit** | Three of three draws for both; 27 of 27 and 27 of 27 regions; LOO +0.030 to +0.075 and +0.039 to +0.070 (the foveal draw carries half). The null set shows no such gain (+0.006), the earlier simulator most of it (+0.044). Far above yardstick (a) (0.15 and 1.0 point); no saving of steps (yardstick c). The limits: the gain is the network's score before any label carried through (0.843 and 0.842 before, 0.832 and 0.832 after the region: -0.04 to -0.05 on the foveal draw, +0.02 to -0.01 on the others); the regions are among those the renderer's reference holds; by the rule nothing at k = 5, and at k = 20 all four starts are 0.4 to 0.9 points BELOW scratch in 12 of 12 draws. |
| 2 | OCTA-500: the lumen-label start is carried above scratch (+0.025 at k = 1, +0.016 at k = 5), nothing at k = 20. | **stands with a limit** | 29 of 30 and 30 of 30 eyes; LOO +0.022 to +0.031 and +0.014 to +0.020; two trainings of the set lie 0.3 points apart (a); the null set gains nothing (+0.003, -0.002). The limits: it is of the size of one doubling of the from-scratch steps (b) and has the signature of it (c); +0.001 at k = 20; and the earlier simulator's start gains +0.018 and +0.012 by the same reading. |
| 3 | OCTA-500: the picture-label start reads above scratch at k = 1 (+0.014, "by a hair"). | **stands with a limit** | By the rule, yes. One of its three draws is +0.0001 (ahead on 6 of 10 eyes); LOO +0.010 to +0.021; mean 0.0143 against a spread of 0.0125. It is two draws of three, of the size of a saving of time, and at k = 20 the same start is 0.5 points below scratch in three of three draws (21 of 30 eyes). |
| 4 | With TWENTY labelled images nothing is gained on the three tests with mask labels; what reads there is a cost (null set -0.010 on OCTA-500 and -0.012 on ROSE-1 superficial; `g1s_units_svc` -0.018). | **stands** | No cell reads up; my tables agree cell by cell. Whether the costs are the starts' or the slower rate's is open (c). |
| 5 | ROSE-1 superficial: no start beats scratch, and the stricter new label (`g1s_units_svc`) is a worse start than scratch (-0.019, -0.020, -0.018) and than the earlier simulator (-0.018, -0.017, -0.012). | **stands with a limit** | 35 of 36 paired differences to scratch are negative (counted again); `g1s` is behind on 45 of 45 images against scratch and on 45 of 45 against the earlier simulator; spread 0.000 to 0.002; nine times what two trainings of a set lie apart on this part (a: 0.2 points for the old label, 0.1 for the earlier simulator). The limits: by (c) the start has not caught up even on the images it trains on (0.768 against 0.784 at k = 20), so "a worse start" cannot be told from "a training at the slower rate that is not finished" (the stage `eval/few_rate` is asking that now); one training of `g1s` exists; the loss is in Dice and clDice (-0.021, -0.021, -0.016), not in finding the lines (cl-F1 at 3 px +0.003, -0.002, +0.001); five validation images, not clean for the project's pictures, which would favour them. |
| 6 | ROSE-1 superficial: the null set is a BETTER start than `g1s_units_svc` (carried, k = 1 and 5). | **cannot be decided** | -0.0102 and -0.0103 against a floor of 0.010 (and -0.006 at k = 20). The sign is the same in 9 of 9 draws and on 44 of 45 images, but two trainings of the null set lie 1.7 points apart on this validation part before any label (a), the floor of a point was written for sets that repeat to a few tenths, and neither start has a second training as a start. |
| 7 | Giarratano: sprouts is carried ahead of the earlier simulator as a start (+0.015 at k = 1, +0.019 at k = 5); units at k = 1 only (+0.014); sprouts against units at k = 5 only. | **stands with a limit** | Six of six draws; 23 of 27 and 26 of 27 regions; LOO +0.012 to +0.020 and +0.015 to +0.022. The limits: 1.5 to 2 times what two trainings of sprouts itself lie apart on these regions before any label (1.0 point: 0.842 and 0.832), the plan's being the higher; on regions that the renderer's reference holds and the earlier simulator never saw (line 13 of section 1): the one comparison that this impurity can favour; +0.002 at k = 20; the two patterns are not told apart (nothing at k = 1, +0.019 at k = 5 with LOO +0.009 to +0.025). |
| 8 | OCTA-500 and ROSE-1 deep: no set of the project is shown to be a better start than the earlier simulator. | **stands** | Lumen label +0.007, +0.004, -0.002; picture label -0.003, -0.006, -0.008 (behind in three of three draws at k = 5 and 20; 3 of 30 eyes at k = 20). Deep: -0.037, +0.001, +0.026 and -0.038, +0.009, -0.007. A description that the addendum does not read: by the scores the protocol recommends for a deep set, the OLD-label deep set is ahead of the earlier simulator's start in 9 of 9 draws (cl-rec at 3 px +0.13, +0.13, +0.14; cl-F1 in the zone +0.05, +0.05, +0.07) while marking 1.5 to 2 times as much (0.040 to 0.048 of a picture against 0.020 to 0.027; graders 0.031) and being behind in the ROSE-code Dice (-0.10, -0.06, -0.06); the new-rule set is ahead by those scores at k = 20 only. |
| 9 | "Only the k = 1 gains on Giarratano pass the addendum's bar for better use of labels" (+0.044, +0.058, +0.059, above 0.040). | **does not stand** as better use of labels | The rule is applied as written. But without the foveal draw the three means are +0.019, +0.030 and +0.039, all under the bar; and each of the three networks scores MORE with no label than after the labelled region (0.823 to 0.817, 0.843 to 0.832, 0.842 to 0.832). The label is not used better: a network that needed no label loses a point by it, and a network from scratch gets to 0.774. The bar of 0.040 was written against a saving of steps and does not see this case. |
| 10 | The project's sets beat the null set, carried: sprouts on Giarratano (+0.053, +0.026) and the lumen label on OCTA-500 (+0.022, +0.019, +0.012). | **stands with a limit** | Sign in 6 of 6 and 9 of 9 draws; 50 of 54 regions and 89 of 90 eyes; on Giarratano well above the null set's own 0.9 points between trainings (one draw of the k = 5 cell is +0.001). The limit on OCTA-500: 1.2 to 2.2 points against 2.1 points between two trainings of the null set on this part before any label (not measured after labels), and at k = 20 the distance is the null set falling under scratch (-0.010), not the lumen label rising (+0.001). |
| 11 | ROSE-1 deep, k = 20: both deep sets read above scratch (+0.268, +0.235), and so would random curves but for one draw of the wider grid: scratch fails to train, and any start mends that. | **stands** | The null set stands +0.232 and the earlier simulator +0.242 above scratch; the deep sets minus the null set +0.035 (under its floor of 0.066) and +0.003. Eight of the nine from-scratch networks top out at an output of 0.48 to 0.59; I trained one of them again and got it to the digit. It is a statement about scratch on sparse labels, not about the project's pictures, and the colleagues say so. |
| 12 | OCTA-500: the lumen label stays about a point ahead of the picture label as a start (picture minus lumen -0.011, -0.010, -0.007; 9 of 9 draws). | **stands with a limit** | Lumen ahead on 83 of 90 eyes; two trainings of either set lie 0.1 and 0.3 points apart (a); LOO -0.013 to -0.009, -0.011 to -0.009, -0.007 to -0.006. Read by the rule at k = 1 only, because the other two sit at and under the floor; one training of each as a start. Before any label they lie 4.1 points apart: three quarters of the label rule's lead is gone after one real image. |
| 13 | ROSE-1 superficial: the OLD label (`r2_units_all_svc`) is a better start than the stricter new one at every k (+0.014, +0.013, +0.010), although the stricter one has the higher row before any label. | **stands with a limit** | 45 of 45 images; spread 0.001 to 0.005; the limits of statement 5 (both are below scratch; one training of `g1s`). |
| 14 | "A row before any label is a poor guide to what a start is worth"; "what the project's sets have that the others lack is their row before any label". | **stands with a limit** | The first sentence stands: on ROSE-1 superficial the null set goes from 0.499 to 0.735 with one image and `g1s` from 0.673 to 0.725; on OCTA-500 8.7 points between the lumen label and the earlier simulator shrink to 0.7; on the deep test 0.157 becomes 0.648 and 0.582 becomes 0.612. The second holds on three tests, not four: on ROSE-1 superficial the project's rows before any label (0.673, 0.652) do not lead the earlier simulator's (0.668). |
| 15 | 196 of 196 jobs with a record, none failed, none run twice, one at a time, the queue never waited, no weight kept, no test part opened, every table computed a second time by other code. | **stands** | Section 1, lines 1 to 4, 10 and 15; section 2. |

### 3.3 What the attack adds up to

- **Larger than the spread between draws and than two trainings of the same thing?** For the gains over scratch at
  k = 1 on Giarratano and at k = 1 and 5 on OCTA-500 (lumen label), and for the loss of `g1s_units_svc` on ROSE-1
  superficial: yes, against the only yardstick there is (before any label). For the lead over the earlier simulator on
  Giarratano (1.5 to 1.9 points): one and a half to two times that yardstick. For the lead over the null set on
  OCTA-500 (1.2 to 2.2 points): no more than the yardstick (2.1). One training per start is the weakest point of the
  plan, and the colleagues say so.
- **Without one draw?** Every reading that I rate as standing keeps its sign without any one draw. Three lose their
  size or their bar: the Giarratano gains at k = 1 (half is the foveal draw), "better use of labels" (gone), and the
  picture label on OCTA-500 at k = 1 (one draw is zero).
- **A saving of steps?** On OCTA-500 yes, by size and by signature. On Giarratano at k = 1 no: there the gain is the
  score before any label carried through. On ROSE-1 superficial the question runs the other way (a cost of the slower
  rate). On the deep test the from-scratch arm is not trained at all.
- **Does the null set show the same?** On the deep test, yes: there the pictures did nothing special. On OCTA-500 and
  Giarratano, no: random curves gain nothing over scratch, the earlier simulator and the project's sets do.
- **Between two simulated sets?** Shown, with limits: lumen label over picture label on OCTA-500 (a point); old label
  over stricter new label on ROSE-1 superficial (a point to a point and a half). Not shown: sprouts against units;
  either deep label against the other (not read, rightly: on the validation part the two trainings of the new rule lie
  8.1 points apart before any label).

## 4. What the owner can be told

The question was whether the simulated pictures can be used for PRE-TRAINING: whether a network that starts from them
does better with few real labels than one that starts from nothing, from random curves or from another group's
simulator. On the real validation parts, with a small U-Net, 500 to 1,000 steps and one rate for training further:

- **OCTA-500 (large vessels).** Yes against scratch and against random curves, with one and five labelled images: 2.5
  and 1.6 points of Dice from the best set (large vessels cut by lumen), in every draw and on nearly every eye. No
  against the earlier simulator: its start gains 1.8 and 1.2 points, and the difference between the two is under a
  point. With 20 labelled images nothing is left (+0.1). The gain is about what training from scratch twice as long
  would give, by the protocol's own pilot (not run again here). What the set has that no other simulated set has is its score WITHOUT any real label: 0.874, where the earlier
  simulator has 0.787 (0.825 with a stroke label on its pictures, by the grader stage's table), the best filter 0.802
  and all 140 real labels 0.909.
- **Giarratano (every visible vessel).** With one labelled region the pre-trained networks stand 3 to 6 points above
  from scratch, but they stand there before the label too (0.843 without it, 0.832 with it); from scratch needs five
  regions to reach them and with 20 it is ahead of every start by half a point. Against the earlier simulator's start
  the project's sets lead by a point and a half with one region and sprouts by two with five: about twice what two
  trainings of one set differ by, on regions that the project's renderer was fitted on. A classical filter has 0.848.
- **ROSE-1 superficial (thick vessels and capillary lines).** No. No simulated start, the project's, the earlier
  simulator's or random curves, beats from scratch with 1, 5 or 20 images; the project's old label costs half a point
  to a point and the stricter new label two. At these settings the pre-trained networks have not finished learning the
  graders' label even on the images they train on, so this may be a cost of the schedule and not of the pictures; it
  is being tested.
- **ROSE-1 deep (lines around the avascular zone).** Any pre-trained start, random curves too, makes training on a few
  sparse lines work where from scratch fails in most runs (+8 to +27 points of cl-F1 in the mean, with spreads as
  large at k = 1 and 5). The project's deep sets are not shown to do it better than the earlier simulator, which has never rendered a deep slab, or than random curves beyond
  one k. Five pictures, a label of a ring, thresholds at the end of their grid: a weak test.

In one sentence: **the pictures are usable for pre-training, and the best label rule gives the best label-free network
of any simulated set, but this test does not show them to be a better start than the earlier simulator's, and with 20
labelled images it shows no use of pre-training at all on the tests with mask labels.** The limits that go with it:
validation parts of 9 regions, 5, 5 and 10 images; three draws; one training per start; one small network, one
schedule; the validation parts of ROSE-1 and Giarratano are not unseen by the project's renderer; labels are their
graders' policies; nothing is confirmed on a test part.

## 5. What the final comparison on the test parts has to hold

1. **Its rules in writing first**, as here: sets, k, draws, steps, rates, thresholds, the reading; and the few claims
   it is to confirm, named beforehand: (i) OCTA-500: the lumen-label start above scratch and above the null set at
   k = 1 to 5, nothing at k = 20, not above the earlier simulator; (ii) Giarratano: pre-trained starts above scratch at
   k = 1 and 2, sprouts above the earlier simulator at k = 1 to 5; (iii) ROSE-1 superficial: no start above scratch,
   the stricter label below; (iv) ROSE-1 deep: any start above scratch, the project's not above the earlier simulator's.
2. **Section 7 as it stands**: k = 1, 2, 5, 10, 20, thresholds from the k images, the test part scored once. The
   from-scratch, earlier-simulator and (on Giarratano) null arms exist already as the protocol's records; they are the
   networks of this experiment.
3. **Two trainings of every project start** (seed 0 and seed 1; a second training of `g1s_units_svc` if it is kept),
   and every difference between two starts read against what the two trainings of one start differ by AFTER the labels.
   Without this no lead of a point or two can be put on a set.
4. **Ten draws on Giarratano**, as the protocol asks: three draws there are one foveal region and two others.
5. **Label rule apart from pictures on OCTA-500**: the earlier simulator's pictures with stroke labels
   (`kreitnerstroke`) as a start beside the lumen label.
6. **Labels apart from training time, both ways**: a from-scratch arm with twice the steps beside the gains; a
   pre-trained arm at the from-scratch rate or with a longer schedule beside the losses (ROSE-1 superficial, and k = 20
   everywhere). A gain is use of labels only if it remains at k = 20 or beats the doubled from-scratch arm.
7. **Beside every row**: the start's score before any label on the same test images, and the best filter's. On
   Giarratano both are above everything that one to five labels give.
8. **ROSE-1**: the score with and without test images 01, 05 and 08 (coordinator's note of 3 December, 23:29); a
   sentence that the round 2 thick and thin numbers were first taken from all 39 labels; the deep test read on the wider
   grid too, with the from-scratch arm trained for at least 3,000 steps (protocol 11.3) or left out as a yardstick.
9. **A sentence on who read the test files** on 3 December between 21:40 and 23:09, if it can be found out; the access
   times say that something did (the harness's `selftest.py` and `check_protocol.py` read test files when they are
   run: section 1, line 5). Stages that are to keep the test parts closed should not run those two as they stand.
10. **No composite score, and nothing mended afterwards.** The test parts are 25 regions, 9 images and 50 eyes: they
    can confirm the directions above; they will not resolve a point.

## 6. Corrections for `results.md`, and what this check did not do

Corrections (none changes a number):

1. "Only the k = 1 gains on Giarratano pass the addendum's bar for better use of labels": add that none passes it
   without the foveal draw (+0.019, +0.030, +0.039) and that all three networks score more before the label than after.
2. "What the project's sets have that the others lack is their row BEFORE any label": on three tests; not on ROSE-1
   superficial (0.673 and 0.652 against the earlier simulator's 0.668).
3. `g1s_units_svc` "a worse start than random curves": -0.0102 and -0.0103 at a floor of 0.010, with two trainings of
   the null set 1.7 points apart on this part before any label: not shown.
4. `g1s_units_svc` "a worse start than scratch": add that it fits the k trained images worse by the same amount, so the
   schedule is not ruled out.
5. Sprouts ahead of the earlier simulator on Giarratano: add what two trainings of sprouts lie apart on these regions
   (1.0 point: 0.842 and 0.832) and that this is the comparison the renderer's fit can favour.
6. "It waited 0.0 minutes for other queues ... No other queue": true of the queue's run; since 04:53 another queue runs.

Not done, and limits of this check:

- I trained 8 of the 180 cells again, not all; the other 172 rest on the seed, on the 81 that equal the harness's own
  records on the training side, and on the consistency checks of section 1.
- I did not train a second training of any start further, a from-scratch arm with more steps, or any cell that the
  addendum does not hold: those are new experiments on the validation parts, not checks (section 5 asks for them on the
  test parts).
- Where the rules of the sets were fitted I read in the stages' logs, scripts and checks; I ran none of the fits. The
  file times of the grader stage's fits are that stage's check's finding, not mine.
- Yardstick (a) is before any label. After k labels two trainings of one set may lie closer together or not; unknown.
- The colleagues' planted tests (182 checks) were not run again as a whole; I planted 17 attempts of my own on the
  guards and watched four real cells.
- The scores other than the primary one were recomputed only as means of the records' rows. My own Dice and cl-F1
  check the primary score: they gave the harness's number to the last digit wherever I used them (33 saved networks and
  4 cells trained again, on 5 to 10 validation images each).

## 7. Files

- This report: `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/few_dev/verify/few_verify.md`
- Log, with the clock: `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/few_dev/verify/log.md`
- Code: `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/few_dev/verify/code/`
  (`v_common.py` splits and draw written again; `v_records.py` records, tables, readings; `v_provenance.py` code,
  addendum, starts; `v_machine.py` lock, wait, file watch; `v_guard_test.py`; `v_score.py` my scores and threshold;
  `v_zero.py`, `v_zero_seeds.py` saved networks on the validation part; `v_retrain.py` a cell trained again;
  `v_their_cell.py` their code path under the watch; `v_pictures.py` simulated against real pictures)
- Outputs, numbers only: `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/few_dev/verify/out/`
  (`records_audit.json`, `tables_mine.json`, `provenance.json`, `access_times.json`, `guard_test.json`,
  `zero_mine.json`, `zero_seeds_mine.json`, `retrain__*.json`, `their_cell__*.json`, `their_root/runs/` with the four
  records of the watched cells, `pictures.json`, `loss_and_fit.json`, `same_trainings_as_the_protocols.json`)
- No ROSE picture, label or per-pixel array was written anywhere; no network was written.
