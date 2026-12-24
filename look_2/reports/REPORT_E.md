# The OCTA instrument, third step: report E

Begun 24 December 2026, 04:20 UTC. Tree: `wt/camera` at commit 87426e1, nothing committed. Scripts in `work/` (`run.sh wt|before|NAME SCRIPT` runs one on the work
tree, on the copy of the unchanged tree or on a copy NAME in /dev/shm/camera_e; `tests.sh` runs tests of the work tree; `splice.py FILE EDITS` lays the edits of `work/edits/`).

State (07:45 UTC): done. Code, tests and documents are changed as asked; the preset has the numbers of `trial/settings_2.json` (the note of 04:53 UTC in this folder, found at
05:16, was followed). What was measured with them stands in the documents, and goes stale with the next numbers and with the vessels of the other hand (list below).

## Read this first

**1. What the two slabs show** with the cut 18 um above the border (eleven eyes with side trees, 2001 to 2008, 11, 12, 6001; 3 mm at the fovea; `what_shows.py`), per cent of
the length of a bed, least to greatest:

| bed | superficial slab | deep slab | neither |
|---|---|---|---|
| superficial, nerve fibre layer, drawn vessels | 100 | 0 | 0 |
| intermediate | 1 to 4 | **18 to 27** | 72 to 80 |
| deep | 0 | 93 to 97 | 3 to 7 |
| vessels between beds | 45 to 56 | 17 to 25 | 27 to 31 |

- The superficial slab is as the note expects. **The deep slab still has a fifth to a quarter of the intermediate bed**, nearly all of it beyond 1.2 mm from the fovea (37 % of the
  bed there, 5 % at 0.8 to 1.2 mm, none nearer): its top, 15 um above `ZEISS_IPL`, runs through that bed there. The sentences say so.
- Within 0.45 mm the intermediate bed lies as high as the superficial one: 40 % of it is in the superficial slab there (13 to 100 by eye), and no offset parts the two.
- Intermediate bed in the superficial slab by the offset: 57 % at 0, 46 at -5, 31 at -10, 22 at -12, 8 at -15, 1 at -18, 1 at -21; the superficial bed whole at each.
- Out to 0.17 mm from the middle of the fovea (0.09 to 0.27) the superficial slab has no thickness. No vessel of the eleven networks lies over that place.

**2. The drift is a little too long for the pictures as they are now.** At the size of a printed figure the rows of the preset lie 1.2 to 1.35 times as far aside across the
rows as those of the four published pictures (with the older cut and camera 1.0 to 1.2), and as far along them. By step (`m6_steps.py`, 8 scans of 4 eyes), across / along: 1.97 um
1.19 to 1.36 / 1.0 to 1.1; 1.7 um 1.05 to 1.21 / 0.85 to 0.94; 1.55 um 1.04 to 1.19 / 0.77 to 0.85; 1.4 um 0.93 to 1.03 / 0.68 to 0.80. The step was left as the settings have it.

**3. Nearly half of the superficial picture is black** with these numbers: 0.42 to 0.45 of its pixels in nominal scans, 0.50 to 0.51 of those of the deep one (`plex_3mm`: 0.07 and
0.10), and 0.12 to 0.14 of what `visible_superficial` marks. Whether published pictures have as much was not looked at here.

**4. The labels.** A capillary that goes down to a deeper bed ends where its slab ends: the centre lines of the superficial slab have 439 to 521 free ends and lie in 33 to 47 parts
(300 pixels, three eyes at rest), with the published cut 105 to 114 and 2 to 7.

**5. The bounds hold.** The two scenes at the largest pattern of a data set, with what this preset has and theirs (`angiovue_6mm_hd`) has not (four forms, tissue between two
slabs, 12 looks): the stand-in 1,533 MB in 281 s, the nerve head of eye 2003 1,763 MB in 388 s, under the 2,048 MB of the tests. A scan of 3 mm (eye 12, 82,161 pieces, two
scans with all labels, load 5 to 6): scene 1.0 s, scan 3.2 to 3.3, what it could show 2.6, labels 11.5 to 13.4 s, 602 MB; with 8 looks 599 MB and the same seconds.

## What was done, file by file (`src/vivarium_eye_vessels/octa/`)

- `presets.py`: `SlabRule.fade` and its row of `FORMS` are gone (13 forms, four of them off by default; `scale_per_um` is on in one zone of one preset, and the sentences say so).
  `_SET_ANEW` has the 34 places of the settings. Two texts of evidence, one for each search; the cut has an entry of its own (E, with the count of closed cells), the two bounds of the
  noise zones follow from it (D). The spread of the black is computed from the two whites, so nothing is written for a new white. The entries of the published slab rule say what the
  preset keeps of it. `NOT_CLAIMED` has 24 lines (3 more): not the published slabs; the two single slabs do not show every vessel (with the shares above); `all` and `retina` not looked at.
  94 entries for the preset, 582 in all.
