#!/bin/bash
# v6 = v5 + (1) the root of a tie lies on the head, (2) a link is not laid through a tie, (3) the tie of a bare tip is not laid
# through a vessel of another bed, a link or a tie. Frozen copy work/steps/proto_v6. Disc fields first.
B=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/nfl2/build
cd $B
export PROTO=$B/work/steps/proto_v6
FIELDS=disc ./work/q_dev.sh v6
./work/q_measure.sh v6 wiring through head saved
echo "$(date -u +%H:%M:%S) q_v6 disc done"
