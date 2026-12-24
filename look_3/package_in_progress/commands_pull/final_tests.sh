#!/bin/bash
# final_tests.sh OUT: the tests of the files that were touched, the seams, the documents and the packaging, on the tree that is worked on; four groups, one
# process after the other.
W=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/package_v2/pull/work
f() { for n in "$@"; do echo -n "tests/test_$n.py "; done; }
{
date -u
$W/t.sh --tb=short $(f documents packaging retina_bed_params retina_bed_modules retina_capillaries_corners retina_lines retina_interchange octa_presets)
date -u
$W/t.sh --tb=short $(f retina_capillaries retina_capillaries_flow retina_capillaries_side_trees)
date -u
$W/t.sh --tb=short $(f vasculature_component vnv_octa_measures)
date -u
$W/t.sh --tb=short $(f octa_presets_noncommercial octa_package)
date -u
} > $1 2>&1
