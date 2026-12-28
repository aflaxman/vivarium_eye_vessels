E = [
    ('''12.15](#1215-side-trees-crowns-and-beds-in-lines-side_treespy-crownspy-drainspy-linespy)). The
beds are built after the eye and change nothing of it: the node table of a seed, a dataset and
everything else that this page describes before section 12 are the same whatever beds are built.
''', '''12.15](#1215-side-trees-crowns-and-beds-in-lines-side_treespy-crownspy-drainspy-downhillpy-linespy)).
The beds are built after the eye and change nothing of it: the node table of a seed, a dataset and
everything else that this page describes before section 12 are the same whatever beds are built.
'''),
    ('''section 12.2) and `bed_params.PARAMS` (434 parameters of the beds, section 12.5, 267 of them of
''', '''section 12.2) and `bed_params.PARAMS` (440 parameters of the beds, section 12.5, 273 of them of
'''),
    ('''effect only where one is built (section 7). A specification can thus set 681 parameters of the
''', '''effect only where one is built (section 7). A specification can thus set 687 parameters of the
'''),
    ('''them. Sixteen modules of `retina/` make a field. They stand on each other in the order of this
''', '''them. Seventeen modules of `retina/` make a field. They stand on each other in the order of this
'''),
    ('''| `retina/doors.py` | what the numbers of a rule may be, one by one, and how one is refused: the door of the rules of `side_trees.py`, `crowns.py`, `drains.py` and `lines.py` |
''', '''| `retina/doors.py` | what the numbers of a rule may be, one by one, and how one is refused: the door of the rules of `side_trees.py`, `crowns.py`, `drains.py`, `downhill.py` and `lines.py` |
'''),
    ('''| `retina/bed_params.py` | the 434 parameters of the beds (12.5) |
''', '''| `retina/bed_params.py` | the 440 parameters of the beds (12.5) |
'''),
    ('''| `retina/lines.py` | a capillary bed in lines, fine vessels at an even distance from each other: the superficial, the intermediate and the deep bed of such a field (12.15) |
''', '''| `retina/downhill.py` | the ways on which a bed drains to the crowns at its feet, joining each other as small streams do: the lines of the deep bed of such a field (12.15) |
| `retina/lines.py` | a capillary bed in lines, fine vessels at an even distance from each other: the superficial, the intermediate and the deep bed of such a field (12.15) |
'''),
    ('''`bed_params.PARAMS` has 434 parameters, 554 numbers in all, each with its unit and its meaning in
''', '''`bed_params.PARAMS` has 440 parameters, 561 numbers in all, each with its unit and its meaning in
'''),
    ('''what else makes a vessel of these beds wider or thinner (`deep_rim_`, `deep_drain_`, `deep_sway_`,
`deep_held_um`), 24 of the crowns (`crown_`) and one of the vessels between the beds
(`pathway_lumen`). The numbers of the retina itself are not among them: how thick a layer is,
''', '''what else makes a vessel of these beds wider or thinner (`deep_rim_`, `deep_drain_`, `deep_sway_`,
`deep_held_um`), 6 of the ways on which the deep bed drains (`downhill_`), 24 of the crowns
(`crown_`) and one of the vessels between the beds
(`pathway_lumen`). The numbers of the retina itself are not among them: how thick a layer is,
'''),
    ('''| `deep_line_amount`, `deep_line_uneven`, `deep_line_steer`, `deep_line_edge_calm` | 0.92; 0.12; 2.78; 0 | Of the deep bed in lines: what `line_amount`, `line_uneven`, `line_steer` and `line_edge_calm` are of the superficial one; the last is that of the intermediate bed as well. |
''', '''| `downhill_from_mm2`, `downhill_reach` | 0.0016 mm^2; 0.9 mm | Of the deep bed in lines: from how much of the bed on that drains through a place a line runs there, on its way to the foot of a collecting venule, and how far from every crown a place drains nowhere, so that its lines are the ridges of a noise as those of the other beds are (12.15). With 0 for the first all are. |
| `downhill_road`, `downhill_weak`, `downhill_weak_mm` | 0.7; 0.3 mm; (0.3, 1.2) mm | What a mm along a branch of a crown costs such a way, in mm beside it; and how much more a small crown costs it: all of the second where its branches together are no longer than the first of the two lengths, nothing from the second on. |
| `downhill_edge_mm` | 0.16 mm | The width of the bell within which such ways turn along the inner edge of the bed. |
| `deep_line_amount`, `deep_line_uneven`, `deep_line_steer`, `deep_line_edge_calm` | 0.92; 0.12; 4; 0 | Of the deep bed in lines: what `line_amount`, `line_uneven`, `line_steer` and `line_edge_calm` are of the superficial one; the last two are those of the intermediate bed as well. |
'''),
    ('''| `deep_drain_power`, `deep_drain_unit`, `deep_drain_held` | 0.10; 0.1 mm; (0.65, 1.6) |''',
     '''| `deep_drain_power`, `deep_drain_unit`, `deep_drain_held` | 0.18; 0.1 mm; (0.55, 1.9) |'''),
    ('''| `deep_line_gap`, `deep_line_gap_lumen` | 0.9; 0.52 |''', '''| `deep_line_gap`, `deep_line_gap_lumen` | 0.75; 0.52 |'''),
    ('''| `crown_arms`, `crown_long`, `crown_trunks` | (9, 13); 0.32 mm; 1 | How many arms leave the foot of a collecting venule and how long one usually is, both in a crown of strength 1 (12.15), and the share of the crowns that have a trunk. |
| `crown_fans`, `crown_unequal`, `crown_bend_deg`, `crown_widest` | 0.9; 0.45; 45 degrees; 1.46 |''',
     '''| `crown_arms`, `crown_long`, `crown_trunks` | (2, 4); 0.16 mm; 1 | How many arms leave the foot of a collecting venule and how long one usually is, both in a crown of strength 1 (12.15), and the share of the crowns that have a trunk. No crown is planned with fewer than 3 arms. |
| `crown_fans`, `crown_unequal`, `crown_bend_deg`, `crown_widest` | 0.9; 0.8; 45 degrees; 1.46 |'''),
    ('''measurements; those of the two deeper beds in lines and of the crowns were chosen by searches over
the settings of the deep beds and of the camera together, on numbers of four published pictures of
the deep slab of one device, by counts of these and by readers, AI vision models, who put versions
of three eyes in the order of their likeness to them, and are none either (12.15). None of them is
read while `side_trees` is 0, and a field without side trees is the same network whatever they
are, but for its description, which names every parameter of the beds with its value.
''', '''measurements; those of the two deeper beds in lines, of the ways and of the crowns were chosen by
searches over the settings of the deep beds and of the camera together, on numbers of four
published pictures of the deep slab of one device, by counts of these and by readers, AI vision
models, who put versions of the same eyes in the order of their likeness to them, and are none
either (12.15). None of them is read while `side_trees` is 0, and a field without side trees is
the same network whatever they are, but for its description, which names every parameter of the
beds with its value.
'''),
    ('''lines between them, and in the place of 4 the two deeper beds are laid in lines, the deep one
about the crowns of its collecting venules. At the end of 9 the vessels get corners where branches
leave them. Every other step is the step that it is without side trees (12.15).
''', '''lines between them, and in the place of 4 the two deeper beds are laid in lines, those of the deep
one as ways that lead to the crowns of its collecting venules. At the end of 9 the vessels get
corners where branches leave them. Every other step is the step that it is without side trees
(12.15).
'''),
    ('''crowns in what is saved stand about feet of the box. A line of the deep bed takes its direction
from the nearest crown within `deep_line_sight`, smoothed with the directions about it over
`deep_line_smooth`, and that crown can stand about a foot that lies `crown_longest` farther off.
All that together is farther than the halo is wide. So a field also grows the crowns of the feet
outside its box, as far away as a line that it saves can read them (6.5 widths of the smoothing
beyond the two): its lines take their directions from them, and nothing stands on them. Both were
found to be needed on pairs of fields of 1 mm of eye 12, as it was before the template leaned,
that overlap where feet are few. When a field was told nothing of the feet outside its box, those
''', '''crowns in what is saved stand about feet of the box. A line of the deep bed is a way that leads to
a crown within `downhill_reach` of it, and whether one runs at a place follows from the ways that
lead there, the farthest of which begin 0.75 mm upstream of it, with what turns them
(`downhill.Rule.upstream`). Where it is no way it takes its direction from the nearest crown
within `deep_line_sight`, smoothed with the directions about it over `deep_line_smooth` (6.5
widths of it are read). The one is 1.65 mm and the other 1.63, and a crown can stand about a foot
that lies `crown_longest` farther off. That is farther than the halo is wide. So a field also
grows the crowns of the feet outside its box, as far away as a line that it saves can read them:
its lines take their ways from them, and nothing stands on them. Both were found to be needed
before a line of the deep bed was a way, on pairs of fields of 1 mm of eye 12, as it was before
the template leaned, that overlap where feet are few. When a field was told nothing of the feet
outside its box, those
'''),
    ('''strands that say how wide a line is begin no farther away (12.15); how long such a strand is, how
far what lays the lines reads and how far what drains through a vessel of the deep bed lies from
it has no such bound.
''', '''strands that say how wide a line is begin no farther away (12.15). How long such a strand is, how
far what lays the lines of the two other beds and what crosses the gaps of all of them reads, and
how far what drains through a vessel of the deep bed lies from it has no such bound.
'''),
    ('''(`tests/reference/params.json`, 434, and `layer_params.json`, 79), every row drawn, no gap of a
''', '''(`tests/reference/params.json`, 440, and `layer_params.json`, 79), every row drawn, no gap of a
'''),
    ('''numbers of the side trees, of the beds in lines or of the crowns (names that begin with
`side_tree_`, `line_`, `superficial_patch_`, `middle_`, `deep_line_`, `deep_edge_`, `deep_patch_`,
`deep_rim_`, `deep_sway_`, `deep_held_`, `deep_drain_` or `crown_`) it names them and says that
what the documents say is of the model's own values.''', '''numbers of the side trees, of the beds in lines, of the ways of the deep one or of the crowns
(names that begin with `side_tree_`, `line_`, `superficial_patch_`, `middle_`, `deep_line_`,
`deep_edge_`, `deep_patch_`, `deep_rim_`, `deep_sway_`, `deep_held_`, `deep_drain_`, `downhill_`
or `crown_`, and `pathway_lumen`) it names them and says that
what the documents say is of the model's own values.'''),
    ('''the node table drawn (`stems` 0), a `tree_piece` above 0.017 mm, a halo below what a side tree
reaches or what a crown, a corner of a vessel or the lumen of a line reads (12.15; with the
defaults the crowns ask for the most, 1.48 mm of the 1.5 mm that a field has), and a number with
which nothing can be laid.''', '''the node table drawn (`stems` 0), a `tree_piece` above 0.017 mm, a halo below what a side tree
reaches or what a crown, a corner of a vessel, the lumen of a line or, in the deep bed, a line or
what drains through a vessel reads (12.15; with the
defaults the crowns ask for the most, 1.48 mm of the 1.5 mm that a field has), and a number with
which nothing can be laid.'''),
]
