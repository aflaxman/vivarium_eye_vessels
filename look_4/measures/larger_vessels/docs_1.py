import sys; sys.path.insert(0,"/dev/shm/look2")
from docedit import edit
M="docs/model.md"
edit(M,[
("a number of its own, 54 of them.","a number of its own, 58 of them."),
("The last seventeen are the uses of a field with side trees (12.15): four of the trees (`side_tree_port`, `side_tree_way`, `side_tree_child` and `side_tree_node`), ten of the lines (`line_noise` and the others whose names begin with `line_`), two of the crowns (`crown`, `crown_way`) and one of the drawn vessels (`eddy`, 12.6), with numbers from 52040 to 52057.",
 "The last twenty-one are the uses of a field with side trees (12.15): four of the trees (`side_tree_port`, `side_tree_way`, `side_tree_child` and `side_tree_node`), fourteen of the lines (`line_noise` and the others whose names begin with `line_`), two of the crowns (`crown`, `crown_way`) and one of the drawn vessels (`eddy`, 12.6), with numbers from 52040 to 52061."),
("`bed_params.PARAMS` has 405 parameters, 520 numbers in all,","`bed_params.PARAMS` has 421 parameters, 538 numbers in all,"),
("64 of the superficial bed in lines (`line_`), 44 in which the two deeper beds in lines differ from it (`middle_`, `deep_line_`, `deep_edge_`, `deep_patch_`) and 23 of the crowns (`crown_`).",
 "70 of the superficial bed in lines (`line_`), 52 in which the two deeper beds in lines differ from it (`middle_`, `deep_line_`, `deep_edge_`, `deep_patch_`), 24 of the crowns (`crown_`) and one of the vessels between the beds (`pathway_lumen`)."),
("| `middle_line_amount`, `middle_level_um`, `middle_edge_farther` | 1.7; 7 um; 0.13 mm | Of the intermediate bed in lines: the distance of its lines, as `line_amount`, by how much it goes up and down in its thickness, and how far outside its inner edge its lines begin. |",
 "| `middle_line_amount`, `middle_line_lumen`, `middle_level_um`, `middle_edge_farther` | 0.95; 0.585; 7 um; 0.13 mm | Of the intermediate bed in lines: the distance of its lines, as `line_amount`, their lumen in capillary lumens, by how much the bed goes up and down in its thickness, and how far outside its inner edge its lines begin. |"),
("| `deep_line_edge_lumen`, `deep_line_edge_lumen_mm` | -0.35; 0.16 mm |","| `deep_line_edge_lumen`, `deep_line_edge_lumen_mm` | -0.35; 0.085 mm |"),
("| `crown_arms`, `crown_long`, `crown_trunks` | (10, 14); 0.32 mm; 0.15 | How many arms leave the foot of a collecting venule and how long one usually is, both in a crown of strength 1 (12.15), and the share of the crowns that have a trunk. |",
 "| `crown_arms`, `crown_long`, `crown_trunks` | (6, 9); 0.32 mm; 0.15 | How many arms leave the foot of a collecting venule and how long one usually is, both in a crown of strength 1 (12.15), and the share of the crowns that have a trunk. |"),
("those of the two deeper beds in lines and of the crowns were chosen by a search over the settings of the deep bed and of the camera together, on numbers of four published pictures of the deep slab of one device, and then by readers, AI vision models, who put versions of three eyes in the order of their likeness to these, and are none either (12.15).",
 "those of the two deeper beds in lines and of the crowns were chosen by searches over the settings of the deep beds and of the camera together, on numbers of four published pictures of the deep slab of one device, and by readers, AI vision models, who put versions of three eyes in the order of their likeness to these, and are none either (12.15)."),
("The numbers of their rules, 79 in `side_trees.Rule`, 22 in `crowns.Rule` and 64 in `lines.Rule`,","The numbers of their rules, 79 in `side_trees.Rule`, 23 in `crowns.Rule` and 70 in `lines.Rule`,"),
("Each bends a little one way, strays from step to step and turns away from the foot.","Each bends one way (`crown_bend_deg`), strays from step to step and turns away from the foot."),
("and a piece is the wider the more of the crown hangs on it (`crown_more`). A trunk of a crown of strength 1 has `crown_trunk_lumen` at the least, and one of a weaker crown less.",
 "and a piece is the wider the more of the crown hangs on it (`crown_more`). A trunk of a crown of strength 1 has `crown_trunk_lumen` at the least, and one of a weaker crown less. No piece of a crown is wider than `crown_widest`, whatever its strength: with the defaults that holds nearly every trunk."),
])
t=open(M,encoding="utf-8").read()
def ch(a,b):
    global t
    assert t.count(a)==1,(t.count(a),a[:100]); t=t.replace(a,b)
ROW="| `deep_edge_farther`, `deep_edge_wide`, `deep_edge_rough` |"
ch(ROW,"""| `middle_patch_sd`, `middle_patch_lengths`, `middle_patch_lumens` | 0.85; (0.4, 1.6) mm; (0.22, 1.5) | Of the same bed: how its lumens go up and down from place to place, the standard deviation of their logarithm, the wavelengths of that, and the least and the most times that it makes a lumen what it was (12.15); with 0 they do not. |
| `deep_line_gap`, `line_gap_lumen` | 0.7; 0.52 | A round gap between the lines of the deep bed that is wider than this share of their distance is crossed by a fine capillary, and the lumen of one, in capillary lumens (12.15). With 0 none is, as in the two other beds. |
| `deep_line_run_on`, `line_run_on_lumen` | 0.6 mm; 0.8 | How far, 0.6 to 1.4 times this, the line at the end of an arm of a crown goes on as that arm, and by how much, relative, it is wider at that end (12.15); with 0 mm none does. |
| `pathway_lumen` | 0.6 | The share of their lumens that the vessels between the beds have in a field with side trees. |
"""+ROW)
ROW="| `crown_longest`, `crown_clear` |"
ch(ROW,"""| `crown_fans`, `crown_unequal`, `crown_bend_deg`, `crown_widest` | 0.9; 0.5; 45 degrees; 1.75 | The share of the crowns that have their arms on one side of the foot alone, how unlike their strengths are, by how much an arm bends one way over 0.3 mm (standard deviation), and the most that a piece of a crown is wide, in capillary lumens. |
"""+ROW)
open(M,"w",encoding="utf-8").write(t)
