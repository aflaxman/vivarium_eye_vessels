# Stage 2 of the grader experiment: trainings on the relabelled sets, and what they say

3 December 2026, 22:10 UTC to TODO-END. Folder: `octa/grader/runs/` (this file, `log.md`, `code/`, `logs/`, `out/`).
State when this was written: <<STATE>>. Jobs without a record: <<MISSING>>.
The queue is still running; it writes `out/results.json`, `out/tables.md` and `out/chart.png` again after every
training and when it ends. This text is not written again: where a later table differs from a sentence here, the
table is right about the numbers and the sentence about what was known at TODO-END.

A point is 0.01 of a score. Development parts only: no test part was opened by anything here.

## 1. In short

TODO-SHORT

## 2. What was run, and what was not

**The trainings.** The harness as it stands, development mode, one training per call:
`evaluate_simulated.py --set SET --tag TAG --nets unet --dev --seeds S --tests TEST` (U-Net, 2,000 steps, one
thread; the threshold from the set's own 9 validation pictures, the score on the real training and validation
parts). The tag is the set's name, with one exception named below.

**The queue** (`code/run_queue.py`, `logs/queue.log`, `logs/queue_jobs.jsonl`) is built like the transfer experiment's:
a lock, one job at a time, a job with a record is not run again, every child at `nice -n 5` with one thread, no wait
for the load, never started beside another process that has PyTorch loaded, the weight of its own scheduling group
set as that queue set it (on this machine `nice` orders nothing between sessions). Three things are its own: the
jobs are read from `code/jobs.json` before every job; at most 30 trainings are ever started; and 5 s and 10 s after
every start it looks again and ends its own child if another process with PyTorch has started in the same moment
(TODO-GAVEWAY).

**The list** (`code/make_jobs.py`, 30 jobs):

| block | jobs | what |
|---|---|---|
| A | 10 | seed 0 of the main set of each label kind on its test, units and sprouts: `g1_<p>_dvc` on `rose1_dvc`, `g1_<p>_inner` and `g1lumen_<p>_inner` on `octa500_3m`, `g1_<p>_svc` on `rose1_svc` and on `giarratano` |
| A2 | 2 | the SAME deep pictures with the label they had before: round 2's `r2_<p>_all_dvc` as it stands, on `rose1_dvc`, seed 0, under the tag `g1old_<p>_dvc` |
| B | 10 | seed 1 of A |
| C | 8 | variants, seed 0: `g1s_units_svc` (stricter) on `rose1_svc` and `giarratano`, `g1s_units_dvc`, `g1w_units_svc` (wandering lines) on `rose1_svc`, `g1l_units_svc` (looser) on `rose1_svc` and `giarratano`, `g1l_units_dvc`, `g1s_sprouts_svc` on `rose1_svc` |

Three choices in it are mine and not the task's:

- *Both forms of large2 are main sets.* The coordinator's note 2 asks for "large2 labels on r2_units_all_inner and
  r2_sprouts_all_inner"; the colleague made both readings of it (`g1_*_inner`: the rule read from the picture;
  `g1lumen_*_inner`: round 2's lumen-cut label on the same pictures). The second is also the combination that the
  transfer experiment names as not trained (second label rule, slab of both, every capillary).
- *A2.* The transfer experiment trained the deep sets of the form "loss" only, so no row existed for the deep
  pictures of the form "all" with their old label; without it the deep comparison mixes label and form. The set is
  round 2's, unchanged and not copied. Its tag is not its name, because the transfer experiment's report reads
  every record whose tag begins with `r2_` and counts them against its 54 planned trainings.
- *The order within a block:* one pattern after the other, and within a pattern the deep test and its comparison
  first, then OCTA-500, ROSE-1 superficial, Giarratano, so that a queue cut short has every label kind for one
  pattern. Blocks in the task's order (seed 0 of the main sets, seed 1 of the same, the variants).

