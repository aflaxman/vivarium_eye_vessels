#!/bin/bash
# the 3 mm field of eye 6001 in two fresh processes, one after the other
. "$(dirname "$0")/env.sh"
cd "$REVIEW/work"
date -u
$PY "$REVIEW/run/build_field.py" "$REVIEW/work/ref/p1_eye6001_3mm" 6001 3.0 2>&1
date -u
$PY "$REVIEW/run/build_field.py" "$REVIEW/work/ref/p2_eye6001_3mm" 6001 3.0 2>&1
date -u
