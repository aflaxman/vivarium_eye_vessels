#!/bin/sh
# The planted faults of the maker, one at a time: what the reader's checks and the maker's
# own checks say of a scan of eye 6006 made by each planted copy, then the copy's whole
# test suite. One process at a time, nice 15, two threads.
E=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1
R=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1/followup/reader
P=$R/planted
export OMP_NUM_THREADS=2 PYTHONPATH=$E/src_octa/src
PY=/opt/vev/bin/python
run() { ( ulimit -v 6000000; timeout "$1" nice -n 15 "$@" ) ; }
runner() {  # NAME PLAN
    L=$R/logs/planted_$1_checks.log; date -u > $L
    ( ulimit -v 6000000; cd $R && timeout 300 nice -n 15 $PY -B run_reader_checks.py $P/$1/checks_of_the_planted_copy.json "$2" $P/$1/three_d/exp1/volumes ) >> $L 2>&1; echo "exit $?" >> $L; date -u >> $L
}
suite() {  # NAME [pytest arguments]
    name=$1; shift
    L=$R/logs/planted_${name}_tests.log; date -u > $L
    ( ulimit -v 6000000; cd $P/$name/three_d/exp1/volumes && timeout 900 nice -n 15 $PY -B -m pytest -p no:cacheprovider -q -rf --tb=line --basetemp=$R/pytest_tmp_planted_$name "$@" . ) >> $L 2>&1; echo "exit $?" >> $L; date -u >> $L
}
c5() {  # NAME
    L=$R/logs/planted_$1_c5.log; date -u > $L
    ( ulimit -v 6000000; timeout 300 nice -n 15 $PY -B $R/c5_by_the_reader.py $P/$1/three_d/exp1/volumes fixed 0 $P/$1/c5_of_the_planted_copy.json ) >> $L 2>&1; echo "exit $?" >> $L; date -u >> $L
}
# the checks first, then the suites
runner baseline "6006:0:fixed"
c5 baseline
runner a_r_set_to_1 "6006:0:fixed"
runner b_noise_below_exactly_0 "6006:0:fixed,random,held"
runner c_tail_by_the_truth_label "6006:0:fixed"
c5 c_tail_by_the_truth_label
suite baseline
suite a_r_set_to_1
suite b_noise_below_exactly_0
suite c_tail_by_the_truth_label
suite f_number_beside_the_table
suite g_first_seven_draws_in_another_order
echo done > $R/logs/planted_maker_done
