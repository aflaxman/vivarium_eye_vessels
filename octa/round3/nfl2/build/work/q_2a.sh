#!/bin/bash
# step 2a: the predecessor's code with the wall asked in space and nothing else changed: the eight macular 3 mm fields
# (must have the bytes of the predecessor's delivered networks), the 6 mm field of eye 6001, the four disc fields
B=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/nfl2/build
export PROTO=$B/work/steps/proto_2a_wall_in_space
D=$B/work/nets/s2a
for e in 6001 6002 6003 6004 6005 6006 6007 6008; do HASHSEED=$e $B/work/build.sh $D eye${e}_3mm_fovea $e 3.0; done
HASHSEED=11 $B/work/build.sh $D eye6001_4p5mm_disc 6001 4.5 --centre 4.379850336481855 0.5168442525091866
HASHSEED=12 $B/work/build.sh $D eye6002_4p5mm_disc 6002 4.5 --centre 4.583872236645949 0.6728996794113589
HASHSEED=13 $B/work/build.sh $D eye6003_4p5mm_disc 6003 4.5 --centre 4.499662133820238 0.1583319890965607
HASHSEED=14 $B/work/build.sh $D eye6004_4p5mm_disc 6004 4.5 --centre 5.151671635863851 1.02
HASHSEED=15 $B/work/build.sh $D eye6001_6mm_fovea 6001 6.0
echo "$(date -u +%H:%M:%S) q_2a done"
