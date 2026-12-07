# The reading of experiment 3D-1: what it reads and what it gives

Written from the code of the harness (`three_d/exp1/harness`, as it stood on 5 December 2026,
12:11 to 12:44 UTC) and from the three fixed texts (protocol version 2, addendum 1, addendum 2).
No record of the queue was opened. Every silence of the texts that this file settles is listed
in `SILENCES.md` with both readings. A made-up runs directory in this layout is written by
`make_records.py CASE OUT`; `cases.json` says what each case plants.

Amended on 5 December 2026 by amendment A26 of the coordinator (`three_d/exp1/COORDINATOR.md`,
13:55 and 14:20 UTC); its points 17, 19 and 20 (14:23, 15:39 and 15:49 UTC) were brought in
after the two makings had been brought to the others, and its point 21 (16:38 UTC) with two
places that it did not decide then (what names a best rule: 1.3, 2.11; what a helper that
cannot be loaded covers: 2.1) after the two makings had been compared for the third time.
Its points 22 and 23 (17:08 and 17:40 UTC) decided both places as they stand here; they were
brought in after the fourth comparison, with two places that A26 did not decide then (the
digits of a rule's word: 1.3; what a function of the helper's file is: 2.1). Its point 24
(19:09 UTC) decided both and more: the name of a best rule is one of seven words (1.3), the
helper is a function that a `def` of its file made, and a helper that ends the process ends
the making with its exit code (2.1). It was brought in after the fifth comparison.
`CHANGED_BY_A26.md` lists every change.
Where a word of this file and A26 differ, A26 holds.

Words: *the runs directory* is the folder that a making is given with `--runs`. A *run* is a
folder `{arm}_s{seed}` (2,000 steps) or `{arm}_s{seed}_{steps}` (4,000 or 8,000 steps) in it
(`run_queue.run_dir`, run_queue.py:100). The arms are `R`, `N`, `X`, `Z`, `H`, `R0`, `2D-V`,
`2D-P` (`places.ARMS`, places.py:77).

## Part 1. What a reading reads

All files are JSON written by Python's `json.dumps(..., indent=1)`. **A score that is no number
stands in them as the bare token `NaN`**, which Python's `json.loads` reads as a float NaN. A
score that was not made is an absent key.

### 1.1 The files, once the queue has ended

| file below the runs directory | written by | what a reading takes from it |
|---|---|---|
| `QUEUE_ENDED` | `freeze.freeze`, freeze.py:443 | nothing (the harness asks it before a making runs) |
| `scores.json` | `freeze.gathered`, freeze.py:82; written at freeze.py:422 | **every score of the first freeze** (1.2, 1.3) |
| `rules/rules.json` | `rules.run_search`, rules.py:416; `rules.run_test`, rules.py:436 | `best_rule` (1.3) |
| `trained_out.json` | `run_queue.trained_out_words`, run_queue.py:148; written in `run_job`, run_queue.py:902 | the word "trained out" (1.4) |
| `test_eyes_begun.json` | run_queue.py:1142 | `cut`: the number of cuts in force (1.5) |
| `step_11.json` | `run_queue.write_step_11`, run_queue.py:478 | `readings`, `runs` of step 11 (1.6) |
| `STEP_11_ENDED`, `scores_step_11.json` | `freeze.freeze_step_11`, freeze.py:546, 550 | the scores of seeds 3 and 4 (1.6) |
| `scores_second.json` | `scores_second.main`, scores_second.py:423 | nothing: the second scorer's numbers, keyed by the directory of the answers; the freeze held them against `scores.json` to 1e-6 |
| `freeze.json` | `freeze.freeze`, freeze.py:423 | nothing (`queue_ended`, `two_scorers.agree`, `reading_sha256`, `files`, `cache`) |
| `{run}/record.json` | `train.train`, train.py:351; `evaluate.run_threshold`, evaluate.py:203; `evaluate.run_test`, evaluate.py:254 | nothing that `scores.json` does not hold; thresholds stand under `threshold.{set}.thresholds` |
| `cut.json`, `queue_start.json` | `run_queue.decided_cut`, run_queue.py:825; `write_first_start`, run_queue.py:771 | nothing (the time of a cut; whether a budget stood) |

A reading reads the harness's scorer (`scores.json`), not the second scorer's file (SILENCES 1).

### 1.2 The scores of a run

`scores.json` is `{"runs": {run: {set: PART}}, "rules": RULES}` (a made-up one also has
`"made_up": true`). `set` is the threshold set: `own` for every arm; arm N has a second,
`eye6006` (`evaluate.threshold_sets`, evaluate.py:193). **The reading reads the set `own`**; N's
`eye6006` stands beside S4 only. `PART` is what `evaluate.run_test` seals (evaluate.py:296):

    "main"        the score of the run: name -> number, the mean over the 12 main test volumes
    "per_eye"     {"6007": {...}, "6008": {...}}
    "own_family"  the mean over the run's own-family volumes; {} for H, 2D-P and after cut 1
    "per_volume"  {"held_field6007_q0.npz": {...}, ...}; 2D-P: "picture_field6007_q0.npz";
                  own family: "random_field6007_q0.npz", "fixed_...", "as_built_..." (q 0 and 1)

A mean leaves out the volumes in which the score is no number, and is `NaN` where every volume
is (`scores.mean_of`, scores.py:520). The names of `main` (`scores.score_volume`, scores.py:466):

