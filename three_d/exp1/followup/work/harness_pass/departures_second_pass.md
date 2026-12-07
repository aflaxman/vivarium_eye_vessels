
## Second pass: addendum 1

Written at @TIME@ UTC on 5 December 2026, after the volume maker had been brought to addendum 1
(`../volumes/DEPARTURES.md`, "Second pass: addendum 1"). This pass held the harness against
addendum 1, E.1 and E.3 to E.6, line by line, and against the first gate's faults
(`../gate/first_gate_result.json`), and finished what was missing. Parts 0a to E above stand as
they were written; where this part and they differ, this part says what holds now. The harness
as it stood before lies in `../harness_before_addendum_1/` (33 code and number files, each with
its SHA-256 in `SHA256SUMS_of_harness_as_copied.txt`, copied at 06:06 UTC).

No queue was started, no cache for training was made and nothing was trained beyond 100 steps.
No test eye was read: every trial used the eyes 6001 to 6006 and the tube fields 7001 and 7006.
`runs_trial/`, `rules_trial.log` and `kept_for_the_record/` were not opened. No score of any
method on any eye was printed or read; what a trial left of scores lies sealed in records that
were deleted with the trial's answers. Every number below is of simulated prototype networks
(read through `scene.legacy_network`; flow not solved) and of the preset `angiovue_3mm`, which
is under its notice: numbers only.

### F. The four scoring files (amendment A14)

| file | changed | what and why |
|---|---|---|
| `rules.py` | no | SHA-256 12a8e95c18cd6924..., as in the copy of before |
| `scores_second.py` | no | 3024a7dc9692c6af..., as in the copy |
| `evaluate.py` | no | 61af31c4879a15cb..., as in the copy |
| `scores.py` | yes | `tail_scores` takes the mask of 3.4 (`inside`) and `score_volume` writes one more number, `marks_in_tail_without_class.U`: the share of the U marks inside the mask that lie in voxels with tail and no class voxel. Why: addendum 1, A.9, "Printed in every case, for Z, X and R: the two parts of e, e itself, and the old share", and "The marks are those of the score in which the pass was earned: the L marks, or the U marks with both parts counted inside the mask of 3.4". The old share was written for the L marks only. No formula that was there changed; no rule reads the number; it is computed once, by this scorer. Test: `test_scores.py`, `test_the_old_share_stands_beside_the_rate_e_for_the_l_and_for_the_u_marks` (counts by hand on the planted field) |

Beside the four, on the path of a score:
- `freeze.py`, rewritten for the first gate's fault 8 (part H). `print_scores.py`: it also
  refuses where `freeze.json` does not say that the two scorers agree or
  `SCORERS_DISAGREE.json` stands.
- `data.py` and `places.py`: a file of a test eye is handed out, and opened, only in a process
  that the queue itself started as one of its jobs (`EXP3D_JOB` begins with `queue: `). Why:
  amendment A14, point 2, "The only command that reads them is the queue's step 9". Before, the
  scoring code read a test eye for whoever ran it by hand, as at 03:58 UTC. A job of a trial
  queue (`run_queue.py --trial`) carries another mark and is refused too. Tests:
  `test_harness.py`, `test_the_loader_hands_a_test_eye_to_the_scoring_code_only` and
  `test_a_job_of_the_queue_carries_its_mark_and_a_job_of_a_trial_does_not`.

None of these changes follows a number: no score existed when they were made, and nothing of
the trial of 03:58 UTC was opened.

### G. Addendum 1, line by line

"Held" was there and is confirmed by reading the code and by the test named; "new" was built or
first tried in this pass.

