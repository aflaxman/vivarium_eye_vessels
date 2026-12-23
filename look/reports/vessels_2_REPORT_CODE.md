# Report: side trees, second hand-over (the code)

Begun Wed Dec 23 14:46 UTC 2026. Everything that this report names without a path lies in `HOME/work`; paths under `retina/`, `octa/`, `vnv/`,
`components/` are those of `WT/src/vivarium_eye_vessels`. What stood in `WT` when this began is kept in `work/before/`.

## Steps

- 14:46 read: BRIEF_CODE.md, the first hand-over (BRIEF.md, REPORT.md, work/around/NOTES.md), `trial/`. 14:51 `compare.py` on what stood there, with the settings of the first
  hand-over: its three networks equal (`compare_before.txt`).
- 15:18 the rules of the trees, of the lines, of the drawn vessels and of the ring are in the package under their new names. `compare.py` with the numbers of
  `trial/settings.json`: every column of the three networks equal (`compare_settings.txt`).
- 15:21 the numbers of the settings are the defaults, and the layers of side trees are taken by themselves. `compare.py --defaults` (`side_trees` 1 and
  nothing else said) builds the three networks byte for byte as well (`compare_defaults.txt`).
- 15:37 the checks of the brief are run (below). Component, data set and docstrings are changed.
- 15:46 the three test files without side trees pass. 15:51 to 16:17 the other test files: which fail, and why (below).
- 15:55 `side_tree_zone_um_per_mm` is renamed `side_tree_zone_rise_um`: the module of the parameters promises that a name ends in `_um` exactly where the number is in
  micrometres, and a test holds that.
- 15:58 a meander of 0 um asks no node table for its nerve head (so the steps of the rule can be tried on a table that is drawn by hand).
- 16:17 the numbers of a bed in lines are held as numbers of Python inside `lay`. 16:19 to 17:05 the last runs, on modules that did not change after 16:18.

## What was done, file by file

**`retina/bed_params.py`** 326 parameters (310 before). 18 came, 2 went, 49 defaults moved (the lists at the end of this report).

**`retina/side_trees.py`** `Rule` has 78 numbers (72 before).
- `curve_long`, `curve_short`: a branch turns in a step by no more than the step over a radius that lies between the two by its planned length (`_most_bend`); the turns that it tries aside
  are scaled by at most 3.3 times that. It holds for the power law, for the filling, and on the way to the avascular zone, there with half of `curve_long` until 0.05 mm from the outline.
- `fill_reach`: a share of the branches of the filling, by a hash of the name (`_REACHES` = 31 in the stream of the way), does not keep from vessels of the other kind but for 10 um
  from their walls, and may become 1.6 times as long as planned.
- `fill_fan`: at its end every branch of the filling and of the covering parts into two (`_part_at_their_ends`), which are planned 0.6 to 1.4 of `fill_fan` long and wait with the branches of the
  power law. Record: `arms_of_the_filling`.
- `thin`: no vessel thins faster towards its end, a drawn vessel and the tree that goes on from it taken as one. `Forest.thinned` has the radius of every drawn node, in the order of the
  call; the record counts them (`drawn_nodes_thinner`). `grow` returns it always; with `thin` 0 it is what was handed over.
- `rim_slope`: no piece is wider than `rim_lumen` and so much a mm from the outline.
- Doors: `curve_long` is 0 or not below `step` and not below `curve_short`; `fill_fan` is 0 or not below `shortest`; `fill_reach` is a share; the lengths have the bound of 1,000 steps.

**`retina/lines.py`** `Rule` has 63 numbers (60 before).
- The rows beside the inner edge are gone (`edge_rows`, `edge_rows_mm`, and what drew them). Of the trial's `edge_sides` stays what is left without rows: on the sides of the edge that the lines
  do not follow they lie closer there, by that share of 0.35 of their distance.
- `left_out_most`: no line that is longer is left out.
- `rung_aside`: a tie counts as longer where it is square to the line on which it begins, and again where it is to the line at which it ends, so it runs along the lines. The same number stands for
  an end that has to go on where no bed lies below (it was 0.6 for every end; an end above a bed below keeps 0.6).
- `Banks.tip` (truth values, none without it), `tip_mm`, `tip_aside`, `_from_the_tips`: from the end of a branch a capillary goes on to a node of a line, or to a bank of another kind, within
  `tip_mm` and within 60 degrees of the direction of the branch. An end on which a link ends, or on which a line stands ahead of it, has none. Counts: `from_ends_to_lines`,
  `from_ends_to_vessels`.

**`retina/wiring.py`**
- `Meander(key, um, lengths, fade, layers, disc, disc_radius)` with `moved(x, y)` and `change(x, y)`: the displacement of the drawn vessels, and how much it changes from place to place.
- `narrowed(parent, radius, kept, most)`: the kept rows below a bound of their place, and none wider than the row before it.
- `drawn_with_side_trees` has eight steps (six before): lumens, **places**, what is kept, ends that go, thinner to the ends, **thin at the avascular zone**, stems, the main stem at an end. It reads 14
  parameters of its own (nine before). Record: `meander` (`farthest_mm`, `greatest_change`) and `rows_thinner_towards_the_zone` came.
