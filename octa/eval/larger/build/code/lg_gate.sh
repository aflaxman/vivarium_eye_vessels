#!/bin/bash
# E35: starts THE GATE (block G0 of the queue) alone, detached, in a session of its own. THE GATE TRAINS ON REAL IMAGES
# (five trainings, about 10 minutes of jobs): it is run after an independent reader has seen addendum.md, not before.
#     bash code/lg_gate.sh              (from anywhere; with the word `notes-read` after it once the coordinator's notes are read)
# Follow it with:  tail -f logs/queue.log      Its end: a line 'queue ended (...)' in logs/queue.log; the gate's verdict:
# the job `the_gate_holds` (logs/jobs/the_gate_holds.log, section `gate` of tests_out/results.json).
# A second copy is refused by the queue itself (logs/queue.lock). STOP in the folder ends it after its running job.
set -u
B="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PY="$B/../../venv/bin/python"
cd "$B" || exit 2
NOTES=$(ls "$B"/../NOTE_FROM_THE_COORDINATOR_*.md "$B"/NOTE_FROM_THE_COORDINATOR_*.md 2>/dev/null)
if [ -n "$NOTES" ] && [ "${1:-}" != "notes-read" ]; then echo "NOT STARTED: notes from the coordinator lie there; read them, then call this again with the word notes-read:"; echo "$NOTES"; exit 1; fi
mkdir -p logs
date -u +"%Y-%m-%d %H:%M:%S UTC: the planted tests without PyTorch, then the gate" | tee -a logs/start.log
( ulimit -v 6000000; nice -n 15 timeout 600 "$PY" -I -B code/lg_tests.py guards plan queue > logs/tests_before_the_gate.out 2>&1 ) || { echo "NOT STARTED: the planted tests without PyTorch do not hold on the code and the addendum as they lie: logs/tests_before_the_gate.out"; exit 1; }
setsid nohup "$PY" -I -B code/lg_queue.py --gate >> logs/queue.out 2>&1 < /dev/null &
sleep 4
tail -n 4 logs/queue.out
