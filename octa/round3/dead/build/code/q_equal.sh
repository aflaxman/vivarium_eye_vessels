#!/bin/bash
# the mended copy's removal (wire._decide, "remove", bound 1.0 mm) against the prototype's own function with its bound set to 1.0 mm (wire._no_blood): the same network?
source "$(dirname "${BASH_SOURCE[0]}")/env.sh"
R=$B/rules; T=$B/tmpnet
for f in "6911 0.5 0 4 m4" "6002 0 0 3 f3" "6904 3.33 -0.82 3 c3"; do
  set -- $f
  [ -e $R/equal_e$1_$5.txt ] && continue
  run1 proto $B/code/cand.py $1 $2 $3 $4 $R/equal_e$1_$5_frozen.json --no-judge --keep $T/eq_a > /dev/null 2>&1
  run1 proto $B/code/cand.py $1 $2 $3 $4 $R/equal_e$1_$5_proto_rule.json --params '{"dead_wide":"leave","prune_reach":1.0}' --no-judge --keep $T/eq_b > /dev/null 2>&1
  run1 proto $B/code/same_bytes.py $T/eq_a $T/eq_b > $R/equal_e$1_$5.txt 2>&1
  rm -f $T/eq_a* $T/eq_b*
done
echo "$(date -u +%H:%M:%S) equal done" >> $B/work/rules.log
