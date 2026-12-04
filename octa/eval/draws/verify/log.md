# Log of the independent check of the experiment on draws (eval/draws/verify)

The checker is an AI model. It did not build the experiment. Every time below was read from the clock
(date -u) in the same step in which it was written.

## 2026-12-04 15:49:28 UTC  start
- Folder made: eval/draws/verify/ (code/, work/, runs/, logs/). Nothing of the colleague's or of the earlier
  experiments' is changed; what is run is copied here first.
- Notes from the coordinator: one file lies in eval/draws/ (NOTE_FROM_THE_COORDINATOR_1357.md). Read: it is
  addressed to the second builder (do not rewrite the addendum, do not rerun the planted tests, start no second
  queue). Nothing in it is addressed to the check.
- Machine at the start: load 5.3 / 6.7 / 7.2 on four processors, 13.9 GB of memory available. No process with a
  queue.py or fd_queue.py script in its command line is alive; no process of the eval venv is alive.

## 2026-12-04 15:57:40 UTC  Read; the code that I run is copied; WHAT I TRAIN AGAIN, fixed here before my first training
- Read so far: the addendum in full (SHA-256 a1f381ca..., read-only, file time 11:45:39); the builder's log in full;
  the builder's fd_core.py, fd_guards.py, fd_machine.py, fd_paths.py, fd_plan.py, fd_run_one.py, dr_queue.py,
  dr_start.py; the harness's train.py, datasets.py, metrics.py, models.py, paths.py; the third experiment's
  fe_turns.py; the tree experiment's note of 08:14 (the stall) and its check's v_train.py and v_score.py (code).
  NOT read: the third experiment's tables, records or job logs.
- Copied into verify/code, byte for byte (cmp), with the SHA-256 that every record of the builder carries: fd_core.py
  5c98724e..., fd_guards.py b35c036a..., fd_machine.py 8d25f5f9..., fd_paths.py 6747ec6d..., fd_plan.py 86aed77c...,
  fd_run_one.py 12efc35e... NOT ONE LINE OF THEM IS CHANGED: fd_paths.py takes every path from its own place, so in
  verify/code the root is eval/draws/verify, the records go to verify/runs/ and the lock is verify/logs/pytorch.lock.
  verify/addendum.md is a byte copy of the builder's addendum (same SHA-256), so the copied code runs under the same
  plan block and writes the same addendum hash into a record.
- New, mine: code/vq_queue.py (the queue of the check: the builder's rules of the machine, a job list of its own;
  what differs is said at its head: no change of the scheduling group's weight, every descendant of the queue is left
  out of 'another process' because one job runs under strace, a budget of its own), code/v_probe_one.py (one cell by
  the builder's function, with the Dice of the validation images at every threshold kept beside the record; the
  record itself is the unchanged code's), code/v_zero_probe.py (the eight saved networks with no label by my own
  calls of the harness: reading 1 against their records, reading 2 of the tree experiment from the 140 real training
  images, the Dice at every threshold, how far the outputs of two networks lie apart).
