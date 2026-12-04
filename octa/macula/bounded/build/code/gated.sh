#!/bin/bash
# Run ONE short command of mine between two processes of the running queue: the queue is told to wait
# (work/PAUSE), this script waits until no Python process descends from the queue, runs the command, and lets
# the queue go on.   code/gated.sh ./py.sh code/summary.py judge U S
B=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/bounded/build
touch $B/work/PAUSE
while true; do
  busy=0
  for q in $(pgrep -f "code/queue[0-9]*.sh"); do
    pstree -p $q 2>/dev/null | grep -q "python" && busy=1
  done
  [ $busy = 0 ] && break
  sleep 2
done
cd $B
"$@"
status=$?
rm -f $B/work/PAUSE
exit $status