- `EyePlan.x`, `EyePlan.y` stand beside `EyePlan.radius`: the place and the radius of every row of the node table as a network draws it, closed to writing. The contract of a drawn table holds places
  against them. The node table that was handed over is not changed.
- `layer_overrides(layer_params, params)` and `eye_layers(state, layer_params=None, params=None)` live here (the plan needs them; `capillaries` gives `eye_layers` on under its old name).

**`retina/layers.py`** `SIDE_TREE_LAYERS` lives here (the same five entries); `capillaries` gives it on.

**`retina/capillaries.py`** `side_tree_ring_farther` and `side_tree_ring_broken` with their doors (0 to 0.5 mm; a share); the drawn vessels of a box take the radii of `Forest.thinned`
(`_with_thin_ends`, found by place and kind); the ends of branches are handed to the bed in lines; the ring has gaps (`_in_a_gap`: stream `ring`, key (stretch, 9)); the blood runs through
the places and the thinned radii (`_as_drawn`). Description: `side_trees.field.ring_pieces_left_out` came.

**`components/vasculature.py`** An entry of the section `layers` that stands at its default counts as not given; with `side_trees` 1 the rest stands over `SIDE_TREE_LAYERS`. The docstring says that one of these
five cannot be set to the default of the layer model for fields with side trees.

**`octa/dataset.py`** hands `eye_layers` its section `layers` and the parameters of the beds; one sentence of the README of a data set with side trees says what the defaults of the layer model are there.

**Docstrings and comments only**: `retina/interchange.py`, `retina/__init__.py`, `retina/tissue.py`, `vnv/capillary_anatomy.py` (`segments_kept`).

- `_checked_rule`: the numbers of a rule are held as numbers of Python inside `lay`, as `side_trees` does it. A rule of 32-bit numbers of numpy laid another bed than the same numbers of Python; a test of the first hand-over asks for that
  and failed on the modules of before. Every number of the rule has a comment now, which another of its tests asks. Neither changes a network.

**Tests** (only what the brief allows): `tests/reference/params.json` 310 -> 326, the new ones at the value that switches them off where they have one, else at their default;
`tests/test_retina_lines.py` lost the two lines `edge_rows=1.28`, `edge_rows_mm=0.138` of its numbers, with which it could not be imported. All 5,115 tests are collected.

## What relies on a drawn vessel lying on the node table

| Place | What became of it |
|---|---|
| `wiring.drawn_with_side_trees`, `EyePlan`, `_contract` | hold places against the displaced rows; docstrings say so |
| names of terminals without a site (`EyePlan`: 1 um cell of the node of the segment) | the cell of the displaced place; docstring says so |
| `fields.drawn`, crossings, sleeves, depths | read the plan's table, so they are of the displaced vessels; nothing to change |
| `capillaries` (`_tree_pressure`, `_solved`) | get the node table as it is drawn (`_as_drawn`) |
| `interchange`: `tree_node`, `tree_segment`, kept segments, the outline | the text says now that `tree_node` names the row whose node it is, not a node at the same place, and what a kept segment of such a network is; no check compares places with a node table |
| `vnv/capillary_anatomy.segments_kept` (quantity G5) | compares a network with the node table: no question to a network with side trees. The docstring says so and names `EyePlan.x`, `y`, `radius` |
| `vnv/capillary_report.py` | builds without side trees |
| `octa/scene.py`, `octa/truth.py`, `vnv/octa_measures.py` | read numbers of rows and the network's own places. The crossings that a description lists are those of the network's own pieces: 16 listed in field and margin of eight fields, each at 0.000 um from one that is found among the pieces, and none found that is not listed (`crossings_listed.txt`) |
| `octa/dataset.py`, data dictionary | **still says the old thing, not touched (the brief leaves `octa/` alone but for the layers)**: `tree_node` "The row of the node table ..., at whose place this node stands"; `tree_segment` "on whose segment ... the piece lies"; `_DRAWN_BY_THE_RULE["stems with side trees"]` does not say that the vessels wind. Better: "The row of the node table ... whose node this is; in a network with side trees the drawn vessels wind beside the node table, and the node does not stand at the place of the row"; "... whose segment, from its parent to it, the piece is of"; and ", and which wind up to 0.06 mm beside it" |

The streams `warp_x` and `warp_y` are read by two things: the waviness of the tissue (`EyePlan.warp`, without a component) and the meander (component 7). Nothing else of `src/` reads them.

## Findings about the trial

1. **`curve_long` 0 did not switch the curves off to the last bit**: the heading went through a clip that rounds. In the package the clip is applied only where a curve is held, and with the new rules off
   a forest is what it was to the last bit. Changes no network.
2. **`rim_slope` held an end that goes on only where `thin` was above 0.** In the package it holds without `thin` too. Changes no network.
3. **`fill_reach` does little.** In eye 12 768 of 1,207 branches of the filling may come up to a wall; 6 % of them end within 0.02 mm of a drawn wall of the other kind (none of the others), and 21 % are longer than planned
   against 18 % (`reaching.txt`). Kept.
