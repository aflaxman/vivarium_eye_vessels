# Corners at the branches, lines whose strands have like lumens, and what was left open: report G

24 December 2026, 15:15 to 18:06 UTC. Tree: `S/wt/whole`. Scripts: `HOME/work`, what they printed: `HOME/work/out`. Nothing is committed.
## 1. Read first: what I mended that makes another network than your patch does
Of the corners (`capillaries._feet_of_branches`, `_drawn_to_branches`):
1. *Crowns have no feet.* The patch took the pieces of the crowns for side trees, by their role: 108 of 828 feet of the small field were forks of crowns in the deep bed, and each moved the superficial vessels above it.
2. *Two branches at one node* had no corner (the patch asked for three pieces: about 20 nodes of the superficial bed in the small field). Now each pulls; together no more than the most that one does by itself.
3. *A fork of two arms.* An arm that was thinner by a last digit had the whole pull and one as wide none. From 0.9 of the lumen of the vessel on the pull falls, to nothing at 1 (13 % of the feet were above 0.9).
4. The tip lies at the place that the foot has with the waviness (up to 3 um beside it before).
The angles are what they were, by one measure on the graphs of seven fields (patch / now): the vessel (of 14 um and more) turns away from its branch by 16.8 to 18.2 / 17.2 to 19.4 degrees, the branch stands at 61 to 66 / 61 to 66 to the way on
(without corners 7 to 8 and 56 to 60). No point moves by more than 43 um. No node of the terminal ring moves at all, the label of the zone by 2.6 um at the most (eye 2002; 1.7 in 2001; not in the five others).

Of the lines (`lines._Strands`):
5. *Ties.* The patch counted a strand as a tie where three strands met of which none goes on in another: no line is there on which it could stand. Of 535 / 2,236 / 1,973 ties in the three beds of the small field 296 / 1,109 / 864 stand on a line at both ends, and only these are thinner now.
6. *Two strands between the same two junctions*, near each other: the line ran through one of them at one end and through the other at the other, by their numbers. It runs through the shorter at both.
7. *A line that closes on itself* within 0.45 mm counted strands twice, so their number was no standard normal one. Each counts once, by the nearer way. A ring that a single strand leaves goes on in itself, as one does that more leave (no count and no sum of lumens of the small field is another by that).
The shared numbers have a standard deviation of 0.994 to 0.999 in the three beds, so `lumen_sd` is still the spread. `lumen_held` holds a line; a tie is `lumen_tie` of what is held. A strand that ends in the open shares as any other and is no tie; what leaves no
way goes later, as before. The counts of a description (`tied_to_others`) are of capillaries that are laid to tie lines, not of these ties; no label and no truth in depth reads a tie.
No network, but wrong in the patch:
8. *The crossings in the description of a network stayed where they were before the corners*, and `octa.truth` looks for the two vessels within 2 um of them: it found 2 of 15 in the small field (14 of 62 in seven fields). They are moved with the vessels now, as the ends of the pathways and the feet of the venules are; all are found, 0.46 um off at the most.
9. *The label of the avascular zone* (your point 5) took a capillary that runs straight down for two places. See 4.
10. *The pressure along a drawn segment* went by the places with corners; it goes by those on the straight segment, as the lumen and the flow of the row do.
## 2. The code, file by file (WT)
- `retina/capillaries.py`: `_feet_of_branches`, `_drawn_to_branches` (plain arrays), `_feet_of_the_box`, `_with_corners`; the corners are the last thing `_courses` does. `_description` moves the ends
  of the pathways, the feet of the venules and the crossings. New key `side_trees.corners` (`feet`, `farthest_mm`). `_outline_of_the_zone`, `_solved(on_the_table)`, `_on_the_segments`. Doors below.
- `retina/lines.py`: `_Strands` (`of`, `ties`, `shared`), `_straight_on`; `Rule.lumen_along`, `lumen_tie`. `retina/bed_params.py`: the six names with your values. Docstrings only: `retina/__init__.py`, `wiring.py`,
  `interchange.py`, `vnv/capillary_anatomy.py`. `octa/presets.py`: `noise.0.scale_per_um` stands in `_SET_ANEW` with 0.0, and its entry of evidence is that of a start value of the search (point 6).
