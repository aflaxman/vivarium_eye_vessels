#!/bin/bash
# The whole test file in my copy of the 50 files, then five faults on files of the word
# "trained out" that the queue's own function writes (no cut, up to two arms not trained
# out at 2,000 steps). Every runs folder is made up; nothing is trained or scored.
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad
F=$S/three_d/exp1/followup/step11
C=$F/check_third
PY=/opt/vev/bin/python
T=$F/tmp/check_third
SET="env -u EXP3D_RUNS -u EXP3D_CACHE OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1"
mkdir -p "$T"
A=$C/as_it_stands_now/tree

echo "began $(date -u)" > "$C/tests_whole_file.log"
( cd "$A/harness" && ( ulimit -v 6000000; $SET PYTHONPATH=../src_octa/src timeout 600 \
    nice -n 15 $PY -B -m pytest -p no:cacheprovider --basetemp="$T/pytest_whole_file" -v \
    --durations=5 test_step_11_at_the_steps_of_the_row.py ) ) >> "$C/tests_whole_file.log" 2>&1
echo "exit $? $(date -u)" >> "$C/tests_whole_file.log"
rm -rf "$T/pytest_whole_file"

cd "$C" || exit 1
log=$C/faults_on_the_files_of_the_queue.log
plant() {
    $SET nice -n 15 $PY -B -c "
from pathlib import Path
import plant_by_the_diffs as p
print(p.planted(Path('$F/tree/harness'), Path('$C/work/tree'), '$1'))" >> "$log" 2>&1
}
for name in m2_not_checked_read_from_at_4000 m2x_an_entry_at_4000_read_as_late \
    t1_a_loss_at_8000_under_at_4000_read_as_late t2_no_entry_at_2000_read_from_at_4000 \
    t5_the_lower_steps_of_two_rows_dropped_where_at_4000_stands; do
    echo "== $name, began $(date -u)" >> "$log"
    plant "$name"
    ( ulimit -v 6000000; $SET PYTHONPATH="$C/work/tree/src_octa/src" timeout 600 nice -n 15 \
        $PY -B as_the_queue_writes_it.py --harness "$C/work/tree/harness" \
        --work "$T/queue_writes_fault" --cuts 0 --most 2 \
        --out "$C/as_the_queue_writes_it_with_fault_${name%%_*}.json" ) >> "$log" 2>&1
    echo "exit $? $(date -u)" >> "$log"
done
plant 00_no_fault
( cd "$C/work/tree/harness" && sha256sum -c --strict --quiet "$F/digests_of_the_mend.txt" \
    && echo "the copy holds the mended files again: the 50 digests of the digest file" ) \
    >> "$log" 2>&1
