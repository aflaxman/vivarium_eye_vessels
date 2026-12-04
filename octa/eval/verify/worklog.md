# Verification of the third session's changes to the harness (3 December 2026, from 05:11 UTC)

Kept by the session that verifies the changes of the "third session" (joint filter search, null set,
development mode, seeds) before the pilot of 18 sets is scored. Form: what was looked at or run, what was
expected, what came out. Newest entries at the bottom; the summary is the LAST entry. Scripts: `verify/`;
outputs: `verify/out/`. Rules kept: one heavy process at a time, one thread, nothing of ROSE written but
numbers, no weights of a network that saw a real label kept, the repository and `pilot/` not touched.

## 05:11 Reading; state found

Read in full: `code/README.md`, `restricted/README.txt`, the verdict of the check (both halves), the third
session's log, `paths.py`, `filters.py`, `datasets.py`, `experiments.py`, `train.py`, `evaluate_simulated.py`,
`report.py`, `report_dev.py`, `make_null_set.py`, `run_all.py`, `simset.py`, `metrics.py`, `selftest.py`.
Machine: load 1.3 to 2.7, one other job (a renderer of the parent session) holds a core, 14 GB free.

State: `runs/` 186 files (183 records: 8 filter, 6 sup, 11 sim, 135 few, 4 extra, 19 pilot), `runs_dev/` 29
records, `weights/` 21 files, three sets under `simsets/`.

## 05:20 Item 4, old records (`verify/check_old_records.py` -> `verify/out/old_records.json`)

H: the records behind the unchanged rows are byte for byte the ones the checker copied at 01:57
(`check/out/shadow_root/eval/runs`).
O: holds. Of the 166 files both folders have, 157 are identical (156 records and `_not_run.json`), 9 differ:
the eight filter records and `_wallclock.jsonl`. The eight old filter records lie byte for byte under
`runs_superseded/filter_search_two_step/filter_twostep__*` (and match the colleague's own md5 list);
`_wallclock.jsonl` is the old file with 56 lines appended (8 filters, 4 sim_null, 15 few_null, 19 dev_bar,
10 dev_seeds; 83 min). Added to `runs/`: 4 `sim__nullcurves__*`, 15 `few__*__nullcurves`, the pairs file.
The 19 records that are only in the old copy are the checker's own fake set (`auditfake`), which never
was in the real folder. Weights: the 7 old files identical, 14 new. `splits.json`, `metrics.py`,
`datasets.py`, `models.py` identical to the md5 list of the check; `runs_superseded/` of the old copy
unchanged (21 files). The colleague's "157 other records" counts `_not_run.json` as a record (156 records).

## 05:16 Item 1, filter rows: my own joint search (`verify/own_filter_search.py`), first six rows

Nothing of `eval/code` is imported: own reading of the files, the split typed from section 2 of the protocol, both
filters written from their description (the Hessian's eigenvalues with `numpy.linalg.eigvalsh` instead of the closed
form), own Dice, own centre-line score (dilation with a disc of radius 3 instead of distance transforms), own search
over the harness's grid (typed from `filters.py`), every combination of parameters, cut and smallest component.
For the deep complex the search is plain: every candidate mask gets its own skeleton (the harness shares one skeleton
between the six component sizes). Two larger sizes (80, 160 px) are searched as well and kept apart.

H: the joint search on the training images gives the parameters and scores of the eight new records.
O so far (`verify/compare_filter_rows.py` -> `verify/out/filter_rows_mine_vs_records.json`), six rows with mask labels:
same parameters, cut and smallest component in all six; training score equal to six digits; test Dice equal per image
in five rows and within 1.1e-4 per image in the sixth (OCTA-500 adaptive threshold, mean 0.813282 against 0.813277:
my map has no 1e-6 added to the standard deviation, a pixel at the cut moves a component across 40 px). The search
images are the record's (21 of 21, 25 of 25, 30 of 140: the rule "30 evenly from the sorted list"), all in the
training part. Margin of the winner over the next combination on the training images: 0.0003 to 0.003.
With 80 and 160 px allowed the best filter of the three sets does not change (the adaptive threshold of ROSE-1
superficial would take 80 px: training 0.7164, test 0.7073, below its 40 px row and below the vesselness row).
The two rows of the deep complex are still being searched (plain search: 108,000 skeletons).

## 05:21 Item 3 by the records' own statements (`verify/list_dev_records.py` -> `verify/out/dev_records.json`)

All 29 records of `runs_dev/`: 8 `filter_dev` (nothing trained; parameters equal to the test-part filter record, whose
search ids all lie in the training part), 21 `simulated_dev` (450 images of kreitner2024 / kreitner2024_strokes or 270
of null_curves; threshold from 50 or 30 simulated validation images; 11 scored from saved weights and equal to the
record of the run that trained them in threshold, seed, steps, learning rate, folder; 10 trained in this mode with
seeds 1 and 2). Every record lists exactly the training and validation identifiers of my own split table, in order,
and no test identifier; none carries a few-label key. `runs/` holds no file with the prefix `dev__`, and all its table
records list exactly the test part. Whether the images NAMED are the images SCORED is tested next, by content.

## 05:22 Item 3, tables (`verify/compare_results_tables.py`)

H: `results.json` now = the rows it held before the revision + the changed filter rows + the null rows.
O: holds. Against `logs/before_revision_0335/results.json`: 16 rows identical in every score and per image (the
Giarratano adaptive threshold among them: same parameters), 7 filter rows changed, 4 rows new (the null set on the
four tests), none gone; 40 few-label rows and 20 gains identical, 5 + 5 new (null set, Giarratano); of the paired
differences the ones against "best filter" changed (the filter did), the ones between networks are identical, 8 new
ones name the null set. New key `few_label_pairs_named`; `not_run` the same four names.

## 05:24 Item 6, misuse, first part (shadow copy `verify/shadow`, nothing real touched; logs `verify/out/misuse/`)

- `--dev --few-labels`: refused with the reason. `--few-labels --seeds 1,2`: refused (needs seed 0). Tags `scratch`,
  `a__b`, `dev__x`, empty: refused. Seeds `-1`, `1.5`, empty, `0,,1`, `²`: refused; `0, 1,01,1` -> [0, 1].
- FAULT (demonstrated): a tag that is a baseline's. `--set simsets/null_curves --tag kreitner --dev --tests giarratano`
  exits 0, trains nothing, and prints the EARLIER SIMULATOR's rows, starred as the rows of the set given (which was the
  null set). `experiments.simulated` returns the record of that name without looking at the folder. The same happens to
  any set that is changed in place and run again under its tag: the old numbers come back without a word.
