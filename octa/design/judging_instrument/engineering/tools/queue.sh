#!/bin/bash
# Runs the lines of out/queue.txt strictly one after the other (one process of mine at a time).
# Lines appended while it runs are picked up; out/queue.done counts the finished lines.
# Before each job it waits until 3.5 GB of memory are available.
ENG=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/judging_instrument/engineering
cd "$ENG" || exit 1
exec 9>out/queue.lock
flock -n 9 || { echo "another queue is running"; exit 0; }
export SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
touch out/queue.txt
n=$(cat out/queue.done 2>/dev/null || echo 0)
while true; do
  total=$(wc -l < out/queue.txt)
  if [ "$n" -ge "$total" ]; then break; fi
  n=$((n+1))
  line=$(sed -n "${n}p" out/queue.txt)
  while [ "$(awk '/MemAvailable/ {print int($2/1024)}' /proc/meminfo)" -lt 3500 ]; do sleep 10; done
  echo "=== job $n $(date +%H:%M:%S) load $(cut -d' ' -f1 /proc/loadavg): $line" >> out/queue.log
  bash -c "$line" >> out/queue.log 2>&1
  echo "=== job $n ended $(date +%H:%M:%S) status $?" >> out/queue.log
  echo "$n" > out/queue.done
done
echo "queue empty after $n jobs at $(date +%H:%M:%S)"
