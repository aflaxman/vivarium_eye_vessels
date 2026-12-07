# The 3D harness of experiment 3D-1

Scratch code for stage S of experiment 3D-1: the cache of scans, the tube fields of arm N, the
networks and their training, the rules without learning, the scores (twice), a self-test, the
gate and the queue. It is built from the protocol (`../protocol/protocol.md`, version 2, sections
3 to 6 and 12) and holds what its addendum 1 asks of a harness (`../protocol/addendum_1.md`, E.1,
E.3 and E.4; `DEPARTURES.md`, "Second pass: addendum 1", has it line by line with the test of
each) and what its addendum 2 rules otherwise than was first built (`../protocol/addendum_2.md`,
section 9; `DEPARTURES.md`, part O, and section 8 below). **No training queue was started and no
cache of volumes for training was made**:
`../protocol/READY_FOR_THE_CACHE.md` did not exist, so everything was built and tested on
fourteen volumes of the eyes 6001 to 6006 and of two tube fields (`cache_few/`). The harness as
it stood before the second pass lies in `../harness_before_addendum_1/`.

Limits that hold for every number here. The eyes are the eight prototype networks 6001 to 6008
(`octa/round3/combined/networks`, read through `scene.legacy_network`). They are not the package's
networks, and their flow is not solved. The preset `angiovue_3mm` is under a non-commercial notice
of its own: numbers made with it may be reported; no picture, array or label rendered with it goes
into anything for the owner or the public. Nothing real is read: the guard of `places.py` refuses
every place of real data and of the 2D experiments' records to every process of the harness.
The fourteen volumes of `cache_few/` are in the forms of addendum 1, made by the volume maker as
it stands (every volume carries the maker's digest). The five volumes of version 2's forms that
the harness was first built on lie in `cache_few_version_2/`; nothing reads them.

## 1. Files

| file | what it is |
|---|---|
| `places.py` | paths; the numbers of the protocol that the harness reads (eyes, arms, the 222 volumes); the guard on what a process may open |
| `make_cache.py` | the scans, truth files, pictures and tube fields that the queue reads, made once, with `index.csv` and `digests.json`. Instrument's Python |
| `tube_fields.py` | the tube fields of arm N: the table of pieces, a field as a network in the form the eyes have. Instrument's Python |
| `data.py` | the loader of the cache; hands a test eye to the scoring code only |
| `nets.py` | the 3D U-Net (88,869 parameters) and the 2D harness's U-Net with four outputs (118,356) |
| `train.py` | one training: windows, changes of the values, the loss, the record |
| `evaluate.py` | `threshold`: the five thresholds of a run and its answers on the threshold field; `test`: the test eyes, once, with the sealed scores |
| `rules.py` | the seven rules, their search on eye 6006, the prior by sample, the commoner kind |
| `rules_against_the_scorers.py` | a job of the queue before the test eyes: the numbers by which the search chose the rules, held against both scorers on the held scans of eye 6006 (amendment A21, point 1; section 9). It makes the marks again, scores them by `scores.py` and, in a process of its own, by `scores_second.py`, prints names and sizes of what differs and no score, and writes `runs/rules_against_the_scorers.json` |
| `scores.py` | L, U with their rows and bands, K3, K2, Kv, P, the rate e, and what stands beside |
| `scores_second.py` | every score that a test reads, again, by code that shares nothing with `scores.py` |
| `selftest.py` | six planted answers on two planted fields, whose scores are known by construction |
| `gate.py` | what must hold before the queue |
| `planted_by_the_gate.py` | the gate's own planted cases for K2 without the largest vessel, the rate e and the score without a threshold, with numbers worked by hand (addendum 2, 8.8) |
| `tube_lengths.py` | for every tube field of the cache the number of its tubes and the share of them at 30 um, printed by the gate for the report (addendum 2, 1.1). Instrument's Python |
| `printed_by_the_maker.py` | what the gate prints from the volume maker beside its checks, with no rule reading it: for each field the voxels with a noise-free cell signal of half of free flow or more and how many of them are class voxels (protocol, 2.7); C1 to C4 for every formed scan of the training eyes and every scan of a tube field in the cache, with the least room of each bound and every scan outside one (printed and not asked: amendment A20, point 4); the numbers that the 222 scans draw (on a cache of a few volumes without the rows of the test eyes). It opens no file of a test eye. Instrument's Python |
| `run_queue.py`, `start_queue.sh` | the queue: one job at a time, resumable, a log line a job; `--dry-run` prints every job with its steps, its volumes and its minutes. It has no option that cuts. It starts only where the files of the cache have the bytes that the cache's list names. It reads no test eye without `reading.sha256` and the files that it names, nor while the two scorers disagree on the threshold fields, nor while the numbers of the search of the rules were not held against both scorers or differ from them. `--step-11` is step 11 of the protocol: seeds 3 and 4, and the second freeze |
| `progress.py` | counts and times of the queue; no score |
| `freeze.py` | the digests of every file of the runs and the two scorers held against each other; the queue has ended only where the two agree, the reading is fixed with every file that it names, and the files of the cache have the bytes that the cache's list names. `--threshold-fields`: the two scorers on the answers of the threshold fields, a job of the queue before the test eyes. `--step-11`: the second freeze |
| `print_scores.py` | the scores, once the queue has ended and the reading is fixed. It holds every file that `reading.sha256` names against its SHA-256, then runs both makings of the reading itself, holds the two against each other blind, and only then prints (section 9). It takes no result file by hand |
| `reading.sha256` | not there. It names every file of both makings of the reading of the scores and of their made-up records with its SHA-256, and says which file is run as the first making and which as the second; written with the time before the first job on the test eyes starts (addendum 2, section 4; amendment A22, point 2; the form is in section 9). The harness does not write it |
| `budget.txt` | not there. A number of hours that only the coordinator writes, before the queue first starts; without it nothing is cut, and a file that appears, changes or goes after the first start is refused: the queue stops before the next job until the file is as it was |
| `time_step.py` | one real training step and one evaluation timed; writes `timing.json` and `queue_plan.json` |
| `test_*.py`, `conftest.py`, `run_torch_tests.py` | the tests |
| `made_up.py` | made-up makings of the reading, records and a cache for the tests; it reads no score and no file of an eye |
| `DEPARTURES.md` | where the build is not the protocol's text; the trial of 03:58 UTC; addendum 1 |
| `runs_trial/`, `rules_trial.log`, `kept_for_the_record/` | outputs and inputs of the trial of 03:58 UTC on a scan of test eye 6007; kept, opened by nobody (amendment A14) |
| `cache_few/`, `cache_few_version_2/` | a few volumes for building: in addendum 1's forms; and those of version 2's forms, read by nothing |

## 2. How to run

Two Pythons. `PY` holds PyTorch: `../../../octa/eval/venv/bin/python`. `IPY` runs the instrument:
`PYTHONPATH=../src_octa/src /opt/vev/bin/python`. All from this folder, with `-B`.

    PY -B selftest.py                                  # the planted volumes, two scorers
    IPY -B -m pytest -p no:cacheprovider .             # tests that need no PyTorch
    PY -B run_torch_tests.py                           # tests of networks and training
    IPY -B make_cache.py --few 6001/random/0 ...       # a few scans into cache_few/
    PY -B gate.py --few                                # the gate on cache_few/; opens no queue
    PY -B time_step.py                                 # timing.json and queue_plan.json

Once the maker's table names every addendum in force and `READY_FOR_THE_CACHE.md` stands, in
this order (naming an addendum changes the maker's digest, which every volume carries):

    IPY -B make_cache.py                               # the 222 volumes into cache/
    PY -B gate.py                                      # the gate; writes ../gate/gate.json
    PY -B run_queue.py --dry-run                       # every job, its steps, volumes, minutes
    ./start_queue.sh                                   # the queue, in the background
    PY -B progress.py                                  # where it stands; no score
    PY -B print_scores.py                              # only after the queue has ended
    PY -B run_queue.py --step-11 S1 S3                 # seeds 3 and 4, where the reading calls

`rules_against_the_scorers.py` is a job of the queue and is not started by hand in the
queue's own folder. It reads eye 6006 only, so it can be tried elsewhere: with
`EXP3D_RUNS` set to a folder that holds a record of the search (`rules.py search`) and
`EXP3D_CACHE` to a cache, `PY -B rules_against_the_scorers.py` holds that record
(`../followup/a21/trial_rules_against_the_scorers.py` does so on `cache_few/`).

`run_queue.py --list` prints the jobs in order and starts nothing. A file `runs/STOP` ends the
queue after the running job. A number of hours in `budget.txt`, written by the coordinator
before the queue first starts, lets the queue cut by the order of the protocol when the rest
does not fit into what is left of those hours since its first start (addendum 1, A.15);
without the file nothing is cut, and once the first job on the test eyes has started the cuts
stay as they are. Nobody cuts by hand: the queue has no option for it. At its first start it
writes `runs/queue_start.json` (whether the budget file stood, and its number); a budget that
appears, changes or goes afterwards is refused, and the queue stops before the next job and
says why (amendment A19, point 5). A queue that cannot end in one go is stopped after a job
(`runs/STOP`) and started again.

The whole cache is made only where `../protocol/READY_FOR_THE_CACHE.md` stands and names, each
by the SHA-256 of its text, the protocol and exactly the addenda that have a digest file beside
the protocol and that the maker's table names; the file may hold the digests of the maker as it
stands, and no other digest (`places.ready_refusal`; amendments A12, point 3, and A20, point
1). The gate and the start of the queue ask the same.

The queue starts only where the protocol, the addenda in force, the volume maker and the cache
are those that `../gate/gate.json` names. Before every job it stops when the experiment's folder
holds more than 950 MB or the disk has less than 8.1 GB free (`places.py` holds both bounds;
amendment A15); the cache maker asks for 8.3 GB before it writes. The queue has ended when
`freeze.py` has written `runs/QUEUE_ENDED`, which it does only where the two scorers agree to
1e-6 in every score that a test reads and the second scorer made "the scan could show" itself.
Where they do not, it writes `runs/SCORERS_DISAGREE.json` (run, volume, name of the score, size
of the difference) and no score is printed by anything.

## 3. The cache

`cache/` (the queue's) or `cache_few/` (for building): `volumes/{family}/field{e}_q{q}.npz` (the
file of the protocol's 12.5: `volume` as bytes, `tail_bits`, `physics`), `pictures/field{e}_q{q}.npy`
(the instrument's picture of the slab `all`, for 2D-P), `truth/field{e}.npz` (the 13 arrays of
12.4, `lumen` as half floats), `tubes/` (`table.csv.gz`, `groups.json`, the four files of each tube
field), `index.csv` (one row a volume with its SHA-256, its drawn numbers, among them c, r and
p of addendum 1, and the digest of the maker that made it) and `digests.json` (the SHA-256 of
every file, and the maker's digest: of `volumes.py`, of `families.json` and of the two together).
A file that the index holds with its digest and with the digest of the maker as it stands is not
made again. The gate holds the cache against the maker as it stands: by these digests, by the
`physics` inside every volume that is not of a test eye, and by making the scans of eye 6006
anew and holding the bytes of the cached volumes against them.

`cache_few/` weighs 46 MB: fourteen volumes of 1.0 to 1.4 MB (eye 6001 random scans 0 and 1 and
the scan 1 without tails; eye 6006 random, held, as built and fixed scan 0 and the scan 1
without tails; eyes 6002 to 6005 one scan each; tube fields 7001 and 7006 random scan 0), eight
truth files of 1.3 to 1.5 MB, eight pictures, two tube fields (6.5 MB each) and the table
(5.5 MB). Made at 06:12 to 06:16 UTC on 5 December 2026 (`make_cache_few_addendum_1.log`).
The fourteen volumes were made again at 09:31 to 09:32 UTC by the maker whose table names
addendum 2 (`../followup/hold2/logs/make_cache_few_addendum_2.log`): their arrays are the
same to the byte, and `physics` names the maker's new digest and both addenda. The truth
files, the pictures and the tube fields are those of 06:12 UTC.

## 4. What a process may open

`places.guard(role)` holds a process to its role from then on and notes every file it opens. Of
`octa/` only the prototype networks, the environment with PyTorch and `eval/code/models.py` are
open. A file of a test eye is refused to every training, threshold and search (role `train`);
the scoring code (`evaluate.py test`, `rules.py test`, role `score`) is the one reader, and only
as a job that the queue itself started (it carries the queue's mark; a command run by hand and a
job of a trial queue are refused: amendment A14). The cache maker and the gate's digests touch
the files. The gate lists every file that a trial training, the thresholds and the scoring code
opened (`../gate/gate_few.json`, step 5b). The job that holds the numbers of the rules against
the two scorers (`rules_against_the_scorers.py`) runs in the role `train`, and so does the
process of the second scorer that it starts: both are refused every file of a test eye. The
start of the queue looks for the files of the test eyes in the cache by their names and does
not open them; the freeze takes their digests (section 9).

## 5. The self-test and the tests

`selftest.py`: a field of 16 x 40 x 40 voxels with two wide vessels of two samples, two small
ones, a vein and a capillary under an artery, a capillary alone, four class voxels that the scan
could not show and a tail label. Five answers: perfect (every score 1), shifted by one sample,
empty, the class with four false marks placed to meet each line of the rule of the rows, and a
field without wide vessels (absent classes give "nan"). Every expected number is a fraction of
counts that a comment derives; both scorers must give it to 1e-6. Since addendum 2 a sixth
answer stands on a second planted field, made for the rate e of S3 (section 8): nine samples
are read, one with 499 voxels of the first part is left out, and marks on the rim of a
capillary count in neither part.

Tests: `test_scores.py` (the rules of 3.4 to 3.6 a third time as plain loops; random fields scored
twice; the old share beside the rate e), `test_rules.py` (the counts of the search against the
marks of a choice, for every rule), `test_harness.py` (the 222 volumes, the guard, the queue's
order, cuts and budget, "trained out", the list of test-eye reads; and, since the second pass,
the bounds on the disk, the walk over the folder, the start of the queue against what the gate
saw, the gate's verdict on C1 to C4 with C3 by its second half, the cached volumes against the
scans that are checked and against the maker's digest, the count for the word "anatomy", what
the gate prints, the dry run, the mark of a job of the queue), `test_freeze.py` (the queue is
called ended only where the two scorers agree; the freeze holds R0 as R), `test_tubes.py`, and
`test_torch.py` (parameters, loss, windows, thresholds, three steps with thresholds and both
scorers on the truth of eye 6006; and arm R0 on made volumes without tails, the kind loss on a
made-up truth, the thresholds of the 2D references on eye 6006).

Run at 04:32 to 04:40 UTC on 5 December 2026, after the last change of the code: the self-test
passes; 63 tests pass under pytest; 9 tests pass under `run_torch_tests.py`; `gate.py --few`
passes every step.

Since 04:58 UTC the gate has a step 1b (the maker's table names every addendum in force) and
`start_queue.sh` asks the gate before it makes or starts anything (`DEPARTURES.md`, part 0c).
64 tests pass under pytest; `gate.py --few` does not pass step 1b until the volume maker holds
addendum 1.

After the reader of the code (5 December 2026, from 07:45 UTC; `DEPARTURES.md`, part N):
`test_answers_to_the_reader.py` (20 tests) holds what was mended: no cut by hand and no late
budget; the coordinator's file against the protocol, the addenda in force and the maker's
table; a formed family whose check reads no pair of samples; the tests with PyTorch as step 2b
of the gate; the reads of a test eye that the record of processes cannot hold; and what the
gate prints from the maker (`printed_by_the_maker.py`: the count of 2.7, the checks of the
training scans with their least room, the drawn numbers). The gate has 15 steps since. What
was run after these changes stands at the end of `DEPARTURES.md`, part N.

Second pass, 5 December 2026: 84 tests pass under pytest (06:46 UTC) and 12 under
`run_torch_tests.py` (06:24 to 06:27 UTC), on `cache_few/` in addendum 1's forms; the self-test
passes; `gate.py --few`, run at 06:41 to 06:46 UTC, passes its 14 steps
(`../gate/gate_few.json`): among them step 1b on the maker's digest; step 8 on the scans 0 and 1
of eye 6006, with as built failing C3 by its second half and the cached volumes of eye 6006
having the bytes of the scans made; and step 8b on the one held scan with r = 0 that the few
volumes hold (eye 6004, scan 0). The first gate's file of 05:05 UTC is kept as
`../gate/reader/gate_few_of_the_first_gate_0505.json`.

## 6. Times (the protocol's blank 7)

`time_step.py`, arm R and arm 2D-V, seed 0, generator `[arm, 0]`, windows of eye 6001 (random,
scans 0 and 1), two threads, nice 15, on a machine that three other runs shared. Median of 30
steps, with the least and the greatest, and the processor seconds of the process beside.

| when (UTC) | load | one 3D step, s | processor s | one 2D step, s | processor s | one volume: forward, marks, scores, s |
|---|---|---|---|---|---|---|
| 04:03 | 5.9 | 1.67 (1.24 to 3.25) | 1.11 | 0.46 (0.21 to 0.83) | 0.33 | 6.5 (forward 5.9) |
| 04:30 | 6.6 | 1.94 (1.25 to 2.81) | 1.33 | 0.48 (0.18 to 0.93) | 0.32 | 5.9 (forward 5.1) |
| 06:34 | 5.4 | 0.37 (0.24 to 3.78) | 0.66 | 0.060 (0.055 to 0.089) | 0.12 | 2.3 (forward 1.8) |

The row of 06:34 UTC is on `cache_few/` in addendum 1's forms; the load average says little of
what a step costs (the other runs of that hour used the disk more than the processors).

Beside them, from trial trainings through `train.py` itself: 0.33 s a 3D step at a load of 4.3
(20 steps, 03:49 UTC, arm R; the protocol's own probe on random numbers had 0.28 to 0.36 s) and
0.08 s a 2D step (20 steps, 03:51 UTC; both as printed by those trials, whose records are not
opened again); 1.47 and 1.86 s a 3D step and 0.52 and 0.61 s a 2D step in
the gate's trials of 100 steps (04:11 and 04:25 UTC, load 5 to 7). The loader takes 0.012 s of a
3D step. So a step costs between 0.33 s and 1.9 s by the clock, by what else runs; the
processor seconds grow with the load too and are no lower bound.

The volume evaluated is the held scan 0 of eye 6006 through a network that is not trained; its
file of answers weighs 449 KB (205 KB for a network of 20 steps). The rules on the same scan
(04:30 UTC): the search of all seven, 3,562 choices, 12.5 s; the marks and scores of the 28
choices on one volume 21.3 s. The cache (`make_cache_few.log`, 03:43 and 04:10 UTC): the truth
of a field 23 to 29 s, a scan 3 to 8 s, a tube field with its table 21 s.

`queue_plan.json` has the jobs in order with the minutes of each at the times of 06:34 UTC.
`run_queue.py --dry-run` prints the queue job by job from the same timing: 85 jobs when every
arm is trained out, 60,000 steps of the 3D network and 20,000 of the 2D one, 7.2 hours at the
seconds a step of 06:34 UTC, 31.1 hours at those of 04:03 UTC and 35.8 hours at those of 04:30
UTC (`../followup/work/harness_pass/queue_dry_run.txt`). An arm that is not trained out, and
seeds 3 and 4, are not in these hours.

## 7. What is not here

The whole cache; the whole gate; any training to an end; the reading of the scores (S1 to S5) and
its report; seeds 3 and 4; stage R. `DEPARTURES.md` has the full list and what was not checked.

Step 11 of the protocol's queue (seeds 3 and 4) is a command of the queue since addendum 2:
`run_queue.py --step-11` with the readings that call for them (section 8). Nobody sets the
queue's mark by hand. The two makings of the reading and their made-up records are not here:
they are written while steps 1 to 8 of the queue run, and `reading.sha256` with them.

## 8. Addendum 2

Written from 09:35 UTC on 5 December 2026. Addendum 2 (`../protocol/addendum_2.md`, fixed at
08:56 UTC) is in force from the time its digest file stands; the gate's file, the freeze and
every record name both addenda. `DEPARTURES.md`, part O, has every change with its test, the
readings taken and the sentences of addendum 2 that confirm what was built. What holds now:

- **K2 without the largest vessel** is the pixels of the first form, less every pixel whose
  A-scan holds a voxel of the largest artery run or of the largest vein run. No pixel is
  added. Both scorers.
- **The score without a threshold** counts equal answers as one step. The harness's scorer
  alone gives it.
- **The rate e of S3** is counted sample by sample over the voxels with no class voxel within
  2 voxels: the voxels with the tail label against those without, over the samples with 500
  voxels or more of each, weighted by the voxels with the label; for the U marks the voxels
  with the label are counted inside the mask of 3.4. `e.L` and `e.U` are this rate, by both
  scorers. Beside it, read by no rule: `e_pooled` and `e_as_addendum_1`.
- **A 2D reference is taught its projected labels at every pixel**: the answers "large" and
  "capillary" each against its 2D label, cross-entropy plus soft Dice, each with the weight
  0.5. A 3D arm is taught as before.
- **The two scorers** disagree also where the second scorer has a number that the harness has
  not. They are held against each other on the answers of the threshold fields by two jobs of
  the queue before the first job on the test eyes, and the queue stops there (exit code 5)
  while they disagree. The harness gives the runs of K beside a 2D answer.
- **The reading is fixed before the test eyes are read.** The queue starts no job on the test
  eyes without `reading.sha256`. The digest of that file is written down when the first such
  job starts, the freeze takes it, and a file that is another one later stops the queue, the
  freeze and the command that prints. `print_scores.py` first prints only whether the two
  makings agree, row by row, with the names of what differs; scores and words follow in the
  same step where all rows agree, and otherwise only with `--holds 1|2 --decision FILE`, the
  coordinator's written decision. Since amendment A22 the file names its files and the
  command runs the makings itself (section 9).
- **Step 11** is `run_queue.py --step-11 READING ...`, started by the coordinator once
  `QUEUE_ENDED` stands: seeds 3 and 4 of every arm of the readings named, their thresholds, the
  two scorers on their threshold fields, the test eyes once for each new run, the second
  scorer and the second freeze (`freeze_step_11.json`, `scores_step_11.json`, `STEP_11_ENDED`).
  The first freeze is not touched, and the second names it by its digest. A run of step 11
  has the steps at which the reading that called it is read: 4,000 where an arm of that
  reading itself is not trained out at 2,000 steps, else 2,000. An arm that two readings
  named read at different steps gets its seeds 3 and 4 at both, each run once. So a row
  whose own arms were all trained out gets its seeds 3 and 4 at 2,000 steps, also where
  one of its arms was trained again for another row (`DEPARTURES.md`, point 80, which
  replaces the first sentence of point 66; `test_step_11_at_the_steps_of_the_row.py`). The
  readings that call seeds 3 and 4 are named in one call: a later call for further
  readings stops before the test eyes where it brings a new run (point 80).
- **The gate** has 16 steps: step 2c holds both scorers against the gate's own planted cases
  for the three scores, and step 7 prints for every tube field the number of its tubes and
  the share of them at 30 um.

The dry run of the queue lists 87 jobs since (the 85 of section 6 and the two that hold the
scorers against each other on the threshold fields): 7.3 hours at the seconds a step of 06:34
UTC, 31.2 and 35.8 hours at those of 04:03 and 04:30 UTC. `queue_plan.json` is the file of
06:35 UTC with 85 jobs; `time_step.py` was not run again.

Tests: `test_addendum_2.py` (22 tests on made-up records and planted fields), and new cases in
`test_freeze.py`, `test_scores.py` and `test_torch.py` (three: the loss of a reference worked by
hand, its targets, and "twice the same" for arm 2D-V). The numbers of the self-test were
worked again by hand before the code was run.

## 9. Amendments A21 to A23

Written from 10:49 UTC on 5 December 2026. Three amendments of the coordinator
(`../COORDINATOR.md`, A21 to A23) ask four things of the harness. `DEPARTURES.md`, part O,
points 68 to 79, has each with its test and the readings taken. `rules.py`, `scores.py`,
`scores_second.py` and `evaluate.py` are not changed.

**The search of the rules against both scorers (A21, point 1).** The search of the rules
saves no marks on eye 6006 and chooses by counts of its own. One job more stands before
the first job on the test eyes, after the two that hold the scorers against each other on
the threshold fields: `rules_against_the_scorers.py`. For every rule of the record of the
rules, for each of its four numbers and for every scan of the search it makes the marks of
the chosen numbers again (`rules.marks`), scores them by the harness's scorer and, in a
process of its own with the instrument's Python, by the second scorer, which makes "the
scan could show" itself. It holds three things against each other to 1e-6: the number that
the search wrote against the first scorer, as the mean over the scans in which a score that
is no number counts as 0; the counts of the search made again against the first scorer,
scan by scan; and the first scorer against the second, scan by scan. It prints counts, the
largest difference, and for each difference the rule, the scan, the name of the number and
the size; never a score. Its file is `runs/rules_against_the_scorers.json`. The queue
starts no job on the test eyes while that file is missing, says that they differ or is of
another record of the rules than the one that stands; it stops with exit code 5 and a
sentence that names amendment A21 and addendum 2, section 2. The job's two processes are
held to the role that is refused every file of a test eye. The marks go with the job's
folder at its end.

**The file that fixes the reading, and how a making is called (A22, point 2; A23, point
2). For the two makers of the reading.** `harness/reading.sha256` is plain text. A line
that begins with `#` is a comment (the time of writing goes there). Every other line is one
of these:

    <SHA-256>  <path>          one file: 64 hexadecimal digits, two spaces, its path
    making 1: <path>           the file that is run as the first making
    making 2: <path>           the file that is run as the second making

A path is one below `three_d/exp1`, written from that folder (`reading/one/reading.py`),
as `sha256sum` prints it when it is run there. The file names every file of both makings
and of the made-up records, each once. The two files that are run are named among them,
they are two files with two digests, and at least one file more is named. A making is run
as

    /opt/vev/bin/python -B <its file> --runs <the runs directory> --out <a file>

in a process of its own, started in the folder of its file, at nice 15 with two threads,
with an hour of time (`print_scores.py --time-limit SECONDS` gives another). It reads what
the queue left in the runs directory (the freeze gathers the scores of the runs and of the
rules in `scores.json`, and those of step 11 in `scores_step_11.json`) and writes into
`--out` one JSON object with one entry a row of the reading; every entry is an
object with the key `word`, and beside it whatever the making gives for the row (numbers,
lists, truth values, words). What it prints goes into a log and is shown to nobody. The two
objects are held against each other name by name: words and truth values must be the same,
numbers the same to 1e-9, and two numbers that are both no number are the same. So the two
makers agree on the names of the rows and of the entries before the file is written.

`places.reading_names` is the one function that reads the form. `places.reading_refusal`
asks the form and that every named file stands with its SHA-256; the queue asks it before
every job on the test eyes, the freeze when it takes the digest of the file, and
`print_scores.py` before anything else. That command refuses before it runs a making:
without `QUEUE_ENDED`, where the freeze does not say that the scorers agree, where a named
file has another digest or is missing, and where `reading.sha256` is not the file whose
digest the freeze took. Then it runs both makings, puts what they wrote into
`runs/makings/`, prints for each row whether the two agree with the names of what differs,
and only where all rows agree, or with `--holds` and `--decision`, the scores and the words.
A making that ends with an error, runs out of its time or writes no such object is named,
and no score is printed. `--makings` is refused with a sentence.

**The bytes of the cache are held again (A22, point 3).** `places.cache_held` takes the
SHA-256 of every file that the cache's own list (`digests.json`) names and looks for every
file of the cache in that list. A file with another digest, a missing file and a file that
the list does not name are refused by name; the list itself, the index and the counts of a
tube field (`tubes/field{n}_counts.json`) are the three that the list need not name. The
start of the queue asks it after everything else that it holds against the gate's file.
There the files of the test eyes are looked for by their names and not opened: by addendum
2, section 7, a file of a test eye is opened by the cache maker, by the gate and the freeze
for digests, and by the jobs on the test eyes, and the start of the queue is none of
these. The freeze holds every file, those of the test eyes among them, and holds the list
against the one that stood when the queue first started (`runs/queue_start.json`); where
either fails the queue has not ended.

The dry run of the queue lists 88 jobs since (the 87 of section 8 and the job of A21).
`run_queue.py --list` shows the jobs after the word "trained out" once that word is
written, the new job among them.

Tests: `test_amendments_a21_to_a23.py` (20 tests on planted volumes, made-up records,
made-up makings and a made-up cache; one of them runs the whole job, with the second
scorer in its own process, on the held scan 0 of eye 6006 in `cache_few/`), and the tests
of `test_addendum_2.py`, `test_freeze.py` and `test_harness.py` that spoke of the old form
of `reading.sha256`, of result files given by hand or of the number of jobs.
