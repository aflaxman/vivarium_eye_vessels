#!/bin/bash
# After the first queue: two more probes, one process at a time, under nice, an address limit and a timeout.
A=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/spec_truth/attack_numbers
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad
export PYTHONPATH=$S/wt/octa_base/src PYTHONDONTWRITEBYTECODE=1
until grep -q "all done" $A/run_all.log; do sleep 3; done
one() {
  name=$1; shift
  ( ulimit -v 4000000; nice -n 15 /opt/vev/bin/python -B $A/timed.py $A/$name.time.json timeout 600 /opt/vev/bin/python -B $A/probe_more.py "$@" > $A/$name.log 2> $A/$name.err )
  echo "$(date -u +%H:%M:%S) $name exit $?" >> $A/run_more.log
}
one corner corner $A/corner.json
one alone_500x12um alone $S/three_d/spec_truth/design_rule/tubes_eye6001_field.npz 500 12.0 $A/alone_500x12um.json
echo "$(date -u +%H:%M:%S) all done" >> $A/run_more.log