- *What is refused, by its name*: `side_tree_pull_mm` not above 0 or above 0.5 mm; `side_tree_pull_um` below 0 or above 0.75 of it (the map could fold); `line_lumen_along` below 0 or above 0.5 mm; `line_lumen_tie` not
  above 0 or above 5; the same two of the deep bed; a `halo` below 3 x `side_tree_pull_mm` + 0.067 mm, or below 3 x either `_lumen_along`.
- *Looked at and left*: `EyePlan.x`, `.y` have the places before the corners, and the documents say so (every field of an eye has one plan; the feet are known to a box alone). The nerve fibre bed is given the places before
  the waviness and the corners, as ever, and moves with the rest. `drawn.x`, what the removal left standing and bare terminals have places of before the courses (diagnostics; the format says nothing of them).
  Depths: every node keeps its own; the layer borders at the old and the new place differ by under 1 um where I looked.
## 3. Tests
- NEW `tests/test_retina_capillaries_corners.py`, 23 tests on vessels drawn by hand: how far a foot and the places about it move and by which angle the vessel turns away, thin branches, arms of a fork, 9 um, two branches
  at a node, crossings, neighbours (a grid keeps a quarter of every distance, the determinant stays above 0), the order of the feet, 0.
- `tests/test_retina_lines.py`: the way through a junction, crosses, two strands alike, places, a chain by the formula, rings, ties, lumens of the planted tissue, 0 and 1, two boxes. `tests/test_retina_capillaries_side_trees.py`: the
  feet of a field, the places of its description, the zone, a capillary straight down (nine directions), five rules switched off without an old copy, the doors and the halo. Its numbers come from the defaults, none hangs on their size.
- Each of 55 rules and parts of rules was taken out of a copy, one at a time, and a test failed each time (`work/mutants.py`, `work/mutants_of_the_field.py`, `work/out/mutants*.txt`). Three were not held at the first go, by a choice of tests that
  left out the one that holds them (two), and by a rule that nothing needed (a line did not go on in its own strand; it is gone).
## 4. The two tests that were left failing
- *The label of the zone*: the code was wrong. A piece of a capillary that runs straight down has no direction in the plane, so the faces about its two ends were read wrongly and the label left out a strand inside it (1,591 um2 in the
  small field). Its ends are one place now. The small field has 1 um2 besides, 0.0 um from the line. The test holds on the small field and on five other fields of the eyes 2001, 2003 and 6001.
- *The blood*: the test asked for what no rule promises. One node passes 5.2e-11 mm3/s at 85 mmHg and is out by 1.03e-7 of it, 0.6 of the last digit of its pressures times its conductances. The test now allows the larger of 1e-7
  and 16 such digits, and holds more than before: the pressure between two rows of a kept vessel. It holds on the small field and on three of 1.5 mm of the eyes 2001, 2003 and 6001 (`work/on_other_fields.py`).
## 5. The noise that grows in the inner zone too
- WT holds it with 0 and with a number: `presets.py`, `test_octa_presets.py`, `docs/model.md` 13.3 and 13.5, `CHANGELOG.rst`, `README.rst` (35 numbers set anew). `work/set_anew.py` knows it (a copy of `larger/work/e/set_anew.py`,
  which works as it is too, since the row stands in the tables): `set_anew.py numbers.json --write`.
- Tried on a copy with 0.045 and 0.0195 (`work/noise.json`): all 15 test files of `octa/`, 1,938 tests, 16:09 to 17:26 (`work/out/noise_tests.txt`): one failed, and with 0 it would have failed as well: a test counts the start values of the
  search that a README names (28; 29 with the new entry). Mended in `test_octa_dataset.py`; its 35 tests of the READMEs, the presets and the side trees pass in WT.
