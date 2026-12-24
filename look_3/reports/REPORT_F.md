# The larger vessels of a field with side trees, and a border of the camera: report F

Begun 24 December 2026, 10:10 UTC. Written as the work goes; a line that says OPEN is not done yet.
Tree: `S/wt/whole`. Scripts: `HOME/work` (`run.sh wt SCRIPT` runs one on the tree, `t.sh ARGS` runs tests, one at a time by a lock); what is kept for the time of the work is in
/dev/shm/larger_f.

## 1. Read first: what I mended that changes a network (11:15 UTC; your search has the first alone)

1. **The eddies: their turns and widths were the numbers of their places** (every eye with side trees is another one). `tissue.lattice` strays the place of a cell by the draws
   1 and 2 of its stream, and `_drawn_eddies` took the turn and the width from the draws 1 and 2 again: the turn was a function of how far the place strays (an eddy near the middle of
   its cell turned one way, one that strays far the other way), and the width of the direction in which it does. They are the draws 3 and 4 now. The distribution of the numbers
   is what it was, so what a search over the numbers found of them holds; the eddies of a given eye are others.
2. **One definition of a bend** (every eye with side trees is another one, in its smallest branches). A drawn vessel looked for its bend by places (the turn between the straight way over 0.06 mm
   to a place and the straight way on), a branch of the filling that is left by another by the headings of two steps, 8 before and 8 behind, which is another angle and nearly twice as large.
   Both go by the places now (`side_trees._worth_leaving_at`). Of a drawn vessel nothing moves by a bit. Eye 12: of 411 branches of the filling that leave another one 253 leave at another step.
3. **How wide an eddy may be** (no eddy with the numbers as they are). Whether the avascular zone is near was asked only of an eddy nearer to the fovea than 2.3 mm (2 mm and the fade of the displacement); one farther out
   could be wider than a third of the way to the zone. All are asked now. With the numbers as they are no eddy is another one by it (none is wider than 0.63 mm).

Nothing else that I changed moves a network. With `side_tree_eddy`, `side_tree_bend_within` and `line_edge_calm` 0 a field is, bit for bit, what the code without the rules gives (section 4).

**What is refused now, so that the search does not end in it.** `side_tree_eddy` outside 0 to 1.5; `side_tree_eddy_mm` below 0.12; `side_tree_eddy_within` outside 0 to 16; `side_tree_eddy_every` not above 0, or below
a sixteenth of `_within`; and **eddies that shear the tissue by more than 2 mm a mm in the root mean square: `eddy` x `eddy_mm` / `eddy_every` above 0.74** (the numbers now: 0.34). The map of the eddies is
one-to-one whatever they are, but a drawn vessel is straight from row to row. Pairs of vessels of one type that came to cross in eleven eyes (0 with the numbers as they are; shear 0.9):

| eddy, mm, every | shear | pairs of one type | artery and vein: went, came (of about 1,200) | zone moved, um | nerve head, um |
|---|---|---|---|---|---|
| 0.72, 0.42, 0.9 (the defaults) | 0.9 | 0 | 2, 2 | 33 | 25 |
| 1.0 / 1.25 / 1.5, 0.42, 0.9 | 1.3 / 1.6 / 1.9 | 0 / 1 / 2 | 2, 2 / 3, 3 / 3, 4 | 46 / 57 / 69 | 35 / 44 / 53 |
| 1.5, 0.42, 0.85; 0.75, 0.42, 0.425; 0.75, 0.9, 0.9 | 2.0 | 1; 3; 1 | 2, 3; 3, 8; 2, 2 | 63; 59; 64 | 57; 23; 32 |
| 1.5, 0.42, 0.68; 0.75, 0.42, 0.34 | 2.5 | 36; 15 | 8, 45; 4, 13 | 75; 106 | 30; 28 |

Also refused: `side_tree_bend_within` below 0 or above 1,000 steps (8 mm), `line_edge_calm` and `deep_line_edge_calm` outside 0 to 1, `line_edge_calm_mm` not above 0; and with eddies a node table that does not say where
the nerve head lies (with `side_tree_meander_um` 0 it gave a plan without eddies and without a word).

## 2. What was done, file by file

`src/vivarium_eye_vessels/retina/`
- `wiring.py`: the eddies as in section 1; `Meander.eddies` closed to writing; neutral defaults of the class (no eddies unless they are asked for); doors; the record `drawn.meander` of a network counts them (`eddies`, new
  key); the text of `Meander` has a paragraph on what they are (a device of the drawing, no finding) and on why vessels can cross all the same. `_usual_shear` is the measure of the new bound.
