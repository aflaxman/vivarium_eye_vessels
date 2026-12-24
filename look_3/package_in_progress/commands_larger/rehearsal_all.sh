#!/bin/bash
# rehearsal_all.sh OUT: whether other numbers can be set, those of the vessels and those of the camera, without a test that fails but for the pin of the small field.
# A copy of the tree in /dev/shm gets other values of 53 numbers of the trees, the drawn vessels, the lines, the deeper beds, the crowns and the layers
# (d/set_numbers.py) and of 18 of the preset (e/set_anew.py other_camera.json); then the tests that could hold a number of look are run on the copy.
H=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/package_v2/larger/work
WT=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole
C=/dev/shm/larger_f/rehearsal
rm -rf $C; mkdir -p $C /dev/shm/larger_f/tmp
(cd $WT && for f in $(ls -A | grep -v '^\.git$'); do cp -r $f $C/; done)
{
date -u
$H/run.sh rehearsal $H/d/set_numbers.py \
  side_tree_every=0.31 side_tree_every_branch=0.44 side_tree_law=2.45 side_tree_widest=5.1 side_tree_end_lumen=1.03 side_tree_farthest=1.35 side_tree_keep_um=18.6 \
  side_tree_taper_um=20.0,31.0 side_tree_meander_um=11.0 side_tree_away=0.10 side_tree_away_mm=1.8,3.4 side_tree_of_wall=0.76 side_tree_ring_broken=0.21 side_tree_longest=0.28 \
  line_amount=1.09 line_between=0.025,0.135 line_uneven=0.37 line_lumen=1.03 line_steer=4.1 line_tip_mm=0.08 line_dive_every=0.4 line_sight=0.58 line_edge_mm=0.1 line_left_out=0.03 \
  middle_line_amount=1.21 middle_level_um=6.0 middle_line_lean=0.9 \
  deep_line_amount=1.31 deep_line_uneven=0.23 deep_line_steer=2.1 deep_line_lumen=1.01 deep_line_lumen_sd=0.24 deep_line_sight=0.85 deep_edge_farther=0.05 deep_edge_rough=0.03 deep_patch_sd=0.13 \
  crown_arms=5,9 crown_long=0.25 crown_longest=0.45 crown_trunks=0.5 crown_trunk=0.09,0.3 crown_clear=0.03 crown_free=0.04 crown_lumen=1.05 crown_venule=1.7 \
  side_tree_eddy=0.61 side_tree_eddy_mm=0.47 side_tree_eddy_every=0.83 side_tree_eddy_within=2.4 side_tree_bend_within=0.1 line_edge_calm=0.55 line_edge_calm_mm=0.31 deep_line_edge_calm=0.2 \
  icp_blend=1,31 --write 2>&1 | grep -v "^   "
$H/run.sh rehearsal $H/e/set_anew.py $H/other_camera.json --write --tree $C 2>&1 | head -40
/opt/vev/bin/black -q $C/src $C/tests
$H/run.sh rehearsal $H/d/set_numbers.py --check | tail -2
$H/run.sh rehearsal $H/d/counts_of_tests.py --write | tail -3
cd $C
export TMPDIR=/dev/shm/larger_f/tmp PYTHONPATH=$C/src
P="flock /dev/shm/larger_f/lock nice -n 10 /opt/vev/bin/python -B -m pytest -q -p no:cacheprovider --basetemp=/dev/shm/larger_f/tmp/pt_rehearsal --tb=short"
$P tests/test_retina_bed_params.py tests/test_retina_bed_modules.py tests/test_retina_side_trees.py tests/test_retina_lines.py tests/test_retina_crowns.py tests/test_retina_places.py tests/test_retina_fields.py tests/test_retina_wiring.py tests/test_retina_drawn_table.py tests/test_retina_layers.py tests/test_retina_capillaries_side_trees.py -k "not another_process and not wider_halo and not same_tissue" 2>&1
$P tests/test_octa_presets.py tests/test_octa_presets_noncommercial.py tests/test_octa_surfaces.py tests/test_octa_compose.py tests/test_octa_randomise.py tests/test_documents.py 2>&1
date -u
} > $1 2>&1
rm -rf $C
