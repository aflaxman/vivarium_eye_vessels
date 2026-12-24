#!/bin/bash
# one after the other: the mutant that no test had held, now that there is one; the rehearsal with other numbers
H=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/package_v2/larger/work
/opt/vev/bin/python -B $H/mutants.py "the change is asked where the eddies did not bring a place" > $H/out/mutants_2.txt 2>&1
$H/rehearsal_all.sh $H/out/rehearsal_all.txt
