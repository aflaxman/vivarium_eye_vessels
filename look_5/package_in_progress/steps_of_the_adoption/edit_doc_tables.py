"""docs/model.md and README.rst: the changed numbers of the beds, the counts of parameters (run once, from the tree)"""
def edit(path, pairs):
    s=open(path).read()
    for a,b in pairs:
        assert s.count(a)==1,(path,s.count(a),a[:100]); s=s.replace(a,b)
    open(path,"w").write(s)
edit("docs/model.md",[
("| `side_tree_knee_um`, `side_tree_knee_powers` | 1 um; (1, 1.05) |","| `side_tree_knee_um`, `side_tree_knee_powers` | 1 um; (1, 1.07) |"),
("| `side_tree_away`, `side_tree_away_mm` | 0.307; (2, 3.6) mm | By how many radians the drawn vessels are turned about the fovea away from the horizontal, at 45 degrees to it, and how far from the fovea the turn is whole and gone; with 0 they are not. |\n",
 "| `side_tree_away`, `side_tree_away_mm` | 0.12; (2, 3.6) mm | By how many radians the drawn vessels are turned about the fovea away from the horizontal, at 45 degrees to it, and how far from the fovea the turn is whole and gone; with 0 they are not. |\n"
 "| `side_tree_arch`, `side_tree_arch_mm` | 0.6; (0.5, 1.6) mm | By how many radians they are turned the other way near the fovea, so that a vessel arches past it, and how far from the fovea that turn is whole and gone (12.6); with 0 they are not. |\n"),
("| `side_tree_keep_um`, `side_tree_taper_um` | 25.3 um; (23, 26.7) um |","| `side_tree_keep_um`, `side_tree_taper_um` | 18 um; (23, 26.7) um |"),
("| `side_tree_every`, `side_tree_every_branch` | 0.265 mm; 0.295 mm |","| `side_tree_every`, `side_tree_every_branch` | 0.42 mm; 0.50 mm |"),
("| `line_lumen` | 1.07 |","| `line_lumen` | 1.05 |"),
("| `line_lumen_along`, `line_lumen_tie` | 0.14 mm; 0.75 |","| `line_lumen_along`, `line_lumen_tie` | 0.14 mm; 0.92 |"),
("| `middle_line_amount`, `middle_line_lumen`, `middle_level_um`, `middle_edge_farther` | 0.95; 0.75; 7 um; 0.13 mm |","| `middle_line_amount`, `middle_line_lumen`, `middle_level_um`, `middle_edge_farther` | 0.95; 0.84; 7 um; 0.13 mm |"),
("| `deep_line_lumen`, `deep_line_lumen_sd`, `deep_patch_sd` | 0.94; 0.32; 0.101 |","| `deep_line_lumen`, `deep_line_lumen_sd`, `deep_patch_sd` | 0.94; 0.25; 0.101 |"),
("  Its lines are thinner than those of the two other beds (`middle_line_lumen`, 0.75 capillary","  Its lines are thinner than those of the two other beds (`middle_line_lumen`, 0.84 capillary"),
("`layers.LAYER_PARAMS` (78 parameters of the layers of the retina","`layers.LAYER_PARAMS` (79 parameters of the layers of the retina"),
("section 12.2) and `bed_params.PARAMS` (419 parameters of the beds, section 12.5, 252 of them of","section 12.2) and `bed_params.PARAMS` (421 parameters of the beds, section 12.5, 254 of them of"),
("A specification can thus set 662 parameters of the","A specification can thus set 665 parameters of the"),
("| `retina/bed_params.py` | the 419 parameters of the beds (12.5) |","| `retina/bed_params.py` | the 421 parameters of the beds (12.5) |"),
("**Parameters.** `LAYER_PARAMS` has 78 parameters, 193 numbers in all,","**Parameters.** `LAYER_PARAMS` has 79 parameters, 194 numbers in all,"),
("`bed_params.PARAMS` has 419 parameters, 536 numbers in all,","`bed_params.PARAMS` has 421 parameters, 539 numbers in all,"),
("(`tests/reference/params.json`, 419, and `layer_params.json`, 78)","(`tests/reference/params.json`, 421, and `layer_params.json`, 79)"),
])
edit("README.rst",[("``retinal_vasculature.capillaries`` (419 parameters of the beds:","``retinal_vasculature.capillaries`` (421 parameters of the beds:"),("``bed_params`` (the 419 parameters of the beds)","``bed_params`` (the 421 parameters of the beds)")])
