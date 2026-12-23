# The OCTA instrument, second step: the drift of the eye, a second background, two forms out, the seventh preset anew

You work in the worktree `WT` = `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/octa_forms`, in which a hand before you has built five
forms of the instrument and the preset `plex_3mm_matched` (nothing is committed; the change is `git diff` and `git status` there). Its order and its report lie in
`FIRST` = `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/package_v2/instrument`: read `BRIEF.md` (its section "Rules" holds for you too, its
other sections where this brief does not say otherwise) and `REPORT.md` whole first. This folder is `HOME` = `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/package_v2/instrument_2`;
your own scripts go into `HOME/work` (under 10 MB; the disk has about 300 MB left in all: temporary files go to `/dev/shm/instrument_2`, yours, removed after use).

The trial went on since. `HOME/trial/chain.py` is the trial's code as it is now (`with_drift`, `with_cap`, `with_flicker`, `camera`), `HOME/trial/settings.json` its numbers (they will be replaced once more: see 5). As before: its arithmetic is to be taken over, its
random generators, patches and names are not. **Of the six older presets no picture, map, label or digest changes, not by a bit.**

## 1. The drift of the eye between two B-scans (new)

Between two B-scans the eye moves a little, always, not in events alone: every line of a scan lies a little aside of the line before. The scan that a device exports keeps what its tracking does not take out. In five published pictures of PLEX Elite 9000 this was read
(`HOME/trial/lines_of_a_picture.py`, function `common`): the displacement of a row against the mean of the two rows k lines above and below it, by four quarters of the row that hold separate tissue; what the four have in common is 0.068 and 0.085 pixels (of 10 um) along the rows for k = 1 and 2, and
0.080, 0.129, 0.127, 0.110 and 0.102 across them for k = 1 to 5 (root mean square over four pictures); the columns of the same pictures have nothing in common.

Three numbers of `Motion`, all with defaults that switch the drift off: `drift_um` (0.0: the step from one B-scan to the next, root mean square, along each of the two axes, in um, in a scan with `motion` 1), `drift_even` (0.0: the B-scans over which the steps are evened, the sigma of a Gaussian), `drift_back` (0.0: the share of the displacement that is
taken back from one B-scan to the next, as a tracker does). In `motion.plan`: the walk of `with_drift`, with its mean over the volume taken off, added to `offset_um`. Its random numbers come from a generator of their own (the stream `plan`, a key that no other part has), one call of a fixed size a volume, so that the events, raises and blinks of a seed are what
they are without a drift. The setting `motion` of a scan is a factor on the drift as it is on the steps of the events; with `motion` 0 there is none. A name that is better by the habit of the module may be taken; numbers that cannot be are refused by name where a record is made and where a plan is drawn (a
share outside 0 to 1, a step or an evening below 0, a drift that no reach could hold); nothing takes memory or time without bound.

What hangs on it, and is to be looked at one by one:
- **Every scan of a preset with a drift has moved.** The acquisition reads displaced A-scans throughout, the labels follow part by part, `limited` counts what the reach cuts. Measure the seconds and the megabytes of an acquisition and of the labels of a scan with the drift against one without, on a stand-in of 3 mm and at the largest pattern that a data set takes with two volumes
  (the tests of memory in `tests/test_octa_dataset.py` say how; both have to stay under 2,048 MB). Labels that are drawn part by part (lines, strokes, calibres) were made for a few parts, and a drift makes about as many as there are lines: where their time grows with the number of parts, find a way in which it does not (what is asked is the same label, to the byte).
- **The README of a data set** picks "the first scan that did not move" for some of its lines of code and stops with an `IndexError` where there is none. A data set of this preset has none. The lines have to run on every data set: for a data set in which every scan moved give lines that read a voxel or a label through `shift_px`, and say in a plain sentence what lies where. A test runs them on such a data set.
- `docs/model.md` 13.5 and the docstrings of `motion.py`, `acquire.py`, `labels.py`, `randomise.py`, `truth.py`: what is said of "a scan without motion" or "the scan of a seed at every `motion`" has to be true with a drift.
- the record of a shot, `forms` of the record, `run.json`, the README's paragraph on the forms, `digest` (what is off is left out).

## 2. A second, wide background (new)

`Display.background_wide: tuple[float, float]` (a share and a sigma in um; share 0, the default, is off): beside `local_background` the software takes away a second share of a mean over a wider reach, of the same held picture (`background_most`), as `with_cap` of the trial does (`cam.wide_share`, `cam.wide_um`; the setting `processing` of a scan multiplies both shares, as in
the trial's formula). In `acquire.processed`, checked as the other filters are.

## 3. Out

`Preset.fast_share` (with its step `shared_with_neighbours`) and `Noise.streak`, `Noise.streak_px`: the search set both to 0 when the rest was right, and no preset uses them. They go without a trace: fields, steps, labels, streams or keys that only they used, evidence, sentences, tests.

## 4. The offsets of rows

`plex_3mm_matched` has `display.row_offset_removal` 0.0, as the search had (item 1 of "Look at this first" in the first report says what goes with that).

## 5. The numbers of the seventh preset

`FIRST/work/set_anew.py` writes the numbers of a settings file into the four places: copy it into `HOME/work`, teach it the new names (`drift.step_um`, `drift.even`, `drift.back`, `cam.wide_share`, `cam.wide_um`) and let the old ones go. Run it with `HOME/trial/settings.json`. **I run it once more after you with other numbers**: say in the report exactly what stays by hand then, and make that as little as can be. A test must not hang on
the size of a number that the script may change (hold rules on presets that a test makes).
Evidence of the new numbers: the wide background as the others of the search; `drift_um` and `drift_even` kind `F`: read on the five published pictures of the preset's evidence by the measure of 1, with the numbers above as its statistic.

## 6. A measure

`vnv/octa_measures.py` gets the measure of 1 as a public function of its own (`line_wander(img, apart=(1, 2, 3, 4, 5), quarters=4)` or a better name): for each k the common part along and across the rows, as `common` computes it, with its docstring saying what it is, what a scan without motion gives, and that the other axis is the check. It is not a row of `QUANTITIES`. Doors as the module has them. A test
plants a walk of a known step in a picture of vessels and finds it along the right axis, and finds none in the picture without; another reads it on a rendered scan with and without a drift.

## Tests, documents, report

As in the first brief: tests in the style of the files that are there, each seen to fail once when its rule is taken out of a copy; `tests/test_octa_package.py` with its lists of names; the documents that the first hand changed say what is so now (`docs/model.md` 13, `docs/validation.md` 1 and 7, `README.rst`, `CHANGELOG.rst` (one entry, not two: the first step was never released), `CLAUDE.md`), counts of fields, forms, tests and numbers anew.
Plain short sentences; no sentence about how the work was organised, no word about blind readers or realism.
At the end the instrument's tests as a whole, once, in the background (`tests/test_octa_*.py tests/test_vnv_octa_*.py`), `tests/test_documents.py`, `tests/test_packaging.py`, black, isort, `git diff --check`.

`HOME/REPORT.md`, written as you go, under 200 lines: what was done file by file, decisions, what each new test holds, runs with counts and times, the seconds and megabytes of 1, what stays by hand when the numbers are set anew, what is not done or not sure. If a report is there already, a hand before you was stopped: read it and go on from there.

Another hand works on `retina/` in another worktree; both trees are joined afterwards by a third: keep your changes out of `retina/` and of the parts of the documents that are about vessels and beds.