## 6. Documents
- `docs/model.md`: 12.4 (places in a description), 12.5 (three rows, counts), 12.6, 12.11 (order, reach, tests), 12.12, 12.15 (corners; whole lines and ties; description; refusals; what the numbers rest on; reach; tests), 13.3, 13.5, 13.12.
  First entry of `CHANGELOG.rst`, `README.rst`. `CLAUDE.md`: three clauses that were no longer true and the counts of tests, none of its rules; 34,986 bytes. `docs/validation.md`: two counts of the suite, nothing in 7.9.
- *For you*: 12.15, "The pictures of that section were made while a few rules were others", lists the corners and the lumens too. That is right for the 7.9 that stands; with new pictures the list is to be cut.
- *Left as it is*: the README of a data set (`octa/dataset.py`) says that `meander` tells how far vessels are moved at the most. The corners move them up to 43 um more, and the README does not name them. `octa/` was to be
  changed for point 6 alone.
## 7. The commands for the end
`larger/work/run.sh wt SCRIPT` with `d/set_numbers.py`, `d/measure_pins.py`, `d/numbers_of_documents.py`, `d/counts_of_tests.py` know the six names as they are (`set_numbers.py --check`: 241 names, each in every place;
`numbers_of_documents.py --places`: every sentence found). Order: `set_numbers.py --file numbers.json --write`, black, `set_numbers.py --check`; `set_anew.py`; `measure_pins.py field --write` (the pins of forest, lines and crowns have
numbers of their own and stand); `numbers_of_documents.py --write`; `counts_of_tests.py --write`. The table, the costs and the rows of 12.15 are of before these two rules until then.
## 8. What was run (clock of the machine, UTC; `work/out/`)
- 17:05 to 17:10, documents, packaging, bed_params, bed_modules, corners, lines, interchange, octa_presets: 1,101 passed, 1 failed (the list of the files whose tests the documents count; mended, `test_documents.py` again 17:37: 14 passed).
- 17:26 to 17:36, capillaries, capillaries_flow, capillaries_side_trees: 239 passed, 1 failed: `test_the_small_field_with_side_trees_is_the_field_that_is_pinned`, the pin that waits for your numbers.
- 17:39 to 17:45, vasculature_component, vnv_octa_measures: 276 passed. 17:54 to 17:57, octa_presets_noncommercial, octa_package: 122 passed. 17:37 to 17:39, 35 tests of octa_dataset: passed.
- 17:50 to 17:54, reference_prototype, shipped_specifications: 115 passed, 1 failed: the pinned parameters stood in another order than those of the package. Mended, passes (18:02; no value is another).
- `test_vnv_capillary_report.py` I stopped after four tests for the time (it builds fields without side trees; none of its code changed).
- Two halos (1.5 and 2.0 mm) on three fields more, 2 mm on the nerve head and 1.5 mm at (-2.4, 1.7) of eye 2003 and 1 mm at (-9.4, 0) of eye 12: no piece differs of 67,566, 59,242 and 21,428 (`two_halos.txt`).
- 18:04 to 18:06, once more after the last change of a text: documents, packaging, bed_modules, bed_params, corners: 228 passed. black, isort, `git diff --check`: clean. The whole suite I did not run.
## 9. Not done, not sure
- *The twelve fields and six overlaps* of 12.15 were not all built again with the two rules: the text says so. `larger/work/d/box_of_fields.sh OUT` (half an hour) says it anew; then take out the sentence "Those builds were made before ...".
- *How far a strand reads* has no bound by construction: it shares with strands that begin within 3 x `line_lumen_along`, and a strand is as long as it is (in the small field the longest has 0.49 mm, and what a strand reads lies 0.61 mm away at the most).
- *A corner is as large on a fine vessel as on a wide one*, and a branch of 0.6 of the lumen draws as far as one of 0.9. The published angles are medians; how they go with the lumen I did not look at.
- *Two hours became three*, for the loaded machine and one lock. What I kept in /dev/shm/pull_g is removed: `corners.py`, `junctions.py`, `feet.py` and the mutants of the field make or need copies there. No safeguard refused anything.
