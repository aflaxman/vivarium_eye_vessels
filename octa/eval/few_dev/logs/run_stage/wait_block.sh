#!/bin/bash
# wait_block.sh N [F]: ends when logs/queue.log holds more than N lines "tables written / tables FAILED / queue ended",
# or more than F lines of a FAILED job, or when no queue is alive. Loads nothing; reads the log only.
ROOT=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/few_dev
LOG=$ROOT/logs/queue.log
N=$1; F=${2:-0}
while true; do
  c=$(grep -cE "tables (written|FAILED)|queue ended" "$LOG")
  f=$(grep -cE "^.{19} FAILED " "$LOG")
  if [ "$c" -gt "$N" ]; then echo "$(date -u +%H:%M:%S) a block has ended: $c table lines"; break; fi
  if [ "$f" -gt "$F" ]; then echo "$(date -u +%H:%M:%S) A JOB FAILED ($f)"; break; fi
  if ! pgrep -f "code/fd_queue.py" > /dev/null; then echo "$(date -u +%H:%M:%S) NO QUEUE IS ALIVE"; break; fi
  sleep 5
done
tail -4 "$LOG" | cut -c1-260
uptime
