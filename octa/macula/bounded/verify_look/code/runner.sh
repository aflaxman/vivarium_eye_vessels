#!/bin/bash
# ONE process of mine at a time: this loop takes the job files of work/jobs/ in the order of their names and
# runs them one after the other (each is a bash script; its output goes to work/logs/<job>.log). A new job is
# a new file (code/job.sh NAME 'command'). The loop ends when work/jobs/STOP exists and no job is left.
V=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/bounded/verify_look
cd $V
while true; do
  job=$(ls work/jobs 2>/dev/null | grep '\.sh$' | sort | head -1)
  if [ -z "$job" ]; then
    [ -f work/jobs/STOP ] && break
    sleep 2
    continue
  fi
  mv work/jobs/$job work/jobs_done/$job
  echo "$(date -u +%H:%M:%S) start $job" >> work/logs/runner.log
  bash work/jobs_done/$job > work/logs/${job%.sh}.log 2>&1
  echo "$(date -u +%H:%M:%S) end   $job (exit $?)" >> work/logs/runner.log
done
echo "$(date -u +%H:%M:%S) runner ended" >> work/logs/runner.log