4. **A capillary from the end of a branch is laid without regard to what lies between.** In the small field of eye 12 125 of 923 cross another vessel of the superficial bed in the plane
   without a node in common (`of_the_tips.txt`). Kept, the docstring says it.
5. **Doubles.** 7 of these 923 join the node of a line to the bank on which that line stands already. A field lets the first of two pieces between the same nodes stand, so nothing is drawn twice. Not
   mended: a node with a foot and a capillary from a tip counts with the kind of the last bank only, and without the seven the lumen of 8 pieces of the small field is another.
6. **Where no line is laid in a box no end went on to a vessel** either. In the package an end goes on to a vessel also there. Changes no network.
7. **`rung_aside` is read in two places**: for ties, and for ends that have to go on where no bed lies below. With `rung_aside` 0.6 the second is what it was, with 0 the first is.
8. **The drawn vessels are straight between displaced nodes.** Where two nodes lie far apart the straight piece lies up to 16.0 um (on the fine mesh) and 21.7 um (in the eye) beside the image of its segment, so
   vessels that nearly touch in the node table can change sides (the crossings, below).
9. **The bound at the avascular zone acts on few rows**: on 0 to 151 kept rows of an eye (the most in eye 2005), after the thinning to the ends.
10. **Nodes of the ring in a gap stay banks**, on which a line can stand, and the outline stays closed. With `ring_broken` near 1 a field can hold no piece of the ring at all; then its description has no outline
    (`outline_mm` None), which the format allows.
11. An eye whose layer model has no contour of the zone in some direction gave a NaN radius there; the package takes 0, the fovea. No eye that was grown has that.
12. **The blood at a thinned end.** The trial never solved it. A kept segment carries the flow of its row of the node table, also where it is thinned for the tree that goes on from its end, and the pressure of a tree is that of its vessels as they are drawn. So the pressure of a
    kept vein rises steeply at such an end: up to 60.7 mmHg in the small field of eye 12 (3 of 141 rows above 30; 26.9 at the most with the lumens of the plan before the thinning), above the arteries there (57.5), and 2 of its 133 venous roots give blood
    (`pressures_of_the_trees.txt`). Left so: the pressures are those of the vessels that the network has, and the flow is a diagnostic of a build. Whoever wants others takes `plan.radius` in `capillaries._as_drawn`.

## The checks

**The hard test.** `compare.py` with the numbers of `trial/settings.json`: seed12_small 38,191 nodes and 39,794 pieces, seed12_fovea 115,816 and 121,027, seed2003_away 45,843 and 47,889, nodes, segments
and layer file. The last runs, on the package as it is handed over, stand under "The last runs" below.

**Two halos** (`field_checks_small.txt`, `field_checks_other.txt`): the small field of eye 12 and 1.5 mm of eye 2003 at (-2.4, 1.7) save the same 39,794 and 47,889 pieces with halos of 1.5 and of 2.0 mm.

**A second process** writes the same bytes of all four files. **With its blood** the field is the field without. A field that overlaps the small one holds the same 20,157 pieces where they overlap.
The blood (`blood.txt`): 206 roots, 73 of them arterial, solved at 64.6 mmHg in the median and 362 at the highest; 135 pieces (1.28 mm) in 15 parts without a flow, none in the field proper; blood is kept at every node to 9.7e-9.

**No blind end, nothing on no way** in the field proper: the small field of eye 12 and the one that overlaps it, eye 2003, 2 mm on its nerve head, and 3 mm at the fovea of 6001, 2006, 2008, 11 and 2001
(1,523 to 10,032 vessels that are not drawn in each; `field_checks_*.txt`).

**Crossings** (`crossings.txt`, eleven whole eyes: 12, 2001 to 2008, 6001, 11). On the node table no two vessels of one type cross. Drawn, one pair of arteries does: eye 2002 at (8.520, 12.448), rows 8849 and 28063, whose axes lie
2 to 3 um apart in the node table, far outside the fine mesh (no field can lie there). Arteries with veins: 1,098 on the node table and 1,098 drawn, but not the same: one went (eye 12 at (6.597, -12.749), where the tip of a stem ended 0.08 um beyond the axis of the
other) and one came (eye 2006 at (4.123, 1.766), where it ended 0.14 um short and now ends 0.09 um past). **So "no two drawn vessels of one type cross, and the crossings are those of the node table" holds but for vessels that nearly touch there.** Not mended:
both would ask for another rule than the smooth map.
The rows are displaced by 16.4 to 16.9 um in the root mean square and 47.5 to 58.7 um at the most; the displacement changes by at most 0.60 to 0.70 mm a mm.

**For which numbers the map is one-to-one** (`meander_folds.txt`: four pairs of lengths, 100 keys each, over 16 mm): the greatest change is 2.5 to 4.6 times its root mean square, which is 0.18 with the defaults (greatest 0.55 to 0.84). The map
folded for every key with a root mean square above 0.43 and for none below 0.23. In between it depends on the eye. So `side_tree_numbers` refuses, without an eye, a root mean square above 0.45, by the name `side_tree_meander_um`; and the rule refuses an eye in which the displacement changes by 1 or more at a row.
Eye 12 takes 19.2 um and refuses 19.3.

