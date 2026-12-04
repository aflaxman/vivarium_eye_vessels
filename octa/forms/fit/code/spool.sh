#!/bin/bash
# One job after the other from jobs.txt (first line first); a line is "LOGFILE|run.sh arguments".
# Lines can be added at any time; the file stop_spool ends the loop after the running job.
cd "$(dirname "$0")"
WAIT_PID="$1"
while [ -n "$WAIT_PID" ] && kill -0 "$WAIT_PID" 2>/dev/null; do sleep 2; done
while [ ! -f stop_spool ]; do
  if [ -s jobs.txt ]; then
    line=$(head -n 1 jobs.txt); sed -i 1d jobs.txt
    log="${line%%|*}"; args="${line#*|}"
    echo "$(date -u +%H:%M:%S) start $args" >> spool.log
    ./run.sh $args > "$log" 2>&1
    echo "$(date -u +%H:%M:%S) end $? $args" >> spool.log
  else
    sleep 2
  fi
done