| what | names | arms |
|---|---|---|
| L and U in three rows, with recall | `L.all`, `L.wide`, `L.capillary`, `U.all`, `U.wide`, `U.capillary`, each also with `.recall` | 3D |
| K2 in both forms | `K2`, `K2.without_largest` | all |
| the share of the largest run, the runs | `largest_run_share.artery`, `largest_run_share.vein`, `runs.artery`, `runs.vein` | all |
| P on the three 2D labels, and its floor | `P.lumen`, `P.large`, `P.capillary`, each also with `.every_pixel_marked` | all |
| the rate e of S3 (addendum 2, 6.3) | `e.L`, `e.U` | 3D |
| its parts, printed beside | `e.L.tail_part`, `e.L.empty_part`, `e.L.samples`, `e_pooled.L`, `e_as_addendum_1.L` (with `.tail_part`, `.empty_part`), `marks_in_tail_without_class`; the same with `U`, and `marks_in_tail_without_class.U` | 3D |
| the score without a threshold | `area_under_precision_recall.once` | 3D |
| read by no row | `K3`, `K3.without_largest`, `Kv`, `L.tolerant`, `tail.dice`, `on_top.*`, `U.10_15`, `U.15_25`, `U.25_up` (with `.recall`, `.positives`), `R2.*` | 3D |

### 1.3 The rules

`RULES` (the part `test` of `rules/rules.json`, rules.py:484) is

    "main"       {"rule3_L.all": {name: number}, ..., "prior_L.all": {...}, "prior_U.all": {...}}
    "per_volume" {"rule3_L.all": {"held_field6007_q0": {...}}, "prior_L.all": {"field6007": {...}}}
    "every_voxel_of_the_commoner_kind"   {"K2": ..., "K3": ..., ...}

A key `rule{r}_{number}` is rule r with the numbers that the search set for `number`, one of
`L.all`, `L.capillary`, `U.all`, `U.capillary` (`rules.NUMBERS`). **The best rule of a number is
`rules/rules.json` -> `best_rule` -> `{number}`** (a word such as `rule7`; `rules.best_rule`,
rules.py:349: the highest score in the search on eye 6006). A best rule is one of the seven
rules: its name is one of the seven words `rule1`, `rule2`, `rule3`, `rule4`, `rule5`, `rule6`,
`rule7`, spelled exactly so (A26, point 24 (a); protocol, 4.4; `rules.RULES`), and each of the
seven is a name. Nothing else under `best_rule` names a best rule. An empty text names no rule
(A26, point 21 (b)), and neither does a word that is no rule's: the prior by sample stands
beside the rules (`prior_L.all`, `prior_U.all`; addendum 1, A.13) and is the best rule of no
number (`SILENCES.md`, 42). `rule07`, `rule0`, `rule8` and `rule10` name no rule either, nor
does one of the seven words with anything before or after it, also where `scores.json` holds
an entry under the key that the word makes (`SILENCES.md`, 44 and 45). The seven words take the
place of the form "the word `rule` and digits" of A26, point 22 (a).
`scores.json` does not hold `best_rule`. **The
score of the best rule is `scores.json` -> `rules` -> `main` -> `{best}_{number}` -> `{number}`.**
The best rule is never chosen by a score on the test eyes: another rule may score higher there.
The rows beside come from the same entry (`rule7_L.all` has `L.wide`, `L.capillary` and the
recalls of the same marks).

### 1.4 "Trained out"

`trained_out.json` is `{"at_2000": {arm: ENTRY}, "line": 0.95, "written": ..., "at_4000": {arm:
ENTRY}}`; `at_4000` only where an arm was trained again. `ENTRY` has `word`: `trained out`,
`not trained out` or `not checked` (no record of the run or of its twin), and beside it
`loss_at_2000`, `loss_at_4000` (or `loss_at_4000`, `loss_at_8000`) and `ratio`. `at_2000` names
all eight arms. The twin of seed 0 is the run `{arm}_s0_4000`. Where an arm is not trained out
at 2,000 steps, every arm of every reading that it enters is trained again
(`run_queue.trained_again`, run_queue.py:185): the runs `{arm}_s0_4000` (the twin itself),
`{arm}_s1_4000` and `{arm}_s2_4000` are scored and stand in `scores.json` beside the runs of
2,000 steps, and `at_4000` has the word of the twin `{arm}_s0_8000`. A twin of an arm that was
not trained again has no scores.

### 1.5 Cuts

`test_eyes_begun.json` -> `cut` is a number 0 to 6: all cuts up to it hold (`run_queue.CUTS`,
`arms_of`, `seeds_of`, run_queue.py:90, 168, 179). 1: no own-family volumes (`own_family` is
`{}`). 2: no run of 2D-P. 3: no run of X. 4: no run of R0. 5: Z has seed 0 only. 6: N has seed
0 only. A cut arm has no run in `scores.json`, and `trained_out.json` may say `not checked` for
it.

### 1.6 Step 11

Once `STEP_11_ENDED` stands, `scores_step_11.json` has the same form as `scores.json` with the
runs of seeds 3 and 4 alone and `"rules": {}`. A run of step 11 has the steps of the row that
called it: `{arm}_s3` and `{arm}_s4` for a row that is read at 2,000 steps, `{arm}_s3_4000` and
`{arm}_s4_4000` for a row that is read at 4,000 (2.5). One arm may have runs of both, where two
rows called that read it at different steps (A26, point 17). For each row a making takes the
runs of seeds 3 and 4 at the steps that row is read at (2.7), and no others. `step_11.json` has
`readings` (the rows that step 11 was started for) and `runs`. Without `STEP_11_ENDED` a
reading reads no run of step 11.