- Not refused before training: an unknown network (`--nets unet,resnet` trains the U-Net runs, then fails), a seed too
  large for PyTorch (`--seeds 99999999999999999999999` fails at the first training step with an overflow).

## 05:29 Item 1, the deep complex, first of its two rows (plain search, 372 s)

O: adaptive threshold on ROSE-1 deep: same parameters, cut and smallest component as the record (sigma_pre 1, sigma_win 2,
cut 0.3, 40 px), training cl-F1@3 0.362922 (record 0.362922), test 0.364362 (record 0.364362). Every candidate mask had
its own skeleton here, so the harness's shortcut (one skeleton for the six sizes) is confirmed by the result as well.
The colleague's probe is confirmed too (parameters and cut kept: 40 px 0.363, 80 px 0.397, 160 px 0.297).
New: searched JOINTLY with 80 and 160 px allowed, the adaptive threshold reaches 0.463 on the ten search images
(sigma_win 4, cut 0.3, 160 px), ten points above the row, but on the nine TEST images that filter scores 0.365, the
row's 0.364 (better on 5 of 9). So "the best filter of that set may still be about two points too low" is not what the
test images say: on this label a longer grid moves the training score and not the test score.

## 05:30 The numbers of the colleague's account from the per-image records (`verify/check_claims.py`)

Every quoted number comes out of the records with my own sums: the eight filter rows before and after, and on how many
test images the joint row is better (0, 9 of 25; 8, 9 of 9; 39, 39 of 50; 9, 8 of 9); best filter by training score =
best by test score on all four sets; the earlier simulator against the filter (better on 4 of 25, 0 of 9, 8 of 50;
full-resolution network 9 of 50); the null rows (0.852, 0.536, 0.613, 0.181) and their distance to the earlier simulator
(-0.005 +- 0.015, +0.135, +0.172 on 50 of 50, -0.026); the few-label rows and the pair on the same draws; the bar of
the development mode per part and per seed; development minus test over 15 rows -0.027 to +0.016.
One loose phrase: "the null set's SD is three to ten times larger" (per set 2.3, 5.4 and 21 times; two or three seeds).

