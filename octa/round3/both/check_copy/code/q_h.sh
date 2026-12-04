#!/bin/bash
# rule A3, how far the order reaches: the same field with NO halo against the default, bed by bed (three eyes)
. $(dirname $0)/qlib.sh
A='{}'
for e in 6931 6802 6929; do
  plain R_${e}_3 47$((e % 10)) $e 0 0 3 "$A"
  plain R_${e}_3_h00 48$((e % 10)) $e 0 0 3 "$A" 0.0
  same R_${e}_3 R_${e}_3_h00
  plain R_${e}_3_h03 49$((e % 10)) $e 0 0 3 "$A" 0.3
  same R_${e}_3 R_${e}_3_h03
  drop R_${e}_3; drop R_${e}_3_h00; drop R_${e}_3_h03
done
echo "q_h done $(date -u +%H:%M:%S)" >> $C/rec/build.out