| addendum 1 | state | where, and the test beside it |
|---|---|---|
| E.1: 222 volumes; the 18 of arm R0 under `random_notail`, their set that of the field | held | `places.needed_volumes`; `test_harness.py`, `test_the_222_volumes_of_the_protocol_and_its_addendum` |
| E.1, E.3: `physics` holds c, r and p; the index names them | new on made volumes | the maker writes `c_um`, `noise_r`, `noise_p`; `make_cache.py` takes them into `index.csv` (seen in `cache_few/index.csv`) |
| E.4: six 3D arms; R0 has the number 7 | held | `places.ARMS`; `test_the_arms_of_the_protocol`; `test_torch.py`, `test_the_rate_and_the_seeds_of_the_protocol` |
| E.4: R0 trains on `random` at q = 0, 2, 4 and `random_notail` at q = 1, 3, 5; thresholds on eye 6006 in the same mix; its own-family number on R's own-family volumes; no test volume without tails | held; new on made volumes without tails | `places.family_of`, `evaluate.set_thresholds`, `evaluate.run_test`; `test_torch.py`, `test_arm_r0_on_made_volumes_without_tails` (eye 6001 scans 0 and 1, eye 6006 scans 0 and 1; three steps; the scoring code on eye 6006 in the place of a test eye); the gate's step 4 trains R0 for 100 steps on a scan with tails and one without |
| E.4: three seeds and a twin of R0; its place in the queue after X | held | `run_queue.plan`; `test_the_order_of_the_queue` |
| E.4: step 7b holds for R0 by itself | held | `run_queue.trained_again`; `test_arm_r0_not_trained_out_is_trained_again_by_itself` |
| E.4: kind loss over the class voxels that the scan could show, weight 0.5 | held | `train.targets_3d`, `train.losses`; `test_torch.py`, `test_the_kind_is_taught_at_the_class_voxels_that_the_scan_could_show` (new, a made-up truth) and `test_a_window_and_its_targets` (eye 6001) |
| E.4, A.10: thresholds of 2D-V and 2D-P as a 3D arm's, on eye 6006 | held; new test | `evaluate.set_thresholds`; `test_torch.py`, `test_the_thresholds_of_the_2d_references_are_set_as_a_3d_arms_on_eye_6006` (2D-V on the largest value over the samples of the random scan, 2D-P on the picture; one threshold for each of the three labels; K2 none) |
| E.4, A.9: the rate e for L (marks `lumen_l`) and for U (marks `lumen_u` inside the mask of 3.4), both parts, and the old share | held; the old share of the U marks is new | `scores.tail_rates`, `scores.tail_scores`, `scores_second.score`; self-test; part F |
| E.4, A.10: S5 and S4-K depth against 2D-V; 2D-P printed on the twelve main scans and, for R in its own family, on the four scans q = 0, 1 | held as records | every run's record holds every score of every volume (`per_volume`): 2D-P on the pictures of the twelve main scans, R on its four own-family volumes. The differences and the words are the reading's |
| E.4, A.13: U in three bands by the calibre of the widest thick voxel above, by both scorers | held | `scores.u_bands`, `scores_second.score`; self-test (two scorers, counts by hand) |
| E.4, A.13: the prior by sample, one level for L and one for U, beside the rules | held | `rules.prior_by_sample`, `rules.run_test`; `test_rules.py`, `test_the_prior_by_sample` |
| E.4, A.15: the reference of K is the commoner kind of eye 6006 | held | `rules.commoner_kind`; `test_rules.py`, two tests; the gate prints it |
| E.4, A.15: seeds 3 and 4 | not in the queue | they follow from the reading (point 12 above) |
| E.4: cuts in the order of version 2, with R0 after X | held | `run_queue.arms_of`, `seeds_of`; `test_the_cuts_in_the_order_of_the_protocol`. The cuts in force are written to `runs/cut.json` and `runs/test_eyes_begun.json`, so the reading knows whether X, 2D-P or R0 was cut; the words ("not decided: X was cut") are the reading's |
| E.4, A.15: `harness/budget.txt`; without it nothing is cut; a cut is decided before step 9 | held; hardened | `run_queue.decided_cut`; `test_cuts_by_a_budget_of_hours`, `test_without_the_budget_file_nothing_is_cut`, `test_a_cut_is_decided_before_the_test_eyes_are_read_and_never_after` (part I, point 38) |
| E.3: the gate asks fixed, random and held to pass C1 to C4 and as built to fail C1, C2, C3 (by (ii)) and C4, in the addendum's forms; C5 for all | new | part H, faults 1 to 3 |
| E.3: the gate prints the share of zero bytes of R's 30 training volumes (one mean, and by sample), the commoner kind of eye 6006, the Dice of "every A-scan marked" on the three labels | held; new test | `gate.step_printed`; `test_what_the_gate_prints_by_the_addendum` |
| E.3, A.10: beside every P the Dice of "every A-scan marked" | held | `scores.p_scores`; in every record |
| E.5: stage R | not built | nothing of stage S stands in its way: the freeze holds the weights, the thresholds and the answers of R0 as it holds R's (`test_freeze.py`, `test_the_freeze_ends_the_queue_where_the_two_scorers_agree`) |
| E.6: sections 5 (the rows S3, S4-K depth, S5; seeds 3 and 4), 7, 8, 9 and 11 | not the harness's | the reading and the report (amendment A15, point 5) |

### H. The first gate's faults that concern the harness

