# Side trees, second hand-over: the changes that the trial made since the first

You work in the worktree `WT` = `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/pkg`, in which a hand before you has put the trial's rules behind the switch
`side_trees` (its report: `FIRST` = `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/package_v2/vessels/REPORT.md`, its brief beside it: `BRIEF.md`; read both whole first, their rules hold for you
too, but for what this brief says otherwise). Two hands were writing the tests of that first hand-over in the same worktree and were stopped by a restart of the machine shortly before their reports; their test
files stand there and passed (notes: `work/around/NOTES.md` beside FIRST). **Nobody else writes into `WT` now.** This folder is
`HOME` = `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/package_v2/vessels_2`. Your own scripts go into `HOME/work` (under 10 MB; the disk has 300 MB left in all: check `df -m` before you write anything large, and put large temporary files into
`/dev/shm/vessels_2`, yours, removed after use).

Since that hand-over the trial has changed. **This piece of work brings those changes into `WT/src`**, in the quality of the package: code and docstrings only. Two hands bring the tests up to date after you.

## What changed (read `HOME/trial/` whole)

`fine_trees.py`, `lines.py`, `port.diff`, `trim.py`, `chain.py`, `ref_net.py`, `settings.json` are the trial as it is now and stays; `delta_fine_trees.diff`, `delta_lines.diff`,
`delta_port.diff` and `delta_chain.diff` are the differences to what the hand before you was given. In words:

1. **`side_trees.py`** (the trial's `fine_trees.py`): `curve_long`, `curve_short` (no branch turns in a tighter curve than its length allows; the tries aside are
   scaled with it); `fill_reach` (a share of the branches that fill goes on, up to 1.6 times its planned length, to the wall of a vessel of the other kind); `fill_fan` (at its end a branch that fills parts into two);
   `rim_slope` (no branch is wider than `rim_lumen` and that much a mm from the rim); `thin` with `_thinned` (every vessel thins towards its end by no more than that, the drawn ones by what goes on from their
   end; `Forest.thinned` has the radii of the drawn nodes).
2. **`wiring.py`**, the drawn vessels under side trees. (a) No drawn vessel is wider than so much at the avascular zone and so much more a mm from it, and none wider than the one before (`_held_at_the_rim` of the
   trial, after the taper): two parameters beside the others of the drawn vessels. (b) **The drawn vessels wind** (`chain.wound`): every node of the node table is displaced by two smooth noises of the tissue, one along x and one along y (`wind_um`, the root mean
   square, over waves of `wind_lengths`), which fade to nothing towards the avascular zone and the nerve head over `from_rim` (0.30 mm); in the trial that comes after the law of the lumens and before everything that reads a place. A rule of `drawn_with_side_trees` with three parameters
   (the um, the two lengths, the fading), 0 um switches it off. It is a smooth map of the plane, so vessels that did not cross do not cross: say in the docstring, and hold with a script, for which numbers that is so (where the gradient of the displacement stays below 1), and refuse by name numbers with
   which it cannot be. The streams are the trial's (`warp_x`, `warp_y` with `component=7`): look what else reads these two streams, and with which components, and say so. The table of an eye that others hold (`nodes` that a caller gave) is not changed. **What this breaks and has to be said**: a kept piece of a field with side trees does not lie on the segment of the
   node table any more; the column `tree_node` names the row whose node it is, not a node at the same place; find every docstring that promises the old thing, and every reader in `src/` that relies on it (`vnv/`, `octa/`, `interchange`), and say what became of each. The checks of a drawn table that hold places against the node table hold them against the table as it is drawn.
3. **`capillaries.py`**: the drawn vessels of a box take the radii of `Forest.thinned` (`_with_thin_ends`; the drawn nodes are found by their place and kind);
   the vessels that arrive end on a line that lies `ring_farther` outside the declared outline; a share `ring_broken` of the terminal ring has no capillary. Both are parameters of side trees: name them
   `side_tree_ring_farther` and `side_tree_ring_broken` as `side_tree_ring_lumen` is named.
4. **`lines.py`**: `left_out_most` (no long line is left out); `rung_aside` with `_slanted` (a tie runs along the lines); `tip_mm`, `tip_aside` with `Banks.tip` and `_from_the_tips` (from the end of every branch a capillary goes on to a line, or to
   a vessel of the other kind, that lies ahead of it). `edge_rows` is 0 in the trial now: **the rows beside the inner edge go out of the rule** (`edge_rows`, `edge_rows_mm`: parameters, code, docstrings).
   `edge_sides` stays for what is left of it (how far apart the lines lie on the sides of the edge that lines do not follow); if nothing reads it once the rows are gone, it goes too.
5. **The layers that belong to side trees are taken by themselves.** Today `SIDE_TREE_LAYERS` is taken by nobody unless a caller hands it over, and a field with `side_trees` 1 alone is built on layers with which nothing was set. New: where a field, a plan or an eye's layer model is made with
   `side_trees` 1 and no layer model is given, the overrides are `SIDE_TREE_LAYERS`, and overrides that a caller gives stand over them, name by name. `eye_layers` gets what it needs to know that (a parameter; with side trees off its answer is what it was). A `Layers` object that a caller hands over is taken as it is. In the component, whose configuration
   always holds all names, an entry of the section `layers` that stands at its default counts as not given; the docstring of the component and of the function say so. `octa/dataset.py` hands over the section `layers` of its params as overrides.
