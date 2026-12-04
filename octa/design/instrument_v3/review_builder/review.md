# Instrument specification version 3: review from the builder's side

Written 4 December 2026, 02:50 to 03:34 UTC. Reviewed: `design/instrument_v3/instrument_spec_v3.md`
(4,701 lines, md5 4b8db65a1a1370aed1d08c8256667dfe, as it stood at 02:48 UTC), with `changes.md` and
`not_taken.md` beside it. Held against: the built core (`scratchpad/wt/octa_base`, branch
`wip/octa-instrument`, tip 7315828; read, imported and run, not changed), capillary specification
version 3 (`design/v3/capillaries_spec_v3.md`, md5 52e1cf80...), `retina/interchange.py` and
`retina/layers.py` of the development branch at 3cbe420 (read with `git show`), the stand-in networks
in the cache directory, the reference scripts that the text names, and the harness's reader
(`octa/eval/code/simset.py`). Coordinator notes read: 0220, 0245, `LAST_CHECK_RESULT.md`; none newer
appeared up to 03:34 UTC. Nothing of the colleague's files was changed. My scripts are in
`review_builder/work/`, my log in `review_builder/log.md`.

The question of this review: can a builder build from the text, and does the text fit what is built
and the other specification. Whether a claim is stronger than its experiment is the other reviewer's
side; where I met such a claim on the way and could test it by a run, it is here.

## Verdict

**Can be built from after the findings are worked in.** The text is right about the built core nearly
everywhere I looked: every public name and signature of 1.1, the 28 fields, the 74 and 78 evidence
entries, the 21 numbers of the randomiser, the streams, the record keys of 3.12, the depth axis, the
border and the reach numbers agree with the code (section 2 below). The Weibull law of 3.7 can be
built from its paragraph alone and returns the table. The unit V with a correlation along depth, which
the text calls untested, comes out within 1 % of what the built chain renders.

What stands in the way of a builder: one call that the other specification does not have
(`capillaries.eye_plan`), one rule that is stated with two values (the tail by calibre), one test of
package C that fails on unchanged code (T-A20, measured), a unit of "a whole vessel" that the exchange
format does not give for drawn vessels (a `tree_segment` is 39 um long), files that three builders
side by side all have to write, and about twenty places where a builder guesses. Four statements
about what the built core does with roles are wrong, by a run. And nine pictures of the check parts
that 4.3 names as unread have renderings in the files of the forms experiment (A2). None of this
needs an experiment; all of it is text.

Counts: 2 findings A, 8 B, 25 C, 12 D.

## What I ran (each a script in `review_builder/work/`)

| Script | What it shows |
|---|---|
| `sigs.py` | every public name, signature, record field and constant of the six built modules |
| `check1.py` | presets, evidence counts, border, filter ends, reach, tail weights by the formula of 3.8, log-normal gains |
| `weibull.py` | the Weibull law of 3.7 built from the text alone: gains 1.1253, 1.3987, 1.9611, 2.1293 (c 0.60, P 1) and 1.0764, 1.2338, 1.5364, 1.6243 (c 0.35, P 3); mean 1.00003, CV 0.35007 for P 3 |
| `plateau_depth.py` | the reference column of 3.7 against the built chain on the vessels of T-A9 (a) |
| `plateau_weibull.py` | the same column under the Weibull law at 0.60 with one pair and 8 looks: 1.961, 1.716 and 1.546 at 0, 11 and 18 um along depth |
| `ta20.py` | the one case of T-A20 that the built core can render |
| `standins.py` | the stand-ins against `check_network` and against `interchange.validate` of the branch and of 3cbe420; counts of the synthetic network |
| `port_roles.py` | the built core with the twelve roles of the port swapped in, in memory |
| `seglen.py` | how long one segment of the node table is (seed 11) |
| `amount0.py` | the scan of `amount` 0 against the built core |
| `tables.py` | every number of the six built presets, held by eye against the tables of 3.3 to 3.11 and 4.2 |
| `rendered.py` | which real pictures have rows of renderings in the result files of the forms experiment |
| `xref.py` | cross-references: every test, risk, decision, question and requirement that the text cites exists |
| (a command, no script) | `pytest --collect-only` on the eight test files of the built core, with no cache and no byte code written into its checkout: the counts of 9.2 |

---

## Findings

Severity: **A** wrong or stronger than its evidence; **B** cannot be built as written, or contradicts
built code or the other specification; **C** unclear or incomplete; **D** small. Line numbers are of
`instrument_spec_v3.md`.

### A. Wrong, or stronger than its evidence