**How much the removal takes**: 1.7 to 2.9 % of the pieces of the side trees in a built box (12: 2.2, 2003: 2.1, its nerve head 2.5, 6001: 1.7, 2006: 2.0, 2008: 2.8, 11: 2.9, 2001: 2.2), where it was 28 to 45 %. It leaves none of them standing, and the last step takes none.
What it took is 0.2 to 0.8 % of the length of what is saved.

**`side_trees` 1 and nothing else said** is the field with `SIDE_TREE_LAYERS` handed over, and a simulation writes the field of the package (`by_a_simulation.txt`: seed 11 on a coarse plexus, 1 mm).

**The new rules off** (`switched_off.txt`): the forests of the tests' tissue, four beds in lines and the plans of two eyes are what the module before made of the same numbers, to the last bit. The old tests with the new numbers at the values that switch them off
(`old_tests_new_rules_off.py`, `old_tests_new_rules_off.txt`): below.

**Doors** (`doors.txt`): 43 wrong values of the new parameters are refused by the name of the parameter, while numpy raises, and so are the two names that are gone; with `side_trees` 0 none of them is read.

**Time and memory**: 623 to 640 MB for a process that builds one field, 4 to 7 s for a plan, 33 to 65 s for a field with the forest of its eye, beside other jobs.

## What a test has to hold

The calls stand in `cases_trees.py`, `cases_lines.py` and `cases_plan.py` (with `WT/tests` on the path; they use the helpers of the test files), what comes out in the `.txt` beside each.

*A head start for `test_retina_side_trees.py`.* With `curve_long=0.0, curve_short=0.05, fill_reach=0.0, fill_fan=0.0, thin=0.0, rim_slope=0.0` among `THE_NUMBERS_OF_THE_TESTS` 200 of its tests pass, the pins of the forest among them in every number, and 6 fail, all
for one of two reasons: the count of numbers (72, now 78), and two entries more in the record (`arms_of_the_filling`, `drawn_nodes_thinner`, both 0).

**Side trees** (`T` is `test_retina_side_trees`, `rule()` the numbers of the tests with the new rules off)
1. *Curves.* `_most_bend(rule(curve_long=0.16, curve_short=0.05), [0.06, 0.1365, 0.213, 9])` is [0.16, 0.0659, 0.05, 0.05] (step over radius); with `curve_long` 0 it is 9 for each. `T.alone(0.012)` with `ENDS_ALONE` and no evening (`even=0, even_long=0`): no turn from piece to
   piece above 0.0500 rad, where it is 0.471 without the curve (`wind` 10) and 1.147 (`wind` 40). A branch of the power law, 0.246 against 0.78 and 1.92. A test has to see the curve in each of the three ways of running (power law, filling, to the zone).
2. *`fill_reach`.* Two vessels 0.6 mm apart (`T.drawn_by_hand`): with 0 the nearest end of a branch of the filling lies 0.162 mm from the wall of the other kind, with 1 0.0052 mm: such a branch ends where its next step would read less than 10 um on the raster of the walls, whose cells are 10 um. The share is a hash of the name.
   No branch grows beyond 1.6 of its planned length.
3. *`fill_fan`.* On the made-up tissue 57 branches of filling and covering: 0 arms with 0, 114 with 0.16; none with `generations` 1. The two arms leave the last node to either side at the angles of a fork.
4. *`thin`.* One vessel of 40 um, `ENDS_ALONE`, `thin` 0.0379: the tree at its end begins with 31.712 um = `end_lumen` 5.940 + 0.0379 * 0.680 mm of its way; `thinned` is min(radius, half of that and 0.0379 a mm more) at every node (22 are thinner). Where no tree may stand the vessel ends as
   thin as a branch at its end. An end outside the box: nothing is thinner. At a fork the wider way counts. With `thin` 0 the tree begins with 39.552 um and `thinned` is the radius handed over. The order of the rows does not matter.
5. *`rim_slope`.* Over the made-up tissue no piece that is not on its way to the centre is wider than `rim_lumen` and the slope times its distance from the outline, also where it goes on from an end and `thin` is 0; without it 2,628 nodes are.

**Lines** (`T` is `test_retina_lines`)
1. *`edge_sides`.* `_distances` at the edge is `edge_between` * (1 - 0.35 * edge_sides * (1 - side)): 0.0734 on a side that is followed, 0.0477 mm on a bare one.
2. *`left_out_most`.* With `left_out` 1: 321 lines go with 0, 251 with 0.12, 123 with 0.05, and every line that stays is longer than the bound.
3. *Tips.* A thin artery that ends at (0.5, 0.4) and a vein across its way: one capillary (kind 3, role 7) to a vein 0.06 or 0.08 mm ahead; none at 0.10 mm, none behind, none to an artery, none with `tip_mm` 0, none without `tip`. Among lines (40 keys): 30 times to a line, 10 times to nothing.
   A line and a vessel that count alike: the line.
