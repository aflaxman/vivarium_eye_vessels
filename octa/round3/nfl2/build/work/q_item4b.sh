#!/bin/bash
# item 4, second batch of PROBES (frozen copy proto_v9): the two halves of (c) apart, and the candidate combination
B=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/nfl2/build
cd $B
export PROTO=$B/work/steps/proto_v9
./work/q_exp.sh c1 '{"join_shift": [0.02, 0.06]}'
./work/q_exp.sh c2 '{"join_spacing": "hashed"}'
./work/q_exp.sh c3 '{"join_shift": [0.0, 0.04]}'
echo "$(date -u +%H:%M:%S) q_item4b done"
