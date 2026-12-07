# Can each design be run here, and when? An attack on the three designs for 3D-2

Written 2026-12-06 05:35 UTC and last changed at 05:43 UTC (the clock was read in the step that wrote
each time). I wrote none of the
designs and changed none. Nothing was trained, scored or evaluated for this text. 3D-1 decided
nothing, and I use none of its scores: the numbers of 3D-1 below are times of jobs, sizes of
files, dates and counts of lines. One number is a count of voxels in the truth of its eight eyes,
the two test eyes among them (finding Q-3): it is pilot information from an experiment that decided
nothing.

**The lens.** Can the design be run on this machine, and when does the owner have an answer? For
each design: its hours worked out again from the seconds of 3D-1's queue; what it left out; disk
and memory; what a restart costs; what has to be built first and how long things of that kind took
in 3D-1; what it waits for that is not in its hands.

**Kinds of sentence.** *Measured*: a number of a file, named with its key or section. *Arithmetic*:
mine, in `queue_times.json` and `hours.json` of this folder (made by `queue_times.py` and
`hours.py`, which read `queue.log` and compute). *Judgement*: mine, and marked. *Not shown*: a
claim of a design that I could not bear out from the files. Where I quote a designer's chance of
a word, it is that designer's judgement on pilot information from an experiment that decided
nothing; I did not test it.

**Short names.** Folders are given from `three_d` of the run's scratch space.

