#!/bin/bash
# Fields of eye 6001 built with less tissue round what is saved (a smaller halo), to see how far a missing surrounding reaches.
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
for design in "$@"; do
  for halo in 0.0 0.3 0.6; do
    $HERE/build.sh $design 6001 3.0 6001_fovea3_halo$halo --halo $halo
  done
done
echo "$(date -u +%H:%M:%S) reach queue done: $*"
