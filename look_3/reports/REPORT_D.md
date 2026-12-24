# The two deeper beds in lines: report of the hand that made them part of the package

24 December 2026, 04:04 to 10:36 UTC.

## 1. Read first

1. **No crown had a trunk in the code as I found it** (F1). `crown_trunk` and `crown_trunk_lumen` did nothing, and `crown_trunks` took one arm from
   the share of the crowns that it names. A search over the numbers on that code cannot see these three. Now 6 crowns of 10 have a trunk, and
   the venules of the deep bed are 1.5 times as long. `crown_trunks` 0 gives crowns without a trunk as they all were, with that one arm more.
2. **Half of the pathways had no vessel in the deeper beds** (F2). Every hub, every venous place and nearly every landing has one now. So the
   arterioles between beds are twice as long as they were (0.47 -> 0.99 mm per mm2, eye 12).
3. **`middle_line_dive_every` is new, 0** (F12): without it the net of the intermediate bed hung on the box. A search that sets `line_dive_every`
   sets it for the superficial bed alone.
4. **To decide by you: the intermediate bed begins on the sheet of the superficial bed.** With the layers of side trees (`rise_icp` third number 32,
   `icp_blend` (32, 30), `sheet_level` 1) it lies 2 um from the superficial sheet where it begins and leaves it over the next 0.04 to 0.05 mm. In that ring
   the lines of the two beds run through each other: 56 places in eye 12 and 29 in eye 2001 (3 mm at the fovea; 12 and 4 in a field without side trees).
   `icp_blend` (0, 30) in `layers.SIDE_TREE_LAYERS` gives 0 and 0 places, and so does (2, 30), the default of the layer model, but a test asks that each of the five is another than its default; the bed then begins at its own depth, 32 to 35 um below, the field is whole, and the
   other counts of vessels through each other stay (`work_d/reader/off_the_sheet.py`). It also takes these lines out of the superficial slab at the rim of the
   zone, which readers named as too bright. It is a number of look, so I have not changed it. If you do: `set_numbers.py icp_blend=0,30 --write` sets it in
   its three places; then the sentence of 12.15 under the table of rows ("Nearly all places of H7 ...") goes, and in 12.2 "The first number of `icp_blend` is
   the third of `rise_icp`" is of the defaults alone.
5. **The two deeper beds hold more than the layer model asks of them.** In the ring of 0.7 to 1.4 mm about the fovea, mm per mm2, asked and held: superficial 24.6 and 22.6 (eye 12; with the side trees), intermediate 19.4 and 30.1, deep 18.9 and 27.6
   (with 4.9 of crowns); eye 2001: 23.8 and 22.2, 23.0 and 33.4, 20.7 and 27.9. Without side trees the same beds hold 25 and 23 in eye 12. So the intermediate bed is half as long again as it is asked, by `middle_line_amount` 1.16, which is the value of the superficial
   bed. If the two are to hold what the layer model says, `middle_line_amount` has to be about 1.7 and `deep_line_amount` about 1.9 (by proportion, not built). 12.15 has asked and held for eye 12, filled by the script. (`work_d/reader/asked_and_built.py`)
6. **A bound on two numbers.** 3 x `crown_longest` + `crown_clear` + 0.014 mm is not above `halo`: now 1.481 of 1.5 mm, so `crown_longest` is at most 0.486
   with this halo. And with `deep_line_sight` above about 0.95 two halos can differ where venules are sparse (reckoned, not built).

## 2. What was done

- a. *The code.* `crowns.py` written anew behind one function, `grow(names, x, y, allowed, lumen, rule) -> Crowns`; `lines.py`, `places.py`, `fields.py`, `wiring.py`,
  `capillaries.py`, `bed_params.py` mended and described. 15 faults (section 3).
- b. *The same tissue from every box*: section 4.
- c. *A whole network*: section 4.
- d. *Who reads the deeper beds*: section 5.
- e. *Tests*: `tests/test_retina_crowns.py` is new (63 tests); section 6.
- f. *Documents*: `docs/model.md` (1, 6, 7, 8, 9, 10, 11, 12, 12.1, 12.2, 12.4, 12.5 with its table, 12.6, 12.7, 12.8, 12.9, 12.11, 12.12, the head of 13; 12.15 written anew, with
  parameters by their names and not by their values), `docs/validation.md` (0, 3.9, 7.9), `retina/__init__.py`, `README.rst`, `CHANGELOG.rst`, `CLAUDE.md` (34,918 bytes of 35,000).
