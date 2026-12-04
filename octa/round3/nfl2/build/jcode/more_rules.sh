#!/bin/bash
# The comparisons of fitted and units that follow their builds: reach by margin, fields with another centre.
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
until grep -q "fitted builds done" "$J/work/fitted_builds.out"; do sleep 15; done
"$HERE/queue_reach_compare.sh" fitted units
"$HERE/queue_same_shifted.sh" fitted units
echo "$(date -u +%H:%M:%S) more rules done"
