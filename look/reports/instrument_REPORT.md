# Report: five forms of the OCTA instrument and the preset `plex_3mm_matched`

Work tree `wt/octa_forms`, 23 December 2026: built 08:14 to 11:10 UTC, then read by two readers, then mended 12:30 to
14:10 UTC (all 23 findings; the section "The findings" has each). Nothing is committed. All five forms, the seventh
preset, their tests and the documents are there. With every form off no picture, map, label or digest of the six
presets has changed: `SHOTS_BEFORE_THE_FORMS`, `LABELS_BEFORE_THE_SCAN`, `THE_SCAN_OF_THE_SEED`, `THE_PLAN_OF_THE_SEED`,
`REFERENCE_NUMBERS` and the six `DIGESTS` stand as they stood (one row more in `DIGESTS`), and the tests on them pass.
`OWN` is `work/`, `MEND` is `work/mend/` beside this file.

## Look at this first

1. **The preset is not quite the camera of the search, in two things.** The documents, the evidence and `NOT_CLAIMED`
   say so now, and that no picture of the preset was held against the five published ones.
   - *Offsets of rows.* `with_cap` of the trial leaves that step out; the preset carries 0.65 from `plex_3mm`, as the
     brief says. Superficial picture with against without: 1.9 to 4.3 grey levels in the mean of the differences, 34 to
     83 at the most, on two stand-ins; 2.9 to 3.4 and 23 to 42 on fields of 3 mm of the eyes 12, 2001, 2002, 2005.
     To take none away as the search did: `"display.row_offset_removal": 0.0` into `_SET_ANEW`, a 22nd number. Six tests
     then fail and name what goes with it (tried on a copy): the row in `MATCHED` and in the table of `docs/model.md` 13.3,
     one F less and one E more there, the digest, the line of `NOT_CLAIMED`. No test names the rest: the entry in
     `_NOT_AS_IN_THE_SEARCH`, "21 numbers" (13.3, `CLAUDE.md`, `CHANGELOG.rst`) and the sentences on the offsets in the
     docstring of `presets.py`, in 13.3 ("The two part in four things"), `CLAUDE.md` and `CHANGELOG.rst`.
   - *The fade against `dim`.* `fade=(0.243, 0.55, 0.70)` does not do what `dim` does on beds that the package builds
     with its defaults. On the four fields named above (`MEND/fade_on_the_package.py`, `where_above.py`): 6 to 13 % of the
     superficial bed lies below 0.55 of the way; of the deeper beds 6 to 8 % lies above 0.55, 69 to 77 % of that within
     0.8 mm of the fovea, and 77 to 83 % at 0.70 and beyond. Of what `dim` takes of the noise-free map the fade takes 1
     to 44 % at 0.30 to 0.45 mm from the fovea, 35 to 71 % at 0.45 to 0.6, 72 to 91 % at 0.6 to 0.8, 92 to 96 % at 0.8
     to 1.0, and all of it beyond. So beside the dark centre the pictures are brighter than by label: 45, 83, 78 and 78
     against 42, 76, 72 and 71 grey levels in the innermost of these rings. Other places of the fade, or a fade by
     bed, would be another decision than the brief's; none was made here.
2. **To set the numbers anew**: `cd WT && PYTHONPATH=WT/src /opt/vev/bin/python -B OWN/set_anew.py SETTINGS.json` says what a
   settings file of the search changes, with `--write` it writes it into the four places: `_SET_ANEW`
   (`octa/presets.py`), `MATCHED` (`tests/test_octa_presets.py`), the table of 13.3, the digest
   (`tests/test_octa_presets_noncommercial.py`). Tried again on a copy of the final sources, all 21 numbers changed:
   1,022 tests pass there, none fails. A setting without a row in the table is named, not written. What stays by hand:
   - The two places of the fade are in no settings file. The entry of the fade has the reading behind them (0.10 to 0.55,
     0.59 and more), which a test holds against the table, and 13.3 has the counts of the four eyes.
   - If the beam is not wider than 8.6 um, the test of the reach fails; `motion.py`, 13.2, 13.5, 13.10 and `CLAUDE.md`
     say "wider".
   - Two measured sentences of 13.7 are of the present gaps and held by no test: 0.36 and 0.08 for the outermost line, and
     that a vessel of 6 um is in the label all along.
3. **One stale word stays**: `octa/presets_noncommercial.py`, line 30, "in their places among the six". The brief keeps
   that file closed.

## File by file (`src/vivarium_eye_vessels/`)

- `octa/presets.py`: `Display.background_most`, `SlabRule.fade`, `Noise.streak` and `streak_px`, `Preset.fast_share` and
  `gaps` (last, because they have defaults), the record `Gaps`; their checks (`_RANGES`, `_ABOVE_0`, `_NOT_BELOW_0`, the fade
  in `_known`); `digest` leaves out what is off (`_LEFT_OUT_OF_A_DIGEST`); the table `_SET_ANEW` (21 numbers); the evidence
  of the seventh preset (94 entries, 582 in all); four lines more of `NOT_CLAIMED` (20).