- WHAT IS TRAINED AGAIN, AND WHY THESE (chosen after I had listed the score and threshold of every record of the
  builder, 15:53; said plainly: I chose the records that weigh most on W or look least like their sisters, not at
  random):
  1. FOUR CELLS by the unchanged copy of fd_run_one.py, to be held against the builder's records number for number:
     (fast, k = 20, draw 1, null_s0): 0.8971 in the builder's record, 0.005 under its two sisters;
     (slow, k = 5, draw 2, null_s1): 0.8949, 0.0086 above null_s0 of the same cell; THIS ONE RUNS UNDER strace
     (every file name that the process and its children pass to the kernel is written to logs/);
     (fast, k = 5, draw 0, U_s2): a third training, in the one cell where the draws of the labelled images agree in sign;
     (slow, k = 20, draw 1, U_s2): the high end of the pair that makes W at k = 20 and 0.0003.
  2. THE EIGHTEEN TRAININGS OF k = 1 AT 0.0003 (U_s0 to U_s2 and null_s0 to null_s2 on the three draws of the labelled
     images; the cell with the largest D and the largest W, at the first test's rate) by the same function, each
     with its Dice at every threshold from 0.01 to 0.99 kept in memory and written as numbers. Why: the thresholds
     that the builder's runs took from their k images go from 0.15 to 0.50 for the saved networks, so the choice of
     a threshold on one image is a source of scatter of its own, and the question 'the draw or a threshold' cannot be
     answered from the records. These eighteen are also eighteen more records held against the builder's.
  3. NO TRAINING: the eight saved networks with no label (one process).
  4. Perhaps, decided after I have read the tree builder's code: ONE pre-training made again from the simulated
     pictures (a network trained on simulated pictures alone), to see whether a saved network is the network that
     its set and recipe give. It will be added to the job list with its own entry here before it runs.
- Rules of my queue: one job at a time; nothing is started while a process whose own script is fd_queue.py is alive
  or while another process has PyTorch loaded; a look 5 s and 10 s after every start; the turn is given after every
  job; nice 5, one thread, at most 6 GB of address space and 600 s; a job with its result is not run again. Budget of
  my own: 45 minutes of jobs (planned: 23 jobs, 20.8 minutes). No network that saw a real image is written: the
  copied code does not save one, and the two scripts of mine write numbers only. The guards are the builder's file
  (the first test's fd_guards.py, same SHA-256), installed before a picture is read.
- A description of mine, not a reading: whatever the threshold curves show is a look at the validation images at
  thresholds that no rule fixed; the reading stays the addendum's.

## 2026-12-04 16:00:36 UTC  My queue runs (since 15:57:41); its budget is raised to 75 minutes before any result of it was read
- 15:57:41 the queue of the check started (pid 2942; setsid, nohup; logs/queue.log). No queue with priority and no
  other process with PyTorch was on the machine. Its first job, the cell (fast, k = 20, draw 1, null_s0), ended
  15:59:56: 136 s of clock for 68 s of processor (load average 7 to 8 on four processors). The builder's queue gave
  its session's scheduling group a higher weight (-5 in /proc/self/autogroup, 'as the queues before it'); mine does
  not, so a job of mine takes about twice the builder's seconds.
- THE BUDGET OF MY QUEUE IS THEREFORE 75 MINUTES OF JOBS, not 45 (work/jobs.json changed at this time). Said before I
  have opened a record or a result of my queue: the only thing I know of its first job is its line in the queue log
  (seconds, exit 0). The budget is a rule for the machine, not a rule of evidence; the list of what is trained again
  is unchanged.
- MY OWN TABLES of the builder's 170 records (code/v_tables.py, written from the text of the addendum, sections 4.1
  to 4.7; nothing of the builder's code imported; run 15:59:57, output work/v_tables.txt and work/v_tables.json):
  no record breaks a rule that I check (see the closing entry for the list), and every number of the builder's
  summary rows that I compared is the number my code gives. Details follow when the comparison is complete.

## 2026-12-04 16:05:14 UTC  ONE PRE-TRAINING WILL BE MADE AGAIN (added to the job list before it runs); first checks done
- Added to my queue's list, after the reading of the eight networks and before the eighteen trainings of k = 1:
  code/v_pretrain_again.py. THE NULL SET, SEED 0, trained again from its 87 simulated pictures by the route of the
  tree BUILDER (the harness's train.run_and_score, as tt_core.train_one calls it; 2,000 steps at 0.002, batch 4,
  windows of 96 px, one thread), held against the saved network null_s0, which the tree check had made by direct
  calls (v_train.py). It asks at once whether null_s0 is the network that the null set and the recipe give, and
  whether the caller matters. What I expect if both hold: the same tensors bit for bit. The network is trained on
  simulated pictures alone and is kept in verify/work/pretrain/ (under the saved file's own name, because
  torch.save writes the file's stem into the archive, so the SHA-256 of a network file hangs on its name: seen in
  the file sizes of the tree check's folder). Planned 600 s, limit 1,500 s (the one job with a limit over 600 s).
- So far (each by code of mine in verify/code, numbers in verify/work):
  - v_tables.py (15:59:57): 170 records, no problem in any check of mine; first training started 11:54:01 (the
    planted cell), block z 11:52:49 to 11:52:57; no two trainings overlap; the blocks ran in the plan's order; the
    wider grid gave no run another threshold (0 of 162).
  - v_sets.py (16:01:43): the null set's 96 pictures are U's with 1,000 added to the eye number, in the same order,
    the same nine threshold pictures (eyes 6523/6524 and 7523/7524). LABEL of U against label of the null, picture
    by picture: Dice 0.966 (0.890 to 1.000), against 0.083 between two different eyes of U and 0.088 when the null
    label is flipped left to right: THE SAME TREES IN THE SAME PLACE (my own test of the tree check's 0.97).
    Pictures correlate 0.434 (0.37 to 0.49), against 0.878 for two acquisitions of one eye of U: another bed.
    Label fraction of the 87 training pictures 0.0768 and 0.0770; of the nine threshold pictures 0.0939 and 0.0915.
    No picture is the same file. The harness's fingerprint of each folder as it lies now is the one in the records
    of its three trainings (U c2d8ab14..., null 2b2e93b0...).
  - v_starts.py (16:02:14): the eight files are where the addendum says, with its SHA-256; the six records of U
    and null name the same SHA-256; the two development records of the earlier set carry none (they are tied to
    their files by name and by block z). All eight: 2,000 steps, 0.002, batch 4, 96 px, 87 and 9 pictures, one
    thread; seeds 0, 1, 2 / 0, 1, 2 / 0, 1. The harness's files were last written 2 December 20:44 to 3 December
    06:27; the first of the eight trainings ended 3 December 23:25.
  - v_guards.py (16:04:14): 242 of 242 checks hold on the copied fd_guards.py: 94 planted paths (test folders and
    test numbers of OCTA-500, a test number in the train folder, '..', a relative path, the 6 mm set, ROSE-1 test
    folders, ROSE-2, ROSE-O, Giarratano 31 to 55), each refused by check_path and by the guarded opener before the
    opener is reached (PIL.Image.open was replaced by a function that records and raises; it was called 0 times);
    two links into the test folder; eleven loads of a part that may not be loaded; sixteen planted sets of samples.
  - THE FILES A RUN OPENS: my second cell (slow, k = 5, draw 2, null_s1) ran under strace (11.8 MB, 58,399 calls
    that name a file; one process, no child). Of OCTA-500 3 mm it opened train/image and train/label 10301 to 10440
    and val/image and val/label 10441 to 10450, and nothing else. No file with a number 10451 to 10500 is named in
    any call; no directory inside a folder of a real set was opened; nothing of the 6 mm set, ROSE-2, ROSE-O; of
    octa/restricted and of Giarratano only the folder names themselves were looked up (the guard's realpath).
    ONE THING TO SAY: the harness's loader asks, for each of the 150 training and validation numbers, whether a file
    of that number lies in test/image (150 failed lookups, e.g. test/image/10301.bmp: no such file). It names no
    test file, opens and lists nothing there. Written by the process: its record (.tmp, renamed), the lock file, one
    temporary file that it deleted at once. The only network file read is the start's; none written.
  - The first two cells of mine are the builder's records in every field (1,546 and 1,116 values each: every loss,
    every score of every validation image on both grids).

## 2026-12-04 16:12:01 UTC  The four cells are the builder's records; the tables agree number for number; the eight networks with no label; first looks of my own
- Notes of the coordinator looked for at this time (the folder eval/draws/ listed): only the note of 13:57, read.
- THE FOUR CELLS TRAINED AGAIN (my queue, 15:57:41 to 16:04:35, one at a time; no other process with PyTorch on the
  machine at any look): each is the builder's record IN EVERY FIELD but the clocks and the load (code/
  v_compare_records.py: 1,546 values for k = 20, 1,116 for k = 5: threshold, the loss of every step, every score
  of every validation image on both grids, the output check): (fast, 20, draw 1, null_s0) 0.897085; (slow, 5,
  draw 2, null_s1) 0.894902; (fast, 5, draw 0, U_s2) 0.901827; (slow, 20, draw 1, U_s2) 0.899812. The low
  null_s0 at k = 20 is no accident of one process: it comes again.
- THE TABLES (code/v_compare_tables.py, 16:06:32): 719 numbers and words of my own tables against the builder's
  results.json (every D per draw and mean, its SD, D without each validation image, every single value, every
  difference within a draw, W and its pair, the word and the marks on both grids, the reading with s0 and s1 alone,
  seed by seed, the Welch test, the rough count, the share left, each start and each set against scratch with its
  word, the earlier set, the row with no label, the words after k): 0 differ. The eighteen cells that are also
  cells of the first test are its records again (18 of 18, by my own comparison with eval/few_dev/runs).
- THE BUILDER'S QUEUE (logs/queue_jobs.jsonl, queue.log): 178 lines: 162 trainings, all with exit 0 and a record,
  1 job of planted tests, 1 of block z, 1 comparison, 13 table runs; none gave way, none timed out, none had
  another PyTorch process beside it; the largest job 512 MB, the longest 85 s; 136.71 minutes of jobs. At each of
  the nine block starts the minutes spent plus the block's planned minutes were under 150 (the last: 122.2 + 12.4):
  THE RULE OF THE CUT NEVER APPLIED, and nothing was cut. Planted tests: seven sections, 166 checks, all hold under
  the SHA-256 of the code and the addendum as they lie now. One thing the task did not ask for and the builder's
  log says: the queue set the weight of its own scheduling group to -5 ('as the queues before it').
- FILE TIMES against the builder's list of what changed after a number was seen: addendum 11:45:39; dr_queue.py
  11:42:08, dr_tests.py 11:43:29, dr_tests_torch.py 11:44:57 (before the addendum); dr_tables.py 11:50:51 (before
  the first PyTorch job 11:51:30, before block z 11:52:47 and before the first training 11:53:59); dr_check.py
  11:57:34, dr_tests_tables.py 11:57:52, dr_answer.py 11:59:16 (after block z and the planted cell, before the
  first reading 12:44:39); dr_recount*.py 14:06:54; dr_finish.py 15:44:58; answer.md 15:45:43. They are as the list
  says. The table maker's hash is in no record: that it was not changed after 11:50:51 rests on its file time.
- NO NETWORK ON DISK: 395 files under eval/draws/build, none over 300 KB, none that begins like an archive, a pickle
  or an array file; no network file under eval/ newer than the addendum.
- THE EIGHT NETWORKS WITH NO LABEL, by my own calls of the harness (code/v_zero_probe.py, job 16:04:35 to 16:07:35;
  code/v_zero_read.py): each file has the addendum's SHA-256 and gives the Dice of its own record again on every
  validation image (largest difference 0). READING 2 OF THE TREE EXPERIMENT, which neither builder computed again:
  my thresholds from the 140 real training images are 0.40, 0.30, 0.45 (U), 0.50, 0.50, 0.50 (null), 0.50, 0.50
  (earlier) and the Dice at them is the addendum's to every digit. Null minus U with no label: +0.0041 at each
  network's own simulated threshold, +0.0034 at the threshold from the real training images, +0.0034 with every
  network at its best threshold on the validation images (a description). SO THE THRESHOLD IS ABOUT A SIXTH OF THE
  DIFFERENCE WITH NO LABEL (0.0007 of 0.0041), not more. How far two networks' outputs lie apart on the
  validation images (Dice between their masks): same draw and another seed 0.954 (U) and 0.957 (null); ANOTHER
  DRAW AND THE SAME SEED 0.966; another draw and another seed 0.953. Before any label the seed of the pre-training
  moves a network more than the re-draw of the bed does.
- FIRST LOOKS OF MY OWN at the builder's records (code/v_break.py, v_break2.py; descriptions, no word):
  - Like against like. The builder's rule holds D, a difference of two means of three trainings, against W, the
    largest of six differences of single trainings. Single against single: the root mean square of the nine
    differences between a training of null and a training of U is 0.0020, 0.0029, 0.0014, 0.0021, 0.0017, 0.0021
    (k = 1 at 0.002 and 0.0003, k = 5, k = 20), that of the six differences within a draw 0.0022, 0.0029, 0.0016,
    0.0025, 0.0021, 0.0026: in no cell do trainings of two draws lie farther apart than trainings of one. (The
    LARGEST single difference between the draws is above W in four of six cells; there are nine against six.)
  - What the experiment could have told from none. SD between trainings of one draw 0.0012 to 0.0021; standard
    error of D 0.0010 to 0.0017; 95 % interval of D (pooled, 4 degrees of freedom): half width 0.0026 to 0.0047;
    a difference it would have shown four times in five: 0.0035 to 0.0063. No interval reaches 0.0065 in size.
    So in every cell a difference of the floor's size (0.010) is excluded; a difference of the size seen with no
    label (0.0041) is not something this design sees reliably.
  - Is the difference with no label gone? Network by network, the change of the validation Dice from no label to k
    labels is 0.0036 to 0.0057 larger for the three networks of U than for the three of null in every cell (pooled
    p 0.008 to 0.047). The no-label difference and the difference after labels are two different numbers, beyond
    the scatter of the trainings.
  - A TRACE OF THE DRAW THAT THE LABELS DO NOT WASH OUT, on the training side: with the same windows in every arm,
    the networks from the null set end their training on the k labelled images with a lower loss than those from
    U in all six cells (-0.0015 to -0.0072 of the mean loss of the last 50 steps; in five cells the null network
    is lower in nine of nine pairs of one seed), and with a higher Dice on the trained images in 7 or 8 of 9 such
    pairs in every cell. The validation Dice does not follow (null above U in 2 to 5 of 9). The two starts are
    still two starts after the labels; the score of ten validation images does not show it.
  - The threshold as a cause, from the records alone: the runs took thresholds from 0.15 to 0.50; the difference
    of a pair's scores goes with the difference of its thresholds by -0.31, -0.22, -0.56 at 0.002 and +0.62,
    +0.44, +0.07 at 0.0003. No one direction. The eighteen trainings of k = 1 at 0.0003 with every threshold will
    say more.

## 2026-12-04 16:14:02 UTC  THE PRE-TRAINING MADE AGAIN IS THE SAVED NETWORK null_s0, BIT FOR BIT
- Job pretrain_null_s0_again of my queue, 16:07:35 to 16:13:05 (330 s of clock, 250 s of processor, 566 MB; nothing
  else with PyTorch on the machine): the null set (its folder as it lies now, the harness's fingerprint
  2b2e93b0..., the one in the records), seed 0, 2,000 steps at 0.002, batch 4, windows of 96 px, the first 87
  pictures to train and the last nine for the threshold, one thread, through the harness's train.run_and_score
  (the tree BUILDER'S route). Result (work/pretrain_again.json): THE SAME TENSORS BIT FOR BIT as the saved file
  null_s0 (largest difference of a weight 0); my file has the saved file's SHA-256 (cf062420...); the same mean
  loss of the first 20 and of the last 50 steps to every digit; the same threshold from the nine simulated pictures
  (0.2); the same score of every validation image (largest difference 0).
- What it settles: (1) null_s0 is the network that the null set, the recipe of its record and the harness as it lies
  now give: the start is what it is said to be. (2) The two callers (the tree check's direct calls, by which the
  three networks of the null set were made, and train.run_and_score, by which the three of U were made) give the
  same network: 'who called the harness' is no difference between the two draws. The builder passed both on as
  unverified; for this one network they are verified now. Not done: the other seven.
- A side finding, for whoever compares checksums of networks: torch.save writes the stem of the file name into the
  archive, so the SHA-256 of a network file hangs on its name; my file has the saved one's hash because I gave it
  the saved one's name.
- The tree check's log (entries 10:14 to 10:49, read for this alone): one null set was trained (numbers 7501 to
  7524); a first plan (noise only) was dropped after five eyes and before any training, and a second draw of the
  null was begun and not trained. So the null set is not one chosen among several trained ones.
- Both sets: 96 pictures of 304 x 304 px, 8-bit grey, 22 eyes with four pictures, one with three (6522 / 7522),
  one with five (6524 / 7524); the entries of meta.json that enter a run are the same.
- The queue is in the eighteen trainings of k = 1 at 0.0003 (since 16:13:05). 12.3 minutes of jobs so far.

## 2026-12-04 16:17:27 UTC  A second cell is added to the trainings with every threshold: k = 5 at 0.002 (fixed before any probe was read)
- State: six of the eighteen trainings of k = 1 at 0.0003 are done; all ten records my queue has made so far are
  the builder's records in every field. I HAVE NOT OPENED A PROBE FILE YET (the reader, code/v_probe_read.py, is
  written and has not run).
- Added to the job list now, to run after the eighteen: the trainings of k = 5 at 0.002 for U_s0 to U_s2 and
  null_s0 to null_s2 on the three draws of the labelled images, each with its Dice at every threshold. Why this
  cell: it is the one cell in which the three draws of the labelled images give D one sign (+0.0005), it is at the
  other rate, and in the records of the rate 0.002 the difference of a pair's scores goes AGAINST the difference of
  its thresholds (-0.22 to -0.56) where at 0.0003 it goes with it: if a threshold makes or hides a difference, the
  two rates should show it in two ways. Seventeen jobs, not eighteen: (fast, 5, draw 0, U_s2) was trained again at
  16:01 as a plain cell, its record is there, and a probe can only be taken in the process that trains; that one
  run will be missing from the curves of this cell and I will say so where it matters. Planned 14 minutes; the
  budget of 75 minutes holds (about 24 minutes will be spent when the first eighteen are done).
- Also found meanwhile (code/v_images.py, 16:16; a description): image by image of the validation part the two
  draws do differ after labels, by up to half a point, and in a pattern that comes again in all six cells (the
  null set above U on 10443 and 10445 in six cells of six, U above the null on 10442, 10446 and 10450 in six of
  six; correlation of the pattern between two cells +0.56 to +0.94) and that follows the pattern with no label
  (+0.62 to +0.83). The mean over these ten images is near nothing. Two trainings of ONE draw differ image by
  image by as much or more (SD over the ten images 0.0033, against 0.0022 for the two draws' set means).
- The first test's table of differences between kinds of starts (addendum, section 1): 150 numbers computed again
  from eval/few_dev/runs, 0 differ. The differences that the first test READS between two kinds of starts are
  g1lumen_units_inner minus nullcurves (k = 1, 5, 20), kreitner minus nullcurves (k = 1, 5, 20) and
  g1lumen_units_inner minus g1_units_inner (k = 1): each has on one side random curves or the earlier simulator,
  whose draws nobody has drawn again, or is two label rules on one set of pictures.
- The from-scratch arm at 0.0003 is not trained out (mean loss of the last 50 steps 0.47 to 0.92, against 0.19 to
  0.29 at 0.002): what the third experiment's check found, seen again in this experiment's records. The rows
  'start minus scratch at 0.0003' are gains over an unfinished arm; the builder names the three ceilings only.

## 2026-12-04 16:18:34 UTC  A SLIP OF MINE, found and mended: a leftover shell whose text named the priority queue's script
- The command by which I started my queue at 15:57:41 also wrote a log entry, and the shell that ran it left a
  copy of itself behind as the parent of the queue (pid 2940; it waited for the queue to end). Its command line
  held the whole text of that command: the words of my log entry that name the script of the queue with priority,
  and the name of my own queue script beside the interpreter's path. A queue that knows a queue with priority by a
  word in ANY command line (the tree experiment's did; the note of 08:14 is about exactly this) would have started
  nothing while that shell lived. It lived from 15:57:41 to 16:18:08.
- Found at 16:17:31 by ps; ended at 16:18:08 (kill of pid 2940 alone). My queue (pid 2942, a session of its own) and
  its running job went on untouched; the job that was running then ended as the others.
- Did it hold anybody up? At 15:51:33 and at 16:18:22 no other Python process with a queue script was on the
  machine, my queue never waited for another process with PyTorch (0 waiting lines in its log), and the tree
  experiment's queue, its check, the third experiment's queue and its check had all ended before I began. So by
  what I can see: nobody. A queue that would have been held starts nothing and so leaves no trace I could find;
  I cannot exclude one beyond these looks.
- What I do from here: no command of mine that outlives its own second holds the name of a queue script; the queue
  is not started again together with other work in one command.

## 2026-12-04 16:19:11 UTC  The cell (fast, 5, draw 0, U_s2) will be trained a second time by me, with every threshold
- So that the cell k = 5 at 0.002 has all eighteen curves: my plain record of (fast, 5, draw 0, U_s2), which is the
  builder's record in every field, is moved to verify/runs_plain/ (my own file, in my own folder), and the cell is
  added to the job list as an eighteenth probe. Decided before any probe file was opened.

## 2026-12-04 16:21:21 UTC  My own tables held to planted cases (8 of 8); one wrong expectation of mine on the way
- code/v_tables_planted.py: copies of the builder's 170 records with a known difference put into the Dice of the
  null set's runs (in verify/work, deleted afterwards), read by my tables code: 0.030 above everywhere gives
  'differ' in every cell and 'the draws differ after k labels', with D the builder's D plus 0.030; 0.008 above
  (over W, under the floor) gives no 'differ'; 0.030 at 0.002 alone gives 'it depends on the rate'; a difference
  that changes sign with the draw of the labelled images gives none; one training 0.060 above its sisters gives
  none (W is larger); 0.150 on one validation image gives 'differ' with the mark THIN; nothing planted gives the
  builder's words. 8 of 8 (work/v_tables_planted.json).
- A slip of mine, in the case and not in the code: my first run (16:20:41, 7 of 8) had planted 0.110 on one image
  (0.011 in the mean) and expected 'differ' in every cell; the real D of a cell adds to what is planted, and four
  cells stayed under the floor. The case now plants 0.150.
- Also computed again: the 24 ranges 'without one validation image' of the earlier set's rows (table 5 of the
  answer): 0 differ. And seen on the way: in the EARLIER set too the training of seed 0 ends below the training of
  seed 1 after labels in six cells of six (-0.0005 to -0.0028). With the builder's count for U and null that is
  18 of 18 over three sets, one of them of other eyes: a part of 'what two trainings of one draw lie apart' is a
  fixed mark of the pre-training seed (its first weights and its order of windows), the same in every set.

## 2026-12-04 16:24:33 UTC  THE DRAW OR A THRESHOLD? k = 1 at 0.0003 with every threshold: no difference under any choice of the threshold
- The eighteen trainings of k = 1 at 0.0003 ended 16:24:03 (my queue; one at a time; no other process with
  PyTorch at any look). ALL EIGHTEEN ARE THE BUILDER'S RECORDS IN EVERY FIELD (1,008 values each); with the four
  plain cells that is 22 of the 162 cells trained again, 22 the same. Each curve holds its record's own score at
  the record's threshold (largest difference 0). Read by code/v_probe_read.py (work/v_probe_read_slow_k1.json).
- Null minus U under other choices of the threshold (a description of mine; the validation images have a say in
  some of these, so none of them is a reading):
    as the records (the threshold from the one trained image)      -0.0016 (-0.0018, -0.0033, +0.0002)   W 0.0051
    one threshold for all eighteen runs, 0.10 to 0.60              -0.0001 to -0.0006                    W 0.0044 to 0.0058
    each run at its best threshold on the validation images        -0.0013 (-0.0013, -0.0029, +0.0002)   W 0.0048
    the plain best threshold on the trained image (no pull to 0.5) -0.0005                               W 0.0056
    no threshold: average precision                                -0.0008 (-0.0009, -0.0014, -0.0002)   W 0.0030
    no threshold: soft Dice -0.0004; cross-entropy 0.0000
  UNDER NO CHOICE OF THE THRESHOLD DOES A DIFFERENCE APPEAR; the largest in size is the record's own. And W is
  not made by the threshold: with every run at its best threshold it is 0.0048.
- What a run loses to the threshold that its one labelled image gave it: at most 0.0010 of Dice (mean 0.0003 for
  U, 0.0006 for the null set: 0.0003 of the -0.0016). The rule of the threshold works on one image: a run's
  validation Dice moves by 0.0088 on average (up to 0.0139) between the thresholds 0.15 and 0.50, and the
  thresholds taken (0.15 to 0.40) lie within 0.0010 of each run's best.
- The queue is in the eighteen trainings of k = 5 at 0.002 (since 16:24:03). 23.5 minutes of jobs so far.

## 2026-12-04 16:37:50 UTC  MY QUEUE HAS ENDED; k = 5 at 0.002 with every threshold; all 40 trainings of mine are the builder's records
- The queue's last line (16:36:24): 'queue of the check ended (every job of the list has its result): 42 jobs run in
  this call in 38.7 min; waited 0.0 min for the machine; 38.7 min of jobs in all calls; failed none'. One call,
  15:57:41 to 16:36:24. 42 jobs: 3 plain cells, 1 cell under strace, 1 reading of the eight networks, 1 pre-training
  on simulated pictures, 36 trainings with every threshold. No job gave way, none ran beside another process with
  PyTorch, none passed its time limit; the largest 566 MB (the pre-training), the longest 330 s (the same). 38.7 of
  my 75 minutes. It never waited: no other trainer was on the machine. No process of mine is left.
- 40 TRAININGS OF 39 CELLS (one cell twice), each held against the builder's record of the cell (code/
  v_compare_records.py, work/v_compare_records.txt): 40 OF 40 ARE THE BUILDER'S RECORD IN EVERY FIELD (1,008,
  1,116 or 1,546 values: threshold, the loss of every step, the scores of every validation image on both grids,
  the output check, the SHA-256 of code and addendum). 39 of the 162 cells: k = 1 at 0.0003 (18), k = 5 at 0.002
  (18), and one each at (0.002, 20), (0.0003, 5), (0.0003, 20).
- k = 5 AT 0.002 WITH EVERY THRESHOLD (work/v_probe_read_fast_k5.json; a description):
    as the records                                                 +0.0005 (+0.0008, +0.0002, +0.0005)   W 0.0032
    one threshold for all eighteen runs, 0.10 to 0.60              -0.0003 to +0.0013                    W 0.0036 to 0.0053
    each run at its best threshold on the validation images        +0.0005 (+0.0004, +0.0010, +0.0002)   W 0.0032
    the plain best threshold on the trained images                 +0.0003                               W 0.0027
    no threshold: average precision +0.0002; soft Dice +0.0013; cross-entropy -0.0006
  Again NO DIFFERENCE UNDER ANY CHOICE OF THE THRESHOLD, and W is not the threshold's.
- A side finding for the few-label tables, not for the pair: at k = 5 and 0.002 the harness's rule (of the
  thresholds within 0.002 of the best on the trained images the one nearest 0.5) costs every one of these runs
  Dice: 0.0002 to 0.0073, on average 0.0032 for the runs of U and 0.0032 for those of the null set. The best
  thresholds on the validation images are 0.11 to 0.38, the rule takes 0.30 to 0.50. The cost is the same for both
  draws, so it makes no difference between them; a start that is read against training from scratch (which takes
  0.5 and loses nothing by it, or not: not measured here) carries it. At k = 1 and 0.0003 the cost was 0.0010 at
  most.