Also measured (`verify/out/filter_optimism.log`): how optimistic a filter is on its search images. OCTA-500: 0.814 on
the 30 searched eyes, 0.813 on the 110 training eyes the search did not use (vesselness 0.810 / 0.809); deep complex:
0.363 / 0.376 and 0.380 / 0.362. The filter's lower numbers on the validation parts are harder images (every method is
lower there), not optimism; a set may be read against the filter on the whole development part of OCTA-500.

## 05:33 Null set: targets and picture

- `verify/real_label_fractions.py` (own loader): training parts all 0.4337, large 0.0657, thick 0.1560, thin 0.0822 =
  the script's TARGETS to three digits; validation 0.371 / 0.062 / 0.142 / 0.084, test 0.389 / 0.068 / 0.138 / 0.083.
  All four targets are nearer the training part than the test part. Real data in the set: these four numbers, and the
  stroke width 2.3 px of `labels/large` (section 5 of the protocol: measured on all 200 OCTA-500 labels, the check
  found the same width on the 140 training labels). Section 6 says "the null set keeps to" training parts only; for
  the 2.3 px that holds only through the check's measurement.
- `sheets/null_set_first_look.png` looked at: two null pictures and the four labels of the first; nothing of ROSE.
- `make_null_set.py` was last written at 03:52:35, the first picture of the set at 03:52:37, the first score of the
  set at 04:09: the script was not changed after the set was scored.
- Nothing was written under `restricted/_sheets/eval/` since 2 December 22:27; no weights file outside `eval/weights/`
  but smoke runs and the checker's copies (simulated sets only).

## 05:35 Item 6, second part: a set changed in place (`verify/demo_changed_set.py`, shadow copy, 40-step trainings)

FAULT (demonstrated): a copy of the checker's small set is run in the development mode, every picture of it is then
replaced by noise, and the same call is made again: the old record comes back (Dice 0.5574, the old time stamp),
nothing is trained, nothing is said. In a loop "change the simulator, render again, run again" this gives the old
number for the new set. With 18 sets and a typed tag per set, a tag used twice does the same between two sets.

Correction, tried in a COPY of the code (`verify/patch_trial/code`, second shadow `verify/shadow2`; the real code is not
touched while my queues run):
- `simset.fingerprint(folder, policy)`: md5 over the four entries of meta.json that enter a run and the name and bytes of
  every image and of every label file of the policy; read at every call (0.07 to 0.12 s for the three sets).
- `experiments.simulated` writes it into every new record (`sim_fingerprint`) and, before it returns or continues a
  record of the tag (either mode), requires the folder to have the record's fingerprint (`same_set`, `check_tag`,
  `SetMismatch`); for records without one (all 50 made so far) the folder must be the record's (or have its name and
  its number of images) and the set's name must agree.
- `evaluate_simulated.py` makes that check for every network, test and seed before anything is trained, resolves
  `--set` to an absolute path, refuses an unknown network and a seed above 2^32 - 1; a run that has a record now says so.
O in the copy: self-test 66 of 66 (7 new); `--tag kreitner` with the null set, `--tag nullcurves` with the earlier
simulator's set, `--tag kreitner` with the stroke set: refused with a sentence that names the record and both folders;
the changed set: refused; the colleague's own calls (kreitner and nullcurves with their folders, a relative `--set`)
work as before. My first version cached the fingerprint per process and so missed a change made within one process;
the cache is gone.

## 05:43 Item 1 complete: all eight filter rows (`verify/out/compare_filter_rows.log`, `verify/out/own_filter_search.json`)

O: my own joint search gives the eight records. Same parameters, cut and smallest component in all eight; training
score equal to six digits in all eight; test score equal per image in seven rows and within 1.1e-4 per image in one
(OCTA-500 adaptive threshold, 0.813282 against 0.813277). Deep complex, vesselness (871 s, every mask thinned on its
own): sigma 1, beta 1, c 0.5, cut 0.2, 40 px; training 0.380039, test 0.378411, the record's values.
Is a test image used in the search? No: (i) `filters.run` is handed `real(test, "train")` and nothing else, and takes
at most 30 (10) of them evenly from the sorted list; (ii) the `search_ids` of the eight records are the ids my own rule
gives and all lie in my own table of the training parts; (iii) my search, which reads training files only, gives the
records' training scores to six digits, which it could not if another image had been in the search.
Best filter by training score = by test score on all four sets (vesselness, vesselness, adaptive threshold,
vesselness), as the colleague says.
With 80 and 160 px allowed (not the harness's grid): nothing changes on Giarratano, ROSE-1 superficial and OCTA-500.
On the deep complex both filters gain 7 to 10 points on the ten search images (0.463 and 0.450) and nothing on the
test images (adaptive threshold 0.365, vesselness 0.310); the "best filter" by training score would then be the
adaptive threshold at 0.365 on the test part, BELOW the present row (0.378). The colleague's note that the row "may
still be about two points too low" is not supported; on this label the search over ten images is not stable.
Still to come: the eight records made again by the harness's own present code (`filters.py` was written last at
04:38, after the records): queue 3.

