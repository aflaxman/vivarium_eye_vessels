# Paths and settings of the pilot runs. Sourced by every script of this folder.
export OCTA=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa
export PY=$OCTA/eval/venv/bin/python
export CODE=$OCTA/eval/code
export SETS=$OCTA/pilot/sets
export WORK=$OCTA/pilot/runs_work
export RUNS_DEV=$OCTA/eval/runs_dev
# one thread per process, as the bar was made (eval/verify/worklog.md)
export OCTA_EVAL_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
# the tag of a set: its name with the prefix of this pilot (letters, digits, single underscores)
tag_of() { echo "pilot_$1"; }
