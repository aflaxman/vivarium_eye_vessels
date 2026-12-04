#!/bin/bash
# After the other queues: the bed generator as specified for the five other eyes, quick tables (for a paired comparison).
M=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/branches
H=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/harness
while pgrep -f "queue_final.sh|queue_checks.sh|queue_probes.sh|queue_reach.sh" > /dev/null; do sleep 5; done
cd $H
for s in 6002 6003 6004 6101 6102; do
  echo "$(date -u +%H:%M:%S) as specified, eye $s"
  [ -f $M/work/out/specquick_$s.json ] || { ./py.sh build_field.py work/bed_proto/proto $s 0 0 3 $M/work/nets/spec_eye${s}_3mm 2>&1 | tail -1 | cut -c150-330; ./py.sh measure.py $M/work/nets/spec_eye${s}_3mm --quick --name specquick_$s --out $M/work/out 2>&1 | tail -1 | cut -c1-80; rm -f $M/work/nets/spec_eye${s}_3mm*; }
done
echo "$(date -u +%H:%M:%S) done"
