#!/bin/bash
# The builds of the design "fitted" and the reach builds by margin (fitted, units), behind the lock like everything else.
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"
"$HERE/queue_builds.sh" fitted
"$HERE/build.sh" fitted 6102 6.0 6102_fovea6
"$HERE/queue_reach_margin.sh" fitted field.BUILD_PAD
"$HERE/queue_reach_margin.sh" units
echo "$(date -u +%H:%M:%S) fitted builds done"