- Notes of the coordinator looked for at 16:24:33 and 16:37:01: only the note of 13:57.

## 2026-12-04 16:39:15 UTC  CLOSING ENTRY: THE FINDINGS

**VERDICT: THE READING STANDS WITH LIMITS.** By the rule that was fixed beforehand the word is 'no difference that
can be read' at k = 1, 5 and 20 at both rates, and nothing I tried moves it. Two sentences that the builder built
on it for the owner say more than one pair of draws of one kind of set, read on ten images, can bear (faults B1,
B2). No fault that changes a word or breaks a rule of evidence was found.

### 1. The rules were fixed first: yes
- The addendum's SHA-256 (a1f381ca...) is in all 170 records; the file is read-only, file time 11:45:39. The first
  process of the experiment with PyTorch started 11:51:30 (planted tests, no training), block z 11:52:47, the
  first training 11:53:59 (its record says 11:54:01). No two trainings overlap; the blocks ran in the plan's order.
- Nothing was cut and the rule of the cut never applied: at each of the nine block starts the minutes spent plus the
  block's planned minutes were under 150 (last: 122.2 + 12.4); 136.71 minutes of jobs by my own sum of the job list.
- The builder's list of what changed after a number was seen fits the file times (entry of 16:11). The code that
  makes a number of a run has one version among the records, the files as they lie now. The planted tests (seven
  sections, 166 checks) hold under the present code and addendum by their checksums. That the table maker was not
  changed after 11:50:51 rests on its file time alone; its hash is in no record. My own tables give its numbers.

