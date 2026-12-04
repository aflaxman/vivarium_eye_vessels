#!/bin/bash
# the constructed case, eye 6933: fields whose built box ends at the line that kills the deepest part found by the search
. $(dirname $0)/qlib.sh
A='{}'
probe c1_6933 461 6933 -2.0 1.0 2 "$A"; a4 c1_6933; same c1_6933 A_6933_6
probe c2_6933 462 6933 1.0 2.0 2 "$A"; a4 c2_6933; same c2_6933 A_6933_6
echo "q_c done $(date -u +%H:%M:%S)" >> $C/rec/build.out