| name | file |
|---|---|
| S | `exp2_options/design_smallest/design.md` (the smallest change) |
| P | `exp2_options/design_package/design.md` (on the package's own eyes) |
| Q | `exp2_options/design_question/design.md` (question first) |
| LOG | `exp1/harness/runs/queue.log` |
| COORD | `exp1/COORDINATOR.md` |
| DISC | `exp1/DISCLOSURES.md` |
| README, DEP | `exp1/harness/README.md`, `exp1/harness/DEPARTURES.md` |
| DYN, PIL, PKG, TXT | the four readers: `exp2_options/dynamics/how_they_trained.md`, `pilot/what_a_successor_must_see.md`, `package/what_it_can_supply.md`, `texts/what_follows.md` |
| MINE | `exp2_options/review_feasibility/queue_times.json` and `hours.json` |

All four readers' files were there, and I read each whole. Nothing of them is missing from what I
could take into account.

## 1. In short

| | S, smallest | P, package | Q, question |
|---|---|---|---|
| hours of the machine, as the design says | 10.5 to 12.5 | 21 to 26, after 1.5 to 2 of Stage 0 | 23.7 / 27.0 / 31.2 |
| the same items by the job seconds of LOG (MINE) | 10.5 to 12.3 | 21.1 to 25.2 | 24.1 to 28.1 |
| with what the design left out | 10.8 to 12.6 | 23.4 to 27.8 with Stage 0; 41 to 48 if Stage 0 asks for 16,000 steps | 24.8 to 28.7; 1.5 to 1.9 more with 48 test eyes |
| if the trainings lose their priority (1.67 to 1.94 s a step) | 57 to 67 | 115 to 134 | 137 to 159 |
| disk, as the design says | 0.34 to 0.47 GB | 0.8 to 0.9 GB | 0.6 to 1.0 GB kept |
| disk by the sizes of 3D-1's files (MINE) | 0.48 to 0.70 GB | 1.1 to 1.6 GB kept; 1.5 to 2.0 at the peak | 0.78 to 1.17 GB; 1.2 to 1.9 with 48 test eyes |
| longest job | 41 minutes | 41 minutes; 83 in Stage 0 | 83 minutes |
| waits for what is not in its hands | nothing of the package; one check needs a folder that is closed to most | two merges; the second has not begun | nothing of the package; the owner's go in the middle of the queue |
| building first, as the designer judges | two to three days to the words | one to two days after the merges | about a day |
| words after the owner's choice (*judgement*) | 1.5 to 3 days | no date; three to five days once both merges stand | 3 to 4 days and the owner's wait |

The room on the disk was 1.97 GB at 05:31 UTC on 6 December (10,067 MB free by `df -m`, less the
8.1 GB below which the queue stops).

What each design's sum of hours holds, and what stands beside it or is missing:

| item | S | P | Q |
|---|---|---|---|
| making the networks and the volumes | in: 0.13 to 0.16 h | in: 0.7 to 1.2 h; the drawing of 32 tube fields is out (0.19 h) | in: 0.5 to 0.85 h |
| thresholds; jobs on development eyes | in | in | in |
| jobs on the test eyes; the rules | in | in | in |
| the second scorer; the freeze | in | in | in |
| the gate (1,158 s in 3D-1) | in | out | out ("not timed in the files I read") |
| the coordinator's check before the start (16 minutes in 3D-1) | out | out | out |
| twins | every seed at two lengths: in | every seed at two lengths: in | ten twins of 16,000 steps: in, 56 % of the training |
| a pilot before | none | Stage 0, beside the sum: 1.5 to 2.1 h | none; its length stage is in the queue |
| a second try | none, and it says so | "five more seeds", named after the fact: out, 9.1 to 10.7 h | none; fresh seeds named as a choice, 6.7 h |
| the building and checking of what is new | beside the sum: "two to three days" to the words | beside: "one to two days after the merges" | beside: "about a day" |
| a wait for the owner | none in the queue | none in the queue | in the middle of the queue: out |

Four things in plain words.

1. **The hours of all three designs are right by their own items**, to within an hour (Q's top is
   about three hours high, on the safe side). No design is wrong by its arithmetic.
2. **What decides "when" lies outside the arithmetic**: the priority that the trainings had in
   3D-1 (section 2.1), the room on a disk that other work fills (2.3), the building and checking
   (2.4), and for P two merges.
3. **The soonest answer is S's.** Its queue is half a day, and it waits for nothing but one check
   that takes an hour.
4. **The answer worth most is Q's two questions on package eyes** (*judgement*; section 6). As
   written Q spends more than half of its training on twins of a length that nobody has run. Mended
   (section 7) it costs 18 to 21 hours, after half a day to a day of counting and one long run.

## 2. What holds for all three

### 2.1 The pace of 3D-1's queue was the pace of trainings with priority

**Place.** S 6: "Times are those of 3D-1's queue: one job at a time, two threads, three other runs
on the machine." P 6: "Paces are those of 3D-1's queue on the shared machine". Q 6 names "nice 5
with two threads".

**What the files say.**
- LOG: every training starts with "(nice 5, load ...)"; every other job with "(nice 15, ...)". A
  3D step took 0.264 to 0.344 s in the mean of a run, at loads of 2.6 to 6.4 (DYN 7).
- COORD, A15 (2): "THE TRAININGS RUN AT NICE 5 WITH TWO THREADS, every other job of the experiment
  at nice 15." DISC, item 6: "Trainings run at nice 5, where the protocol says nice 15".
- README, section 6, the same 3D step timed at nice 15: "1.67 (1.24 to 3.25)" s at 04:03 UTC, load
  5.9; "1.94 (1.25 to 2.81)" at 04:30, load 6.6; "0.37 (0.24 to 3.78)" at 06:34, load 5.4. "So a
  step costs between 0.33 s and 1.9 s by the clock, by what else runs".
- COORD, A15 (4): "the queue is 7 hours on a quiet machine and 36 hours under the load of this
  night. The queue is started when the other runs of the project have ended or are few".

So the seconds of LOG are those of trainings that went before every other run on the machine. At
that priority the pace held at loads up to 6.4. Without it the same step took about six times as
long in two of three timings (5.6 and 6.5 times the queue's median of 0.298 s). *Arithmetic* (MINE,
`other_paces`): at 1.67 to 1.94 s a step S takes 57 to 67 hours, P 115 to 134, Q 137 to 159.

*Not known:* COORD's record of 15:49 UTC says of the queue "process 19618, its group at nice -10".
Whether the pace owed something to that as well, I cannot tell from the files.

**Mend.** The protocol says "trainings at nice 5 with two threads, one at a time" as a rule (in
3D-1 it was a departure). The other work on the machine stays at nice 15. A budget of hours with
the order of cuts is written before the start (README, section 2: `budget.txt`). Each design gives
its hours "at the pace of 3D-1's queue" and beside them the hours without priority.

### 2.2 The restarts of 5 December did not stop the queue; a restart that does has not been met

**Place.** S 6: "A restart loses the run in flight, at most 41 minutes ...; the queue takes up at
that job." P 6: "the queue takes up again, as in 3D-1." Q 6: "loses the training in flight, which
starts again: at most 0.77 h, or 1.53 h for a twin".

**What the files say.**
- LOG has one line "queue started, process 19618" and no second start. Its 143 jobs all ended with
  exit code 0, and 12 seconds of its 13.6 hours lie outside a job (MINE). The queue of 3D-1 was
  never taken up again. P's "as in 3D-1" is not so.
- COORD, record of 15:49 UTC: "the worker of the session was restarted at 15:46 UTC and cut four
  stages in mid-work ... The training queue runs detached and went on ... Nothing on disk was
  lost". DISC, item 21, says the same. It is the one restart that COORD records; of a second
  one on that day I found no record.
- `uptime` at 05:31 UTC on 6 December: "up 2 days, 4:33". As this session sees it, the machine has
  not started anew since 4 December.

So by the record a restart of the kind that happened costs a detached queue nothing. It costs the
work that runs in the session: in 3D-1 four stages of building and checking, each begun again. A
design with two days of building meets more of these than one with one day.

A restart that kills the queue is another thing, and it is *not shown* how the queue takes it. The
code is written for it (`run_queue.py`: a job counts as done by its record; the lock is held
against the list of processes). I found no test that, by its name, kills a queue in a job and
starts it again. And nothing starts the queue again by itself: `start_queue.sh` is run by hand. The
cost is then the job in flight and the hours until somebody looks. The job in flight is 41 minutes
at the most for 8,000 steps (the slowest such job of LOG, 2,482 s) and 83 for 16,000 (twice that;
no such job was run).

**Mend.** One rehearsal before the real start: a trial queue is killed in a training and started
again. A set hour at which somebody looks at `progress.py`. The designs say "a kill of the queue
loses the job in flight and the time until it is started again".

### 2.3 The disk: every design's megabytes are low, and the room is not the experiment's

**What the files say.**
- Free by `df -m`: 10,450 MB at 04:15 UTC (S and P), 10,208 at 05:21, 10,067 at 05:31 and 9,986
  at 05:40 (mine): 0.46 GB went in 85 minutes, and the room at 05:40 was 1.89 GB. While
  the tests of the merge ran, the least was 10,136 to 10,364 MB (`merge_port/merge.json`, `tests`,
  `least_free_of_the_disk_mb`). The disk moves by 0.2 to 0.4 GB within hours with no 3D experiment
  running.
- The floor: "Before every job it stops when the experiment's folder holds more than 950 MB or the
  disk has less than 8.1 GB free ...; the cache maker asks for 8.3 GB before it writes" (README,
  section 2).
