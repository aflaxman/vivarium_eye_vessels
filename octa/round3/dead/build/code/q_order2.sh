#!/bin/bash
# 11:20. (1) Eye 6911, delivered 4 mm field: the solve, with ALL that the mended copy lacks marked (what the order takes and the two wide parts).
# (2) The other order: round 1's bed 0 laid before the removal and staying in its graph, with the bound of 1.0 mm ({"bed0": "before"} on the frozen
#     copy): what is left, the judge's rows; eyes 6911 (4 mm) and 6904 (6 mm), the two eyes with the largest wide parts, and 6003 at the disc.
source "$(dirname "${BASH_SOURCE[0]}")/env.sh"
mkdir -p $B/order
[ -e $B/order/e6911_m4_all.json ] || run1 proto $B/code/cand.py 6911 0.5 0 4 $B/order/e6911_m4_all.json --params '{"bed0": "before", "dead_wide": "leave"}' --mark-missing-in '{}' --flow --no-judge > $B/order/e6911_m4_all.out 2>&1
[ -e $B/order/bedfirst_e6911_m4.json ] || run1 proto $B/code/cand.py 6911 0.5 0 4 $B/order/bedfirst_e6911_m4.json --params '{"bed0": "before"}' --flow > $B/order/bedfirst_e6911_m4.out 2>&1
[ -e $B/order/bedfirst_e6904_f6.json ] || run1 proto $B/code/cand.py 6904 0 0 6 $B/order/bedfirst_e6904_f6.json --params '{"bed0": "before"}' > $B/order/bedfirst_e6904_f6.out 2>&1
[ -e $B/order/bedfirst_e6003_d45.json ] || run1 proto $B/code/cand.py 6003 0 0 4.5 $B/order/bedfirst_e6003_d45.json --disc --params '{"bed0": "before"}' > $B/order/bedfirst_e6003_d45.out 2>&1
echo "$(date -u +%H:%M:%S) order2 queue done" >> $B/work/rules.log