## 05:46 Item 2, first half: the null set made again (`verify/null_again/null_curves`, `verify/compare_null_set.py`)

H: `code/make_null_set.py` with its constants (seed 20261203, 300 pictures) writes the set that lies on disk.
O: holds for every file. 1,501 files on disk, 1,501 made again (154 s), same names, 0 differ in bytes, 0 PNG files differ
in pixels, `meta.json` identical. Label fractions measured on the files: 0.4365 / 0.0673 / 0.1605 / 0.0830, the meta's.
So the set is a function of the script and its seed alone; the script opens no file but its own output.
Anatomy: the mean of each label over the 300 pictures by distance from the picture centre. Null set, `all`: 0.501 /
0.498 / 0.495 / 0.468 / 0.425 (0-20, 20-40, 40-70, 70-110, 110-150 px); the earlier simulator's set: 0.0001 / 0.168 /
0.405 / 0.446 / 0.444 (its avascular zone). The null set has no zone; it has an edge effect the other way (walks start
at most 30 px outside the picture, so the density is highest in the centre and lowest in the corners: 0.39 to 0.49 over
the 16 blocks of 76 px). That is a property of the generator, not anatomy, and the networks see windows of 96 px.
By construction: starts uniform, directions uniform, class, width and brightness drawn independently of place and of
every other curve, no curve branches or tapers. What it does hold: crossings of curves, and with 253 curves per picture
a mesh-like texture; "no mesh" in the protocol means that none is modelled.

## 05:50 Item 3 by content: every development record scored again (`verify/rescore_dev_records.py`, 242 s)

H: the 29 records hold the scores of the real training and validation images they name, and no other image's.
O: holds. With my own loader (own paths, own split table), my own filter code, my own standardisation and prediction,
my own Dice and centre-line score: the 8 filter records come out per image (5 exactly, 3 within 8e-5 on one or two
images: the 1e-6 in the standard deviation again); the 21 network records come out per image from the saved weights
(17 exactly to the last digit, 4 within 1.6e-4 on one to six images; those four were scored straight after their
training, mine from the weights file). The same weights on the TEST images give the 11 test-part records (9 exactly,
2 within 6e-5 on one image). So each kind of record holds its own images.

## 05:50 Item 5: the described sequence from a clean start (`verify/sequence.sh`, shadow copy without tables and protocol)

O: `selftest.py` 59 of 59 (5 s); `report.py` (1 s); `fill_protocol.py` 643 values; `check_protocol.py --data` 159 passed,
0 failed (8 s, 435 MB). The five files it wrote (`results.json`, `results.md`, `results_dev.json`, `results_dev.md`,
`protocol.md`) are the files of the real folder, all but the time stamp
(`verify/out/sequence_clean_start/compare_with_real.log`). Also (`verify/out/tables_apart.log`): the test tables are the
same with an empty `runs_dev/`; the development tables without `runs/` lose only the six rows "all real labels,
validation part only", which hold the `select_score` of a record and nothing of a test image.

## 05:55 Item 2, second half: one row of the null set trained again (queue 2, step A; shadow copy)

The record and the weights of `sim__nullcurves__giarratano__unet__s0` and two few-label records that continue from it
were taken out of the shadow copy, the shadow's `simsets/null_curves` was pointed at the set as I made it again, and
`run_all.py --only sim_null,few_null` made what was missing (one thread; 192 s, 24 s, 29 s of training; peak 841 MB).
H: the row comes out again.
O: exactly. Dice 0.851505, the record's; all 25 test regions identical in every score (largest difference 0.0); same
threshold (0.5), same first and last loss; the weights are identical tensor by tensor. The two few-label runs
(k = 1 draw 0, k = 5 draw 2) are identical per image as well (0.718633 and 0.865280). So script -> set -> network ->
row is one chain that gives the same numbers twice, on this machine with one thread.