- `compose.py`: a noise zone without thickness went to a slab by the order of the surfaces. A border of the layers and a surface of the Zeiss rule have no order in every retina: there the
  depths at the place decide (`_not_below` gives None). Without this the slab `all` would have lost the inner noise in the middle of the fovea.
- `scene.py`, `acquire.py`, `labels.py`: the fade is out. Every slab was cut by its own bounds already; the labels keep the cells above the deep slab as a run of their own where they are
  not those of the superficial slab (that was so, and is held now). What a slab without thickness holds is said: nothing of the tissue, what rises above the retina for a slab from `ILM`.
- `dataset.py`: the README gives both places of a cut with the evidence of each, says that the tissue between is in neither (or in both, for a preset of a params file), and counts the
  numbers by search; four forms; the last known miss; what readers said is of an earlier state. A slab of a params file takes the fields of a rule and no others.
- `randomise.py` takes the 0.01 V from `presets.py`, where it stands once. `motion.py`: its example names the drift and the fine pixel that it is of. `__init__.py`.
- `vnv/octa_measures.py`: one sentence of `line_wander` (what scans at rest read).
- Tests: 10 new ones and 21 rules taken out of a copy, one at a time, each seen to fail (`mutants.py`). A new helper, `with_tissue_between`, makes such a preset, so that no
  rule hangs on the numbers of `plex_3mm_matched`. A test of the bench held that its vessels lie in the superficial slab of every preset; for this one it holds that down to the axes.
- Documents: `docs/model.md` 9 (one sentence), 13, 13.2 to 13.8, 13.10 (what the two slabs do not show, with two tables; the dark middle; the events), 13.11; `docs/validation.md` head, 1, 7, 7.1, 7.5, 7.9 (sentences alone);
  `README.rst`, `CHANGELOG.rst` (the first entry), `CLAUDE.md`.

## Decisions

1. `NOT_CLAIMED` and not `KNOWN_MISSES` for what lies between the slabs: the first is by preset, the second is what every preset misses. Whatever hands pictures on prints both.
2. A place of a vessel is in a slab where a depth cell of its lumen is, as the scene and the labels have it. The shares are of the length in space. In the plane they are the same for the
   beds and other ones for the steep vessels between beds (eyes 12 and 2001: 20 to 23, 44 to 47, 32 to 33 %), and there the labels themselves give them to 0.4 % (`check_what_shows.py`).
3. The word on readers ("3 of 6") stays in README, CLAUDE.md, changelog and the README of a data set, and is said of superficial pictures of an earlier state.
4. Sentences on the size of an effect name the numbers with which it was computed, so that they stay true when the preset moves (13.5, 13.7, 13.10, `motion.py`).
5. The drift step and the rate of the events were left as the settings have them.

## How the numbers are set anew, and what stays by hand

    /opt/vev/bin/python -B HOME/work/set_anew.py SETTINGS.json --write [--tree TREE]        (without --write it says what would change)

It writes `_SET_ANEW` (presets.py), `MATCHED` (tests/test_octa_presets.py), the table of `docs/model.md` 13.3 and the digest (tests/test_octa_presets_noncommercial.py), all or none,
to three digits, and says where it rounds. It stops where a sentence would become untrue that no table holds: another surface, an offset that is not above it, three unequal places
of the cut, a number that its evidence says is held at 0, a form switched off, a white that is not far below 1.08, a place that is not set anew yet.

What was MEASURED is another thing. `work/measure_all.sh > LOG` (about half an hour, one process at a time) grows the fields, measures everything once more and says before each number
where it stands. Of it `what_shows.py --short --write TREE PREFIX...` writes its own numbers: the line of `NOT_CLAIMED`, the two tables and the offsets of 13.10, the changelog.
By hand from the log stay the places of this list, which are all the numbers that were measured on fields with side trees or on this preset:

- `presets.py`: `_UNDER_THE_DRIFT` (breaks of the events) and `_OF_THE_DRIFT` (how far the rows lie aside). Tests hold the first against 13.10, the second against `docs/validation.md` 7.1.
- `docs/model.md`: 13.7 (free ends and parts; black in what is called visible; parts at 1,024 pixels; the shares of gaps in an eye), 13.8 (megabytes at the bound with the forms, by
  `at_the_bound.sh`), 13.10 (the dark middle; out to where the slab has no thickness, by `no_slab_in_the_pit.py`; the events and from where a fall counts; the words about the two
  tables), 13.11 (the whole command; the costs with the looks and the slabs).
- `docs/validation.md` 7.1 (scans at rest; the table; the sentences below it), and the docstring of `octa_measures.line_wander`. `README.rst` (seconds of one eye).
- Words that hang on the cut being near 18 um: "next to nothing of the intermediate bed", "most of the intermediate bed" (head of presets.py, the entry of the cut, `NOT_CLAIMED`,
  13.3, 13.10, changelog). At 12 um above the border they are not true any more (22 %).

