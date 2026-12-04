#!/bin/bash
# q_exp.sh TAG NFL_JSON: a PROBE of the bed with parameters changed (never a model): the 3 mm field at the fovea and the 4 mm field
# about (0.5, 0) of the eyes $EYES (default 6001 6002 6005), built into work/nets/x_TAG, measured into work/m/x_TAG (the rows of
# the bed, its ends, the window at 2 mm nasal), and the tables and layer files deleted after measuring (the records stay).
B=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/nfl2/build
tag=x_$1; nfl=$2
export EYES=${EYES:-6001 6002 6005}
FIELDS="f3 f4" $B/work/q_dev.sh $tag "$nfl"
$B/work/q_measure.sh $tag bed ends nasal ${MORE}
[ -n "$KEEP" ] || rm -f $B/work/nets/$tag/*.parquet $B/work/nets/$tag/*.npz
echo "$(date -u +%H:%M:%S) q_exp $tag done"
