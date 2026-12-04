#!/bin/bash
# The rest of the verification's computing, one process after the other (never two), each at nice 5, one thread.
# Usage: chain.sh   (waits for v4_rescore.py to end first)
OCTA=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa
V=$OCTA/round2/judging/transfer/verify
SCRATCH=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad
PY="nice -n 5 $OCTA/eval/venv/bin/python -I"
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
cd $V
while pgrep -f "v4_rescore.py" > /dev/null; do sleep 3; done
step() { echo "==== $(date -u +%H:%M:%S) start $1" >> logs/chain.log; shift; "$@"; echo "==== $(date -u +%H:%M:%S) exit $?" >> logs/chain.log; }
step v1_tables   $PY v1_tables.py   > logs/v1_tables.log 2>&1
step v7_summary  $PY v7_summary.py  > logs/v7_summary.log 2>&1
for job in "sprouts 6323" "units 6324"; do
  set -- $job
  step "v5c_slabs $1 $2" env PYTHONPATH=$SCRATCH/wt/engine_pin/src:$OCTA/design/kit SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 nice -n 5 /opt/vev/bin/python -B v5c_slabs.py $1 $2 > logs/v5c_slabs__$1_$2.log 2>&1
done
step v5_sets     $PY v5_sets.py     > logs/v5_sets.log 2>&1
step v6_effects  $PY v6_effects.py  > logs/v6_effects.log 2>&1
step v8_wrong    $PY v8_wrong.py    > logs/v8_wrong.log 2>&1
echo "==== $(date -u +%H:%M:%S) chain ended" >> logs/chain.log