Not in the list: `g1l_sprouts_svc`, `g1l_sprouts_dvc`, `g1s_sprouts_dvc`, `g1w_sprouts_svc`, and `g1s_sprouts_svc` on
`giarratano` (30 trainings at most).

**Before the first training.**

1. *The harness's own check* (`run_queue.py --check-sets`: `evaluate_simulated.py ... --check-only` for every set of
   the list with its tests; `out/harness_check.json`): TODO-CHECK.
2. *Two labels of every set read against their pictures, by measures of my own* (`code/read_labels.py`,
   `out/labels_read.txt`; a training picture of an odd seed and a validation picture of an even seed). Picture 1 /
   picture 2, in brackets the label the same picture had before:

   | set | label | marked fraction | centre line, mm/mm2 | stroke, px |
   |---|---|---|---|---|
   | `g1_units_svc` | all | 0.442 / 0.441 (0.467 / 0.480) | 24.5 / 25.3 (28.5 / 29.4) | 1.83 / 1.77 (1.66 / 1.65) |
   | | thick | 0.189 / 0.186 (0.241 / 0.217) | 6.5 / 6.7 (8.0 / 7.2) | 2.94 / 2.82 (3.05 / 3.05) |
   | | thin | 0.108 / 0.114 (0.148 / 0.142) | 12.5 / 13.1 (17.9 / 17.1) | lines |
   | | thick or thin, as trained on | 0.244 / 0.246 (0.305 / 0.284) | | |
   | `g1_units_dvc` | thin | 0.013 / 0.013 (0.025 / 0.027) | 1.45 / 1.43 (3.23 / 3.49) | lines |
   | | grown by a pixel, as trained on | 0.046 / 0.049 (0.070 / 0.078) | | 3.15 / 3.24 (3.64 / 3.50) |
   | `g1_units_inner` | large | 0.067 / 0.060 (0.064 / 0.050) | 2.23 / 2.05 (2.86 / 2.22) | 3.03 / 2.96 (2.27 / 2.28) |
   | `g1lumen_units_inner` | large | 0.083 / 0.064 (0.064 / 0.050) | 3.35 / 2.56 (2.86 / 2.22) | 2.52 / 2.55 (2.27 / 2.28) |
   | real training parts, same measures | all / thick / thin / thick or thin / deep grown / large | 0.434 / 0.157 / 0.083 / 0.198 / 0.036 / 0.063 | 26.1 / 6.21 / 9.99 / - / 1.12 / 2.72 | 1.69 / 2.57 / - / - / 3.22 / 2.36 |

   The sprouts sets and the variants read the same way (`out/labels_read.txt`). My measures give the colleague's
   numbers for the real training parts to the last digit he states, and his set statistics agree with my two
   pictures per set. Every label lies on its own picture (mean grey on the label 0.8 to 1.7 SDs above the picture's
   mean; on the same picture mirrored 0.0 to 0.2), and all 96 picture files of every set are byte for byte those of
   the round 2 set its meta file names.
3. *No other training.* There was one, twice. At 22:18 a training of another session was running (the verification
   of the transfer experiment, one training, until 22:23:58), and from 22:25:57 that session's `v4_rescore.py` read
   all 82 networks of the transfer report again in ONE process that had PyTorch loaded TODO-WAIT. Neither was
   stopped and nothing of mine that loads PyTorch was started beside them.

**The three readings** are made by the transfer experiment's own code, copied unchanged with the checksums of the
originals (`code/transfer_copy/`: `tlib.py`, `rescore.py`, `report.py`; `code/rescore_g1.py` sets the output folder
and nothing else, `code/report_g1.py` calls its `Net`, `set_pair`, `reading_of_set`, `filter_rows`):

- **at its own threshold**: the harness's row;
- **at the graders' marked fraction**: ONE threshold for all pictures of a test, at which the network marks on
  average what the graders mark. It uses the mean labelled fraction of the development pictures and nothing else of
  the labels; no simulator can set it without real labels, so it is a diagnosis and not a row;