### 2. The guards: nothing of a test part was opened by what I traced
- fd_guards.py is the first test's file byte for byte. My planted paths and samples: 242 of 242 checks hold, the
  opener of pictures was reached 0 times.
- One training under strace (58,399 calls that name a file, one process): of OCTA-500 it opened the 140 training
  and the 10 validation images with their labels and nothing else; no test number is named in any call; no folder
  of a real set was listed. To be known: the harness's loader asks, for each training and validation number,
  whether a file of that number lies in test/image (150 failed lookups). It names no test file.
- In all 170 records the scored images are exactly 10441 to 10450 on both grids and the trained images are the
  draw of eval/splits.json, all in 10301 to 10440. No network file lies under eval/draws/build (395 files, none
  over 300 KB), and none under eval/ is newer than the addendum.

### 3. The starts are what they are said to be
- The eight files are where the addendum says, with its SHA-256; each gives its record's scores again by my own
  calls (largest difference 0); all eight records: 2,000 steps, 0.002, batch 4, 96 px, 87 and 9 pictures, one thread.
- U AND THE NULL SET ARE THE SAME EYES AND TREES: tested by me on the labels. Dice of the large-vessel label, U
  against null, picture by picture: 0.966 (0.890 to 1.000); between two different eyes of U 0.083; with the null
  label mirrored 0.088. Pictures correlate 0.434 (two acquisitions of one eye of U: 0.878): another bed.
