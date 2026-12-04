#!/bin/bash
# The judge's one queue: runs the job scripts of work/queue/*.sh in the order of their names, one at a time.
# A job is done when work/queue/done/<name> exists (it holds the exit status); a job that was cut is run again
# (every job is written to skip what it has already made). Stops when work/queue/STOP exists.
J=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/judge
Q=$J/work/queue
exec 9>$Q/lock; flock -n 9 || { echo "a runner is already there"; exit 0; }
while true; do
  [ -e $Q/STOP ] && { echo "$(date -u +%H:%M:%S) STOP"; exit 0; }
  next=""
  for f in $(ls $Q/*.sh 2>/dev/null | sort); do n=$(basename $f .sh); [ -e $Q/done/$n ] || { next=$f; break; }; done
  if [ -z "$next" ]; then nice -n 19 sleep 5; continue; fi
  n=$(basename $next .sh)
  echo "$(date -u +%H:%M:%S) start $n" >> $Q/runner.log
  bash $next >> $Q/log/$n.log 2>&1; status=$?
  echo $status > $Q/done/$n
  echo "$(date -u +%H:%M:%S) end   $n (status $status)" >> $Q/runner.log
done
