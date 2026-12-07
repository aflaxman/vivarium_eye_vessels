#!/bin/sh
# The planted faults of the harness, one at a time, each in its own copy; then the cache
# with a volume of the old maker; then the maker's copy with one pattern through a zone.
# One process at a time, nice 15, two threads. A process that loads PyTorch gets a line of
# the reader's in the record of processes before it starts (the copy's own line follows).
E=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1
R=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1/followup/reader
P=$R/planted
TORCH=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/venv/bin/python
PY=/opt/vev/bin/python
export OMP_NUM_THREADS=2 PYTHONPATH=$E/src_octa/src
suite() {  # NAME
    L=$R/logs/planted_$1_harness_tests.log; date -u > $L
    ( ulimit -v 6000000; cd $P/$1/three_d/exp1/harness && timeout 600 nice -n 15 $PY -B -m pytest -p no:cacheprovider -q -rf --tb=line --basetemp=$R/pytest_tmp_planted_h_$1 . ) >> $L 2>&1; echo "exit $?" >> $L; date -u >> $L
}
torch() {  # NAME TEST...
    name=$1; shift
    L=$R/logs/planted_${name}_torch_tests.log; date -u > $L
    echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) pid $$ the reader of the code: run_torch_tests.py $* in the copy followup/reader/planted/$name (a planted fault; no test eye)" >> $E/torch_processes.log
    ( ulimit -v 12000000; cd $P/$name/three_d/exp1/harness && timeout 600 nice -n 15 $TORCH -B run_torch_tests.py "$@" ) >> $L 2>&1; echo "exit $?" >> $L; date -u >> $L
}
QUICK="test_the_kind_is_taught_at_the_class_voxels_that_the_scan_could_show test_a_window_and_its_targets test_the_loss_and_its_weights"
suite baseline
suite d_r0_with_tails_in_every_scan
suite e_kind_loss_over_all_class_voxels
suite h_queue_ended_while_scorers_disagree
torch baseline $QUICK test_arm_r0_on_made_volumes_without_tails
torch e_kind_loss_over_all_class_voxels $QUICK
torch d_r0_with_tails_in_every_scan test_arm_r0_on_made_volumes_without_tails
# the cache with a volume of the old maker
I=$P/i_cache_by_the_old_maker
L=$R/logs/planted_i_cache_by_the_old_maker.log; date -u > $L
( ulimit -v 6000000; timeout 300 nice -n 15 $PY -B $I/make_old_volume.py $I/old_random_field6006_q0.npz $I/old_maker.json ) >> $L 2>&1; echo "exit $?" >> $L
MADE=$($PY -B -c "import json; print([r['digest_of_the_volume'] for r in json.load(open('$R/checks_by_the_reader.json')) if (r['eye'],r['q'],r['family'])==(6006,0,'random')][0])")
( ulimit -v 6000000; EXP3D_CACHE=$I/cache timeout 300 nice -n 15 $PY -B $I/hold_the_gate_to_it.py $I/old_random_field6006_q0.npz $MADE $I/gate_steps_on_the_planted_cache.json ) >> $L 2>&1; echo "exit $?" >> $L; date -u >> $L
# one pattern through a zone
L=$R/logs/planted_a2_one_pattern_through_a_zone_checks.log; date -u > $L
( ulimit -v 6000000; cd $R && timeout 300 nice -n 15 $PY -B run_reader_checks.py $P/a2_one_pattern_through_a_zone/checks_of_the_planted_copy.json "6006:0:fixed" $P/a2_one_pattern_through_a_zone/three_d/exp1/volumes ) >> $L 2>&1; echo "exit $?" >> $L; date -u >> $L
echo done > $R/logs/planted_harness_done
