#!/bin/bash
# PROBE: how far outside the head the root of a tie may lie (0, 0.06, 0.18 mm), disc fields of eyes 6002 and 6003, frozen copy proto_v8
B=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/nfl2/build
cd $B
export PROTO=$B/work/steps/proto_v8
for v in 0.0 0.06 0.18; do
  tag=p_root_$v
  DISC_EYES="6002 6003" FIELDS=disc ./work/q_dev.sh $tag "{\"tie_root_beyond\": $v}"
  ./work/q_measure.sh $tag wiring through head
  rm -f work/nets/$tag/*.parquet work/nets/$tag/*.npz
done
echo "$(date -u +%H:%M:%S) q_root done"