- WHAT THE TWO DRAWS DIFFER IN beside the capillaries: the noise; the traits that the bed generator adds to an eye
  (the tree check's account; not measured by me); 3.4 % of the label (about 280 pixels of 7,100 each way per
  picture); the nine threshold pictures (label fraction 0.0939 against 0.0915; the 87 training pictures 0.0768
  against 0.0770); mean grey 0.3908 against 0.3925; the file names. NOT the caller of the harness: see next.
- ONE PRE-TRAINING MADE AGAIN: the null set, seed 0, through the tree builder's route gives the saved null_s0 bit
  for bit (same tensors, same file SHA-256, same losses, threshold and scores), although the saved one was made by
  the tree check's direct calls. So that start is the network its set and recipe give, and the caller is no
  difference between the draws. The other seven were not made again.
- Not checked by me: that the 24 eyes of the null set are U's leaf by leaf (the tree check's digests); passed on
  as that check's finding. The label test above is what I have.

### 4. The copy of the code: within a cell the saved network is the only thing that differs
- My own diff of the four changed modules against the third experiment's: names, folders, how a start's file and
  record are found, the reading with no label in two forms of the weights. The training cell is the third
  experiment's line for line: the same call train.run_and_score(name, info, net, chosen, chosen, scored, steps,
  lr, seed, extra, init_weights=...). The harness seeds before it builds the network and again before it trains,
  the network has no dropout, the rate of a variant is one number for every start. In the records: within each of
  the 18 groups (rate, k, draw) all nine arms have the same images, seed, steps, rate, batch, window and code.

