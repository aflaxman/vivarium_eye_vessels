#!/bin/bash
# Runs the lines of work/queue/queue.txt one after the other (one process at a time); ends when the file is empty.
J=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/judging_instrument
Q=$J/work/queue/queue.txt
while true; do
  line=$(head -n 1 "$Q" 2>/dev/null)
  if [ -z "$line" ]; then echo "queue empty $(date +%H:%M:%S)"; break; fi
  sed -i '1d' "$Q"
  echo "START $(date +%H:%M:%S) $line" >> $J/work/queue/done.txt
  name=$(echo "$line" | tr ' /' '__' | cut -c1-80)
  bash $J/measure_code/run.sh $line >> "$J/work/logs/q_$name.log" 2>&1
  echo "END   $(date +%H:%M:%S) status $? $line" >> $J/work/queue/done.txt
done
