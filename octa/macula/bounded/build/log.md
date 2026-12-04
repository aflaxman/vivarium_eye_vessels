# Running log of the bounded variant (octa/macula/bounded/build)

One agent (an AI model). Times are UTC, read from the clock (`date -u`) in the step they are written in.
All paths are under `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/bounded/build/` unless they begin with `octa/` or `wt/` (then under the scratchpad).

## 4 December 2026

- **01:00** Start. Read `bounded/NOTE_FROM_THE_COORDINATOR_0100.md`: the machine was restarted at 00:58, a
  colleague with the same task had begun a few minutes earlier. Found in this folder: `py.sh`, `pyp.sh`,
  `pys.sh` (launchers: my copy, the pinned engine, the study's copy as copied), `src/` and `src_study/`
  (two copies of the study's patched source) and empty folders `code/ work/ tables/ sheets/ variants/`.
  No log, no code, no result. Checked what is there instead of trusting it: `diff -rq` of `src` and of
  `src_study` against `octa/macula/engine/src` and against `octa/macula/engine_verify/src`: no difference
  (23 files each; `plexus.py` sha256 e04694ee..., the checksum the check quotes); against the pinned source
  (`wt/engine_pin/src`, worktree at c632059, clean) only `retina/plexus.py` differs. The launchers import the
  copy they name (`vivarium_eye_vessels.__file__` printed: `build/src/...` with 137 parameters, `wt/engine_pin/src/...`
  with 124). Kept all of it.
- **01:00 to 01:05** Read the study (`octa/macula/engine/engine_answer.md`, all; the patch, all), the check
  (`octa/macula/engine_verify/engine_verify.md`, all) and its code (`common.py`, `grow_one.py`,
  `check_invariants.py`, `macula.py`, `card_14.py`, `voids.py`, `strange.py`, `labels.py`, `draw_sheets.py`),
  the study's `macstats.py` and `scan.py`, and the verified counter `octa/twigs/verify/code/tree_count.py`.
- **01:06** `code/common.py` (paths, the eyes as the task fixes them, `digest` copied from the check),
  `code/digest_eye.py` (one whole run of one eye in a fresh process -> digest of every leaf of state and node
  table). Queue 1 (`code/queue1.sh`, one process at a time): the PINNED engine on 6001, 6002 and 11, and the
  study's copy as copied (`src_study`) with the study's `ref40_f15_tm1_nt_hold.json` on 6001 and 6002. An eye
  takes 6 to 8 s of processor time to grow here and under 1 s for the geometry (the task's 22 s is wall time
  on the loaded machine).
- **01:08 to 01:11** THE RULE, first form, written into `src/vivarium_eye_vessels/retina/plexus.py`:
  parameter `refine_bound` (0 off; 1 territories; 2 territories and no new vessel of a photograph);
  `_remodel(..., territory=None)` (one line: a site considers only neighbours of its own label);
  `_territories` (the first held site on the way to the root); `_take_back` (undo the moves of a sweep that
  made a thin channel carry `refine_below`); `_in_vessel_edges`; in `_finish` the bounded stage runs AFTER the
  engine's own closing step (so that what it holds is the unchanged eye, to the bit), the studied stage
  before it as in the study's patch. Reasons in the answer, section 1.
- **01:11** `code/grow.py`: an eye is developed once (default parameters) to the entry of `_finish`, that state
  is copied, and every variant closes a copy (all variants act in `_finish` only). First run on 6001:
  closing 1.0 s (S), 1.0 to 1.9 s (bounded), geometry 0.6 s. `code/compare.py` on the digests:
  pinned 6001 against my copy at its defaults: 542 of 545 leaves of the pinned state equal (the three others
  are the lists of keys, which are longer in the copy), 49 of 49 of the node table; my copy's whole run
  against the copy-and-close of `grow.py`: 567 of 567 and 49 of 49; the study's copy with its best variant
  against my S: 651 of 652 (the list of parameter names) and 49 of 49.
- **01:14** `code/measure.py` (items a to h; the check's `macula.py`, `strange.py`, `voids.py`,
  `check_invariants.py` and the study's `macstats.py` copied into `code/` as `chk_*.py` and
  `study_macstats.py`, imports changed and nothing else). On 6001 my `tail` gives the check's own numbers
  (`octa/macula/engine_verify/work/wide_near_fovea.json`: nearest row of 40 um 1.2855 unchanged, 0.8364 best;
  widest within 0.8 mm 30.27 and 33.91) and the card gives its `card_14.json` (0.2868 and 0.1851 DFD).
- **01:17 to 01:21** Queue 2: the eight development eyes under U, S, S0 and the four strict bounded forms
  (Bm1, Bm2, B01, B02: template -1 or 0, `refine_bound` 1 or 2), grown and measured (56 results).
  `code/summary.py dev ...`: my S column is the study's and the check's to the digit (supplying 23.38 -> 17.75,
  branches 2.86 -> 5.02 per mm, rows 31.5 / 37.5 / 48.0 -> 20.6 / 23.9 / 28.5, straight 14.9 -> 7.1, nearest
  40 um 1.52 -> 1.13 mm in the mean). MISTAKE: at 01:20 I started `code/territories.py` while queue 2 was
  still on its last eye: two processes of mine for about half a minute. Since then I wait for a queue to end
  (`pgrep`) before I start anything.
  FIRST RESULT: the strict bound keeps everything (tail as U to the digit, every held channel its parent and
  its flow) and gains almost nothing: rows across 1.2 mm 48.0 -> 44.9 (S: 28.5), straight rows 14.9 -> 13.9
  (S: 7.1), supplying vessels 23.4 -> 24.9 (S: 17.8), side branches 2.86 -> 2.49 per mm (S: 5.02).
  `code/territories.py`: within 2.4 mm an eye has 324 to 385 held channels (50 to 59 tips) and 1,850 to 2,120
  thin sites in 281 to 317 territories; a territory has 5 to 7 sites in the median (0.17 to 0.24 mm2), 16 to
  18 at the 90th percentile, 24 to 33 at most; half of the thin sites hang on tips; UNDER S 51 to 58 % of the
  thin sites hang on ANOTHER held channel than in the unchanged eye (S0: 41 to 54 %). So more than half of
  what the studied stage does is moving tissue from one photographed vessel to another, which is exactly
  what the bound forbids.
- **01:21 to 01:24** Because of that: a SLACK for the bound, `refine_slack` (with it a thin channel may
  select any neighbour, and a move is taken back after which a held channel would carry less than 1 - slack
  or more than 1 + slack of its flow, or less than `refine_below`); `_limits` (the bands, and the tree of
  held channels as numbers of a walk), `_take_back` extended. The earlier variants are unchanged by the
  edit (6001: every leaf but the list of parameter names). BUG found on the first run: the take-back raised
  "broken without a move" at slack 0.2: a held channel of 30 sites had come to 36 sites, exactly 1.2 times,
  and the sum in another order was one unit in the last place above the limit (all sites of the macula
  have the same demand, 0.0346 mm2, so limits are hit exactly). The limits are now met to nine digits.
- **01:25** Queue 3 running: slack 0.1, 0.2, 0.3, 0.5 with template -1 and 0, and four trials of other
  numbers under the strict bound (fine_gain 3, fine_q 0.1, both, 120 rounds) and one without the cap at gain 6.
- **01:25 to 01:33** Queue 3 on the development eyes (8 eyes x 13 trials, grown from the kept states and
  measured). `code/summary.py dev ...` (kept as `tables/dev_choices.txt`). What the trials say:
  the slack is the only number that moves the gain. Slack 0 / 0.1 / 0.2 / 0.3 / 0.5 / S (template -1):
  rows across 1.2 mm 44.9 / 44.3 / 40.1 / 37.6 / 34.4 / 28.5 (unchanged 48.0); straight rows aimed at the
  fovea 13.9 / 13.8 / 12.3 / 11.1 / 10.3 / 7.1 (14.9); supplying vessels 24.9 / 24.9 / 24.1 / 24.0 / 22.9 /
  17.8 (23.4); side branches per mm 2.49 / 2.53 / 2.77 / 3.08 / 3.51 / 5.02 (2.86); nearest row of 40 um,
  least eye, 1.07 / 0.96 / 0.91 / 0.91 / 0.75 / 0.44 mm (1.07); eyes with such a row within 0.85 mm
  0 / 0 / 0 / 0 / 1 / 3; held channels that fall below 0.485 mm2: none at any slack (S: 23 %). Under the
  strict bound fine_gain 3, fine_q 0.1, both, 120 rounds, and no cap with gain 6 leave every row where it
  is (rows across 1.2 mm 44.1 to 45.6, straight 13.9 to 14.3). The rounds: moves per round fall from about
  300 to single ones by round 8; about 30 moves a round are refused by the cap from then on (350 to 420 a
  round with a slack): a stationary state, not "nothing wants to move".
- **01:35** THE CHOICES, made on the development eyes, before any judging eye was grown:
  (1) `refine_bound` 2, not 1: with 1, 15 to 23 channels per eye become vessels of a photograph that were
  none, and in eye 6006 (B0 form) one of them was left in the plexus edge of a vessel of the other system
  (`shared_edges_left` 1 where the unchanged eye has 0); the rows gained are the same (44.5 against 44.9).
  (2) B* = the bound with a slack of 0.3, template -1: the largest slack tried at which no development eye
  has a row of 40 um and more within 0.85 mm and none is two tolerances too near on the card (0.5 fails:
  one eye). With the slack, template -1 leaves the thin rows near no direction (0.29 within 30 degrees of
  the radius, 0.40 more than 60 degrees off; 0.33 each is none), template 0 leaves them radial (0.39 / 0.28).
  (3) the bounded stage runs after the engine's own closing step.
  Final files: `variants/U.json, S.json, S0.json, Bm.json, B0.json, Bs.json`; the trials moved to
  `variants/trials/`. `plexus.py` of the copy: sha256 c416561a584ab267...
- **01:35 to 01:41** Queue 4 with the final file: the development eyes again under the six variants;
  `code/selftest.py`: 39 of 39 (my tail against a table drawn by hand and against the check's
  `wide_near_fovea.json` on 16 eye-variants: difference 0; the card against its `card_14.json`: 0; my `held`
  against the study's table 3.2: 212 / 0.788 / 61 and 491 / 0.721 / 49). `work/identity_final.txt`:
  pinned engine against my copy at its defaults on 6001, 6002 and 11: every leaf of the pinned state
  (542 / 563 / 524 arrays and numbers; the three lists of keys are longer in the copy) and all 49 of the
  node table equal; the study's copy with its best variant against my S (6001 in a second process with
  PYTHONHASHSEED 101, 6002 by copy-and-close): equal but for the list of parameter names; copy-and-close
  against a whole run in a fresh process with another hash seed, 6001 and 6005, S, S0, B-, B0, B*: 10 of 10
  equal in every leaf.
- **01:41** Queue 5 started: THE JUDGING EYES (2001 to 2012, 101 to 108, 0, 7), once, six variants.
- **01:41 to 01:53** Queue 5: the twenty-two judging eyes grown (once), closed under U, S, S0, B-, B0, B*,
  measured; `code/tables.py dev|judge` (37 tables each, `tables/dev_*.md`, `tables/judge_*.md`,
  `results_dev.json`, `results_judge.json`), `tables/judge_summary.txt`. About 30 s an eye for everything.
  First reading of the judging eyes: invariants hold in 22 of 22 under every variant. The tail: U has a row
  of 40 um and more within 0.6 mm in 1 eye (2011: 0.56 mm) and within 0.85 mm in 4; S in 4 and 8 (least
  0.39 mm, eye 0); S0 in 5 and 11; B- and B0 exactly as U (1 and 4; every eye within 0.01 mm of U); B* in 1
  and 6. Card, two tolerances too near: U 2, S 5, S0 8, B- 2, B0 2, B* 2. Held channels: S lets 26.9 % fall
  below 0.485 mm2 and 6.9 % below 0.07 mm2; the bounded forms none. The gains: rows across 1.2 mm 48.6 (U),
  29.0 (S), 44.6 (B-), 45.9 (B0), 38.9 (B*); straight rows 15.7, 7.1, 14.8, 14.9, 13.3.
- **01:54** Queue 6 started (one process at a time): sheets; `tables/dev_choices.txt`; `code/territories.py`;
  queue 7 (the package's report for U, S, B*, B-, B0); the OCTA step; queue 8 (two processes).
- **01:55** FOUND while reading my own table of invariants: the row "the rows of sites carry the flow of the
  state" held in 0 of 22 eyes under EVERY variant, U included. Not a fault of a variant: in every node table
  about one site row in twenty carries another flow than its site has in the state (6001 unchanged: 298 of
  6,219 arterial and 327 of 6,152 venous rows, by up to 55 %), because the geometry lets a side branch leave
  its trunk beside the site where it forks. The check's own files say the same (`engine_verify/work/
  invariants.md`, last column: 585 to 659 rows per eye, unchanged eyes included), so the sentence of its
  report "the rows of sites carry the flow of the state exactly" is not what its table says. It is no
  invariant of the package, and I took the row out of the table of invariants. It matters for this
  experiment in one way: a held channel whose flow in the STATE is what it was can have a row whose lumen is
  not, when a thin branch beside it leaves elsewhere. `code/held_rows.py` counts that (queued).
- **01:54 to 01:59** LOOKED at the sheets (`sheets/`; the same panels in two files per sheet under
  `sheets/looking/`): 1.5 mm sheets of 2001, 0, 2007, 2011, 2004, 107, 103, 6001, 6008; 3 mm sheets of the
  same nine; the pole sheets of 2001 and 2004. What I saw is in the answer, section 6. MISTAKE: the second
  call of `code/draw.py` (for the pole sheets, four variants) wrote the 1.5 mm and 3 mm sheets of 2001 and
  2004 again with four panels (no B0); the files under `sheets/looking/` still had five. Queued a redraw of
  the two eyes with all five at the head of the OCTA step.
- **01:56 to 02:03** Queue 7: the package's report through Vivarium for U, S, B*, B-, B0 (seeds 101 to 108;
  1.5 to 1.8 minutes each); `code/report_tables.py` -> `tables/report.md`. My reports of U and S equal the
  check's `base` and `best` in every number of the four tables. `code/vivarium_same.py`: the node tables the
  reports kept (Vivarium) equal those of `code/grow.py` (the engine alone) in every row and column, 8 of 8
  eyes for each of the five variants. B-, B0: no quantity of either scorecard moves by half a tolerance or
  half a real SD; B*: one statistic (fovea to the nearest wide vessel of the drawing, +0.63 real SDs).
- **02:03** The folder stood at 633 MB of work files (limit 600): deleted the node tables and trees of the
  trial variants (their results are in `work/measure/`), then 507 MB.
- **02:03** `code/gated.sh`: one short command of mine between two processes of a running queue (the queue
  waits while `work/PAUSE` exists; the command waits until no Python descends from the queue). Used from
  here on for everything that starts the package's Python. `code/held_rows.py` (ran at the head of the OCTA
  step): under the strict bound 96.6 % (B-) and 97.6 % (B0) of the 7,946 photographed rows of the judging
  eyes within 2.4 mm have the lumen of the unchanged table, 3.0 % and 2.1 % are off by more than 1 %, 0.9 %
  and 0.7 % by more than 10 % (largest 37 %), 4.3 % and 3.4 % lie more than 10 um away: the geometry lets
  the foot of a side branch slide along its trunk (`geometry.py`, "Where a side branch leaves its trunk"),
  so the pieces of trunk beside a thin branch that is another branch carry another flow in the table.
  `code/facts.py` -> `work/facts.json` (numbers of the prose that no table carries).
- **02:03 to 02:16** The OCTA step (`code/octa_step.sh`): eyes 6001, 2001, 6002, 101 under U, S, B*, B-:
  the study's copy of the bed generator on the trees of each (11 to 13 s a field), the harness in quick
  mode (about 36 s), 16 networks, about 50 s each. For eye 6001 all 45 rows of the harness's table of my U
  and of my S equal the study's `base_6001.md` and `ref40_f15_tm1_nt_hold_6001.md`. `code/octa_table.py` ->
  `tables/octa.md`: bright lines at half of the plateau on the 1.2 mm circle 38.5 (U), 26.8 (S), 34.5 (B-),
  28.8 (B*), real 20.0 +- 4.1; spokes 11.8, 6.5, 13.8, 12.0, real 4.0 +- 2.0; closed share at equal length
  0.295, 0.308, 0.302, 0.292, real 0.089.
- **02:11** MISTAKE: ran `black --check` twice (a second each, on my `plexus.py` and on the study's)
  without the gate while the OCTA step was running. `black --check -l 94` fails on my file as on the
  study's. The patches: `variants/bounded_against_pinned.patch` (18 hunks, +442 -22) and
  `variants/bounded_against_study.patch` (9 hunks, +220 -8); each applied to its base with `patch` gives my
  `plexus.py` (`cmp`). Only `retina/plexus.py` differs from the pinned source and from the study's copy.
- **02:12** Queue 9 waits for queue 6: the tests of the pinned commit (`work/tests_pin/`, copies of the
  check's copies, equal to the files of the pinned worktree) against my copy.
- **02:16** Queue 8 running: whole runs in fresh processes with PYTHONHASHSEED 101 of every eye under B-,
  B0, B* and of the judging eyes under S and S0 (128 runs).
- **02:18 to 02:21** Tables made again after the change to the table of invariants. The sheets drawn again
  with the title "B* bounded with a slack of 0.3" (it said "my numbers") and `--pole-only` for the pole
  sheets, so that every 1.5 mm and 3 mm sheet has its five panels; looked at the redrawn sheets of 2001
  (1.5 mm) and 2004 (3 mm). The answer is put together from `answer_parts/` by `code/build_answer.py`.
- **02:23** `code/territories.py` on all thirty eyes with the three bounded variants (the direct test of
  the construction): of the 43,992 thin sites within 2.4 mm of the judging eyes NONE hangs on another held
  channel than in the unchanged eye under B- or B0; 56 % do under S (48 to 68 % in an eye), 49 % under S0,
  29 % under B* (`work/territories.json`).
- **02:16 to 02:37** Queue 8 ended: `work/two_processes.md`: the copy-and-close of `code/grow.py` against
  a whole run in a fresh process with PYTHONHASHSEED 101, every leaf of state and node table: B-, B0, B*
  30 of 30 eyes each; S and S0 24 of 24 (the 22 judging eyes, 6001 and 6005).
- **02:37 to 02:40** Queue 9: the tests of the pinned commit against my copy: `test_retina_engine.py` 31
  passed (30 s); `test_retina_network.py`, `test_vasculature_component.py`,
  `test_shipped_specifications.py` 153 passed (123 s). MISTAKE: at 02:37:58 I started `code/tables.py
  judge` and `code/report_tables.py` (a second each) after setting the pause by hand, without waiting as
  `code/gated.sh` does; they ran beside the start of the second test run.
- **02:40** Deleted, the tables being written: the node tables (256 MB), the kept states of development
  (77 MB), the trees (44 MB), the node tables and drawings inside the five reports (92 MB), the eyes and
  networks of the OCTA step, the digests of the second processes. The folder holds 73 MB.
- **02:40 to 02:42** The answer read once more from the top against the tables; corrected: "S0 worse in every
  row of the tail" (its least eye is 0.40 mm, S's 0.39: every COUNT is worse); "at any setting" of the slack
  (a large slack lets a trunk gather; what holds at any setting is that no photographed vessel is lost);
  nasal and temporal in the notes on the sheets (the nerve head is to the right); the lumen bound of B* is
  of the flow of the state, the rows of the node table can differ further. `bounded_answer.md` built by
  `code/build_answer.py` from `answer_parts/` and `tables/`.
- **02:42** End. What was not done is in the answer, section 10.