### 5. The numbers: they are right
- My own tables from the 170 records (written from the addendum's text; held to 8 planted cases of my own):
  719 numbers and words against results.json, 0 differ; the 24 ranges of the earlier set, 0 differ; the 150
  numbers of the first test's table in the addendum from eval/few_dev/runs, 0 differ; 18 of 18 first-test cells
  are that test's records.
- 39 of the 162 cells trained again by my queue (40 trainings): each is the builder's record in every field.
- The reading of every cell by the addendum's rule (null minus U; the three draws of the labelled images; W):
    k = 1,  0.002:  -0.0010 (-0.0007, -0.0034, +0.0011)  W 0.0037  no difference that can be read (signs)
    k = 1,  0.0003: -0.0016 (-0.0018, -0.0033, +0.0002)  W 0.0051  no difference that can be read (signs)
    k = 5,  0.002:  +0.0005 (+0.0008, +0.0002, +0.0005)  W 0.0032  no difference that can be read (not above W; under the floor)
    k = 5,  0.0003: -0.0004 (+0.0002, -0.0001, -0.0013)  W 0.0037  no difference that can be read (signs)
    k = 20, 0.002:  -0.0002 (+0.0002, -0.0009, +0.0001)  W 0.0038  no difference that can be read (signs)
    k = 20, 0.0003: +0.0002 (+0.0011, -0.0004, -0.0002)  W 0.0035  no difference that can be read (signs)
  After 1, 5 and 20 labels: no difference that can be read. No mark, by either way of reading the sentence on
  NEAR. With no label: +0.0041, W_0 0.0034, no word. The wider grid gave no run another threshold (0 of 162).

### 6. Trying to break the reading
- ONE TRAINING, ONE DRAW OF THE LABELLED IMAGES, ONE VALIDATION IMAGE: with any one of the six trainings left out
  |D| is at most 0.0030; with any one draw left out 0.0025; with any one validation image 0.0019. The floor is
  0.010. The low null_s0 at (0.002, 20, draw 1) comes again when trained again. No word moves.
- A THRESHOLD: in the two cells trained again with every threshold (k = 1 at 0.0003, k = 5 at 0.002; 36 runs)
  null minus U stays between -0.0016 and +0.0013 under every choice: the record's rule, one threshold for all
  runs from 0.10 to 0.60, each run at its best threshold on the validation images, the plain best on the trained
  images, and three numbers without a threshold. W is not the threshold's either (0.0048 and 0.0032 with every
  run at its best). With NO label the threshold is a sixth of the difference: +0.0041 becomes +0.0034 with the
  threshold from the 140 real training images (the tree experiment's reading 2, computed again by me, the
  addendum's numbers to the digit) and +0.0034 with each network at its best threshold.
- COULD IT HAVE SEEN ONE? By the rule: nothing under the floor of 0.010, by construction; a difference of 0.013 it
  would have called nearly always. By the scatter of the trainings (three against three, SD between trainings of
  one draw 0.0012 to 0.0021): the 95 % interval of D has a half width of 0.0026 to 0.0047 (pooled; 0.0036 to
  0.0052 by Welch) and reaches no further than 0.0064 (0.0069) from nothing in any cell; a difference it would have
  shown four times in five is 0.0035 to 0.0063. SO: a difference of a point is excluded in every cell; a
  difference of the size seen with no label (0.0041) is not something this experiment sees reliably.
- IS THE NO-LABEL DIFFERENCE GONE? As a level, yes, and that is solid: network by network the validation Dice
  rises from no label to k labels by 0.0036 to 0.0057 more for U's three networks than for the null set's, in
  every cell (pooled p 0.008 to 0.047; Welch 0.008 to 0.051; the same six networks in every cell).
- BUT THE TWO DRAWS ARE STILL TWO STARTS AFTER THE LABELS. (a) On the training side: with the same windows in every
  arm, the networks from the null set end with a lower loss on the labelled images in all six cells (-0.0015 to
  -0.0072; lower in 9 of 9 pairs of one seed in five cells, 8 of 9 in the sixth; p 0.001 to 0.086) and a higher
  Dice on the trained images in 7 or 8 of 9 pairs. (b) Image by image of the validation part the draws differ by
  up to half a point in a pattern that repeats in all six cells (correlation between two cells +0.56 to +0.94)
  and follows the pattern with no label (+0.62 to +0.83); over these ten images it averages to nothing. Two
  trainings of ONE draw differ image by image as much (SD over the images 0.0033 against 0.0022).
- LIKE AGAINST LIKE. The rule holds a difference of two means of three against the largest of six single
  differences. Single against single, the nine differences between a training of null and one of U have a root
  mean square of 0.0014 to 0.0029, the six within a draw 0.0016 to 0.0029: in no cell do trainings of two draws
  lie farther apart than trainings of one (the largest single difference between the draws is above W in four
  cells of six: nine values against six). And BEFORE any label, on the validation images: the masks of two
  networks of the same seed and two draws agree by a Dice of 0.966, those of one draw and two seeds by 0.954 and
  0.957. The seed of the pre-training moves a network more than the re-draw of the bed. The training of seed 0
  ends below that of seed 1 after labels in 18 cases of 18 over three sets, one of other eyes.

### 7. What does not stand, and the faults (A: changes a word or breaks a rule of evidence; B: a statement says
### more than, or other than, its numbers bear; C: small)
- **A: none.**
- **B1. 'A few real labels wash this re-draw out'** (answer, section 9; the summary for the owner). What the
  numbers bear: no difference SHOWN in the validation Dice, to within about 0.4 of a point; the level difference
  of the no-label reading is gone; a difference of a point is excluded, one of the size seen before labels is
  not; and the two draws stay apart on the training loss and image by image. FOR_THE_FINAL_COMPARISON, item 13
  (added 15:33, ten minutes before the answer was written), asks for 'no difference shown', never 'does not
  differ'. Remedy: that wording, with the resolution beside it.
- **B2. 'is not explained away by the draw'** (answer, section 9, point 1) **and 'one draw of each set is enough to
  read a difference of 0.010 or more'** (the returned summary). The addendum's sentence is 'gives no reason
  against'; and the pair is two draws of ONE kind of set (the project's own, label cut by lumen). Every difference
  that the first test READS between two kinds of starts has on one side random curves or the earlier simulator,
  whose sets nobody has drawn again, or is two label rules on one set of pictures. The answer's section 7 names
  this limit ('two starts of one kind'); the paragraph for the owner and the summary do not. Remedy: add 'for a
  set of this kind', and leave item 10 of FOR_THE_FINAL_COMPARISON as it stands (a null set per kind).