6. Every number of `settings.json` that belongs to the vessels is the new default (three significant digits; use and mend `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/package_v2/vessels/work/set_numbers.py`, copied into `HOME/work` with `numbers_of.py`). Parameters of the two rules that
   the settings do not name keep their defaults of the trial. `halo` 0.8 and `margin` 0.2 of the settings are for searches only: the package keeps 1.5 and 0.4. `cam.*`, `flick*`, `dim*`, `strands` and `via` belong to the camera, not to you.

## The hard test

With the numbers of `settings.json` the package builds the networks in `HOME/trial/networks` byte for byte (nodes, segments, layer file; `networks/README.txt` says of which eye and field each is). The hand before you wrote
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/package_v2/vessels/work/compare.py`: copy it into `HOME/work` and use it. Things in which the package is right and the trial is not stay as the package has them, and FIRST says which (the argument `rank`; every step of an arriving vessel stands where it may; what the test hands mended):
none of them shows in the eyes of these networks. Arithmetic keeps its order of operations. If something of the trial is wrong, say it in the report and mend it only where that changes no network, or where it breaks a promise of the
package (a field that hangs on its box, on an order of rows, on a vessel without a way): then mend it, say so, and say which networks change.

## What has to hold besides, each tried by a script of yours in `HOME/work` with its output kept

- the small field of eye 12 (1.5 mm at (0.6137, -0.4051)) and one of eye 2003 save one network with halos of 1.5 and of 2.0 mm;
- the same bytes from a second process; with its blood the field is the field without;
- in the field proper no vessel that is not drawn ends blind, and none lies on no way from a drawn artery to a drawn vein (`vnv.capillary_anatomy.without_a_way`), for a field at the fovea of the eyes 6001, 2006, 2008, 11 and 2001 as well: the gaps of the
  ring and the capillaries from the tips are new there;
- no two drawn vessels of one type cross, and the crossings of arteries and veins are the ones that the node table has, for the eyes 12, 2001 to 2008 and 6001 (whole eyes: that needs the plan alone);
- how much of the pieces of the side trees the removal takes now (it was 28 to 45 % before; the capillaries from the tips were made to lower it): the numbers go into the report;
- a field with `side_trees` 1 and nothing else said is the field with `SIDE_TREE_LAYERS` handed over;
- with `side_trees` 0 nothing changes: `tests/test_retina_capillaries.py`, `tests/test_retina_beds.py`, `tests/test_reference_prototype.py` pass;
- the numbers of the new rules are refused by name where nothing can be grown or laid with them, as the module does it for the others;
- black (line length 94) and isort leave the tree as it is.

In `WT/tests` change only `tests/reference/params.json` (the parameters that came or went, with the values that switch them off or that reproduce the prototype) and what a renamed or removed name makes impossible to import.

## The report

`HOME/REPORT_CODE.md`, written as you go: what you did, file by file; findings about the trial; the outputs of the scripts above in a few lines each; **what a test has to hold** of every new rule (the call, a small case and what
comes out of it: the hands that write the tests work from this); **what a document has to say** (parameters that came and went with their counts, rules that changed, promises that no longer hold); what is not done or not known.

## Rules

- Python is `/opt/vev/bin/python -B` with `PYTHONPATH=WT/src` (never the bare word python3, never pip); black and isort are `/opt/vev/bin/black`, `/opt/vev/bin/isort`.
  Tests: `cd WT && PYTHONPATH=WT/src nice -n 10 /opt/vev/bin/python -B -m pytest -q -x -p no:cacheprovider tests/...`, file by file. Four cores, 16 GB, other jobs share them; a process may take 2 GB, one build at a time. Set none of the variables
  MKL_NUM_THREADS, NPY_DISABLE_CPU_FEATURES, OMP_NUM_THREADS, OPENBLAS_CORETYPE, OPENBLAS_NUM_THREADS.
- Read only WT, HOME, the folder of FIRST and `/opt/vev`. Do not open any other folder of the scratchpad, nor `~/.cache/vivarium_eye_vessels` yourself (tests that need it read it or are skipped). No `du`, `find` or search over the scratchpad as a whole. No download. No git command that writes; `git diff` and `git status` in WT are fine.
- Eyes that may be grown: the seeds 6001, 11, 12 and 2001 to 2008. No seed from 9000 to 9023 and none of another reserved range is ever grown, read or written on a command line.
- In `octa/` touch only what item 5 and a renamed parameter ask of `dataset.py` (another hand works on the instrument in another worktree); do not touch `docs/`, `README.rst`, `CHANGELOG.rst`, `CLAUDE.md` and the governance files.
- Docstrings in the voice of the modules that are there: plain short sentences, what is so and what is not. No sentence about how the work was organised, no name of a tool or a person, no word about realism, blind readers or pictures that were compared.
- Files are read and written with the file tools where one fits; no program on a command line longer than a few lines: put it into a file in `HOME/work`.
- The machine of this session can stop and start again without notice; if a call fails for that reason, make the same call once more. If a built-in safeguard stops or refuses something, do not try another way round it; say what was refused. Times come from the clock (`date -u`).
- If `HOME/REPORT_CODE.md` is there already, a hand before you was stopped: read it and `git status`, and go on from there.
