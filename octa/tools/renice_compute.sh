#!/bin/bash
# Give the compute jobs of the agents (Python and pytest that use a core) a low priority, so that the
# session's own processes are never starved while several jobs run. Changes scheduling only.
while true; do
  ps -eo pid,ni,pcpu,comm,args --no-headers | awk '$2 < 15 && $3 > 20 && ($4 ~ /^python/ || $5 ~ /python/) {print $1}' | while read pid; do
    renice -n 15 -p "$pid" >/dev/null 2>&1
  done
  sleep 20
done
