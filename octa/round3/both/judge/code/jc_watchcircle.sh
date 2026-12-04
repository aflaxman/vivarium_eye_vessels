#!/bin/bash
# (second agent) when the 6 mm field of eye 6803 of the break tries stands (G, then A), measure the largest hole of its superficial bed with jc_owncircle.py (my own check)
J=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/both/judge
for st in G A; do
  out=$J/rec/break/owncircle_${st}_e6803_f6.txt
  [ -s "$out" ] && continue
  n=0
  while [ ! -s "$J/rec/break/${st}_e6803_f6c.build.json" ] || [ ! -f "$J/nets/x/${st}_e6803_f6c_segments.parquet" ]; do sleep 5; n=$((n+1)); [ $n -gt 900 ] && exit 0; done
  ( ulimit -v 4000000; flock "$J/work/.lock" timeout 600 "$J/py.sh" "$J/code/jc_owncircle.py" -3 -3 3 3 $st=$J/nets/x/${st}_e6803_f6c ) > "$out.tmp" 2>&1 && mv "$out.tmp" "$out"
done
