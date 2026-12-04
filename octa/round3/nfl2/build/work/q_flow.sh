#!/bin/bash
# q_flow.sh NAME NFL_JSON [NAME NFL_JSON ...]: PROBES for item 5 (the still tenth): the 3 mm fields of eyes $EYES (default 6001 6002
# 6005) with parameters of the bed changed, built with the frozen copy $PROTO into work/nets/F_NAME; judge B's solve with the
# specification's boundary conditions (jcode/flow_solve.py, unchanged) into work/m/F_NAME; then the tables deleted.
B=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/nfl2/build
cd $B
export PROTO=${PROTO:-$B/work/steps/proto_v9}
export EYES=${EYES:-6001 6002 6005}
while [ $# -ge 2 ]; do
  name=$1; nfl=$2; shift 2
  FIELDS=f3 ./work/q_dev.sh F_$name "$nfl"
  ./work/q_measure.sh F_$name flow
  rm -f work/nets/F_$name/*.parquet work/nets/F_$name/*.npz work/m/F_$name/*.npz
done
echo "$(date -u +%H:%M:%S) q_flow done"