**Sentences of `docs/validation.md` 7.9 that became untrue, or are of an earlier state** (left for you; what was changed there says that the preset has other numbers since):
- "on 22 and 23 December 2026"; "Five published pictures ..., superficial slab" as all that the numbers rest on; 7.7: "the settings of 7.9 were chosen on five printed pictures".
- "The last search was over the camera alone, on the vessels as they are now": neither the last nor those vessels.
- The column `plex_3mm_matched` of the table, the numbers on the strip beside larger vessels, "Its networks were the same to the last bit", and the `line_wander` numbers of
  "The pictures of the package were those ...": of the numbers of before (7.1 has those of now).
- "one of the version that is in the package by 3 of 6"; "Side by side the two kinds are still told apart"; "What still differs".
- Whoever rewrites 7.9 changes `_BESIDE_PUBLISHED_PICTURES` (dataset.py) with it, and its copy and the table of sentences in `tests/test_octa_dataset.py`, which hold the two together.
- In the parts of the other hand: `docs/model.md`, sections 10 and 12 (12.8 near "set together", 12.15 "What the numbers rest on") say that the preset and the side trees were set on five
  published pictures of the superficial slab.

## What was run (times by the clock, one process at a time, load 5 to 7)

- `what_shows.py` on eleven eyes: 8 s. All measurements (`measure_all.sh` in parts): 05:17 to 05:42 UTC.
- Six older presets, `six_as_before.py` against the tree of before (pictures, maps, noise-free maps, labels on both grids, what a scan could show, truth, digests, evidence; 6,348 entries):
  none differs, at 04:42 UTC and once more at 07:22 UTC on the final code.
- Test files by themselves (05:43 to 06:20 UTC): presets, notice, surfaces, randomiser 568 passed; compose, scene, forms, package 375 passed and one failed (the vessels of the bench, mended);
  labels 155; acquire, motion 411; dataset 250 passed and two failed (two sentences, mended).
- Mutants: 21 of 21 rules seen by a test when they are taken out (`mutants.py`, a minute and a half).
- The preset set to 30 other numbers in a copy (`set_anew.py --write --tree`), the ten test files that use a preset of the package: 1,545 passed, five failed for reasons other than a size:
  the two sentences above, a test that did not see a wrapped line (all three mended, and passed on the copy then), and two of the notice: one of my made-up numbers was by chance that of
  a preset under the notice at a field of the same name. `set_anew.py` refuses such a number now, by the reading of that test, and asks for another last digit.
- The bounds with the forms, two slabs and 12 looks: above (281 and 388 s). `octa_dataset OUT --eyes 12`: 87 s, 681 MB, 16.7 MB; a second time 2 s, no file changed.
- All tests of the instrument, once, on the final code (06:48 to 07:20 UTC, load 7): 2,140 passed, none skipped, in 32 minutes. The two tests at the bound: the stand-in 1,527 MB, the
  nerve head of eye 2003 1,862 MB (by itself 1,833 on this tree and 1,829 on the tree of before, 07:22 to 07:32 UTC: the 30 MB more came in the run of all tests alone, and no
  cause was found). After it numbers of 13.8, 13.10, 13.11 and 7.6 were entered; the tests that read the documents ran again: 287 passed (documents, packaging, presets,
  notice), and five of the data sets.
- `tests/test_documents.py`, `tests/test_packaging.py`: 32 passed (66 s). The suite has 5,429 tests now (5,431 before: 14 fewer in the file of the forms, 12 more in others).
- black, isort, `git diff --check`: clean. `CLAUDE.md` has 34,902 bytes.

## Not done, or not sure

- Nobody looked at pictures of the preset as it is now, but one glance for errors (eye 12, both slabs, `all`, the centre lines).
- Whether 0.42 to 0.45 of black pixels is what the published superficial pictures have was not measured (no picture of them is here).
- The coordinator's reason for 18 um ("the picture lies nearer to the published ones the less of the intermediate bed is in it") is not in the evidence as a finding of its own, because
  no number for it was given; the entry has the count of closed cells and the share of the bed by offset, which I counted.
- That the deep slab was wrong "14 to 26 um below that border" is given as the brief has it. By rings the top now lies 51 um below it nearest to the fovea and 8 um beyond 1.2 mm (medians).
- `docs/validation.md` 7.9: see the list above.
- `measure_all.sh` was put together from the parts that ran and has not run as one script (its syntax was checked). `what_shows.py --write` was tried on a copy with eleven and with three eyes.
- Joining: paragraphs of section 13 of `docs/model.md` were wrapped again whole. Conflicts are likeliest there, in the counts of tests, in the first entry of the changelog, in `CLAUDE.md`
  line 14 and in the head of `docs/validation.md` (the paragraph on the capillary beds).
- For the joined tree: `set_anew.py` and `what_shows.py` take it as `--tree` and `--write`; `run.sh` and `tests.sh` name the tree in one line each. Logs of the runs: `work/logs/`.
- No safeguard refused anything. No commit, no download, nothing changed in `retina/`, under the notice or in the governance files. /dev/shm/camera_e is removed.