## 05:56 A second fault in the texts, found by reading `fill_protocol.py` (to be shown after step C)

Section 8 of the protocol says of the third session's queue: "the bar of the development mode (19 records, 3 minutes
of scoring, no training); and 10 further trainings of the bar's U-Nets with seeds 1 and 2 ... (34 minutes)". The four
numbers are filled from EVERY record of `runs_dev/` (`dev__*__s0.json`; every record that does not end in `__s0`), so
the first new set that is run with `--dev --seeds 0,1,2` and followed by the described sequence makes the sentence
false (its records are counted as the bar's, its training time as "scoring, no training"), and no check notices.
Prepared in the copy: the counts take the bar's three tags only (`BAR_TAGS`), and `check_protocol.py` gets four checks
of that sentence.

## 06:12 Item 3: the development mode run once on the earlier simulator's set (queue 2, steps B to D; shadow copy)

`evaluate_simulated.py --set .../simsets/kreitner2024 --tag kverify --nets unet --dev --seeds 0,1 --tests giarratano`, then
`--seeds 0 --tests rose1_svc,octa500_3m,rose1_dvc`: five trainings of 2,000 steps through the command (171 to 211 s each,
one thread, peak 1.29 GB), records `runs_dev/dev__sim__kverify__*`, tables written, nothing else touched.
H: the mode trains the same networks as the test mode and gives the colleague's bar.
O: yes. The five weight files are identical, tensor by tensor, to the colleague's `kreitner__*` files (seed 0 of
2 December 22:14 to 22:26, seed 1 of this morning). Whole development part, mine / the bar's record:
Giarratano seed 0 0.836927 / 0.836927 and seed 1 0.838826 / 0.838826 (all 30 regions identical in every score);
ROSE-1 superficial 0.686833 / 0.686834 (1 of 30 images differs, by 2e-5); OCTA-500 0.788207 / 0.788207 (7 of 150 eyes
differ, by at most 8e-4 in any score); ROSE-1 deep cl-F1@3 0.167779 / 0.167778 (6 of 30, at most 8e-4).
Where single images differ the bar's record was scored from the weights file and mine straight after training: the
same weights give probabilities that differ in the last bits (the trained model lies in memory channels-last, a loaded
one does not), and a pixel at the threshold flips. Same thresholds, same losses.
Step C, the described sequence with the new set in the development tables: 59 of 59, 159 passed, 0 failed.
Step D, the test mode for the same tag (`--seeds 0`, four tests): nothing trained, the saved networks are shown to be
those of the development records and scored: Giarratano 0.846500 and OCTA-500 0.784503, identical per image to the
earlier simulator's test-part records (which were trained for the test part); ROSE-1 superficial 0.671150 / 0.671152
(1 of 9 images, 2e-5); ROSE-1 deep 0.155462 / 0.155462 (2 of 9, 1e-5). So "identical, image by image, to a run trained
for the test part directly" holds exactly on two sets and to the fifth digit of single images on the other two.

FAULT shown (the one predicted at 05:56): after step C the shadow's protocol says "the bar of the development mode
(23 records, 17 minutes of scoring, no training); and 11 further trainings of the bar's U-Nets with seeds 1 and 2 ...
(37 minutes)"; the bar has 19 records, 3 minutes, 10 trainings, 34 minutes. `check_protocol.py` passed (159 of 159).

## 06:22 Queue 2, steps E and F: the few-label step and the tables for the new tag (shadow copy)

`evaluate_simulated.py --set .../kreitner2024 --tag kverify --nets unet --few-labels --tests giarratano`: the 15 stored
from-scratch records were found, 15 runs trained further from `kverify__giarratano__unet__s0.pt` (549 s in all, peak
393 MB). O: all 15 are identical, per test image, to the 15 records `few__giarratano__unet__k*__d*__kreitner` (largest
difference 0.0). `report.py --pair kverify nullcurves` adds the pair (+0.041 +- 0.031 at k = 1, the earlier simulator's
numbers, as it must), and the described sequence passes with the new set in both sets of tables (59 of 59; 159 of 159).
So the whole path a pilot set will take (development mode, test mode from the saved networks, few labels, pair,
protocol, check) runs, and for the earlier simulator's set under another tag it gives the earlier simulator's rows.