- `side_trees.py`: section 1, 2; `bend_within` at most 1,000 steps; a paragraph "Where a branch leaves" (the branches of the power law and of the filling look for a bend; ends, arms, those to the zone and the covering do not).
- `lines.py`: arithmetic unchanged; the default of `Rule.edge_calm` is that of its parameter now (it was 0 beside 0.7), as for every other number of the rule. `bed_params.py`, `layers.py`, `tissue.py` (`lattice` says that it takes the draws 1 and 2),
  `capillaries.py`, `__init__.py`: comments and texts.
`octa/`: `presets.py` (`noise.1.top` = the top of the deep slab; its evidence D; the head and the comments), `compose.py` (text), `dataset.py` (section 6).
Tests: `test_retina_drawn_table.py` (6 new, 9 refusals), `test_retina_side_trees.py` (3 new), `test_retina_lines.py` (1 new), `test_retina_capillaries_side_trees.py` (2 new, 11 refusals), `test_retina_bed_params.py`, `test_retina_tissue.py`, `reference/params.json`,
`test_octa_presets.py`, `_presets_noncommercial.py` (the digest alone), `_compose.py`, `_surfaces.py`, `_dataset.py`, `octa_helpers.py` (`with_tissue_between` has the outer zone at the deep slab, or where it is told), `test_vasculature_component.py`, `test_retina_places.py` and `test_vnv_octa_measures.py` (a count of parameters each).
Two tests that were there hung on a number and do not any more: that no node lies inside the rim of the avascular zone (an end of a vessel that arrives there may, by 3 um and not by 1: the rim has 240 points and goes past it by up to 0.7 um in eleven eyes,
1.4 um with other numbers), and the share of arterioles and venules in the little eye of `test_octa_dataset.py` (its bound of 10 % is gone).
Documents: `docs/model.md` (3.x: section 6; 10; 12.1, 12.2, 12.5 with its table and counts, 12.6, 12.7, 12.15; head of 13, 13.2, 13.3, 13.5, 13.10), two rows of `docs/validation.md` 7.5, `CHANGELOG.rst` (first entry), `README.rst`, `CLAUDE.md` (34,943 bytes).

## 3. The border of the camera

- `noise.1.top` is the top of `slabs.deep`. So in every preset the inner zone is the superficial slab and the outer one the deep slab, and tests say it so. In `plex_3mm_matched` the two do not meet: at the fovea (3 mm, layers of eleven eyes) 5 to 77 um lie
  between them everywhere, and beyond 3 mm from the fovea they overlap here and there by up to 4 um. The deep slab had held 0.44 of the older zone within 0.3 mm of the fovea and 0.74 at 1.2 to 1.6 mm.
- What it does (static noise without a vessel, same eyes, the numbers as they are; `zones_of_the_preset.py`): the deep slab has no noise at 0.41 of its A-scans (0.54 before), mean 0.028 V (0.020). `all` and `retina` hold both zones whole, before and now, but the
  outer one is thinner, and its scale grows with its tissue: mean 0.062 V (0.068), spread 0.023 (0.032). The tissue between has no noise of its own in them; its vessels they show. The superficial slab is unchanged.
- *So 0.41 of the A-scans of the deep noise are 0 still*: that is the offset and the scale of the zone (`noise.1.offset`, `.scale`), which were found with the older border, and the new border needs its own. In the tried run of `measure_all.sh` (four eyes, `out/try_measure_all.txt`) 0.45 to 0.47 of the pixels
  of the deep picture are black (0.50 to 0.51 in REPORT_E: the older border and grown beds) and 0.43 to 0.45 of those of the superficial one (0.42 to 0.45).
- The six older presets: no entry of 6,348 differs from the tree as I found it (`six_as_before.py`, 11:56 UTC; REPORT_E held that one against the commit).
- `set_anew.py` holds two pairs now (`noise.0.bottom` = `slabs.superficial.bottom`, `noise.1.top` = `slabs.deep.top`). A file that names a slab alone moves its zone with it; one with the older border in `noise.1.top` is stopped with a sentence.

## 4. With 0 the field of before

Held by pins that are older than the rules, on numbers of the tests' own: `BEFORE_THE_EDDIES` (eight places of the map, taken with the code of before), `THE_FOREST_OF_THE_TESTS` with `bend_within` 0, `THE_BED_OF_THE_TISSUE` with `edge_calm` 0, digests as they were; and a test
builds a little field with the numbers at 0 while the functions of the rules raise. Looked at once on whole fields against the code of `wt/joined` with `icp_blend` (0, 30) in both (`field_with_0.sh`): the node, segment and layer files are the same bytes and the
descriptions say the same but for the parameters: eye 12, 1.5 mm at (0.61, -0.41), 47,211 pieces; eye 2001, 1.5 mm at the fovea, 52,241; eye 6001, 1.0 mm at (-2.4, 1.7), 30,384 (`out/field_with_0.txt`).