- 3D-1's folder weighed 822 MB at 05:21 UTC (`du`; nothing opened): the cache 331, the runs 303,
  the few volumes for building 46, everything else 142 (protocol 27, gate 24, reading 28, follow-up
  work 38). Its protocol had planned 0.37 GB (protocol, 8: "0.30 GB ... about 0.07 GB"). The bound
  was raised from 0.5 to 1.0 GB (COORD, A15 (1); DISC, item 7), and the coordinator cleared 2.8 GB
  of other scratch to have 10 GB free (COORD, A18 (6)). The cache and the runs, which are what that
  plan counted, weigh 634 MB: 1.7 times the plan. The whole folder weighs 2.2 times the plan.
- Sizes to plan with, from the files of 3D-1's runs (sizes and counts only): the answers of a
  trained 3D network on one volume weigh 170 to 360 KB, 278 KB in the median on a threshold volume
  and 292 KB on a test volume (834 files). The rules' answers are "2.0 MB for the 28 choices on one
  volume" (DEP, line 140). A tube field is 6.5 MB (DEP, line 142). Weights and record of a run:
  0.45 MB.

*Arithmetic* (MINE): S 0.48 to 0.70 GB; P 1.1 to 1.6 GB kept and 1.5 to 2.0 GB while its 46
networks stand; Q 0.78 to 1.17 GB, and 1.2 to 1.9 GB if its part 2 raises the test eyes to 48. All
three fit today. P at its peak, and Q with 48 test eyes, fit only if nothing else takes room. The
harness's own bound of 950 MB on the folder would stop P and Q.

**Mend.** Before the start `df` shows 10 GB free, or the coordinator clears first. Networks and the
answers on development eyes are not kept (the seed and the digest are). The bound on the folder is
set from the count. Each design prints its megabytes with the rules' answers, the tube fields and
the folders of protocol, gate and reading in them.

### 2.4 The building: what the record of 3D-1 says

*Measured*, from COORD and DISC (times are UTC, 5 December 2026 unless said):

| when | what | where it stands |
|---|---|---|
| 00:34 | the coordinator's decisions on the plan | COORD, head |
| 02:23 | the protocol, version 2, fixed; a reader had read version 1 | TXT 5.2 |
| 03:33 | the volume maker built | COORD, "Added 03:41" |
| 04:02 | addendum 1 fixed | COORD, "Added 04:07" |
| 04:42 | the harness built | COORD, "Added 04:42" |
| 05:10 | the first gate: the trainings may not start | DISC, item 8 |
| 06:05; 06:48 | maker and harness brought to addendum 1 | COORD, "Added 06:16", "Added 06:50" |
| 08:56 | addendum 2 fixed | README, section 8 |
| 09:45 | addendum 2 in the code | COORD, A21 |
| 10:23 | the second gate | COORD, A22 |
| 11:26; 12:02 | one more build (A21 to A23); its check | COORD, A24, A25 |
| 12:10 to 12:25 | the cache: 222 volumes in 899.8 s | `exp1/harness/make_cache.log`, last line |
| 12:25 to 12:44 | the gate on the whole cache: 1,158 s | `exp1/gate/gate.json`, `seconds` |
| 12:49 to 13:05 | the coordinator's check before the start, run twice | COORD, record of 13:06 |
| 13:05 | the queue starts | LOG |
| 12:45 to 21:05 | the reading of the scores by two programs: format, five rounds of comparison, fixed by digest | DISC, items 20, 23, 24 |
| 13:40 to 17:07 | a mend of the second try: built, checked three times, fixed by digest, never used | DISC, items 19, 22, 25 |
| 02:41, 6 Dec | the queue ends | LOG |
| 02:48 to 02:51, 6 Dec | the scores are printed | DISC, item 25 |