4. *`rung_aside`.* A line of 0.1 mm on an artery, a vein 0.12 mm ahead of its end and one 0.08 mm beside its middle: with 0 and 0.4 the tie goes beside, with 1.0 and 2.5 ahead.
5. *`Banks.tip`* is an array of truth values with one entry per node, or it is refused by name.
6. *Two boxes.* The planted tissue of the tests is another one without the rows. The thresholds 0.3 and 0.4 mm of `test_two_boxes_hold_the_same_lines_where_they_overlap` were read on the old one: now the lines are the same from 0.312 mm inside the smaller box on (0.370 with the new rules off, 0.241 with the
   defaults of the package) and the nodes from 0.377 (0.483, 0.361) on (`two_boxes_of_lines.txt`).

**Drawn vessels**
1. *The meander.* `plan.x`, `plan.y` restated bit for bit from `tissue.noise(xy, tissue.waves(key, STREAMS["warp_x" / "warp_y"], (0.28, 0.7), component=7))`, the distance to `zone_radius` and to the disc, and 3 t^2 - 2 t^3 (`cases_plan.py`, first part). The node table is not changed; the kept rows of the table stand
   at `plan.x`, `plan.y`; with 0 um the rows stand where the node table has them, and a table without a nerve head is taken; with more than 0 it is refused.
2. *One-to-one.* `Meander.change` against differences: off by 2e-9 where nothing fades, by 0.017 where it fades at the zone (the wobble of the contour is left out). 30 um is refused without an eye, 19.3 um for eye 12.
3. *The zone.* `narrowed` on eight rows: `cases_plan.txt`, 3. On the hand-made tree of `test_retina_drawn_table.py`, laid through the fovea: kept rows of 80, 48 and 24 um at 1.3, 0.3 and 0.7 mm become 54.5, 12.5 and 12.5 (the last held by the row before it). In eye 2005 no kept row is wider than 9.5 um and 42 um a mm.
4. *By hand.* `NOTHING_MORE` of `test_retina_drawn_table.py` needs `side_tree_meander_um: 0.0` and `side_tree_zone_um: 1000.0`; then the hand-made tree is that of kept segments and stems again.
5. `EyePlan.x`, `.y`, `.radius` are closed to writing; without side trees they are the columns of the node table.

**Layers.** `eye_layers(state, None, {"side_trees": 1})` is `Layers.of_state(state, SIDE_TREE_LAYERS)`; without the third argument, or with the switch at 0, the default model. `layer_overrides({"sheet_level": 0.0, "cover": 7.0}, {"side_trees": 1})` keeps the 0.0. A plan and a field that are given no layers have them; a `Layers` that is
given is taken as it is. The component: an entry at its default counts as not given (`by_a_simulation.txt`, the first five lines). The data set: its section `layers` stands over them name by name.

**The field**
1. The drawn nodes of a field have the radii of `Forest.thinned`, and no drawn piece is wider than the node at its end away from the root.
2. *The ring.* A share of its stretches has no capillary (26 pieces in the small field of eye 12, 10 to 45 in others); the same in every box; none within 0.04 mm of an arrival; with 0 none, with 1 all but those. The outline is closed all the same. With `side_tree_ring_farther` the arrivals end that much farther out.
3. Of the old promises that a test held: a kept piece does not lie on its segment, `tree_node` is no node at that place, a kept row has not the lumen of its row, and the pieces of one kept segment can have several lumens.
4. Doors: `side_tree_ring_farther` 0 to 0.5 mm, `side_tree_ring_broken` 0 to 1.

## What a document has to say

**Counts.** `bed_params.PARAMS` has 326 parameters (310 before this work): 96 `side_tree_*`, 63 `line_*`, the switch `side_trees` and `ring_lumen` among them; 160 names begin with `side_tree` or `line_`. `layers.LAYER_PARAMS` has 78, as
before. The component takes 569 parameters (123 of the growth without `dt`, 42, 78, 326) and `geometry_interval`. `side_trees.Rule` has 78 numbers and `lines.Rule` 63. `tissue.STREAMS` has 52 names, as before. The lists of the names and the new defaults stand at the end.

**Rules that are new or other** (each sentence is about a field with `side_trees` 1; without it nothing changed)
- *The drawn vessels wind.* Every node of the node table is displaced by two smooth noises of the tissue (12 um each in the root mean square, waves of 0.28 to 0.7 mm) that fade to nothing over 0.3 mm towards the avascular zone and the nerve head: 16.4 to 16.9 um in the root
  mean square and up to 59 um in eleven eyes. It is a map of the plane, one for the eye, so every field has the same vessels. Where it is one-to-one (its change below 1 mm a mm; at most 0.70 in these eyes) vessels do not come to cross but where they nearly touch: one pair of arteries in 11 eyes, outside the fine mesh, and of 1,098
  crossings of an artery with a vein one went and one came. A meander that would fold the tissue is refused: a root mean square change above 0.45 for every eye (`side_tree_meander_um` 28.1 with the default waves), a change of 1 or more at a vessel for the eye that has it.
