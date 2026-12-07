#!/bin/bash
# E35: starts THE WHOLE QUEUE detached, in a session of its own (about 5.5 to 10 hours by the clock; 360 minutes of jobs at most).
#     bash code/lg_start.sh             (from anywhere; with the word `notes-read` after it once the coordinator's notes are read)
# It is started after the gate (code/lg_gate.sh) has ended and holds; without that it does not start. It is resumable: started
# again it goes on from its records. A second copy is refused by the queue itself (logs/queue.lock).
# Follow it with:  tail -f logs/queue.log      STOP in the folder ends it after its running job, PAUSE holds it.
set -u
B="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PY="$B/../../venv/bin/python"
cd "$B" || exit 2
NOTES=$(ls "$B"/../NOTE_FROM_THE_COORDINATOR_*.md "$B"/NOTE_FROM_THE_COORDINATOR_*.md 2>/dev/null)
if [ -n "$NOTES" ] && [ "${1:-}" != "notes-read" ]; then echo "NOT STARTED: notes from the coordinator lie there; read them, then call this again with the word notes-read:"; echo "$NOTES"; exit 1; fi
mkdir -p logs
date -u +"%Y-%m-%d %H:%M:%S UTC: the whole queue" | tee -a logs/start.log
( ulimit -v 6000000; nice -n 15 timeout 600 "$PY" -I -B code/lg_tests.py guards plan queue > logs/tests_before_the_queue.out 2>&1 ) || { echo "NOT STARTED: the planted tests without PyTorch do not hold on the code and the addendum as they lie: logs/tests_before_the_queue.out"; exit 1; }
( ulimit -v 6000000; nice -n 15 timeout 120 "$PY" -I -B -c 'import sys; sys.path.insert(0, "code"); import lg_queue as q; ok, why = q.planted_tests(sections=("gate",)); print(why); sys.exit(0 if ok else 1)' ) || { echo "NOT STARTED: the gate has not been run, or does not hold on the code and the addendum as they lie: run code/lg_gate.sh first"; exit 1; }
setsid nohup "$PY" -I -B code/lg_queue.py >> logs/queue.out 2>&1 < /dev/null &
sleep 4
tail -n 4 logs/queue.out