- g. *Time and memory*: section 7.

## 3. Faults found and mended

Of the pattern (another network comes out; counts of eye 12, 3 mm at the fovea, built box, as found -> now):

- F1 No crown had a trunk: `crowns._Crown.plan` laid it with `free=0.0`, and its first node lies 0.010 mm from the foot, less than `clear`, so it ended at once (400 crowns that stand
  alone: 228 ask for a trunk, 0 get one; `work_d/trunks_as_found.py`). It has the free stretch of every branch now. Nodes of the crowns 13,708 -> 20,794; venules of the deep bed 3.14 -> 4.84 mm
  per mm2 in the ring 0.7 to 1.4 mm. Pictures: `work_d/pictures/found_deep_12.png`, `now_deep_12.png`, `now_deep_12_no_trunks.png` (`crown_trunks` 0).
- F2 A place of a pathway that no line happened to meet within some 9 um got no vessel. Such a place is a bank with `tip` and without a direction now, from which a capillary goes to the nearest line
  on any side within `deep_line_tip_mm`. Hubs without a vessel 107 of 206 -> 0, venous places 70 of 120 -> 0, landings 143 of 259 -> 3 of 258.
- F3 The intermediate bed left its layer: with `middle_level_um` it rose above the superficial sheet at 48 % of its nodes within 0.5 mm of the fovea and lay outside the thickness of the layer model at 14
  to 19 % of its nodes beyond 2 mm. It keeps to that thickness less `icp_keep_um` now and goes neither up nor down on the foveal slope (`BedFields.intermediate_depth_in_lines`): 0 % outside beyond 0.6 mm.
- F4 A crown could reach farther than `crown_longest` from its foot (0.510 mm; 3 nodes), so the reach that the module gave was not one. A branch ends there now.
- F5 Nothing kept a crown off the nerve head, and in a box away from the fovea nothing kept it anywhere. Crowns stand where a line of the deep bed may stand.
- F6 A foot, or a landing, could lie inside the inner edge of the lines, where no line comes: a bare foot with one capillary. Both lie where a line may stand now. And a venule in a deep bed in lines
  no longer asks where its beginning lies, which no vessel has any more.
- F7 Branches of one crown could cross within `crown_free` of their beginning (13 crossings in 1,200 crowns that were grown alone). None does now.
- F8 `crown_second` counted for the first fork beyond a fork and not for the next (rare). It counts for both and is named `crown_fork_again`.
- F12 Whether a node inside a line left the intermediate bed for the deep one hung on the box: eye 12, 1 mm at (-9.4, 0), halo 1.5 and 2.0 mm: 2,253 and 2,391 of 21,422 pieces differed. Lines that stand on arteries
  alone, or on veins alone, leave the plane once in `line_dive_every` mm; the intermediate bed is one net through the whole box, and at the temporal edge it stood on neither kind with one halo and on one kind
  with the other. `middle_line_dive_every` 0; at the fovea the rule had moved 8 nodes in 1,400 mm of lines.
- F13 The nearest node of the bed above, for a bridge between beds and for an end that rises, was whichever of two equally near ones the search tree gave, which follows from all that the box holds. The nodes of
  lines lie on a lattice, so there are such pairs (one bridge each in two of twelve fields). Now the one of the smaller x, then y (`capillaries._nearest`).

Of what is refused and said:

- F9 A wrong `middle_line_*` was refused by the name `deep_line_*`, and only when the bed was laid; `crown_venule`, `middle_level_*`, `deep_edge_*`, `deep_patch_*` were not looked at at all; `crown_arms` could be 7.5 or a
  million; a halo too small for the crowns was taken. All are refused by name before an eye is read.
- F10 `crowns.Rule` had other defaults than the parameters (`arms` 6 to 11 beside 6 to 10).
- F11 The pieces of a crown belonged to no pathway. They have that of their collecting venule.
- F14 `crown_free` so short that a branch is still too near to the place that it leaves gave bare feet without a word (the trap of F1): refused. `crown_fork` (1.0, 1.0) ended in an IndexError: it is a fork at the last
  node now.
- F15 `vnv_capillary_report --networks DIRECTORY` took a network with side trees, although the report says that none of its networks has them. It refuses one by its name before an eye is grown.
- `docs/validation.md`, 3.9, said that rows of two eyes with side trees stand in `docs/model.md`, 12.15, where they did not. They stand there now.