### 1.7 Missing: what the code leaves unwritten

1. **The word "anatomy".** Whether the tube fields are matched stands in `three_d/exp1/gate/
   gate.json`, outside the runs directory. A making does not read it and attaches the
   sentences `S4.words_by_the_gate` and `S4-K.wiring.words_by_the_gate`; the report takes the
   word and the percentage from the gate's file.
2. **In how many volumes a score was no number** (addendum 2, 1.5) is not written as a count.
   It can be counted from `per_volume`; the makings do not give it.
3. **The number of tubes a field and the share at 30 um** (addendum 2, 1.1) are the gate's,
   not in the runs directory.
4. **The 0.43 of a plain threshold in the fixed family** (addendum 1, section C) is a number
   of the text, not of a record. The sentence names carry it.
5. **A five-seed number of one arm alone** has no place in the output: five-seed numbers are
   given where every arm of a row has seeds 3 and 4 (part 2.7).
6. **Seeds 3 and 4 of an arm that was trained again for another row.** A making reads seeds 3
   and 4 at the steps of the row and never runs of other steps. Whether the queue made them at
   those steps is the queue's (COORDINATOR.md, A26, point 5): the report says for every row
   that called whether its seeds were trained at its steps.
7. **The share of each band of U** (addendum 1, A.13) is the report's, from
   `U.10_15.positives`, `U.15_25.positives` and `U.25_up.positives` of `scores.json`; the
   makings do not give it.
8. **For the report alone**: the two parts of e, e itself and the old share for Z, X and R; U
   in bands; the prior by sample beside the rules; the reference of K (every voxel of the
   commoner kind); the time of a cut. All stand in `scores.json` and `cut.json`.

## Part 2. What a making gives

### 2.1 How it is called

    /opt/vev/bin/python -B <its file> --runs <the runs directory> --out <a file>

by `print_scores.run_making` (print_scores.py:150): a process of its own, started in the folder
of its file, `nice -n 15`, `OMP_NUM_THREADS=2`, the instrument's Python (numpy, no PyTorch), an
hour of time, exit code 0. What it prints goes into a log that nobody is shown. The files are
`three_d/exp1/reading/a/read.py` and `three_d/exp1/reading/b/read.py`; every helper lies in the
making's own folder. A making opens the runs directory to read and writes the file of `--out`
and nothing else. It loads `three_d/exp1/protocol/power_of_the_rule.py` from its place
(`<its file>/../../../protocol/power_of_the_rule.py`) and calls `caught_nine_in_ten`; it does
not copy it. The helper is named in `harness/reading.sha256` with its SHA-256, so the harness
computes its digest again before it runs a making; a making calls the helper as it stands and
holds no digest of its own. A making that cannot load the helper ends with an error (an exit
code that is not 0) and writes no reading, whatever the records hold (A26, point 19 (d)).
The helper is the function `caught_nine_in_ten` of that file: it is not loaded either where
the file gives no function of that name, or ends in an error or ends the process while it is
loaded (`SILENCES.md`, 43; A26, points 22 (c) and 23). What stands under the name is taken
only if it is a function of Python defined in that file (a `def`): a class, an object that
can be called, a built-in or anything else under the name is a helper that cannot be loaded
(A26, point 24 (b); `SILENCES.md`, 46 and 49). A helper that ends the process, while it is
loaded or in a call, ends the making with the exit code that the helper gave, 0 among them,
and without a reading: no making can do otherwise, and "an exit code that is not 0" does not
hold in that one state (A26, point 24 (c); `SILENCES.md`, 47). Where the file asks Python for
the end of the process while it is loaded (`sys.exit`), a making can do otherwise: it ends
with an error (points 22 (c) and 23; `SILENCES.md`, 48). A helper that was loaded and then
fails in a call makes the row that asked for it a row that cannot be read (2.11; A26, point
22 (c)).

The file of `--out` holds one JSON object with exactly the keys `S1`, `S2`, `S2x`, `S3`, `S4`,
`S4-K`, `S5`, in this order, each a ROW (2.3) or a row that cannot be read (2.11). The harness
holds the two objects against each
other name by name: words and truth values the same, numbers to 1e-9, lists of the same length
and order, null equal to null only.

### 2.2 Numbers and arithmetic

- **A number that is no number (NaN, infinite) and an absent number are both written `null`.**
  Never `NaN`. Truth values are `true` and `false`; a truth value that cannot be said is `null`.
