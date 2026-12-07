#!/bin/bash
# One process at a time, each under nice, an address limit and a timeout. Simulated prototypes only.
A=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/spec_truth/attack_numbers
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad
export PYTHONPATH=$S/wt/octa_base/src PYTHONDONTWRITEBYTECODE=1
PY="/opt/vev/bin/python -B $A/probe_numbers.py"
one() {  # name, then the arguments of the probe
  name=$1; shift
  ( ulimit -v 4000000; nice -n 15 /opt/vev/bin/python -B $A/timed.py $A/$name.time.json timeout 600 $PY "$@" > $A/$name.log 2> $A/$name.err )
  echo "$(date -u +%H:%M:%S) $name exit $?" >> $A/run_all.log
}
one cost_eye6001_plex_3mm_first cost eye6001 plex_3mm $A/cost_eye6001_plex_3mm_first.json $A/run_first
one check_eye6001_plex_3mm check eye6001 plex_3mm $A/check_eye6001_plex_3mm.json $A/run_second
one union_eye6001_plex_3mm union eye6001 plex_3mm $A/union_eye6001_plex_3mm.json
one big_500x12um big $S/three_d/spec_truth/design_rule/tubes_eye6001_field.npz 500 12.0 $A/big_500x12um.json
one check_eye6005_plex_3mm check eye6005 plex_3mm $A/check_eye6005_plex_3mm.json
for e in 6002 6003 6004 6006; do one check_eye${e}_plex_3mm check eye$e plex_3mm $A/check_eye${e}_plex_3mm.json; done
one union_eye6005_plex_3mm union eye6005 plex_3mm $A/union_eye6005_plex_3mm.json
one cost_eye6001_plex_3mm_third cost eye6001 plex_3mm $A/cost_eye6001_plex_3mm_third.json
echo "$(date -u +%H:%M:%S) all done" >> $A/run_all.log
