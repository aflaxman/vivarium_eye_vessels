#!/bin/bash
# The fields the judge builds himself, one after the other. Resumable: a field that is there is skipped.
#   queue_builds.sh DESIGN [DESIGN ...]
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
B=$HERE/build.sh
for design in "$@"; do
  M=""; [ "$design" = units ] && M="--margin 0.6"      # units' own make_networks used 0.6; the others their default
  # 1. the delivered 3 mm field of eye 6001 again (does the copy rebuild it?), and once more under another hash seed
  $B $design 6001 3.0 6001_fovea3 $M
  HASHSEED=4242 $B $design 6001 3.0 6001_fovea3_hash4242 $M
  # 2. the window at 2 mm nasal in eight eyes: 4 mm at (0.5, 0)
  for seed in 6001 6002 6003 6004 6005 6006 6007 6008; do $B $design $seed 4.0 ${seed}_m4 --centre 0.5 0.0 $M; done
  # 3. eyes the designer never built
  for seed in 6101 6102 6103 6104; do $B $design $seed 3.0 ${seed}_fovea3 $M; done
  $B $design 6101 6.0 6101_fovea6 $M
  $B $design 6001 6.0 6001_fovea6 $M
  # 4. units delivered no networks of these eyes: its 3 mm fields
  if [ "$design" = units ]; then for seed in 6002 6003 6004 6005 6006 6007 6008; do $B $design $seed 3.0 ${seed}_fovea3 $M; done; fi
done
echo "$(date -u +%H:%M:%S) queue done: $*"
