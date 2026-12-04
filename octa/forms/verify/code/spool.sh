#!/bin/bash
# The check's queue: one job after the other from jobs.txt (a line a job, arguments of run.sh), until the file
# `stop_spool` exists and no job is left.
cd "$(dirname "$0")"
done_count=0
while true; do
  total=$(wc -l < jobs.txt)
  if [ "$done_count" -lt "$total" ]; then
    done_count=$((done_count + 1))
    job=$(sed -n "${done_count}p" jobs.txt)
    echo "$(date -u +%H:%M:%S) start: $job" >> spool.log
    ./run.sh $job >> "../out/job_${done_count}.log" 2>&1
    echo "$(date -u +%H:%M:%S) end ($?): $job" >> spool.log
  elif [ -e stop_spool ]; then
    break
  else
    sleep 5
  fi
done
