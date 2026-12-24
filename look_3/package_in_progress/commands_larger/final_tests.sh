#!/bin/bash
# final_tests.sh OUT: the tests of the files that were touched, the seams, the documents and the packaging, on the tree that is worked on; four groups,
# one process after the other; about an hour beside other jobs.
W=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/package_v2/larger/work
f() { for n in "$@"; do echo -n "tests/test_$n.py "; done; }
{
date -u
$W/t.sh --tb=short $(f retina_bed_params retina_bed_modules retina_tissue retina_layers retina_wiring retina_fields retina_places retina_drawn_table retina_side_trees retina_lines retina_crowns retina_capillaries retina_capillaries_side_trees)
date -u
$W/t.sh --tb=short $(f vasculature_component shipped_specifications reference_prototype vnv_capillary_report vnv_capillary_anatomy)
date -u
$W/t.sh --tb=short $(f octa_presets octa_presets_noncommercial octa_compose octa_surfaces octa_scene octa_package octa_acquire octa_labels octa_dataset vnv_octa_measures)
date -u
$W/t.sh --tb=short $(f documents packaging)
date -u
} > $1 2>&1