*Arithmetic:* 12.5 hours from the decisions to the start of the queue; 10.7 from version 2 of the
protocol (P quotes this one); 4.2 from the last text that was fixed; 8.3 for the reading, beside
the queue; 26.3 from the decisions to the printed words. The plan had put the same pieces at days:
"About 2 days as scratch code" for the truth, "3 to 5 days" for maker and harness, "a day to read
and to check" (`spec_truth/inputs/plan_of_the_judge.md`, steps 3, 4 and 5).

What follows for the designs (*judgement*).
- The designers' days are not too short by this record, if the pieces are built side by side as
  in 3D-1.
- The record also says what that speed cost: 27 amendments of the coordinator before the scores
  were printed (COORD, A1 to A27), 27 items in DISC when I read it (30 by 05:41 UTC on 6 December), a
  first gate that said no, and
  a fault that "Two builds, two readings of the code and two gates did not see" (DISC, item 19).
- The piece that took longest was the reading by two programs. Every design needs a new one (S: the
  guard and "small gain"; P: the interval and the check of the doubling; Q: the range, the moves and
  a helper). None can take 3D-1's: "Their rows and arms are those of 3D-1 and would be written
  again" (PKG 4.3). In 3D-1 each program came to about 1,450 to 1,500 lines (`exp1/reading/a/read.py`,
  `b/read.py`).
- A copy of the harness "with another split" is no small edit: the numbers of the eyes and tube
  fields stand in 261 lines of 22 of its Python files, most of them tests (my count by `grep`).

### 2.5 Memory

No design is bound by it (*arithmetic*), and none has a measured number for a training. A training
record has no key for memory (I listed the keys of `exp1/harness/runs/R_s0_8000/record.json`; DYN 8
says the same). A training set of 30 to 48 volumes with its labels is 0.2 to 0.4 GB (five arrays of
16 x 304 x 304 bytes a volume). *Measured* elsewhere: the maker on a package eye 1,105 MB
(`exp2_options/package/contact_b.json`, `peak_mb_of_the_process`); growing a field 433 MB
(`contact_a.json`, same key); the processes of the merge's tests up to 1,856 MB each
(`merge_port/merge.json`, `tests`). The machine had 13 GB available at 05:16 UTC (`free -g`). One
training at a time stays the rule.

## 3. S, the smallest change

**S-1. Its test eyes hang on a generator that nobody has run for a new seed, and on a check in a
folder that is closed to most.** (S 3, "Where from" and "In the way", points 1 to 3; S 8, point 3)
- *What the files say.* `wt/port_base/tests/reference/remake.py` makes "the generator's own run for
  the eyes 6001 to 6008" and no other: its fields come from `sources.EYES`. Its note
  (`tests/reference/__init__.py`): "The data directory is no archive"; outside the numerical
  environment of the reference "the networks are other networks".
- *What I could bear out.* The eleven modules lie in the data directory by their names
  (`capillary_reference/proto/`). `networkx` 3.6.1 and `numpy` 2.4.6 are installed. A copy of S's
  probe, run at 05:21 UTC, gave the recorded digest (0bd97386...). The description of training eye
  6001's reference network has `seconds` 15.6 and 0.89 and `peak_memory_mb` 395.2: S's "16.5 s and
  395 MB" is right.
- *Not shown.* That the generator runs for a seed outside 6001 to 6008. That the networks which
  3D-1 read (`octa/round3/combined/networks`, by `exp1/volumes/trial_eyes.py`) have the bytes of
  the reference. Which rule for the drawn vessels made them (PKG 1.5: "I could not check"). That the
  numerical environment is still the reference's on the day the test eyes are grown.
- *Mend.* Make it the first step, before a protocol is written; it takes an hour. Eye 6004 is made
  again and held against `checksums.json`. A seed that is never used is made once, to show that a
  new seed runs. Somebody who may open the closed folder holds the eight networks of 3D-1 against
  the reference. On the day the test eyes are grown, the probe runs first.

**S-2. Its hours most likely buy one word, about eyes that the package does not grow.** (S 5, the
table of ways; S 8, points 1 and 3)
- *What the design says itself.* S1 ends "not decided" in 1 case of 2; a fail of S1 is barred by
  the guard until "R has stopped gaining"; "both in about 4 of 10". And: "a pass says nothing about
  the package's own eyes".
- *What the files add.* The same maker reads a package eye as it stands (PKG, runs B and E), and a
  package field is grown in 20 to 30 s (PKG 1.2). So staying on prototype eyes saves no building
  that I can see: the script of S-1 is as much work as a grower of package eyes (*judgement*).
- *Mend.* Take package eyes for the test and name their commit; or tell the owner plainly that S is
  the soonest word and the one that says least about the package.

**S-3. The guard is new code in the path of every word; "half a day" is the low end.** (S 4; S 6,
"To build first", fourth point)
- *What the files say.* The reading of 3D-1 took 8.3 hours and five rounds (2.4). A mend of the
  second try took 3.5 hours with three checks, and its tests "do not notice three planted faults"
  (DISC, item 22). S's queue is 10.8 to 12.6 hours: the two programs must be fixed by digest inside
  that time, as in 3D-1, where they were fixed eight hours into the queue.
