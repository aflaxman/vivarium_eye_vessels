# Log of the builder-side reviewer of instrument specification version 3

Folder: /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/instrument_v3/review_builder
Task: review instrument_spec_v3.md as a builder (can it be built; does it fit the built core and capillary specification 3). Output: review.md here, and a structured summary.

- 02:50 UTC (4 Dec): started. Read NOTE_FROM_THE_COORDINATOR_0220.md, _0245.md (branch tip is 7315828), LAST_CHECK_RESULT.md, the writer's log.md. Plan: read the specification in full (4,701 lines) taking notes into notes.md; then the built core (imports, signatures, tests), the capillary specification section 1.3 and 9, interchange.py and layers.py at 3cbe420; then stand-ins, reference prototypes (do the paths exist), consistency checks by script; then review.md.
- 02:58 UTC: read the whole specification (4,701 lines) and built acquire.py, presets.py (head), tests/test_octa_package.py (PUBLIC, the word list, the setting test). Candidate findings so far (to verify before they go into review.md):
  * 3.8 tail by calibre: the formula has min(1, ...) but the quoted weights 0.64 and 0.72 exceed tail_weight 0.61 (they are of the formula without the cap).
  * interchange.TREE_ROLES: does the base have it at all? (package C reads it "now, on the branch as it stands").
  * octa/__init__.py and vnv/__init__.py: a built test (test_the_package_says_what_each_of_its_modules_holds) asks a paragraph for every module, so 6, 7a, 8a, 10 (and 9, 11) all edit them; the table of files does not name them.
  * tests/test_octa_package.py::test_the_acquisition_acts_on_every_setting_of_a_scan_or_refuses_it fails once package 6 lets 'signal' act (signal alone changes no picture at background 0); 6 does not own that file.
  * shifts: three signatures with three types (cells_at_a_scans ndarray, motion.shifts tuple, compose.tail_weights tuple); sign of an offset not said.
  * plateau reference column with depth correlation: key of generator, which cells, order of draws not said.
  * 7.1: network per field but fixation offset per scene (eye, field, preset); networks/<eye>_<field> then not unique.
  * T-DS1 same bytes vs rows that hold seconds per step.
  * T-L12 (labels the same on 20 noise seeds) vs Policy.level_unit "sd" (SDs of the grey of the shot's picture).
  * stand-ins and interchange.save / --networks for package 10: does any stand-in pass interchange.validate?
  * README list of the all-39 numbers is named by a test; a module cannot import a test (marker text in EVIDENCE: "all 39 scans").
  Next: scene.py, randomise.py, raster.py, octa_measures (names the text uses), helpers; then interchange.py at 3cbe420 and the capillary specification 1.1, 1.3, 9; stand-ins in the cache; reference scripts (paths exist?); numeric checks (reach, gains, tail weights).
- 03:08 UTC: checked for coordinator notes (none newer than 02:45). Verified so far, each by a run or a read (scripts in work/):
  * sigs.py: every public name and signature of 1.1 against the built modules: agree (74 names in PUBLIC; 28 fields; 74/78 evidence entries; 21 PARAMS; streams 7001-7008).
  * check1.py: reach 17, 21, 16, 23, 17, 19 and border 86..161 um right; tail weights: the formula of 3.8 WITH its min(1, ...) gives 0.61 at 37.5 and 47 um, the text quotes 0.64 and 0.72 (the uncapped formula). FINDING.
  * weibull.py: the Weibull rule of 3.7 can be built from the text and gives the table (1.1253, 1.3987, 1.9611, 2.1293; 1.0764, 1.2338, 1.5364, 1.6243).
  * plateau_depth.py: the reference column for the unit V with depth correlation (my reading: 8 cells, normals of cells beyond the lumen too) gives 1.5428 / 1.4080 at 11 / 18 um (lognormal 0.45, 8 looks); the built chain renders 1.532-1.538 / 1.396-1.399 on vessels of 40, 60, 100 um: within 1 %, so T-A21's 2 % holds; what a builder guesses is the key of the generator, the cells outside the lumen and the order of the draws.
  * standins.py: gate_network 24,722 pieces / 17,374 in the scene: right. interchange.validate (branch and 3cbe420) refuses gate_network and little_eye, passes the bench phantoms (parallel_vessels, empty_field), which already carry tree_segment and strand. Base: 13 roles, TREE_ROLES (0, 1) exists, 14 description keys with 'roles' among them, validate demands meta['roles'] == list(ROLES).
  * capillary spec v3: twelve roles as the instrument text has them; eye_plan is wiring.eye_plan, NOT capillaries.eye_plan (FINDING); network/check_field signatures agree; waves 3/4/5 agree; flow=True raises NotImplementedError until K; 9000-9023 not named there.
  * references: every script named exists (edge_cases.py is under judging_instrument/engineering/tools/).
  * forms/out/splits.json: the forms experiment's ROSE-1 fit list is train_01,02,04,05,...; its check list 03,06,...,30; version 3's check part (02,05,...,29) is the half of that fit list that was never rendered (as for OCTAGON); layouts exist for all 30.
  * built tests: no stored digest of a picture of the chain exists (digests are run against run); REFERENCE_SCAN_SHA256 is of the measures' own picture. T-A20 would be the first stored digests of float maps, against 1.3 point 9.
  * test_octa_package.py::test_the_package_says_what_each_of_its_modules_holds needs a paragraph in octa/__init__.py for every new module and in vnv/__init__.py for every vnv/octa_*.py.
  Next: journal (departures the text may have missed), v2 against v3 for dropped content, the grader/sets code for calibrate_large, then write review.md.
- 03:17 UTC: no new coordinator note. More verified (scripts in work/): ta20.py: the one case of T-A20 that the built core can run gives 0.697 (capillary factor 1.222 with 2.11 looks seen on the axis; wide vessel 1.755), the text asks 0.74 +- 0.04. seglen.py: one segment of the node table (what a tree_segment names) is 39 um in the median in a 3 mm field of seed 11; a vessel between forks has 7 of them (261 um). port_roles.py: with the twelve roles of the port swapped in, the built SOURCES work as they are (phantoms and adapter write 0 and 7; check_network accepts; a network with twelve names is read under the base's tables); only tests/octa_helpers.py fails to import and tests hold literal numbers. Harness reader eval/code/simset.py agrees with 7.3 (a fifth test rose1_svc_dvc exists). a6_motion_strip.py adds dy to the row index (sign of an offset is not said in the text). draw(amount=0) gives background 1 and tails 1, which the built core refuses: package 10 "now" needs a provisional scan that the text does not define. Now writing review.md.

## 03:34 UTC, 4 December 2026: last checks, the review closed

- After the review was written I ran four more things and worked them into `review.md`:
  `work/plateau_weibull.py` (the reference column of 3.7 under the Weibull law at 0.60, one pair, 8
  looks: 1.961, 1.716, 1.546 at 0, 11, 18 um; the text quotes 1.96, 1.72, 1.56 from the raw-volume
  check), `work/rendered.py` once more with a look at the rows it counts (a row of a rendering has
  `source` "candidate" or "planted" and a seed, or a `variant` that is not "real"; the result is as
  before: 3 of 10 ROSE-1 scans and 6 of 14 OCTAGON eyes of the named check parts have such rows),
  `pytest --collect-only -p no:cacheprovider` with `PYTHONDONTWRITEBYTECODE=1` on the eight test files
  of the built core (171, 72, 90, 153, 225, 96, 48, 85: the counts of 9.2; the checkout was clean
  before and after by `git --no-optional-locks status`), and the built tests that read cached files
  (five functions, 14 cases), by which finding D4 was corrected.
- Read again, line by line, the places of the findings A1, A2 and B1 to B8 in the text and in the
  code (`scene.py:1144-1145`, `vnv/octa_measures.py:2275, 2303`, `tests/octa_helpers.py:37-38`,
  `randomise.py:566-584, 633-645`, `tests/test_octa_package.py:1158-1209`, capillary specification 3
  lines 631 to 671 and 1782 to 1791). They stand as written; B7, B8 and B4 (b) got a sharper sentence
  of evidence each.
- The reviewed text was unchanged all the while (md5 4b8db65a..., 4,701 lines). Coordinator notes at
  03:34 UTC: 0220 and 0245, none newer.
- State: `review.md` is complete (2 A, 8 B, 25 C, 12 D; verdict: can be built from after the findings
  are worked in). What a successor could still do is in its last section ("What I did not check").