- `octa/acquire.py`: the public steps `share_in_gaps`, `with_gaps` and `shared_with_neighbours`, the constant
  `GAP_REACH_CELLS`; the fade in `project`; `background_most` in `processed`; six entries more in `record["forms"]`.
- `octa/compose.py`: streaks in `zone_fields`. `octa/scene.py`: `Slab.left_by_fade`. `octa/randomise.py`: stream 7010.
- `octa/labels.py`: what a vessel is expected to show follows fade, gaps (in the mean) and share, for still and for
  displaced A-scans; a displaced part without a pixel; the definition of `visible_<slab>`.
- `octa/truth.py`, `octa/motion.py`: docstrings. `vnv/octa_measures.py`: the new name.
- `octa/dataset.py`: `gaps` in a params file; the forms in `run.json`; the README says which forms are on, with their
  numbers, and how many numbers are of the search; the five papers as a set of the README; a data set of other code
  under the same version is refused by the names of the forms, or of the preset, that differ.
- Tests: `tests/test_octa_forms.py` (new, 71) and changes in fifteen other files: 134 more, 5,010 in all, 2,088 of the
  instrument. Documents: `docs/model.md` (13; sentences in 9 to 12), `docs/validation.md` (1, 3.9, 7), `README.rst`,
  `CHANGELOG.rst`, `CLAUDE.md`, the module docstrings.

## Decisions that the brief left open

- The names are those of the brief. `_MOST_SIGMA_PX` (256) moved from `compose.py` to `presets.py`, whose records need it.
- The share along the fast axis is given after the reflectance, the dark lines and the blinks and before the
  volumes are merged. `QUIET` has the gaps: they are numbers of the preset, and act on the noise-free map.
- The two depth cells above and below are counted by their numbers, as the brief says; the trial's window runs over the
  listed cells with lumen. With full beds the two give the same grey levels in every slab, on a sparse network they
  differ (260 of 10,000 pixels of the deep slab of the little eye, 0 of the superficial one).
- Labels: of the gaps the mean 1 - (1 - left) x share, with the 3 x 3 A-scans of the eye; the chain takes those of the
  picture, as the text of the step says. The fade of a slab does not act on what the cells above it leave as a tail.
- `truth.shown`: a gap does not make a voxel unseen. A gap is, as the speckle, what the looks of one scan found.
- `gaps.power` and `gaps.soft` were constants of the trial: their entries say that the search held them.
- No picture of the seventh preset is pinned, because its numbers will change; its digest is.
- The README of every data set has a paragraph on the five forms, also where they are off. Its sentence on slabs with one
  and the same picture leaves a slab with a fade out. A slab that a params file adds needs no `fade`.
- The labels of a preset with gaps hold two cells ahead and the looks of blood of two behind. At the largest pattern of a
  data set with all five forms on: 1,606 MB on the stand-in (1,492 and 1,494 without), 1,778 MB on the nerve head of
  eye 2003 (1,718 and 1,771 without), one run each with the forms, held by no test.

## The findings of the two readers, and what became of each

Every one was looked at again with a script or in the code, and every one is right in the main; all are mended.

| | Finding | What became of it |
|---|---|---|
| 1 | the evidence of the fade says of the model's vessels what holds for those of the search | the entry says of which vessels the reading is, and that the package's beds are not parted so; 13.3 has the counts of four eyes |
| 2 | the docstring of `Shot` names 7 of 13 forms | it names all; a test holds it against the record |
| 3 | "shorter reach than the others at any focus" is not so | 13.5, `motion.py`, `CLAUDE.md`: at no focus longer than `plex_3mm` (seen at 601 defoci) |
| 4 | the outermost line of A-scans is not among the limits of the labels | 13.7 has it, with 0.36 there and 0.08 inside |
| 5 | bare `IndexError` where a displaced part holds no pixel (older than this change) | `labels._in_parts` leaves such a part out; a test; `CHANGELOG.rst` |
| 6 | gaps, and the share beside a strip, reach one line further | "What a seed fixes", 13.5 and `CLAUDE.md` say so; a test holds 0, 1 and 2 lines for eight cases |
| 7 | "the one measurement", "no eye of the model rendered for a fit" beside the search | all places now say "pictures of this package" and that the search held pictures of its own |
| 8 | as 1; and the places of the fade stand outside the one table | the entry names the reading, not the places; a test holds the reading against the table |
| 9 | more is claimed for the preset than was held | a block in 13.3 (four things in which the pictures part), a line more in `NOT_CLAIMED`, the entry of the row offsets, the docstrings, `README.rst`, the README of a data set, `CHANGELOG.rst` |
| 10 | no test holds gaps and fade in every volume | the scan by hand lays the gaps of each volume; the test of the fade runs on a device of two volumes too |
| 11 | three false statements on the beam of the seventh | 24 in focus is said of the six with 8.6 um; reach as in 3; the border is 95 um, inside the 86 to 161 of the others |
| 12 | "labels follow them only in the mean of all scans" | said form by form: fade and share as they are, gaps in the mean, streaks and held background not |
| 13 | sentences that seven presets made stale | all fifteen places, and those that a search for counts found beside them, but for item 3 above |
| 14 | the rule "3 x 3 beside it in the picture" has no test | the tests of 6 and 10 hold it: gaps as at rest fail both |
| 15 | the key (0, zone, 1) is held for the inner zone alone | the test of the mixture runs over both zones |
| 16 | `raw` with the held background, and the share in what the removal compares with, are held by nothing | a test each |
| 17 | an assertion that cannot fail | in its place: the beam is wider, and ends no nearer than that of `plex_3mm`, at every defocus |
| 18 | the guards against overflow are never reached | a power of 12 on a length of 1e-300, 1e300 looks, an edge of 1e-310 |
| 19 | three rules of the data set without a test | an unknown form in `run.json`; a fade of the deep slab and streaks of the outer zone in the README |
| 20 | with strong gaps `visible_<slab>` is not the most that a scan can show | 13.7, `labels.py`, the README of a data set and the entry of the label in the data dictionary say so; a test has such a vessel |
| 21 | the megabytes are not of a params file | 13.11 and `CLAUDE.md`: the stand-in had its forms from a script, the nerve head from a params file |
| 22 | "2077 tests, about 19 minutes" | the minutes are said of the 1,944 tests that they were of |
| 23 | "stored digests hold that" the maps do not change | pictures and labels by digests, maps before the display by numbers to 1e-6; "and of its measures" went out of `CLAUDE.md` |