**A1. What the built core does with roles, and what the port breaks.**
*Where*: D24, evidence column (line 158); 2.1 (553 to 554); 10.2 C, point 5 (4177 to 4181); 12, list
item 6 (4677 to 4678) and "what changes", point 1 (4686 to 4687: "the role lookups (T-C9) are what lets
the built core read a network of twelve roles at all").
*Evidence*: `scene.py:1144-1145` and `vnv/octa_measures.py:2275, 2303` take the drawn role from
`interchange.TREE_ROLES[0]` and find one role by name, "capillary of a bed", which the port keeps
(its role 7). Only `tests/octa_helpers.py:37-38` looks up "kept vessel of the node table", the name
that the port changes. `scene.py:888-894` already takes the range of `role` from `meta["roles"]`.
Run (`port_roles.py`): with the twelve roles of capillary specification 3 swapped into
`interchange`, the phantoms and `legacy_network` write the roles 0 and 7, which are right under that
table, `check_network` accepts them and `interchange.validate` passes; with the thirteen roles of the
base installed, a network that carries the twelve names is accepted and a scene is built. What fails
is `tests/octa_helpers.py` at import (`ValueError: tuple.index(x): x not in tuple`), and with it every
test file that imports it; and eleven test lines hold the numbers 9, 0, 12 and 13 as roles
(`tests/test_octa_scene.py:302, 453, 553, 558, 562, 1953, 1968, 2172, 2282`,
`tests/octa_helpers.py:271`, `tests/test_vnv_octa_measures.py:2541`).
*Remedy*: "The sources of the built core read a network of twelve roles as they are: the drawn role is
`interchange.TREE_ROLES[0]`, the one role found by name is 'capillary of a bed', which the port keeps,
and `check_network` takes the range of `role` from `meta["roles"]`. What the port's work package A
breaks is the tests: `tests/octa_helpers.py` finds 'kept vessel of the node table' by name and fails
at import, and eleven test lines hold role numbers. Package C replaces the lookup by name in the two
sources (so that a later renaming cannot break them) and makes the helpers and those tests read the
format's tables." Strike "at all" in 12, and strike "`check_network` takes the range of `role` from
`meta["roles"]`" from the work of C (it is built).

**A2. Nine pictures of the check parts "named now" have been rendered and held beside the real ones.**
*Where*: 4.3, "Check parts, named now" (2137 to 2154): ROSE-1 `train_02, 05, 08, 11, 14, 17, 20, 23,
26, 29` and fourteen OCTAGON eyes "that it never rendered", with the definition "'Unread': no
rendering of a layout of the picture exists, and no fit has held a rendering against it"; D18 (c);
R25; the lists that `vnv/octa_fit.py` is to hold as file names (2153).
*Evidence*: `rendered.py` over the result files of the forms experiment (`octa/forms/**/*.jsonl`; a
row counts when its `source` is "candidate" or "planted" or its `variant` is not "real"; such a row
holds the measures of a rendered picture under the identifier of the real one, with its seed). Rows of
renderings exist for **`train_02`, `train_05`, `train_08`** (12 rows each, in
`out/first_look__rose1__hand.jsonl`, `..._hand_w14`, `..._self`, `..._self_w`: the three candidate
forms on hand and tracer layouts) and for six of the fourteen OCTAGON eyes: **`10-19_1_L`,
`10-19_2_L`, `20-29_1_L`, `20-29_2_R`** (`out/first_look__octagon__self*.jsonl`,
`out/planted__octagon__self*.jsonl`) and **`30-39_1_R`, `60-69_1_R`**
(`fit/out/floor__octagon__self_w.jsonl`: eight rendered variants of the floor beside the real one,
which is the experiment that 3.9 quotes). The experiment's own log says what the first look was
(`octa/forms/log.md`, 260 to 265, 410 and 467 to 468: "the three candidate forms at their start
values beside the real pictures"; "ROSE-1 in numbers (six fit scans, one seed, the three
candidates)"; the calls `octagon self limit=8 seeds=1` and `rose1 self_w limit=6 seeds=1`): its
first six ROSE-1 fit scans are `train_01, 02, 04, 05, 07, 08`. Without such a row: `train_11, 14, 17, 20, 23,
26, 29` and `30-39_2_R`, `30-39_2_L`, `40-49_1_L`, `40-49_2_L`, `50-59_1_L`, `50-59_2_R`, `60-69_2_R`,
`60-69_2_L`. This is a lower bound: I read the `.jsonl` files only, and nothing of AROMA showed in
them.
*Remedy*: "The check part of A3 is the seven scans `train_11, 14, 17, 20, 23, 26, 29`; of T3 (and T6)
the eight eyes `30-39_2_R`, `30-39_2_L`, `40-49_1_L`, `40-49_2_L`, `50-59_1_L`, `50-59_2_R`,
`60-69_2_R`, `60-69_2_L`. The lists are made by a script that reads every result file of the forms
experiment, the first look, the planted runs and the floor runs among them, and the script is kept
with the lists. The three scans and the six eyes that were rendered join the fit parts." And R25:
"seven scans of ROSE-1, eight eyes of OCTAGON".

### B. Cannot be built as written, or contradicts built code or the other specification

**B1. `capillaries.eye_plan` does not exist in the capillary specification.**
*Where*: 7.1 (2982 to 2984: "`capillaries.eye_plan(state, nodes, params)` ... the names are those of
capillary specification 3, section 1.1").
*Evidence*: capillary specification 3, 1.1: `eye_plan` is a function of `wiring.py` (its lines 398 to
424; "`wiring.eye_plan`" at 2254 and 3395), with the signature `eye_plan(state, nodes, params=None,
layers=None, drawn_rule=None) -> EyePlan`; `capillaries.py` gives `PARAMS`, `parameters`, `eye_layers`,
`check_field` and `network` (472 to 482). `network` and `check_field` are as the instrument text has
them.
*Remedy*: "`wiring.eye_plan(state, nodes, params)`" in 7.1; or ask the capillary specification that
`capillaries` gives `eye_plan` on, as it does `PARAMS`.

**B2. The weight of the tail by calibre: a formula and four numbers that are not of that formula.**
*Where*: 3.8, lines 1463 to 1464 against 1471 to 1474; T-A11 (3828 to 3829: "the weight of 3.8 for its
calibre within 5 %").
*Evidence*: the formula is `tail_weight x min(1, (1 - exp(-d / h0)) / (1 - exp(-35 / h0)))`. With h0
37.5 um and `tail_weight` 0.61 it gives 0.406, 0.540, **0.610, 0.610** at 19.4, 28.9, 37.5 and 47.0
um (`check1.py`). The text says "the weights are 0.41, 0.54, 0.64 and 0.72": those are the formula
without its `min(1, ...)` (0.635, 0.718). With the cap no vessel has a weight above the preset's, so
the option cannot give the 0.71 at 47 um that it was made for; without the cap `tail_weight` is no
longer the largest weight.
*Remedy*: decide and say one. Either "(1 - exp(-d / h0)) / (1 - exp(-35 / h0)), not capped: 0.41, 0.54,
0.64, 0.72 at the four calibres and 0.16 under a capillary of 6.5 um; a vessel wider than 35 um has
more than `tail_weight`", or keep the cap and print 0.61 and 0.61. T-A11 then names two calibres on
either side of 35 um with their numbers.

**B3. T-A20 fails on unchanged code: the chain does not give the quotient of the gains.**
*Where*: 9.3, T-A20 (4012 to 4017): the speckle factor of a lone capillary of 6.5 um over that of a
vessel of 60 um "is, within 0.04, 0.74 (lognormal 0.45, `plus_one`)", 0.63, 0.71, 0.57; the same
quotients in 3.7 (1223 to 1226).
*Evidence*: `ta20.py`, the built core as it is, `angiovue_3mm` on the small pattern, 8 seeds, twenty
depths 60 + u um, the A-scans on the axis: capillary factor 1.222 (1.231 in volume 0, 1.214 in volume
1), wide vessel 1.755 (1.763 and 1.746), quotient **0.697** (0.698 and 0.695); the window of the test is 0.70 to 0.78.
Why: the A-scan on the axis sees 2.11 looks, not 2.3 (the beam averages the looks over the width of
the lumen), and the largest value is taken over two cells of unequal signal. The three other cases
cannot be run before C; by the same mechanism they lie below their quotients too.
*Remedy*: "T-A20 holds the first case at the number that the built core gives before package C is
begun (0.697 here), within 0.02, and the three others at numbers that C measures and writes into this
text beside the quotient of the gains (0.740, 0.625, 0.713, 0.574), which they lie below because the
beam averages the looks over the lumen." And in 3.7: "the quotient of the gains under the axis; the
chain renders 0.70 for the first".

**B4. The files that builders of one stage all have to write.**
*Where*: 10.2 (4121 to 4123: "no two builders of one stage write one file"), the table (4130 to 4140)
and 4146 to 4148 ("Two files belong to nobody's branch ... `tests/test_octa_package.py` ... and
`setup.py`").
*Evidence*, all in built tests:
(a) `tests/test_octa_package.py:277-291` (`test_the_package_says_what_each_of_its_modules_holds`)
asks a paragraph in the docstring of `octa/__init__.py` for every module of `octa/` and a line in
`vnv/__init__.py` for every `vnv/octa_*.py`. So 6 (`compose.py`), 7a (`motion.py`), 8a (`labels.py`)
and 10 (`dataset.py`) each edit `octa/__init__.py`, and 9 and 11 (and whoever writes
`vnv/octa_continuity.py` "now") each edit `vnv/__init__.py`, or their branch is red. Neither file is
in the table. The build journal says the same of the last round ("octa/__init__.py gets its paragraph
... One conflict in each is to be expected", report of package 4).
(b) `tests/test_octa_package.py:1158-1209`
(`test_the_acquisition_acts_on_every_setting_of_a_scan_or_refuses_it`) fails as soon as package 6
lets `signal` act: on the scan of that test (background 0) `signal` -0.1 changes no picture by the
formulas of 5.2 (the flow factor is clip(0.9 / 0.5, 0, 1) x 10^0 = 1 and there is no noise), so
`without_effect` is no longer `["tilt_angle"]`. 10.2 says of package 6 that "the tests that hold them
refused become tests that they act" (4290); this one is not of that kind (it holds that a setting acts
*or* is refused, and fails on a setting that does neither on its scan), and it stands in a file that
the table gives to C and 7b and that the paragraph gives to nobody.
(c) The table gives `tests/test_octa_package.py` to C and to 7b, and `setup.py` to 10, 9 and 11; the
paragraph under it says both are edited only at a merge.
(d) `octa/__init__.py` also says "The chain has no static noise, no tails, no reflectance and no
motion yet": 6 and 7b each change that sentence.
*Remedy*: add to the table a row "written at a merge, by whoever merges, one package at a time:
`octa/__init__.py`, `vnv/__init__.py`, `tests/test_octa_package.py`, `setup.py`"; say that a builder
adds the paragraph and the seam tests of the package on the package's branch and that whoever merges
resolves the one conflict each; give 6 the change of `test_the_acquisition_acts_on_every_setting_of_a_scan_or_refuses_it` by
name (its scan gets `background` 1, or `signal` joins `tilt_angle`); strike "no two builders of one
stage write one file".

**B5. For drawn vessels the format has no name for a whole vessel.**
*Where*: Q16 (4653: "A name for a whole vessel ... **Met**"); 6.5 (2669 to 2672: "A vessel is kept or dropped whole: for the pieces of the
roles `interchange.TREE_ROLES` the pieces of one `tree_segment`"); the `Policy` field `whole` (2681
to 2682); 10.1 (d) (4105 to 4117).
*Evidence*: capillary specification 3, 1.3: "`tree_segment` of a drawn piece is ... the row of the
node table on whose segment the piece lies"; its 3.4, rule 1: a segment is the straight line between
two rows, cut into pieces of at most 12 um, and the rows of a stem lie at most 25 um apart. Measured
(`seglen.py`, `network.generate(11)`, the 1,707 segments in a 3 mm field at the fovea): a segment is
39 um long in the median (quartiles 34 to 44 um, 95th percentile 52 um), and a vessel between two
forks is 7 segments (quartiles 4 to 11) and 261 um. So for a drawn vessel "whole" is a stretch of
three or four pieces: the level of `policy_thin` and `policy_deep` is asked of every 40 um by itself,
and a drawn vessel near the level comes out dashed in stretches of four pixels. The stand-ins of
10.1 (d) hide it: there one `tree_segment` is one vessel of 3 mm.
*Remedy*: "For drawn pieces a vessel is the chain of drawn pieces between two nodes at which other
than two drawn pieces meet (a fork or an end of the drawn vessels in what the network holds); `labels`
finds the chains in the network itself, from `a`, `b` and the drawn roles. `tree_segment` names one
straight segment of the node table, about 40 um, and is not used to group. The named stand-ins get
their chains by the same rule." Or ask the capillary specification for a column that names the
vessel between two forks. Q16: "met for the vessels of the beds (`strand`); for drawn vessels the
instrument builds the chains".

**B6. T-DS1 asks the same bytes of rows that hold seconds.**
*Where*: T-DS1 (3921 to 3924: "a run into a fresh directory gives the same bytes ... give the same
tables as one run") against 7.2 (3066 to 3070: the row of a scan holds "the seconds each step took").
*Evidence*: the two sentences; kept from version 2 (its lines 1889 and 2434).
*Remedy*: "the same bytes of every picture and label file, and the same rows and tables but for the
columns of time (`seconds_*`), which the test leaves out"; or the times go into `OUT/times/<id>.json`
and into no table.

**B7. Package 10 "now": the only scan that the chain takes cannot be asked for.**
*Where*: 10.2, package 10 (4375 to 4379: "before 6 and 7b: `--amount 0` with background, tails and
motion off is the only scan, and the command says so").
*Evidence*: 7.1 gives the calls of a scan as `draw(preset, s, amount, population, params=...)` and
`acquire(scene, s, acquisition)` (2990 to 2991). `amount0.py`: `draw(preset, seed, 0.0)` is
`Acquisition(background=1.0, tails=1.0, motion=0.0, ...)` and `acquire` refuses it ("it takes
background = 0.0 only"): at `amount` 0 the factor of the background is exp(0) and the tails are 1 + 0
(`randomise.py:574, 582`), and no number of `randomise.PARAMS` brings either to 0. The command of
section 7 has no option that switches background and tails off, and the text does not say by which
rule the command gets them off.
*Remedy*: "While `acquire` refuses a setting (packages 6 and 7b not merged), `write_dataset` renders
every scan with the refused settings at the values at which their steps do nothing
(`Acquisition(background=0, tails=0, motion=0)` and the like), says so in `run.json`, in the row of a
scan and in the README, and a test holds that this rule is gone when the nominal scan is taken."

**B8. The check of package 7a contradicts 3.5.**
*Where*: 10.2, 7a (4328 to 4329: "a plan at `motion` 0.5 is the plan at 1 with smaller offsets and
the same lines") against 3.5 (1002: "n ~ Poisson(`event_rate` x M)").
*Evidence*: with n drawn at a mean that follows M the two plans do not have the same lines; and the
reference (`answer_work/scripts/a6_motion_strip.py:75, 93`) draws n with `rng.poisson` and the raises
after the events, so that neither the events nor the raises of the plan at 0.5 are those of the plan
at 1.
*Remedy*: write the order of the draws of a plan as 5.3 does for the randomiser: "one uniform number
gives n by the inverse of the Poisson distribution (as the built randomiser draws the floaters of a
scan: `randomise.py:633-645`), so that the events at a smaller M are the first events of the plan at
1; then, for each of n events, line, u, s, g, width, two steps, hold, in this
order; the raises come from a generator of their own (key: volume, 1), one uniform and one
exponential number for every line; blinks last." And the test: "the events of the plan at 0.5 are the
first events of the plan at 1, with half the steps".

### C. Unclear or incomplete: where a builder has to guess

**C1. `shifts`: three signatures, three types; the sign of an offset is not said.**
*Where*: 1.1 (312 to 313: `cells_at_a_scans(..., shifts: np.ndarray | None)`); 10.2 (4275 to 4276:
`tail_weights(..., shifts: tuple[np.ndarray, np.ndarray] | None)`; 4321 to 4324: `motion.shifts(...)
-> tuple[np.ndarray, np.ndarray]`, "and where the limit acted"); 3.5 (1021 to 1023); 6.1.
*Evidence*: the three lines; and the reference adds dy to the row index
(`a6_motion_strip.py:119-135`: `r0 = MARGIN + FINE * line + 1 + dy`), so a positive y of its step
moves the place read towards the inferior edge, while the record of the built core calls the two
numbers "along x, along y" in a frame whose +y is superior. 7a, 7b, 8b and 6 (the calibre map "read
through the displacement") are built by different people and all need one convention.
*Remedy*: "A shift is an integer array of the shape (rows, columns, 2): fine columns and fine rows by
which the A-scan (i, j) reads its cells; `motion.shifts` returns it and a mask of the A-scans whose
shift the reach cut. An offset (dx, dy) in um is in the frame of the eye: the A-scan reads at column +
rint(dx / f) and row - rint(dy / f). The sum of offset and strips is formed in um, then rounded with
`numpy.rint`, then limited." `cells_at_a_scans`, `tail_weights` and `labels` take that array.

**C2. The reference column of the unit V: what a builder guesses, and what it costs.**
*Where*: 3.7 (1237 to 1247); T-A21.
*Evidence*: `plateau_depth.py`. Under my reading (cells j while `looks_max` - j p > 0, which is 8
cells; normals also of the cells that the Gaussian reaches outside the lumen; log-normal 0.45) the
column gives 1.5428 and 1.4080 at 11 and 18 um, and the built chain renders 1.532 to 1.538 and 1.396
to 1.399 on vessels of 40, 60 and 100 um (1.729 to 1.734 for 1.7414 without a correlation): within 1
%, so the 2 % of T-A21 holds. Under the Weibull law at 0.60 (one pair, 8 looks, `plus_one`) the same
reading gives 1.961, 1.716 and 1.546 at 0, 11 and 18 um (`plateau_weibull.py`), where 3.7 and 3.15
quote 1.96, 1.72 and 1.56 from the model volumes of the raw-volume check: the same within 0.3 % at 0
and 11 um and 0.9 % lower at 18 um. So the construction can be built and gives the numbers of the
text; what follows is what I had to choose to get there. Not said: the key of the generator (the text writes `generator(0,
"plateau")`, the rule of 1.3 would give a volume and an index), whether the cells outside the lumen
have normals, and the order of the draws. At the largest correlation that `acquire` takes (500 um:
170 cells to either side) the column is 348 cells x 200,000 numbers, 0.56 GB at once, and a built test
runs such a scan (`tests/test_octa_package.py:1129-1134`).
*Remedy*: "The normals of cell j are `speckle_normals(0, "plateau", 0, j, (1, 200000), 0.0,
speckle_depth_um)`: the chain's own function, so the cells about the column have their numbers as in
a scan. The column has the cells j = 0 ... while `looks_max` - j p > 0. It is computed in blocks of
columns, so that no more than 100 MB stand at once."

**C3. Tables of the Weibull law "made once for each pair (c, P) and kept".**
*Where*: 3.7 (1156).
*Evidence*: c is `speckle_cv` times the speckle setting, which the randomiser draws for every scan;
the table of P 3 has 2,097,152 values and their weights (34 MB; 0.6 s to make, `weibull.py`).
*Remedy*: "the last two tables are kept".

**C4. The tail by calibre: which pieces count, and which diameter.**
*Where*: 3.8 (1465 to 1468).
*Evidence*: "the pieces with lumen above the top of the slab": the top is given at A-scans and a
piece has two ends; not said whether the diameter is the network's or the drawn one (`scatter_inset_um`).
*Remedy*: "a piece counts when, at the A-scan that holds its middle, the upper end of its lumen
(least depth of its ends less its drawn radius) lies above the top of the slab; d is twice the drawn
radius".

**C5. 6.4 under the forms: two of the forms are missing from the rule, and how `labels` asks for the
noise level.**
*Where*: 6.4 (2608 to 2612; 2653 to 2655: "nothing else of the rule changes"); 10.2 (4294 to 4296:
"`static_noise` and `noise_gain` are what `labels` calls").
*Evidence*: theta_S is written with `scale` alone, and the removal clause with `tail_weight`; with
`scale_per_um` above 0 the level of the noise is another (3.9, line 1651), and with
`tail_by_calibre_um` above 0 the weight is w of 3.8. `static_noise(scene, fields, slab, unit, gain,
background)` takes drawn fields, not a level.
*Remedy*: in 6.4: "the scale of a zone is `scale` x (1 + `scale_per_um` x t), and the weight of the
tail is w of 3.8"; in 10.2: "`labels` gets theta_S as `static_noise(scene, fields of the constant
0.975, slab, unit=1, gain, background)`, not below one grey level; on the fine grid every fine pixel
has the value of its A-scan".

**C6. Quantities of a piece and of a vessel in 6.4 and 6.5.**
*Where*: 6.5 (2669 to 2672, 2707 to 2717); 6.2 (`centreline_<slab>`); `Policy` (2676 to 2700).
*Evidence*, each a guess for the builder of 8a: (i) when a piece "reaches a slab" (the label
`lumen_<slab>` is defined by cells and fine pixels, not by pieces); (ii) the level of a vessel is
"the mean, over its pieces" of gain_S x ridge / theta_S, and `ridge` is defined at fine pixels: at
the middle of a piece, or the mean along its line; (iii) `draw` "line": the thinned lines of the slab
restricted to the chosen vessels, or the lines of the chosen vessels thinned by themselves (they
differ at junctions); (iv) `ring_um` where the field holds no zone (the bench phantoms have their
fovea 100 mm away); (v) what `labels` does for a policy whose slab was not asked for; (vi) whether
`policy_rose` is an array of `labels` and an entry of `LABELS`; (vii) the dtype of a policy label.
*Remedy*: one sentence each, for example: "(i) a piece reaches a slab when one of the cells of its
lumen at the A-scan of its middle belongs to the slab; (ii) the ridge of a piece is e_S at the fine
pixel of its middle, read through the scan; (iii) all centre lines of the slab are thinned once and
the pixels kept whose piece belongs to a chosen vessel; (iv) without a zone a ring holds nothing, and
the label is empty; (v) such a policy is left out, with a note in the result; (vi) `policy_rose` is
no array: the harness joins the two folders; (vii) bool".

**C7. T-L12 against `level_unit` "sd".**
*Where*: T-L12 (4031 to 4033: "on 20 noise seeds of one scene every policy label is the same array
(it does not read the noise)"); `Policy.level_unit` (2686 to 2688: "in SDs of the grey of the shot's
picture of the slab above its mean"); the principle (2491 to 2504).
*Evidence*: the mean and the SD of the grey of a shot's picture move with the noise that was drawn,
so a vessel at the level flips between seeds; T-L11 asks that every field of a record acts.
*Remedy*: "T-L12 holds for records of the unit `noise`. With the unit `sd` a label reads two numbers
of the drawn picture, its mean and its SD, and nothing else of it; the test then asks that two seeds
differ only in vessels whose level lies within 0.05 SD of the cut." Or define the two numbers on the
expected picture and say how.

**C8. `looks_gain` over a map.**
*Where*: 6.4 (2604: `looks_gain(c, n_v,S)` at every fine pixel).
*Evidence*: built `looks_gain` takes one number and averages 200,001 quantiles
(`presets.py:430-464`).
*Remedy*: "`labels` reads the gain from a table at n = 0, 0.05, ..., `looks_max`, linear between".

**C9. One network per field, or per scene; the name of a kept network.**
*Where*: 7.1 (2981 to 2991: "for every field its network"; 3029 to 3036: the fixation offset is drawn
per scene "(eye, field, preset)" and "the network is asked for at that centre"); 7.3 (3102:
`networks/<eye>_<field>...`); 7.1 (2987: "the four files of each `<eye>_<field>` prefix").
*Evidence*: two presets of one field name (`angiovue_3mm` and `plex_3mm` at `fovea`) have two centres
and so two networks, and one file name. How `<eye>` is written in a prefix (padded or not) is not said.
*Remedy*: "A network is made per scene. With `--keep-networks` it is written as
`networks/e<eye>_f<field>_p<preset number>`; `--networks` reads `e<eye>_f<field>` (the eye padded as
in `<id>`) and, where it exists, the file of the preset first."

**C10. The columns of `scans.parquet` and `eyes.parquet` are nowhere listed.**
*Where*: 7.2 (3068 to 3070), 7.3, 7.4 (`TABLES`).
*Evidence*: format version 1 "covers ... columns, units", and the text names groups ("the settings of
the acquisition, the events and strips, the counts") and no column.
*Remedy*: a table of columns with type and unit in 7.3, or the sentence "the columns are decided by
package 10 and reviewed before the first data set leaves the machine; events and strips are JSON text
in one column each".

**C11. T-DS6 against the clip of the fixation offset with `--networks`.**
*Where*: 7.1 (3032 to 3035: "each axis is clipped to +- (its margin less the border of 2.1) instead");
T-DS6 ("none beyond 0.3 mm").
*Evidence*: with a margin of 0.4 mm the clip is 0.310 mm for `angiovue_3mm` and 0.239 mm for
`triton_6mm`; before the capillary model is in the package T-DS6 can only run with `--networks`.
*Remedy*: "clipped to +- min(0.3 mm, margin less border)".

**C12. `--flow` "before the first eye is grown".**
*Where*: 7.1 (2993 to 2995).
*Evidence*: capillary specification 3 (its line 4518): `network(..., flow=True)` raises
`NotImplementedError` until K; the command has no state before it has grown an eye.
*Remedy*: "at the first network, before any file of a scan is written; the run then ends as a usage
error and leaves `run.json` alone", or ask the capillary specification for a name that says whether
the solve is in the package.

**C13. "The digest of the preset with its forms" has no home.**
*Where*: 6.7 (2870 to 2872), 7.3 (3167 to 3172), 6.5 (`POLICY_EVIDENCE`).
*Evidence*: package 9 writes the state of the renderer on which a cut was calibrated and package 10
decides from it whether a cut is "calibrated for these pictures"; no function gives the digest, no
package lists one, and "the version of the package" changes with every commit.
*Remedy*: "`presets.digest(preset) -> str`: SHA-256 of the fields of the preset as JSON with sorted
keys (package C, public). A calibration is a record (preset digest, slab, pixel size, eyes, cut,
width curve) in `labels.CALIBRATIONS`; a data set says 'calibrated' when the digest of its preset and
its slab and pixel size are those of a record. The version of the package is recorded and not
compared."

**C14. What the README is computed from.**
*Where*: 7.4 (3192: "the list of 8.6, as text of the module"; 3197: "the lines of 4.7 that hold for
the presets of the run"; 3212 to 3213: "the list of
`test_the_numbers_that_rest_on_all_scans_of_rose_are_known` is printed").
*Evidence*: a module cannot import a test; the built code marks those numbers by the words "all 39
scans" in their evidence (`presets.py:580-583`); the fourteen lines of 4.7 with their column "holds
for" exist only as a table of this text.
*Remedy*: "`presets.rests_on_all_scans(name) -> tuple[str, ...]` gives the places whose evidence says
so (package C; the test reads it). `presets.NOT_CLAIMED: tuple[tuple[str, tuple[str, ...]], ...]`
holds the lines of 4.7 with the presets each holds for (package C; T-P7 reads it, the README prints
it). `dataset.KNOWN_MISSES` holds the list of 8.6 (package 10)."

**C15. Packages 9 and 11: functions without a signature, an option without a definition, and an
order that the table has the wrong way round.**
*Where*: 10.2, 9 and 11 (4388 to 4420); 4.3 (2156 to 2162; step 2, rules 4, 5 and 8); 6.7; 6.8; T-F1
(3943); 8.8.
*Evidence*: (i) no public name of `vnv/octa_fit.py`, `vnv/octa_graders.py`, `vnv/octa_continuity.py`
or `vnv/octa_report.py` has a signature (`calibrate_large` is named and no more); (ii) "each free
number with its interval" (2220): how an interval is computed is not said, nor how the minimum is
searched with a discrete `looks_max`; T-F2 holds the fit to "its interval"; (iii) `--labels` stands in
T-F1 and nowhere else (version 2 defined it in its 6.5; version 3 dropped the sentence); (iv) the
joint fit keeps "the beading along strands and the measures at equal length of line" out of its cost
and guards with them (rules 4 and 8 (c)): those are functions of `vnv/octa_continuity.py`, which the
table gives to package 11, "after 9"; (v) the fit eyes, the calibration eyes and the report eyes need
"grown eye, plan, network, surfaces, scene" in memory for one eye, field and preset; that chain
stands only inside the loop of `write_dataset`, and "the command by which its fit eyes ... are
rendered" (4385) would have a fit render through files.
*Remedy*: (i) a block of signatures as 10.2 has for `compose.py` and `motion.py`, at least
`calibrate_large(pictures, truths, pixel_um, cuts_um=...) -> dict`, the five rules, `estimator`,
`joint_fit(preset, layouts, candidates, seeds) -> dict`, `continuity(picture, um, valid) -> dict`;
(ii) "the interval of a number is the 2.5th to 97.5th percentile of its fitted value over 200
bootstrap draws of the layouts; the minimum is searched on a grid of `looks_max` with a bounded
search of the two others in each"; (iii) define `--labels` in 4.3 or strike it from T-F1; (iv) split
11: "11a `vnv/octa_continuity.py` with T-K1, now; 9 needs 11a"; (v) "`dataset.scene_of(eye, field,
preset, seed, ...) -> (Scene, meta)` is public (package 10) and is what the fit and the report call".

**C16. The six new entries of `EVIDENCE`, and T-P7.**
*Where*: 4.1 (2064 to 2070), T-P2, T-P7 (3992 to 3995), 10.2 C point 1.
*Evidence*: an entry begins with one kind and a colon (`presets.py:26-36`), and a built test holds
the kinds of every field of the six presets as six letters (`tests/test_octa_presets.py:868-878`).
T-P7 asks that the entries of `look_law` "say 'lognormal' and name the raw volume with kind R only
for the form that it supports": the value held is `lognormal`, which R does not support, so no entry
of any preset can begin with R, and the text gives no kind for the six new places.
*Remedy*: give the six entries: for example "`look_law`: 'A: lognormal, the form with which every
number of this preset was set (A2, A4). Not the form that the raw volume shows (R: Jie et al. 2026,
doi:...: Weibull).'; `speckle_pairs`: D or A as the table of 3.7 has them; `looks_rule`: A;
`tail_by_calibre_um`, `noise.0.scale_per_um`, `noise.1.scale_per_um`: A, 'off'." And T-P7: "the
letter R stands at the head of no entry of a preset; an entry that names the raw volume names the
form and no number".

**C17. T-C9: where the lookup of a role lives, and a clause that no test can hold.**
*Where*: T-C9 (4000 to 4007); 2.1 (543 to 552).
*Evidence*: the phantoms of `vnv/octa_measures.py` need the lookup as well as `scene.py`, and the
measures import nothing of `octa/` (the journal: "would need the measures to import the presets or a
second list of names"). "No source ... finds a role by ... a literal number" cannot be read off a
source: a search finds `ROLES.index`, not a number that is used as a role.
*Remedy*: "The lookup is three lines and stands twice, as a private function of `scene.py` and of
`vnv/octa_measures.py`, each given the tables; a test holds the two equal under both tables. T-C9
searches the sources for `ROLES.index`; that no number is used as a role is held by running the
helpers, the phantoms and the adapter under the port's tables, swapped in by the test."

**C18. Nobody writes the documents between C and 11.**
*Where*: 10.2, table: only C ("the documents of the branch") and 11 name documents.
*Evidence*: `CLAUDE.md`, `README.rst`, `docs/model.md` 12.1 and 12.5, `docs/validation.md` 7 and
`octa/__init__.py` say that `acquire` refuses the nominal scan and that the chain has no noise, tails
or motion; with 6 and 7b merged that is false, and 11 waits for the capillary port. `CHANGELOG.rst`
is in no package's list.
*Remedy*: "Every package changes, in the documents of the branch, the sentences that its merge makes
false and adds its lines to `CHANGELOG.rst`; whoever merges resolves them. Package 11 writes the
documents anew for the whole instrument."

**C19. Which stand-in a data set can be read from.**
*Where*: 10.2, package 10 (4375 to 4379: "written by a test from the stand-ins of 10.1 with
`interchange.save` where they pass the format"); T-DS1, T-DS2; 10.1 (a).
*Evidence*: `standins.py`: `interchange.validate`, of the branch and of 3cbe420, refuses
`gate_network()` and `little_eye()` (its first refusal names nine and six missing keys of the
description; the tables lack columns of the format as well) and passes only the bench phantoms (`parallel_vessels`, `empty_field`).
The phantoms have their fovea at (100, 100) mm, so every zone label and `policy_deep` are empty on
them; through `--legacy-networks` there is no harness folder at all. And the capillaries of 10.1 (a)
have bed 0 with the role "capillary of a bed", a pair that the port's own table (2.1: role 7, beds 1
to 3) does not have.
*Remedy*: "Package 10 adds `tests/octa_helpers.as_format(tables, layer_grid)`, which makes a network
of the helpers into one that `interchange.validate` passes (nodes in their order, the columns and the
fourteen keys, a flat layer grid), and T-DS1 and T-DS2 run on the named network of 10.1 (d) through
it, so that a harness folder holds a zone and a deep label. The capillaries of 10.1 (a) get bed 1."
(Bed 1 changes no picture: the chain reads no bed.)

**C20. The check part of A6 and P6.**
*Where*: 4.3 (2151: "two of every three pictures in the sorted order of their identifiers | every
third").
*Remedy*: "the pictures at the places 3, 6, 9, ... of the sorted identifiers, counted from 1".

**C21. Keys of the generators of the steps that are not built.**
*Where*: 1.3 point 4 (459 to 462); 3.5, 3.8, 3.9, 3.10, 5.2; 10.2 (`zone_fields`, `texture`,
`reflectance`).
*Evidence*: the rule is "its volume and an index ... else 0"; a built test fixes the noise of a zone
at `generator(seed, "noise", 0, zone)` (`tests/test_octa_package.py:1097-1100`). For `plan`,
`strips`, `texture`, `floaters` the key is left to the builder, and for the floaters also the order
of the five numbers of each and the sign of v.
*Remedy*: one line in 1.3: "`plan` (volume, 0); `strips` (0, 0); `tail` (volume, cell + 1000);
`noise` (0, zone); `texture` (volume, 0); `floaters` (0, 0), for each floater in turn centre u,
centre v, length, width, angle, depth; `plateau` as 3.7 says. u grows with x and v with y."

**C22. The seeds that the instrument keeps for itself.**
*Where*: 4.3 (2164), 6.7 (2861), Q21 (4658).
*Evidence*: capillary specification 3 does not name the seeds 9000 to 9023; its own report and
calibration run on eyes that it chooses.
*Remedy*: a sentence for the capillary specification and for the coordinator's list: "the seeds 9000
to 9023 are the instrument's fit and calibration eyes; no report, panel or check of the capillary
model uses them".

**C23. `record["forms"]` leaves one form out.**
*Where*: 3.12 (1897 to 1898) against 3.15 (1992 to 1993: "the record of a shot carries them"; 2004).
*Evidence*: `scale_per_um` of the two zones is a form of 3.15 and is not among the six keys.
*Remedy*: add `scale_per_um` (two numbers).

**C24. T-A20 stores digests of float maps; the two tests it names store none.**
*Where*: T-A20 (4008 to 4011) against 1.3 point 9 (481 to 492: "a test compares arrays within one
environment and a stored number with a tolerance ... One stored digest spans machines").
*Evidence*: `test_the_first_check_of_the_core_on_the_synthetic_network` holds windows of five
statistics and no digest; T-A1 compares two runs. No built test stores a digest of a picture of the
chain (`REFERENCE_SCAN_SHA256` is of a picture that the measures' test draws itself).
*Remedy*: "T-A20 stores, for a shot of each preset on `little_eye()`, the SHA-256 of the 8-bit
pictures, with the note of `REFERENCE_SCAN_SHA256`, and of `linear` and `clean` their mean, their SD
and the values of twenty fixed pixels to 1e-6; and the builder compares every array of the head with
the tip before C once, on one machine, and says so in the report of the package."

**C25. The joint fit of `angiovue_3mm`: what of the Edinburgh regions enters the cost.**
*Where*: 4.3, the table of parts (2146 to 2147: the fit part of A3 is ROSE-1 scans and "all 30"
regions) and step 2, rules 3 and 4 (the cost is the sum over four statistics: ridges over V, the
judge's beading, the grain of wide vessels, V over W).
*Evidence*: a region is measured "as a small picture without zone and without wide vessels"
(`vnv/octa_measures.py:1516-1527`, `measure_regions`): it has no plateau V and no grain of wide
vessels, so three of the four statistics do not exist on it.
*Remedy*: "On the regions the cost has the statistics that a region has (the judge's beading, and the
ridges over the W of the region), in SDs between the regions; the two sets are added. The check is on
the ROSE-1 check scans alone." Or: "the regions are rendered and reported, and are in no cost".

### D. Small

- **D1.** Head (17 to 18): the code, tests and documents of the built core "cite sections of version
  2". They cite none (searched: no "specification", no section number in `octa/`, `vnv/octa_*`, their
  tests); the text says so itself at 4232. Remedy: "so that the journal of the build, the reviews and
  `changes.md`, which cite sections of version 2, still find them".
- **D2.** Q26 (4663) "asked in addition: that a network carries the names of its roles": `roles` is
  one of the fourteen keys of the format, and `validate` demands `meta["roles"] == list(ROLES)`
  (`interchange.py:496` at 3cbe420). Remedy: "met: `roles` is a key of the description".
- **D3.** 10.1 (d) (4113 to 4114): the bench phantom already has one `tree_segment` for every artery
  and one `strand` for every capillary (`vnv/octa_measures.py:2306, 2308`), and so have
  `octa_helpers.network()` and `little_eye()` (`tests/octa_helpers.py:127, 129`). Only
  `gate_network()` lacks names.
- **D4.** 2.3 (700) "the three tests that read the cached files (T-A18 (b), T-A19, T-L3)", 10.2 (4424)
  "four tests". The built core reads the cached files in five test functions with 14 cases (collected
  at 7315828; the last check counts the same 14): `test_a_cached_network_is_read_through_the_adapter`
  (6), `test_the_scene_of_a_cached_network` (2), `test_the_first_check_of_the_core_on_a_cached_network`
  (3; this is T-A18 (b)), `test_a_piece_of_a_cached_network_gives_the_cells_of_the_rule` (1, raster)
  and `test_the_slabs_of_two_test_eyes_on_their_own_layer_files` (2, surfaces). Of the three that 2.3
  names two are not built. Say one number, and name the five that leave or change with the adapter.
- **D5.** 2.1 (577): the engineering judge's `tools/edge_cases.py` is
  `design/judging_instrument/engineering/tools/edge_cases.py`. Every other script that the text names
  exists at its path.
- **D6.** 7.3 (3151) "its four tests": the harness's reader lists a fifth, `rose1_svc_dvc` (thick and
  thin labels on pictures of both complexes; `eval/code/simset.py`, lines 16 to 22). Say that no
  folder is written for it, or give `__inner_retina` the two label folders with the slab `all`.
- **D7.** 4.1: say that the four new fields of `Preset` have no default (they stand before fields
  without one) and that `Noise.scale_per_um` has 0.0.
- **D8.** 2.1 (598): `segments_over_15um`: "the pieces of the scene whose length in space is above 15
  um".
- **D9.** 10.2, 8b: "the label clauses of T-A14 and T-A17" live in `tests/test_octa_acquire.py`,
  which 8b does not write; put them into `tests/test_octa_labels.py`.
- **D10.** T-P6 (3990 to 3991) "no call ... in a source of the package": say "under `src/`"; a built
  test calls `looks_gain` with two arguments (`tests/test_octa_package.py:1152`).
- **D11.** 2.1: a network without a solve gets two notes, one of them for a cell-free layer that
  nothing reads; give the note on the layer only where a speed is read.
- **D12.** 10.2, package 6, sections: `reflectance_parts` (3.12, line 1889) is missing from the keys
  that the package lists (4258 to 4259).

---

## 1. Reading as the builder of each package

What each builder would have to guess, by finding. "-" means: nothing found.

| Package | Guesses and blocks | Reference code named, and found |
|---|---|---|
| C | A1 (what the role work is for), B3 and C24 (T-A20), C2 (reference column), C3, C13, C14, C16, C17, C23, D7, D8 | none needed |
| 6 | B2 (tail by calibre), B4 (b), C1, C4, C5, C21, D12 | `answer_work/scripts/a4_compose.py`, `chain2.py`: found; `design/export/proto`: found |
| 7a | B8, C1, C21 | `a6_motion_strip.py`: found; `design/physics`: found |
| 7b | B4, C1 | the same |
| 8a | B5, C5, C6, C7, C8 | `a5_visible.py`, `round2/judging/sets/code/large2_rule.py` (`label_of`): found |
| 8b | C1, D9 | - |
| 10 | B1, B6, B7, C9, C10, C11, C12, C13, C14, C19 | `retina/dataset.py`: built |
| 9 | A2 (the lists of the check parts), C15, C20, C22, C25 | `octa/forms/code/layouts.py`, `forms.py`, `octa/grader/code/rules.py`, `grader.py`, `round2/judging/sets/code/apparent.py`, `large2_measure.py`: found; lists in `octa/forms/out/splits.json`: found |
| 11 | C15 (iv), C18 | `octa/continuity/real/code/cont_measures.py`, `tracer.py`: found |

Two remarks on the references. `label_of` of `large2_rule.py` chooses piece by piece by the lumen, as
the record of `policy_large` does (`whole` false), and it also takes a capillary of such a lumen that
the form shows; the record takes kinds 1 and 2 only. With the port's lumens that is the same set. And
the reference of the motion clips an event's offset and a strip's offset each by itself and lets one
replace the other on a line that has both (`a6_motion_strip.py:94, 107, 117-135`), where 3.5 adds
them and clips the sum: the text is the rule, and the numbers of 3.5 were made by the other.

What can be built from its paragraph alone, tried: the Weibull law with its tables (`weibull.py`
returns every number of the table of 3.7 and of T-P6); the reach of 3.5 (`check1.py`: filter ends 15,
11, 16, 9, 15, 13 and reach 17, 21, 16, 23, 17, 19, as the text has them); the reference column of
the unit V but for C2.

## 2. Version 3 against the built core

Agrees, by import and by reading (`sigs.py`, `check1.py`, the sources):

- 1.1: every name of the six built modules and of the measures that the text lists, with its
  signature; `PUBLIC` has 11 + 5 + 11 + 18 + 10 + 19 = 74 names; what the text marks "C", "6" and "7"
  (the arguments `law`, `pairs`, `looks_rule`, `above`, `shifts`, the names `LOOK_LAWS`,
  `LOOKS_RULES`) is not in the code, as the text says. Small differences of hints only: the code has
  `dict` where the text has `Mapping` in `legacy_network`, a default of 0.9 in `flow_weight`, and
  `group=None, groups=1` in `coverage`.
- 1.2, 1.3: `Scene.cell`, `cached`, `kept`, `without_cache`; the six counts; the refused settings
  (`_WITHOUT_A_STEP` has the eight that the text names); `STREAMS` 7001 to 7008; the key of a cell
  (cell + 1000).
- 2.1, 2.2, 2.3: every refusal of `check_network`; the border (86, 90, 91, 107, 131, 161 um); the six
  arrays that `from_layer_grid` needs; the adapter with its (80, 9, 0.5) and its quarter.
- 3.1: the depth axis as the formula has it (`scene.py:1496-1533`); slab membership by cell centres.
- 3.7: `looks_gain` over 200,001 points; 1.089, 1.239, 1.288, 1.383, 1.487, 1.741, 1.893, 2.003 at
  0.45 and 1.427, 1.479, 1.741, 2.005 at 8 looks.
- 3.3, 3.4, 3.5, 3.7, 3.8, 3.9, 3.11, 4.2: every number of the six presets (pattern, constants,
  speckle, looks, tail, residue, smoothing, the fourteen noise numbers of each, motion, display, slab
  rules and gains) is the number of the table (`tables.py`).
- 3.12: every key of the record as built. 4.1: 28 fields in the order of the table; 74 and 78
  evidence entries (452). 5.3: 21 numbers. 9.2: the test names that the text cites exist in the files
  it names, and the eight files collect 171, 72, 90, 153, 225, 96, 48 and 85 tests at 7315828 (940, as
  the table has them; collected, not run). 10.1: 24,722 pieces, 17,374 on the grid; the MD5 sums; 21 files in the cache directory.
- Development branch: `elm_to_bm` (77, 14, 1.0) for (80, 9, 0.5) and `rpc_sheet_blend` 20 for 10; the
  shifts of 2.2 follow from the two formulas (0.5, 1.15, 0.5 um up; 0.69, 0.75 um down).

Differs, and not listed under "the core amended": A1 (roles), D1 (section numbers), D3, D4; and
`check_network`'s range of roles, which the text gives C to build and which is built.

**Does "the core amended" leave the pictures as they are?** As the text specifies it, yes on one
machine: with the forms at what the presets hold, `looks_gain`, `largest_look`, `occupancy` and
`plateau_gain` run the arithmetic that they run today, provided the log-normal branch keeps its
operations in their order (exp(sd q - sd^2 / 2), not a general quantile function). The built tests
that hold pictures hold them by numbers, not by digests, and would still pass: the windows of the
first check (T-A18 (a) and (b)), the four channel values of T-A7 to 0.01, the bench table
(`PUBLISHED`), the occupancy against its rule written out, and run against run (T-A1).
`REFERENCE_SCAN_SHA256` is not a picture of the chain. Tests that C has to change because the text
changes what they state: `SPECIFIED` and the kinds of the evidence (`tests/test_octa_presets.py`),
`PUBLIC`, the word list, the role numbers (A1). One built test gets heavier: the scan with a
correlation over 500 um (C2). T-A20, the new test that is to pin the pictures, cannot be written as
worded (B3, C24).

## 3. Version 3 against capillary specification 3 and the base

Agrees: the twelve roles with their kinds and beds, number by number and name by name;
`TREE_ROLES` (0, 1); a capillary is `kind` 3 (roles 7 to 11 of the port, 9 to 12 of the base); the
columns that the instrument reads all exist in the format with the units that the text gives;
`pathway` and the other columns it ignores; the fourteen keys and `drawn`; `flow.solved` always and
`flow.cell_free_layer_um` with a solve; `field` with `centre`, `side`, `margin`; `avascular_zone.
outline_mm` (null without a piece of the ring); the layer file at whole multiples of 0.02 mm with
eleven surfaces and `z_ilm` 0 (its 3.4, rule 5); a piece in the files when its middle lies in field
and margin; margin 0.4 mm and halo 1.0 mm; pieces of 12 and 12.5 um; `network(...)` and
`check_field(...)` with their arguments; `flow=False` as the default and `NotImplementedError` until
K; the waves 3, 4 and 5; its questions 2, 4, 5 and 12; the temporal field at (-4.24, 4.24);
`label_um` 15 um (Q29 states the difference on purpose). The rule of 2.1 for the capillary role finds
role 9 under the base's tables and role 7 under the port's.

Does not fit: B1 (`eye_plan` is `wiring`'s); B5 (`tree_segment`); C19 (bed 0 with the role of a
capillary of a bed); C22 (the seeds); D2 (`roles` is in the format). One thing that both texts should
say alike: `interchange.load` refuses a network whose `roles` are not the installed ones, so a
network written before the port's package A cannot be loaded after it, and the reverse; the
instrument's own `check_network` is the door that takes both.

## 4. The work packages

**Can 6, 7, 8 and 10 start now on the stand-ins?**

- C: yes. It is smaller than the text says in its role part (A1) and needs decisions in C13, C14,
  C16, C17 and a measured T-A20 (B3).
- 6: yes, with B2 decided. Flat surfaces and phantoms carry T-A11, T-A12 (a zone without thickness
  needs a layer grid with a pit: the helper `tilted_layer_grid` stands in a test file and cannot be
  imported; 6 writes its own), T-A16 and T-A22; T-A19 reads the 6 mm network of 10.1 (c), which is in
  the cache.
- 7a: yes, on arrays, with B8 and C1 decided. 7b: after 6, as the text says.
- 8a: yes for the exact labels and `visible`. For the policies the stand-ins hold names (D3) and
  `gate_network` a zone; but they hold "a vessel" of 3 mm under one name, which the format does not
  (B5): the tests of 8a pass on a unit that port networks do not have.
- 10: only with B7 decided (no scan can be asked for today) and with the helper of C19 (no stand-in
  but the bench phantom passes the format, and the phantom has no zone).

**Files that two packages write, and whether the text gives an order.** Given: `octa/acquire.py` and
`tests/test_octa_acquire.py` (C, then 6, then 7b); `octa/labels.py` (8a, then 8b);
`tests/octa_helpers.py` (C, then 8a). Not given: `octa/__init__.py`, `vnv/__init__.py`,
`tests/test_octa_package.py`, `setup.py` (B4); the documents and `CHANGELOG.rst` (C18);
`tests/octa_helpers.py` once more if 10 adds the helper of C19 beside 8a.

**Missing from every package**, for the data set command and for those that build on it: a digest of
a preset (C13); the lists that the README prints (C14); the scan that the chain takes before 6 and 7b
(B7); a public function that gives the scene of one eye, field and preset in memory (C15 (v));
`vnv/octa_continuity.py` before the fit that reads it (C15 (iv)).

## 5. Consistency inside the text

By script (`xref.py`): every test T-..., risk R1 to R29, decision D1 to D25, question 1 to 18 and
requirement Q1 to Q30 that the text cites is defined; no section is cited that does not exist. The
tables of the gains in 3.7, T-P4 and T-P6 agree with each other and with a computation. Stated twice
with two values or two rules: B2 (tail weights), B6 (bytes and seconds), B8 (plan), C1 (`shifts`),
C9 (network per field or per scene), C11 (the clip), C24 (stored digests), D1 (who cites sections),
D4 (three or four tests), B4 (c) (who writes `tests/test_octa_package.py` and `setup.py`). The table
of decisions against the sections: D24 says "never a role by its number or by its name" and 2.1
carries it out; its evidence is A1. D25 names `Acquisition`, `QUIET`, `STREAMS`, `generator`,
`checked_seed`, `draw(params)` as the randomiser's, and the code has them there.

## What I did not check

- The experiments and their checks (raw volume, continuity, forms, transfer, grader): whether each
  sentence of the text is in its checker's wording is the other reviewer's side. I read the split
  lists of the forms experiment only: its ROSE-1 fit list is `train_01, 02, 04, 05, ...` and its check
  list `03, 06, ..., 30`; the check part that 4.3 names (`02, 05, ..., 29`) is the half of that fit
  list that the text says was never rendered, which is wrong for three of them (A2). For AROMA I
  found no row of a rendering in the files I read and cannot say. Layouts (tracings) exist for all
  30 scans, all 36 OCTAGON eyes and all 109 AROMA scans.
- The three other cases of T-A20, T-R5, T-A21 with the Weibull law: they need package C.
- Sections 8.3 to 8.7 and the tables of numbers kept from version 2, beyond their cross-references.
- `changes.md` and `not_taken.md` against the text, line by line.
- The harness's protocol beyond its reader of simulated sets (`simset.py` agrees with 7.3: six keys,
  values above 127, the last tenth, 5 % of pixel size, 96 px).
- The whole test suite was not run; I imported the built modules, ran what the scripts above name
  and collected the tests of the eight files without running them. Nothing was run under another
  Python or on another processor.
- The reference scripts were read where a finding hangs on them (`a4_compose.py`,
  `a6_motion_strip.py`, `large2_rule.py`); the others only for being there.
