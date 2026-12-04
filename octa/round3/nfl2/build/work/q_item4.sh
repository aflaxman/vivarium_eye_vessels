#!/bin/bash
# item 4 of the task: the probes of the ladder, each on eyes 6001, 6002, 6005 (3 mm at the fovea, 4 mm about (0.5, 0)), with the
# frozen copy work/steps/proto_v5 (v4 with the switch gap_end added; the same bed when no switch is set)
B=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/nfl2/build
cd $B
while pgrep -f q_v4.sh > /dev/null; do sleep 5; done
export PROTO=$B/work/steps/proto_v5
# the field that the half-changed file cost v4
F6_EYES=6001 FIELDS=f6 ./work/q_dev.sh v4
NETS=eye6001_6mm_fovea ./work/q_measure.sh v4 wiring saved
for region in field saved; do
  [ -f work/m/v4/same_6001_3in6_$region.json ] || ./work/run.sh jcode/same_tissue.py work/nets/v4/eye6001_3mm_fovea work/nets/v4/eye6001_6mm_fovea work/m/v4/same_6001_3in6_$region.json --region $region > work/m/v4/same_6001_3in6_$region.out 2>&1
done
./work/q_exp.sh base '{}'
./work/q_exp.sh a6 '{"wander_um": 6.0}'
./work/q_exp.sh a12 '{"wander_um": 12.0}'
./work/q_exp.sh bnone '{"wall_end": "none"}'
./work/q_exp.sh bshift '{"wall_end": "shift"}'
./work/q_exp.sh gjoin '{"gap_end": "join"}'
./work/q_exp.sh c '{"join_shift": [0.02, 0.06], "join_spacing": "hashed"}'
echo "$(date -u +%H:%M:%S) q_item4 done"
