#!/bin/bash
# What the two queues are doing, from their logs of starts and ends (no score is read). The text of this script names no queue script.
B=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/draws/build
cd "$B" || exit 1
date -u
echo "mine: $(ls runs | grep -c k) trainings with a record of 162; done lines $(grep -c ' done ' logs/queue.log); FAILED $(grep -c ' FAILED' logs/queue.log); gave way $(grep -c 'gave way' logs/queue.log); beside $(grep -c 'SEEN BESIDE' logs/queue.log)"
grep ' block \| ended (\|BUDGET\|NOTE\|FAILED\|gave way\|SEEN BESIDE\|not run ' logs/queue.log | tail -6 | cut -c1-230
tail -2 logs/queue.log | cut -c1-170
echo "notes: $(ls ../NOTE_FROM_THE_COORDINATOR_* 2>/dev/null | tr '\n' ' ')"
echo "other: $(grep -c '' ../../few_equal/build/logs/queue_jobs.jsonl) lines in its job list; $(tail -1 ../../few_equal/build/logs/queue.log | cut -c1-110)"
uptime