Found beside them while the whole change was read again, and mended: the known misses, which every README prints, were
found without the five forms (the last line of `NOT_CLAIMED` says so); the deeper slabs of the preset have the gaps and the
share (13.3); the README of a data set said that every number has an entry of evidence, which those of a form that is off
do not; the closing step ended in a bare `KeyError` where `run.json` names a preset that the package lacks.

## What the tests hold, and that they fail without the rule

Each rule was taken out or bent in a copy of the package, by itself: 77 changes when the forms were built
(`OWN/mutants_*.out`) and 26 for the mending (`MEND/mutants.out`, `mutants_last.out`). Every one fails the test that holds
the rule. `tests/test_octa_forms.py`: the background of a held picture against the weights of the Gaussian as a matrix; the
share A-scan by A-scan and in whole scans of one and of two volumes with a tilt, a shadow, a dark line and a blink; the
fade of vessels at eight depths, under sloped surfaces, for a displaced A-scan, as a step; the mixture of either zone, its law
and its correlation; the share of the places without a red cell and the gap at every place, in every volume, displaced or
not, in the copy below and in the noise-free map; the labels against the mean of 16 pictures and against whole maps of every
depth cell; what no label follows; off is off to the bit; a fresh process; the record; 27 refusals; the ends of the ranges;
the digest; the unit V; what a scan could show. Elsewhere: the preset against `MATCHED`, its evidence, the five papers, the
table of the document; what params make of the forms and what the README says; data sets of other code.
Beside the tests: 61 presets at the ends of what a number of a form can be give finite scans and labels (`OWN/extremes.py`).

## Test runs (nice 10 to 12, a machine shared with other jobs)

| UTC | What | Result |
|---|---|---|
| 10:24 to 11:03 | the instrument as a whole, before the readers | 2,077 passed, 2,342 s |
| 12:45 to 12:56 | the files that changed, by themselves or in part: forms, motion, presets, surfaces, data sets, labels | 70, 27, 305, 22 and 3 passed |
| 13:05 to 13:07 | the last three mends: labels, forms, data sets | 11 passed |
| 13:11 to 13:14 | `test_documents.py`, `test_packaging.py`, on the final documents | 28 passed, 157 s |
| 13:14 to 13:36 | a copy of the final tree with other numbers of the seventh preset: eight files, and of the others the tests that name it or every preset | 1,022 passed (558, 411, 9 and 44) |
| 13:22 to 13:26 | the two other files that read modules of the instrument: `test_retina_bed_modules.py`, `test_retina_layers.py` | 92 passed, 223 s |
| 13:11 to 14:01 | **the instrument as a whole**, on the final sources: `tests/test_octa_*.py tests/test_vnv_octa_*.py` | **2,088 passed**, none failed or skipped, 3,021 s at a load of 4 to 8 |
| 14:05 to 14:10 | after two sentences of `docs/validation.md` were changed at 13:27: `test_documents.py`, `test_packaging.py`, and of the two files that read it the tests that do | 41 and 3 passed |

black and isort: nothing to change in the tree. `git diff --check`: clean.

## Not done, not sure

- Whether the pictures of the preset have the numbers of the five published ones was not measured here, with any
  vessels. Its deep slabs have the gaps and the share as well, and nobody has looked at them.
- The minutes and megabytes of the whole suite in the documents are of older runs, as they say.
- The rest of the suite (the beds, the vessels, the components) was not run but for the two files named above that read
  modules of the instrument: nothing else of it reads what was changed.
- A first beginning of the last run was stopped after five minutes, by its task id, for the last three mends. So was one of
  the hand before, after ten minutes.
- Nothing was refused by a safeguard. No git command that writes was used.