## 5. Found, and not mended

1. *Two stems of one width.* Where equal areas of tissue are supplied two stems that hang at one node are as wide but for a last digit (0 to 30 pairs an eye in nine of eleven eyes), and that digit says which is the main stem of a kept end, not the rule of the text ("farther to
   positive x"). It is of the code without the three rules, so I left it, as with 0 a field has to be what it was: `round(laid["radius"][k], 12)` in the key of `wiring._eased` mends it and moves a few stems in some eyes. The test reads the digit off the package.
2. *Two trees on one side of a node.* With `bend_within` 0.08 several branches choose one bend: in eye 12 69 nodes have two trees on one side (19 with 0). They keep from each other as all do; no fault was seen in it.

## 6. The two reports: what was open or no longer fitted after the join

Mended (texts and tests, no number):
- D 1.4, `icp_blend` (0, 30): `docs/model.md` 12.2 (what the pair does), 12.15 (the sentence on the ring under the rows is gone), `layers.py`.
- D 5: the three tests of `tests/test_octa_dataset.py` that failed. The README of a data set names the numbers of side trees, lines, deeper beds and crowns that a run gives (seven prefixes, 230 names, before two and 158); how far vessels
  are moved it does not say with a number any more but by `meander` of the description. And the sentences that no test saw: which beds are laid in lines, what a piece of a crown is to a label (a venule of the deep bed), what the doors refuse.
- E: 12.15 says of the preset "but for its deep slab". The head of section 13 and the end of 12.15 say of which state the numbers of scenes and pictures are (deeper beds grown, no eddies, the older noise zone).
- *A sentence that `icp_blend` (0, 30) makes untrue, and that is still of the older state*: 13.10, "So the superficial picture has the intermediate bed at the rim of the avascular zone". It holds with the table above it (40 % of that bed within 0.45 mm), and both are of fields
  of before, as the head of 13 says now. On fields as they are built today the slab has 0 % of it there and 0 to 1 % in all (four eyes). `what_shows.py --write` sets the table, and the sentence by the number of its row (new).
- What the script had joined: a paragraph of the changelog ("The vessels were mended after those readings") had lost its line breaks and its sense; the other places that you name read well. Both lines of tests in `docs/validation.md` 7.5 that spoke of the
  common border say what is so now.

Left for you, because it is yours or hangs on the final numbers:
1. `docs/validation.md` 7.9: two lines are too long since the join (3931, 3942); "The vessels have been mended since" does not name the eddies, the bends, the calm and the noise zone; the list of REPORT_E still holds. `_BESIDE_PUBLISHED_PICTURES` (dataset.py) and its copy in
   `tests/test_octa_dataset.py` move with it. The counts of the traces (the cosine, the 22 degrees) stand in no document: the texts say "as often" and give no number. If 7.9 gets them, 12.6 can point there.
2. `docs/model.md` 12.15 "What the numbers rest on" and the paragraph under the table of 12.5 call the numbers of the eddies, the bends and the calm choices. If your search sets them on the published pictures, they are of the first paragraph.
3. D 1.5: the two deeper beds hold more than the layers ask of them (`middle_line_amount` about 1.7 and `deep_line_amount` about 1.9 would mend it): your decision; nothing changed.
4. `noise.1.scale` and `.offset` of the preset under the new border (section 3).
5. After `measure_all.sh` two paragraphs of `docs/model.md` go or change: "What this section gives of fields with side trees" (head of 13) and the sentence "What section 13 and section 7 ... and not again" (end of 12.15).
6. The places by hand: the list "how the numbers are set anew" of REPORT_E and that of D 10 stand as they are; the numbers of the eddies in 12.6 (29 to 32 eddies, 33 and 25 um) and of what comes to cross are filled by the script.

## 7. What was run (24 December, UTC, by the clock; one process at a time beside your search, a load of 3 to 6)

| What | Outcome |
|---|---|
| *Every new rule taken out of a copy* (`mutants.py`, 30) | 30 held. Two of them were first counted as held by a test that failed by itself (a slip of mine, mended at 12:18); the script asks now whether the tests pass on the sources as they are, and these two and the five others of the bends were run again |
| *With 0* (`field_with_0.sh`), *six older presets* (`six_as_before.py`) | sections 3 and 4 |
| *Eddies by their shear* (eleven eyes, nine settings; `eddies_of_eyes.py`, `combos.sh`) | the table of section 1 |
| *Other numbers, first rehearsal* (`rehearsal_all.sh`: 53 numbers of the vessels, 20 of the camera, 11:56 to 12:20) | the files of the beds: 1,269 passed, 4 failed: the pin of the small field, and three that were mended (the test above, a count, the rim); camera and documents: 628 passed |
| *Second rehearsal* (`rehearsal_more.sh`, the same numbers, 12:38 to 13:38) | data sets, scans, labels, scene, forms, motion, package: 1,148 passed, 2 failed (mended: a sentence of a README, the share above); component, specifications, tissue, fields without side trees, report, packaging: 394 passed |
| *The scripts of the end*, tried without writing | `set_numbers.py --check`: 235 names, each in every place; `measure_pins.py field`: 3 min; `numbers_of_documents.py --only drawn`: 4 min, no number is another; `measure_all.sh` on four eyes (11, 12, 2001, 6001): 42 min, every part runs; `what_shows.py --write` on a copy; `counts_of_tests.py --write` done |
| *The last tests on the final code* (`final_tests.sh`) | OPEN |

## 8. The commands for the end, in this order

`W` = `HOME/work`; every file is named with its whole path (`run.sh` works in /dev/shm/larger_f/camera). All go through one lock, so one runs at a time.

1. `W/run.sh wt W/d/set_numbers.py --file /ABS/numbers.json --write` (or `NAME=VALUE ...`; `side_tree_*`, `line_*`, `middle_*`, `deep_*`, `crown_*` and the five of the layers); seconds. It asks `check_parameters` before it writes.
2. `W/run.sh wt W/e/set_anew.py /ABS/SETTINGS.json --write`: the preset; seconds. `noise.0.bottom` and `noise.1.top` follow the slabs. Then `/opt/vev/bin/black src tests` in the tree and `W/run.sh wt W/d/set_numbers.py --check`.
3. `W/run.sh wt W/d/measure_pins.py field --write`: 3 minutes. (`forest lines crowns` only after a change of a rule: their numbers are their own.)
4. `rm -rf /dev/shm/larger_f/numbers; W/run.sh wt W/d/numbers_of_documents.py --write`: 30 to 40 minutes (`drawn` 4, ten fields 1 to 3 each, `rows_*` 4 each).
5. `rm -rf /dev/shm/larger_f/camera/nets; W/e/measure_all.sh > LOG`: about an hour for eleven eyes (42 minutes for four); then `W/run.sh wt W/e/what_shows.py --short --write WT NET...` (it prints its line in the log), and the places by hand (section 6, 6).
6. If the claims are to be of the final numbers: `W/d/box_of_fields.sh OUT` (two halos and overlaps, 30 minutes; 12.15) and `W/e/at_the_bound.sh` (10 minutes; 13.8).
7. `W/run.sh wt W/d/counts_of_tests.py --write` (1 minute; they are set now: do it again if a test is added), black, isort, `git diff --check`, all tests.
`W/rehearsal_all.sh OUT` and `W/rehearsal_more.sh OUT` (25 and 60 minutes) try numbers on a copy first; `W/mutants.py` takes the rules out again (20 minutes).

## 9. Not done, and not sure

- No picture was made or looked at. What the eddies, the bends and the calm look like is for your readers.
- No pin of a field with side trees and no number of a document was measured anew, as you asked, but for the sentence on the eddies in 12.6 (of the numbers as they are now). So `test_the_small_field_with_side_trees_is_the_field_that_is_pinned` fails until step 3.
- If a search ends with `side_tree_eddy` 0, three tests that ask for eddies in the usual eye fail and say so (`test_retina_drawn_table.py`, `test_retina_capillaries_side_trees.py` two; by reading, not tried), and `test_octa_dataset.py` once.
- The bound on the shear (2.0) rests on one draw of the eddies in each of eleven eyes and five settings. Below it one to three pairs of vessels of one type can still cross in eleven eyes (0 with the numbers as they are).
- The noise zones: no other scale or offset was tried under the new border.
- Nothing of `S/wt/joined` is newer than what WT has, but the two files that you brought yourself (your note of 10:46).
- `/dev/shm/larger_f` is removed; the scripts make it again (the eleven eyes in a minute and a half).

## 10. Safeguards

None refused anything. No commit, no download, nothing written outside WT, HOME and /dev/shm/larger_f.
