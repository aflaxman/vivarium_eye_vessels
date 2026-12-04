#!/bin/bash
# PROBE: the 6 mm field of eye 6701 without the bed (length asked 0): is the island of the superficial bed the pattern's own?
B=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/nfl2/build
cd $B
export PROTO=$B/work/steps/proto_final2
./work/one.sh $B/work/nets/fin_nobed6701 eye6701_6mm_fovea 6701 6.0 --nfl '{"length": 0.0}'
NETS=eye6701_6mm_fovea ./work/q_measure.sh fin_nobed6701 wiring
rm -f $B/work/nets/fin_nobed6701/eye6701_6mm_fovea_nodes.parquet $B/work/nets/fin_nobed6701/eye6701_6mm_fovea_segments.parquet $B/work/nets/fin_nobed6701/eye6701_6mm_fovea_layers.npz
echo "$(date -u +%H:%M:%S) q_6701 done"
