#!/bin/bash
# point 3, second part: smaller halos (how far the order reaches), a fresh eye, and the sentence about 'revive'
. $(dirname $0)/qlib.sh
waitfor "q_p3 done"
A='{}'
probe A_6931_3_h03 451 6931 0 0 3 "$A" 0.3; a4 A_6931_3_h03; same A_6931_3 A_6931_3_h03; drop A_6931_3_h03
probe A_6931_3_h00 452 6931 0 0 3 "$A" 0.0; a4 A_6931_3_h00; same A_6931_3 A_6931_3_h00; drop A_6931_3_h00
drop A_6931_3
# the sentence about revive: a low bound so that parts are left standing, the bed with revive off and on
probe rv_off_6929_3 453 6929 0 0 3 '{"dead_wide_reach": 0.2}'
probe rv_on_6929_3 454 6929 0 0 3 '{"dead_wide_reach": 0.2, "nfl": {"revive": true}}'
# a fresh eye
( flock $C/rec/.lock $C/py.sh $C/proto/grow.py 7122 ) >> $C/rec/build.out 2>&1
probe A_7122_3 455 7122 0 0 3 "$A"; a4 A_7122_3; dropdump A_7122_3
probe A_7122_6 456 7122 0 0 6 "$A"; a4 A_7122_6; same A_7122_3 A_7122_6; drop A_7122_3; drop A_7122_6
echo "q_p3b done $(date -u +%H:%M:%S)" >> $C/rec/build.out