- *Thin at the avascular zone.* A kept vessel has at most 9.5 um at the zone and 42 um more for every mm from it (`side_tree_zone_um`, `side_tree_zone_rise_um`), and is no wider than the piece before it.
- *Thin towards the ends.* No vessel thins faster than 37.9 um a mm towards its end, a drawn vessel and the side tree that goes on from it taken as one (`side_tree_thin`). So the pieces of a kept segment can have several lumens, and a drawn vessel is drawn thinner than the plan has it where a tree goes on from its end.
  No side tree is wider than its lumen at the zone and 42 um more for every mm from it (`side_tree_rim_slope`).
- *Curves.* A branch turns in no tighter a curve than its planned length allows: radii from 0.05 mm for a shortest to 0.16 mm for a longest (`side_tree_curve_short`, `_long`).
- *The filling.* A share of its branches (0.6) may come up to a wall of the other kind and become 1.6 times as long as planned (few do: 6 % in eye 12), and each parts into two at its end (`side_tree_fill_reach`, `side_tree_fill_fan`).
- *Capillaries from the ends of branches* (`line_tip_mm`, `line_tip_aside`): from the end of a branch one goes on to a line, or to a vessel of the other kind, that lies ahead of it within 0.09 mm. **The removal of dead branches takes 1.7 to 2.9 % of the pieces of the side trees now; every sentence that says a third, or 28 to 45 %, is no longer true.** Of 923 such capillaries in the small field of
  eye 12 125 cross another vessel of the bed in the plane without a node in common.
- *Ties* run along the lines and not square to them (`line_rung_aside`), and reach 0.2 mm. *No line longer than 0.12 mm is left out* (`line_left_out_most`). *The rows of lines beside the avascular zone are gone*; on the sides of the zone that lines do not follow they lie closer (`line_edge_sides`).
- *The terminal ring.* The vessels arrive at a line 0.015 mm outside the declared outline (`side_tree_ring_farther`), and the ring, which goes from arrival to arrival, lies so much farther out with them. It has gaps: a share of 0.18 of it, in stretches of about 0.1 mm, none within 0.04 mm of an arrival (`side_tree_ring_broken`). The polygon of the outline (`outline_mm`) goes through every node of the ring, also through those of a gap, and is closed.
- *The layers of side trees are taken by themselves*: a field, a plan and `eye_layers(state, layer_params, params)` have `SIDE_TREE_LAYERS` (now in `retina/layers.py`) where `side_trees` is 1 and no layer model is given, and overrides stand over them name by name. **"Nothing takes them by itself" and "a model specification and a params file have to write them" are no longer
  true.** In a model specification an entry of the section `layers` that stands at its default counts as not given, so for fields with side trees none of the five can be set to the default of the layer model there; a params file of `octa_dataset` and a script can.

**Promises that hold no longer for a field with side trees**: a kept piece lies on the segment of the node table; `tree_node` is a row at whose place the node stands (it is the row whose node it is); a kept piece has the lumen of its row; a row of a drawn table stands at the place of its row. What a network draws of a row is in `EyePlan.x`,
`EyePlan.y` and `EyePlan.radius` (before the thinning at the ends, which is in `Forest.thinned`). The invariant "its kept pieces lie on the segments of the node table with their lumens and types to the last bit" is of a field without side trees. The quantity G5 (`segments_kept`) is no question to a network with side trees. The files of the eye itself
(`vessel_network_seed<seed>.parquet`) show other courses than the networks of its fields with side trees.

**The description of a network** has more entries: `drawn.meander` (`farthest_mm`, `greatest_change`), `drawn.rows_thinner_towards_the_zone`, `side_trees.forest.arms_of_the_filling` and `.drawn_nodes_thinner`, `side_trees.lines.from_ends_to_lines` and `.from_ends_to_vessels`, `side_trees.field.ring_pieces_left_out`.

**The blood** of such a field runs through the drawn vessels as they are drawn: their places, and their lumens with the thinned ends. A kept segment carries the flow of its row of the node table there too, so the pressure of a kept vein can rise above that of the arteries at a thinned end (60.7 mmHg against 57.5 in the
small field of eye 12).

**What was measured** (once, on one machine): the numbers under "The checks". A field takes 33 to 65 s with the forest of its eye and up to 640 MB, a plan 4 to 7 s (0.7 s without side trees).

**Sentences in `octa/dataset.py`** that still say the old thing: the table above, last row. The README of a data set with side trees has one sentence more (which defaults of the layer model it means).

**Sentences of the first report's list that changed**: 310 is 326, 83 and 60 are 96 and 63, 553 is 569, 72 and 60 numbers are 78 and 63; "`SIDE_TREE_LAYERS` ... Nothing takes them by itself"; what the removal takes (its finding 12); `capillaries.SIDE_TREE_LAYERS` is still there, given on from `layers`.

## The test files: what fails now, and why

Each file in a process of its own, at nice 10 beside other jobs (`tests_without_side_trees.txt`, `tests_others.txt`, `tests_last.txt`).

