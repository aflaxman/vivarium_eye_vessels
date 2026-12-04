#!/bin/bash
# (second agent) the second judge's rows on the 6 mm field of eye 6803 of the break tries, when it stands (G, then A)
J=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/both/judge
for st in G A; do
  out=$J/rec/break/${st}_e6803_f6c.rows.json
  [ -s "$out" ] && continue
  n=0
  while [ ! -s "$J/rec/break/${st}_e6803_f6c.build.json" ] || [ ! -f "$J/nets/x/${st}_e6803_f6c_segments.parquet" ]; do sleep 5; n=$((n+1)); [ $n -gt 900 ] && exit 0; done
  ( ulimit -v 4000000; PROTO=$J/code_b flock "$J/work/.lock" timeout 600 "$J/py.sh" "$J/code_d/jd_rows.py" "${st}_e6803_f6c" "$J/nets/x/${st}_e6803_f6c" "$out" ) >> "$J/work/more.log" 2>> "$J/work/more.err"
done