Of time: the ways that are laid one after the other were each held against all before them, 10 s in each of the two deeper beds; now against those near. The inner edge was computed for every step of every branch of a
crown (6 s); now once about every foot. The 3 mm field of eye 12: 147 s -> 71 to 89 s beside the same other jobs.

## 4. The box, and whether a network is whole

All built with the last state of the code (`work_d/box_of_fields.sh`, `out/box_of_fields.txt`, 08:49 to 09:41 UTC).

- *Two halos (1.5 and 2.0 mm), twelve fields of 1 to 2 mm*: eye 12 at (0.61, -0.41), (0, 0), (4.5, 0.4) on the nerve head, (-9.4, 0), (0, 7.2) and (-6.5, 5) at the edges of the fine mesh; eye 2003 at (-2.4, 1.7), (0, 0), (4.6, 0.4) on the nerve head, (-9.3, 0.5), (0, -7.2) and (8.8, -3).
  Every one saves the same pieces with both, 21,422 to 67,069 of them. The first runs had found F12 and F13.
- *Fields that overlap*, six pairs, the same pieces where both are: eye 12, 3 mm at the fovea and the small field (47,219); eye 2003, 2 mm at (4.6, 0.4) and 3 mm at (4.3, 0.6) (67,069) and 1.5 mm at the fovea and 2 mm at (0.9, -0.5) (36,380);
  eye 12, two at the temporal edge (15,815); eye 2001, 3 and 6 mm (151,271); eye 2005, 0.5 and 1.5 mm (15,111).
- *Another process*: the small field is the same bytes (a test).
- *Which feet a box knows.* A crown that is wrong because a foot is missing lies within about `crown_longest` + `crown_clear` of the edge of the built box. Seen: the nodes of crowns that differ between two halos lie at least 1.10 mm outside what is
  saved, and the nearest foot of a crown that comes into what is saved at most 0.70 mm from it (`reader/crowns_two_halos.py`). Last digits: 24 trials in which a fifth of all hashes, sines and square roots moved by a digit left every node of the crowns (`out/digits_of_crowns.txt`).
- *What is not bound by construction*, as before this work: lines of the superficial bed that hang together and stand on one kind leave the plane by what the whole part stands on. At the fovea of eye 12 there were 1,650 such parts, the
  largest 0.56 by 1.92 mm, which is wider than the halo. No field that was built showed it. It is said in 12.15.
- *Nerve head* (eye 2003, 3 mm at (4.3, 0.6)): the beds 1 to 3 have nothing within 0.98 disc radii of the centre, crowns and deep lines nothing within 1.028.
- *A whole network*: every field that was built is taken by `interchange.validate`, and in none a vessel but a drawn one ends blind in the field proper or lies on no way (`capillary_anatomy.without_a_way`), and the removal left nothing standing.
- *Crossings*, eye 12, 3 mm at the fovea, at one depth and without a node in common: within the deep bed 4, within the intermediate bed 1, within the superficial bed 12, all three together 17 (5 without side trees); eye 2001: 3, 3 and 4 (4). In the plan
  of the deep bed, before the vessels get their smooth courses, a line crosses a crown or another line at one place. Superficial with intermediate: section 1, point 4. Vessels between beds through lines of the beds 2 and 3: 43 and 28 (30 and 19 without
  side trees), 61 and 25 in eye 2001 (40 and 19): there are twice as many arterioles between beds since F2.
- *Blood*: solved on the small field (a test holds that nothing but the flow is another, and that every part with a vein is solved); numbers in section 7.

## 5. Who reads the deeper beds

- `vnv/capillary_anatomy.py`: reads a collecting venule by lumen and label, and beside it by its role. With side trees no piece has role 6, so `by_role` is 0; by lumen the venule that goes up from a foot is found where it has 10 um, which
  `crown_venule` 1.6 just gives (1.6 x 6.5 = 10.4 um in the median eye, and less than 10 in an eye with a lumen under 6.25 um). The docstrings say it, and a test holds it on the small field. No measure ends in an error on such a field.
  E4 reads 1.7 and 1.9 per mm2 where 3 to 5 are tolerated: the plan has fewer pathways there (E6), as it had before.
- `vnv/capillary_report.py`: builds without side trees; refuses a network that has them (F15).
- `components/vasculature.py`, `model_spec.yaml`: read; nothing that must change; what they say of side trees is still true. A specification with side trees and a `halo` below 1.481 mm is refused now where the field is built, with the entry; a test of the component had one. So two tests of
  `tests/test_vasculature_component.py` are changed: the count of parameters (389), and `crown_longest` 0.18 beside the halo of 0.6 mm.