- *Mend.* The code of the guard and of both programs is written, tried on made-up records and fixed
  by digest before the first training. It needs no score. Only the guard's numbers are frozen
  later.

**S-4. One choice is left open: does the maker's table name the new protocol?** (S 5; S 6: "Volume
maker and instrument copy stay untouched, so every volume of 3D-1 stands")
- *What the files say.* The maker's digest is of its code and its table together
  (`exp1/volumes/volumes.py`, `maker_digest`). The table names the protocol of 3D-1 and its two
  addenda (`families.json`, `protocol_sha256`, `addenda_in_force`). The gate asks that "the maker's
  table names the addenda in force" (`exp1/gate/report.md`, step 1b). Where the eyes lie is not in
  the digest (`volumes/trial_eyes.py`; `harness/places.py`, lines 45 and 203).
- *Mend.* Say which: the table keeps 3D-1's names and the gate's step is rewritten; or the table
  names the new text and the 222 volumes are made again (15 minutes; DISC, item 14, had the same
  arrays to the byte after such a change). Either is cheap.

**S-5. The hours are right.** (S 6) By LOG the items of its table give 10.5 to 12.3 hours (S: 10.5
to 12.5). Left out: the coordinator's check before the start (16 minutes in 3D-1) and the run of
the two programs (3 minutes): 10.8 to 12.6. S does not name the priority of the trainings (2.1).

**S-6. Disk.** (S 6) 0.48 to 0.70 GB by the sizes of 3D-1's files, where S has 0.34 to 0.47. S
leaves out the rules' answers on 48 test volumes (96 MB) and the folders of protocol, gate and
reading. It fits.

**S-7. The sentence on a restart** is not borne out by the record (2.2).

## 4. P, on the package's own eyes

**P-1. It waits for two merges; the second has not begun; nobody has a date.** (P 6, "Built
first", points 1 and 2)
- *What the files say*, at 05:31 UTC on 6 December, by `git log` and `git merge-base`. The
  development branch stands at d450498 (00:08:57 UTC). The merge of the capillary code is one
  commit, 8afc4d2, on a side branch (03:57:53 UTC), and is no ancestor of the development branch.
  `merge_port/merge.json` (04:03 UTC): "All 4444 tests pass as three processes"; under `not_done`:
  "Nothing was pushed and no pull request was made", and sentences of the documents are left; its
  folder was still written to at 05:23 UTC. The truth branch stands at 318c668 (05:05:40 UTC). It
  left the development branch at 128277c, is 15 commits on and 11 behind, and holds neither the
  capillary code nor the merge commit. Its door "refuses a network that the capillary worktree
  writes" (PKG 2.3, point 1). The plan, step 6: "effort: 3 to 5 days after the merges".
- *Judgement.* The first merge looks close by its own file. The second is not begun. By 2.4 the
  plan's days were hours in 3D-1; even so none of it is in the experiment's hands.
- *Mend.* P says itself: "the experiment needs only `truth.volume` reading a package eye". PKG 2.3:
  `truth.volume` "drew the tables all the same, because it reads columns and no role". So P could
  name the merge commit and a commit of the truth branch and wait for no merge, and say so. It is
  then Q's supply with P's questions.

**P-2. Stage 0 cannot "start today", and it measures another arm than the one it decides for.**
(P 6, "What can start today")
- *What the files say.* Before it can run it needs: a copy of the harness with another split (2.4);
  the experiment's own truth arrays by the package's rule, which is P's own build item 3 (a) ("only
  the class of all pieces is known to agree, and on one eye": PKG 2.3, point 2); and a training that
  is scored along its way: "It needs a harness that takes these losses along a run; train.py does
  not" (DYN 9).
- Stage 0 grows nine eyes: "development, and R5's five". Its run "of R" can therefore only be
  taught on those five eyes; with their six scans each that is the set of arm R5. Arm R of P has
  thirty eyes with one scan each.
  Whether a network still gains after 8,000 steps is the very thing in which the two may differ: a
  run of 8,000 steps passes 23.6 times over 30 volumes, and "It can come to fit its five eyes and
  not eyes" (DYN 5.1, 6.1).
- "If scores still rise much" has no number. If the answer is 8,000 and 16,000 steps, the
  trainings take 36 to 41 hours and the whole 41 to 48 (MINE): two days and nights of queue.
- *Mend.* Grow the thirty training eyes for Stage 0 (10 to 15 minutes more). Fix "much" as a number
  before the run. Count half a day of building before it (*judgement*).

**P-3. The mended maker is a new maker.** (P 6, item 3 (b); P 5, way 4)
- *What the files say.* `exp2_options/package/contact_d_merged.json`: `"FAILED": "KeyError:
  'zone0'"`. PKG 3.4: "a mended maker may also give other bytes there", and its digest moves. The
  checks of 3D-1 passed for the maker da11a0ae... (`gate.json`, step 8). P gives it one chance in
  four that the gate stops a part.
- *Mend.* P's own second choice: "the maker runs on the older copy of the instrument and says so".
  Runs B and E show that this works today, on one eye.

**P-4. Half of its training goes to two rows that its designer expects to end as ranges.** (P 2;
P 5, way 1; P 6)
- R5 and N are 20 of the 40 trainings: 9.1 to 10.7 of 18.2 to 21.4 hours (MINE). P says of P3
  "Most likely a range" and "two in three"; of P4 "no pilot exists".
- Arm N needs tube fields in the exchange format, matched within 5 % in class voxels. That is new
  building: in 3D-1 they were of the prototype's form (PKG 3.4, the table's last row) and missed a
  bound of 10 % (`gate.json`, step 7: 0.1064). Kept as 3D-1 kept them they weigh 0.21 GB, which is
  not in P's megabytes.
