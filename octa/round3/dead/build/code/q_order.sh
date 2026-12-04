#!/bin/bash
# 11:17. Does blood run in what round 1's bed 0 carried? The delivered network of the 4 mm field, the judge's solve on it, and by themselves the pieces
# that are gone when bed 0 is out of the graph of the removal (the pieces that "the order" takes).
source "$(dirname "${BASH_SOURCE[0]}")/env.sh"
mkdir -p $B/order
for eye in 6003 6005 6001 6006 6911 6002; do
  [ -e $B/order/e${eye}_m4.json ] || run1 proto $B/code/cand.py $eye 0.5 0 4 $B/order/e${eye}_m4.json --params '{"bed0": "before", "dead_wide": "leave"}' --mark-missing-in '{"dead_wide": "leave"}' --flow --no-judge > $B/order/e${eye}_m4.out 2>&1
done
echo "$(date -u +%H:%M:%S) order queue done" >> $B/work/rules.log
