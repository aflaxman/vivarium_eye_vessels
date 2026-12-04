# Log of the verification of the engine study (octa/macula/engine_verify)

Clock is UTC (`date -u`), 3 December 2026. One agent (an AI model). Everything is under
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/engine_verify/`
(below: `engine_verify/`). Nothing outside it is written. The study under test: `octa/macula/engine/`.

## 22:03 start
- Folder made. No `NOTE_FROM_THE_COORDINATOR_*` in `engine_verify/` (the two notes of 16:43 and 18:47 in
  `octa/macula/` read: counts on circles and courses decide, nothing read at a fixed share of white; the
  instrument is being fitted again).
- Read: `engine/engine_answer.md` (all), `engine/log.md` (all), `variants/engine_study.patch` (all),
  `variants/ref40_f15_tm1_nt_hold.json`.
- Machine: load average 5 to 7 on four cores (other agents' jobs); mine run one at a time at nice 15.

## 22:04 step 1, the patch
- `engine_verify/src` = copy of `wt/engine_pin/src` (diff -r: identical; the worktree is clean at c632059 and
  its plexus.py is the blob of that commit: sha256 363c5450...). `__pycache__` removed from my copy.
- `patch -p0 src/vivarium_eye_vessels/retina/plexus.py < engine/variants/engine_study.patch`: applies cleanly
  (17 hunks, no offset, no fuzz). Result == the study's copy (`cmp`: equal; sha256 e04694ee...); the whole tree
  `engine_verify/src` == `engine/src` (diff -r).
- Size of the patch: 238 lines added (230 of them not empty: the study's "230"), 22 removed; plexus.py 2019 ->
  2235 lines; `PARAMS` 124 -> 137 entries (13 new).
- HYPOTHESIS to check for way A: the development branch has moved since c632059 (HEAD 3c41a5f; plexus.py
  changed by 37 lines: `avascular_zone_radius`). `patch --dry-run` of the study's patch on a copy of HEAD's
  plexus.py (`head_check/plexus_head.py`): all 17 hunks apply, 15 of them with an offset of 21 lines, no fuzz.
- Reading of the new code: see the report, section 1 (written as I go).

## 22:08 step 2 prepared
- `/opt/vev/bin/python` 3.11.18, numpy 2.4.6, scipy 1.16.3, pandas 3.1.1. PYTHONPATH comes before the
  editable installation: with `pyv.sh` plexus is `engine_verify/src/...` (137 parameters), with `pyp.sh`
  `wt/engine_pin/src/...` (124). Both scripts: nice 15, one thread, no bytecode written.
- The pins of the task (THE_EYE_OF_THE_SEED, THE_DEFAULT_EYE_OF_THE_SEED) are in the test file of the
  development branch (HEAD), not in the one of c632059; the pinned commit's test file has no pinned numbers.
  Seed 11 with COARSE_PLEXUS {h 0.4, h_macula 0.3, h_coarse 1.0} and seed 11 with the defaults.
- `code/faz_scan.py`: planned avascular zone of the seeds 7001 to 7020 by `plexus.anatomy` (nothing grown):
  smallest 7009 (0.330 mm), largest 7008 (0.534 mm).
- The eyes (`code/common.py`): 11c (coarse), 11, 103, 2001, 6001, 6003, 7009, 7008, 204c and 68c (the coarse
  eyes of the tests in which a shared edge is left: they pass through the part of `_finish` that the patch
  rewrote), 6002, 0; besides: 11c_cut (development ended by max_steps 60), 6004 to 6008.
- `code/grow_one.py EYE MODE` (one eye per process): `pin_base` (pinned engine), `base` (patched copy,
  defaults), `best` (patched copy, the parameters of `engine/variants/ref40_f15_tm1_nt_hold.json`, with the
  trees copied when `_refine` is entered and left: my wrapper round the function, the source is not
  touched), `best_plain` (the same without the wrapper, another PYTHONHASHSEED). `code/common.py: digest`:
  every leaf of the state (arrays by type, shape and bytes; floats in hexadecimal; the generator by its
  whole state) and of the node table (index, every column, attrs).
- Trial on 11c: pinned 201 steps, 40173 nodes (the pin of the tests); pinned == patched-at-defaults in all
  524 common leaves of the state (49 arrays) and all 49 of the node table; best variant 40178 nodes (the
  study's number); instrumented == plain (hash seeds 101 and 20261203).
- RUNNING since 22:10: `code/chain1.sh` (pid 10808; `work/chain1.log`, `work/grow.log`): 18 eyes x
  (pin_base, base, best) + best_plain for 13, then the two reports (`specs/base.yaml`, `specs/best.yaml`,
  written by `code/mkspec.py` from the shipped specification; seeds 101 to 108; `work/reports/`).

## 22:22 step 2 done: off is the same eye (18 eyes), and the best variant is the same in two processes (13 eyes)
- `work/chain1.sh` was stopped before its reports (so that my checks could run in between; one process at a
  time) and its eyes finished by `code/chain1b.sh` (queued behind the running process by NUMBER,
  `code/after.sh`). All 18 eyes x (pin_base, base, best) and best_plain for 13: `work/digests/`, 67 files.
- `code/off_table.py` -> `work/off_identity.md`: in every one of the 18 eyes every leaf of the pinned state is
  equal in the patched copy at its defaults (520 to 581 leaves per eye, 49 arrays, the generator's state among
  them; the 3 leaves that differ are the lists of keys, because the patched state has 21 more leaves:
  mesh/foveal_log, study, study_closing and the 13 new parameters), and all 49 leaves of the node table.
  Among them the two pins (11c: 201 steps, 40173 nodes; 11: 217 steps, 60377 nodes), the two coarse eyes that
  keep a shared edge (204c, 68c: shared_edges_left 1 in both engines), seed 103 (its vein leaves the edge in
  both), the smallest and the largest zone (7009, 7008), seed 0, and an eye ended by max_steps (11c_cut).
- Best variant, PYTHONHASHSEED 101 (with my wrapper) against 20261203 (without): 13 of 13 eyes equal in every
  leaf of state and node table.

## 22:23 step 3: the invariants with the stage on (`code/check_invariants.py`, `work/invariants.md`)
- 18 eyes (the twelve, the cut eye, 6004 to 6008), unchanged and best. In every one, both variants: one root
  per system in state and table, every attached site and every row reaches it, every channel a mesh edge;
  flow against my own sum of the hanging demand: largest relative error 2.5e-15; no row wider than its
  parent; one radius per flow and type and rising with it; 0 proper crossings within a system (my orientation
  test); venous vessels in an arterial vessel's edge: mine = engine's (0, and 1 in 204c and 68c as unchanged).
- The trees when `_finish` begins are the same with and without the stage (18 of 18): the stage changes nothing
  while the eye develops.
- Held channels (0.485 mm2 and more when the stage begins, both systems, whole eye): 73,867 in the 18 eyes;
  73,867 have the same parent when the stage ends; 73,866 at the end of development: the one is the vein of
  seed 103 (site 3719, 4.84 mm from the fovea, 196 mm2) that the engine's own closing step moves out of a
  shared edge AFTER the stage, as it does in the unchanged eye (from site 8024 to 832 in both).
- No site beyond 2.4 mm has another parent (farthest 2.3999 mm). FLOWS change far beyond: 35 to 171 sites
  per system beyond 4 mm have another flow (farthest 4.7 to 6.1 mm: the feeders up to the nerve head); the
  lumen of a row changes by more than 10 % out to 3.2 to 4.5 mm, by more than 5 % out to 3.7 to 5.2 mm, by
  more than 1 % out to 4.1 to 6.1 mm; largest change beyond 4 mm 13 % (6002, vein).
- NODE TABLES beyond the reach are not the same: rows of sites beyond 4 mm that move by more than 10 um: 0 in
  10 of 14 default eyes, 1 to 3 in three, 14 in seed 2001 (largest shift 191 um, on the nerve head: the
  geometry's removal of crossings acts differently when a trunk carries 1 % less: `uncrossed` 14 -> 36);
  16 to 26 site rows beyond 2.4 mm exist in one table only.
- NEW (not in the study's words): held is the parent, not the vessel. Of the channels of 0.485 mm2 and more
  of the unchanged eye within 1.5 mm (1,549 in 14 eyes) 26 % fall below 0.485, 22 % lose more than half
  their flow and 10.7 % fall below 0.07 mm2: they are no row of the table any more. At 1.5 to 2.4 mm: 28 %,
  29 %, 6.0 %. (The study: "a quarter fall below 0.485"; least "to a tenth of their flow": mine a twentieth.)
- The rounds: 698 to 991 channels of a default eye move in the first round (both systems; 737 to 878 on
  6001 to 6008, the study says 736 to 888), none after round 23 (the study: none in the fortieth: stands).

## 22:25 step 4: the counts near the macula (`code/macula.py`, `code/macula_table.py`, `work/macula_table.md`)
- My code against the study's per-eye numbers (`engine/work/scan/base.json`, `.../ref40_f15_tm1_nt_hold.json`):
  EVERY shared count is equal in every eye, unchanged and best (largest difference 0): rows across the four
  circles in four classes, straight rows aimed at the fovea, supplying vessels, side branches per mm, length
  of vessel of 20 and 25 um within 0.8 mm and at 0.8 to 1.5 mm and of it round the fovea, nearest nodes.
- Means (SD between eyes): supplying 23.4 (2.6) -> 17.8 (1.2); side branches per mm 2.86 -> 5.02 pooled;
  rows across 1.2 mm 48.0 (3.6) -> 28.5 (2.7); straight rows aimed at the fovea 14.9 (2.4) -> 7.1 (1.4).
- What the study's summary leaves out, by the same counts: the WIDE rows move inwards: rows of 25 um and
  more across 0.8 mm 2.25 -> 4.5 (8 of 8 eyes), across 1.0 mm 5.0 -> 8.4 (8 of 8), across 0.6 mm 0.9 -> 2.1.
- `code/strange.py`, `code/voids.py` (14 eyes; `work/strange_table.md`, `work/voids_table.md`): thin rows
  (under 15 um) turn from radial to round the fovea: share of their length within 30 degrees of the radius
  0.47 -> 0.11 at 0.8 to 1.5 mm, more than 60 degrees off it 0.18 -> 0.65 (isotropic: 0.33 each); beyond
  2.4 mm 0.33 in both. Drawn length per area 8.0 -> 7.0 (0.8 to 1.5 mm) and 8.2 -> 6.3 mm/mm2 (1.5 to 2 mm);
  tissue farther than 150 um from any row 0.8 % -> 3.1 % and 1.1 % -> 4.0 % (outside the macula: 3 %).
  Arteries and veins that follow each other: LESS (edges with a thin channel beside a vessel of the other
  system within 2.4 mm 19.4 -> 0.8 per eye). No blind end of 20 um, no doubling back, in either.
- FAULT found by looking (22:31) and then counted (`work/wide_near_fovea.json`, 14 eyes): wide vessels at the
  zone. Nearest row of 40 um and more: 1.35 -> 0.97 mm in the mean (12 of 14 fall), least 0.69 -> 0.39 mm;
  eyes with such a row within 0.85 mm: 2 -> 7 of 14; within 0.6 mm: 0 -> 3 (6008: 45 um at 0.44 mm; 2001:
  60 um at 0.40 mm; 0: 55 um at 0.39 mm). Widest row within 0.8 mm: 31 -> 39 um in the mean (13 of 14 rise).

## 22:27 the tests of commit c632059 against the patched copy (copies in `tests_pin/`, checksums = blobs)
- `test_retina_engine.py`: 31 passed (58 s); against the pinned engine 31 passed (40 s); same outcome test by
  test. `test_retina_network.py`, `test_vasculature_component.py`, `test_shipped_specifications.py`: 153
  passed (169 s). No test counts 124; those that enumerate the parameters do it through `plexus.PARAMS`
  and `ANY_LENGTH` and pass with the 13 new entries.
- Sheets drawn (`code/draw_sheets.py`, six eyes: 6001, 6002, 7009, 7008, 103, 2001; `sheets/`): macula_,
  mid_, pole_, wide_, over_. Looking: see the report, section 6.
- RUNNING since 22:33: `code/chain2.sh` again (pid 19779): report base, report best, `code/render_compare.py`.

## 22:35 the development branch has moved while I worked
- At 22:07 HEAD was 3c41a5f; at 22:34 it is 6acab4b (the capillary base was merged: new modules hemo,
  interchange, layers, tissue; plexus.py now has `eye_anatomy` and `site_demand`, 115 lines changed against
  c632059). `git archive 6acab4b` into `head_check/repo` (my folder; the repository is only read): the study's
  patch applies to its plexus.py, all 17 hunks, offsets of 2 to 79 lines, no fuzz; 137 parameters. Queued:
  the tests of that commit against the patched export (`code/chain3.sh`).

## 22:38 step 5: the reports and the drawings
- `work/reports/base`, `work/reports/best` (through Vivarium, patched copy, seeds 101 to 108; 1.9 and 2.5
  minutes). `code/report_compare.py` -> `work/report_compare.md`: all four tables of both of my reports are
  equal to the study's in every number. Anatomy 32 / 13 / 4 -> 33 / 13 / 3; no statistic with its mean outside
  the real range before or after; statistics outside per eye 6.12 -> 5.38. Largest shift: vessels over 40 um
  0.251 -> 0.219 DFD from the fovea (-0.75 tolerances, 7 of 8 eyes fall).
- `code/render_compare.py` -> `work/render_compare.json`: the study's measure (2 px) pooled over the eight
  drawings: 0.44 within 1.5 mm, 0.27 at 1.5 to 2.4 mm, 0.034 at 2.4 to 4 mm, 0.016 beyond (the study: 0.46,
  0.27, 0.033, 0.016). The floor, by drawing the unchanged eye with another labeller seed: 0.14, 0.065,
  0.026, 0.038. Vessel pixels of the drawings: +16 % within 1.5 mm (8 of 8 eyes), -9 % at 1.5 to 2.4 mm (8
  of 8), -2 % at 2.4 to 4 mm.
- Fundus sheets: `sheets/fundus_10[1-4].png`, `sheets/fundus_macula_10[1-4].png`.

## 22:44 step 7: OCTA scale on two eyes the study did not use (7001, 7005)
- `code/octa_step.sh`: eye by the patched copy (`code/octa_eye.py`), 3 mm field by the bed generator's
  snapshot (`code/octa_field.py`; the snapshot is only read, its cache pointed at `work/octa/eyes`; 16 to
  19 s, 0.39 GB), harness `measure.py --quick --out work/octa/out` (62 s each). Nothing was written into the
  harness, the snapshot, the study or the pinned worktree (find -newer a marker of 22:37: nothing).
  `work/octa_table.md` (the four tables side by side).
- Unchanged -> best, eye 7001; eye 7005 (real): bright lines at 0.50 of the plateau on the 1.2 mm circle
  29 -> 23; 33 -> 21 (20.0 +- 4.1); at 0.60: 21 -> 19; 27 -> 18 (14.9 +- 2.8); spokes on 1.2 mm 14 -> 7;
  12 -> 8 (4.0 +- 2.0); closed share at the cut that leaves 15 mm/mm2 of line 0.401 -> 0.289; 0.314 -> 0.323
  (0.089 +- 0.035): not mended, no common direction; share of the line in links 0.443 -> 0.375; 0.443 ->
  0.399 (0.312); alignment stays negative. Network: supplying vessels 25 -> 19; 24 -> 17; label length at
  15 um 4.34 -> 3.57; 4.24 -> 3.69 mm/mm2 (4.4 marked); artery-vein crossings among kept vessels 23 -> 9;
  27 -> 18 (17.2 +- 8.4; the specification's tolerance 10 to 28: eye 7001 falls below it).
- 22:46 `code/extras.py` first run: every new parameter set alone (the three switches off) leaves the coarse
  pinned eye as it is (11 trials); the three switches alone change it (refine_rounds 40; template_thin 0;
  fine_during 1 with fine_gain 1.5); a negative fine_gain is silently taken as none. Through Vivarium (my
  report) and through `network.generate` with the stage on: seeds 101 to 104 equal in every column of the
  node table; the description of the network records 137 parameters. (The run stopped at its last part, a
  file name of mine; run again in `code/chain5.sh` with `code/card_14.py`, then `code/chain3.sh`.)

## 22:48 extras and the package's own anatomy card on my fourteen eyes
- `work/extras.json` (`code/extras.py`, second run, complete): pins: 11c unchanged = THE_EYE_OF_THE_SEED (201
  steps, 2750 / 2780, 40173 nodes, 2789.643841 mm, sums 5567835 / 5513037), 11 unchanged =
  THE_DEFAULT_EYE_OF_THE_SEED (217, 3499 / 3533, 60377, 3396.986415); with the best variant the study's rows
  (40178 nodes, 2790.587 mm, sums 5563480 / 5512375; 59777 nodes, 3375.076 mm). The flow at the arterial root
  differs by one unit in the last place with the stage (559.0686495142205 / ...206): another order of the sum.
  Seconds of growth, 14 eyes: 6.38 -> 7.47 (the stage adds 1.09 s, 17 %; the study: 1.2 s).
- `work/card_14.json` (`code/card_14.py`: `vnv.anatomy.anatomy_card` on the node tables of 6001 to 6008, 7009,
  7008, 103, 2001, 11, 0). FAULT, by the package's own instrument: `fovea_to_vessel_gt40um_dfd` (target
  0.2295 +- 0.0425): unchanged mean 0.284 (+1.29 tolerances), 1 of 14 eyes more than two tolerances BELOW the
  target; best mean 0.203 (-0.62), 5 of 14 below (6007 0.142, 11 0.139, 6008 0.087, 2001 0.079, 0 0.077 DFD);
  13 of 14 eyes fall. `fovea_to_vessel_gt60um_dfd` (0.346 +- 0.066): mean 0.543 -> 0.486; below two
  tolerances 0 -> 2 of 14 (2001: 0.121; 0: 0.174). The report's eight seeds (101 to 108) do not show it: there
  the least is 0.171 before and after.
- Lint, read only (two checks of a second each, run beside the queue: my slip against "one process at a time"):
  the patched plexus.py fails `black --check` (line length 94: `_foveal_log`, `_study_of`, a call in
  `_refine`); `isort --check` passes; `_study_of` has no return type; `fine_during` and `refine_hold` are
  switches written as 0 / 1 (no other parameter of PARAMS is a switch).
- RUNNING since 22:48: `code/chain3.sh` (pid 24563): the tests of 6acab4b against its patched export, three
  parts (`work/tests_head_patched_[123].log`).

## 22:59 the tests of the development branch against its patched copy; the last small counts
- `work/tests_head_patched_[123].log` (6acab4b, exported, the study's patch on its plexus.py, stage off):
  206 + 100 + 806 = 1,112 passed, none failed, none skipped (engine with the two pinned eyes, network,
  component, shipped specifications, packaging; dataset; hemo, interchange, layers, tissue, capillary
  anatomy, pictures, report, panel, visualizer). Not run: test_vnv_anatomy, test_vnv_observation,
  test_vnv_structure.
- `code/labels.py` -> `work/labels.json` (node tables of 6001 to 6008, my code): kept length at the 15 um cut
  4.13 -> 3.46 mm/mm2 (8 of 8 fall), artery-vein crossings 20.75 -> 14.25 (7 of 8 fall, least eye 10); at
  20 um 2.42 -> 2.27 and 4.0 -> 4.25: the study's numbers.
- Corrected in the report after checking against the packaged reference: of the fifteen real eyes one has
  the nearest vessel over 40 um at 0.133 DFD; so of the five staged eyes beyond two tolerances three lie below
  every real eye (0.077 to 0.087) and two below all but that one.

## 23:02 end
- Looked at all 38 sheets (an AI vision model's look); what I saw is in the report, section 6, with the counts
  that bore it out and the one that did not (the zone is not larger by measure).
- Deleted after measuring (inside `engine_verify/` only): `work/eyes`, `work/nodes`, `work/octa/eyes`,
  `work/octa/nets`, the node tables inside `work/reports/*/networks`, the two exports under `head_check/`
  (the patched plexus.py of 6acab4b is kept as a file). The folder held 344 MB and holds 25 MB.
- Written outside the folder by me: `/tmp/_dummy` (a stray copy of plexus.py from my first command, 22:03),
  removed at 23:01. Nothing else: the files of the repository that are newer than my start were written at
  22:21:59 to 22:22:10 by the merge of the capillary base, not by a process of mine (mine ran with their own
  PYTHONPATH and without bytecode); nothing in the pinned worktree, the study, the harness or the snapshot is
  newer than my start. Two `black` checks may have touched black's own cache under `~/.cache`.
- No `NOTE_FROM_THE_COORDINATOR_*` appeared in `engine_verify/` (looked at 22:03, 22:51, 22:59, 23:02).
- Nothing of mine is running. Deliverable: `engine_verify.md` (565 lines).

## 23:03 corrections to earlier entries of this log
- 22:25: the three eyes with a row of 40 um and more within 0.6 mm, said exactly: 2001 has 50 um and more at
  0.40 mm and up to 60 um within 0.6 mm; 0 has 40 um at 0.39 mm and 55 um at 0.54 mm; 6008 has 40 um at
  0.44 mm (up to 44 um within 0.6 mm).
- 22:46: the dormant parameters were tried in 12 trials, not 11.
