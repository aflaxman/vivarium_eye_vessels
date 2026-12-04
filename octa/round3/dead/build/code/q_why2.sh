#!/bin/bash
# task 2, the cases: every distinct branch of work/cases.json in a 2 mm field about its own middle, records open, and built three more times with one step changed
source "$(dirname "${BASH_SOURCE[0]}")/env.sh"
mkdir -p $B/why2
$PY - <<PYEOF > $B/work/cases.list
import json
for c in json.load(open("$B/work/cases.json")):
    b = c["box"]
    print(c["eye"], c["cx"], c["cy"], f"{b[0]-0.01:.3f} {b[1]-0.01:.3f} {b[2]+0.01:.3f} {b[3]+0.01:.3f}", f"x{int(round(100*c['cx']))}y{int(round(100*c['cy']))}".replace("-", "m"))
PYEOF
while read eye cx cy x0 y0 x1 y1 tag; do
  [ -e $B/why2/e${eye}_${tag}.json ] && continue
  t0=$(date +%s)
  run1 proto0 $B/code/why.py $eye $cx $cy 2.0 $B/why2 --tag $tag --box $x0 $y0 $x1 $y1 --counter > $B/work/why2_e${eye}_${tag}.out 2>&1
  echo "$(date -u +%H:%M:%S) why2 e${eye}_${tag} rc=$? $(( $(date +%s) - t0 )) s" >> $B/work/why.log
done < $B/work/cases.list
echo "$(date -u +%H:%M:%S) why2 queue done" >> $B/work/why.log
