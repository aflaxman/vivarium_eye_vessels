#!/bin/bash
# The second chain: one process at a time.
# 1. the test file of the engine of commit c632059 (copy in tests_pin/) against the patched copy, and against the
#    pinned engine as a control; 2. three more test files of that commit that enumerate the engine's parameters
#    (network, component, shipped specification) against the patched copy; 3. the package's report on the
#    seeds 101 to 108, unchanged and best variant; 4. the drawings of both, pixel by pixel.
V=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/engine_verify
cd $V
say() { echo "$(date -u +%H:%M:%S) $*" >> $V/work/chain2.log; }
say "chain2 starts (pid $$)"
cd $V/tests_pin
[ -f $V/work/tests_engine_patched.log ] || { ../pyv.sh -m pytest test_retina_engine.py -q -rA -p no:cacheprovider --basetemp=$V/work/pytest_tmp_a > $V/work/tests_engine_patched.tmp 2>&1; mv $V/work/tests_engine_patched.tmp $V/work/tests_engine_patched.log; say "engine tests against the patched copy ended"; }
[ -f $V/work/tests_engine_pinned.log ] || { ../pyp.sh -m pytest test_retina_engine.py -q -rA -p no:cacheprovider --basetemp=$V/work/pytest_tmp_b > $V/work/tests_engine_pinned.tmp 2>&1; mv $V/work/tests_engine_pinned.tmp $V/work/tests_engine_pinned.log; say "engine tests against the pinned engine ended"; }
[ -f $V/work/tests_other_patched.log ] || { ../pyv.sh -m pytest test_retina_network.py test_vasculature_component.py test_shipped_specifications.py -q -rA -p no:cacheprovider --basetemp=$V/work/pytest_tmp_c > $V/work/tests_other_patched.tmp 2>&1; mv $V/work/tests_other_patched.tmp $V/work/tests_other_patched.log; say "other tests against the patched copy ended"; }
rm -rf $V/work/pytest_tmp_a $V/work/pytest_tmp_b $V/work/pytest_tmp_c
cd $V
for name in base best; do
  if [ ! -f work/reports/$name/report.json ]; then
    say "report $name starts"
    ./pyv.sh -m vivarium_eye_vessels.vnv.report specs/$name.yaml --seeds 101,102,103,104,105,106,107,108 --output-dir work/reports/$name > work/report_$name.log 2>&1 || say "FAILED report $name"
    say "report $name ended"
  fi
done
[ -f work/render_compare.json ] || { ./pyv.sh code/render_compare.py > work/render_compare.log 2>&1 || say "FAILED render_compare"; say "render_compare ended"; }
say "chain2 ended"
