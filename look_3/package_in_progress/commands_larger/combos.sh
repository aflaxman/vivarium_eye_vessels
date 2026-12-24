#!/bin/bash
# eddies_of_eyes.py for turns, widths and spacings with a usual shear of 2.0, 2.5 and 3.0
H=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/package_v2/larger/work
for one in "1.5 0.42 0.85" "0.75 0.42 0.425" "0.75 0.9 0.9" "1.5 0.42 0.68" "0.75 0.42 0.34" "1.0 0.6 0.65" "1.5 0.5 0.67" "0.75 0.42 0.283"; do
  set -- $one
  echo "== eddy $1 mm $2 every $3: usual shear $(/opt/vev/bin/python -c "import sys; a, b, c = map(float, sys.argv[1:]); print(round(a * b / c * 2.6936, 2))" $1 $2 $3)"
  $H/run.sh wt $H/eddies_of_eyes.py side_tree_eddy=$1 side_tree_eddy_mm=$2 side_tree_eddy_every=$3
done
echo END $(date -u)
