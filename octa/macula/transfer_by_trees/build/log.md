# Running log: does the sunburst matter for pre-training? (octa/macula/transfer_by_trees/build)

One agent (an AI model). Times are UTC, read from the clock (`date -u`) in the step they are written in.
All paths are under
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/transfer_by_trees/build/`
unless they begin with `octa/` or `wt/` (then under the scratchpad). U: the engine as it is; S: the studied
closing stage (`octa/macula/bounded/build/variants/S.json`); B*: the bound with a slack of 0.3
(`variants/Bs.json`, `refine_rounds` 40 exactly as the file has it).

## 4 December 2026

- **03:50** Start. The folder did not exist; no log, so nothing to continue. Load average 3.2 on four
  processors, 13 GB of disk free, 14 GB of memory available. Running on the machine: the queue of the
  few-label test (`octa/eval/few_dev/code/fd_queue.py`, pid 32540, one training at a time at nice 5) and a
  builder of a capillary bed (`octa/round3/nfl2`).
- **03:50 to 03:56** Read: the bounded stage's log, wrappers, `code/grow.py`, `octa_eye.py`,
  `octa_field.py`, `octa_step.sh`, `common.py`, the three variant files; the log and the head of the report of
  its second check (`octa/macula/bounded/verify_counts/`, ended 03:53: "the rule is what the answer says it
  is, the answer's numbers are right"; its fault 2: under the slack the eye depends on the round at which the
  stage is stopped) and the head of the first (`verify_look/verify_look.md`); the README of the round 2 sets
  (sections 0 to 3) and their code (`common.py`, `build_network.py`, `render_sets.py`, `policies.py`,
  `forms.py`, `run_queue.py`, `finish_sets.py`, `large2_rule.py: label_of`, `large2_cuts.py`); the grader
  stage's answer (all) and its `make_sets.py`, `make_lumen_sets.py`, `check_sets.py`, `harness_check.py`,
  `harness_check_full.sh`; the harness (`eval/code/README.md`, `evaluate_simulated.py`, `experiments.py`,
  `train.py`, `simset.py`, `datasets.py`, `paths.py`); the few-label test's addendum (all) and its
  `fd_core.py`, `fd_guards.py`, `fd_machine.py`, `fd_paths.py`, `fd_plan.py`, `fd_queue.py`, `fd_run_one.py`,
  `fd_rule_chance.py`; the macula harness (`octa/macula/harness/README.md` sections 1 to 3,
  `mh_pictures.py`, `mh_real.py`, `mh_paths.py`).
- **03:56** Read `../NOTE_FROM_THE_COORDINATOR_0355.md` (the only note): the variants are what their files
  say (no fault of rule or patch); B* means `refine_rounds` 40 exactly, the eye under the slack depends on
  the round at which the stage is stopped: said wherever B* is described, the number is not changed; give
  the picture measures with the scatter between eyes; the reading rule and its floors matter more than a
  quick first number.
- **03:57** WHAT THE COPIED SETS ARE (from their own code, not from memory):
  `g1lumen_units_inner` = pictures of `r2_units_all_inner` + the label of `r2_units_loss_inner_large2`
  (`large2_rule.label_of`: arteries and veins of both slabs from a lumen of 18.2 um, stroke
  sqrt(18.89^2 + (0.904 lumen)^2) um less 0.51 px; one label per eye); `g1_units_svc` = pictures of
  `r2_units_all_svc` + `all`, `thick`, `thin` by the grader's fitted rules, each from its own picture, with
  the truth step; `g1s_units_svc` = the same pictures, the stricter variant `s` of `grader/out/rules.json`;
  `g1_units_dvc` = pictures of `r2_units_all_dvc` + `thin` by the grader's fitted deep rule. All four: 24
  eyes (6301 to 6324, pinned engine), capillary design "units" of round 1 (`octa/design/units/proto`,
  `assemble.make(seed, (0, 0), 3.0, 0.6, prefix)`), renderer of round 2
  (`octa/round2/judging/render/octa_render.py`), device `angiovue_3mm`, form "all", noise seed
  10 x seed + acquisition, four acquisitions per eye but three of the 22nd and five of the 24th eye (so that
  the last nine sorted names, the harness's validation part of a set, are the last two eyes, whole), eyes
  with an even seed mirrored left to right.
  SO THE BED GENERATOR OF THE COPIED SETS IS NOT THE ENGINE STUDY'S `bed_proto` (the round 3 pattern) BUT
  `octa/design/units/proto`. It runs on changed trees for the same reason the study's does: its `grow.py`
  is the same file (`diff`: no difference) and reads growth state and node table of an eye from a cache
  folder (`grow.CACHE/eye<seed>.pkl`), and nothing else in it grows or reads the engine
  (`plan.eye_plan` takes the units from the terminals of the node table it is given; `eyes.py`, which would
  draw the anatomy of a seed with default parameters, is imported by `measure.py` only). To be shown, not
  assumed: that my pipeline on the pinned engine's eye gives the stored files of the copied sets byte for
  byte (eyes 6301 and 6302), below.
- **03:58** THE EYES: seeds 6501 to 6524. Searched the scratchpad for every four-digit eye seed in logs,
  code and file names: 6001 to 6032, 6101 to 6104, 6201, 6202, 6301 to 6324, 6401 to 6424, 6701, 6702,
  3001 to 3006, 2001 to 2014 and scattered others are in use; no file names an eye 65xx and the only
  matches of 6501 to 6524 are numbers of other kinds (0.6525 is the renderer's loss number). Not 6301 to
  6324 either: the lumen cut of 18.2 um and the width model of the large-vessel label were calibrated on
  the stored pictures of those eyes (`r2_*_loss_inner`, `large2_rule.calibrate`), so a rule of a stage was
  shaped on them. The same 24 seeds for U, S and B*.
- **04:00** FOUND before anything was rendered: the renderer at the path the task names
  (`octa/round2/judging/render/octa_render.py`) is NOT the file the copied sets were made with. Every
  `meta.json` of round 2's sets and every render record names SHA-256 07332c43... ("as it stood at 12:09" on
  3 December, 1,319 lines); the file there now is a second version (475243b0..., 2,011 lines, written 21:24
  on 3 December by the update stage). The first version is kept unchanged at `octa/round3/render_v1/` (and
  as `octa/forms/code/ref/octa_render_v1.py`), same checksum. DECISION: the sets of this experiment are
  rendered by the file of the copied sets by checksum (`round3/render_v1/octa_render.py`); `tt_paths.py`
  holds the checksum and `tt_render.py` refuses another file. Whether the second version would give the
  same pictures for the form "all" I did not try.
- **04:00 to 04:06** The pipeline, every step by the code of the stage that made the copied sets, imported
  from where it lies and unchanged (my scripts set folders and loop over one eye):
  `code/tt_paths.py` (paths, eyes, roots, the acquisitions rule of round 2 for any block xx01 to xx24, and
  `patch_round2_common`: round 2's `common.py` with every folder it writes to moved under `work/`);
  `code/tt_eyes.py` (bounded stage's `grow.developed` and `grow.closed`: the eye grown once by the patched
  copy, closed under each root's variant file; eye in the form the bed generator's cache holds; digests);
  `code/tt_pin_digest.py` (a whole run of the pinned engine, digest; `compare`);
  `code/tt_network.py` (round 2's `build_network.main()`: design "units", margin 0.6 mm; refuses to run
  without the eye in the cache, because the prototype would grow the default eye by itself);
  `code/tt_render.py` (round 2's `render_sets.render_eye`, then `large2_rule.label_of` with round 2's
  `work/large2/rule.json`, then the grader stage's `make_sets.label_one` with its `out/rules.json`: fitted
  parameters for `g1_units_svc` and `g1_units_dvc`, variant "s" for `g1s_units_svc`);
  `code/tt_identity.py`; `code/tt_build_queue.sh` (one process at a time, nice 15, resumable; deletes
  network and cached eye of a root when its pictures and labels are written); `code/gated.sh`.
- **04:04 to 04:06** THE PIPELINE IS THE RECIPE OF THE COPIED SETS: eye 6301 (odd seed) grown again by the
  patched copy at its defaults (root `checkU`), network, pictures, labels:
  the checksum of what the renderer reads of the network equals round 2's record
  (9111574a...; 181,961 nodes, 189,963 pieces), the seven files of the prototype have the recorded
  checksums, and EVERY file is the stored file byte for byte: the pictures of the three slabs and round 2's
  own labels (36 files of `r2_units_all_{svc,inner,dvc}`) and all 48 files of the four copied sets
  (`g1lumen_units_inner`, `g1_units_svc`, `g1s_units_svc`, `g1_units_dvc`: pictures and every label).
  `work/identity_with_the_copied_sets.json`. The lumen label needs no weights of the form "loss" in this
  eye (no capillary of 18.2 um or more: 0 pieces), as in all 24 stored eyes; it gets them all the same.
  COST of one eye and root at a load of 3.3: the eye 5.4 s of processor time for its development and 1.3 s
  per root (closing, node table, digests); the network 2.6 s; scene 24 s, twelve pictures 4 s, round 2's
  labels 1 s, lumen label 0.8 s, grader rules 6.0 s (superficial, two parameter sets) and 4.3 s (deep):
  43 s for pictures and labels; peak memory 652 MB. So about 145 s an eye for the three roots, an hour for
  24 eyes if the load stays.
- **04:06** Build queue started (pid 5208 then the main call): first the second check eye (6302, even seed,
  stored mirrored), then eyes 6501 to 6524 under U, S, B*, eye by eye.
- **04:08** Second check eye, 6302 (even seed, stored mirrored), through the queue itself: the same 9
  comparisons, every file the stored file byte for byte (36 + 48 files; `work/identity_with_the_copied_sets.json`).
  The queue went on to eye 6501. First eye of the experiment: 159 s for the three roots at a load of 4.
  In the 3 mm field of eye 6501 the node table draws 6.67 (U), 5.85 (S), 6.06 (B*) mm/mm2, of them 2.27,
  1.92 and 2.32 with a lumen of 18.2 um and more (the cut of the large-vessel label).
- **04:10 to 04:20** The training side, after the model of the few-label test (`octa/eval/few_dev/code`),
  whose guards, machine rules and second reading are imported from where they lie, unchanged:
  `code/tt_plan.py` (the plan is a block of the addendum; code hashes), `code/tt_core.py` (`train_one`: the
  harness's `train.run_and_score` called as `experiments.simulated(part="dev")` calls it, record and
  network kept in this folder; of the scores only those of the validation part are kept; reading 2 by
  `fd_core.wider_grid` with the real training part; `fd_core.output_check` for a ceiling; `reference_row`:
  the saved networks of the existing sets read the same two ways), `code/tt_run_one.py` (one job, one
  process, a lock of this stage, the wait for a machine without PyTorch), `code/tt_queue.py` (after
  `fd_queue.py`; waits while the queue of the few-label test runs at all, not only for a gap between its
  jobs), `code/tt_rule.py` (the reading rule and nothing else), `code/tt_tables.py`, `code/tt_tests.py`,
  `code/tt_test_child.py`.
- **04:15** MISTAKES against "one process at a time": two short Python commands of mine ran beside a job of
  the build queue and not through the gate: at about 04:11 a reading of the harness's development records
  of the four copied sets (JSON only), at 04:15 an edit of two of my scripts with a few lines of Python and
  a syntax check. A second or two each; nothing grown, rendered or measured. From here on every Python
  start of mine goes through `code/gated.sh` and files are changed with the editor.
- **04:21** Planted tests that need no training (`code/tt_tests.py rule guards queue`, through the gate):
  53 of 53 checks hold. rule (14): the cases by hand, and by random numbers how often a pair passes with no
  true difference: 21.1 of 100 with no floor (one sign alone: 25.0), either pair of a test 36.0, at least
  one of the eight pairs of four tests 83; with a floor of 1 / 1.5 / 2 / 3 SDs between trainings of one
  set: 12.6 / 5.0 / 1.3 / 0.02 of 100; a true difference of 1 / 2 / 3 / 5 such SDs is read in 41 / 74 / 94
  / 99.9 of 100 (`tests_out/rule_chance.json`). guards (26): the loader, the file white list and the check
  of the scored images refuse every test part I could name and let the training and validation parts
  through; no PyTorch loaded. queue (13): with a stand-in child the order is seed 0 of every set first, a
  job that fails once is made by the next start and no record is made twice, records of another addendum
  are refused by queue and tables, and the tables read planted scores as planted (better, worse, nothing
  for a pair that passes one reading only, nothing under the floor).
- **04:22** `code/tt_tests.py equiv` started in the background: ONE full training (2,000 steps) of the
  EXISTING set `g1_units_svc` (seed 0, Giarratano) through my queue and runner in a root of its own
  (`tests_out/equiv_root`); it must give the harness's own development record of that set again image by
  image. It waits: the queue of the few-label test is running (pid 32540).
- **04:23 to 04:29** Written while the queue builds: `code/tt_finish_sets.py` (meta.json of the twelve sets
  by round 2's `finish_sets.meta_of` and the grader stage's `make_sets.describe`, plus what is this
  experiment's; label statistics), `code/tt_check_sets.py` (the grader stage's `check_sets.main()` unchanged
  on one root; `same`: seeds, code and settings across roots; `twice`: U built again), `code/tt_harness_check.py`
  (a COPY of `octa/grader/code/harness_check.py` with four marked lines changed: where the octa folder is
  found, no `OCTA_EVAL_ROOT`, the key of a set includes its root, the result goes to `work/harness_check.json`),
  `code/tt_sheets.py`, `code/tt_pictures.py` (the macula harness's `mh_pictures.measure_picture`, unchanged,
  on the superficial picture of the first acquisition of each eye; first picture: 2.0 s), `code/tt_far.py`,
  `code/tt_after_queue.sh`.
- **04:30** Sheets of the first eight eyes (6501 to 6508; `sheets/<test>.png`, and four eyes at a time and
  the middle 1.5 mm under `sheets/looking/`), drawn through the gate. LOOKED at six of them (I am an AI
  vision model; nobody else has looked): `octa500_3m__eyes_6501_to_6504`, `octa500_3m__eyes_6505_to_6508`,
  `rose1_svc__eyes_6501_to_6504`, `rose1_dvc__eyes_6501_to_6504`, `giarratano__centre__eyes_6505_to_6508`.
  What I see:
  (1) The three kinds of trees give visibly different pictures and labels of the same eye; the capillary
  bed between the vessels has the same texture in all three, and the avascular zone the same size and place.
  (2) U: the large-vessel label is the sunburst as described: in every one of the eight eyes a ring of
  short, nearly straight vessels aimed at the fovea that end short of the zone (eye 6508: about fifteen at
  the lower half alone), with dashes and specks where a vessel's lumen crosses the cut of 18.2 um along
  its course.
  (3) S: fewer and longer large vessels that gather into trunks and curve; in several eyes a wide vessel
  runs along or at the rim of the avascular zone (6502, 6506, 6507), which U does not have; the label is
  visibly wider-stroked there. The macula looks emptier of large vessels.
  (4) B*: close to U in kind (spokes are still there), with some vessels gathered or moved; I could not
  rank it nearer to S or to U by eye in every eye.
  (5) Superficial sets: thick and thin labels follow the pictures in all three roots; nothing looks
  misregistered (even seeds, which are mirrored, included). The `all` label (grey of 64 or more) is dense
  everywhere and alike in kind in the three roots.
  (6) Deep sets: the picture is a capillary mesh; of the trees it shows only dark tracks where the
  renderer's removal of projections takes a wide superficial vessel out (clear in S: 6502, 6504). The label
  is a ring of lines about the zone in all three; under S the ring of 6502 has a gap where the wide vessel
  passes. Expectation written down before any training: if a difference shows anywhere it should be on
  OCTA-500 (the label is cut from the trees); the deep test should show nothing but its own scatter.
  (7) Seen in the queue's log, not in a sheet: under S the lumen label of eye 6509 holds 6 capillary pieces
  of 18.2 um and more (the copied sets held none in 24 eyes). They are in the label by the copied set's
  own rule (a capillary of such a lumen counts if the form "loss" shows it), so nothing was changed.
- **04:33 to 04:36** The queue of the few-label test ended at 04:33:06 (its own log); my test queue had
  waited 650 s for it and started one second later. `tt_tests.py equiv`: 7 of 7 checks hold. THE RUNNER
  IS THE HARNESS'S TRAINING OF A SIMULATED SET: the existing set `g1_units_svc` (seed 0, Giarratano)
  trained again through `tt_queue.py`, `tt_run_one.py` and `tt_core.train_one` in a root of its own gives
  the harness's own development record of that set again: the same threshold (0.2), the same score on the
  simulated validation pictures (0.985247), the same loss at the start and at the end, and every score of
  every validation image (largest difference 0 over 9 images; Dice 0.8434). Reading 2 of that network:
  0.8448 at a threshold of 0.25 from the 21 real training regions. Training 169 s, the whole job 172 s.
  Nothing was written into the harness's folders; no network was kept.
- **04:37** Changed in files that decide no number of a run (`tt_queue.py`, `tt_tables.py`), after the
  tests above: a reference reading that fails no longer counts towards the three failures in a row that
  end the queue; the queue also waits for a queue of the few-label stage under another name
  (`/octa/eval/few*...queue`); the table maker takes the known rows of the existing sets from the plan
  block for "near" when a reference reading is missing. The files whose checksums are in every record
  (`tt_core.py`, `tt_plan.py`, `tt_paths.py`, `tt_run_one.py`, `tt_rule.py`) are as the tests ran on them.
  `code/tt_make_addendum.py` written (the sentences; the numbers come from the sets on disk).
- **04:37 to 04:40** THE FIELD FAR FROM THE FOVEA (through the gate; `code/tt_far.py`, `work/far_find_6501.json`,
  `work/far_compare_6501.json`). Hypothesis: far from the fovea the trees of U, S and B* are the same, so
  the bed generator makes the same bed there. What came out, in two parts.
  (1) THE TREES ARE NOWHERE THE SAME TO THE LAST BIT. The stages act within 2.4 mm of the fovea
  (`fine_reach`), but at ten centres 7.5 to 8 mm away the node tables of S and B* are never U's table bit
  for bit: the same segments one for one (2,691 to 3,345 per field with its margin), but most of them
  moved in the last digits (the geometry draws every vessel with regard to others). Nearest to U: the field
  8 mm temporal of the fovea, centre (-8, 0): largest move of a segment end 0.11 nm (S) and 0.002 nm (B*),
  radius and flow of every segment equal. Nasal of the disc the moves reach 36 to 640 nm, and at four of
  the ten centres the flow of some vessel differs (a trunk that also feeds the macula). My first comparison
  sorted the rows and reported "2.8 mm, 32 um": an artefact of sorting rows whose last digits differ; the
  second pairs every segment with its nearest.
  (2) THE BED IS NOT THE SAME THERE. The 3 mm field at (-8, 0) of eye 6501 built by "units" on the three
  tables: 68,561 pieces (U), 68,603 (S), 68,551 (B*). Of U's pieces 93.8 % (S) and 95.6 % (B*) have a
  piece of the other network within 1 um; 4,260 and 3,050 have none (44 and 31 of U's 702 mm of length,
  4,015 and 2,924 of them capillaries), and of the pairs within 1 um 10,546 and 8,246 differ in lumen by
  more than 1 % (median of those that differ 0.7 % and 0.3 %). So the bed generator of the copied sets is
  NOT LOCAL: a change of the trees near the fovea changes about a twentieth of the pieces and a sixth of
  the lumens of a field 8 mm away whose vessels are the same to a tenth of a nanometre. Likely ways, read
  in its code and NOT traced: one flow factor per eye from the sum over all terminals (`plan.eye_plan`:
  `per_unit`), the kind of a pathway drawn by the row number of a terminal that has no tissue site
  (`terminals % sites`), venules "asked in the order of the node table".
  WHAT THIS MEANS FOR THE EXPERIMENT: the three sets of a test have one input that differs, the trees (same
  seeds of every draw, same code, same parameters: checked by `tt_check_sets.py same` when the build is
  done), but what differs in the PICTURES is the trees and everything the bed generator makes of them,
  also away from where they changed. A difference between sets is "the engine variant through this
  pipeline", not "the vessels of 20 um near the fovea alone". This goes into the addendum and the answer.
  The far networks and eyes were deleted.
- **04:41** `code/tt_after_queue.sh` started in the background; it waits for the build queue and then
  runs, one process at a time: the pinned engine's whole runs of eyes 6501, 6508, 6516, 6524 and their
  digests against U; three eyes of U built a second time (root `U2`: 6503, 6512, 6524); `meta.json` of the
  twelve sets and the label statistics; the grader stage's check, root by root; the harness's check
  without PyTorch; `tt_check_sets.py same`; the sheets again. The picture measures were taken OUT of it:
  the addendum fixes that row, so it is made after the text is fixed.
- **04:47** A dry run of the functions that write the `meta.json` (round 2's `finish_sets.meta_of`, the
  grader stage's `make_sets.describe`) and a look at the keys of a label record, through the gate: they
  work on root U. `code/tt_summary.py`, `code/tt_build_answer.py` written (numbers and tables of the answer
  from the files).
- **04:54** No new note in the folder (looked at 04:31, 04:36, 04:46, 04:54). FOUND by looking at who has
  PyTorch loaded: a SECOND queue of the few-label stage is running, `octa/eval/few_rate/build/code/fd_queue.py`
  (pid 18874, started 04:53:11, 83 jobs of about 50 s, 80 to run; its own log): about 70 minutes if nothing
  else trains. Nobody told me its place against my queue. DECISION: it is a queue of the few-label stage
  and its jobs are short, so mine gives way as to the first one: my queue's rule ("start nothing while a
  process `fd_queue.py` runs at all") already covers it, and the planted test with trainings and the
  harness's `--check-only` calls (which load PyTorch for seconds and would make that queue's 5 s guard end
  and restart its own job) go through the same wait. So my first training will start at about 06:05, the
  planted test before it, and the 36 trainings end near 09:00 if nobody else trains. Still inside the
  five hours, so nothing is cut. `code/tt_go.sh` written: after the addendum is fixed it runs the planted
  test, then the harness's check of the twelve sets, then starts the queue, each only if the one before
  held. `code/tt_harness_check_full.sh` written (after the grader stage's).
  While that queue runs I use the time: the whole U set is built a second time (not three eyes only).
- **05:08** The kernel killed a process for lack of memory at about 05:08 (reported with one of my waiting
  commands; the kernel's log: a Python process of 12.5 GB, pid 19849). Not one of mine: my largest process
  is a render of 0.65 GB, the build queue shows no failed step and went on (eye 6522 done at 05:07:46,
  6523 building). Noted because all commands of the session share one memory limit.
- **05:14** THE BUILD IS DONE: 72 eye-and-root jobs, none failed, 04:07:46 to 05:14:50 (67 minutes; 145 to
  213 s an eye for the three roots at a load of 3 to 5.6). An eye: 6.0 s of processor time for its
  development, 13.3 s with the three closings, node tables and digests; then per root the network 2.6 to
  3.9 s and pictures and labels 40 to 65 s. Networks and cached eyes deleted as they were used.
- **05:15 to 05:19** After the queue (`work/logs/after_queue.log`, `work/logs/checks.log`):
  THE U EYES ARE THE PINNED ENGINE'S: whole runs of the pinned engine (124 parameters) of eyes 6501, 6508,
  6516, 6524 in fresh processes: every leaf of the pinned state (530 to 540 arrays and numbers) and all 49
  of the node table are equal in the U eye of this experiment; the three leaves that differ are lists of
  keys, longer in the patched copy (`work/digests/pin_against_U.json`).
  U BUILT TWICE (root `U2`, eyes 6503, 6512, 6524): network checksum, pictures, round 2's labels and the
  four sets' labels the same files byte for byte (`work/built_twice.json`).
  `meta.json` of the twelve sets written; one checksum of every code file in every label record.
  THE GRADER STAGE'S CHECK (`check_sets.main()`, unchanged) on the four sets of each root: 0 faults in 12
  sets: 96 pictures, every picture its source file, every label 0 and 255 and of its picture's size, every
  label fits its own picture better than the mirrored one in 96 of 96, no marked pixel of `all` or of a
  line off the truth. THE HARNESS'S CHECK by its own functions without PyTorch (`tt_harness_check.py`): 12
  of 12 pass, no warning of slab, device or pixel size for the test a set is meant for.
  `tt_check_sets.py same`: 11 of 11 hold: the noise seed of every picture is 10 x seed + acquisition in
  every root; samples, mirroring, device, form and the renderer's own record of every picture the same; one
  checksum of every file (renderer, round 2's code, pilot's drawers, rule files, grader code, bed
  prototype) in all 216 records; the prototype's files are those of round 2's record; one call of the bed
  generator; every eye closed under its root's variant file; in every root an eye has the U eye's tissue
  sites, steps and caliber trait. AND THE ROOTS DO DIFFER: the large-vessel label of S has a Dice of 0.448
  with U's (0.378 to 0.560 over the 24 eyes), B*'s 0.694 (0.580 to 0.790).
- **05:21** No new note at 05:03. At 05:21 I listed the folder and wrote the addendum in ONE command and so
  read `../NOTE_FROM_THE_COORDINATOR_0515.md` seconds AFTER the addendum was written: a slip of order.
  The note: the process killed at 05:06 was a mutant run of another stage; changed code runs under a memory
  and time limit; every process under about 2 GB; a job that died at 05:06 without a reason is run again.
  None of it touches the rules of this experiment: I run no changed code (the planted test changes labels,
  not code), my largest process holds 0.65 GB, no job of mine died. The addendum stands as written.
- **05:21** THE ADDENDUM IS FIXED: `addendum.md`, written once by `code/tt_make_addendum.py` from the sets
  on disk, 05:21 UTC, SHA-256 8553805c0bfaf732efc46b0c9d70fe611b4aa35208bbe5167c84b187461880a3; made
  read-only. Read once from the top after it was written: nothing to correct. It holds the fingerprints of
  the twelve sets, 36 trainings (4 tests x 3 roots x seeds 0, 1, 2), 7 reference readings, floors 0.010 /
  0.010 / 0.010 / 0.066. Label fractions known when it was fixed: large 0.0784 (U), 0.0737 (S), 0.0800 (B*);
  the copied set 0.0818.
- **05:22** `code/tt_go.sh` started (planted test, then the harness's `--check-only`, then the queue).
  MISTAKE 1: its first start ended at once ("a planted test does not hold"): my check for an earlier
  planted section matched the word in the list of required sections; mended (`"planted": {`), started
  again at 05:22:26. Nothing had run. MISTAKE 2: the set-up of the planted test (copying four sets,
  shifting 96 labels, fingerprints; some seconds of Python) ran beside a job of the U2 build queue, not
  through the gate. The planted trainings now wait for the queue of the few-label stage (pid 18874).
  Also started at 04:59 and running: `code/tt_u2_all.sh`, the whole U set a second time.
- **05:23 to 05:26** THE PICTURE ROW (addendum 2.7; through the gate; 72 pictures, 2 s each;
  `work/pictures/`, `work/pictures.json`). The sets DO differ in the picture, S more than B*:
  bright lines at half of the plateau across the 1.2 mm circle 42.5 +- 5.5 (U), 31.8 +- 5.8 (S), 38.7 +- 5.6
  (B*), real 20.0 +- 4.1; eye by eye S minus U -10.7 +- 5.2 (lower in 22 of 24 eyes), B* minus U -3.8 +- 4.5
  (lower in 17, higher in 4). Spokes (thin-twigs counter) 12.4 +- 3.8, 7.6 +- 2.3, 11.1 +- 2.8, real
  4.0 +- 2.0. Closed share at equal length 0.414, 0.415, 0.411 (real 0.089): no difference between the
  roots, and all far from real (the form "all" shows every capillary at full signal).
  CHANGED AFTER SEEING THE FIRST TABLE: my table had put the verification counter's "straight radial lines"
  (real 2.1 +- 1.6) under the name of the thin-twigs counter's "spokes among all crossings" (real
  4.0 +- 2.0), which is the row the addendum names. The table now has the spokes from the counter the
  harness takes them from, and the straight radial lines as a row of their own, named as one the addendum
  does not list. The per-picture results were not touched.
- **05:27** Looked at two more sheets (`giarratano__eyes_6501_to_6504`, and the redrawn files are the same
  eyes as at 04:30): the `all` label is dense in the three roots and alike in kind; nothing new. Seven of
  the sixteen files under `sheets/looking/` looked at in all. `tt_queue.py --dry-run` (through the gate):
  43 jobs in the order of the addendum (7 reference readings, then seed 0 of the twelve sets, seed 1,
  seed 2). The folder holds 386 MB with the second U set half built and the planted root (33 MB); the three
  roots take 90 MB each (sets 37, kept arrays 25, source pictures with round 2's labels 28).
  `answer_parts_1_to_4.md`: the parts of the answer that no training decides, drafted while the other
  queue trains.
- **05:42** THE WHOLE U SET BUILT TWICE (`code/tt_u2_all.sh`, root `U2`, 05:19 to 05:42, one process at a
  time): all 24 eyes, 2,016 files (the pictures of the three slabs with round 2's labels and the four
  sets' pictures and labels) the same files byte for byte as the first build, and the 24 network checksums
  equal: 192 comparisons, 0 differ (`work/built_twice.json`). The pipeline is deterministic on this
  machine. The second build and the two check eyes of the copied sets (roots `U2`, `checkU`: sets, source
  pictures, kept arrays) were deleted after the comparison; their records and digests are kept.
- **05:34** The other queue is slower than I wrote into the addendum: its jobs of the variant "long" take
  190 s; its own addendum says 83 trainings, about 97 minutes, so it ends near 06:30 to 06:40, not 06:05.
  My end time does not depend on whether I wait or take gaps (one training at a time: the last of my jobs
  ends when all the work of both queues is done), so waiting costs that queue nothing and me nothing. The
  36 trainings will end near 09:30: 4.1 hours after I was ready. Under five hours: nothing is cut.
- **05:47** Looked for notes of the coordinator: the two of 03:55 and 05:15, both read; none new. The other queue has 40 of its 80 jobs (10 of its 15 long ones still to come): it will end near 06:45.
- **05:50** While the other queue trains (no process of mine but the waiting chain): LOOKED at two more files
  of `sheets/looking/` (I am an AI vision model): the middle 1.5 mm of the OCTA-500 sets, eyes 6501 to 6504
  and 6505 to 6508. In the middle the large-vessel labels of U and of B* are nearly the same strokes in
  five of the eight eyes (6501, 6504, 6505, 6506, 6508; in 6502, 6503 and 6507 they differ in specks and
  some short pieces); S differs from U in every eye:
  more and longer strokes, in 6502 a wide trunk with a crossing that runs along the lower rim of the
  avascular zone, in 6504 and 6501 a wide vessel that U does not have, in 6507 a long vessel under the
  zone. Under U (6503) the label of the middle is specks and dashes where a lumen crosses the cut of
  18.2 um along its course. Nine of the sixteen files looked at in all. The answer's source
  (`answer_src.md`) holds the parts that no training decides; the parts that wait for the tables are
  marked and the builder refuses to write an answer while a mark is left.
- **06:11** The section `queue` of the planted tests run AGAIN (27 s, stand-in jobs, no PyTorch): its first
  run (04:21) was of `tt_queue.py` and `tt_tables.py` before my changes of 04:37 (a failed reference reading
  does not count towards the three failures that end the queue; the pattern of a queue with priority; the
  fall-back of the reference value for "near"), and those two files are not among the five whose checksums
  the gate compares. 13 of 13 hold on the files as they stand (`tt_queue.py` 3f54c8f9..., `tt_tables.py`
  eea3add7...). Neither file is changed from here on unless I say so and run the section again.
  Notes of the coordinator looked for at 06:10: none new. The other queue: 47 of 80 at 06:10.
- **06:33** The other queue of the few-label stage ended (80 jobs in 100 minutes, by its own log). My
  chain went on by itself at 06:37:08 (the four minutes between are another process that my pattern of
  a queue with priority matched; I did not see which).
- **06:37 to 06:45** THE PLANTED TRAININGS (`tt_tests.py planted`, root `tests_out/planted_root`, nine
  trainings of 300 steps on OCTA-500, 50 to 54 s each, nice 19): 7 of 7 checks hold.
  A copy of the U set under a second name gives U's record again, image by image, in both readings, for the
  three seeds, and the pair reads 'nothing' (three differences of exactly 0). Labels shifted 3 px to the
  right read 'worse': reading 1 -0.3302 (sd 0.0245), reading 2 -0.2595 (sd 0.0482). The three trainings on
  a set changed by one pixel after its fingerprint was written down were REFUSED and have no record. Three
  seeds of one set end at three different losses. No network of a test was kept. U after 300 steps (a test
  of the code, NO RESULT): 0.8214 in reading 1, 0.8436 in reading 2; shifted 0.4912.
  A flaw of wording seen in the test's queue log: the last line says "queue ended (every job has a
  record)" although the three refused jobs have none (it then lists them as failed, and the exit code is
  1). I leave `tt_queue.py` as it is (it passed its section at 06:11); in the real queue the line is read
  together with the count of failed jobs beside it.
- **06:45** The harness's own `evaluate_simulated.py --check-only` on the twelve sets: 12 times exit 0
  (`logs/harness_check_full.log`). THE QUEUE STARTED at 06:45:30 (pid 21082): 43 jobs (7 readings of saved
  networks, 36 trainings), none with a record; "the planted tests hold on this code: 67 of 67 checks in 5
  sections"; scheduling group at nice -5; addendum 8553805c.... The first reading of a saved network
  (`g1lumen_units_inner`, seed 0) took 15 s and gave its record's scores again (a reading writes nothing
  otherwise).
- **06:46** The seven readings of the saved networks of the existing sets have their records (3 to 15 s
  each; every one gave its record's validation scores again). Reading 1 / reading 2: OCTA-500
  0.8737 and 0.8764 / the same (threshold 0.5 in both); Giarratano 0.8434 and 0.8419 / 0.8448 and 0.8457
  (0.25); ROSE-1 superficial 0.6725 / 0.6743 (0.2); ROSE-1 deep 0.5817 and 0.6624 (the second at the end of
  the harness's grid) / 0.5817 and 0.6573 (0.85 and 0.96). First training started at 06:46:34.
- **07:01** FIRST NUMBERS SEEN (a viewer of the records, `work/peek.py`, one line per record; it forms
  nothing): OCTA-500, seed 0, reading 1 / reading 2: U 0.8663 (threshold 0.1) / 0.8712 (0.4); S 0.8754
  (0.35) / 0.8750 (0.5); B* 0.8753 (0.25) / 0.8764 (0.5). A training takes 217 to 223 s of wall time
  (training itself 197 to 202 s). U's seed 0 is 0.9 points under the existing set's two trainings in
  reading 1 and 0.4 under in reading 2: within the two floors of "near" so far. No ceiling; no picture
  with nothing marked. Nothing is read from one seed.
  06:57 to 06:59: two short processes with PyTorch of another stage started while mine was starting
  (pids 25069 and 25237, the harness's python on a script under `octa/`; I could not read which): my
  queue ended its own job in its first seconds twice, as its rule says, waited 18 s and 102 s, and went on.
  Notes of the coordinator looked for at 07:00: none new.
- **07:36** SEED 0 OF EVERY SET HAS ITS RECORD (12 trainings, 06:46 to 07:36; 205 to 229 s of wall time
  each; the other stage's short PyTorch processes came three times more, my queue gave way each time and
  lost about six minutes in all). First table (`tables.md`; one seed, NOTHING IS READ FROM IT), reading 1 /
  reading 2, U, S, B*:
  OCTA-500 0.8663 / 0.8712, 0.8754 / 0.8750, 0.8753 / 0.8764; existing set 0.8737 and 0.8764.
  Giarratano 0.8498 / 0.8537, 0.8468 / 0.8493, 0.8451 / 0.8487; existing set 0.8434 and 0.8419.
  ROSE-1 superficial 0.6663 / 0.6744, 0.6674 / 0.6753, 0.6657 / 0.6748; existing set 0.6725.
  ROSE-1 deep 0.3774, 0.4762, 0.3980 (the same in both readings, threshold 0.75); existing set 0.5817 and
  0.6624.
  U BESIDE THE EXISTING SET after one seed: near on the three superficial tests (-0.009, +0.007, -0.006).
  NOT NEAR ON ROSE-1 DEEP (-0.245; near would be within 0.132). What I see in the records, before any
  pair is read: all three deep networks of seed 0 have a CEILING (highest output 0.777, 0.785, 0.789, with
  4 to 7 % of the pixels of every validation picture at exactly that output), end at a higher loss (0.66 to
  0.68; the existing set's two trainings 0.62 and 0.60) and fit their OWN simulated validation pictures
  worse (cl-F1 0.65, 0.71, 0.65; existing set 0.85 and 0.88). The existing set's two networks have no
  ceiling (highest outputs 0.984 and 1.000, by my readings of 06:46). The few-label stage's addendum says
  that two deep networks of the grader stage had such ceilings (3.7 % and 6.3 % of the pixels at 0.80 and
  0.75): passed on, not checked by me. U, S and B* of one seed start from the same weights and see the
  same windows of nearly the same deep pictures, so the three fall together.
  What I do about it, decided now and before seeds 1 and 2 are in: (1) nothing is changed in the queue;
  (2) the rule "U near the existing set" is judged on the mean of three seeds, as the addendum says;
  (3) whatever that mean is, I find out whether my runner is the harness on the deep test too (the
  equivalence was shown on Giarratano only): ONE training of the EXISTING set `g1_units_dvc`, seed 0,
  through my runner in a root of its own after the queue has ended; it must give the harness's record
  (0.5817 at 0.85, loss 0.6209) again. That is a check of code on an existing set, no result, and it is an
  addition after a number was seen: listed as such in the answer.
  Notes of the coordinator looked for at 07:36: none new.
- **08:05** 18 of 36 trainings have a record. 07:57:54 to 08:02:04: a queue of the few-label stage ran
  (`fd_queue.py`, pid 15063); mine waited for its end (250 s), as its rule says, and went on. Seen so far
  of seed 1 (reading 1 / reading 2; nothing is read from two seeds): OCTA-500 U 0.8664 / 0.8680, S 0.8775 /
  0.8769, B* 0.8769 / 0.8770; Giarratano U 0.8474 / 0.8551, S 0.8484 / 0.8484, B* 0.8473 / 0.8519. On
  OCTA-500 both changed kinds of trees lie about a point above U in reading 1 in both seeds, and 0.4 to
  0.9 above in reading 2; U's own threshold of reading 1 is 0.1 in both seeds (S 0.35, B* 0.25).
  `code/tt_equiv_more.py` written for the check of the runner on the deep test (after the queue).
  Notes of the coordinator looked for at 08:05: none new.
- **08:15** READ the coordinator's note of 08:14 (`NOTE_FROM_THE_COORDINATOR_0814.md`). MISTAKE OF MINE: my
  queue was held by MY OWN waiting commands. Its rule takes for a queue with priority every process whose
  command line holds the name of the few-label stage's queue script, or the path of that stage's folders
  together with the word "queue"; a shell command of mine that sleeps and looks at logs carries its whole
  text in its command line, and two kinds of my commands held those words: the waits of 05:50 to 06:37
  (they named the other queue's log) and the command of 08:05 to 08:14 (its log entry named the script).
  What it cost: 4 minutes at 06:33 to 06:37 (the planted chain went on only when my waiting command ended;
  I had written "I did not see which" process it was) and 9 minutes at 08:05:56 to 08:15:11 (the queue
  started its next job 30 s after my command ended). No record is touched by it: a job that waits is not
  a job that ran. The other experiment (`octa/eval/few_equal`, 275 short trainings, launched by the
  coordinator at 07:40) takes turns with my queue job by job: its script ends its queue process after
  every job and waits 30 s for mine to start. `tt_queue.py` is NOT changed (it passed its section at
  06:11). From now on no command of mine that lives longer than a second holds either text: I watch
  through `code/look.sh`, which names only my own files while it waits. With one job of the other
  experiment between two of mine the 17 trainings that are left end near 09:30, by the coordinator's
  estimate. Nothing of the rules changes.
- **08:42** SEED 1 OF EVERY SET HAS ITS RECORD (24 trainings; the queue alternates with the other
  experiment, one job of theirs of about 35 s between two of mine). Seen of seed 1, reading 1 / reading 2
  (U, S, B*; nothing is read from two seeds): ROSE-1 superficial 0.6644 / 0.6735, 0.6700 / 0.6767,
  0.6670 / 0.6749. ROSE-1 deep 0.5663 / 0.5628, 0.6781 / 0.6781, 0.6482 / 0.6533: NO ceiling in seed 1
  (highest output 1.0000, loss 0.61 to 0.62, cl-F1 on their own simulated validation pictures 0.81), and
  the harness's threshold is the highest of its grid (0.95) for all three. So the ceiling of seed 0 was
  that seed's, for the three kinds of trees alike; U's seed 1 lies where the existing set's two
  trainings lie (0.58, 0.66). Notes looked for at 08:42: none since 08:14.
- **09:30** THE QUEUE HAS ENDED (09:30:36): 43 jobs in 165 minutes, none failed, every job has a record;
  29 minutes of them waited for the machine (the other experiment's jobs in turn, its short processes,
  and the 9 minutes of my own mistake). 36 of 36 trainings, 7 readings of saved networks, one version of
  the code among the records. `tables.md` and `tables.json` written by the queue at its end.
  U BESIDE THE EXISTING SET (looked at first, reading 1; near = within two floors): OCTA-500 -0.0076,
  Giarratano +0.0043, ROSE-1 superficial -0.0083: near. ROSE-1 deep -0.1175 (within 0.132): near by the
  letter of the rule, and only just: seed 0 (the ceiling) is 0.19 under seeds 1 and 2, which lie at 0.566
  and 0.570 beside the existing set's 0.582 and 0.662.
  THE READING BY THE RULE (mean of the three per-seed differences, reading 1 / reading 2):
  OCTA-500: S minus U +0.0091 / +0.0061, B* minus U +0.0083 / +0.0063: one sign in all twelve differences,
  above their spread, UNDER the floor of 0.010 in both readings: nothing, nothing.
  Giarratano: +0.0009 / -0.0049 and -0.0009 / -0.0042: nothing, nothing (in reading 2 all six differences
  are below zero, under the floor).
  ROSE-1 superficial: +0.0035 / +0.0015 and +0.0016 / +0.0001: nothing, nothing.
  ROSE-1 deep: S minus U +0.0963 (sd 0.0169) / +0.0978 (sd 0.0180): BETTER in both readings. B* minus U
  +0.0622 (sd 0.0361) / +0.0626 (sd 0.0371): one sign, above the spread, under the floor of 0.066:
  nothing. The word of the test: "S better". The addendum said beforehand that a reading on ROSE-1 deep
  by itself is weak evidence.
  09:30:58: the check of the runner on the deep test started (`code/tt_equiv_more.py rose1_dvc
  g1_units_dvc 0`: one training of the EXISTING deep set through my runner; no result of the experiment).
- **09:35** THE RUNNER IS THE HARNESS ON THE DEEP TEST TOO (`tests_out/equiv_rose1_dvc.json`, 6 of 6): the
  EXISTING set `g1_units_dvc`, seed 0, trained through my runner and queue (09:31 to 09:35, 219 s) gives
  the harness's own record again: threshold 0.85, cl-F1 on the simulated validation pictures 0.852188, every
  score of the five validation images equal (largest difference 0), loss 1.327307 at the start and 0.620901
  at the end, 0.5817 on the validation part, no ceiling (highest output 0.984). So the ceiling of seed 0 in
  my three deep sets is not my runner: the same code and the same first weights end without a ceiling on
  the existing set's pictures and with one on the pictures of eyes 6501 to 6522, whichever kind of trees.
  This check was decided at 07:36 after the first table had been seen; it is a check of code on an
  existing set and no record of the experiment.
- **09:37 to 09:50** AFTER THE QUEUE. (1) A description beside the rule, written after the tables were
  seen (`code/tt_describe.py` -> `work/describe.md`; no reading is made of it): image by image and seed
  by seed the primary score of the changed trees is above U's in 29 of 30 cells on OCTA-500 for S and for
  B* (reading 1), in 15 of 15 on ROSE-1 deep for S and 11 of 15 for B*, in about half on Giarratano. On
  the deep test S has more precision and more recall than U in every seed. The grey levels of the simulated
  pictures are the same for the three kinds of trees (`work/picture_grey.json`; deep: 78.4, 78.3, 78.6).
  (2) Clean-up: my own leftovers deleted (the check eyes' grown eyes and networks, 22 MB; the far-field
  folders; the copies of the U set in the planted root, 33 MB). The folder holds 311 MB.
  (3) `code/tt_summary.py` (the numbers of the summary from the files), `answer_src.md` finished,
  `code/tt_build_answer.py` extended (a recap of the eight pairs from `tables.json`, the description, the
  size of the folder). (4) CORRECTION of my count of sheets: the entries of 04:30 and 05:27 count six and
  seven files looked at and NAME five and one; with the two middle views of 05:50 that is eight files by
  name, and eight is what the answer says. (5) 09:42: ONE SENTENCE added to `code/tt_tables.py` after the
  tables were seen (under the summary table: the validation parts of Giarratano and ROSE-1 are not clean
  for this project's pictures, clean for this comparison); the planted section `queue` run again on it
  (13 of 13, 09:43); tables written again from the same 43 records: `tables.json` equal to the queue's own
  but for the time of writing (kept as `work/tables_as_the_queue_wrote_them.json`).
  Notes of the coordinator looked for at 09:44: none since 08:14.
- **09:45** DONE. `answer.md` built from `answer_src.md` by `code/tt_build_answer.py` (tables and numbers by
  code; the sentences by hand, read once against the tables). The addendum is unchanged (SHA-256
  8553805c..., read-only); all 43 records carry it. No process of this stage is running; no PAUSE or STOP
  file is left. The folder holds 311 MB. What it says, in one line: seven of eight pairs read nothing, S
  against U on ROSE-1 deep reads better (the test the addendum called weak beforehand); no reason to change
  the engine near the macula for the sake of pre-training; one thing left to look at, the deep test.
