#!/bin/sh
# After the planted faults: the drawn scans of eyes 6001 to 6005 with the longest grain and
# the largest r that nobody had read in addendum 1's forms, and the identity of B.5 from
# outside the maker's parts. One process at a time, nice 15, two threads.
E=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1
R=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1/followup/reader
export OMP_NUM_THREADS=2 PYTHONPATH=$E/src_octa/src
L=$R/logs/reader_checks_extra.log; date -u > $L
( ulimit -v 6000000; cd $R && timeout 600 nice -n 15 /opt/vev/bin/python -B run_reader_checks.py $R/checks_by_the_reader_extra.json "6003:2:random;6002:4:random;6005:4:random;6001:4:random" ) >> $L 2>&1; echo "exit $?" >> $L; date -u >> $L
L=$R/logs/identity.log; date -u > $L
( ulimit -v 6000000; cd $R && timeout 600 nice -n 15 /opt/vev/bin/python -B identity_by_the_reader.py $R/identity_by_the_reader.json "6006:0:fixed;6006:3:held;6001:1:random;6004:4:held" ) >> $L 2>&1; echo "exit $?" >> $L; date -u >> $L
L=$R/logs/planted_f2_plain_number_beside_the_table_tests.log; date -u > $L
( ulimit -v 6000000; cd $R/planted/f2_plain_number_beside_the_table/three_d/exp1/volumes && timeout 600 nice -n 15 /opt/vev/bin/python -B -m pytest -p no:cacheprovider -q -rf --tb=line --basetemp=$R/pytest_tmp_planted_f2 test_checks.py test_volumes.py -k "test_checks or number or limits or table" ) >> $L 2>&1; echo "exit $?" >> $L; date -u >> $L
echo done > $R/logs/extra_done