- **on the validation part alone**: both of the above on the pictures on which no rule was fitted (Giarratano 22 to
  30, ROSE-1 26 to 30, OCTA-500 10441 to 10450; 9, 5 and 10 pictures: small).

The rows of the round 2 sets and of the bar are the transfer experiment's own records and readings
(`octa/round2/judging/transfer/out/rescore/`), read and not made again. A fourth reading is mine
(`rescore_g1.marks_reading`, `out/marks/`): what a network marks against what the graders mark (section 5). It
returned 42 of 42 planted answers before it was used (`code/test_marks.py`, `out/test_marks.json`).

The yardstick for every difference is what two trainings of ONE set differ by. "Carried" under a difference means,
in the transfer experiment's words: the same sign in every pairing of trainings, in its smallest pairing more than a
point at the networks' own thresholds and more than two trainings of one of the two sets lie apart, and the same
sign at the graders' fraction.

## 3. The table

<<TABLES>>

![chart](out/chart.png)

`out/chart.png`: one mark per training (blue disc: own threshold; orange diamond: at the graders' fraction), left the
whole development part, right the validation part alone; numbers only.

## 4. The hypothesis, label kind by label kind

TODO-HYPOTHESIS

## 5. What the networks mark on real pictures, against what the graders mark

TODO-MARKS

## 6. Where it did not help: what the labels and the pictures still differ in

TODO-DIFFER

## 7. For the next renderer (coordinator's note 3)

TODO-RENDERER

## 8. Not done, and weak

TODO-NOTDONE

## 9. Files

All under `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/grader/runs/`:

- `runs_answer.md` (this file), `log.md` (the running log by the clock).
- `out/results.json` (every number of the tables), `out/tables.md`, `out/chart.png`, `out/structured.json` (the table in
  the coordinator's form).
- `out/rescore/` (the readings of the networks of this stage, by the transfer experiment's `rescore.py`; with the
  histograms of each network's output), `out/marks/` (what each network marks against the graders).
- `out/harness_check.json`, `out/labels_read.json` and `.txt`, `out/test_marks.json`,
  `out/giarratano_z_cut_training_regions.json`, `out/rose1_svc_dice_of_planted_marks_training.json`,
  `out/dice_of_planted_strokes_training.json`.
- `code/`: `run_queue.py`, `make_jobs.py`, `jobs.json`, `start.sh`, `rescore_g1.py`, `report_g1.py`, `chart_g1.py`,
  `structured_g1.py`, `digest_g1.py`, `make_answer.py`, `answer_prose.md`, `read_labels.py`, `test_marks.py`,
  `transfer_copy/` (the transfer experiment's `tlib.py`, `rescore.py`, `report.py`, unchanged, with `ORIGINALS.sha256`).
- `logs/`: `queue.log`, `queue_jobs.jsonl`, one log per training and per check, `post__*.log`.

Written by the harness, outside this folder: the records `octa/eval/runs_dev/dev__sim__g1*__*.json`, the weights
`octa/eval/weights/g1*__*.pt` (networks that saw simulated pictures only), and the harness's own tables
`octa/eval/results_dev.md` and `.json`, which it writes again at the end of every call.

Nothing image-like was derived from ROSE in this stage: every reading of a ROSE picture here ends in numbers per
picture (records, `out/rescore/`, `out/marks/`) and in histograms of a network's output over the pixels of a picture
(no positions). Nothing was written under `octa/restricted/`.

To bring the tables up to date after the queue has ended (no PyTorch needed):
`eval/venv/bin/python -I code/report_g1.py; /opt/vev/bin/python -I code/chart_g1.py; eval/venv/bin/python -I code/structured_g1.py`.
`code/rescore_g1.py --missing --max 0` reads networks that have no reading yet; it loads PyTorch and refuses to run
beside another process that has it loaded.
