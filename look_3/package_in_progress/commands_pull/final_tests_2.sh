#!/bin/bash
# final_tests_2.sh OUT: what final_tests.sh left out: the README of a data set with every preset, the pinned parameters of the reference, the report of the
# beds and the shipped specification.
W=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/package_v2/pull/work
f() { for n in "$@"; do echo -n "tests/test_$n.py "; done; }
{
date -u
$W/t.sh --tb=short $(f octa_dataset) -k "readme or every_preset or side_trees or parameters"
date -u
$W/t.sh --tb=short $(f reference_prototype shipped_specifications)
date -u
$W/t.sh --tb=short $(f vnv_capillary_report)
date -u
} > $1 2>&1
