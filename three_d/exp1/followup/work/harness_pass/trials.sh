#!/bin/bash
# Scratch of the second pass of the harness: the trials on a few made volumes of the eyes
# 6001 to 6006 and two tube fields (cache_few, addendum 1's forms). One process at a time,
# nice 15, two threads. No test eye is read, no queue is started, no score is printed.
set -u
H="$(cd "$(dirname "$0")/../../../harness" && pwd)"
W="$(cd "$(dirname "$0")" && pwd)"
PY="$H/../../../octa/eval/venv/bin/python"
IPY=/opt/vev/bin/python
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 EXP3D_CACHE="$H/cache_few" EXP3D_RUNS="$W/runs_trial_addendum_1"
RUNS="$EXP3D_RUNS"
rm -rf "$RUNS"; mkdir -p "$RUNS"
cd "$H"
ulimit -v 6000000
say() { echo "[$(date -u +%H:%M:%S)] $*"; }
run() { say "start: $*"; timeout 600 nice -n 15 "$@"; local code=$?; say "exit $code: ${3:-} ${4:-} ${5:-}"; return $code; }

say "A. the self-test on planted volumes"
run "$PY" -B selftest.py
say "B. the two scorers on scans of eyes 6001 to 6006"
PYTHONPATH="$H/../src_octa/src" run "$IPY" -B "$W/two_scorers_on_six_eyes.py" "$W/two_scorers_on_six_eyes.json"
say "C. trials of 20 steps: R, R0, N, 2D-V"
run "$PY" -B train.py R 0 --steps 20 --fields 6001 --scans 0,1 --out "$RUNS/R_s0_20"
run "$PY" -B train.py R0 0 --steps 20 --fields 6001 --scans 0,1 --out "$RUNS/R0_s0_20"
run "$PY" -B train.py N 0 --steps 20 --fields 7001 --scans 0 --out "$RUNS/N_s0_20"
run "$PY" -B train.py 2D-V 0 --steps 20 --fields 6001 --scans 0,1 --out "$RUNS/2D-V_s0_20"
say "C. the rules: search on the held scan 0 of eye 6006"
run "$PY" -B rules.py search --scans 0
say "C. thresholds of the four trial runs (eye 6006; tube field 7006 for N)"
run "$PY" -B evaluate.py threshold "$RUNS/R_s0_20" --scans 0
run "$PY" -B evaluate.py threshold "$RUNS/R0_s0_20" --scans 0,1
run "$PY" -B evaluate.py threshold "$RUNS/N_s0_20" --scans 0
run "$PY" -B evaluate.py threshold "$RUNS/2D-V_s0_20" --scans 0
say "C. the scoring code on eye 6006 in the place of a test eye (held scan 0; own family scan 0)"
run "$PY" -B rules.py test --fields 6006 --scans 0
for arm in R R0 N 2D-V; do run "$PY" -B evaluate.py test "$RUNS/${arm}_s0_20" --fields 6006 --scans 0; done
say "C. the second scorer as a command, with the instrument's cells, and the freeze of the trial"
ANSWERS=$(ls -d "$RUNS"/*/test_answers* "$RUNS"/rules/*/test_answers | sort | tr '\n' ' ')
PYTHONPATH="$H/../src_octa/src" run "$IPY" -B scores_second.py --truth "$H/cache_few/truth" --out "$RUNS/scores_second.json" --cells "$H/../../../octa/round3/combined/networks" --volumes "$H/cache_few/volumes" --answers $ANSWERS
run "$PY" -B freeze.py
say "F. one job twice for 30 steps: arm R0"
run "$PY" -B "$W/twice.py" R0 "$W/twice_R0.json"
say "D. one step and one evaluation timed"
run "$PY" -B time_step.py --steps 30 > "$W/time_step.out" 2>&1; say "time_step exit $?"
say "E. the dry run of the queue"
run "$PY" -B run_queue.py --dry-run > "$W/queue_dry_run.txt" 2>&1; say "dry run exit $?"
say "G. the gate on a few volumes"
run "$PY" -B gate.py --few
say "done"
