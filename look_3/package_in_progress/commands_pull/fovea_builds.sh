#!/bin/bash
# fields of 1 mm at the fovea of some eyes, on the tree with the patches as they are: what the rules do about the avascular zone
W=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/package_v2/pull/work
for e in "$@"; do $W/run.sh patched $W/build_a_field.py $e 0 0 1.0 side_tree_pull_um=16 line_lumen_along=0.15 line_lumen_tie=0.7 --with-its-fields --as fovea_$e; done
date -u
