# Side trees by one rule for every size, and a superficial bed in lines: from the trial into the package

You work in the worktree `WT` = `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/pkg`
(a detached checkout of the development branch). This folder is
`HOME` = `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/package_v2/vessels`.
Your own scripts go into `HOME/work` (under 20 MB; the disk has little room).

## What this is for

The package can build a field with side trees behind the switch `side_trees` (0 by default). The generator behind
that switch was a first rule; its beds do not look like a retina, and nobody has used it. A trial outside the package has
replaced it: the drawn vessels of the eye branch on by one rule for every size, down to capillaries, and the superficial
bed is laid in lines between those branches. **This piece of work puts the trial's rules behind the same switch, in the
place of the old generator, in the quality of the package.** With `side_trees` 0 the package makes what it makes today,
to the last bit (its pins and the reference tests are the judge).

The trial is a working copy of the package with uncommitted changes. Here, in `HOME/trial/`:
`port.diff` (what it changed in the package's files), `fine_trees.py` (the branching rule) and `lines.py` (the bed in lines), both written as
modules of `retina/`, `trim.py` (which drawn vessels end sooner), `chain.py` (how settings reach the package from outside: `built`, `steep`,
the hooks `TRIAL_TRIM`, `TRIAL_TAPER` and `TRIAL_EASE`), `ref_net.py` (which built the networks), `settings.json` (the numbers that the trial ended with; `fine_tree_*`, `line_*`, `layer.*`, `foveal_dip` and `ring_lumen` are parameters of the trial's package, the others reach `chain.py`), and `networks/` (networks that the trial
built with those settings, as files of the exchange format, with `networks/README.txt` that says of which eye and field each is).
Read all of it whole before you write.

## The hard test

**With the numbers of `settings.json` the package builds the networks in `HOME/trial/networks` byte for byte** (nodes, segments, layer file; the
description differs in names). Arithmetic that enters growth keeps its order of operations; what you rename, split into functions or
document changes no bit. Write the script that compares (`HOME/work/compare.py`: builds a field with the package, loads the trial's files, says of every
column whether it is equal), run it after every step that touches arithmetic, and keep its last output in `HOME/work/compare.txt`. If something of
the trial is wrong, do not mend it silently: say it in the report, and mend it only where the brief says so.

## What the package gets

1. **`retina/side_trees.py`: the new rule in the place of the old generator.** From `trial/fine_trees.py`. Public: `Rule`, `Forest`, `grow`, `cut_by_node`,
   `cut` if anything still needs it, and what else has to be. Keep the doors of the module that is there (`_as_float`, the check of every number of a rule by its
   name, `_checked_box`, `_box_of_the_tissue`, `_checked_answer`, `_checked_vessels`, `_getter`, `_ports_among`, the refusals of `grow`) and fit them to the new
   signature: `grow(key, x, y, radius, vtype, a, b, allowed, box, capillary_lumen, rule=None, outline=None) -> Forest`. `Forest` has what the trial's
   `FineTrees` has (its `lumen`, `arriving`, `rim`, `tips` among it). The old rule goes: `asking_lattice`, `crossing`, `lumens`, the rounds of growth.
   No rule may read an order of rows: the same vessels handed over in another order give the same forest (ties are broken by names; the trial does so where I looked, hold it).
   Numbers with which a forest would take memory or time without bound are refused by name (steps, lengths over the step, rounds, the raster of a box).
   `run_clear` of the trial is 0 and goes. `farthest` is what bounds a tree (no node lies farther from its port in a straight line), and with it what a field has to hold beside what it saves. What is computed with sines, cosines, exponentials and logarithms can differ in its last digit
   between numerical libraries, and a forest with it: the module says so where the old one said that it could not.
2. **`retina/lines.py`: a bed in lines.** From `trial/lines.py`. `Rule`, `Banks`, `lay`. `edge_wider` goes: the trial's settings use `edge_between`
   in its place (`edge_wider_mm` stays, under a name that says what it is); every number checked by name when the rule is made; a cell so small that the lattice of a box has more than 2^24 cells refused.
3. **`retina/bed_params.py`.** The 19 parameters of the old side trees go (`side_tree_*`, `net_*`; the switch `side_trees` stays, 0 by default). In their place,
   written out one by one with a comment each, in the style of the file: the numbers of the branching rule as `side_tree_<name>`, those of the bed in lines as
   `line_<name>`, and those of the drawn vessels under side trees (4). Their defaults are the numbers of `settings.json`, rounded to three significant digits
   (I set them anew at the end: keep them in one block that can be replaced at one go, and give me a script `HOME/work/set_numbers.py SETTINGS.json` that writes
   that block from a settings file). A pair stays a pair. `ring_lumen` (the lumen of the terminal ring, 1.0) is a parameter of its own with the old value as
   its default and a value under side trees (`side_tree_ring_lumen`).
   `side_trees.Rule()` and `lines.Rule()` have the same defaults as the parameters (a test holds that).
4. **`retina/wiring.py`: the drawn vessels under side trees**, a rule of the package beside `drawn_table` and `every_row`, taken when `side_trees` is 1
   (which asks for `stems` 1, as today). In this order: (a) the lumens of the node table by the law of `chain.steep` (two powers about a
   knee, held between 9 and 90 um as there), for the whole eye; what is held of a drawn table ("no row is wider than the row of the node table on whose segment it lies") is then held
   against those lumens; (b) what is kept (`side_tree_keep_um` in the place of `keep_um`); (c) which ends go: `trim.trimmed`, over the whole
   eye (`within` has no bound in the package; the networks were built so), rewritten in the quality of the module, its ties broken by names and not by rows; (d) the taper towards the ends
   (`_tapered` in `port.diff`); (e) the stems, none where an end went; (f) the main stem at the end of a kept vessel, which begins with the lumen of that end and thins from there (`_eased`): a row of a stem can then be wider than the row of the node
   table on whose segment it lies, and is held to be no wider than the row on which it hangs. The record of the drawn table says what was done, with counts.
   The settings also hold numbers of parameters that exist: `keep` is `keep_um` at both places (hence `side_tree_keep_um`, one number), and `foveal_dip` has the share 0, which is
   the dip switched off: with `side_trees` 1 the superficial bed is asked its length without that dip, as a part of the rule and not by a second parameter, and the docstrings of
   `foveal_dip` and of `BedFields.length` say so.
5. **`retina/fields.py`** `set_rim`, **`places.py`** the lumen of the ring; the argument and the record of side trees in `places` (`SideTrees`, the tips of a leaf and of a side,
   the stream `side_tree_tip`) go: nothing sends tips into the superficial bed any more. **`layers.py`** `sheet_level` (0.0 by default: as today).
6. **`retina/tissue.py`**: the streams of the trial under the numbers of the trial (52040 to 52054), those of the trees named `side_tree_port`, `side_tree_way`, `side_tree_child`,
   `side_tree_node`; the old numbers 52020 to 52024 are used by nothing any more and are not given out again (a comment says so).
7. **`retina/capillaries.py`**: the steps `_side_trees_of_the_box` and `_superficial_bed` as in `port.diff`. A field with side trees refuses, where a field is checked as
   where it is asked for and by the name of the parameter: `stems` 0, a `tree_piece` above 0.017 mm, a number of a rule with which nothing can be grown, and a `halo` below `side_tree_farthest`
   (how far a tree may reach from its port in a straight line: with that the forest of the eye need not be there to refuse a halo). The description keeps the one key `side_trees`, a mapping that is
   not empty, with the record of the forest, of the lines and of the field. `SIDE_TREE_LAYERS`, a constant of the module: the overrides of the layer model with which side trees were
   set (`layer.*` of the settings), which `eye_layers` does not take by itself; the docstring says that a field with side trees is meant to be built with them.
8. Everything that names what goes: `retina/__init__.py`, `octa/dataset.py` (its sentences about side trees are written anew later by another hand: keep them true or short, keep its rules
   (the column, one eye is one retina) as they are), `components/vasculature.py`, `tests/reference/params.json` and `layer_params.json` (the values that reproduce the prototype: `side_trees` 0, `sheet_level` 0.0 and so on).

## Tests

The tests of the old generator go with it (`tests/test_retina_side_trees.py`, `tests/test_retina_capillaries_side_trees.py`, and the parts of the tests of the parameters, the fields, the places, the plan, the component, the
stream numbers, the modules and the data sets that hold it). In their place, in the style of the test files that are there:
- `tests/test_retina_side_trees.py`: on vessels drawn by hand (small, quick): every node where it may stand; a parent before its child; lumens that never widen away from the port and are what the law says; no node farther than `farthest`
  from its port; what a branch keeps from walls and from other branches; the ends go on; the filling reaches (no place of the tissue farther than so much from a vessel); the rim (who arrives, that the polygon is closed and holds the
  tips); the same forest for vessels in another order, in another process, for a box that is larger; the refusals by name; a pin by digest and counts, as the old file had.
- `tests/test_retina_lines.py`: on planted vessels: lines square to them, at the asked distance, standing on them; the rows beside an inner edge; what a line does where it stands on one kind alone (leaves the plane; where no bed lies
  below, a tie); left out, joined; lumens; two boxes hold the same lines where they overlap; the same bed from another process; the refusals; a pin.
- `tests/test_retina_capillaries_side_trees.py`: the small field of seed 12 with side trees: a valid network; no vessel that is not drawn ends blind in the field proper and none lies on no way from a drawn artery to a drawn vein (`capillary_anatomy.without_a_way`); two fields that overlap hold
  the same pieces; halos of 1.5 and 2.0 mm save the same network; the same bytes from another process; with its blood as without; the pin with its tolerances elsewhere; the refusals; that with `side_trees` 0 nothing of this is built.
- the drawn vessels under side trees (in `tests/test_retina_drawn_table.py`), `set_rim`, `sheet_level`, the parameters with their pinned counts.
A test must fail when the rule that it holds is taken out: try that for each and say so in the report. A test file runs alone as it runs with the others (Vivarium sets numpy to raise; see the fixture `numpy_raises`).
No test takes more than a minute or 600 MB in its own process unless it must.

## Documents

Docstrings are part of this work: plain short sentences, what is so and what is not, in the voice of the modules that are there; every number of a rule has its line. No sentence about how the work was organised, no name of
a tool or a person, no word about realism, blind readers or pictures that were compared: another hand writes the documents (`docs/`, `README.rst`, `CHANGELOG.rst`, `CLAUDE.md`) after you; give it, in the report, a list of
what changed that a document has to say. `tests/test_documents.py` may fail until then on counts of tests; say which.

## Rules

- Python is `/opt/vev/bin/python -B` with `PYTHONPATH=WT/src` (never the bare word python3, never pip); black and isort are `/opt/vev/bin/black`, `/opt/vev/bin/isort` (line length 94, profile black; run both on what you change).
  Tests: `cd WT && PYTHONPATH=WT/src nice -n 10 /opt/vev/bin/python -B -m pytest -q -x tests/...`, file by file; the large runs in the background, one at a time. Four cores, 16 GB, other jobs share them; a process may take 2 GB. Set none of the variables
  MKL_NUM_THREADS, NPY_DISABLE_CPU_FEATURES, OMP_NUM_THREADS, OPENBLAS_CORETYPE, OPENBLAS_NUM_THREADS.
- Read only WT, HOME and `/opt/vev`. Do not open any other folder of the scratchpad, nor `~/.cache/vivarium_eye_vessels` yourself (tests that need it read it or are skipped). No download. No git command that writes; `git diff` and `git status` in WT are fine.
- Eyes that may be grown: the seeds 6001, 11, 12 and 2001 to 2008. No seed from 9000 to 9023 and none of another reserved range is ever grown, read or written on a command line.
- Do not touch the governance files (`CODEOWNERS`, `.github/`, `LICENSE`, `update_readme.py`, `environment.sh`, `artifact_requirements.txt`, `.zenodo.json`), nor `octa/` beyond item 8 (another hand works on the instrument in another worktree).
- Files are read and written with the file tools where one fits; no program on a command line longer than a few lines: put it into a file in `HOME/work`.
- The machine of this session can stop and start again without notice; if a call fails for that reason, make the same call once more. If a built-in safeguard stops or refuses something, do not try another way round it; say what was refused. Times come from the clock (`date -u`).
- If `HOME/REPORT.md` is there already, a hand before you was stopped: read it and `git status`, and go on from there. Write the report as you go, not at the end.