## 06:23 Item 6, third part: a seed added to a baseline's test row (shadow copy)

`--set .../kreitner2024 --tag kreitner --nets unet --seeds 0,1 --tests giarratano` in TEST mode: seed 1 has a development
record and saved weights, so it is scored on the test regions (0.8499) and `sim__kreitner__giarratano__unet__s1` is
written; the row becomes 0.848 +- 0.002 over two seeds. That is the designed behaviour. What the README promised for
this case ("check_protocol.py then names the sentences that have to be read again") does NOT happen: the described
sequence passes, 159 of 159, while the protocol's numbers for the earlier simulator on Giarratano change from 0.846 to
0.848 in ten places. Three of those sentences speak of ONE network, the one the few-label runs continue (seed 0):
"0.843 after one region, 0.848 with none" (section 7), the row "no real label / all real labels" of the few-label
table and "the pre-trained network that has seen no real label (0.848)" (section 9.3). `fill_protocol.py` computes the
seed-0 values for exactly this (`*_SIM0_UNET_*`), but no sentence used them.

## 06:25 Corrections made to the harness (the real code; every change is in `verify/out/corrections.diff`)

Applied after queue 2 had ended (my verification runs above used the code as found; the files as found are kept in
`verify/out/code_as_found/`, their checksums in `verify/out/md5_before_my_corrections.txt`).

1. A tag names one set (`simset.py`, `experiments.py`, `evaluate_simulated.py`). New `simset.fingerprint(folder, policy)`;
   `experiments.simulated` writes it into every new record (`sim_fingerprint`) and calls the new `check_tag(folder, tag)`
   first, which looks at EVERY record of the tag (any test, network, seed; `runs/` and `runs_dev/`) and raises
   `SetMismatch` when one was made from another set (`same_set`: fingerprint where the record has one; else the folder,
   or its name and number of images, and the set's name). `evaluate_simulated.py` makes the check before anything is
   trained (also with `--check-only`) and ends with a sentence that names the record and both folders. A run that has
   a record now prints "has a record (written ...); not run again".
   My first version looked only at the record of the test, network and seed asked for; `verify/demo_fingerprint_path.py`
   showed that a second seed under the tag of a changed set was then trained and would have been pooled with the old
   one (case 7). Now refused.
2. `evaluate_simulated.py`: `--set` is resolved to an absolute path (the records name the folder); an unknown network in
   `--nets` and a seed above 2^32 - 1 are refused before anything is trained.
3. `fill_protocol.py`: the four numbers of the sentence on the third session's queue (section 8) count the records of
   the bar's three sets (`BAR_TAGS`), not every record of `runs_dev/`.
4. `protocol_template.md`, `protocol_parts/READING.md`: the three sentences on the network that the few-label runs
   continue quote the seed-0 values (`{..._SIM0_UNET_DICE}`, `{ROSE1_DVC_SIM0_UNET_PRIMARY}`); one sentence added to
   section 6 on the refusal of a taken tag.
5. `check_protocol.py`: four checks of the sentence of section 8 (163 with `--data`).
6. `selftest.py`: eight checks (fingerprint of a set: same for a copy, other for a changed image, per policy for a
   changed label; `same_set` with and without a fingerprint; `check_tag` over all records of a tag; the largest seed): 67.
7. `README.md`: the refusal of a taken tag; the sentence on seeds added in test mode now says what happens.

Tested (shadow copies; logs in `verify/out/misuse/` and `verify/out/sequence_patched_on_shadow_with_new_set/`):
- `--tag kreitner` with the null set (development mode, test mode, another seed, another test), `--tag nullcurves` with
  the earlier simulator's set, `--tag kreitner` with the stroke set: refused, exit 2, nothing written.
- A set changed in place: refused in both modes and for another seed; a set moved and renamed: accepted; a change to a
  label that no record of the tag reads: accepted.
- The colleague's own calls (each baseline tag with its own folder, a relative `--set`, the records of the shadow's new
  set that hold no fingerprint): accepted, nothing trained.
- On the shadow that holds the new set and the added seed: self-test and check pass; section 8 says "19 records, 3
  minutes ... 10 further trainings ... (34 minutes)" again; the three seed-0 sentences say 0.846; section 4 names the
  row with two seeds.
