#!/bin/bash
# After all other queues: the rule test of the bed generator as specified on the two eyes not tuned on, to see whose the
# differing pieces of the nerve fibre bed in the margin are.
M=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/branches
H=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/harness
while pgrep -f "queue_final.sh|queue_checks.sh|queue_probes.sh|queue_reach.sh|queue_spec.sh" > /dev/null; do sleep 5; done
cd $H
for s in 6101 6102; do
  echo "$(date -u +%H:%M:%S) rule test of the bed generator as specified, eye $s"
  [ -f $M/work/out/specrules_$s.json ] || ./py.sh rules.py --builder "./py.sh build_field.py work/bed_proto/proto {seed} {cx} {cy} {side} {prefix}" --seed $s --work $M/work/rules_work_spec --out $M/work/out/specrules_$s.json 2>&1 | tail -4
done
echo "$(date -u +%H:%M:%S) done"
