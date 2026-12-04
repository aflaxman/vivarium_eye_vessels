#!/bin/bash
# For a prototype without a halo parameter: the 3 mm field of eye 6001 saved with a smaller margin (so that less
# tissue is built round the field), and, where the tissue built beyond what is saved is a constant of the code,
# with that constant at 0. Compared with the default build by queue_rules.sh over what the smaller build saves.
#   queue_reach_margin.sh DESIGN [MODULE.NAME ...]
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
design=$1; shift
for margin in 0.0 0.3; do
  "$HERE/build.sh" "$design" 6001 3.0 6001_fovea3_margin$margin --margin $margin
done
M=""; [ "$design" = units ] && M="--margin 0.6"
for constant in "$@"; do
  "$HERE/build.sh" "$design" 6001 3.0 6001_fovea3_${constant##*.}0 $M --set "$constant=0.0"
done
echo "$(date -u +%H:%M:%S) reach by margin queue done: $design $*"