| File | Outcome | What fails waits for |
|---|---|---|
| test_retina_beds, _capillaries, test_reference_prototype (the three of the brief) | 229, 79, 111 passed | |
| test_retina_tissue, _layers, _interchange, _fields, _nerve_fibre, _hemo | 88, 85, 420, 85, 116, 139 passed | |
| test_vnv_capillary_anatomy, test_packaging | 105, 18 passed | |
| test_retina_bed_params | 4 failed, 146 passed | the table (326 rows), the list of the numbers of the drawn vessels, 22 names that end in `_um` (three more: `side_tree_meander_um`, `side_tree_zone_um`, `side_tree_zone_rise_um`) |
| test_retina_bed_modules | 1 failed, 8 passed | 160 names of the trees and the lines, not 144 |
| test_retina_wiring | 1 failed, 77 passed | the plan imports `layers.SIDE_TREE_LAYERS` too; `Meander`, `narrowed`, `layer_overrides`, `eye_layers` are public names of it |
| test_retina_places | 1 failed, 93 passed | 295 parameters that the places do not read, not 279 |
| test_vasculature_component | 1 failed, 174 passed | 326, not 310 |
| test_retina_drawn_table | 21 failed, 96 passed | 16 tests stand on hand-made tables without a nerve head: with `side_tree_meander_um` 0.0 and `side_tree_zone_um` 1e6 in `NOTHING_MORE` 15 of them pass (tried in a copy), and one asks for the two new entries of the record; three hold the defaults and the counts 304 and 296 of parameters that do nothing (320, 312); two hold what is no longer so: a kept row stands at the place of its row, and has the lumen of the law and the thinning to the ends alone |
| test_retina_side_trees | 29 failed, 171 passed | the six new numbers act by default. With them switched off in `THE_NUMBERS_OF_THE_TESTS` 6 fail (above) |
| test_retina_lines | 25 failed, 140 passed | nine tests hand `edge_rows` over by its name (three of them hold the rows, which are gone); five stand on `left_out_most` and `rung_aside`; the count 60, the record with two entries more and the table of numbers; the pins and the two boxes of a tissue without rows; `Banks` with one entry more. `[between]`, `[steer_uneven]` and `[places for banks]` failed on the modules of before as well (`tests_on_the_modules_of_before.txt`): the first two take a number to a bound at which another of the test's own numbers is refused, the third hands `banks` over twice |
| test_retina_capillaries_side_trees | 11 failed, 22 passed | the counts of names (159, not 143) and of the arrays of a forest (`thinned`); one entry more in the record of a field (two tests); `SIDE_TREE_LAYERS` "taken by nothing by itself", which is now the reverse; the lumens of the drawn vessels and the pressures of the trees, which follow the thinned ends; the outline handed to `grow`, 0.015 mm farther out; the ring, 235 of whose 238 pieces and 219 of 259 stand (two tests); the pin |
| test_octa_dataset (without its two tests of memory) | 3 failed, 225 passed | `eye_layers` of the stand-in `Generator` takes one argument more, the parameters of the beds; 159 names, not 143; the widest piece of the field with side trees has 26.6 um, where the test asks for less than 25 |
| test_documents | 4 failed, 6 passed | the documents (the table of the parameters, `README.rst`, the counts of tests) |

Of the files that build fields without side trees were run besides (`tests_after.txt`): test_retina_capillaries_flow 46, test_retina_capillaries_rules 22 and test_vnv_capillary_report 24 passed; and of those that read all sources (`tests_beside.txt`) test_octa_presets_noncommercial 25, test_octa_package 89 and test_vnv_octa_measures 87 passed. Not run after this change: the test files of the growth engine, of the network and of the dataset, the other files of the instrument, and
the other test_vnv_*. None of them reads a module that was changed but through the defaults with `side_trees` 0.

## Not done, and not known

- Test files: none was written or brought up to date (two other hands); what the numbers and the rules moved is listed above. Documents: none was touched.
- How such a field differs in another numerical environment was not measured. The meander computes with cosines and the C library, as the other noises of the tissue do.
- Fields of more than 3 mm with side trees were not built after this change, and no field of the eyes 2002, 2004, 2005 and 2007 (their plans were made).
- `vnv_capillary_report` and the 72 quantities were not run on a field with side trees.
- No rule keeps the capillaries from the ends of branches from crossing others, or the drawn vessels that nearly touch from changing sides.
- No built-in safeguard refused anything.

## The last runs

On the modules as they are handed over (`last_runs.txt` gives the first digits of the SHA-256 of their sources, `after_the_last_runs.sh` what ran behind it), 16:19 to 17:05 UTC:

- `compare.py` with the numbers of `trial/settings.json` (16:19 to 16:22, 781 MB): **EVERY COLUMN OF EVERY NETWORK IS EQUAL.**
- `compare.py --defaults`, `side_trees` 1 and nothing else said (16:22 to 16:25, 797 MB): **EVERY COLUMN OF EVERY NETWORK IS EQUAL.**
- `switched_off.py`: WITH THE NEW RULES OFF EVERYTHING IS WHAT IT WAS. `doors.py`: EVERY DOOR HOLDS. `same_defaults.py`: the two records and the parameters have the same numbers.
- With `side_trees` 0: `test_retina_beds.py` 229 passed, `test_retina_capillaries.py` 79, `test_reference_prototype.py` 111 (the reference is cached here: nothing skipped).
- `run_fields.sh small` again (17:00 to 17:04): halos of 1.5 and 2.0 mm the same 39,794 pieces, a second process the same bytes of the four files, with its blood the field without, the overlapping field the same 20,157 pieces, no blind end and nothing on no way in the field proper.
- black (94) and isort leave the tree as it is.

