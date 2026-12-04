#!/bin/bash
# points 1 and 4: the probe's own lines under order first (hooks), and what rules order F out
. $(dirname $0)/qlib.sh
A='{}'
F='{"bed0_order": "first"}'
G='{"bed0_order": "first", "bed0_in_graph": "may_go"}'
probe p1_F_6929_3 421 6929 0 0 3 "$F"; a4 p1_F_6929_3 --solve
probe p1_G_6929_3 422 6929 0 0 3 "$G"; a4 p1_G_6929_3 --solve
probe p1_A_6929_3 423 6929 0 0 3 "$A"; a4 p1_A_6929_3 --solve
probe p4_F_6803_3 424 6803 0 0 3 "$F"; a4 p4_F_6803_3
probe p4_F_6701_6 425 6701 0 0 6 "$F"; a4 p4_F_6701_6
probe p4_F_6928_m4 426 6928 0.5 0 4 "$F"; a4 p4_F_6928_m4
probe p4_A_6701_3 427 6701 0 0 3 "$A"; a4 p4_A_6701_3
probe p1_G_6930_disc 428 6930 disc 0 4.5 "$G"; a4 p1_G_6930_disc
echo "q_p14 done $(date -u +%H:%M:%S)" >> $C/rec/build.out
