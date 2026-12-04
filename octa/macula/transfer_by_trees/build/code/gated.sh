#!/bin/bash
# Run ONE command of mine between two processes of the build queue: the queue is told to wait (work/PAUSE), this
# script waits until no process of the queue's is running any more, runs the command, and lets the queue go on.
#   code/gated.sh COMMAND ARG ...
T=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/transfer_by_trees/build
touch $T/work/PAUSE
while true; do
  busy=0
  for q in $(pgrep -f "code/tt_build_queue.sh|code/tt_after_queue.sh|code/tt_u2_all.sh"); do
    pstree -p $q 2>/dev/null | grep -q "python" && busy=1
  done
  [ $busy = 0 ] && break
  sleep 1
done
"$@"
status=$?
rm -f $T/work/PAUSE
exit $status