- **C1. 'Part of the difference with no label was the threshold'** (answer 6.1): a sixth of it (0.0007 of 0.0041);
  the sentence reads as an explanation of why the difference goes, which the numbers do not carry. Remedy: the
  two numbers.
- **C2. 'the two draws lie nearer to each other than two trainings of one draw do'; 'W is 3.1 to 21 times |D|'**
  (in short; 6.1; the owner's paragraph): a mean of three against the largest of six. What holds is 'no farther';
  the factor means nothing. Remedy: the like-against-like numbers of section 6 above.
- **C3. The rows 'start minus scratch'** (table 4; point 3 for the owner): both sets are read against the SAME three
  from-scratch runs, so 'the same word for both draws' follows from the small D and is no second finding; at
  k = 20 and 0.002 both sets lie 0.0018 and 0.0020 under the floor, where a difference of two thousandths, which
  this experiment cannot resolve, would have changed a word; and at 0.0003 the from-scratch arm is not trained
  out (end loss 0.47 to 0.92 against 0.19 to 0.29 at 0.002), which the answer says only of the three ceilings.
  Remedy: say so beside the table.
- **C4. Small things of record.** The column 'made (UTC)' of the addendum's table 2.3 holds start times for six
  networks and end times for two. The table maker's hash is in no record. The builder's queue raised the weight
  of its scheduling group (-5), which the task did not ask for; the earlier queues did the same, and nothing of
  evidence hangs on it. 'Two pre-trainings on the very same pictures end up to 0.51 of a point apart' holds for
  two SEEDS; the first test's starts all had seed 0, and at one seed the two draws lie at most 0.37 apart.
- What the builder passed on as unverified and is verified now: the label agreement (0.97), the picture
  correlation (0.43), the label fractions, the thresholds with no label, reading 2 of the tree experiment, that
  the caller of the harness does not matter (for one network).

### 8. For the owner, in plain words
The answer of this experiment holds: after one, five or twenty real labelled images, networks that were
pre-trained on two draws of the same simulated eyes score the same on OCTA-500, as far as this experiment can
measure. I computed every table again with my own code (719 numbers and words, all the same), trained 39 of the
162 cells again (each gave the builder's record to the last digit), made one of the eight starting networks again
from its simulated pictures (the saved network, bit for bit, though another program had trained it), saw for
myself that the two draws are the same eyes with the same large vessels and another capillary bed, and watched
every file that one training opened (nothing of a test part). The rules were written before the first training
and nothing was changed afterwards.
Two sentences of the builder's summary say more than that. (1) 'A few labels wash the re-draw out.' The
experiment can tell a difference of about 0.4 of a point from none. It rules out a difference of a point; it
cannot rule out the 0.4 of a point that was there before labels, although that difference in level did shrink
(that much is solid). And the two draws are still two different starts after the labels: the networks from the
second draw fit the labelled images a little better in every cell, and image by image the two differ by up to
half a point in a steady pattern that happens to cancel over these ten validation images. So: 'no difference
shown', not 'washed out'. (2) 'A difference of a point between two simulated starts is not explained by the
draw.' Shown for two draws of ONE kind of set, the project's own. The differences that the first few-label test
reads are against random curves or the other simulator, and nobody has drawn those sets again. The standing rule
(one null set for each kind of set that is compared) should stay as it is.
I agree with the builder's advice to give every start a second pre-training before a second draw, and I can add
why: before any label, a new seed of the pre-training changes what a network marks more than a new capillary bed
does, and after labels single trainings lie as far apart within a draw as between the draws. One seed (0) ended
below another (1) in all 18 cases over three sets, so sets that are compared should be pre-trained with the same
seeds. Two side findings for the few-label tables: with five labels at the rate 0.002 the rule that picks the
threshold costs every pre-trained run a third of a point on average and up to 0.7 (the same for both draws); and
with no label the threshold is only a sixth of what the two draws differ by. The limits are the builder's: one
pair of draws, one test, ten validation images of a provisional copy, one small network, nothing on a test part.
The checker is an AI model too.

### 9. Not checked
- 123 of the 162 cells were not trained again. Seven of the eight saved networks were not made again from their
  pictures. The threshold curves cover two of the six cells.
- That the null set's 24 eyes are U's leaf by leaf (the tree check's digests), and what the bed generator's added
  traits are: not measured by me; my test is the labels and the pictures.
- The builder's planted tests were not run again (their results and checksums were read). One training was traced
  by strace, not all 170 jobs; file access times were not used.
- The third experiment's tables, records and job logs were not opened by me; that the planted cell is that
  experiment's record was not checked again (that it is the first test's record was).
- Why the earlier set's label fraction is higher; anything on ROSE-1, Giarratano, another network, a test part.
- What the threshold rule costs training from scratch, and the rows against scratch altogether, beyond what is
  said under C3.

### 10. My own slips; what I ran; what my folder holds
- Slips: a leftover shell whose text named the priority queue's script lived for 20 minutes beside my queue (found
  and ended, entry of 16:18; by what I can see it held nobody up); one wrong expectation in a planted case of my
  tables (entry of 16:21; the code was right); the budget of my queue raised from 45 to 75 minutes before any
  result of it was read (entry of 16:00), because my jobs ran without the builder's raised group weight.
- What I trained, all through code/vq_queue.py, one job at a time, nice 5, one thread, no other trainer on the
  machine: 40 trainings of cells on real labelled images (no network of them kept: the copied code saves none and
  my two scripts write numbers), one pre-training on simulated pictures alone (kept: work/pretrain/), one reading
  of the eight saved networks. 38.7 minutes of jobs. Chosen by me after the builder's numbers were seen, each
  choice written here before it ran; the looks of sections 6 are descriptions, not readings, and nothing is pooled.
- eval/draws/verify/: log.md (this); addendum.md (a byte copy); code/ (six modules copied unchanged; vq_queue.py,
  v_probe_one.py, v_zero_probe.py, v_pretrain_again.py with PyTorch through the queue; v_tables.py, v_tables_planted.py,
  v_compare_tables.py, v_compare_records.py, v_sets.py, v_starts.py, v_guards.py, v_strace_read.py, v_break.py,
  v_break2.py, v_images.py, v_zero_read.py, v_probe_read.py without); runs/ and runs_plain/ (40 records); probe/
  (36 files of numbers); work/ (the outputs of every script, the job list, the network of the pre-training made
  again); logs/ (queue log, job list, one log per job, the strace of one training). Nothing was written outside
  this folder but one temporary file that a library made in /tmp and deleted at once. Nothing of the builder's or
  of an earlier experiment was changed.
- Notes of the coordinator looked for at this time: only the note of 13:57. No process of mine is running.

## 2026-12-04 16:39:35 UTC  One correction to the closing entry; the check is returned
- Section 3 of the closing entry says the labels of the two draws differ in 'about 280 pixels of 7,100 each way per
  picture'. The 281 and 279 pixels are means over all 96 pictures, whose labels hold some 7,250 pixels on average
  (the nine threshold pictures hold more than the 87 training pictures, for which 7,100 is right). The Dice of
  0.966 is the mean of the 96 pictures and stands.
- Returned to the coordinator: the verdict, the lists and the paragraph for the owner of the closing entry
  (16:39:15). Nothing of mine is running; the folder is as section 10 of the closing entry says.
