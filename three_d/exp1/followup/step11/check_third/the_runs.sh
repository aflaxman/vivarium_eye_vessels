#!/bin/bash
# The runs of the third check after the first check's 23 faults, one after the other:
# the faults of the earlier stages from their diff files, faults of my own, the mend on
# files that the queue's own function writes, the file beside nothing, black.
# Every runs folder is made up; nothing is trained or scored.
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad
F=$S/three_d/exp1/followup/step11
C=$F/check_third
PY=/opt/vev/bin/python
T=$F/tmp/check_third
SET="env -u EXP3D_RUNS -u EXP3D_CACHE OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1"
mkdir -p "$T"
cd "$C" || exit 1

planted() {
    log=$1
    shift
    echo "began $(date -u)" >> "$log"
    ( ulimit -v 6000000; $SET timeout 600 nice -n 15 $PY -B plant_by_the_diffs.py \
        --mended "$F/tree/harness" --work "$C/work" --tmp "$T" \
        --out "$C/planted_by_the_diffs.json" "$@" ) >> "$log" 2>&1
    echo "exit $? $(date -u)" >> "$log"
}

planted "$C/planted_by_the_diffs_run.log" 00_no_fault m2_not_checked_read_from_at_4000 \
    m2x_an_entry_at_4000_read_as_late 21_not_checked_read_as_late \
    21a_no_entry_read_as_late 21b_not_checked_keeps_2000_steps
planted "$C/planted_by_the_diffs_run.log" 21c_no_entry_keeps_2000_steps 21d_the_plan_alone \
    m1_no_entry_read_as_late m1x_no_entry_read_as_late_also_without_a_file \
    m3_the_word_by_its_first_letters m3x_the_word_in_any_case
planted "$C/planted_by_the_diffs_run.log" t1_a_loss_at_8000_under_at_4000_read_as_late \
    t2_no_entry_at_2000_read_from_at_4000 t3_a_row_all_of_whose_arms_were_trained_again \
    t4_not_trained_out_at_4000_read_at_8000 \
    t5_the_lower_steps_of_two_rows_dropped_where_at_4000_stands

# the mend on files of the word "trained out" that the queue's own function writes
A=$C/as_it_stands_now/tree
echo "began $(date -u)" > "$C/as_the_queue_writes_it.log"
( ulimit -v 6000000; $SET PYTHONPATH="$A/src_octa/src" timeout 600 nice -n 15 $PY -B \
    as_the_queue_writes_it.py --harness "$A/harness" --work "$T/queue_writes" \
    --out "$C/as_the_queue_writes_it.json" ) >> "$C/as_the_queue_writes_it.log" 2>&1
echo "exit $? $(date -u)" >> "$C/as_the_queue_writes_it.log"

# the file in a copy that lies beside nothing, by the command of step 6
echo "began $(date -u)" > "$C/tests_beside_nothing.log"
( cd "$C/beside_nothing/tree/harness" && ( ulimit -v 6000000; $SET PYTHONPATH=../src_octa/src \
    timeout 600 nice -n 15 $PY -B -m pytest -p no:cacheprovider \
    --basetemp="$T/pytest_in_place" -q -rs test_step_11_at_the_steps_of_the_row.py ) ) \
    >> "$C/tests_beside_nothing.log" 2>&1
echo "exit $? $(date -u)" >> "$C/tests_beside_nothing.log"
rm -rf "$T/pytest_in_place"

# black with 94 columns on the test file and on the queue, in my copy of the same bytes
echo "began $(date -u)" > "$C/black.log"
nice -n 15 /opt/vev/bin/black -l 94 --check "$A/harness/test_step_11_at_the_steps_of_the_row.py" \
    "$A/harness/run_queue.py" >> "$C/black.log" 2>&1
echo "exit $? $(date -u)" >> "$C/black.log"
