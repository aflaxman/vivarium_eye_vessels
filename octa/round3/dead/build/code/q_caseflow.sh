#!/bin/bash
# every case of work/cases.json in a 3 mm field about its own middle, built with the mended copy under one policy of joins, with the judge's solve
# usage: q_caseflow.sh POLICY [more JSON parameters, e.g. '"join_every":0.2']
source "$(dirname "${BASH_SOURCE[0]}")/env.sh"
pol=$1; extra=${2:+,$2}; tag=${3:-$pol}
mkdir -p $B/caseflow $B/tmpnet
while read eye cx cy x0 y0 x1 y1 name; do
  out=$B/caseflow/${tag}_e${eye}_${name}
  [ -e $out.look.json ] && continue
  run1 proto $B/code/cand.py $eye $cx $cy 3 $out.json --params "{\"bed0\":\"none\",\"dead_wide\":\"join\",\"join_policy\":\"$pol\"$extra}" --keep $B/tmpnet/cf_$$ > $out.out 2>&1
  run1 proto0 $B/code/look_mended.py $B/tmpnet/cf_$$ $out.png --flow --json $out.look.json --box $(echo "$x0 - 0.3" | bc -l) $(echo "$y0 - 0.3" | bc -l) $(echo "$x1 + 0.3" | bc -l) $(echo "$y1 + 0.3" | bc -l) >> $out.out 2>&1
  rm -f $B/tmpnet/cf_$$*
done < $B/work/cases.list
echo "$(date -u +%H:%M:%S) caseflow $tag done" >> $B/work/caseflow.log