- *Mend.* P's own order of cuts, taken before the start: "without R5 the sum is 16 to 20". Without
  both, the trainings are those of S: 9.1 to 10.7 hours.

**P-5. Disk.** (P 6) P has 0.8 to 0.9 GB and says "about 1.6 GB stay above the floor". By the sizes
of 3D-1's files it keeps 1.1 to 1.6 GB and stands at 1.5 to 2.0 GB while the 46 networks are there;
the room was 1.97 GB at 05:31 UTC. P counts an answer file at 0.2 MB (`design_package/plan.py`);
those of 3D-1 weigh 0.17 to 0.36 MB. Left out: the tube fields (214 MB), the rules' answers (96 MB),
the other folders.
- *Mend.* Networks are deleted eye by eye; answers on development eyes are not kept. Then about 0.9
  to 1.3 GB.

**P-6. The hours are right by its items; three items and Stage 0 are missing from the sum.** (P 6)
21.1 to 25.2 hours by LOG (P: 21 to 26). Missing: the gate (1,158 s in 3D-1, and P's gate asks
more); 32 tube fields at 21 s each (README, section 6: "a tube field with its table 21 s"; P says
"drawing a tube field is not timed"); the check before the start. With Stage 0 (1.45 to 1.79
hours): 23.4 to 27.8.

**P-7. "Five more seeds of R and H ... are then the first thing to buy"** (P 8, point 1). Bought
after scores are seen, that is a second try. 3D-1 fixed its second try before any training, "once",
with "No third round" (TXT 2.3). It costs 9.1 to 10.7 hours (MINE).
- *Mend.* It stands in the protocol with its condition, or it is struck.

**P-8. "the queue takes up again, as in 3D-1"** (P 6): the queue of 3D-1 never had to (2.2).

