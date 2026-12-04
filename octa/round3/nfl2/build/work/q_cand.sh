#!/bin/bash
# the candidate: wander 12 um, a join at a gap end, joins that land 0 to 40 um along; PROBE on eyes 6001, 6002, 6005 (frozen v10)
B=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/nfl2/build
cd $B
export PROTO=$B/work/steps/proto_v10
C='{"wander_um": 12.0, "gap_end": "join", "join_shift": [0.0, 0.04]}'
./work/q_exp.sh cand "$C"
./work/q_flow.sh cand "$C"
./work/q_look.sh cand "$C"
echo "$(date -u +%H:%M:%S) q_cand done"