- `octa/` and its tests (not changed; for whoever changes them). `tests/test_octa_dataset.py`: 250 passed, **3 fail until they are told of the vessels as they are now**:
  1. `test_importing_the_module_of_the_data_sets_loads_no_module_of_the_beds`: `MODULES_OF_THE_BEDS` (:1270) needs `"crowns"` behind `"side_trees"`, :1300 `== 13` becomes 14, and its docstring says thirteen twice.
  2. `test_a_run_that_grows_its_eyes_with_side_trees_writes_a_data_set_that_says_so`: :6531 `len(numbers) == 158` finds 160 (`side_tree_away`, `side_tree_away_mm`). `octa/dataset.py`:453 `_NUMBERS_OF_SIDE_TREES = ("side_tree_", "line_")` should have
     `"middle_", "deep_line_", "deep_edge_", "deep_patch_", "crown_"` too, and then it finds 222: without them a run whose params set such a number is not told so in its README.
  3. `test_a_run_grows_an_eye_with_side_trees_and_says_what_its_network_holds`: :7037 `0.02 < winds_mm < 0.06` finds 0.27, because the vessels are turned as well. `octa/dataset.py`:488 (and `tests/test_octa_dataset.py`:6158) says "has them wind by up to 0.06 mm about their
     course in the eye"; `drawn.meander.farthest_mm` of the description has the number of the eye (0.27 to 0.28 mm in eleven).
  What is untrue there without a test that fails:
  - `octa/dataset.py`:628 `_SIDE_TREES_ARE` "with the capillaries of the superficial bed laid in lines between them": all three beds are laid in lines.
  - :5844 to :5863, what a piece of a side tree is to a label: a piece of a crown is a venule of the deep bed (role 3, kind 2). So `lumen_vein`, `calibre`, the centre lines and the policies that take veins hold the crowns in the deep slab, and the README does not say it.
  - :262 to :265, :2643, :4611 to :4613, what the door refuses: also numbers of the crowns and of the deeper beds, and a halo below what a crown reads.
  - `presets.py`:1970 to :2017 and the docstrings with numbers of "eyes with side trees": measured while the deeper beds were grown.
  The memory of the scene at the largest pattern stands: 411,575 pieces reach its grid (349,555 before) and its process took 1,840 MB of the 2,048 that the test allows (1,832 before).

## 6. Tests

What was run on the last state of the code (one process at a time, beside other jobs; every file of the retina, of the components, of the validation without the OCTA measures, and the tests of the OCTA data sets):

| Tests | Result |
|---|---|
| `test_retina_beds, _engine, _capillaries, _capillaries_rules, _capillaries_flow, _interchange, _nerve_fibre, _dataset, _network, _hemo, _doors`, `test_reference_prototype` (1,356) | 1,355 passed; 1 failed for a list without `crowns` (mended, passes): the pins and the reference of the grown beds stand |
| `test_vnv_*` without the two files of the OCTA measures (449) | 449 passed |
| `test_octa_dataset` (253) | 250 passed, 3 failed (section 5: not mine to change) |
| `test_retina_capillaries_side_trees, _side_trees, _crowns, _lines` (571, with the pin of the small field, another process, another halo and an overlap) | 571 passed (14 min) |
| `test_packaging, _shipped_specifications, _vasculature_component, _vessel_visualizer, _documents, _retina_bed_modules, _bed_params, _capillaries, _places, _fields, _drawn_table, _wiring, _tissue, _layers` (1,117) | 1,115 passed; 2 failed in `test_vasculature_component` (a count of 325 parameters, and a halo of 0.6 mm that the crowns do not allow), mended; that file again: 178 passed |
| `test_documents`, `test_packaging`, `test_octa_package`, on the documents as they are now (128) | 128 passed |

Not run: the other files of the instrument (`tests/test_octa_*.py` but `test_octa_dataset.py` and `test_octa_package.py`, and the two of its measures); no source of `octa/` is changed, and none of them builds a field with side trees.

- New: `tests/test_retina_crowns.py` (63), numbers of its own, pin `THE_CROWNS_OF_THE_TESTS`. What is new in the files that were there: lines 201 -> 205, places 94 -> 98, fields 86 -> 87, drawn_table 141 -> 147, capillaries_side_trees 42 -> 76, bed_params and bed_modules,
  vnv_capillary_report 25 -> 26. In all 5,431 -> 5,556, set in the five documents.