- **Faults 1 to 3 (no whole gate; the maker without the addendum; as built passes C3).** The
  maker now holds the addendum. The gate's step 8 reads the verdicts of the maker's own
  `run_checks.py`, which holds every scan to C1, C2 and C3 as addendum 1 restates them (B.6). It
  asks: fixed, random and held pass C1 to C4 in every scan; as built fails C1, C2, C3 and C4 in
  every scan, and C3 by its second half (`passes_by_part`, `C3ii`); C5 by the maker's own
  `checks.c5`, for the five families, with the files that the second run opened. `gate.py`,
  `verdict_of_the_checks`, `step_c5`; `test_harness.py`,
  `test_the_gate_asks_as_built_to_fail_c3_by_its_second_half` and
  `test_the_gates_verdict_on_the_makers_own_rows_of_eye_6006`. Step 8 also runs with `--few`, on
  the scans of eye 6006 that the few volumes hold, so that its code is tried before the cache.
- **Fault 7 (the cache is not tied to the maker's code).** Mended in three places.
  `make_cache.py` writes the maker's digest (`volumes.maker_digest()`: code, table and both)
  into `digests.json` and into every row of the index, makes a volume again whose row names
  another maker, and does not make the whole cache while the table does not name every addendum
  in force. The gate's step 1b asks that the list, every row and the `physics` inside every
  volume that is not of a test eye name the maker as it stands and say `table_is_the_file`. Step
  8 asks that the volume of every scan of eye 6006 that it checks has the SHA-256 of the bytes
  of the cached volume of that scan (27 volumes in the whole gate). `test_harness.py`,
  `test_the_gate_holds_the_makers_table_and_code_against_the_cache`,
  `test_the_cached_volumes_are_held_against_the_scans_that_are_checked`,
  `test_the_harness_forms_the_makers_digest_as_the_maker_does`.
- **Fault 8 (`QUEUE_ENDED` was written although the scorers disagreed).** `freeze.py` writes
  `QUEUE_ENDED` and `scores.json` only where the two scorers agree: every score that a test
  reads is the same to 1e-6 in every volume, none is given by the harness and not by the second
  scorer, the second scorer's file is there, and the second scorer made "the scan could show"
  itself from the instrument's cells (protocol, section 6). Where they do not, the digests go
  into `freeze_not_ended_{time}.json`, every disagreement is printed and written to
  `SCORERS_DISAGREE.json` with its run, its volume, the name of the score and the size of the
  difference, and no score is printed; the queue's log says that the queue has not ended, and
  `print_scores.py` prints nothing. The freeze job of the queue is done when `QUEUE_ENDED`
  stands, not when a file of digests does. `test_freeze.py` (seven tests), `test_harness.py`,
  `test_the_queue_is_not_called_ended_before_the_freeze_says_so`. What follows a disagreement
  is the coordinator's written decision.
- **Fault 9 (the start did not hold the addenda against the gate's).** `run_queue.gate_allows`
  holds against `gate.json`: the protocol, the addenda in force (file and digest, in order), the
  maker's digest, the cache's list and the cache's index.
  `test_the_start_of_the_queue_holds_what_stands_against_what_the_gate_saw`.
- **Fault 6 (the bound on the disk) and fault 14 (the walk over the folder).** By amendment A15
  the bounds stand in `places.py` and nowhere else: the queue stops before a job when the
  experiment's folder holds more than 950 MB or the disk has less than 8.1 GB free; the cache
  maker asks for 8.3 GB before it writes and stops before a field at 8.1 GB. The walk leaves
  out a file that vanishes under it. `test_the_bounds_on_the_disk_stand_in_one_place`,
  `test_the_walk_over_the_folder_survives_a_file_that_vanishes`.
- **Fault 11 (the count for the word "anatomy").** The gate's step 7 counts the class voxels of
  every training eye and tube field and prints both means of the tube fields against the mean
  of the five training eyes: the six fields 7001 to 7006 and the five that train arm N. It says
  "matched" when both lie within the 10 % of 2.8. `gate.anatomy_count`;
  `test_the_count_that_decides_the_word_anatomy`.

### I. Readings taken in this pass

34. **The scans without tails in the gate's checks.** E.3 has the gate ask "fixed, random and
    held" to pass C1 to C4. The scans without tails are scans of the random family with m = 0.
    Taken: their verdicts are printed beside and not asked; C5 is asked of all five families of
    the maker. Their noise is that of the random scan to the bit, so C2 and C3 read the same
    there.
35. **"As built fails"** is asked in every one of the six scans of eye 6006, as the harness had
    it. The text says "as built fails C1, C2, C3 and C4" and does not say in how many scans; the
    harder demand on the control was kept.
36. **The old share for the U marks** (part F): the share of the marks inside the mask of 3.4.
    A.9 names "the old share" without saying on which marks when the pass was earned in U.
37. **A score that only one scorer gives.** A score that the harness gives and the second scorer
    does not is a disagreement. A number that the second scorer alone gives (the runs of K
    beside a 2D answer) is read by nothing and is only counted.
38. **"Before step 9, never after."** When the first job on the test eyes starts, the queue
    writes the cuts in force into `runs/test_eyes_begun.json`. From then on neither hours in
    `budget.txt` nor `--cut` change them, up or down. Before, a `--cut` given at a restart was
    taken after the test eyes had been read.
39. **The word "anatomy".** 2.8 says "the tube fields". The gate prints both counts and says
    "matched" only when both lie within 10 %: the harder form to earn. No tube field is made
    again for it.
40. **Both floors of the disk.** A15 names 8.3 GB for whoever writes more than 50 MB and the
    task of this pass 8.1 GB before every job of the queue. The cache maker has both: 8.3 GB
    before it begins, 8.1 GB before every further field.
41. **An addendum is in force when its digest file stands** (as `places.addenda_in_force` had
    it). The whole cache is not made while the maker's table does not name every such addendum.
42. **The hours of the dry run** are the steps and volumes of every job times the harness's own
    timing (`timing.json`): a 2D job of thresholds or of the test eyes is planned as a 3D one,
    an upper figure. The plan of `time_step.py` (`queue_plan.json`) is kept beside it.

### J. What the queue writes for the readings that changed (addendum 1, section C)

The reading is not built here. Its numbers are in the records, volume by volume
(`runs/{run}/record.json`, part `test`, `per_volume`; the rules in `runs/rules/rules.json`):

- S3: `e.L`, `e.L.tail_part`, `e.L.empty_part` and `marks_in_tail_without_class` from the L
  marks; `e.U`, `e.U.tail_part`, `e.U.empty_part` and `marks_in_tail_without_class.U` from the
  U marks inside the mask of 3.4; for every 3D arm, Z, X and R among them. `e.L` and `e.U` by
  both scorers.
- U in bands: `U.10_15`, `U.15_25`, `U.25_up`, each with `.recall` and `.positives`.
- The prior by sample: `prior_L.all` and `prior_U.all` beside the rules, with the shares, the
  level and the samples marked.
- The floors of P: `P.lumen.every_pixel_marked`, `P.large.every_pixel_marked`,
  `P.capillary.every_pixel_marked`.
- The reference of K: `every_voxel_of_the_commoner_kind`, and the kinds chosen on eye 6006.
- 2D-P beside: its scores on the pictures of every test scan; R's on its own-family volumes.
- The saved answers hold the marks themselves (`lumen_l`, `lumen_u`, as packed bits), on the
  test volumes and on the threshold field. A rate over other voxels than those of A.9 can be
  made from them and from the truth files by both scorers, without a network being run again.

### K. Not built in this pass

- The reading (S1 to S5, the words, seeds 3 and 4, what a "no" would have caught), the report
  and stage R.
- Anything that only a draft of an addendum 2 proposes. The harness scores K2 without the
  largest vessel, the rate e and the score without a threshold as parts 0b and C above have
  them, which is addendum 1's wording.
- Of the counts that 2.7 has the gate print: the voxels with a noise-free cell signal of half
  of free flow or more (point 36 above).
- `scores_second.py` imports nothing of the harness, so the guard that hands a test eye to a
  job of the queue only does not hold it; the queue is the one that runs it.

### L. What was tried in this pass, and what was not

Every trial is on a few volumes made by the maker as it holds addendum 1 (`cache_few/`,
`make_cache_few_addendum_1.log`, 06:12 to 06:16 UTC: fourteen scans of the eyes 6001 to 6006 and
of the tube fields 7001 and 7006; instrument seeds 100 e + q, generators `[e, q, family,
stream]`; maker digest 6c91b717d94f667e...). Two threads, nice 15, one process at a time, while
other runs shared the machine (load 3.4 to 5.6). The scripts and logs of the trials lie in
`../followup/work/harness_pass/`.

- **Tests.** @PYTEST@ tests pass under pytest with the instrument's Python (@PYTEST_WHEN@ UTC;
  64 before this pass), 12 under `run_torch_tests.py` (06:24 to 06:27 UTC; 9 before).
- **The self-test** passes (06:29 UTC): five planted cases, 32, 32, 32, 17 and 29 numbers held
  against both scorers.
- **The two scorers on scans of the eyes 6001 to 6006** (`two_scorers_on_six_eyes.py`, 06:29
  UTC; marks made from the bytes at fixed percentiles, forced choices by chance from the
  generator `[20261205, eye]`): eye 6001 random scan 0, eye 6002 random scan 0, eye 6003 scan 3
  without tails, eye 6004 held scan 0, eye 6005 fixed scan 0, eye 6006 held scan 0 and as built
  scan 0. 32 numbers a scan, 224 in all, every score that a test reads among them: largest
  difference 0. The second scorer's own masks are those of the truth files in all six eyes.
- **Trials of 20 steps** (06:29 to 06:30 UTC; seed 0; `train.py` itself): arm R on eye 6001,
  random scans 0 and 1 (generator `[0, 0, 20]`, 0.379 s a step, weights 9d89c9a251c39d4b...);
  arm R0 on eye 6001, random scan 0 and scan 1 without tails (`[7, 0, 20]`, 0.252 s,
  4596f575101beedb...); arm N on tube field 7001, random scan 0 (`[1, 0, 20]`, 0.292 s,
  b01a2b19e218727e...); 2D-V on the same scans as R (`[5, 0, 20]`, 0.086 s,
  d29cb281f8023660...). Then, for each: the thresholds (R, R0 and 2D-V on eye 6006: random scan
  0, and for R0 also scan 1 without tails; N on tube field 7006 and, beside, on eye 6006) and
  the scoring code on eye 6006 in the place of a test eye (held scan 0 and, as its own family,
  random scan 0). The rules: the search on the held scan 0 of eye 6006 and their 28 choices on
  that scan, with the prior by sample and the commoner kind. Then `scores_second.py` as a
  command with the instrument's cells, and `freeze.py`: 546 numbers by both scorers, largest
  difference 0, `QUEUE_ENDED` written, 59 files frozen, the weights and the four answer files of
  R0 among them. Every job ran; no score was printed or read; the records were read for names,
  times and digests only (`trial_names_and_digests.json`), and the answers, weights and records
  of the trial were deleted afterwards.
- **One job twice** (`twice.py`, 06:32 and 06:33 UTC): arm R0, seed 0, generator `[7, 0, 30]`, 30
  steps on eye 6001 (random scan 0 and scan 1 without tails), the loss written at every step.
  The 30 losses are the same, the loss on the fixed windows is the same, and the weights have
  SHA-256 9cba68b71335bc30bb56cc7c930d12cca7dbdc5b994d7dc895fcee3a793151a2 both times (1.18 and
  0.41 s a step).
- **Times** (`time_step.py`, 06:33 to 06:35 UTC, load 5.4; arm R and arm 2D-V, seed 0, eye 6001
  random scans 0 and 1; median of 30 steps): 0.365 s a 3D step (0.24 to 3.78; 0.66 processor
  seconds), 0.060 s a 2D step (0.055 to 0.089); one volume (eye 6006, held, scan 0, a network
  that is not trained) 2.3 s, forward 1.8 s.
- **The dry run of the queue** (`run_queue.py --dry-run`, 06:35 UTC; `queue_dry_run.txt`): 85
  jobs when every arm is trained out; 60,000 steps of the 3D network and 20,000 of the 2D one;
  7.2 hours at the seconds a step of 06:33 UTC, 31.1 hours at those of 04:03 UTC (1.67 and
  0.46 s) and 35.8 hours at those of 04:30 UTC (1.94 and 0.48 s). An arm that is not trained
  out adds 1.6 hours for each 3D arm of its readings and 0.3 for a 2D reference at today's
  seconds. The six cuts save 0.1, 0.3, 1.3, 2.4, 2.8 and 3.3 hours, counted together.
- **The gate on the few volumes** (`gate.py --few`, @GATE_WHEN@ UTC; `../gate/gate_few.json`):
  @GATE@

Not tried: the whole cache and the whole gate (no `READY_FOR_THE_CACHE.md`); the queue itself
(its order, cuts, budget, start and end are tested on made-up records, and its jobs were run
one by one by hand on a few volumes); any training beyond 100 steps; whether 2,000 steps train
an arm out; tube fields 7002 to 7005; the thresholds of 2D-P on six pictures (one was tried);
arm R0 on eyes 6002, 6004 and 6005; a disagreement of the two scorers on real answers (planted
ones are tested); the same bytes on another machine. `tube_fields.py`, `test_tubes.py`,
`test_rules.py` and the body of `test_scores.py` were not read line by line in this pass and
were not changed (one test was added to `test_scores.py`).
