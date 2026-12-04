# Stage 2 of the grader experiment: trainings on the relabelled sets (log by the clock, UTC, 3 December 2026)

Folder: octa/grader/runs/ (code/, logs/, out/, log.md). Each entry: question, run, result in numbers, reading.

## 22:10 start
- No NOTE_FROM_THE_COORDINATOR_* file in octa/grader/ (looked at 22:10).
- No runs/ folder before this: a fresh start, not a restart.
- The queue of the transfer experiment (octa/round2/judging/transfer/logs/queue.log) ended at 22:00:46:
  "queue ended: 46 trainings run, 0 failed, 0 jobs without a record"; no queue.lock, no STOP, no PAUSE.
  So it is through (54 of 54), earlier than the 22:30 the task named. Nothing of it is running.
- Machine: 4 processors, load average 6.3; 13 GB of memory free; 11 GB of disk free.

## 22:12 to 22:16 Before the first training: the machine, and two labels of every set read by me
- Q: does any process have PyTorch loaded? Run: /proc/*/maps searched for libtorch (22:12:08). R: none. The transfer
  queue is ended (54 of 54), no g1 record or weights exist in eval/runs_dev or eval/weights (103 records, 95 weights there).
- Q: are the labels what the colleague says, and do they belong to their pictures? Run: code/read_labels.py (my own
  measures, nothing imported from the colleague, the set maker or the harness; no PyTorch) on all 18 sets of
  octa/grader/sets and on the two sets of round 2 that carry the old deep label (r2_units_all_dvc, r2_sprouts_all_dvc);
  two pictures per set: e6305_a1 (training picture, odd seed) and e6324_a2 (validation picture, even seed, mirrored).
  -> out/labels_read.json, out/labels_read.txt. R (picture 1 / picture 2; in brackets the label the same picture had before):
  - g1_units_svc: all 0.442 / 0.441 of the picture (0.467 / 0.480), skeleton 24.5 / 25.3 mm/mm2, stroke 1.83 / 1.77 px;
    thick 0.189 / 0.186 (0.241 / 0.217), 6.5 / 6.7 mm/mm2, stroke 2.94 / 2.82 px; thin 12.5 / 13.1 mm/mm2 (17.9 / 17.1);
    thick or thin 0.244 / 0.246 (0.305 / 0.284).
  - g1_units_dvc: thin 1.45 / 1.43 mm/mm2 (3.23 / 3.49); grown by a pixel 0.046 / 0.049 (0.070 / 0.078).
  - g1_units_inner: large 0.067 / 0.060 (0.064 / 0.050), 2.23 / 2.05 mm/mm2 (2.86 / 2.22), stroke 3.03 / 2.96 px (2.27 / 2.28).
  - g1lumen_units_inner: large 0.083 / 0.064, 3.35 / 2.56 mm/mm2, stroke 2.52 / 2.55 px; the same label lies as well on
    another acquisition of the eye as on its own (z on the label 1.67 / 1.67): one label per eye, as its meta says.
  - sprouts: the same picture (all 0.505 / 0.493; thick 0.179 / 0.174; thin 12.2 / 13.5; deep 1.53 / 1.84; large 0.063 / 0.055).
  - The real training parts by the same measures: Giarratano all 0.434, 26.1 mm/mm2, stroke 1.69 px; ROSE-1 thick 0.157,
    6.21 mm/mm2, 2.57 px; thin 9.99 mm/mm2; thick or thin 0.198; deep 1.12 mm/mm2, grown 0.036; OCTA-500 (every fifth
    training eye) large 0.063, 2.72 mm/mm2, 2.36 px. These are the colleague's numbers to the last digit he gives, so my
    measure and his agree, and his set statistics (means over 96 pictures) agree with my two pictures per set.
  - Every label lies on its own picture: mean grey on the label 0.8 to 1.7 SDs above the picture's mean, on the same
    picture mirrored 0.0 to 0.2, on another acquisition of the same eye a little lower than on its own (e.g. thick 1.41
    against 1.44). All 96 picture files of every g1 set are byte for byte those of the round 2 set named in its meta.
  - Seen on the way, for the reading later: (a) the grey on the label, in SDs of the picture: deep lines grown 0.53 / 0.57
    in g1 against 0.30 / 0.29 under the old label and 0.57 in ROSE-1; superficial lines 1.29 / 1.25 in g1, 0.99 / 0.91 with
    wandering lines, 1.02 in ROSE-1; large 1.69 / 1.70 against 2.03 in OCTA-500 (real large vessels stand higher above their
    picture than rendered ones). (b) the 9 validation pictures (eyes 6323, 6324), on which the harness sets a threshold,
    hold less label than the 87 training pictures in the lumen sets (large 0.067 against 0.083) and more in the deep sets
    (thin 0.014 against 0.011).
  Reading: the sets are as described; nothing stops the trainings.

## 22:16 to 22:20 The queue, the list of jobs, and another training on the machine
- code/run_queue.py: built like the transfer experiment's queue (lock, one job at a time, never beside another process
  with PyTorch, nice -n 5, one thread, no wait for the load, PAUSE / STOP files, the weight of its own scheduling group
  set to -5 as that queue sets it, post steps in the same slot). Differences: the jobs are read from code/jobs.json anew
  before every job; at most 30 trainings are ever started; `--check-sets` runs the harness's `--check-only` for every set
  of the list; and a guard: 5 s and 10 s after every start the queue looks again, and if another process with PyTorch
  has started at the same moment it ends its own child, waits and starts again (two queues that look at the machine in
  the same second would otherwise both start).
- code/make_jobs.py -> code/jobs.json, 30 jobs: A (8) seed 0 of the main set of each label kind on its test, units and
  sprouts; A2 (2) the SAME deep pictures with the label they had before (round 2's r2_<pattern>_all_dvc as it stands,
  under the tags g1old_<pattern>_dvc); B (8) seed 1 of A; C (12) the variants with seed 0.
  Why A2, which the task does not name: the transfer experiment trained the deep sets of the form "loss" only, so there
  is no row for the pictures of g1_*_dvc (form "all") with their old label; without it the deep comparison mixes label
  and form. Why another tag than the set's name: the transfer experiment's report reads every record whose tag begins
  with r2_ and counts them against its 54 planned trainings; a record of mine under such a tag would change its tables.
  Why before seed 1: an early stop should still answer the deep question like for like.
- The transfer experiment's reading code (tlib.py, rescore.py, report.py) copied unchanged to code/transfer_copy/ with
  the checksums of the originals (ORIGINALS.sha256), to be used for the three readings.
- 22:18:02 first start of `--check-sets`: it waited, rightly: pid 13675 has PyTorch loaded. It is a training of another
  session: the verification of the transfer experiment (octa/round2/judging/transfer/verify/retrain.py
  r2_sprouts_loss_inner_large2:octa500_3m:0, started 22:17:31, one training, records in a shadow folder of its own).
  Not stopped, not started beside. I took my waiting check down (my own process) to add the guard, and started
  code/start.sh at 22:19:31: the check of all sets, then, only if every set passes without a warning, the queue.
  It is waiting for the other training to end.

## 22:20 to 22:29 The harness's check, the reading code, and a second wait
- The other session's training ended 22:23:58 (387 s). My check ran from 22:23:55, between that session's short
  PyTorch steps (it waited 6 s, 15 s and 51 s for three of them). By 22:25:57: 8 of 18 sets checked, all exit 0, no
  warning (g1_units_svc and g1_sprouts_svc on giarratano and rose1_svc; g1_*_dvc; g1_*_inner; g1old_*_dvc).
- 22:25:57 the check waits again: pid 16463, `v4_rescore.py` of the verification of the transfer experiment, ONE
  process that reads all 82 networks of that report again (about three a minute by its output folder: until about
  22:53). It has PyTorch loaded all the time, so by the rule nothing of mine that loads PyTorch may start beside it:
  not the rest of the check and no training. Not stopped; waited for. That is about half an hour of the two.
  What it costs: at about 4 minutes a training, some 17 of the 30 trainings can be through by 00:10; the order of
  the list (A, A2, B, then the variants) is kept, and the queue will be left running.
- Meanwhile, without PyTorch: code/rescore_g1.py (the transfer experiment's rescore.py, unchanged, on my records, and a
  reading of my own: what a network marks against what the graders mark: missed label, marks outside the label,
  thick and thin apart, the border frame of ROSE-1; only `--list` could be tried: it loads no PyTorch),
  code/report_g1.py (results.json and tables.md, by the transfer experiment's report.py for the comparisons) and
  code/chart_g1.py (out/chart.png; numbers only; the chart guide's first two colours, checked with its validator).
  The report and the chart were tried on the rows that exist (old labels and the bar): they give the transfer
  experiment's numbers (e.g. r2_units_all_svc on ROSE-1: 0.673 / 0.672 at its threshold, 0.699 / 0.698 at the graders'
  fraction; on its validation part 0.652 / 0.650 and 0.679 / 0.676).

## 22:29 to 22:32 While waiting: planted answers for my reading, and a prediction for Giarratano written down before any training
- Q: does my reading "what a network marks against what the graders mark" give back planted answers? Run:
  code/test_marks.py (labels and marks drawn by the script; no real picture, no PyTorch) -> out/test_marks.json.
  R: 42 of 42 hold. E.g. a label moved by one pixel: missed 1/3, outside 1/3, far outside 0; one bar of three not marked:
  missed 1/3, far missed 1/3; a stroke where nothing is labelled: far outside = its share of the marks; ROSE-1 form: marks
  on thick only -> thick unmarked 0, lines off thick without a mark 1, the border frame's label all missed; deep form: a
  second ring 80 px outside the traced one -> share of marks in the labelled zone = the inner ring's share, cl-prec 0.25;
  the threshold for a marked share of 0.2 of outputs of a known distribution: 0.2000 at 0.84 SD.
- Q: the colleague's first finding (Giarratano's label is a cut of the exported grey at 64), checked with my own lines
  on the TRAINING regions 1 to 21. R: Dice of (grey >= 64) with the label 0.875, marks 0.468, graders 0.434: his numbers.
- Q: can a network trained through this harness use that rule? The harness hands a network every picture standardised
  by its own mean and SD, so a network does not see an absolute grey. Run: cuts at a fixed number of SDs of the region
  on the training regions -> out/giarratano_z_cut_training_regions.json. R: grey 64 lies at -0.11 SD of a region on
  average, but with an SD of 0.22 between regions (-0.28 to +0.64); the best cut in SDs has Dice 0.859 (at -0.11 to -0.12),
  0.853 at -0.01 and 0.851 at 0; the z at which each region's own Dice is best has an SD of 0.21 between regions.
  On the simulated pictures grey 64 lies at -0.01 SD (units; SD 0.04 between pictures) and -0.12 SD (sprouts; 0.06).
  PREDICTION, before the trainings: a network that learns the new label perfectly learns a cut in SDs of the picture and
  can reach about 0.853 (units) and 0.859 (sprouts) on Giarratano's regions, not the 0.875 of the rule itself: no gain
  over the old label on the units pictures (0.855 at its threshold, 0.856 at the graders' fraction), and up to a point
  or two on the sprouts pictures (old: 0.841 / 0.849). What the rule reads (an absolute grey) is taken out by the
  harness's standardisation; the regions' mean grey differs by an SD of 9.8 grey levels between regions.

## 22:32 to 22:34 While waiting: what the pixel scores weigh (training labels only), and two more predictions
- Q: what does ROSE-1 superficial's Dice reward? Run: marks of a known kind scored against gt on the TRAINING pictures
  01 to 25 (numbers only) -> out/rose1_svc_dice_of_planted_marks_training.json. R: marks = thick_gt and NOTHING else:
  Dice 0.884 (thick is 0.795 of gt's pixels, the lines off thick 0.205); thick + every traced line found one pixel beside
  its place: 0.855; thick + every traced line as a stroke of 3 px: 0.786; thick grown by a pixel on every side: 0.725;
  thick shrunk by a pixel: 0.470.
  Reading: by Dice this test is a test of the thick strokes to the pixel. A capillary line that is found but not on the
  traced pixel LOWERS the score (0.884 -> 0.855), and a hand-drawn line lies 0.85 px beside its ridge on average
  (colleague). A stroke a pixel too wide costs 16 points with everything found. So a network at 0.70 can be one that
  finds the right vessels and draws them a pixel off; the test cannot tell that from one that finds the wrong ones.
  The centre-line scores with a tolerance (cl-rec, cl-prec at 3 px, in the records) can.
- The same for the other two mask tests (out/dice_of_planted_strokes_training.json): OCTA-500 large (every fifth
  training eye): label grown by a pixel on every side 0.735, one pixel wider on one side 0.872, moved by a pixel 0.707,
  shrunk 0.479. Giarratano all: 0.735, 0.876, 0.716, 0.349.
- PREDICTIONS, before the trainings:
  (a) OCTA-500: the picture form of large2 on these pictures draws strokes of 3.07 px where the graders draw 2.37
  (+0.7 px) and holds 2.0 mm/mm2 of them where the graders hold 2.8. A network that copies that width loses about
  0.7 x 13 = 9 points to the width alone; with a threshold that thins the strokes less. So g1_*_inner should land under
  the lumen form (strokes 2.57 px; 0.860 to 0.864 on the form "loss"), near the pilot's label on the same pictures
  (0.805 / 0.811 at its threshold, 0.837 at the graders' fraction) or below.
  (b) ROSE-1 superficial: the new label holds less (0.25 of the picture against 0.31; graders 0.198) but its lines are
  exact centre lines, 13.3 mm/mm2 of them; by the numbers above lines cannot raise this Dice. Expect within a point or
  two of the old label (0.673 at its threshold, 0.698 at the graders' fraction), and the stricter variant (0.19 of the
  picture, 8.7 mm/mm2 of lines) above the fitted rule.

## 22:36 The list of jobs changed before any training: both forms of large2 are main sets
- The coordinator's note 2 names "large2 labels on r2_units_all_inner and r2_sprouts_all_inner" as the sets to make for
  OCTA-500. The colleague made both readings of it (large2 read from the picture: g1_*_inner; large2 cut by lumen:
  g1lumen_*_inner). In my first list only the picture form was a main set and the lumen form stood among the variants
  with one seed. That would have left the coordinator's own set, which is also the combination the transfer experiment
  names as not trained (second label rule + slab of both + every capillary), for the end of a queue that has lost half
  an hour. Now (code/make_jobs.py, 30 jobs): A (10) seed 0 of the main sets, the two forms of large2 both among them;
  A2 (2) the old deep label on the same pictures; B (10) seed 1 of A; C (8) variants, units first.
  Left out for it: g1s_sprouts_dvc and g1w_sprouts_svc (and, as before, g1l_sprouts_*).

## 22:40 Still waiting; the order within a block changed (the jobs are the same)
- The other session's `v4_rescore.py` has read 31 of its 82 networks by 22:39 (it slowed to under two a minute), so it
  will hold PyTorch until about 23:05 to 23:10: three quarters of an hour of waiting in all. At about 4.3 minutes a
  job some 14 trainings will be through by 00:10.
- So that a short queue still has every label kind for one pattern before it starts the next, the order WITHIN a
  block is now: units first, then sprouts; within a pattern the deep test and its old-label comparison, OCTA-500 with
  both forms of large2, ROSE-1 superficial, Giarratano (the tests whose outcome is least known first: for Giarratano
  and ROSE-1 superficial the measurements above already say that little can move). Block B (seed 1) in the same order,
  then C. No training had started when this was changed.
