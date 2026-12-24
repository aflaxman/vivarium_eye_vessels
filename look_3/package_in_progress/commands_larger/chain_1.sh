#!/bin/bash
# one after the other: the three rules at 0 against the code of before; the six older presets on the tree as it was found and as it is
H=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/package_v2/larger/work
$H/field_with_0.sh > $H/out/field_with_0.txt 2>&1
for t in found wt; do
  T=/dev/shm/larger_f/found
  $H/run.sh $t $H/e/six_as_before.py $T /dev/shm/larger_f/camera/six_$t.json
done > $H/out/six_as_before.txt 2>&1
cmp /dev/shm/larger_f/camera/six_found.json /dev/shm/larger_f/camera/six_wt.json >> $H/out/six_as_before.txt 2>&1 && echo "no entry differs" >> $H/out/six_as_before.txt
date -u >> $H/out/six_as_before.txt
