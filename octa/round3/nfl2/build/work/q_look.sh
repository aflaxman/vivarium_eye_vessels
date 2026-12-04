#!/bin/bash
# q_look.sh NAME NFL_JSON [NAME NFL_JSON ...]: PROBES to look at: the 3 mm field of eye $EYE (default 6001) with parameters of the bed
# changed, built with the frozen copy $PROTO into work/nets/L_NAME, rendered (render_v1; Triton and PLEX Elite; two acquisitions)
# into pictures/renders as L_NAME_<eye>__<device>, then the tables deleted.
B=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/nfl2/build
cd $B
export PROTO=${PROTO:-$B/work/steps/proto_v9}
eye=${EYE:-6001}
while [ $# -ge 2 ]; do
  name=$1; nfl=$2; shift 2
  EYES=$eye FIELDS=f3 ./work/q_dev.sh L_$name "$nfl"
  MEM_KB=6000000 ./work/run.sh pictures/render_queue.py L_$name $eye >> work/q_look_render.log 2>&1
  echo "$(date -u +%H:%M:%S) L_$name rendered exit $?"
  rm -f work/nets/L_$name/*.parquet work/nets/L_$name/*.npz
done
echo "$(date -u +%H:%M:%S) q_look done"