In the real folder afterwards: `selftest.py` 67 of 67; `report.py`; `fill_protocol.py`; `check_protocol.py --data` 163
passed, 0 failed (`verify/out/sequence_real_after_corrections/`). Changed files, by checksum: the nine code files named
above, `protocol.md` (one paragraph of section 6 and nothing else) and the four table files (time stamp only; their
content is identical). No record, no weights file, no simulated set and no split changed (186 / 29 / 21 files, same
checksums); the repository is clean.

## 06:31 Item 6, fourth part: two more ways to break the tables with the new options (shadow copies), and their correction

- `report.py --forget-pairs` (new option): the pair kreitner / nullcurves is dropped, `fill_protocol.py` writes "not run"
  into the last column of the null set's few-label table of section 9.3, and `check_protocol.py` CRASHES (KeyError: 1)
  instead of naming what is wrong. Corrected in `check_protocol.py`: a check "the pair 'kreitner' minus 'nullcurves' ...
  is in the tables (if not: report.py --pair kreitner nullcurves)" fails by name (136 passed, 1 failed), and passes
  once the pair is named again. `--pair` with an unknown tag or twice the same tag was refused already.
- A second set that declares `"role": "null"` (`verify/demo_second_null_set.py`: stand-in records for a tag `anull`, the
  null set's own records with every score halved; no training). FAULT: because its tag comes before `nullcurves` in
  the alphabet it took the column "U-Net, NULL SET only" of the summary of `results.md` (0.426 for 0.852), the bar of
  `results_dev.md` (0.421 for 0.836) and every null-set number of the protocol (the table of section 9.3: 0.426 /
  0.445), whose text describes `make_null_set.py`. The check complained here only because the stand-in scores are far
  off (9 failures); a second null set of similar scores would have passed. The protocol itself invites more null sets
  ("a floor is only as high as the null sets that were tried").
  Corrected: `report.pick(..., role="null")` and the few-label summary take the harness's own null set (`report.NULL_TAG`)
  where it has a row; `fill_protocol.py` and `check_protocol.py` ask for the pair with that set by name. Every null set
  keeps its own row, named by its tag, in the tables. With the stand-in present: summary, bar and protocol show the
  numbers of `nullcurves`, the stand-in has rows of its own ("NULL SET 'anull'"), `check_protocol.py` 139 of 139.
  One more self-test check (68).

In the real folder with the final code: `selftest.py` 68 of 68; `report.py`; `fill_protocol.py` (643 values);
`check_protocol.py --data` 164 passed, 0 failed. `results.json`, `results.md`, `results_dev.json` and `results_dev.md`
are identical in content to the files before my corrections (time stamp apart); `protocol.md` differs in the one
paragraph of section 6. `verify/out/corrections.diff` holds every changed line of the ten files.

## 06:48 Queue 3: the filter records by the harness's own present code, and the null set's calibration again

- G (`run_all.py --only filters` in a fresh shadow copy without the eight records; 21.9 min, one thread, peak 433 MB):
  all eight records come out identical in every field but the times: parameters, cut, smallest component, training
  score, search ids, every score of every test image (`verify/out/filter_records_again.log`). `filters.py` was written
  last at 04:38, after the records (03:43 to 04:06); whatever changed then, the file as it stands makes the records.
  With my own search (05:43) that is three roads to the same eight rows.
- H (`make_null_set.py --calibrate`, 216 s): MEAN_CURVES = fine 165.8, traced 40.6, thick 19.7, large 26.7, the
  constants of the script to the digit; label fractions on 150 other pictures 0.4348 / 0.0662 / 0.1575 / 0.0811.
  The four numbers of curves are what the calibration to the training-part fractions gives, not hand-set.

## 06:52 Queue 4: the corrected code through the command at 2,000 steps (shadow copy)

`evaluate_simulated.py --set .../kreitner2024 --tag kverify --nets unet --dev --seeds 2 --tests giarratano` with the code
as corrected (the tag's earlier records there were made by the code as found and hold no fingerprint: accepted by
folder and name). O: one training (195 s, peak 1.13 GB); Dice 0.840878, the colleague's record of that seed
(`dev__sim__kreitner__giarratano__unet__s2`, trained by the code as found): all 30 regions identical in every score,
same threshold, same losses, weights identical tensor by tensor. The new record carries `sim_fingerprint` and an
absolute `sim_folder`, and nothing else is new in it. So the corrections change no number. With its three seeds the
row of the tag is 0.839 +- 0.002, the bar's row of the earlier simulator. Sequence afterwards: 68 of 68, 164 of 164.

Last state of the real folder (06:54): `selftest.py` 68 of 68, `check_protocol.py --data` 164 passed, 0 failed
(`verify/out/sequence_real_final/`); `run_all.py` with the stages of the plan finds a record for every run but the
four that were never made (`_not_run.json` unchanged, nothing run); checksums of all 186 + 29 + 21 files of `runs/`,
`runs_dev/` and `weights/`, of the three simulated sets and of `splits.json` as before my session
(`verify/out/md5_after_my_corrections.txt`); the repository is clean; nothing written under `restricted/` or `pilot/`.

Tidied: the null set as made again (36 MB, identical to the set on disk) and the second shadow copy were removed;
the copy of the code used for trying the corrections too. Kept: `verify/shadow/` (the records and weights of my runs:
the null row again, the tag `kverify` in both modes with its few-label runs, the seed added to the baseline; weights of
networks trained on simulated images alone) and `verify/shadow3/` (the eight filter records made again). They are
copies for the verification and belong to no table.

## Where things stand (verification, written last, 06:55)

The six questions.
1. Filter rows: yes. My own joint search (own loaders, own filters, own scores) gives the eight records: same
   parameters, cut and smallest component; training scores to six digits; test scores per image (one row within
   1e-4). The harness's own present code gives the eight records field for field. No test image is in the search.
2. Null set: made again from its script, all 1,501 files identical. Its Giarratano row trained again: identical in
   every score of every region, identical weights; two of its few-label runs identical. No anatomy (no avascular
   zone, no tree, uniform placement; an edge effect makes it densest in the centre). Real data in it: the four label
   fractions of the training parts (confirmed with my own loader; the calibration run again gives the script's four
   numbers of curves) and the stroke width of 2.3 px.
3. Development mode: all 29 records train on simulated images (or nothing), take the threshold from simulated
   validation images (or the stored filter parameters) and score exactly the real training and validation parts; shown
   by their statements and by scoring every one of them again from the files. Records and tables are apart
   (`runs_dev/dev__*`, `results_dev.*`; the test tables are the same with an empty `runs_dev/`). `results.json` holds
   the 16 old rows and 40 few-label rows unchanged, 7 changed filter rows, 4 + 5 null rows, nothing else. The mode run
   on the earlier simulator's set under a new tag: weights identical to the colleague's, the bar's numbers
   (0.837 / 0.839 / 0.841, 0.687, 0.788, 0.168).
4. Old records: byte for byte (156 records and `_not_run.json`; the eight old filter records under their new names;
   the seven old weight files).
5. The sequence from a clean start: passes (59 of 59, 159 of 159 as found) and rebuilds the five files exactly.
6. Misuse: `--dev --few-labels`, bad seeds, the tags `scratch` and `a__b` were refused. Six faults were shown and
   corrected (above, 06:25 and 06:31): a taken tag or a changed set returned old rows silently; unknown network and
   oversized seed; the protocol's count of the bar's records; the seed-0 sentences and the README's promise;
   `--forget-pairs`; a second null set in the place of the first.

What the pilot should keep in mind (none of it a fault of the code).
- Without labels Giarratano does not tell a simulator from the null set; OCTA-500 does. On ROSE-1 superficial the
  higher floor (0.606, cl-F1@3 0.842) is the check's quick null set, which has no row in the tables.
- The development score on the training parts is home ground for a set whose label rules were fitted there (the
  Giarratano labels mark 0.434 of the training part, 0.371 of the validation part, 0.389 of the test part); the
  validation parts are clean but hold 9, 5 and 10 images. The filter itself is not measurably optimistic on its search
  images (OCTA-500: 0.814 on the 30 searched eyes, 0.813 on the other 110).
- The bar has three, three, two and one seeds; the null set's seeds differ by up to 2.4 points.
- ROSE-1 deep stays a weak test, and its filter search over ten images is not stable (a longer grid: ten points more
  on the search images, none on the test images).
- Use one thread (`OCTA_EVAL_THREADS=1`), as the bar did; a network scored from its weights file can differ from the
  same network scored straight after training in the fourth or fifth digit of single images.
- The records of the three baseline sets hold no fingerprint; a change of those folders in place would not be seen.
- No pilot set has been through the command yet; the earlier simulator's set went through the whole path under a new
  tag (development mode, test mode, few labels, pair, protocol, check) in a shadow copy.