- *Every new rule taken out of a copy, one at a time* (`work_d/mutants.py`, `out/mutants_1.txt`): 42 mutants, each fails a test.
- *No test but the pin of the small field holds a number of look.* Rehearsed on a copy with other values of 45 numbers of the trees, the lines, the deeper beds, the crowns and the layers (`work_d/rehearsal.sh`, `out/rehearsal_2.txt`): 814 passed; failed were the pin, three tests of the
  counts of tests (set since) and one that asked for at most three ties (mended, and passes: `out/rehearsal_ring.txt`). An earlier rehearsal had found a second one, the share of the ring that has capillaries.
- *The tolerances of the pin of the small field*, for a machine that computes otherwise: ten trials with other last digits (`checks/last_digits.py`, `out/last_digits.txt`). In nine the trees, the crowns and the lines are the same piece for piece; at most 20 nodes, 10 pieces of a role,
  0.32 mm of a bed move, a tenth to a third of what is tolerated.

## 7. Time and memory

Processes of their own, eye 12, with the growth state and the node table given; four cores that other jobs shared (a load of 4 to 7). Before this work, by the brief: 113 s and 660 MB.

| | with side trees | without |
|---|---|---|
| 3 mm at the fovea, with the plan | 95 s, 0.63 GB | 10 s, 0.42 GB |
| a second field of 3 mm on the same plan | 80 s | |
| 6 mm at the fovea, with the plan | 157 s, 1.00 GB | |

Step by step at a load of 1 (90 s in all, `out/steps_of_a_field.txt`): plan 5.6 s, trees of the eye 19.6, superficial bed 21.4, intermediate 18.2, deep with its crowns 22.7, all the rest 2.6. Memory: 606 MB stand after the trees of the eye, the beds add 30. The code as I found it took 147 s
for the same field beside other jobs. `octa_dataset OUT --eyes 12`: 125 s, 95 of them for eye and network, 0.74 GB, 18.7 MB.

## 8. Names of new or changed parameters

New: `middle_line_dive_every` (0). Renamed: `crown_second` -> `crown_fork_again` (0.6; `second` -> `fork_again` of `crowns.Rule`), so a file of a search that names `crown_second` has to be read with the other name.
No value of the 388 that I found is another, and the five numbers of the layers are as they were.
All 64 beyond the 325 of the commit: `side_tree_away`, `side_tree_away_mm`; `middle_line_amount`, `middle_line_edge_level`, `middle_line_lean`, `middle_line_dive_every`, `middle_level_um`, `middle_level_lengths`; 28 `deep_line_*`; `deep_edge_farther`, `deep_edge_rough`, `deep_edge_lengths`;
`deep_patch_sd`, `deep_patch_lengths`; 23 `crown_*`. 389 parameters, 504 numbers; 633 in a specification. Two streams: `crown` 52055, `crown_way` 52056.

## 9. The commands for the end

In `work_d/`, each under a lock so that one runs at a time; `W` is that folder:

1. `W/run.sh wt W/set_numbers.py NAME=VALUE ... --write` (or `--file numbers.json`): a number in all its places (parameters, rule, layers, tables of tests, 12.5 and 12.2 of the document). `--check` finds all 227 names. It asks `check_parameters` before it writes and lists every line that names a number.
   Then `/opt/vev/bin/black src tests`.
2. **Pins**: `W/run.sh wt W/measure_pins.py field --write` after numbers were set; `measure_pins.py forest lines crowns field --write` after a rule was changed.
3. **Numbers of the documents**: `W/run.sh wt W/numbers_of_documents.py --write` (25 to 30 minutes; every step is kept in /dev/shm/deep_numbers with the digest of the code). Without `--write` it prints every place with what stands there and what is measured.
4. `W/run.sh wt W/counts_of_tests.py --write`: the counts of tests in the five documents.
5. `W/box_of_fields.sh OUT`: the twelve fields with two halos and the six overlaps (half an hour), if the claim of 12.15 is to be of the final numbers.

## 10. Every place where a number of a built field stands

Filled by `numbers_of_documents.py` (it finds each sentence by its words and changes the numbers alone; `--places` prints them with their lines), 193 numbers:

| Place | Of what |
|---|---|
| `docs/model.md`, 8 (line 1087) | nodes, pieces and MB of the fields of 3 and 6 mm of eye 12, with side trees and without |
| 11 (1515, 1516) | seconds, GB and load of the first field, of a second one, of 6 mm |
| 12.6 (2619, 2630) | rows of the drawn vessels of eye 12; how far vessels are moved and what crosses in eleven eyes |
| 12.11 (3367) | seconds and GB of the processes |
| 12.12 (3466) | the blood of the small field |
| 12.15 (3901 to 3910, 3913, 3918, 3929 to 3945) | ten fields with the length of their beds; the forest of eye 12; asked and held; 17 rows of section 3.9 on two eyes |
| `README.rst` (448) | `octa_dataset scans --eyes 12`: seconds, GB, MB |

