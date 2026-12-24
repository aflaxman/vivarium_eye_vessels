#!/bin/bash
# noise_tests.sh OUT [FILE ...]: the tests of octa/ on the copy /dev/shm/pull_g/noise, where plex_3mm_matched has a noise that grows in the inner zone too
# (noise.json, by set_anew.py): one file after the other, each under the lock of run.sh and t.sh, so that other runs come in between.
OUT=$1; shift
cd /dev/shm/pull_g/noise
export TMPDIR=/dev/shm/pull_g/tmp PYTHONPATH=$PWD/src
FILES=${@:-$(ls tests/test_octa_*.py)}
echo "BEGIN $(date -u +%H:%M:%S)" > $OUT
for f in $FILES; do
  flock /dev/shm/pull_g/lock nice -n 10 /opt/vev/bin/python -B -m pytest -q -p no:cacheprovider --tb=short --basetemp=/dev/shm/pull_g/tmp/pn $f > $OUT.part 2>&1
  echo "$(date -u +%H:%M:%S) $f: $(tail -1 $OUT.part)" >> $OUT
  grep "^FAILED\|^ERROR\|^E  " $OUT.part | cut -c1-300 >> $OUT
done
rm -f $OUT.part
echo "END $(date -u +%H:%M:%S)" >> $OUT
