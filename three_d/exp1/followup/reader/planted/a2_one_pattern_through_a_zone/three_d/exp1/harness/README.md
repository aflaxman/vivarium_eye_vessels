# The 3D harness of experiment 3D-1

Scratch code for stage S of experiment 3D-1: the cache of scans, the tube fields of arm N, the
networks and their training, the rules without learning, the scores (twice), a self-test, the
gate and the queue. It is built from the protocol (`../protocol/protocol.md`, version 2, sections
3 to 6 and 12) and holds what its addendum 1 asks of a harness (`../protocol/addendum_1.md`, E.1,
E.3 and E.4; `DEPARTURES.md`, "Second pass: addendum 1", has it line by line with the test of
each). **No training queue was started and no cache of volumes for training was made**:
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
| `scores.py` | L, U with their rows and bands, K3, K2, Kv, P, the rate e, and what stands beside |
| `scores_second.py` | every score that a test reads, again, by code that shares nothing with `scores.py` |
| `selftest.py` | five planted volumes whose scores are known by construction |
| `gate.py` | what must hold before the queue |
| `run_queue.py`, `start_queue.sh` | the queue: one job at a time, resumable, a log line a job; `--dry-run` prints every job with its steps, its volumes and its minutes |
| `progress.py` | counts and times of the queue; no score |
| `freeze.py`, `print_scores.py` | the digests of every file of the runs and the two scorers held against each other; the queue has ended only where the two agree; the scores, once the queue has ended |
| `budget.txt` | not there. A number of hours that only the coordinator writes, before the start; without it nothing is cut |
| `time_step.py` | one real training step and one evaluation timed; writes `timing.json` and `queue_plan.json` |
| `test_*.py`, `conftest.py`, `run_torch_tests.py` | the tests |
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

`run_queue.py --list` prints the jobs in order and starts nothing. A file `runs/STOP` ends the
queue after the running job. A number of hours in `budget.txt`, written by the coordinator
before the start, lets the queue cut by the order of the protocol when the rest does not fit
(addendum 1, A.15); without the file nothing is cut, and once the first job on the test eyes has
started the cuts stay as they are.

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

## 4. What a process may open

`places.guard(role)` holds a process to its role from then on and notes every file it opens. Of
`octa/` only the prototype networks, the environment with PyTorch and `eval/code/models.py` are
open. A file of a test eye is refused to every training, threshold and search (role `train`);
the scoring code (`evaluate.py test`, `rules.py test`, role `score`) is the one reader, and only
as a job that the queue itself started (it carries the queue's mark; a command run by hand and a
job of a trial queue are refused: amendment A14). The cache maker and the gate's digests touch
the files. The gate lists every file that a trial training, the thresholds and the scoring code
opened (`../gate/gate_few.json`, step 5b).

## 5. The self-test and the tests

`selftest.py`: a field of 16 x 40 x 40 voxels with two wide vessels of two samples, two small
ones, a vein and a capillary under an artery, a capillary alone, four class voxels that the scan
could not show and a tail label. Five answers: perfect (every score 1), shifted by one sample,
empty, the class with four false marks placed to meet each line of the rule of the rows, and a
field without wide vessels (absent classes give "nan"). Every expected number is a fraction of
counts that a comment derives; both scorers must give it to 1e-6.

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

Step 11 of the protocol's queue (seeds 3 and 4) is not in `run_queue.py`. Whoever runs it uses
the queue's own commands (`train.py`, `evaluate.py threshold`, `evaluate.py test`) and gives the
one that reads the test eyes the queue's mark, `EXP3D_JOB="queue: step 11, test eyes {run}"`;
without it a file of a test eye is refused. Each new run is read on the test eyes once.