- **Exact arithmetic.** A score is the decimal number that the file holds: `Fraction(repr(x))`
  of the float that `json.loads` gives. d_i, their sum, mean and variance (n - 1) are exact
  fractions. Every test is decided on the fractions, with no tolerance and no square root:
  "mean above twice the standard deviation" is `mean > 0 and mean*mean > 4*variance`;
  "mean plus twice the standard deviation at or below b" is `b - mean >= 0 and
  4*variance <= (b - mean)**2`; "minus the mean above twice the standard deviation" is
  `mean < 0 and mean*mean > 4*variance`; "|mean| + 2 sd at or below b" is `b - abs(mean) >= 0
  and 4*variance <= (b - abs(mean))**2`; and, for the other reading of 2.8, "|mean + 2 sd| at
  or below b" is `(b - mean >= 0 and 4*variance <= (b - mean)**2) and (mean + b >= 0 or
  4*variance >= (mean + b)**2)` (SILENCES 2).
- Written numbers: `d` and `mean` are `float(fraction)`; `sd` is `math.sqrt(float(variance))`.
  The spread handed to `caught_nine_in_ten` is that `sd`.
- A d_i exists for a seed when both runs stand in the scores and both scores are numbers. A
  seed whose run is missing is not among the seeds of a comparison. **A seed whose score is no
  number gives the d_i `null`; then `mean` and `sd` are `null` and every test of the comparison
  is `false`** (SILENCES 3). Every test of a comparison is `false`, and
  `caught_nine_in_ten` is `null`, unless the comparison has three d_i that are numbers on
  three seeds, or five on five seeds: the tests of section 5 take three (or five) runs of an
  arm (protocol, 12.7). A difference asked on five seeds that has three d_i (seeds 0, 3 and
  4) gets no test either (A26, point 19 (b)). `mean` is given from one d_i on and `sd` from two on; with no d_i both
  are `null` (a d_i that is `null` leaves both `null`, as above). `not_decided` of a
  comparison on which no test can be made is `true`; its `stays_at_or_below_bound` and
  `within_bound_of_0` are `false`, and `null` where `bound` is `null`.
- The seeds of a comparison "on three seeds" are those of 0, 1, 2 for which both runs stand in
  `scores.json`; "on five seeds" those of 0 to 4, seeds 3 and 4 from `scores_step_11.json`.
- A comparison is made from two runs of the same seed. Nothing is averaged before the d_i.

### 2.3 A ROW

The keys of a row, in this order:

| key | value |
|---|---|
| `word` | the word of the row (2.6): from five seeds where they were called and trained, else from three (S4-K: half by half, 2.7) |
| `word_on_three_seeds` | the word from seeds 0, 1, 2 |
| `word_on_five_seeds` | the word from seeds 0 to 4, or `null` (2.7) |
| `two_readings` | a list, mostly empty (2.8) |
| `sentences` | the names of 2.9 that apply, in the order of 2.9 |
| `cut` | `test_eyes_begun.json` -> `cut` |
| `read_at_steps` | 2000 or 4000 (2.5) |
| `trained_out` | for each arm in the column "arms" of 2.4, cut or not, in its order: `{"at_2000": word or null, "at_4000": word or null}`, the words of `trained_out.json` (`null` where it has no entry); in S4-K and S5 the same for 2D-P, after the arms |
| `seeds_3_and_4` | `{"called": bool, "arms": [...], "trained": bool}` (2.7) |
| `extra` | the keys of the row in 2.6, for the seeds that give `word` |
| `comparisons` | name -> COMPARISON on seeds 0, 1, 2 at `read_at_steps`, in the order of 2.4 |
| `comparisons_on_five_seeds` | the same on seeds 0 to 4, or `null` (2.7) |
| `comparisons_at_2000_steps` | the same from the runs of 2,000 steps where `read_at_steps` is 4000, else `null` |

A COMPARISON, keys in this order:

| key | value |
|---|---|
| `first`, `second` | the arm, or for a rule its key (`rule7_L.all`) |
| `score` | the name of the score in `main` |
| `margin`, `bound` | m and b of 2.4 (`bound` may be `null`) |
| `n` | the number of seeds of the comparison |
| `d` | the d_i in the order of the seeds: first less second; against a rule, less the rule's one score |
| `mean`, `sd` | of the d_i (n - 1); `null` where 2.2 says so |
| `counts_at_plus_margin` | every d_i > 0, mean > m, mean > 2 sd |
| `counts_at_minus_margin` | every d_i < 0, mean < -m, -mean > 2 sd |
| `stays_at_or_below_bound` | every d_i <= b and mean + 2 sd <= b; `null` where `bound` is `null` |
| `within_bound_of_0` | every d_i strictly between -b and +b, and \|mean\| + 2 sd <= b; `null` where `bound` is `null` (SILENCES 4, 5) |
| `not_decided` | none of these holds: `counts_at_plus_margin`, `counts_at_minus_margin`, and the "no" of the comparison in 2.4 (`stays` or `within`; none where 2.4 has "-") |
| `caught_nine_in_ten` | `caught_nine_in_ten(sd, m, n)` where `counts_at_plus_margin` is false and `sd` is a number and the comparison has three or five d_i; else `null`. A result that is not finite is `null` (SILENCES 6) |
| `rows`, `rows_disagree_in_sign` | only where `score` is `L.all` or `U.all`: see below |

`rows` is `{"all": {"recall_first", "recall_second"}, "wide": {"mean", "recall_first",
"recall_second"}, "capillary": {the same}}`: `mean` is the mean of the d_i of that row's score
from the same two entries; a recall is the mean over the seeds of the comparison of
`{score}.{row}.recall` (a rule: its one number, also where the comparison has no seeds);
`null` where a number is missing or no number.
`rows_disagree_in_sign` is `true` where the mean of the row "all" is above 0 and that of "wide"
or "capillary" below 0, or the reverse; a mean of exactly 0 disagrees with nothing; `null` where
the mean of "all" is `null` (SILENCES 7).

### 2.4 The comparisons of each row

"no" is the test that decides the comparison beside "counts"; "calls" marks the comparisons
that can call seeds 3 and 4 (2.7). The second of `R-rule.*` and `H-rule.*` is the best rule of
the number named (1.3). N is read with its set `own`, but for the two comparisons that say
`eye6006`.

| row | arms (`places.READINGS`) | comparison | first, second, score | m | b | no | calls |
|---|---|---|---|---|---|---|---|
| S1 | R, H | `R-rule.L.all`, `R-rule.L.capillary`, `R-rule.U.all`, `R-rule.U.capillary` | R, best rule of the number, the number | 0.05 | 0.02 | stays | yes |
| | | `H-rule.L.all`, `H-rule.U.all` | H, best rule, the number | 0.05 | null | - | no |
| S2 | H, R | `H-R.L.all`, `H-R.U.all` | H, R | 0.05 | 0.05 | stays | yes |
| | | `H-rule.L.all`, `H-rule.U.all` | as in S1 | 0.05 | null | - | no |
| S2x | R, X | `R-X.L.all`, `R-X.U.all` | R, X | 0.05 | 0.02 | within | no |
| S3 | R, Z, X | `R-Z.L.all`, `R-Z.U.all`, `X-Z.L.all`, `X-Z.U.all` | | 0.05 | 0.02 | stays | yes |
| | | `Z-X.e.L`, `Z-R.e.L`, `Z-X.e.U`, `Z-R.e.U` | Z less X or R, score `e.L` or `e.U` | 0 | null | - | no |
| S4 | R, N | `R-N.L.all`, `R-N.U.all` | R, N (`own`) | 0.02 | 0.02 | within | yes |
| | | `R-N.L.all.eye6006`, `R-N.U.all.eye6006` | R, N (`eye6006`) | 0.02 | 0.02 | within | no |
| | | `R-N.area_under_precision_recall.once` | R, N (`own`) | 0.02 | 0.02 | within | no |
| S4-K | R, N, 2D-V | `R-N.K2`, `R-N.K2.without_largest` (wiring) | R, N | 0.05 | 0.02 | stays | yes |
| | | `R-2D-V.K2`, `R-2D-V.K2.without_largest` (depth) | R, 2D-V | 0.02 | null | - | yes |
| | | `R-2D-P.K2`, `R-2D-P.K2.without_largest` | R, 2D-P | 0.02 | null | - | no |
| S5 | R, 2D-V | `R-2D-V.P.lumen`, `R-2D-V.P.large`, `R-2D-V.P.capillary`, `R-2D-V.K2`, `R-2D-V.K2.without_largest` | R, 2D-V | 0.02 | 0.02 | stays | yes |
| | | `R-2D-P.P.lumen`, `R-2D-P.P.large`, `R-2D-P.P.capillary`, `R-2D-P.K2`, `R-2D-P.K2.without_largest` | R, 2D-P | 0.02 | 0.02 | stays | no |
| | | `R.own_family-2D-P.P.lumen`, `...P.large`, `...P.capillary`, `...K2`, `...K2.without_largest` | see below | 0.02 | 0.02 | stays | no |

A comparison whose arm was cut stands with `n` 0, `d` `[]`, `mean` and `sd` `null` and every
test `false` (`caught_nine_in_ten` `null`). In `R.own_family-2D-P.*` the first number of a seed
is R's `own_family` -> score, and the second is the mean, over the four volumes
`picture_field6007_q0.npz`, `picture_field6007_q1.npz`, `picture_field6008_q0.npz` and
`picture_field6008_q1.npz` of 2D-P's `per_volume`, of the score (as an exact fraction; a volume
without a number is left out); `first` is `R.own_family`, `second` `2D-P.four_pictures`. After
cut 1 or cut 2 they stand with `n` 0. A comparison with 2D-P reads R at `read_at_steps`, and
2D-P at 4,000 steps where `trained_out.json` has `not trained out` for 2D-P in `at_2000`, else
at 2,000 steps; on seeds 0, 1, 2 only (SILENCES 8). Where 2D-P is `not trained out` in
`at_2000` and its runs of 4,000 steps do not stand in `scores.json`, a comparison with 2D-P
has no seeds (`n` 0): its runs of 2,000 steps are not read in their place (A26, point 20 (a)).
`R.own_family-2D-P.*` likewise: R's
`own_family` of the run that the row reads, and the four pictures of the run of 2D-P that is
read. In `comparisons_at_2000_steps` R is read at 2,000 steps and 2D-P as in `comparisons`.

The bound of `X-Z.*` and of `R-rule.*.capillary` enters no word; it is read by `not_decided`
alone (SILENCES 11). The margins, bounds and tests of the comparisons that no rule reads
(`R-N.area_under_precision_recall.once`, every `R-2D-P.*` and `R.own_family-2D-P.*`) are this
file's own: the report prints no "counts" or "within" for them as if a rule had read them. The
own-family differences of K2 stand in the row S5 and belong beside the depth half of S4-K as
well (addendum 1, A.10).

### 2.5 The guards, and the steps a row is read at

- **The arms of a row** are those of 2.4, less the arms that a cut took whole (X from cut 3).
  2D-P is an arm of no row.
- `read_at_steps` is 4000 where an arm of the row has `not trained out` in `at_2000`, else
  2000. At 4000 the comparisons read the runs `{arm}_s{seed}_4000` of every arm of the row.
- Where an arm of the row has `not checked` (at 2000; or at 4000 where the row is read at
  4000), or no entry: `word` is `trained out: not checked`.
- Else, where the row is read at 4000 and an arm of the row has `not trained out` in
  `at_4000`: `word` is `not decided: not trained out`.
- Under one of these two words no key of the row holds a word of the reading: the guard's
  word stands in `word`, in `word_on_three_seeds`, in `word_on_five_seeds` where the row has
  five seeds (2.7; else `null`), and in `extra` in `wiring`, `depth` and
  `word_with_thresholds_from_eye_6006`. `seeds_3_and_4.called` is then false. The comparisons
  are given all the same.
- The largest vessel: a pass or a fail in K2 needs both forms (2.6).
- The rows: `rows` beside every comparison in L and U; S1 reads the capillary rows.

### 2.6 The word of each row

"counts" means `counts_at_plus_margin`, "stays" `stays_at_or_below_bound`, "within"
`within_bound_of_0` of the comparison named. The word is decided on one set of seeds (three or
five); `extra` has the keys named, in this order.

**S1.** pass: the four `R-rule.*` count. fail: for L or for U (the score s), `R-rule.s.all`
stays and `H-rule.s.all` counts. Else `not decided`. `extra`: `best_rule` (the four numbers ->
rule word, in the order L.all, L.capillary, U.all, U.capillary), `fails_in` (list of `L`, `U`),
`nothing_to_learn_in` (the scores s where `R-rule.s.all` stays and `H-rule.s.all` does not
count).

**S2.** For s in L, U: H is a ceiling in s where `H-rule.s.all` counts. pass: both `H-R.s.all`
stay and H is a ceiling in both. fail: `H-R.s.all` counts in a score where H is a ceiling. Else
`not decided` (SILENCES 9). `extra`: `word_of_the_score`: `{"L": w, "U": w}` with w
`not read: H is no ceiling` where H is no ceiling in s, else `counts`, `stays` or `not decided`
by `H-R.s.all`.

**S2x.** `word` is always `no pass and no fail`. `extra`: `counts_in` (the scores, of `L`, `U`,
where `R-X.s.all` counts), `within_in` (where it is within), `x_was_cut` (cut >= 3).

**S3.** pass: for L or for U, `R-Z.s.all` counts and `X-Z.s.all` counts, both in that one
score. fail: `R-Z.L.all` and `R-Z.U.all` both stay. With X cut (cut >= 3): no pass; fail as
before; else `not decided: X was cut` where `R-Z.L.all` or `R-Z.U.all` counts; else
`not decided`. Without a cut: else `not decided`. From cut 5: `not decided` (below). `extra`:
`pass_earned_in` (the scores in
which the pass holds; `[]` unless the word is pass), `shortcut` (`null` unless the word is
pass; `true` where `Z-X.e.L` and `Z-R.e.L` count and, if `U` is in `pass_earned_in`, `Z-X.e.U`
and `Z-R.e.U` count too; else `false`), `z_loss_not_told` (`true` where the word is not pass
and, in L or in U, `R-Z.s.all` counts and `X-Z.s.all` does not, X not cut), `x_was_cut`.

**S4.** pass: `R-N.L.all` or `R-N.U.all` counts. fail: both are within. Else `not decided`.
`extra`: `word_with_thresholds_from_eye_6006` (the same rule on the two comparisons `.eye6006`,
on the same seeds), `depends_on_where_the_threshold_was_set` (`true` where the word is pass or
fail and the word with the thresholds of eye 6006 is another), `tubes_teach_more` (`true` where
`counts_at_minus_margin` holds in `R-N.L.all` or `R-N.U.all`, whatever the word). From cut 6:
`not decided` (below).

**S4-K.** wiring: pass where `R-N.K2` and `R-N.K2.without_largest` both count; fail where both
stay; else `not decided`. depth: pass where `R-2D-V.K2` and `R-2D-V.K2.without_largest` both
count; fail where both have `counts_at_minus_margin`; else `not decided`. From cut 6 the
wiring half is `not decided` (below). `word` is `wiring: <w>; depth: <w>`. `extra`: `wiring`,
`depth` (the two words that `word` joins), `runs` (`{"artery",
"vein"}`: `runs.artery`, `runs.vein` of the run of R's seed 0 that the row reads),
`largest_run_share` (the same two of `largest_run_share.*`), `sign_against_2D-P_differs` (of
`K2`, `K2.without_largest`, those where the means of `R-2D-V.x` and `R-2D-P.x` are both numbers
and one is above 0 and the other below 0).

**S5.** A label counts where `R-2D-V.P.<label>` counts; K2 counts where `R-2D-V.K2` and
`R-2D-V.K2.without_largest` both count. pass: at least one of the four counts. fail: the three
`R-2D-V.P.*` stay and both forms of K2 stay (SILENCES 10). Else `not decided`. `extra`:
`passes_on` (of `P.lumen`, `P.large`, `P.capillary`, `K2`, in this order), `stays_on` (the
same four names; K2 where both forms stay), `sign_against_2D-P_differs` (of the five scores, as
in S4-K), `every_pixel_marked` (`{"P.lumen", "P.large", "P.capillary"}`: of the run of R's
seed 0), `runs`, `largest_run_share` (as in S4-K).

**After a cut of seeds 1 and 2.** From cut 5 the word of S3 is `not decided`. From cut 6 also
the word of S4, its `word_with_thresholds_from_eye_6006`, and the wiring half of S4-K; the
depth half reads R and 2D-V and is read as it is. This holds on three seeds and on five,
whatever runs stand: also where the arm was not trained out and the queue trained three seeds
of it with 4,000 steps. Those runs are given in the comparisons and earn no pass and no fail
(protocol, section 6). The other keys of `extra` follow their own sentences. `two_readings` of
such a row is `[]`, and it calls no seeds 3 and 4 (2.7). The guards of 2.5 come first: a word
of the guard stays (SILENCES 28).

### 2.7 Seeds 3 and 4, and five seeds

`seeds_3_and_4.called` is `true` where `word_on_three_seeds` is exactly `not decided` (S4-K: a
half is `not decided`), no arm of the row was cut, whole or in its seeds 1 and 2 (S3 from cut
5; S4 and S4-K from cut 6), and every arm has seeds 0, 1 and 2, and at
least one comparison marked "calls" in 2.4 (S4-K: of a half that is `not decided`) has
`not_decided` true and `sd` above half its margin m (exactly: `4*variance > m*m`). A row does
not call where `fail` is its word on seeds 0, 1 and 2 by another reading of a place of 2.8: by
one place read the other way, or by `within_ends` and `within_size` read the other way
together. By that reading the row was decided on three seeds, and a reading that was decided
on three seeds stands (addendum 1, A.15, point 3). `called` is then `false` and `word` is
`word_on_three_seeds`. S2: `H-R.s.all` calls only where H is a ceiling in s on seeds 0, 1 and
2. The word of a score without a ceiling is `not read: H is no ceiling`, which is not
`not decided`. S2x calls
none. `arms` is the arms of the row in the order of 2.4 where `called`, else `[]` (SILENCES 11).

A row has five seeds where `STEP_11_ENDED` stands and every arm of the row has the runs of
seeds 3 and 4 at `read_at_steps` in `scores_step_11.json`. Runs of seeds 3 and 4 at other
steps are not the row's, also where the same arm has them for another row (1.6; A26, point
17). Then `comparisons_on_five_seeds` is
given (a comparison with 2D-P stands in it as it stands in `comparisons`) and `word_on_five_seeds` is the
rule of 2.6 on five seeds; else both are `null`. `trained` is `true` where `called` and the row
has five seeds. **`word` is `word_on_five_seeds` where `called` and `trained`; else
`word_on_three_seeds`.** A word that was decided on three seeds stands whatever five seeds say.
S4-K: a half calls where its word on three seeds is `not decided` and a comparison of that
half marked "calls" has `not_decided` true and `sd` above half its margin. Where the row is
called and trained, the half that called takes its word from five seeds. A half that did not
call keeps its word of three seeds where its word on five seeds is the same; where the two
differ, its word is `not decided`. `word_on_three_seeds` and `word_on_five_seeds` show both
words. `word` joins the two halves so.
`extra` and `sentences` belong to the seeds of `word`.

### 2.8 `two_readings`

Four places where the texts can be read two ways and one reading gives `fail`, the other
`not decided`: the word is `not decided`, and the other word is given. `two_readings` lists, in
this order, each place where reading that one place the other way (all else as in this file)
changes `word`: `{"place": name, "word": the other word}`.

| place | the other reading | rows |
|---|---|---|
| `within_ends` | a d_i exactly at -b or +b is within | S4 |
| `within_size` | the size is \|mean + 2 sd\|, not \|mean\| + 2 sd | S4 |
| `S2_fail_without_ceiling` | `H-R.s.all` counts in a score where H is no ceiling: fail | S2 |
| `S5_fail_K2_first_form` | the fail of S5 reads K2 in its first form only | S5 |

Where neither `within_ends` nor `within_size` alone changes `word` and the two together do,
the list holds `{"place": "within_ends+within_size", "word": "fail"}`.

It is `[]` for every other row, and for a word of the guard "trained out". It is worked on
the seeds that give `word`.

### 2.9 The sentences

`sentences` holds the names that apply, in this order. The makings write no prose.

| name | applies where |
|---|---|
| `S1.rules_were_set_in_the_held_family` | S1, always |
| `S1.pass.a_signal_volume_may_be_written_if_S2_passes_and_the_checks_hold` | S1 pass |
| `S1.fail.no_more_than_a_rule_can_read_in_L` | S1 fail, `L` in `fails_in` |
| `S1.fail.no_more_than_a_rule_can_read_in_U` | S1 fail, `U` in `fails_in` |
| `S1.not_decided.has_not_failed` | S1 `not decided` |
| `S1.the_held_family_leaves_nothing_to_learn_in_L` | `L` in `nothing_to_learn_in` |
| `S1.the_held_family_leaves_nothing_to_learn_in_U` | `U` in `nothing_to_learn_in` |
| `S2.easier_to_pass_than_in_version_2` | S2, always |
| `S2.rules_were_set_in_the_held_family` | S2, always |
| `S2.pass.a_volume_with_random_physics_may_be_written` | S2 pass |
| `S2.fail.no_volume_with_one_fixed_physics` | S2 fail |
| `S2.not_decided.as_fail` | S2 `not decided` |
| `S2.not_read_H_is_no_ceiling_in_L` | `word_of_the_score.L` says so |
| `S2.not_read_H_is_no_ceiling_in_U` | `word_of_the_score.U` says so |
| `S2x.one_fixed_physics_does_not_carry.said_of_a_physics_with_L_0.43` | `counts_in` is not empty |
| `S2x.drawing_the_physics_at_random_bought_nothing` | `within_in` is `["L", "U"]` |
| `S2x.X_was_cut` | cut >= 3 |
| `S3.the_stack_as_built_is_not_written` | S3, always |
| `S3.pass.taught_on_the_stack_finds_lumen_worse.X_was_taught_a_hard_physics` | S3 pass |
| `S3.shortcut` | `shortcut` is `true` |
| `S3.shortcut.for_U_the_second_part_lies_outside_the_mask` | `shortcut` is `true` and `U` in `pass_earned_in` |
| `S3.fail.not_borne_out_in_a_family_whose_tails_do_not_fade` | S3 fail |
| `S3.not_decided.loss_of_Z_cannot_be_told_from_one_fixed_physics` | `z_loss_not_told` |
| `S3.not_decided.X_was_cut` | the word `not decided: X was cut` |
| `S3.X_less_Z_counts.X_was_taught_a_hard_physics` | `X-Z.L.all` or `X-Z.U.all` counts and the word is not pass |
| `S4.words_by_the_gate` | S4, always |
| `S4.against_short_random_tubes` | S4, always |
| `S4.arm_N_stays_in_stage_R` | S4, always |
| `S4.pass.the_eye_model_helps_to_find_lumen` | S4 pass |
| `S4.fail.the_eye_model_is_not_needed_to_find_lumen` | S4 fail |
| `S4.tubes_teach_more` | `tubes_teach_more` |
| `S4.depends_on_where_the_threshold_was_set` | that key is `true` |
| `S4-K.on_about_32_vessels_of_two_eyes` | S4-K, always |
| `S4-K.the_references_see_4.5_times_the_A-scans` | S4-K, always |
| `S4-K.wiring.words_by_the_gate` | S4-K, always |
| `S4-K.wiring.pass.a_cue_for_artery_and_vein` | wiring pass |
| `S4-K.wiring.fail.no_cue_beyond_calibre_and_depth` | wiring fail |
| `S4-K.depth.pass.depth_helps` | depth pass |
| `S4-K.depth.fail.depth_hurts` | depth fail |
| `S4-K.a_half_that_did_not_call_reads_otherwise_on_five_seeds` | S4-K, `called` and `trained`, and a half that did not call has another word on five seeds than on three |
| `S4-K.2D-P_was_tested_in_the_physics_it_was_taught_in` | `sign_against_2D-P_differs` is not empty |
| `S5.the_references_see_4.5_times_the_A-scans` | S5, always |
| `S5.on_about_32_vessels_of_two_eyes` | S5, always |
| `S5.pass.a_projection_can_show_what_a_volume_adds` | S5 pass |
| `S5.fail.projections_cannot_show_what_a_volume_adds` | S5 fail |
| `S5.not_decided.R1_is_read_as_it_falls` | S5 `not decided` |
| `S5.2D-P_was_tested_in_the_physics_it_was_taught_in` | `sign_against_2D-P_differs` is not empty |
| `U.what_it_is_made_of_and_the_share_of_each_band` | S1, S2, S2x, S3 and S4, always |
| `2D-P_is_not_trained_out` | S4-K and S5, where the word of 2D-P at the steps its runs are read at (`at_2000`; `at_4000` where its runs of 4,000 steps are read) is another than `trained out`, or it has no entry there |
| `rows_disagree_in_sign` | a comparison of the row, in L or U, has that key `true` |
| `seeds_1_and_2_of_Z_were_cut` | S3, cut >= 5 |
| `seeds_1_and_2_of_N_were_cut` | S4 and S4-K, cut >= 6 |
| `read_at_4000_steps` | `read_at_steps` is 4000 |
| `seeds_3_and_4_are_called` | `called` and not `trained` |
| `decided_on_five_seeds` | `called` and `trained` |

A sentence of a pass, a fail or a `not decided` applies by `word`. The words
`trained out: not checked` and `not decided: not trained out` carry only the sentences marked
"always", `2D-P_is_not_trained_out` and the last six.

### 2.10 The words

| row | `word` is one of |
|---|---|
| S1, S2, S4, S5 | `pass`, `fail`, `not decided`, `not decided: not trained out`, `trained out: not checked` |
| S2x | `no pass and no fail`, `not decided: not trained out`, `trained out: not checked` |
| S3 | the five of S1, and `not decided: X was cut` |
| S4-K | `wiring: <w>; depth: <w>` with w `pass`, `fail` or `not decided`; `not decided: not trained out`; `trained out: not checked` |

### 2.11 A row that cannot be read

A row that cannot be read at all has exactly two keys: `word`, which is `null`, and
`not_read_because`, which is one of three sentences, to the letter. The first that applies, in
this order:

| `not_read_because` | rows | where |
|---|---|---|
| `scores.json does not stand or holds no runs` | every row | `scores.json` is not there, or cannot be read as a JSON object, or has nothing under `runs` |
| `test_eyes_begun.json does not stand or its cut is no number from 0 to 6` | every row | `test_eyes_begun.json` is not there, or cannot be read as a JSON object, or its `cut` is not one of the whole numbers 0 to 6, written as a whole number: a JSON number without a point and without an exponent. A cut written `2.0`, a truth value or a text is no number of cuts (A26, point 19 (c)) |
| `a record has a form that the harness does not write` | the rows that read it | something else that the row reads does not have the form of part 1, and no rule of this file says what follows: `rules/rules.json` is not there, or names no best rule for a number that the row reads (S1 reads the four numbers, S2 `L.all` and `U.all`; an empty text names none, A26, point 21 (b), and neither does a word that is none of the seven words `rule1` to `rule7`, such as `prior` or `rule8`: 1.3; A26, point 24 (a)), or names one for which `scores.json` has no entry `{best}_{number}` under `rules` -> `main` or no number `{number}` in that entry (A26, point 19 (a); no number is also an infinite value, a value that is not a number, a truth value, a text, and an entry that is no object: point 22 (b)); or the reading of the row ends in an error, also where the helper, once loaded, fails in a call (A26, point 22 (c)) |

The other rows are given. The text of an error is printed, never written into the row. A row
that cannot be read and would stand under a word of the guard "trained out" (2.5) as well
cannot be read: it has the two keys and no word of the guard (A26, point 20 (b)). A file
that is missing where a rule of this file says what follows, follows that rule: without
`trained_out.json` no arm has an entry and every row is `trained out: not checked` (2.5); a
run that is missing is 2.2; without `STEP_11_ENDED` or `scores_step_11.json` no row has five
seeds (1.6, 2.7).
