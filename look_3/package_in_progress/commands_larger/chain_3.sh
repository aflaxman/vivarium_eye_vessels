#!/bin/bash
# the mutants of the bends once more, now that the test of a forest runs; then the rehearsal with other numbers for the files of tests that take longer
H=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/package_v2/larger/work
/opt/vev/bin/python -B $H/mutants.py "branches of the filling leave another at their places" "a branch of the filling looks at the first steps of its host" \
  "a branch leaves on the inner side of a bend" "a place far off costs nothing" "small branches leave a drawn vessel at their places" \
  "branches of the filling leave a drawn vessel at their places" "a branch looks for a bend any number of steps away" > $H/out/mutants_3.txt 2>&1
$H/rehearsal_more.sh $H/out/rehearsal_more.txt