**P-9. Memory with thirty truth fields** is not measured ("what that takes with many eyes was not
measured": PKG 4.2). By the sizes it is small (2.5).

## 5. Q, question first

**Q-1. More than half of its training goes to twins of a length that nobody has run, and by its
own rule they can take no word away.** (Q 4; Q 6, the row of the twins)
- *What the files say.* The ten twins are 160,000 of 288,000 steps: 12.0 to 13.8 of 21.6 to 24.8
  hours (MINE; Q has 11.7 / 13.3 / 15.3, "worked out"). LOG has no job above 8,000 steps (five
  jobs, 2,161 to 2,482 s). Q 4: "no guard can take a word away afterwards". What the twins buy is
  the clause "also with twice the steps" and the owner's right to stop. A twin is the longest job:
  a kill of the queue loses up to 83 minutes.
- *What the files offer in their place.* DYN 9: one training of 16,000 steps that is scored along
  its way, "About 1.3 hours", which "would settle three of the unknowns before a protocol is
  written". And Q's own cheaper form, "4,000 steps with twins of 8,000", whose two lengths are both
  timed in LOG: 11.0 to 13.0 hours of trainings (MINE).
- *Mend.* The one long run first. Then twins only at the length that it calls for.

**Q-2. The queue stands still in its middle, and what part 2 may change is not costed.** (Q 5,
"Part 1" and "Read when"; Q 3)
- *Arithmetic.* 19.1 to 22.0 hours run before the owner's go, 5.3 to 6.3 after (MINE). The wait
  between is the owner's and "Not in the sum".
- Part 2 "confirms 24 or raises it (48 at most)". With 48 test eyes: 1.5 to 1.9 hours more, and
  1.2 to 1.9 GB kept against 1.97 GB of room (MINE). Q's megabytes are for 24.
- The queue of 3D-1 has a stop by a file (`runs/STOP`: README, section 2) and no stage. Q says of
  its own part 2 that seeds 10 to 14 "are in the test though their development scores are seen
  first".
- *Mend.* The go is given before the start, on the long run of Q-1. The number of test eyes is
  fixed in part 1 at what the disk bears. One queue.

**Q-3. Its one score rests on voxels of which the one package eye counted has half; Q counts them
only at the gate.** (Q 2; Q 5, "(1) The gate"; Q 8, point 1)
- *What the files say.* `exp2_options/package/contact_b.json`, `truth`:
  `class_voxels_under_another_vessel_shown` is 5,382; the prototype eyes had 8,900 to 12,823 (PKG
  1.5: a count in the truth of the eight eyes of 3D-1, its test eyes among them; no score, and
  pilot information from an experiment that decided nothing). The 5,382 are of one eye. A score over half as many voxels may move further from scan to scan than
  the pilot's did; by how much is not known. Q's gate comes after part 1 is fixed and the building
  is done. Q gives the owner's stop one chance in five.
- *Mend.* Count first. Fourteen fields are grown in 5 to 7 minutes and their truth drawn in 4 (PKG
  1.2; run B: 14.7 s). It reads no test eye and no score.

**Q-4. "About a day of work" is not shown.** (Q 6, "To build first")
- Five things, all new: a grower; the maker's places; a harness with two arms, a job for the
  development eyes and a stop between stages; two programs for moves and words; a helper that
  draws. In 3D-1 the harness and its passes ran from 04:42 to 12:02 and the reading took 8.3 hours
  (2.4).
- Q's two programs have the first part of the queue to be fixed in (19 to 22 hours): that part is
  safe. Harness and gate must stand before the first training: they set the start.
- *Judgement:* a day to a day and a half before the queue starts.

**Q-5. Its eyes are those of a side branch.** (Q 3; Q 7, "Still not")
- Q names commit cdc6cc3 and leans on run D: the merge commit "grew the same bytes for the one eye
  tried". One eye. The merge commit is not on the development branch (P-1). If what reaches that
  branch grows other beds, Q's result is about eyes that no release grows.
- *Mend.* Grow from the merge commit. Hold the digests of the fourteen eyes of before the test at
  both commits (ten minutes).

**Q-6. The hours are right; the top is about three hours high.** (Q 6) By the job seconds of LOG:
24.1 to 28.1 (Q: 23.7 / 27.0 / 31.2). Q's top gives every training the pace of the slowest run of
2,000 steps (0.344 s a step); no run of 8,000 steps was slower than 0.309 (DYN 7). Left out: the
gate, which Q calls "not timed in the files I read" (`exp1/gate/gate.json`, `seconds`: 1158.3), and
the check before the start. With these: 24.8 to 28.7.

**Q-7. Disk.** (Q 6) 0.78 to 1.17 GB kept by the sizes of 3D-1's files (Q: 0.6 to 1.0). Left out:
the rules' answers on 72 test volumes (144 MB). "`df` showed 11 GB free ... so 2 to 3 GB may be
used": `df -m` gave 10,067 MB at 05:31 UTC, so the room is 1.97 GB.

**Q-8. The held family on a package eye was made and not checked.** (Q 5, the table: "one scan
passed: K, run B") Run B put checks C1 to C4 to one scan of the family `random`
(`contact_b.json`, `checks_random_q0`). Run E made one scan of `held` and checked nothing
(`contact_d_frozen.json`). If `held` fails at Q's gate, "no training starts".
- *Mend.* With the count of Q-3: the checks of both families on two eyes. Seconds.

## 6. Which is soonest, and which is worth most

**Soonest: S.** It waits for nothing of the package, its building is the least, and its queue is
half a day. Its first step is the check of S-1, an hour. *Judgement:* words 1.5 to 3 days after the
owner's choice (S says two to three). Q follows a day or more later and has the owner's wait in its
middle. P has no date.

The road of each design to its words (times of the queue are *arithmetic* on LOG; the days are
*judgement*, held against 2.4):

| | what can be done today | built before the queue | the queue | in all |
|---|---|---|---|---|
| S | the check of S-1: an hour | the protocol with its attack; a copy of the harness; the guard and two programs: about a day, side by side | 10.8 to 12.6 h | 1.5 to 3 days |
| P | nothing of its own: Stage 0 needs half a day of building first | two merges; five pieces of code ("one to two days"); Stage 0; the protocol | 23.4 to 27.8 h; 41 to 48 with 16,000 steps | no date |
| Q | the count of Q-3: minutes | part 1 with its attack; five new things: a day to a day and a half | 19.1 to 22.0 h, then the owner's go, then 5.3 to 6.3 h | 3 to 4 days and the owner's wait |
| Q mended (section 7) | the count: minutes; the one long run after half a day of building (as P-2 says of Stage 0) | as Q, without the stop between stages | 18 to 21 h in one piece | 3 to 4 days |

**Worth most: Q's two questions, on package eyes** (*judgement*). The owner expects simulated
data to matter most where people can hardly draw the truth. Q asks that where it is sharpest, under another vessel,
and of eyes that the package grows. Its range reads eyes and scans as well as trainings, so a word
holds beyond the eyes that were read. It cannot end "not trained out". P asks more, but half of its
training goes to rows that its designer expects to end as ranges, and its start is not in its
hands. S gives the soonest word, about prototype eyes, and by its own table most likely one word.

So the soonest and the most worth are two designs. A mended Q (section 7) costs 18 to 21 hours of
the machine and waits for nothing either. With its half day to a day of counting and of one long
run first, that is a day or more beyond S in all (*judgement*).

## 7. What I would keep, and a design of the best parts in ten lines

**Keep of S:** every seed trained at 4,000 and at 8,000 steps (both lengths are timed in LOG, the
longest job is 41 minutes, and the move is paired on every seed); the table of costs with a source
for every row; "no second try, no third length"; the list of what is built first with who checks.
**Keep of P:** a pilot before the protocol (Stage 0, mended as in P-2); the count of what package
eyes hold before anything is fixed; the open words on what is cut first. **Keep of Q:** two arms
and two questions; test eyes that are grown after the rule is fixed; the range over trainings and
eyes; the maker of 3D-1 on its frozen copy of the instrument, which reads a package eye today; the
priority of the trainings named.

**In ten lines.**

1. First, half a day to a day on development eyes only, before any protocol: fourteen package eyes grown
   from the merge commit; U's voxels and the maker's checks counted in both families; one training
   of R of 16,000 steps scored every 1,000 steps on four of them (1.2 to 1.4 hours at the pace of
   3D-1's queue). It says whether package eyes carry U, whether 8,000 steps are enough to ask at,
   and what a step costs today.
2. Questions: Q's two (R less the best rule; H less R). U carries the word, L is printed.
3. Arms R and H only, eight training eyes, the frozen maker on the frozen copy of the instrument,
   and the text says so.
4. Eight seeds, each at 4,000 and at 8,000 steps; rows are read at 8,000. 16,000 only if line 1
   calls for it, and then the owner is told the hours first.
5. Test: 24 package eyes of 3 scans, named in the text and grown after the rule is fixed; four
   development eyes for the move.
6. Rule: Q's range over trainings and eyes. The move with the doubling is measured on the
   development eyes and frozen before a test eye is grown. Every word says "after 8,000 steps".
7. One queue with no stop in its middle. Trainings at nice 5 with two threads, written into the
   protocol. A budget with the order of cuts before the start.
8. Disk: about 0.8 to 1.2 GB. Networks and answers on development eyes are not kept. The queue
   starts only with 10 GB free.
9. Before the start: the code of the reading fixed by digest; a trial queue killed in a job and
   started again; a set hour at which somebody looks.
10. Cost (*arithmetic* on LOG): 32 trainings, 14.6 to 17.1 hours, and 3.3 to 4.1 hours of other
    jobs: 18 to 21 hours. With six seeds 14 to 16.5. *Judgement:* words three to four days after
    the owner's choice.

## 8. Not shown, and not known

- That the prototype generator runs for a new seed, and that 3D-1's networks are the reference's
  (S-1).
- How the queue takes a kill in a job. It was never killed (2.2).
- What a step costs today without priority, and whether "its group at nice -10" played a part
  (2.1).
- The seconds of a training of 16,000 steps: worked out as twice 8,000, never run.
- The memory of a training (2.5).
- When the merge of the capillary code reaches the development branch, and when the truth branch
  stands on it (P-1).
- Whether the two families pass their checks, and how many voxels U has, on more than one package
  eye (Q-3, Q-8).
- How long the owner takes for a go, and what the other work on the machine does to processors and
  disk in those days.
- Any chance that a designer gives for a word. They are the designers' judgement; I did not test
  them, and my lens does not reach them.

## 9. What I did that was not plain reading

- `queue_times.py` reads LOG and writes the seconds of every kind of job; `hours.py` works out the
  hours and megabytes of the three designs from them. Both can be run again in a second.
- I copied S's probe (`probe_environment_copy.py`) and ran the copy. It reads one module of the
  capillary worktree and computes a digest; it grows no eye and runs no generator.
- I took sizes with `du` and `find -printf %s` over the folders of 3D-1, the answers on the test
  eyes among them: sizes and counts only. No such file was opened, and no file of the caches.
- I listed by name what the data directory holds of the prototype generator. The reference
  networks of eyes 6001 to 6008 lie there by name; none was opened. Of the description of training
  eye 6001's network I read two keys, `seconds` and `peak_memory_mb`.
- I listed the keys of one training record (`R_s0_8000/record.json`) to look for a key of memory,
  and printed its steps, seconds, threads and the loss that the guard read (a loss on training
  windows). The record holds no score.
- `git log`, `git branch`, `git worktree list` and `git merge-base`, each with
  `--no-optional-locks`: nothing of the repository or of a worktree was changed.
- Beside the scouts' file I read `merge_port/merge.json`: its `in_three_sentences`, `tests`,
  `not_done` and the head of `for_the_coordinator`.
- `uptime`, `df -m` and `free -g`.

**Refused by a safeguard:** nothing. No tool and no safeguard stopped a step.