Written by hand, to be looked at if the numbers move much:

- "110,000 to 160,000 pieces" and "one to two minutes" in `docs/model.md`, 1 (98, 99); "one to two minutes" in `README.rst` (121, 260) and `CLAUDE.md` (51).
- 12.15: "twelve fields ... six pairs" (what `box_of_fields.sh` builds), "a ring of some 0.04 mm" and "2 um from it" (3947 on), "at its border", "nearly all of capillaries that stand on a vessel there" (0.36 of 0.40 mm and 0.23 of 0.25 mm, `reader/beside_arteries.py`).
- 12.11: "twelve of them, of two eyes" (3230). 12.2: "in three eyes the intermediate bed 0.10 to 0.12 mm and the deep bed 0.02 to 0.03 mm farther out" follows from the five numbers of the layers and was there before.
- The docstring of the pin in `tests/test_retina_capillaries_side_trees.py`: what ten trials gave on the field as it was that day (44,834 nodes).

Not measured again, of fields whose two deeper beds were grown (12.15 and the head of section 13 say so): `docs/model.md`, 13 (the fade in the deeper beds of four eyes; black pixels; gaps; 13.8 the scene at the largest pattern, 349,555 pieces and 1,832 MB, now 411,575 and 1,840 MB, one run;
13.10 the drift and the events; 13.11 `octa_dataset OUT --eyes 12` with 97 s, 685 MB and 16.7 MB, now 125 s, 0.74 GB and 18.7 MB, and the scene of the nerve head), `docs/validation.md`, 7.1, 7.5, 7.6 and 7.9.

## 11. Not done, and not sure

- *Not changed on purpose*: every value of look; `icp_blend` (section 1, point 4); the length of the two deeper beds (point 5); `octa/` and its tests (section 5: three tests of `tests/test_octa_dataset.py` fail until they are told).
- *Not measured again*: what section 13 of `docs/model.md` and section 7 of `docs/validation.md` give of scenes, scans, labels and pictures of fields with side trees (section 10).
- *Not looked at*: pictures of the deep slab made with these beds. The documents claim no likeness.
- *Not known*: how another machine builds such a field; how the crowns stand beside a stained retina; whether one-sided parts of the superficial lines that are longer than the halo ever show (no field that was built did).
- *Crowns that are squeezed*: feet can lie as near as 28.5 um to each other, and such crowns are small; one foot of 91 in eye 12 has no branch. The feet are the terminals of the plan, which nothing keeps apart.
- *Wide arms*: a strong crown has arms and a trunk of up to about 2 capillary lumens, wider than the venule that goes up from its foot (`crown_venule` 1.6). No rule holds the one to the other.
- *The crowns have no arteries that answer them*, and their length is not taken off what the deep bed is asked.
- The deep bed is given less blood than a grown one: in the solve of the small field 0.0032 against 0.0090 mm3 a second, because the side trees feed the superficial bed all over. The flow is a diagnostic of the build (12.12).

## 12. What a safeguard refused, and what I did outside the letter of the brief

- No built-in safeguard refused anything.
- Before I had read the brief I ran `ls` and read-only git commands in `/home/user/vivarium_eye_vessels`, and I once listed the names (not the contents) in the two folders above TOOLS.
- Until 05:12 UTC short test runs of mine sometimes ran beside a batch of mine in the background; since then a lock lets one process of mine run at a time.
- The tests read what the data directory holds, as they are written to (the reference of the grown beds); I opened nothing there myself.
- `crowns_from_fewer_feet.py` in the folder of this report calls the functions that `crowns.py` had before; it does not run on the code as it is now, and I have not changed it.
- `/dev/shm/deep_d` and `/dev/shm/deep_numbers` are removed; the scripts make them again when they are run (`numbers_of_documents.py` then grows its eleven eyes anew, 8 s each, and measures everything). What each step gave is in `out/numbers/*.json`,
  and `out/numbers_now.txt` has every place with its numbers: at 10:36 UTC none of the documents' was another than what is measured on the code as it is.
- The source as I found it is `older/src_as_found.tar.gz`; `run.sh first` wants it unpacked in `/dev/shm/deep_d/first`.
