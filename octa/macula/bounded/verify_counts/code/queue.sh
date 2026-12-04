#!/bin/bash
# queue.sh JOBFILE: the commands of JOBFILE one at a time, at low priority; waits while work/PAUSE exists
# (code/gated.sh sets it to run one short command between two jobs). One process of mine at a time.
V=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/bounded/verify_counts
export SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
cd $V; mkdir -p work/logs
name=$(basename "$1" .jobs)
while IFS= read -r line; do
  [ -z "$line" ] && continue
  while [ -e work/PAUSE ]; do sleep 1; done
  touch work/RUNNING
  echo "$(date -u +%H:%M:%S) START $line" >> work/logs/$name.log
  bash -c "$line" >> work/logs/$name.log 2>&1
  echo "$(date -u +%H:%M:%S) END rc=$? " >> work/logs/$name.log
  rm -f work/RUNNING
done < "$1"
echo "$(date -u +%H:%M:%S) QUEUE DONE" >> work/logs/$name.log
