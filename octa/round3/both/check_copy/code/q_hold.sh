#!/bin/bash
# point 2: the probe switched to be each of the three stages, on fields that the judging stage did not use
. $(dirname $0)/qlib.sh
D='{"bed0": "before", "dead_wide": "leave"}'
N='{"bed0": "none"}'
M='{"bed0": "mended", "bed0_order": "after", "dead_wide": "leave", "nfl": {"revive": true}}'
build hold_D_6003_3 411 6003 0 0 3 "$D"
build hold_N_6002_3 412 6002 0 0 3 "$N"
build hold_M_6004_3 413 6004 0 0 3 "$M"
build hold_D_6007_3 414 6007 0 0 3 "$D"
build hold_N_6001_6 415 6001 0 0 6 "$N"
build hold_M_6001_disc 416 6001 disc 0 4.5 "$M"
# the two 'stays' lines with no flagged piece: the other value of bed0_in_graph must give the same bytes
build hold_Dmaygo_6003_3 417 6003 0 0 3 '{"bed0": "before", "dead_wide": "leave", "bed0_in_graph": "may_go"}'
build hold_Nmaygo_6002_3 418 6002 0 0 3 '{"bed0": "none", "bed0_in_graph": "may_go"}'
echo "q_hold done $(date -u +%H:%M:%S)" >> $C/rec/build.out
