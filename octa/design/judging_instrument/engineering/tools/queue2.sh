#!/bin/bash
# Runs the lines of out/queue2.txt strictly one after the other (one process of mine at a time).
# Lines appended while it runs are picked up; out/queue2.done counts the finished lines.
# Waits for 3.5 GB of available memory before each job. Stops before a new job when out/queue2.stop
# exists or when it has run for 105 minutes (the shell that started it is ended after 120).
ENG=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/judging_instrument/engineering
cd "$ENG" || exit 1
exec 9>out/queue.lock
flock -n 9 || { echo "another queue is running"; exit 0; }
export SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
touch out/queue2.txt
start=$(date +%s)
n=$(cat out/queue2.done 2>/dev/null || echo 0)
while true; do
  total=$(wc -l < out/queue2.txt)
  if [ "$n" -ge "$total" ]; then echo "queue empty after $n jobs at $(date +%H:%M:%S)"; break; fi
  if [ -e out/queue2.stop ]; then echo "stopped by the stop file after $n jobs"; break; fi
  if [ $(( $(date +%s) - start )) -gt 6300 ]; then echo "time is up after $n jobs at $(date +%H:%M:%S); start me again"; break; fi
  n=$((n+1))
  line=$(sed -n "${n}p" out/queue2.txt)
  while [ "$(awk '/MemAvailable/ {print int($2/1024)}' /proc/meminfo)" -lt 3500 ]; do sleep 10; done
  echo "=== job $n $(date +%H:%M:%S) load $(cut -d' ' -f1 /proc/loadavg): $line" >> out/queue.log
  bash -c "$line" >> out/queue.log 2>&1
  status=$?
  echo "=== job $n ended $(date +%H:%M:%S) status $status" >> out/queue.log
  [ "$status" -ne 0 ] && echo "job $n: status $status: $line" >> out/queue2.failed
  echo "$n" > out/queue2.done
done
