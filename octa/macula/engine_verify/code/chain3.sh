#!/bin/bash
# The third chain, one process at a time: the tests of the development branch as it is now (commit 6acab4b, an
# export in head_check/repo with the study's patch applied to its plexus.py) against that patched copy.
# Part 1: the files that pin eyes or enumerate parameters; part 2: the others. A control (the same export
# without the patch) is run by hand for whatever fails.
V=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/engine_verify
say() { echo "$(date -u +%H:%M:%S) $*" >> $V/work/chain3.log; }
run() {  # name, source tree, test files...
  name=$1; tree=$2; shift 2
  [ -f $V/work/tests_$name.log ] && return
  cd $V/head_check/$tree
  env PYTHONPATH=$V/head_check/$tree/src SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
    timeout 1500 nice -n 15 /opt/vev/bin/python -m pytest "$@" -q -rA -p no:cacheprovider --basetemp=$V/work/pytest_tmp_$name > $V/work/tests_$name.tmp 2>&1
  echo "exit code $?" >> $V/work/tests_$name.tmp
  mv $V/work/tests_$name.tmp $V/work/tests_$name.log
  rm -rf $V/work/pytest_tmp_$name
  say "tests $name ended"
}
say "chain3 starts (pid $$)"
run head_patched_1 repo tests/test_retina_engine.py tests/test_retina_network.py tests/test_vasculature_component.py tests/test_shipped_specifications.py tests/test_packaging.py
run head_patched_2 repo tests/test_retina_dataset.py
run head_patched_3 repo tests/test_retina_hemo.py tests/test_retina_interchange.py tests/test_retina_layers.py tests/test_retina_tissue.py tests/test_vnv_capillary_anatomy.py tests/test_vnv_pictures.py tests/test_vnv_report.py tests/test_vnv_panel.py tests/test_vessel_visualizer.py
say "chain3 ended"
