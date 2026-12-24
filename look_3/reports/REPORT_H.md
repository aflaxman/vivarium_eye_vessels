# What the removal of projections takes from a deep picture, as a form of the instrument: report H

24 December 2026, 18:18 to 20:50 UTC, an hour more than asked: the last run of the tests waited for the cores. Tree: `S/wt/loss` at commit 49e8130, nothing committed; 21 files changed, none new. Scripts in `work/` (`run.sh wt|before|NAME SCRIPT`, `t.sh TESTS`), what they printed in `work/logs/`; `/dev/shm/loss_h` is removed (`grow.py` makes the networks again).

**State: done, but for the one deviation under decision 1.** `removal_loss` is a form of the instrument, off on six presets, 0.5 on `plex_3mm_matched`.

## What was done
- `octa/presets.py`: `Preset.removal_loss` (0 to 1, default 0), its range, its place in `FORMS` (14 names now; five forms are off by default), 0.5 in `_SET_ANEW`, an entry of evidence of its own (`_OF_THE_LOSS`, kind E, with the numbers of your brief), a line of `NOT_CLAIMED` (nobody has measured what in the device makes it).
- `octa/compose.py`: `lost_to_removal(above, loss, unit)`; `composed(..., lost)`: flow and noise lose their share before the composition, `raw` and the tail lose nothing.
- `octa/acquire.py`: a further projection of the cells above, stream `speckle`, only for a slab with removal and a tail under a preset with a loss. No new draw. `record["lost_to_removal"]` has the share that was lost at every A-scan, by slab.
- `octa/labels.py`: expected value and level of the noise lose the expected share; the docstring says what that does (a ridge over its noise stays about the same; a vessel goes where one grey level above the black hides it, or what is left of a tail).
- `octa/dataset.py`: a paragraph of the README of a data set for presets with a loss. `octa/truth.py`, `octa/__init__.py`: docstrings. `scene.py` speaks of neither removal nor composition and is as it was.
- Tests: 19 more (5676 in all, 2160 of the instrument). Documents: `docs/model.md` head of 13, 13.3, 13.5, 13.7, 13.8, 13.10, 13.11, 13.12; first entry of `CHANGELOG.rst`; `README.rst`; `CLAUDE.md` (counts of tests alone, 34,986 bytes); `docs/validation.md` 7.5 and 7.6 (counts and the rows on tests; 7.9 is yours and untouched).

## Decisions
1. `presets_noncommercial.py` has no row with 0, against the brief: no form that is off by default has a row in any table, and tests and the README of a data set say that such a number has no entry. The three have 0 by the default of the field; their digests are what they were.
2. A loss in part is in none of the three masks: `replica` is of the slab before the removal, `replica_left` stands against what is left, `removed_flow` marks flow that was taken whole. The map in the record has the share. It is in no file of a data set (that would be a new name of the format).
3. The `tails` setting of a scan weakens the copies and not the loss; tails off, no tail or no removal: no loss.
4. The label takes the share of the expected value. Scans lose a little less under a wide vessel, whose plateau stands above V at some A-scans: 0.93 to 0.96 of it on the axis of a 60 um vessel, 0.90 to 0.98 at its edge (60 scans, three presets). Said in 13.7.
5. The projection has all that lies above the top of the deep slab, so also the vessels between the two slabs of `plex_3mm_matched`, which neither picture shows, and the upper part of a vessel that reaches into the slab. Both follow from your rule and are said in 13.5.
6. `KNOWN_MISSES` is unchanged. The table of decisions stands in 13.10, not 13.9; its two rows are changed there.