## The parameters that came, went and moved

**Came** (the default): `side_tree_meander_um` 12.0; `side_tree_meander_lengths` 0.28, 0.7; `side_tree_meander_fade` 0.3; `side_tree_zone_um` 9.5; `side_tree_zone_rise_um` 42.0; `side_tree_curve_long` 0.16;
`side_tree_curve_short` 0.05; `side_tree_fill_reach` 0.6; `side_tree_fill_fan` 0.16; `side_tree_thin` 0.0379; `side_tree_rim_slope` 0.042; `side_tree_ring_farther` 0.015;
`side_tree_ring_broken` 0.18; `line_edge_sides` 1.0; `line_left_out_most` 0.12; `line_rung_aside` 2.5; `line_tip_mm` 0.09; `line_tip_aside` 2.0.

**Went**: `line_edge_rows`; `line_edge_rows_mm`.

**Moved** (49; before -> now):
`side_tree_knee_um` 29.9 -> 32.5; `side_tree_knee_powers` 1.06, 1.4 -> 1.03, 1.39; `side_tree_keep_um` 21.2 -> 19.2; `side_tree_taper_um` 22.2, 31.6 -> 21.0, 30.3;
`side_tree_stem_taper_um` 35.0 -> 30.3; `side_tree_every` 0.189 -> 0.28; `side_tree_every_branch` 0.173 -> 0.4; `side_tree_longest` 0.213 -> 0.26; `side_tree_power` 2.19 -> 1.79;
`side_tree_of_host` 0.624 -> 0.597; `side_tree_turn_run` 55.0 -> 50.0; `side_tree_turn` 75.0 -> 50.0; `side_tree_fill_long` 1.61 -> 1.76; `side_tree_fill_short` 0.366 -> 0.406;
`side_tree_fill_apart` 0.181 -> 0.25; `side_tree_fill_every` 0.293 -> 0.55; `side_tree_fill_turn` 85.0 -> 60.0; `side_tree_beyond` 0.0366 -> 0.0298; `side_tree_law` 2.8 -> 2.55;
`side_tree_rim_apart` 0.222 -> 0.372; `side_tree_rim_gap` 0.265 -> 0.564; `side_tree_rim_taut` 0.308 -> 0.2; `line_amount` 1.19 -> 1.16; `line_uneven` 0.233 -> 0.409;
`line_edge_between` 0.0734 -> 0.13; `line_edge_between_mm` 0.165 -> 0.17; `line_distance_sd` 0.22 -> 0.332; `line_level` 0.423 -> 0.298; `line_direction_sd_deg` 16.5 -> 18.7;
`line_steer` 7.51 -> 4.5; `line_steer_uneven` 1.18 -> 0.7; `line_steer_wall` 2.0 -> 2.04; `line_steer_edge` 5.36 -> 5.6; `line_sight` 0.475 -> 0.622; `line_way_lumen` 2.26 -> 2.22;
`line_lean` 0.925 -> 1.58; `line_lean_mm` 0.111 -> 0.0788; `line_smooth` 0.114 -> 0.0991; `line_wander_deg` 9.14 -> 11.3; `line_wiggle_deg` 6.87 -> 20.0; `line_edge_level` 0.396 -> 0.2;
`line_edge_contrast` 0.7 -> 0.8; `line_around` 0.554 -> 0.7; `line_beyond_artery` 0.0215 -> 0.0176; `line_beyond_vein` 0.0143 -> 0.0117; `line_join_share` 0.7 -> 0.482; `line_rung_mm` 0.12 -> 0.2;
`line_lumen` 1.08 -> 1.06; `line_waviness` 0.435 -> 0.21.

## The scripts

All in `HOME/work`, with `PYTHONPATH=WT/src` and, where they use the helpers of the tests, `WT/tests`; states of eyes are kept in `/dev/shm/vessels_2` while one works (`states.py` grows what is not there).
`compare.py [--defaults] [--settings F] [NAME]` the hard test; `numbers_of.py` which number of the settings is which parameter; `set_numbers.py SETTINGS [--dry] [--tests]` makes the settings the defaults of the two rules and of the parameters (and with `--tests` the
table of `tests/test_retina_bed_params.py`, not used here); `pin_parameters.py WT/tests/reference` brings the pinned parameters to the names of the package; `same_defaults.py`; `field_checks.py` with `run_fields.sh small|other|fovea`; `crossings.py`, `one_crossing.py`, `crossings_listed.py`;
`meander_folds.py`; `doors.py`; `switched_off.py` (needs `work/before`); `reaching.py`; `of_the_tips.py`; `blood.py`, `pressures_of_the_trees.py`; `by_a_simulation.py`; `time_of_the_forest.py`; `cases_trees.py`, `cases_lines.py`, `cases_plan.py`; `two_boxes_of_lines.py`;
`old_tests_new_rules_off.py` with `run_old_tests.sh`; `run_before.sh`; `run_tests.sh LOG FILE ...`.