## What was run
- As before without a loss: 7,477 arrays, digests and numbers of all seven presets (six scans each, labels on both grids, truth) against the unchanged tree, none differs (`as_before.py`, 18:29 to 18:34).
- Against your trial, loss 0.5, two networks, two scans each: pictures and maps have the same bytes; `raw` of the deep slab differs, which the trial dims (`against_the_trial.py`, 19:26).
- Two grown eyes (12 and 2001, side trees, 3 mm at the fovea, four scans each; the edges of the steps between 0.05 and 0.8 are mine: 0.1, 0.2, 0.35, 0.5): the 97th percentile of the deep picture over its mean is 4.86, 4.66, 4.91, 4.93, 4.95, 4.95, 5.07 without a loss and 5.29, 4.79, 4.93, 4.82, 4.59, 4.18, 3.36 with 0.5; the 90th 3.15 to 3.32 and 3.42 to 2.06; the 80th 2.01 to 2.19 and 2.20 to 1.22 (first to last step). So the fall is there, on beds as this tree has them (`steps_of_the_fall.py`, 19:34 to 19:37).
- Cost: 4.23, 3.60, 4.71 s of the processor for a scan with the loss, 4.08, 3.53, 3.45 s without (one run, eye 12); peak 693 MB (`cost_of_the_loss.py`).
- 34 rules taken out one by one of a copy: the tests see all 34 (`mutants.py`, 45 tests, 19:19 to 19:26).
- The last run (`final_tests.sh`, 19:31 to 20:44, one file after the other): every `tests/test_octa_*.py` with the seams (1,957 passed), `test_vnv_octa_measures.py` (98) and, after it, `test_vnv_octa_continuity.py` (105), which is all 2,160 tests of the instrument and its measures; `test_packaging.py` (18), `test_documents.py` (14; run again after the last edit of `docs/model.md`, 20:42). No test failed and none was skipped. black, isort and `git diff --check` are clean.
- Nothing hangs on the size of the number: a copy of the tree in which `set_anew.py` put a loss of 0.823 and a residue of 0.0513 passes the tests of the presets, the notice, the composition and the forms (374), those of the README of a data set (31) and the seams (99), 19:38 to 20:04.

## Setting the numbers, measuring and counting again
- `/opt/vev/bin/python -B work/set_anew.py SETTINGS.json --write [--tree TREE]` (settings as before, with `"removal_loss": 0.47`): writes `_SET_ANEW`, `MATCHED`, the table of 13.3 and the digest; refuses 0 and what is above 1.
- If the number comes from the search on the deep pictures, its evidence changes by hand: `"removal_loss"` into `_OF_THE_DEEP_SEARCH`, what was read into `_BESIDE_THE_SEARCH`, `_OF_THE_LOSS` goes; then the counts in 13.3 (29, nine, "Two more are start values with an entry of their own"), `OF_THE_DEEP_SEARCH` in `tests/test_octa_presets.py`, and 29 and 9 in `tests/test_octa_dataset.py`.
- `work/run.sh wt work/counts_of_tests.py --write` puts the counts of tests into all documents; do it after the two trees are joined, whose counts will be in conflict.
- Measured with the preset without a loss and not again: the shares of black of the deep slab in 13.7 (`m2_black.py`) and the seconds in the table of 13.11 (`cost_of_a_scan.py`), both in `instrument_3/work/measure_all.sh`. The head of 13 says that of all of them.

## Not done, not sure
- The published pictures were not opened here. Every number of the four pairs, and those of four eyes with and without a loss, is taken from the brief.
- What was measured on the preset without a loss is not measured again (above); the shares of black of the deep slab will be others.
- The rest of the suite (`retina/`, `components/`, the other files of `vnv/`) was not run: nothing there is changed.
- The cost was measured once, on a machine at a load of 6 to 7: the difference of a scan (0.07, 0.15 and 1.26 s) is no better known than that.
- The rule dims a slab by the brightness of the picture above, A-scan by A-scan, so it brings the grain of that picture into the deep one. Whether published deep pictures have that grain was not looked at here.
- **Refused by a built-in safeguard** (20:48): the command with which I wanted to remove the bytecode that my runs left in the worktree, because it named the folders by shell variables. I did not try it another way, so they are still there: `tests/__pycache__` (30 MB) and the `__pycache__` folders under `src/vivarium_eye_vessels/` (5 MB). Git ignores them; on a disk with 290 MB left you may want them gone. `/dev/shm/loss_h` stood in the same command and was not what was refused; I removed it by itself, as the brief asks.
